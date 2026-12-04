from __future__ import annotations
from sqlalchemy.orm import Session
from app.application.interfaces.audit_repository import AuditEntry, AuditRepository
from app.infrastructure.database.models import AuditLogModel


class SqlAlchemyAuditRepository(AuditRepository):
    def __init__(self, db: Session):
        self.db = db

    def record(self, entry: AuditEntry) -> None:
        row = AuditLogModel(
            user_email=entry.user_email,
            action=entry.action,
            endpoint=entry.endpoint,
            status_code=entry.status_code,
            request_id=entry.request_id,
        )
        self.db.add(row)
        self.db.commit()

    def list_recent(self, limit: int = 100) -> list[dict]:
        rows = (
            self.db.query(AuditLogModel)
            .order_by(AuditLogModel.id.desc())
            .limit(limit)
            .all()
        )
        return [
            {
                "id": r.id,
                "user_email": r.user_email,
                "action": r.action,
                "endpoint": r.endpoint,
                "status_code": r.status_code,
                "request_id": r.request_id,
                "created_at": r.created_at.isoformat() if r.created_at else None,
            }
            for r in rows
        ]
