"""
Workflow Engine for TeleFlow AI.
Central dispatcher – routes to the correct workflow based on request type and urgency,
then persists results to the database.
"""

import json
import os
from datetime import datetime
from typing import Dict, Any, List, Optional

from utils.ticket_generator import generate_ticket_id
from utils.notification import (
    build_human_review_notification,
    notifications_to_strings,
)
from utils.audit import log_action
from database.db import get_session, init_db
from database.models import RequestRecord

from workflow.billing    import run_billing_workflow
from workflow.technical  import run_technical_workflow
from workflow.service    import run_service_workflow
from workflow.escalation import run_escalation_workflow
from workflow.constants  import RequestType, Urgency, Status
from workflow.result     import WorkflowResult

def process_request(
    customer_request: str,
    ai_result: Dict[str, Any],
    confidence_threshold: Optional[int] = None,
) -> Dict[str, Any]:
    """
    Main entry point for the workflow engine.
    """
    init_db()

    request_type = ai_result["request_type"]
    urgency      = ai_result["urgency"]
    confidence   = float(ai_result["confidence"])
    department   = ai_result["department"]

    # ── Ticket ID generated here — workflows only consume it ──────────────────
    ticket_id = generate_ticket_id(request_type)
    log_action(ticket_id, "Request Received",
               f"New {request_type} request received.")
    log_action(ticket_id, "Gemini Classification Completed",
               f"Type: {request_type} | Urgency: {urgency} | Confidence: {confidence:.0f}%")

    # ── Human review flag (dynamic threshold check) ───────────────────────────
    if confidence_threshold is None:
        confidence_threshold = int(os.getenv("CONFIDENCE_THRESHOLD", "75"))

    human_review_required = confidence <= confidence_threshold
    extra_notifications: List = []

    if human_review_required:
        hrn = build_human_review_notification(ticket_id, confidence)
        extra_notifications.append(hrn)
        log_action(ticket_id, "Human Review Flagged",
                   f"Confidence {confidence:.0f}% is <= threshold {confidence_threshold}%.")

    # ── Route to correct workflow ─────────────────────────────────────────────
    # Note: billing / technical / service workflows hardcode their own department.
    # Escalation still needs department passed — it handles all three request types.
    if urgency == Urgency.CRITICAL:
        wf: WorkflowResult = run_escalation_workflow(ticket_id, department)
    elif request_type == RequestType.BILLING:
        wf = run_billing_workflow(ticket_id, urgency)
    elif request_type == RequestType.TECHNICAL:
        wf = run_technical_workflow(ticket_id, urgency)
    else:  # Service Modification
        wf = run_service_workflow(ticket_id, urgency)

    # Prepend any human-review notifications so they appear first in the UI
    all_notifications = extra_notifications + wf.notifications

    # ── Persist to database ───────────────────────────────────────────────────
    _save_to_db(
        ticket_id=ticket_id,
        customer_request=customer_request,
        ai_result=ai_result,
        actions=wf.actions,
        outputs=wf.outputs,
        notifications=all_notifications,
        status=wf.status,
        priority=urgency,
        human_review_required=human_review_required,
    )

    # ── Return flat dict — maps directly to the 4 UI sections ─────────────────
    return {
        # AI Analysis section
        "ticket_id":             ticket_id,
        "request_type":          request_type,
        "urgency":               urgency,
        "confidence":            confidence,
        "reason":                ai_result["reason"],
        "department":            wf.department or department,
        "draft_response":        ai_result["draft_response"],
        # Triggered Actions section
        "actions":               wf.actions,
        # Generated Outputs section
        "outputs":               wf.outputs,
        "notifications":         all_notifications,
        # Request Summary section
        "status":                wf.status,
        "priority":              urgency,
        "follow_up":             wf.follow_up,
        "human_review_required": human_review_required,
        "timestamp":             datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
    }


def _save_to_db(
    ticket_id: str,
    customer_request: str,
    ai_result: Dict[str, Any],
    actions: List[str],
    outputs: List[str],
    notifications: List,
    status: str,
    priority: str,
    human_review_required: bool,
):
    session = get_session()
    try:
        record = RequestRecord(
            ticket_id=ticket_id,
            original_request=customer_request,
            request_type=ai_result["request_type"],
            urgency=ai_result["urgency"],
            confidence=float(ai_result["confidence"]),
            reason=ai_result["reason"],
            department=ai_result["department"],
            draft_response=ai_result["draft_response"],
            notifications=json.dumps(notifications_to_strings(notifications)),
            workflow_actions=json.dumps(actions),
            status=status,
            priority=priority,
            human_review_required=human_review_required,
            created_at=datetime.utcnow(),
        )
        session.add(record)
        session.commit()
        log_action(ticket_id, "Database Record Created",
                   f"Record saved with status: {status}.")
    except Exception as exc:
        session.rollback()
        raise exc
    finally:
        session.close()
