"""
Shared Escalation Workflow for TeleFlow AI.
All Critical urgency requests — regardless of type — follow this path.
Department is passed in because escalation handles all three request types.
"""

from utils.notification import (
    build_supervisor_alert,
    build_followup_reminder,
    build_routing_notification,
    build_confirmation,
)
from utils.audit import log_action
from workflow.constants import Status
from workflow.result import WorkflowResult

# ── Configurable follow-up for critical escalations ───────────────────────────
FOLLOWUP_HOURS = 1


def run_escalation_workflow(ticket_id: str, department: str) -> WorkflowResult:
    """
    Execute the shared Critical escalation workflow.

    Department is explicitly passed because this workflow handles all
    request types (Billing, Technical, Service) — it cannot hardcode one.

    Args:
        ticket_id:  Pre-generated ticket ID from the workflow engine.
        department: Target department determined by Gemini classification.

    Returns:
        WorkflowResult with actions, outputs, notifications, status, department.
    """
    result = WorkflowResult(
        department=department,
        status=Status.CRITICAL_ESCALATED,
        follow_up=f"{FOLLOWUP_HOURS} Hour",
    )

    # 1. Supervisor alert
    sup_alert = build_supervisor_alert(ticket_id, department)
    result.notifications.append(sup_alert)
    result.actions.append("🚨 Supervisor Notified – Critical Escalation")
    result.outputs.append(f"🚨 Supervisor Alert Sent → {department}")
    log_action(ticket_id, "Supervisor Notified",
               f"Critical alert sent to {department} supervisor.")

    # 2. Senior specialist assignment
    result.actions.append("👨‍💻 Senior Specialist Assigned for Immediate Manual Intervention")
    result.outputs.append("👨‍💻 Assigned to Senior Specialist for Immediate Intervention")
    log_action(ticket_id, "Senior Specialist Assigned",
               "Request assigned for senior specialist manual handling.")

    # 3. Highest priority ticket registered
    result.actions.append("🎫 Highest Priority Ticket Registered")
    result.outputs.append(f"🎫 Critical Ticket {ticket_id} Registered – Highest Priority")
    log_action(ticket_id, "Priority Ticket Registered",
               f"Ticket {ticket_id} set to CRITICAL priority.")

    # 4. Immediate follow-up
    followup = build_followup_reminder(ticket_id, hours=FOLLOWUP_HOURS)
    result.notifications.append(followup)
    result.actions.append(f"⏰ Immediate Follow-up Scheduled – {FOLLOWUP_HOURS} Hour")
    result.outputs.append(f"⏰ Follow-up Task Created – {FOLLOWUP_HOURS} Hour")
    log_action(ticket_id, "Follow-up Scheduled",
               f"Follow-up reminder set for {FOLLOWUP_HOURS} hour.")

    # 5. Route to department
    routing = build_routing_notification(ticket_id, department)
    result.notifications.append(routing)
    result.actions.append(f"📤 Routed to {department}")
    result.outputs.append(f"📤 Routing Notification → {department}")
    log_action(ticket_id, "Request Routed",
               f"Critical ticket assigned to {department}.")

    # 6. Audit trail
    result.actions.append("📋 Full Audit Trail Recorded")
    log_action(ticket_id, "Audit Log Updated",
               "All escalation steps recorded in audit trail.")

    # 7. Confirmation
    confirm = build_confirmation(ticket_id, Status.CRITICAL_ESCALATED)
    result.notifications.append(confirm)
    result.outputs.append("✅ Customer Confirmation Generated")
    result.actions.append("✅ Request Logged")

    return result
