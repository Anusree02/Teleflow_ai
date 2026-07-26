"""
Billing Issue Workflow for TeleFlow AI.
Handles Low / Medium / High urgency billing requests.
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
DEPARTMENT = Department.BILLING

# ── Configurable follow-up rules (None = no follow-up scheduled) ───────────────
FOLLOWUP_HOURS = {
    Urgency.LOW:    None,
    Urgency.MEDIUM: None,
    Urgency.HIGH:   4,
}


def run_billing_workflow(ticket_id: str, urgency: str) -> WorkflowResult:
    """
    Execute the Billing Issue workflow for Low / Medium / High urgency.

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
    log_action(ticket_id, "Request Routed", f"Billing request routed to {DEPARTMENT}.")

    # ── Urgency-specific actions ───────────────────────────────────────────────
    if urgency == Urgency.LOW:
        result.actions.append("📄 Bill Explanation Document Sent")
        log_action(ticket_id, "Bill Explanation Sent",
                   "Automated bill explanation provided to customer.")

        result.actions.append("✅ Issue Resolved via Self-Service")
        log_action(ticket_id, "Self-Service Resolution",
                   "Low urgency billing issue resolved without escalation.")

        result.actions.append(f"📤 Routed to {DEPARTMENT}")
        result.outputs.append("📄 Bill Explanation Document Sent to Customer")

    elif urgency == Urgency.MEDIUM:
        result.actions.append("🎫 Billing Ticket Registered")
        log_action(ticket_id, "Ticket Registered",
                   f"Medium priority billing ticket {ticket_id} registered.")

        result.actions.append(f"👥 Assigned to {DEPARTMENT}")
        log_action(ticket_id, "Assigned to Team",
                   f"Ticket assigned to {DEPARTMENT}.")

        result.actions.append(f"📤 Routed to {DEPARTMENT}")
        result.outputs.append(f"🎫 Billing Ticket {ticket_id} Registered and Assigned")

    elif urgency == Urgency.HIGH:
        result.actions.append("🔴 Priority Billing Ticket Registered")
        log_action(ticket_id, "Priority Ticket Registered",
                   f"High priority billing ticket {ticket_id} registered.")

        result.actions.append(f"🏃 Assigned to {DEPARTMENT} – Priority Queue")
        log_action(ticket_id, "Priority Assignment",
                   "Ticket placed in priority billing queue.")

        hours = FOLLOWUP_HOURS[Urgency.HIGH]
        followup = build_followup_reminder(ticket_id, hours=hours)
        result.notifications.append(followup)
        result.follow_up = f"{hours} Hours"
        result.actions.append(f"⏰ Follow-up Reminder Set – {hours} Hours")
        log_action(ticket_id, "Follow-up Scheduled",
                   f"{hours}-hour follow-up reminder created.")

        result.actions.append(f"📤 Routed to {DEPARTMENT} – Priority Queue")
        result.outputs.append(f"🔴 Priority Ticket {ticket_id} → {DEPARTMENT} Priority Queue")
        result.outputs.append(f"⏰ Follow-up Task Created – {hours} Hours")

    # ── Confirmation (all urgency levels) ─────────────────────────────────────
    confirm = build_confirmation(ticket_id, Status.OPEN)
    result.notifications.append(confirm)
    result.outputs.append("✅ Customer Confirmation Generated")
    result.actions.append("✅ Request Logged")
    log_action(ticket_id, "Request Logged",
               f"Billing ticket {ticket_id} stored in database.")

    return result
