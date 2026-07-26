"""
Ticket Generator for TeleFlow AI.
Generates unique, prefixed ticket IDs for each request type.
"""

import random
from database.db import get_session
from database.models import RequestRecord


_PREFIX_MAP = {
    "Billing Issue": "BILL",
    "Technical Support": "TECH",
    "Service Modification": "SERV",
}


def _next_sequence(prefix: str) -> int:
    """Return next ticket sequence number for a given prefix."""
    session = get_session()
    try:
        count = (
            session.query(RequestRecord)
            .filter(RequestRecord.ticket_id.like(f"{prefix}-%"))
            .count()
        )
        return 1001 + count
    finally:
        session.close()


def generate_ticket_id(request_type: str) -> str:
    """
    Generate a ticket ID like BILL-1001, TECH-1002, SERV-1003.

    Args:
        request_type: One of Billing Issue, Technical Support, Service Modification

    Returns:
        Formatted ticket ID string
    """
    prefix = _PREFIX_MAP.get(request_type, "REQ")
    seq = _next_sequence(prefix)
    return f"{prefix}-{seq}"
