from models import Signal, SignalType, Tier
from typing import List

# Points per signal type — tune these to match your sales motion
SIGNAL_SCORES: dict[SignalType, int] = {
    SignalType.FUNDING_ROUND: 100,      # Just raised: move fast
    SignalType.NEW_HIRE: 80,            # Hiring GTM/RevOps: budget unlocked
    SignalType.JOB_CHANGE: 70,          # New exec: first 90 days is buying window
    SignalType.LINKEDIN_POST: 50,       # Posting about the pain: problem-aware
    SignalType.CONTENT_ENGAGEMENT: 40,  # Engaged with your content: interested
    SignalType.PROFILE_VIEW: 30,        # Looked at your profile: curious
    SignalType.TECH_STACK_SIGNAL: 20,   # Uses a competing/adjacent tool
    SignalType.NONE: 0,
}


def score_signals(signals: List[Signal]) -> tuple[int, Tier]:
    """Score a list of signals and return (total_score, tier)."""
    for s in signals:
        s.score = SIGNAL_SCORES.get(s.type, 0)

    total = sum(s.score for s in signals)

    if total >= 80:
        tier = Tier.HOT
    elif total >= 40:
        tier = Tier.WARM
    else:
        tier = Tier.COLD

    return total, tier
