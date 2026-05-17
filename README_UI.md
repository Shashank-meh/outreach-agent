# Outreach Agent UI

A modern web interface for the Outreach Agent - signal-first B2B outreach automation.

## Features

- 📊 **Dashboard** - Real-time pipeline overview with Hot/Warm/Cold lead counts
- 📈 **Lead Management** - Browse, filter, and analyze leads by tier
- 🚀 **Sequence Generation** - AI-powered outreach sequence creation using Claude
- 📤 **Import Leads** - Drag-and-drop CSV upload with automatic enrichment and scoring
- 📥 **Export Pipeline** - Download leads as CSV for external tools
- 🎯 **Smart Scoring** - Automatic lead scoring based on signals and engagement

## Setup

### Prerequisites
- Python 3.9+
- pip package manager

### Installation

1. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

2. **Set up environment variables:**
   Create a `.env` file in the project root with your Anthropic API key:
   ```bash
   ANTHROPIC_API_KEY=sk-...
   ```

3. **Initialize the database:**
   The database is initialized automatically when the app starts.

### Running the Application

**Start the web server:**
```bash
python app.py
```

The UI will be available at: **http://localhost:5000**

## Usage

### Dashboard
- View key metrics: Total leads, Hot/Warm/Cold breakdown
- Quick-access buttons for common actions
- Real-time stats refresh

### Importing Leads
1. Navigate to the **Import** section
2. Drag and drop a CSV file or click to select
3. The app will:
   - Enrich lead data from available sources
   - Classify buyer personas
   - Score leads based on signals
   - Categorize into Hot/Warm/Cold tiers

**Required CSV Columns:**
- `first_name` - Person's first name
- `last_name` - Person's last name
- `email` - Email address
- `linkedin_url` - LinkedIn profile URL
- `title` - Job title
- `company` - Company name
- `company_domain` - Company domain/website
- `company_industry` - Industry classification

**Optional Columns:**
- `company_location` - Geographic location
- Additional company or signal data

### Viewing Leads
1. Go to **Leads** section
2. Filter by tier: All, Hot, Warm, or Cold
3. Click on any lead to see:
   - Full contact details
   - Company information
   - Detected signals
   - Generated sequences

### Generating Sequences
1. Click **Generate Sequences** button
2. Select tier (Hot/Warm/Cold/All)
3. Set limit on number of leads
4. Click **Generate**

The system will create personalized multi-step outreach sequences with:
- Email subject lines and bodies
- LinkedIn messages
- Persona-specific messaging
- Signal-aware context

### Exporting Data
1. Use **Export Pipeline** to download current leads as CSV
2. Apply tier filters before exporting for targeted lists
3. CSV includes score, persona, and top signal info

## API Endpoints

### Statistics
- `GET /api/stats` - Get pipeline overview stats

### Leads
- `GET /api/leads` - List leads (supports `?tier=hot|warm|cold|all` and pagination)
- `GET /api/leads/<id>` - Get detailed lead info with sequences

### Import/Export
- `POST /api/upload` - Upload and import CSV file
- `GET /api/export` - Download leads as CSV

### Generation
- `POST /api/generate` - Generate sequences for leads

## Troubleshooting

### Port Already in Use
If port 5000 is already in use, modify the last line in `app.py`:
```python
if __name__ == '__main__':
    app.run(debug=True, port=5001)  # Change 5000 to another port
```

### Database Issues
To reset the database:
```bash
rm outreach.db
python app.py
```

### API Key Issues
- Ensure `ANTHROPIC_API_KEY` is set in `.env`
- Check API key is valid and has available credits
- See error logs for detailed API issues

## Architecture

- **Backend**: Flask + Python
- **Database**: SQLite
- **Frontend**: Bootstrap 5 + Vanilla JavaScript
- **API**: RESTful JSON endpoints
- **AI**: Claude API with prompt caching for performance

## File Structure

```
.
├── app.py                 # Flask application & API
├── templates/
│   └── index.html        # Main UI template
├── static/
│   ├── css/
│   │   └── style.css     # Custom styling
│   └── js/
│       └── app.js        # Frontend logic
├── models.py             # Data models
├── storage.py            # Database operations
├── copywriter.py         # AI sequence generation
├── enrichment.py         # Lead enrichment
├── signals.py            # Signal scoring
├── personas.py           # Persona classification
├── main.py              # CLI interface
└── requirements.txt     # Python dependencies
```

## Performance Tips

1. **Generate in batches** - Process 10-20 leads at a time for faster generation
2. **Use tier filtering** - Generate sequences for High-value leads first
3. **Cache benefits** - After first run, sequence generation uses cached prompts for ~20% cost reduction

## Future Enhancements

- Real-time sequence preview
- Bulk lead actions
- Campaign management and tracking
- Lead activity timeline
- CRM integrations
- A/B testing capabilities
- Custom workflow automation

## Support

For issues or questions, check the terminal logs for detailed error messages.

---

Built with ❤️ for modern B2B sales teams
