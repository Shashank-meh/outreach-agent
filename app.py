"""
Flask web UI for Outreach Agent
"""
import os
import csv
import json
from pathlib import Path
from datetime import datetime
from werkzeug.utils import secure_filename

from flask import Flask, render_template, request, jsonify, send_file
from flask_cors import CORS

from models import Lead, Tier, PersonaType
from enrichment import enrich_from_csv_row, enrich_lead
from personas import classify_persona
from signals import score_signals
from storage import (
    get_all_leads,
    get_sequences_for_lead,
    init_db,
    save_lead,
    save_sequence,
    get_lead_by_id,
    get_sequence_by_id,
)
from copywriter import generate_sequence
from models import Sequence

app = Flask(__name__, template_folder='templates', static_folder='static')
CORS(app)

# Configuration
UPLOAD_FOLDER = 'uploads'
ALLOWED_EXTENSIONS = {'csv'}
MAX_CONTENT_LENGTH = 16 * 1024 * 1024  # 16MB max

os.makedirs(UPLOAD_FOLDER, exist_ok=True)
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER

# Initialize database
init_db()


def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS


# ── API Routes ────────────────────────────────────────────────────────────────

@app.route('/')
def index():
    """Main dashboard page"""
    return render_template('index.html')


@app.route('/api/stats')
def get_stats():
    """Get pipeline statistics"""
    leads = get_all_leads()
    
    hot = len([l for l in leads if l.tier == Tier.HOT])
    warm = len([l for l in leads if l.tier == Tier.WARM])
    cold = len([l for l in leads if l.tier == Tier.COLD])
    
    return jsonify({
        'total': len(leads),
        'hot': hot,
        'warm': warm,
        'cold': cold,
        'avg_score': int(sum(l.signal_score for l in leads) / len(leads)) if leads else 0,
    })


@app.route('/api/leads')
def get_leads_api():
    """Get leads with optional filtering"""
    tier = request.args.get('tier', 'all')
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 20, type=int)
    
    leads = get_all_leads()
    
    if tier != 'all':
        leads = [l for l in leads if l.tier.value == tier]
    
    # Sort by score descending
    leads.sort(key=lambda x: x.signal_score, reverse=True)
    
    total = len(leads)
    start = (page - 1) * per_page
    end = start + per_page
    paginated_leads = leads[start:end]
    
    return jsonify({
        'leads': [serialize_lead(l) for l in paginated_leads],
        'total': total,
        'page': page,
        'per_page': per_page,
        'pages': (total + per_page - 1) // per_page,
    })


@app.route('/api/leads/<int:lead_id>')
def get_lead_detail(lead_id):
    """Get detailed lead information"""
    lead = get_lead_by_id(lead_id)
    if not lead:
        return jsonify({'error': 'Lead not found'}), 404
    
    sequences = get_sequences_for_lead(lead_id)
    
    return jsonify({
        'lead': serialize_lead(lead),
        'sequences': [serialize_sequence(s) for s in sequences],
    })


@app.route('/api/upload', methods=['POST'])
def upload_csv():
    """Upload and import a CSV file of leads"""
    try:
        if 'file' not in request.files:
            return jsonify({'error': 'No file provided'}), 400
        
        file = request.files['file']
        if file.filename == '':
            return jsonify({'error': 'No file selected'}), 400
        
        if not allowed_file(file.filename):
            return jsonify({'error': 'Only CSV files are allowed'}), 400
        
        # Read and process CSV
        stream = file.stream.read().decode('utf-8')
        lines = stream.split('\n')
        reader = csv.DictReader(lines)
        
        leads_data = []
        errors = []
        
        for i, row in enumerate(reader):
            if not row or all(not v for v in row.values()):
                continue
            
            try:
                lead = enrich_from_csv_row(row)
                lead = enrich_lead(lead)
                lead.persona = classify_persona(lead)
                lead.signal_score, lead.tier = score_signals(lead.signals)
                lead.id = save_lead(lead)
                leads_data.append({
                    'name': f"{lead.first_name} {lead.last_name}",
                    'title': lead.title,
                    'company': lead.company.name,
                    'tier': lead.tier.value,
                    'score': lead.signal_score,
                    'id': lead.id,
                })
            except Exception as e:
                # Log error but continue processing
                error_msg = f"Row {i}: {str(e)}"
                print(f"Error processing row {i}: {e}")
                errors.append(error_msg)
                continue
        
        if len(leads_data) == 0 and len(errors) > 0:
            return jsonify({
                'success': False,
                'error': f'Failed to import any leads. Errors: {errors[0]}',
                'imported': 0,
            }), 400
        
        return jsonify({
            'success': True,
            'imported': len(leads_data),
            'leads': leads_data,
            'errors': errors if errors else None,
        })
    
    except Exception as e:
        print(f"Upload error: {e}")
        import traceback
        traceback.print_exc()
        return jsonify({'error': f'Error processing file: {str(e)}'}), 400


