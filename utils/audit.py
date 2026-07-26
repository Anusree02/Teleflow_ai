"""
Audit Logger for TeleFlow AI.
Records every workflow action to the audit_logs table.
"""

from datetime import datetime
from database.db import get_session
from database.models import AuditLog


def log_action(ticket_id: str, action: str, details: str = ""):
    """
    Write one audit entry to the database.

    Args:
        ticket_id: The ticket this action belongs to.
        action:    Short description of the action (e.g. "Ticket Created").
        details:   Optional longer description.
    """
    session = get_session()
    try:
        entry = AuditLog(
            ticket_id=ticket_id,
            action=action,
            details=details,
            timestamp=datetime.utcnow(),
        )
        session.add(entry)
        session.commit()
    except Exception as exc:
        session.rollback()
        raise exc
    finally:
        session.close()


def get_audit_trail(ticket_id: str):
    """Return all audit entries for a given ticket, ordered by time."""
    session = get_session()
    try:
        return (
            session.query(AuditLog)
            .filter(AuditLog.ticket_id == ticket_id)
            .order_by(AuditLog.timestamp.asc())
            .all()
        )
    finally:
        session.close()


def get_all_audit_logs(limit: int = 100):
    """Return the most recent audit log entries across all tickets."""
    session = get_session()
    try:
        return (
            session.query(AuditLog)
            .order_by(AuditLog.timestamp.desc())
            .limit(limit)
            .all()
        )
    finally:
        session.close()
