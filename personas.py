from models import PersonaType, Lead
from config import ICP


def classify_persona(lead: Lead) -> PersonaType:
    """Map a contact's title to one of the 4 buyer personas."""
    title_lower = lead.title.lower()

    # Exact match against configured title lists (case-insensitive)
    for persona_name, persona_config in ICP["personas"].items():
        for title_keyword in persona_config["titles"]:
            if title_keyword.lower() in title_lower:
                return PersonaType(persona_name)

    # Fuzzy keyword fallback
    cfo_keywords = ["cfo", "chief financial", "finance", "financial officer"]
    champion_keywords = ["revops", "revenue ops", "sales ops", "sales operations", "gtm", "growth ops"]
    technical_keywords = ["cto", "chief technology", "vp eng", "head of platform", "head of data"]
    end_user_keywords = ["account exec", "ae", " sdr", " bdr", "sales dev", "business dev", "quota"]

    if any(k in title_lower for k in cfo_keywords):
        return PersonaType.CFO
    if any(k in title_lower for k in champion_keywords):
        return PersonaType.CHAMPION
    if any(k in title_lower for k in technical_keywords):
        return PersonaType.TECHNICAL_BUYER
    if any(k in title_lower for k in end_user_keywords):
        return PersonaType.END_USER

    return PersonaType.UNKNOWN
