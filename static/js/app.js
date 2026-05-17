// ── Global State ──────────────────────────────────────────────────────────────

let currentTier = 'all';
let currentPage = 1;
const itemsPerPage = 20;

// ── Initialization ────────────────────────────────────────────────────────────

document.addEventListener('DOMContentLoaded', function() {
    loadStats();
    loadLeads();
    setupDropzone();
    setupEventListeners();
    
    // Refresh stats every 10 seconds
    setInterval(loadStats, 10000);
});

// ── Event Listeners ───────────────────────────────────────────────────────────

function setupEventListeners() {
    // Dropzone click
    const dropzone = document.getElementById('dropzone');
    const fileInput = document.getElementById('csvFile');

    if (dropzone) {
        dropzone.addEventListener('click', function() {
            if (fileInput) {
                fileInput.click();
            }
        });
    }

    // File selection
    if (fileInput) {
        fileInput.addEventListener('change', function() {
            if (this.files && this.files.length > 0) {
                document.getElementById('importBtn').disabled = false;
                document.getElementById('dropzone').innerHTML = `
                    <i class="bi bi-check-circle text-success"></i>
                    <h6>${this.files[0].name}</h6>
                    <small class="text-muted">Ready to import</small>
                `;
            }
        });
    }
}

function setupDropzone() {
    const dropzone = document.getElementById('dropzone');
    const fileInput = document.getElementById('csvFile');

    ['dragenter', 'dragover', 'dragleave', 'drop'].forEach(eventName => {
        dropzone.addEventListener(eventName, preventDefaults, false);
    });

    ['dragenter', 'dragover'].forEach(eventName => {
        dropzone.addEventListener(eventName, () => {
            dropzone.classList.add('active');
        });
    });

    ['dragleave', 'drop'].forEach(eventName => {
        dropzone.addEventListener(eventName, () => {
            dropzone.classList.remove('active');
        });
    });

    dropzone.addEventListener('drop', (e) => {
        const dt = e.dataTransfer;
        const files = dt.files;
        fileInput.files = files;
        fileInput.dispatchEvent(new Event('change'));
    });
}

function preventDefaults(e) {
    e.preventDefault();
    e.stopPropagation();
}

// ── API Calls ──────────────────────────────────────────────────────────────────

async function loadStats() {
    try {
        const response = await fetch('/api/stats');
        const data = await response.json();
        
        document.getElementById('stat-total').textContent = data.total;
        document.getElementById('stat-hot').textContent = data.hot;
        document.getElementById('stat-warm').textContent = data.warm;
        document.getElementById('stat-cold').textContent = data.cold;
    } catch (error) {
        console.error('Error loading stats:', error);
    }
}

async function loadLeads(page = 1) {
    try {
        const response = await fetch(`/api/leads?tier=${currentTier}&page=${page}&per_page=${itemsPerPage}`);
        const data = await response.json();
        
        renderLeadsTable(data.leads);
        renderPagination(data);
        currentPage = page;
    } catch (error) {
        console.error('Error loading leads:', error);
        showAlert('Error loading leads', 'danger');
    }
}

async function importLeads() {
    const fileInput = document.getElementById('csvFile');
    if (!fileInput) {
        showAlert('File input element not found', 'danger');
        return;
    }

    const file = fileInput.files[0];

    if (!file) {
        showAlert('Please select a file', 'warning');
        return;
    }

    const formData = new FormData();
    formData.append('file', file);

    const importBtn = document.getElementById('importBtn');
    importBtn.disabled = true;
    importBtn.innerHTML = '<i class="bi bi-hourglass-split"></i> Importing...';

    try {
        const response = await fetch('/api/upload', {
            method: 'POST',
            body: formData
        });
        
        if (!response.ok) {
            const errorData = await response.json();
            showAlert(errorData.error || `Upload failed with status ${response.status}`, 'danger');
            importBtn.disabled = false;
            importBtn.innerHTML = '<i class="bi bi-upload"></i> Import';
            return;
        }
        
        const data = await response.json();

        if (data.success) {
            showAlert(
                `<strong>Success!</strong> Imported ${data.imported} leads`,
                'success'
            );
            
            // Show import results
            const results = document.getElementById('importResults');
            results.innerHTML = `
                <div class="alert alert-success">
                    <h6><i class="bi bi-check-circle"></i> Import Complete</h6>
                    <p class="mb-0">${data.imported} leads successfully imported and scored.</p>
                </div>
                <div class="mt-3">
                    <button class="btn btn-primary" onclick="location.href='#leads'">
                        View Leads
                    </button>
                </div>
            `;
            
            // Reset form
            fileInput.value = '';
            importBtn.innerHTML = '<i class="bi bi-upload"></i> Import';
            importBtn.disabled = true;
            document.getElementById('dropzone').innerHTML = `
                <div class="dropzone-content">
                    <i class="bi bi-cloud-arrow-up"></i>
                    <h6>Drop your CSV here or click to select</h6>
                    <small class="text-muted">Max file size: 16 MB</small>
                </div>
            `;
            
            // Refresh leads
            setTimeout(() => {
                loadStats();
                loadLeads();
            }, 500);
        } else {
            showAlert(data.error || 'Import failed', 'danger');
        }
    } catch (error) {
        console.error('Error importing:', error);
        showAlert(`Error uploading file: ${error.message}`, 'danger');
    } finally {
        importBtn.disabled = false;
        importBtn.innerHTML = '<i class="bi bi-upload"></i> Import';
    }
}

