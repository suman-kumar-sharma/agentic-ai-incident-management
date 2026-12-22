"""PostgreSQL-backed incident memory, approval queue and audit trail.

Schema creation is intentionally explicit and idempotent for local development.
For production, manage schema changes with Alembic migrations.
"""
from datetime import datetime, timezone
from sqlalchemy import create_engine, String, Text, DateTime, Boolean, Integer, select
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, sessionmaker
from app.config import settings

class Base(DeclarativeBase):
    pass

class Incident(Base):
    __tablename__ = "incidents"
    incident_id: Mapped[str] = mapped_column(String(128), primary_key=True)
    service: Mapped[str] = mapped_column(String(200), index=True)
    summary: Mapped[str] = mapped_column(Text)
    diagnosis: Mapped[str] = mapped_column(Text, default="")
    recommendation: Mapped[str] = mapped_column(Text, default="")
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))

class AuditEvent(Base):
    __tablename__ = "audit_events"
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    incident_id: Mapped[str] = mapped_column(String(128), index=True)
    action: Mapped[str] = mapped_column(String(100), index=True)
    actor: Mapped[str] = mapped_column(String(200))
    detail: Mapped[str] = mapped_column(Text, default="")
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))

class PendingApproval(Base):
    __tablename__ = "pending_approvals"
    incident_id: Mapped[str] = mapped_column(String(128), primary_key=True)
    proposed_action: Mapped[str] = mapped_column(Text)
    status: Mapped[str] = mapped_column(String(30), default="pending", index=True)
    reviewer: Mapped[str | None] = mapped_column(String(200), nullable=True)
    comment: Mapped[str] = mapped_column(Text, default="")
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))
    decided_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)

engine = create_engine(settings.database_url, pool_pre_ping=True, pool_size=5, max_overflow=5)
SessionLocal = sessionmaker(bind=engine, expire_on_commit=False)

def init_db():
    Base.metadata.create_all(bind=engine)

def save_incident(incident_id, service, summary, diagnosis, recommendation):
    init_db()
    with SessionLocal.begin() as session:
        item = session.get(Incident, incident_id)
        if item is None:
            item = Incident(incident_id=incident_id, service=service, summary=summary)
            session.add(item)
        item.service, item.summary = service, summary
        item.diagnosis, item.recommendation = diagnosis, recommendation
        item.created_at = datetime.now(timezone.utc)

def get_incident(incident_id):
    init_db()
    with SessionLocal() as session:
        item = session.get(Incident, incident_id)
        if item is None:
            return None
        return {"incident_id": item.incident_id, "service": item.service, "summary": item.summary,
                "diagnosis": item.diagnosis, "recommendation": item.recommendation,
                "created_at": item.created_at.isoformat()}

def audit(incident_id, action, actor, detail):
    init_db()
    with SessionLocal.begin() as session:
        session.add(AuditEvent(incident_id=incident_id, action=action, actor=actor, detail=detail))

def create_pending_approval(incident_id, proposed_action):
    init_db()
    with SessionLocal.begin() as session:
        existing = session.get(PendingApproval, incident_id)
        if existing and existing.status == "pending":
            existing.proposed_action = proposed_action
            existing.created_at = datetime.now(timezone.utc)
        elif existing:
            existing.proposed_action = proposed_action
            existing.status = "pending"
            existing.reviewer = None
            existing.comment = ""
            existing.created_at = datetime.now(timezone.utc)
            existing.decided_at = None
        else:
            session.add(PendingApproval(incident_id=incident_id, proposed_action=proposed_action))

def decide_approval(incident_id, approved, reviewer, comment):
    init_db()
    with SessionLocal.begin() as session:
        item = session.get(PendingApproval, incident_id)
        if item is None or item.status != "pending":
            return None
        item.status = "approved" if approved else "rejected"
        item.reviewer = reviewer
        item.comment = comment
        item.decided_at = datetime.now(timezone.utc)
        action = item.proposed_action
    audit(incident_id, item.status, reviewer, f"{action}: {comment}")
    return {"action": action, "status": item.status}
