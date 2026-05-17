from pydantic import BaseModel, Field
from typing import Optional, List
from enum import Enum


class SignalType(str, Enum):
    FUNDING_ROUND = "funding_round"
    NEW_HIRE = "new_hire"
    JOB_CHANGE = "job_change"
    LINKEDIN_POST = "linkedin_post"
    PROFILE_VIEW = "profile_view"
    CONTENT_ENGAGEMENT = "content_engagement"
    TECH_STACK_SIGNAL = "tech_stack_signal"
    NONE = "none"


class Tier(str, Enum):
    HOT = "hot"    # Score ≥80: act today
    WARM = "warm"  # Score 40–79: this week
    COLD = "cold"  # Score <40: sequence


class PersonaType(str, Enum):
    CFO = "CFO"
    CHAMPION = "Champion"
    TECHNICAL_BUYER = "Technical Buyer"
    END_USER = "End User"
    UNKNOWN = "Unknown"


class Signal(BaseModel):
    type: SignalType
    description: str
    date: Optional[str] = None
    score: int = 0


class Company(BaseModel):
    name: str
    domain: Optional[str] = None
    industry: Optional[str] = None
    employee_count: Optional[int] = None
    funding_stage: Optional[str] = None
    funding_amount: Optional[str] = None
    tech_stack: List[str] = Field(default_factory=list)
    location: Optional[str] = None


class Lead(BaseModel):
    id: Optional[int] = None
    first_name: str
    last_name: str
    email: Optional[str] = None
    linkedin_url: Optional[str] = None
    title: str
    company: Company
    persona: PersonaType = PersonaType.UNKNOWN
    signals: List[Signal] = Field(default_factory=list)
    tier: Tier = Tier.COLD
    signal_score: int = 0
    notes: Optional[str] = None
    created_at: Optional[str] = None


class Message(BaseModel):
    lead_id: Optional[int] = None
    channel: str  # "email" or "linkedin"
    step: int
    subject: Optional[str] = None
    body: str
    persona: PersonaType = PersonaType.UNKNOWN
    signal_context: Optional[str] = None


class Sequence(BaseModel):
    lead_id: int
    tier: Tier
    persona: PersonaType
    messages: List[Message] = Field(default_factory=list)
    status: str = "draft"
    created_at: Optional[str] = None
