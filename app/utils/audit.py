"""Audit logging utility."""

from uuid import UUID

from sqlalchemy.orm import Session

from app.models.auth import AuditLog


def log_audit(
    db: Session,
    action: str,
    resource_type: str,
    actor_id: UUID | None = None,
    resource_id: str | None = None,
    details: str | None = None,
    ip_address: str | None = None,
) -> None:
    entry = AuditLog(
        actor_id=actor_id,
        action=action,
        resource_type=resource_type,
        resource_id=resource_id,
        details=details,
        ip_address=ip_address,
    )
    db.add(entry)
    db.commit()
