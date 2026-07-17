"""Researcher agent factories for debate-style bond strategy review."""

from .allocation_researcher import create_allocation_researcher
from .bearish_macro_researcher import create_bearish_macro_researcher
from .bullish_macro_researcher import create_bullish_macro_researcher
from .macro_debate_moderator import create_macro_debate_moderator
from .risk_researcher import create_risk_researcher

__all__ = [
    "create_allocation_researcher",
    "create_bearish_macro_researcher",
    "create_bullish_macro_researcher",
    "create_macro_debate_moderator",
    "create_risk_researcher",
]
