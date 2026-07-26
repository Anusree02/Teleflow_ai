"""
WorkflowResult dataclass for TeleFlow AI.
Structured return type used by all workflow handlers.
"""

from dataclasses import dataclass, field
from typing import List, Optional


@dataclass
class WorkflowResult:
    """
    Unified result object returned by every workflow.

    Maps directly to the 4 UI sections:
        actions       → ⚙️  Triggered Actions
        outputs       → 📨  Generated Outputs (routing, follow-up, confirmation)
        notifications → 🔔  Notification cards rendered in the UI
        status        → 📊  Request Summary
        department    → 📊  Request Summary
        follow_up     → 📊  Request Summary
    """
    actions:       List[str]       = field(default_factory=list)
    outputs:       List[str]       = field(default_factory=list)
    notifications: List            = field(default_factory=list)
    status:        str             = "Open"
    department:    str             = ""
    follow_up:     Optional[str]   = None
