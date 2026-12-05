from __future__ import annotations
from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.orm import Session

from app.application.services.audit_service import AuditService
from app.application.services.auth_service import AuthService, UserService
from app.domain.entities.user import User, UserRole, role_satisfies
from app.infrastructure.database.session import get_db_session
from app.infrastructure.repositories.sqlalchemy_audit_repository import SqlAlchemyAuditRepository
from app.infrastructure.repositories.sqlalchemy_revoked_token_repository import SqlAlchemyRevokedTokenRepository
from app.infrastructure.repositories.sqlalchemy_user_repository import SqlAlchemyUserRepository
from app.infrastructure.security.jwt_handler import TokenError, decode_token

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/v1/auth/login", auto_error=False)


def get_db() -> Session:
    yield from get_db_session()


def get_user_service(db: Session = Depends(get_db)) -> UserService:
    return UserService(SqlAlchemyUserRepository(db))


def get_auth_service(db: Session = Depends(get_db)) -> AuthService:
    return AuthService(SqlAlchemyUserRepository(db))


def get_audit_service(db: Session = Depends(get_db)) -> AuditService:
    return AuditService(SqlAlchemyAuditRepository(db))


def get_revoked_token_repo(db: Session = Depends(get_db)) -> SqlAlchemyRevokedTokenRepository:
    return SqlAlchemyRevokedTokenRepository(db)


def get_current_user(
    token: str | None = Depends(oauth2_scheme),
    user_service: UserService = Depends(get_user_service),
    revoked_repo: SqlAlchemyRevokedTokenRepository = Depends(get_revoked_token_repo),
) -> User:
    if token is None:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Not authenticated", headers={"WWW-Authenticate": "Bearer"})
    try:
        payload = decode_token(token, expected_type="access")
    except TokenError as exc:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, str(exc), headers={"WWW-Authenticate": "Bearer"}) from exc
    if revoked_repo.is_revoked(payload.get("jti")):
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Token has been revoked", headers={"WWW-Authenticate": "Bearer"})
    try:
        user = user_service.get_profile(payload["sub"])
    except Exception as exc:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "User no longer exists") from exc
    if not user.is_active:
        raise HTTPException(status.HTTP_403_FORBIDDEN, "Account is deactivated")
    return user


def require_role(minimum_role: UserRole):
    def _dependency(user: User = Depends(get_current_user)) -> User:
        if not role_satisfies(user.role, minimum_role):
            raise HTTPException(status.HTTP_403_FORBIDDEN, f"Requires at least '{minimum_role.value}' role")
        return user
    return _dependency