async function startGenerate() {
    const tier = document.getElementById('genTier').value;
    const limit = parseInt(document.getElementById('genLimit').value);

    const btn = event.target;
    btn.disabled = true;
    btn.innerHTML = '<i class="bi bi-hourglass-split"></i> Generating...';

    const statusDiv = document.getElementById('generateStatus');
    statusDiv.innerHTML = '<div class="alert alert-info">Generating sequences...</div>';

    try {
        const response = await fetch('/api/generate', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({
                tier: tier,
                limit: limit
            })
        });
        const data = await response.json();

        if (data.generated > 0) {
            statusDiv.innerHTML = `
                <div class="alert alert-success">
                    <strong>Success!</strong> Generated ${data.generated} sequences.
                    ${data.errors > 0 ? `<br><small>${data.errors} failed.</small>` : ''}
                </div>
            `;
        } else {
            statusDiv.innerHTML = `
                <div class="alert alert-warning">
                    ${data.error || 'No sequences generated.'}
                </div>
            `;
        }

        setTimeout(() => {
            const modal = bootstrap.Modal.getInstance(document.getElementById('generateModal'));
            modal.hide();
            loadLeads();
        }, 1500);
    } catch (error) {
        console.error('Error generating:', error);
        statusDiv.innerHTML = '<div class="alert alert-danger">Error generating sequences</div>';
    } finally {
        btn.disabled = false;
        btn.innerHTML = '<i class="bi bi-lightning-charge"></i> Generate';
    }
}

async function viewLead(leadId) {
    const modal = new bootstrap.Modal(document.getElementById('leadModal'));
    const body = document.getElementById('leadModalBody');
    
    try {
        const response = await fetch(`/api/leads/${leadId}`);
        const data = await response.json();
        const lead = data.lead;

        document.getElementById('leadModalTitle').textContent = lead.name;

        body.innerHTML = `
            <div class="row mb-3">
                <div class="col-md-6">
                    <h6 class="text-muted mb-2">Contact Info</h6>
                    <p class="mb-1"><strong>${lead.title}</strong></p>
                    <p class="mb-1 text-muted">${lead.company.name}</p>
                    ${lead.email ? `<p class="mb-1"><small>${lead.email}</small></p>` : ''}
                    ${lead.linkedin_url ? `<p><small><a href="${lead.linkedin_url}" target="_blank">LinkedIn</a></small></p>` : ''}
                </div>
                <div class="col-md-6">
                    <h6 class="text-muted mb-2">Scoring</h6>
                    <p class="mb-1"><strong>Tier:</strong> <span class="tier-badge tier-${lead.tier}">${lead.tier}</span></p>
                    <p class="mb-1"><strong>Persona:</strong> ${lead.persona}</p>
                    <p class="mb-1"><strong>Signal Score:</strong> ${lead.signal_score}</p>
                </div>
            </div>

            <div class="mb-3">
                <h6 class="text-muted mb-2">Company Info</h6>
                <ul class="list-unstyled small">
                    ${lead.company.domain ? `<li><strong>Domain:</strong> ${lead.company.domain}</li>` : ''}
                    ${lead.company.industry ? `<li><strong>Industry:</strong> ${lead.company.industry}</li>` : ''}
                    ${lead.company.employee_count ? `<li><strong>Employees:</strong> ${lead.company.employee_count}</li>` : ''}
                    ${lead.company.funding_stage ? `<li><strong>Funding:</strong> ${lead.company.funding_stage}</li>` : ''}
                    ${lead.company.tech_stack && lead.company.tech_stack.length ? `<li><strong>Tech Stack:</strong> ${lead.company.tech_stack.join(', ')}</li>` : ''}
                </ul>
            </div>

            ${lead.signals && lead.signals.length ? `
                <div class="mb-3">
                    <h6 class="text-muted mb-2">Signals</h6>
                    <div>
                        ${lead.signals.map(s => `
                            <div class="signal-tag">
                                <strong>${s.type.replace('_', ' ')}</strong>: ${s.description.substring(0, 40)}...
                            </div>
                        `).join('')}
                    </div>
                </div>
            ` : ''}

            ${data.sequences && data.sequences.length ? `
                <div>
                    <h6 class="text-muted mb-2">Sequences</h6>
                    ${data.sequences.map((seq, idx) => `
                        <div class="card mb-2">
                            <div class="card-body py-2">
                                <div class="d-flex justify-content-between align-items-center">
                                    <div>
                                        <small class="text-muted">Sequence ${idx + 1}</small>
                                        <p class="mb-0"><strong>${seq.messages.length} messages</strong></p>
                                    </div>
                                    <span class="badge bg-success">${seq.status}</span>
                                </div>
                            </div>
                        </div>
                    `).join('')}
                </div>
            ` : `
                <div class="alert alert-info py-2">
                    <small>No sequences yet. <a href="#" data-bs-dismiss="modal" onclick="event.preventDefault()">Generate one</a>?</small>
                </div>
            `}
        `;
    } catch (error) {
        console.error('Error loading lead:', error);
        body.innerHTML = '<div class="alert alert-danger">Error loading lead details</div>';
    }

    modal.show();
}

