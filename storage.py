import sqlite3
import json
from typing import List
from datetime import datetime

from models import Lead, Sequence, Message, Company, Signal, PersonaType, Tier, SignalType

DB_PATH = "outreach.db"


def init_db():
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("""
        CREATE TABLE IF NOT EXISTS leads (
            id                   INTEGER PRIMARY KEY AUTOINCREMENT,
            first_name           TEXT,
            last_name            TEXT,
            email                TEXT,
            linkedin_url         TEXT,
            title                TEXT,
            company_name         TEXT,
            company_domain       TEXT,
            company_industry     TEXT,
            company_size         INTEGER,
            company_funding_stage TEXT,
            company_funding_amount TEXT,
            company_tech_stack   TEXT,
            company_location     TEXT,
            persona              TEXT,
            signals              TEXT,
            tier                 TEXT,
            signal_score         INTEGER,
            notes                TEXT,
            created_at           TEXT
        )
    """)
    c.execute("""
        CREATE TABLE IF NOT EXISTS sequences (
            id         INTEGER PRIMARY KEY AUTOINCREMENT,
            lead_id    INTEGER,
            tier       TEXT,
            persona    TEXT,
            messages   TEXT,
            status     TEXT DEFAULT 'draft',
            created_at TEXT,
            FOREIGN KEY (lead_id) REFERENCES leads (id)
        )
    """)
    conn.commit()
    conn.close()


def save_lead(lead: Lead) -> int:
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("""
        INSERT INTO leads (
            first_name, last_name, email, linkedin_url, title,
            company_name, company_domain, company_industry, company_size,
            company_funding_stage, company_funding_amount, company_tech_stack,
            company_location, persona, signals, tier, signal_score, notes, created_at
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        lead.first_name, lead.last_name, lead.email, lead.linkedin_url, lead.title,
        lead.company.name, lead.company.domain, lead.company.industry,
        lead.company.employee_count, lead.company.funding_stage,
        lead.company.funding_amount,
        json.dumps(lead.company.tech_stack),
        lead.company.location,
        lead.persona.value,
        json.dumps([s.model_dump() for s in lead.signals]),
        lead.tier.value,
        lead.signal_score,
        lead.notes,
        datetime.now().isoformat(),
    ))
    lead_id = c.lastrowid
    conn.commit()
    conn.close()
    return lead_id


def save_sequence(sequence: Sequence):
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("""
        INSERT INTO sequences (lead_id, tier, persona, messages, status, created_at)
        VALUES (?, ?, ?, ?, ?, ?)
    """, (
        sequence.lead_id,
        sequence.tier.value,
        sequence.persona.value,
        json.dumps([m.model_dump() for m in sequence.messages]),
        sequence.status,
        datetime.now().isoformat(),
    ))
    conn.commit()
    conn.close()


def get_all_leads() -> List[Lead]:
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    c = conn.cursor()
    c.execute("SELECT * FROM leads ORDER BY signal_score DESC")
    rows = c.fetchall()
    conn.close()

    leads = []
    for row in rows:
        signals_data = json.loads(row["signals"] or "[]")
        signals = [Signal(**s) for s in signals_data]

        company = Company(
            name=row["company_name"],
            domain=row["company_domain"],
            industry=row["company_industry"],
            employee_count=row["company_size"],
            funding_stage=row["company_funding_stage"],
            funding_amount=row["company_funding_amount"],
            tech_stack=json.loads(row["company_tech_stack"] or "[]"),
            location=row["company_location"],
        )

        leads.append(Lead(
            id=row["id"],
            first_name=row["first_name"],
            last_name=row["last_name"],
            email=row["email"],
            linkedin_url=row["linkedin_url"],
            title=row["title"],
            company=company,
            persona=PersonaType(row["persona"]) if row["persona"] else PersonaType.UNKNOWN,
            signals=signals,
            tier=Tier(row["tier"]) if row["tier"] else Tier.COLD,
            signal_score=row["signal_score"] or 0,
            notes=row["notes"],
        ))

    return leads


def get_sequences_for_lead(lead_id: int) -> List[Sequence]:
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    c = conn.cursor()
    c.execute("SELECT * FROM sequences WHERE lead_id = ? ORDER BY created_at DESC", (lead_id,))
    rows = c.fetchall()
    conn.close()

    sequences = []
    for row in rows:
        messages_data = json.loads(row["messages"] or "[]")
        messages = [Message(**m) for m in messages_data]
        sequences.append(Sequence(
            lead_id=row["lead_id"],
            tier=Tier(row["tier"]),
            persona=PersonaType(row["persona"]),
            messages=messages,
            status=row["status"],
        ))

    return sequences


def get_lead_by_id(lead_id: int):
    """Get a single lead by ID"""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    c = conn.cursor()
    c.execute("SELECT * FROM leads WHERE id = ?", (lead_id,))
    row = c.fetchone()
    conn.close()

    if not row:
        return None

    signals_data = json.loads(row["signals"] or "[]")
    signals = [Signal(**s) for s in signals_data]

    company = Company(
        name=row["company_name"],
        domain=row["company_domain"],
        industry=row["company_industry"],
        employee_count=row["company_size"],
        funding_stage=row["company_funding_stage"],
        funding_amount=row["company_funding_amount"],
        tech_stack=json.loads(row["company_tech_stack"] or "[]"),
        location=row["company_location"],
    )

    return Lead(
        id=row["id"],
        first_name=row["first_name"],
        last_name=row["last_name"],
        email=row["email"],
        linkedin_url=row["linkedin_url"],
        title=row["title"],
        company=company,
        persona=PersonaType(row["persona"]) if row["persona"] else PersonaType.UNKNOWN,
        signals=signals,
        tier=Tier(row["tier"]) if row["tier"] else Tier.COLD,
        signal_score=row["signal_score"] or 0,
        notes=row["notes"],
    )


def get_sequence_by_id(sequence_id: int):
    """Get a single sequence by ID"""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    c = conn.cursor()
    c.execute("SELECT * FROM sequences WHERE id = ?", (sequence_id,))
    row = c.fetchone()
    conn.close()

    if not row:
        return None

    messages_data = json.loads(row["messages"] or "[]")
    messages = [Message(**m) for m in messages_data]
    return Sequence(
        lead_id=row["lead_id"],
        tier=Tier(row["tier"]),
        persona=PersonaType(row["persona"]),
        messages=messages,
        status=row["status"],
    )
