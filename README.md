# Outreach Agent

Signal-first B2B outreach automation. Converts buying signals into personalised multi-step sequences for every buyer persona — written by Claude.

![Python](https://img.shields.io/badge/python-3.9+-blue) ![Claude](https://img.shields.io/badge/powered%20by-Claude%20Opus%204.7-orange) ![License](https://img.shields.io/badge/license-MIT-green)

---

## How it works

Most outreach is cold. This agent starts with intent.

```
Signals (funding, hiring, job change, post engagement)
    ↓
Score + tier leads  →  HOT / WARM / COLD
    ↓
Classify persona    →  CFO / Champion / Technical Buyer / End User
    ↓
Claude writes       →  Email → LinkedIn → Break-up email
    ↓
Export to your sequencer (Outreach, Salesloft, HubSpot)
```

---

## Quick start

```bash
git clone https://github.com/shashank-meh/outreach-agent
cd outreach-agent

pip install -r requirements.txt
cp .env.example .env          # add your ANTHROPIC_API_KEY

# Web UI
python3 app.py                # → http://localhost:5000

# CLI
python3 main.py add-leads sample_leads.csv
python3 main.py generate --tier hot --limit 5
python3 main.py preview 1
python3 main.py export --format csv
```

### Docker

```bash
docker-compose up -d          # → http://localhost:5000
```

---

## The 4 GTM motions this covers

| Motion | Flow |
|---|---|
| **Outbound** | ICP list → Enrich → Score → Sequence → Close |
| **Signal-based** | Funding / hiring / job change → Tier 1 → Immediate play |
| **Social selling** | Post engagement / profile view → Warm sequence |
| **Inbound** | CSV upload → Qualify → Generate → Export |

---

## The 4 buyer personas

Every lead is classified into one of these before a message is written:

| Persona | Titles | What they care about |
|---|---|---|
| **CFO** | CFO, VP Finance | Pipeline ROI, CAC reduction, attribution |
| **Champion** | Head of RevOps, GTM Lead, Sales Ops | Workflow automation, less manual work |
| **Technical Buyer** | CTO, VP Engineering, Head of Data | Stack integration, API access, reliability |
| **End User** | AE, SDR, BDR | Hot lists, personalised first lines, context to call |

---

## Signal scoring

| Signal | Points | Tier |
|---|---|---|
| Funding round | 100 | |
| New hire (GTM role) | 80 | ≥80 = **HOT** |
| Job change | 70 | 40–79 = **WARM** |
| LinkedIn post | 50 | |
| Content engagement | 40 | <40 = **COLD** |
| Profile view | 30 | |
| Tech stack signal | 20 | |

---

## CSV format

```csv
first_name,last_name,email,linkedin_url,title,company,domain,industry,employees,funding_stage,tech_stack,signal
Sarah,Chen,sarah@co.com,https://linkedin.com/in/s,VP RevOps,Acme,acme.com,B2B SaaS,120,Series B,"Salesforce|Outreach",Raised Series B $20M last month
```

`tech_stack` is pipe-separated. `signal` is free text — the agent classifies it automatically.

---

## Project structure

```
outreach-agent/
├── app.py              # Flask web API (7 endpoints)
├── main.py             # CLI (add-leads, generate, show, preview, export)
├── config.py           # ICP definition — edit this for your product
├── copywriter.py       # Claude sequence generation with prompt caching
├── signals.py          # Signal scoring and tier assignment
├── personas.py         # Persona classification from job title
├── enrichment.py       # Lead enrichment (mock → swap for Apollo/Clearbit)
├── models.py           # Pydantic data models
├── storage.py          # SQLite CRM
├── templates/          # Web UI (Bootstrap 5)
├── static/             # CSS + JS
├── Dockerfile
├── docker-compose.yml
└── sample_leads.csv
```

---

## Customise for your product

Edit [`config.py`](config.py) — everything is in one place:

```python
PRODUCT = {
    "name": "Your Product",
    "one_liner": "...",
    "differentiators": [...],
}

SENDER = {
    "name": "Your Name",
    "title": "Your Title",
    "calendar": "https://cal.com/you",
}

ICP = {
    "personas": {
        "CFO": { "pains": [...], "value_props": [...] },
        ...
    }
}
```

---

## API endpoints

```
GET  /api/stats              Pipeline overview (total, hot, warm, cold)
GET  /api/leads              List leads — ?tier=hot&page=1
GET  /api/leads/<id>         Lead detail + sequences
POST /api/upload             Import CSV → enrich → score → classify
POST /api/generate           Generate sequences for a tier
GET  /api/sequences/<id>     Get sequences for a lead
GET  /api/export             Download as CSV — ?tier=hot
```

---

## Connecting real data

`enrichment.py` has labelled stubs for every provider:

| What | Swap with |
|---|---|
| Contact data | Apollo.io API, Hunter.io |
| Company data | Clearbit Enrichment |
| Funding signals | Crunchbase API |
| LinkedIn signals | LinkedIn Sales Navigator, PhantomBuster |
| Tech stack | BuiltWith, HG Insights |

The interface is the same (`Lead` in → `Lead` out) — just replace the mock blocks.

---

## Tech stack

- **AI** — Claude Opus 4.7 with adaptive thinking + prompt caching
- **Backend** — Python, Flask, SQLite
- **Frontend** — Bootstrap 5, Vanilla JS
- **CLI** — Click + Rich
- **Deploy** — Docker / docker-compose

---

## Built by

[Shashank Mehta](https://linkedin.com/in/shashank-mehta) — [@simplai.ai](https://simplai.ai)
