"""
Workflow constants for TeleFlow AI.
Centralised string constants to avoid typos and magic strings across workflows.
"""


class Urgency:
    LOW      = "Low"
    MEDIUM   = "Medium"
    HIGH     = "High"
    CRITICAL = "Critical"


class RequestType:
    BILLING   = "Billing Issue"
    TECHNICAL = "Technical Support"
    SERVICE   = "Service Modification"


class Department:
    BILLING   = "Billing Team"
    TECHNICAL = "Technical Support Team"
    OPERATIONS = "Operations Team"


class Status:
    OPEN                = "Open"
    CRITICAL_ESCALATED  = "Critical – Escalated"
    RESOLVED            = "Resolved"
