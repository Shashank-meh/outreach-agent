"""
Claude-powered message generation.

Uses:
- claude-opus-4-7 with adaptive thinking
- Prompt caching on the ICP/persona definitions (stable content)
- Streaming for non-blocking generation
"""
import json
import re
import anthropic
from models import Lead, Message, PersonaType
from config import ICP, PRODUCT, SENDER
from typing import List

client = anthropic.Anthropic()

# ── Stable system prompt (will be cached) ─────────────────────────────────────
# Keep this frozen. Any change invalidates the cache.
_personas_block = "\n\n".join(
    f"### {name}\n"
    f"Pains: {'; '.join(p['pains'])}\n"
    f"Value props: {'; '.join(p['value_props'])}\n"
    f"Tone: {p['tone']}\n"
    f"CTA: {p['cta']}"
    for name, p in ICP["personas"].items()
)

SYSTEM_PROMPT = f"""You are an expert B2B outreach copywriter specialising in GTM and sales automation.

## Product
{PRODUCT['name']}: {PRODUCT['one_liner']}
Differentiators:
{chr(10).join(f'- {d}' for d in PRODUCT['differentiators'])}

## Sender
{SENDER['name']} | {SENDER['title']} at {SENDER['company']}
Email: {SENDER['email']}  |  LinkedIn: {SENDER['linkedin']}  |  Calendar: {SENDER['calendar']}

## The 4 Buyer Personas

{_personas_block}

## Writing Rules
1. Subject lines: 3-7 words, no clickbait, no question marks
2. Email body: 50-80 words. Open with the signal or a specific observation. No preamble.
3. LinkedIn message: ≤300 chars. Conversational. No pitch — just earn the connection.
4. Step 3 email: short break-up. Different angle. One sentence CTA.
5. Forbidden openers: "I hope this finds you well", "quick question", "just checking in", "circle back"
6. Always reference the signal when one exists — it's your reason to reach out TODAY
7. Sound human, not automated. No em-dashes. No "I wanted to reach out."
8. Include {SENDER['calendar']} in every email CTA.
"""


def generate_sequence(lead: Lead) -> List[Message]:
    """Generate a 3-step outreach sequence (email → LinkedIn → email) for a lead."""

    persona_key = lead.persona.value if lead.persona != PersonaType.UNKNOWN else "Champion"
    persona_config = ICP["personas"].get(persona_key, ICP["personas"]["Champion"])

    signal_lines = "\n".join(
        f"- [{s.type.value}] {s.description}" + (f" ({s.date})" if s.date else "")
        for s in lead.signals
    ) if lead.signals else "None detected — treat as cold outbound."

    top_signal = lead.signals[0].description if lead.signals else "none"

    user_prompt = f"""Generate a 3-step outreach sequence for this lead.

## Lead Details
Name: {lead.first_name} {lead.last_name}
Title: {lead.title}
Company: {lead.company.name} ({lead.company.industry or 'B2B SaaS'})
Size: {lead.company.employee_count or 'unknown'} employees
Funding: {lead.company.funding_stage or 'unknown'}
Tech stack: {', '.join(lead.company.tech_stack) if lead.company.tech_stack else 'unknown'}
Tier: {lead.tier.value.upper()}
Persona: {persona_key}

## Active Signals
{signal_lines}

## Your Task
Write exactly 3 messages as a JSON array (no markdown, no explanation — raw JSON only):

[
  {{
    "step": 1,
    "channel": "email",
    "subject": "...",
    "body": "..."
  }},
  {{
    "step": 2,
    "channel": "linkedin",
    "body": "..."
  }},
  {{
    "step": 3,
    "channel": "email",
    "subject": "...",
    "body": "..."
  }}
]

Sequence brief:
- Step 1 (email): Lead with "{top_signal}". Tie it to {lead.first_name}'s specific pain as {persona_key}. End with calendar CTA.
- Step 2 (LinkedIn): Reference the email lightly. Keep under 300 chars. No pitch.
- Step 3 (email): Break-up. Completely different angle. 3–4 sentences max.
"""

    with client.messages.stream(
        model="claude-opus-4-7",
        max_tokens=2000,
        thinking={"type": "adaptive"},
        output_config={"effort": "high"},
        system=[{
            "type": "text",
            "text": SYSTEM_PROMPT,
            "cache_control": {"type": "ephemeral"},  # Cache stable ICP/persona context
        }],
        messages=[{"role": "user", "content": user_prompt}],
    ) as stream:
        response = stream.get_final_message()

    text = next(b.text for b in response.content if b.type == "text")

    # Extract JSON array from response
    match = re.search(r"\[.*\]", text, re.DOTALL)
    if not match:
        raise ValueError(f"Could not parse JSON from Claude response:\n{text[:400]}")

    messages_data = json.loads(match.group())

    return [
        Message(
            lead_id=lead.id,
            channel=m["channel"],
            step=m["step"],
            subject=m.get("subject"),
            body=m["body"],
            persona=lead.persona,
            signal_context=signal_lines,
        )
        for m in messages_data
    ]