function exportLeads() {
    const tier = currentTier === 'all' ? 'all' : currentTier;
    window.location.href = `/api/export?tier=${tier}`;
}

// ── UI Rendering ──────────────────────────────────────────────────────────────

function filterLeads(tier) {
    currentTier = tier;
    currentPage = 1;
    
    // Update tabs
    document.querySelectorAll('.nav-tabs .nav-link').forEach(link => {
        link.classList.remove('active');
    });
    event.target.classList.add('active');
    
    loadLeads();
}

function renderLeadsTable(leads) {
    const tbody = document.getElementById('leads-table');
    
    if (leads.length === 0) {
        tbody.innerHTML = `
            <tr>
                <td colspan="8" class="text-center text-muted py-4">
                    <i class="bi bi-inbox"></i> No leads found
                </td>
            </tr>
        `;
        return;
    }

    tbody.innerHTML = leads.map(lead => `
        <tr onclick="viewLead(${lead.id})" style="cursor: pointer;">
            <td>
                <span class="tier-badge tier-${lead.tier}">
                    <i class="bi bi-${lead.tier === 'hot' ? 'fire' : lead.tier === 'warm' ? 'sun' : 'snow'}"></i>
                    ${lead.tier}
                </span>
            </td>
            <td><strong>${lead.name}</strong></td>
            <td>${lead.title}</td>
            <td>${lead.company.name}</td>
            <td><small>${lead.persona}</small></td>
            <td><strong>${lead.signal_score}</strong></td>
            <td>
                ${lead.signals && lead.signals.length > 0 ? `
                    <small class="text-muted">${lead.signals[0].type.replace('_', ' ')}</small>
                ` : '—'}
            </td>
            <td>
                <button class="btn btn-sm btn-outline-primary" onclick="viewLead(${lead.id}); event.stopPropagation();">
                    <i class="bi bi-eye"></i>
                </button>
            </td>
        </tr>
    `).join('');
}

function renderPagination(data) {
    const nav = document.getElementById('pagination');
    
    if (data.pages <= 1) {
        nav.innerHTML = '';
        return;
    }

    let html = '<nav><ul class="pagination justify-content-center">';

    if (data.page > 1) {
        html += `<li class="page-item"><a class="page-link" href="#" onclick="loadLeads(1); event.preventDefault();">First</a></li>`;
        html += `<li class="page-item"><a class="page-link" href="#" onclick="loadLeads(${data.page - 1}); event.preventDefault();">Previous</a></li>`;
    }

    for (let i = Math.max(1, data.page - 2); i <= Math.min(data.pages, data.page + 2); i++) {
        if (i === data.page) {
            html += `<li class="page-item active"><span class="page-link">${i}</span></li>`;
        } else {
            html += `<li class="page-item"><a class="page-link" href="#" onclick="loadLeads(${i}); event.preventDefault();">${i}</a></li>`;
        }
    }

    if (data.page < data.pages) {
        html += `<li class="page-item"><a class="page-link" href="#" onclick="loadLeads(${data.page + 1}); event.preventDefault();">Next</a></li>`;
        html += `<li class="page-item"><a class="page-link" href="#" onclick="loadLeads(${data.pages}); event.preventDefault();">Last</a></li>`;
    }

    html += '</ul></nav>';
    nav.innerHTML = html;
}

// ── Utilities ──────────────────────────────────────────────────────────────────

function showAlert(message, type = 'info') {
    const alertDiv = document.createElement('div');
    alertDiv.className = `alert alert-${type} alert-dismissible fade show`;
    alertDiv.setAttribute('role', 'alert');
    alertDiv.innerHTML = `
        ${message}
        <button type="button" class="btn-close" data-bs-dismiss="alert"></button>
    `;
    
    // Insert at top of first major section
    const dashboard = document.getElementById('dashboard');
    if (dashboard) {
        dashboard.insertBefore(alertDiv, dashboard.firstChild);
    }
    
    // Auto-dismiss after 5 seconds
    setTimeout(() => {
        alertDiv.remove();
    }, 5000);
}
