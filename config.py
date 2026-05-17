"""
ICP Definition and Product Config.
Edit this file to match your product and target market.
"""

ICP = {
    "company": {
        "industries": ["B2B SaaS", "Sales Tech", "MarTech", "RevTech", "GTM Software"],
        "employee_range": (20, 500),
        "funding_stages": ["Series A", "Series B", "Series C"],
        "tech_stack_signals": [
            "Salesforce", "HubSpot", "Outreach", "Salesloft",
            "Apollo", "Clay", "LinkedIn Sales Navigator", "Gong",
        ],
    },
    "personas": {
        "CFO": {
            "titles": [
                "CFO", "Chief Financial Officer", "VP Finance",
                "Head of Finance", "VP of Finance",
            ],
            "pains": [
                "Difficult to measure ROI on sales tooling spend",
                "High CAC with no clear attribution to pipeline",
                "Sales headcount growing faster than revenue",
            ],
            "value_props": [
                "Reduce CAC 30–40% by targeting accounts already showing intent",
                "Full attribution from signal to closed deal",
                "Predictable pipeline from a systematic outbound motion",
            ],
            "tone": "data-driven, ROI-focused, no fluff",
            "cta": "30-minute pipeline ROI review",
        },
        "Champion": {
            "titles": [
                "RevOps Manager", "Head of RevOps", "VP Revenue Operations",
                "Sales Operations Manager", "Head of Sales Ops",
                "GTM Lead", "GTM Engineer", "Head of GTM",
                "Director of Revenue Operations",
            ],
            "pains": [
                "Manual list-building takes hours every week",
                "No signal-based triggering — outreach is always cold",
                "Disconnected tools creating data silos between teams",
            ],
            "value_props": [
                "Automate signal capture and sequence triggering end-to-end",
                "Replace manual research with AI-enriched, intent-scored leads",
                "One GTM workflow connecting signal → enrich → sequence → close",
            ],
            "tone": "peer-to-peer, tactical, show-don't-tell",
            "cta": "Live workflow walkthrough (20 min)",
        },
        "Technical Buyer": {
            "titles": [
                "CTO", "VP Engineering", "Head of Platform",
                "VP Product", "Head of Data", "VP of Engineering",
                "Chief Technology Officer",
            ],
            "pains": [
                "Maintaining custom data pipelines for sales enrichment is overhead",
                "Integration sprawl connecting every new sales tool",
                "Reliability concerns with AI-generated outreach at scale",
            ],
            "value_props": [
                "Pre-built connectors for Salesforce, HubSpot, Clay, Apollo",
                "API-first — build custom workflows on top of our signal layer",
                "Human-in-the-loop review before any message is sent",
            ],
            "tone": "precise, respect their time, no hype",
            "cta": "Technical architecture review (15 min)",
        },
        "End User": {
            "titles": [
                "Account Executive", "AE", "SDR", "BDR",
                "Sales Development Representative",
                "Business Development Representative",
                "Senior Account Executive",
            ],
            "pains": [
                "Spending 2+ hours daily on manual prospecting and research",
                "Generic sequences with <2% reply rates",
                "No context on why to reach out — every call feels cold",
            ],
            "value_props": [
                "Wake up to a prioritised hot list with the reason to reach out today",
                "First-line personalisation written for you from signal context",
                "Know exactly what triggered the signal before you dial",
            ],
            "tone": "empathetic, energetic, peer-level",
            "cta": "See your hot list in a 15-min demo",
        },
    },
}

PRODUCT = {
    "name": "SimplAI",
    "one_liner": "GTM automation that converts buying signals into booked meetings",
    "differentiators": [
        "Signal-first: triggers outreach from real intent data, not cold lists",
        "Multi-persona plays: simultaneous sequences to all 4 buyer types",
        "AI-native: Claude-powered personalisation at scale with human review",
    ],
}

SENDER = {
    "name": "Your Name",
    "title": "GTM Engineer",
    "company": "SimplAI",
    "linkedin": "https://linkedin.com/in/yourprofile",
    "email": "you@simplai.ai",
    "calendar": "https://cal.com/yourname",
}
