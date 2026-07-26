"""
Technical Support Workflow for TeleFlow AI.
Handles Low / Medium / High urgency technical requests.
Critical urgency is routed to escalation.py by the workflow engine.
"""

from utils.notification import (
    build_routing_notification,
    build_followup_reminder,
    build_confirmation,
)
from utils.audit import log_action
from workflow.constants import Urgency, Department, Status
from workflow.result import WorkflowResult

# ── Department for this workflow ───────────────────────────────────────────────
DEPARTMENT = Department.TECHNICAL

# ── Configurable follow-up rules ──────────────────────────────────────────────
FOLLOWUP_HOURS = {
    Urgency.LOW:    None,
    Urgency.MEDIUM: None,
    Urgency.HIGH:   2,
}


def run_technical_workflow(ticket_id: str, urgency: str) -> WorkflowResult:
    """
    Execute the Technical Support workflow for Low / Medium / High urgency.

    Args:
        ticket_id: Pre-generated ticket ID from the workflow engine.
        urgency:   Urgency string from Gemini (Low / Medium / High).

    Returns:
        WorkflowResult with actions, outputs, notifications, status, department.
    """
    result = WorkflowResult(department=DEPARTMENT, status=Status.OPEN)

    # ── Route notification ─────────────────────────────────────────────────────
    routing = build_routing_notification(ticket_id, DEPARTMENT)
    result.notifications.append(routing)
    result.outputs.append(f"📤 Routing Notification → {DEPARTMENT}")
    log_action(ticket_id, "Request Routed",
               f"Technical support request routed to {DEPARTMENT}.")

    # ── Urgency-specific actions ───────────────────────────────────────────────
    if urgency == Urgency.LOW:
        result.actions.append("📖 Troubleshooting Guide Sent to Customer")
        log_action(ticket_id, "Troubleshooting Guide Sent",
                   "Self-service troubleshooting guide delivered.")

        result.actions.append("💡 Self-Diagnostic Checklist Provided")
        log_action(ticket_id, "Checklist Provided",
                   "Diagnostic checklist sent to customer.")

        result.actions.append(f"📤 Routed to {DEPARTMENT}")
        result.outputs.append("📖 Troubleshooting Guide + Self-Diagnostic Checklist Sent")

    elif urgency == Urgency.MEDIUM:
        result.actions.append("🎫 Technical Ticket Registered")
        log_action(ticket_id, "Ticket Registered",
                   f"Medium priority technical ticket {ticket_id} registered.")

        result.actions.append(f"📋 Added to {DEPARTMENT} Queue")
        log_action(ticket_id, "Added to Queue",
                   "Ticket placed in technical support queue.")

        result.actions.append(f"📤 Routed to {DEPARTMENT}")
        result.outputs.append(f"🎫 Technical Ticket {ticket_id} Registered and Queued")

    elif urgency == Urgency.HIGH:
        result.actions.append("🔴 Priority Technical Ticket Registered")
        log_action(ticket_id, "Priority Ticket Registered",
                   f"High priority technical ticket {ticket_id} registered.")

        result.actions.append("🔧 Technician Visit Scheduled")
        log_action(ticket_id, "Technician Scheduled",
                   "Field technician assigned and visit scheduled.")

        hours = FOLLOWUP_HOURS[Urgency.HIGH]
        followup = build_followup_reminder(ticket_id, hours=hours)
        result.notifications.append(followup)
        result.follow_up = f"{hours} Hours"
        result.actions.append(f"⏰ Follow-up Reminder Set – {hours} Hours")
        log_action(ticket_id, "Follow-up Scheduled",
                   f"{hours}-hour follow-up reminder created.")

        result.actions.append(f"📤 Routed to {DEPARTMENT} – Priority")
        result.outputs.append(f"🔴 Priority Ticket {ticket_id} → {DEPARTMENT}")
        result.outputs.append("🔧 Field Technician Visit Scheduled")
        result.outputs.append(f"⏰ Follow-up Task Created – {hours} Hours")

    # ── Confirmation (all urgency levels) ─────────────────────────────────────
    confirm = build_confirmation(ticket_id, Status.OPEN)
    result.notifications.append(confirm)
    result.outputs.append("✅ Customer Confirmation Generated")
    result.actions.append("✅ Request Logged")
    log_action(ticket_id, "Request Logged",
               f"Technical ticket {ticket_id} stored in database.")

    return result
