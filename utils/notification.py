"""
Notification Generator for TeleFlow AI.
Generates structured notification objects (no real email/SMS required).
"""

from dataclasses import dataclass, field
from datetime import datetime
from typing import List


@dataclass
class Notification:
    notification_type: str
    title: str
    message: str
    recipient: str
    timestamp: str = field(default_factory=lambda: datetime.now().strftime("%H:%M:%S"))
    icon: str = "🔔"


def build_routing_notification(ticket_id: str, department: str) -> Notification:
    return Notification(
        notification_type="Routing",
        title="Request Routed",
        message=f"Ticket {ticket_id} has been assigned to {department}.",
        recipient=department,
        icon="📤",
    )


def build_supervisor_alert(ticket_id: str, department: str) -> Notification:
    return Notification(
        notification_type="Supervisor Alert",
        title="⚠️ Critical Request – Immediate Attention",
        message=(
            f"Ticket {ticket_id} has been flagged as CRITICAL. "
            "Human review is required. Please escalate immediately."
        ),
        recipient=f"{department} Supervisor",
        icon="🚨",
    )


def build_followup_reminder(ticket_id: str, hours: int = 24) -> Notification:
    return Notification(
        notification_type="Follow-up Reminder",
        title="Follow-up Scheduled",
        message=f"A follow-up for ticket {ticket_id} is scheduled in {hours} hour(s).",
        recipient="Assigned Agent",
        icon="⏰",
    )


def build_human_review_notification(ticket_id: str, confidence: float) -> Notification:
    return Notification(
        notification_type="Human Review",
        title="Low Confidence – Manual Review Needed",
        message=(
            f"Ticket {ticket_id} was classified with {confidence:.0f}% confidence. "
            "This request requires human review before processing."
        ),
        recipient="Quality Assurance Team",
        icon="👁️",
    )


def build_confirmation(ticket_id: str, status: str) -> Notification:
    return Notification(
        notification_type="Confirmation",
        title="Request Logged Successfully",
        message=f"Ticket {ticket_id} has been created and is now {status}.",
        recipient="System",
        icon="✅",
    )


def notifications_to_strings(notifications: List[Notification]) -> List[str]:
    """Converts notification objects to human-readable strings for DB storage."""
    return [f"[{n.notification_type}] {n.title}: {n.message}" for n in notifications]
