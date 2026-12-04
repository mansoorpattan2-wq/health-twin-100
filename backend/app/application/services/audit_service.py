from __future__ import annotations
from app.application.interfaces.audit_repository import AuditEntry, AuditRepository


class AuditService:
    """Application service for persisting security- and operations-audit events without leaking secrets."""

    def __init__(self, repo: AuditRepository):
        self.repo = repo

    def log_event(
        self,
        *,
        user_email: str | None,
        action: str,
        endpoint: str,
        status_code: int,
        request_id: str | None = None,
    ) -> None:
        entry = AuditEntry(
            user_email=user_email,
            action=action[:255],
            endpoint=endpoint[:255],
            status_code=status_code,
            request_id=(request_id or "unknown")[:64],
        )
        self.repo.record(entry)

    def list_recent(self, limit: int = 100) -> list[dict]:
        return self.repo.list_recent(limit=limit)
