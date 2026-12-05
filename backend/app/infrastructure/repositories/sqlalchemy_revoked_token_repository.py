"""SQLAlchemy repository for persistent HealthTwin JWT revocation (jti store)."""

from __future__ import annotations

from datetime import datetime, timezone

from sqlalchemy.orm import Session

from app.infrastructure.database.models import RevokedTokenModel


class SqlAlchemyRevokedTokenRepository:
    """Persists revoked JWT jti records cleanly across restarts and workers."""

    def __init__(self, db: Session):
        self.db = db

    def is_revoked(self, jti: str | None) -> bool:
        if not jti:
            return False
        return (
            self.db.query(RevokedTokenModel.id)
            .filter(RevokedTokenModel.jti == str(jti))
            .first()
            is not None
        )

    def revoke_token(
        self,
        jti: str,
        token_type: str,
        user_email: str | None,
        expires_at: datetime,
    ) -> None:
        if not jti or self.is_revoked(jti):
            return
        self.db.add(
            RevokedTokenModel(
                jti=str(jti),
                token_type=str(token_type),
                user_email=user_email,
                expires_at=expires_at,
                revoked_at=datetime.now(timezone.utc),
            )
        )
        self.db.commit()
