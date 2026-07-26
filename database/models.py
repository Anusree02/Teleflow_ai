"""
Database Models for TeleFlow AI
SQLAlchemy ORM models for storing telecom request records.
"""

from sqlalchemy import Column, Integer, String, Float, Text, DateTime, Boolean
from sqlalchemy.ext.declarative import declarative_base
from datetime import datetime

Base = declarative_base()


class RequestRecord(Base):
    """Stores every processed customer request and its analysis results."""
    __tablename__ = "requests"

    id = Column(Integer, primary_key=True, autoincrement=True)
    ticket_id = Column(String(20), unique=True, nullable=False)
    original_request = Column(Text, nullable=False)
    request_type = Column(String(50), nullable=False)
    urgency = Column(String(20), nullable=False)
    confidence = Column(Float, nullable=False)
    reason = Column(Text, nullable=False)
    department = Column(String(100), nullable=False)
    draft_response = Column(Text, nullable=False)
    notifications = Column(Text, nullable=True)   # JSON-serialised list
    workflow_actions = Column(Text, nullable=True) # JSON-serialised list
    status = Column(String(30), default="Open")
    human_review_required = Column(Boolean, default=False)
    priority = Column(String(20), nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)


class AuditLog(Base):
    """Records every workflow action for full operational traceability."""
    __tablename__ = "audit_logs"

    id = Column(Integer, primary_key=True, autoincrement=True)
    ticket_id = Column(String(20), nullable=False)
    action = Column(String(200), nullable=False)
    details = Column(Text, nullable=True)
    timestamp = Column(DateTime, default=datetime.utcnow)