@app.route('/api/generate', methods=['POST'])
def generate_sequences():
    """Generate sequences for leads"""
    data = request.get_json()
    tier = data.get('tier', 'hot')
    limit = data.get('limit', 10)
    lead_ids = data.get('lead_ids', [])
    
    leads = get_all_leads()
    
    if lead_ids:
        leads = [l for l in leads if l.id in lead_ids]
    else:
        if tier != 'all':
            leads = [l for l in leads if l.tier.value == tier]
        leads = leads[:limit]
    
    if not leads:
        return jsonify({'error': f'No {tier} leads found'}), 404
    
    results = []
    errors = []
    
    for lead in leads:
        try:
            messages = generate_sequence(lead)
            sequence = Sequence(
                lead_id=lead.id,
                tier=lead.tier,
                persona=lead.persona,
                messages=messages,
                status='ready',
            )
            save_sequence(sequence)
            results.append({
                'lead_id': lead.id,
                'name': f"{lead.first_name} {lead.last_name}",
                'messages': len(messages),
                'status': 'success',
            })
        except Exception as e:
            errors.append({
                'lead_id': lead.id,
                'name': f"{lead.first_name} {lead.last_name}",
                'error': str(e),
            })
    
    return jsonify({
        'generated': len(results),
        'errors': len(errors),
        'results': results,
        'errors_detail': errors,
    })


@app.route('/api/sequences/<int:lead_id>')
def get_lead_sequences(lead_id):
    """Get all sequences for a lead"""
    sequences = get_sequences_for_lead(lead_id)
    return jsonify({
        'sequences': [serialize_sequence(s) for s in sequences],
    })


@app.route('/api/export', methods=['GET'])
def export_leads():
    """Export leads to CSV"""
    tier = request.args.get('tier', 'all')
    leads = get_all_leads()
    
    if tier != 'all':
        leads = [l for l in leads if l.tier.value == tier]
    
    # Create CSV
    output_path = f"export_{tier}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
    
    with open(output_path, 'w', newline='') as f:
        writer = csv.writer(f)
        writer.writerow([
            'First Name', 'Last Name', 'Email', 'LinkedIn', 'Title',
            'Company', 'Persona', 'Tier', 'Signal Score', 'Top Signal'
        ])
        
        for lead in leads:
            top_signal = lead.signals[0].description if lead.signals else ''
            writer.writerow([
                lead.first_name, lead.last_name, lead.email or '', lead.linkedin_url or '',
                lead.title, lead.company.name, lead.persona.value,
                lead.tier.value, lead.signal_score, top_signal
            ])
    
    return send_file(output_path, as_attachment=True)


# ── Helper Functions ──────────────────────────────────────────────────────────

def serialize_lead(lead):
    """Convert Lead model to dict"""
    return {
        'id': lead.id,
        'name': f"{lead.first_name} {lead.last_name}",
        'first_name': lead.first_name,
        'last_name': lead.last_name,
        'email': lead.email,
        'linkedin_url': lead.linkedin_url,
        'title': lead.title,
        'company': {
            'name': lead.company.name,
            'domain': lead.company.domain,
            'industry': lead.company.industry,
            'employee_count': lead.company.employee_count,
            'funding_stage': lead.company.funding_stage,
            'tech_stack': lead.company.tech_stack,
        },
        'persona': lead.persona.value,
        'tier': lead.tier.value,
        'signal_score': lead.signal_score,
        'signals': [
            {
                'type': s.type.value,
                'description': s.description,
                'date': s.date,
                'score': s.score,
            }
            for s in lead.signals
        ],
        'created_at': lead.created_at,
    }


def serialize_sequence(seq):
    """Convert Sequence model to dict"""
    return {
        'id': seq.id if hasattr(seq, 'id') else None,
        'lead_id': seq.lead_id,
        'tier': seq.tier.value,
        'persona': seq.persona.value,
        'status': seq.status,
        'messages': [
            {
                'channel': m.channel,
                'step': m.step,
                'subject': m.subject,
                'body': m.body,
            }
            for m in seq.messages
        ],
        'created_at': seq.created_at,
    }


if __name__ == '__main__':
    app.run(debug=True, port=5001)
