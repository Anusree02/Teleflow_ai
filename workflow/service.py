"""
Service Modification Workflow for TeleFlow AI.
Handles Low / Medium / High urgency service modification requests.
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
DEPARTMENT = Department.OPERATIONS

# ── Configurable follow-up rules ──────────────────────────────────────────────
FOLLOWUP_HOURS = {
    Urgency.LOW:    None,
    Urgency.MEDIUM: None,
    Urgency.HIGH:   3,
}


def run_service_workflow(ticket_id: str, urgency: str) -> WorkflowResult:
    """
    Execute the Service Modification workflow for Low / Medium / High urgency.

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
               f"Service modification request routed to {DEPARTMENT}.")

    # ── Urgency-specific actions ───────────────────────────────────────────────
    if urgency == Urgency.LOW:
        result.actions.append("ℹ️ Service Options Information Sent")
        log_action(ticket_id, "Information Sent",
                   "Available service options provided to customer.")

        result.actions.append("📋 Request Catalogued for Reference")
        log_action(ticket_id, "Request Catalogued",
                   "Low urgency service enquiry catalogued.")

        result.actions.append(f"📤 Routed to {DEPARTMENT}")
        result.outputs.append("ℹ️ Service Options Information Pack Sent to Customer")

    elif urgency == Urgency.MEDIUM:
        result.actions.append("🎫 Service Modification Ticket Registered")
        log_action(ticket_id, "Ticket Registered",
                   f"Service modification ticket {ticket_id} registered.")

        result.actions.append("⚙️ Modification Request Being Processed")
        log_action(ticket_id, "Processing Started",
                   "Service modification request handed to operations.")

        result.actions.append(f"📤 Routed to {DEPARTMENT}")
        result.outputs.append(f"🎫 Service Ticket {ticket_id} Registered → {DEPARTMENT}")

    elif urgency == Urgency.HIGH:
        result.actions.append("🔴 Priority Service Modification Ticket Registered")
        log_action(ticket_id, "Priority Ticket Registered",
                   f"High priority service ticket {ticket_id} registered.")

        result.actions.append("⚡ Expedited Processing Initiated")
        log_action(ticket_id, "Expedited Processing",
                   "Request placed on priority processing track.")

        hours = FOLLOWUP_HOURS[Urgency.HIGH]
        followup = build_followup_reminder(ticket_id, hours=hours)
        result.notifications.append(followup)
        result.follow_up = f"{hours} Hours"
        result.actions.append(f"⏰ Follow-up Reminder Set – {hours} Hours")
        log_action(ticket_id, "Follow-up Scheduled",
                   f"{hours}-hour follow-up reminder created.")

        result.actions.append(f"📤 Routed to {DEPARTMENT} – Priority Track")
        result.outputs.append(f"🔴 Priority Ticket {ticket_id} → {DEPARTMENT} Priority Track")
        result.outputs.append("⚡ Expedited Processing Lane Activated")
        result.outputs.append(f"⏰ Follow-up Task Created – {hours} Hours")

    # ── Confirmation (all urgency levels) ─────────────────────────────────────
    confirm = build_confirmation(ticket_id, Status.OPEN)
    result.notifications.append(confirm)
    result.outputs.append("✅ Customer Confirmation Generated")
    result.actions.append("✅ Request Logged")
    log_action(ticket_id, "Request Logged",
               f"Service ticket {ticket_id} stored in database.")

    return result
