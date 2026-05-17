"""
Enrichment service.

Mock implementation included — replace the API calls below with real providers:
  - Contact data:    Apollo.io API, Hunter.io
  - Company data:    Clearbit Enrichment, Crunchbase API
  - Funding signals: Crunchbase, PitchBook, Tracxn
  - LinkedIn:        LinkedIn Sales Navigator, PhantomBuster
  - Tech stack:      BuiltWith, G2, HG Insights
"""
import random
from datetime import datetime, timedelta
from models import Lead, Signal, SignalType, Company


MOCK_TECH_STACKS = [
    ["Salesforce", "Outreach", "ZoomInfo"],
    ["HubSpot", "Apollo.io", "Gong"],
    ["Salesforce", "Salesloft", "Clearbit", "Slack"],
    ["HubSpot", "Outreach", "LinkedIn Sales Navigator"],
    ["Salesforce", "Clay", "Apollo.io", "Gong"],
]


def enrich_lead(lead: Lead) -> Lead:
    """
    Enrich a lead with additional signals and company data.

    PRODUCTION: Replace each section with real API calls.
    The interface (Lead in → Lead out) stays the same.
    """
    existing_types = {s.type for s in lead.signals}
    signals = list(lead.signals)

    # --- Mock: assign tech stack if missing ---
    # PRODUCTION: Clearbit Enrichment / BuiltWith API
    if not lead.company.tech_stack:
        lead.company.tech_stack = random.choice(MOCK_TECH_STACKS)

    # --- Mock: funding signal ---
    # PRODUCTION: Crunchbase API — check /organizations/{domain}/funding_rounds
    if (
        SignalType.FUNDING_ROUND not in existing_types
        and lead.company.funding_stage
        and "series" in (lead.company.funding_stage or "").lower()
    ):
        days_ago = random.randint(7, 45)
        signals.append(Signal(
            type=SignalType.FUNDING_ROUND,
            description=f"Raised {lead.company.funding_stage} approx. {days_ago} days ago",
            date=(datetime.now() - timedelta(days=days_ago)).strftime("%Y-%m-%d"),
        ))

    # --- Mock: hiring signal for growth-stage companies ---
    # PRODUCTION: LinkedIn Jobs API / Indeed scraper / Greenhouse/Lever job boards
    if (
        SignalType.NEW_HIRE not in existing_types
        and lead.company.employee_count
        and 30 <= lead.company.employee_count <= 300
    ):
        signals.append(Signal(
            type=SignalType.NEW_HIRE,
            description="Actively hiring GTM/RevOps roles (3–5 open headcount)",
        ))

    lead.signals = signals
    return lead


def enrich_from_csv_row(row: dict) -> Lead:
    """
    Parse a CSV row into a Lead object.

    Expected CSV columns (all optional except first_name, last_name, title, company):
      first_name, last_name, email, linkedin_url, title,
      company, domain, industry, employees, funding_stage,
      tech_stack (pipe-separated), signal (free text)
    """
    emp_raw = row.get("employees", "").strip()
    employee_count = int(emp_raw) if emp_raw and emp_raw.isdigit() else None

    company = Company(
        name=row.get("company", "").strip(),
        domain=row.get("domain", "").strip() or None,
        industry=row.get("industry", "B2B SaaS").strip() or None,
        employee_count=employee_count,
        funding_stage=row.get("funding_stage", "").strip() or None,
        tech_stack=[t.strip() for t in row.get("tech_stack", "").split("|") if t.strip()],
    )

    # Parse signal column into a typed Signal if provided
    signals: list[Signal] = []
    signal_text = row.get("signal", "").strip()
    if signal_text:
        sig_lower = signal_text.lower()
        if any(k in sig_lower for k in ["funding", "raised", "series", "round"]):
            signals.append(Signal(type=SignalType.FUNDING_ROUND, description=signal_text))
        elif any(k in sig_lower for k in ["hire", "hiring", "headcount", "new role"]):
            signals.append(Signal(type=SignalType.NEW_HIRE, description=signal_text))
        elif any(k in sig_lower for k in ["job change", "joined", "started", "moved to"]):
            signals.append(Signal(type=SignalType.JOB_CHANGE, description=signal_text))
        elif any(k in sig_lower for k in ["post", "linkedin", "wrote", "published"]):
            signals.append(Signal(type=SignalType.LINKEDIN_POST, description=signal_text))
        elif any(k in sig_lower for k in ["viewed", "profile view"]):
            signals.append(Signal(type=SignalType.PROFILE_VIEW, description=signal_text))
        else:
            signals.append(Signal(type=SignalType.CONTENT_ENGAGEMENT, description=signal_text))

    return Lead(
        first_name=row.get("first_name", "").strip(),
        last_name=row.get("last_name", "").strip(),
        email=row.get("email", "").strip() or None,
        linkedin_url=row.get("linkedin_url", "").strip() or None,
        title=row.get("title", "").strip(),
        company=company,
        signals=signals,
    )
