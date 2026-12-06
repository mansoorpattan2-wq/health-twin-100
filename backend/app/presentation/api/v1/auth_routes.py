from __future__ import annotations
from datetime import datetime, timezone
from fastapi import APIRouter, Body, Depends, HTTPException, Request, status

from app.application.services.audit_service import AuditService
from app.application.services.auth_service import AuthError, AuthService, UserService
from app.domain.entities.user import DomainError, User, UserRole
from app.infrastructure.config.settings import settings
from app.infrastructure.repositories.sqlalchemy_revoked_token_repository import SqlAlchemyRevokedTokenRepository
from app.infrastructure.security.auth_throttle import AuthThrottleTracker
from app.infrastructure.security.firebase_auth import (
    FirebaseAuthError,
    firebase_sign_in_with_password,
    firebase_sign_up_with_password,
    verify_firebase_id_token,
)
from app.infrastructure.security.jwt_handler import TokenError, decode_token
from app.presentation.dependencies.deps import (
    get_audit_service, get_auth_service, get_current_user, get_revoked_token_repo,
    get_user_service, oauth2_scheme, require_role,
)
from app.presentation.schemas.auth_schemas import (
    ChangePasswordRequest, DemoConfigResponse, DemoSessionRequest, FirebaseConfigResponse,
    FirebaseExchangeRequest, LoginRequest, LogoutRequest, RefreshRequest, RegisterRequest,
    RoleAssignmentRequest, StatusUpdateRequest, TokenResponse, UpdateProfileRequest, UserResponse,
)
from src.utils.logging_config import get_logger

logger = get_logger("backend")
_DEMO_EMAIL_SUFFIX = "@local.dev"

router = APIRouter()


def _to_response(user: User) -> UserResponse:
    return UserResponse(id=user.id, email=user.email, full_name=user.full_name, role=user.role, is_active=user.is_active, created_at=user.created_at)


def _req_id(request: Request) -> str:
    return getattr(request.state, "request_id", "unknown")


def _client_ip(request: Request) -> str:
    return request.client.host if request.client else "unknown"


def _get_throttle(request: Request) -> AuthThrottleTracker | None:
    return getattr(request.app.state, "auth_throttle", None)


def _check_lockout(request: Request, identifier: str) -> None:
    throttle = _get_throttle(request)
    if throttle is None:
        return
    wait_sec = throttle.check_lockout(_client_ip(request), identifier)
    if wait_sec > 0:
        retry_hdr = str(max(1, int(wait_sec) + 1))
        raise HTTPException(
            status.HTTP_429_TOO_MANY_REQUESTS,
            "Too many failed authentication attempts. Please try again later.",
            headers={"Retry-After": retry_hdr},
        )


def _record_auth_failure(request: Request, identifier: str) -> None:
    throttle = _get_throttle(request)
    if throttle is not None:
        throttle.record_failure(_client_ip(request), identifier)


def _clear_auth_failure(request: Request, identifier: str) -> None:
    throttle = _get_throttle(request)
    if throttle is not None:
        throttle.clear(_client_ip(request), identifier)


def _reject_demo_in_production(email: str) -> None:
    if str(settings.environment or "").strip().lower() == "production" and email.strip().lower().endswith(_DEMO_EMAIL_SUFFIX):
        raise HTTPException(
            status.HTTP_403_FORBIDDEN,
            "Development demo accounts cannot be used in production.",
        )


@router.post("/auth/register", response_model=UserResponse, status_code=201, summary="Register a new user (viewer role)", tags=["auth"])
def register(
    body: RegisterRequest,
    request: Request,
    auth_service: AuthService = Depends(get_auth_service),
    audit: AuditService = Depends(get_audit_service),
):
    if body.role != UserRole.VIEWER:
        audit.log_event(
            user_email=body.email,
            action="auth.register.privilege_escalation_rejected",
            endpoint=request.url.path,
            status_code=status.HTTP_403_FORBIDDEN,
            request_id=_req_id(request),
        )
        raise HTTPException(
            status.HTTP_403_FORBIDDEN,
            "Public registration is restricted to the 'viewer' role; administrator assignment is required for elevated roles",
        )
    try:
        user = auth_service.register(body.email, body.password, body.full_name, role=UserRole.VIEWER)
    except (AuthError, DomainError) as exc:
        audit.log_event(
            user_email=body.email,
            action="auth.register.failed",
            endpoint=request.url.path,
            status_code=status.HTTP_400_BAD_REQUEST,
            request_id=_req_id(request),
        )
        raise HTTPException(status.HTTP_400_BAD_REQUEST, str(exc)) from exc
    audit.log_event(
        user_email=user.email,
        action="auth.register",
        endpoint=request.url.path,
        status_code=201,
        request_id=_req_id(request),
    )
    return _to_response(user)


@router.post("/auth/login", response_model=TokenResponse, summary="Log in and receive access + refresh tokens", tags=["auth"])
def login(
    body: LoginRequest,
    request: Request,
    auth_service: AuthService = Depends(get_auth_service),
    audit: AuditService = Depends(get_audit_service),
):
    _reject_demo_in_production(body.email)
    _check_lockout(request, body.email)
    try:
        tokens = auth_service.login(body.email, body.password)
    except AuthError as exc:
        _record_auth_failure(request, body.email)
        audit.log_event(
            user_email=body.email,
            action="auth.login.failed",
            endpoint=request.url.path,
            status_code=status.HTTP_401_UNAUTHORIZED,
            request_id=_req_id(request),
        )
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, str(exc)) from exc
    _clear_auth_failure(request, body.email)
    audit.log_event(
        user_email=body.email,
        action="auth.login",
        endpoint=request.url.path,
        status_code=200,
        request_id=_req_id(request),
    )
    return TokenResponse(**tokens)


@router.post("/auth/refresh", response_model=TokenResponse, summary="Exchange a refresh token for a new access token", tags=["auth"])
def refresh(
    body: RefreshRequest,
    request: Request,
    auth_service: AuthService = Depends(get_auth_service),
    revoked_repo: SqlAlchemyRevokedTokenRepository = Depends(get_revoked_token_repo),
    audit: AuditService = Depends(get_audit_service),
):
    try:
        payload = decode_token(body.refresh_token, expected_type="refresh")
        _reject_demo_in_production(str(payload.get("sub") or ""))
        tokens = auth_service.refresh(body.refresh_token, revoked_repo=revoked_repo)
    except (TokenError, AuthError) as exc:
        audit.log_event(
            user_email=None,
            action="auth.refresh.failed",
            endpoint=request.url.path,
            status_code=status.HTTP_401_UNAUTHORIZED,
            request_id=_req_id(request),
        )
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, str(exc)) from exc
    audit.log_event(
        user_email=None,
        action="auth.refresh",
        endpoint=request.url.path,
        status_code=200,
        request_id=_req_id(request),
    )
    return TokenResponse(**tokens)


@router.post("/auth/logout", status_code=204, summary="Log out and revoke active access & refresh tokens", tags=["auth"])
def logout(
    request: Request,
    body: LogoutRequest | None = Body(default=None),
    token: str | None = Depends(oauth2_scheme),
    user: User = Depends(get_current_user),
    revoked_repo: SqlAlchemyRevokedTokenRepository = Depends(get_revoked_token_repo),
    audit: AuditService = Depends(get_audit_service),
):
    if token:
        try:
            acc_payload = decode_token(token, expected_type="access")
            exp_ts = acc_payload.get("exp")
            exp_dt = datetime.fromtimestamp(float(exp_ts), tz=timezone.utc) if exp_ts else datetime.now(timezone.utc)
            revoked_repo.revoke_token(str(acc_payload.get("jti") or ""), "access", user.email, exp_dt)
        except TokenError:
            pass
    if body and body.refresh_token:
        try:
            ref_payload = decode_token(body.refresh_token, expected_type="refresh")
            if ref_payload.get("sub") == user.email:
                exp_ts = ref_payload.get("exp")
                exp_dt = datetime.fromtimestamp(float(exp_ts), tz=timezone.utc) if exp_ts else datetime.now(timezone.utc)
                revoked_repo.revoke_token(str(ref_payload.get("jti") or ""), "refresh", user.email, exp_dt)
        except TokenError:
            pass
    audit.log_event(
        user_email=user.email,
        action="auth.logout",
        endpoint=request.url.path,
        status_code=204,
        request_id=_req_id(request),
    )
    return None


def _require_firebase_enabled() -> tuple[str, str | None]:
    if not settings.firebase_enabled or not settings.firebase_project_id:
        raise HTTPException(
            status.HTTP_503_SERVICE_UNAVAILABLE,
            "Firebase authentication is not enabled on this backend.",
        )
    return settings.firebase_project_id, settings.firebase_api_key


@router.get("/auth/demo/config", response_model=DemoConfigResponse, summary="Get public sandbox demo availability", tags=["auth"])
def demo_config():
    enabled = bool(settings.public_demo_roles_enabled)
    return DemoConfigResponse(
        enabled=enabled,
        roles=["viewer", "analyst"] if enabled else [],
    )


@router.post("/auth/demo-session", response_model=TokenResponse, summary="Authenticate scoped viewer/analyst sandbox demo session", tags=["auth"])
def demo_session(
    body: DemoSessionRequest,
    request: Request,
    auth_service: AuthService = Depends(get_auth_service),
    audit: AuditService = Depends(get_audit_service),
):
    if not settings.public_demo_roles_enabled:
        raise HTTPException(
            status.HTTP_403_FORBIDDEN,
            "Public sandbox demo sessions are disabled.",
        )
    role_enum = UserRole(body.role)
    user, tokens = auth_service.issue_demo_sandbox_session(role_enum)
    audit.log_event(
        user_email=user.email,
        action=f"auth.demo_session.{role_enum.value}",
        endpoint=request.url.path,
        status_code=200,
        request_id=_req_id(request),
    )
    return TokenResponse(**tokens)


@router.get("/auth/firebase/config", response_model=FirebaseConfigResponse, summary="Get public Firebase Auth configuration posture", tags=["auth"])
def firebase_config():
    enabled = bool(settings.firebase_enabled and settings.firebase_project_id)
    providers = []
    if enabled:
        providers.append("firebase_id_token")
        if settings.firebase_api_key:
            providers.append("firebase_email_password")
    return FirebaseConfigResponse(
        enabled=enabled,
        project_id=settings.firebase_project_id if enabled else None,
        auth_domain=settings.firebase_auth_domain if enabled else None,
        web_api_key_configured=bool(enabled and settings.firebase_api_key),
        providers=providers,
    )


@router.post("/auth/firebase/exchange", response_model=TokenResponse, summary="Verify a Firebase ID token and issue HealthTwin RBAC JWTs", tags=["auth"])
def firebase_exchange(
    body: FirebaseExchangeRequest,
    request: Request,
    auth_service: AuthService = Depends(get_auth_service),
    audit: AuditService = Depends(get_audit_service),
):
    project_id, api_key = _require_firebase_enabled()
    _check_lockout(request, "firebase_exchange")
    try:
        verified = verify_firebase_id_token(
            body.id_token,
            project_id=project_id,
            check_revoked=bool(settings.firebase_check_revoked),
            api_key=api_key,
        )
        _reject_demo_in_production(verified["email"])
        user, tokens, was_created = auth_service.authenticate_or_provision_firebase(
            email=verified["email"],
            full_name=body.full_name or verified.get("full_name"),
            email_verified=bool(verified.get("email_verified", False)),
        )
    except HTTPException:
        raise
    except (FirebaseAuthError, AuthError, DomainError) as exc:
        _record_auth_failure(request, "firebase_exchange")
        logger.warning(
            "Firebase ID token exchange rejected",
            extra={"request_id": _req_id(request), "reason": str(exc)},
        )
        audit.log_event(
            user_email=None,
            action="auth.firebase.exchange.failed",
            endpoint=request.url.path,
            status_code=status.HTTP_401_UNAUTHORIZED,
            request_id=_req_id(request),
        )
        public_msg = (
            str(exc)
            if isinstance(exc, AuthError)
            else "Invalid or expired Firebase ID token."
        )
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, public_msg) from exc
    _clear_auth_failure(request, "firebase_exchange")
    audit.log_event(
        user_email=user.email,
        action="auth.firebase.exchange.provisioned" if was_created else "auth.firebase.exchange",
        endpoint=request.url.path,
        status_code=200,
        request_id=_req_id(request),
    )
    return TokenResponse(**tokens)


@router.post("/auth/firebase/login", response_model=TokenResponse, summary="Authenticate via Firebase Email/Password and issue HealthTwin RBAC JWTs", tags=["auth"])
def firebase_login(
    body: LoginRequest,
    request: Request,
    auth_service: AuthService = Depends(get_auth_service),
    audit: AuditService = Depends(get_audit_service),
):
    project_id, api_key = _require_firebase_enabled()
    _reject_demo_in_production(body.email)
    _check_lockout(request, body.email)
    if not api_key:
        raise HTTPException(status.HTTP_503_SERVICE_UNAVAILABLE, "Firebase authentication is unavailable.")
    try:
        verified = firebase_sign_in_with_password(body.email, body.password, api_key=api_key, project_id=project_id)
        user, tokens, was_created = auth_service.authenticate_or_provision_firebase(
            email=verified["email"],
            full_name=verified.get("full_name"),
            email_verified=bool(verified.get("email_verified", False)),
        )
    except (FirebaseAuthError, AuthError, DomainError) as exc:
        _record_auth_failure(request, body.email)
        logger.warning(
            "Firebase password login rejected",
            extra={"request_id": _req_id(request), "reason": str(exc)},
        )
        audit.log_event(
            user_email=body.email,
            action="auth.firebase.login.failed",
            endpoint=request.url.path,
            status_code=status.HTTP_401_UNAUTHORIZED,
            request_id=_req_id(request),
        )
        public_msg = (
            str(exc)
            if isinstance(exc, AuthError)
            else "Invalid Firebase email or password."
        )
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, public_msg) from exc
    _clear_auth_failure(request, body.email)
    audit.log_event(
        user_email=user.email,
        action="auth.firebase.login.provisioned" if was_created else "auth.firebase.login",
        endpoint=request.url.path,
        status_code=200,
        request_id=_req_id(request),
    )
    return TokenResponse(**tokens)


@router.post("/auth/firebase/register", response_model=UserResponse, status_code=201, summary="Register a viewer account in Firebase Auth and HealthTwin RBAC DB", tags=["auth"])
def firebase_register(
    body: RegisterRequest,
    request: Request,
    auth_service: AuthService = Depends(get_auth_service),
    audit: AuditService = Depends(get_audit_service),
):
    if body.role != UserRole.VIEWER:
        audit.log_event(
            user_email=body.email,
            action="auth.firebase.register.privilege_escalation_rejected",
            endpoint=request.url.path,
            status_code=status.HTTP_403_FORBIDDEN,
            request_id=_req_id(request),
        )
        raise HTTPException(
            status.HTTP_403_FORBIDDEN,
            "Public registration is restricted to the 'viewer' role; administrator assignment is required for elevated roles",
        )
    _reject_demo_in_production(body.email)
    project_id, api_key = _require_firebase_enabled()
    if not api_key:
        raise HTTPException(status.HTTP_503_SERVICE_UNAVAILABLE, "Firebase authentication is unavailable.")
    try:
        User.validate_password_strength(body.password)
        norm_email = body.email.strip().lower()
        if auth_service.repo.get_by_email(body.email.strip()) or auth_service.repo.get_by_email(norm_email):
            raise AuthError("An account with this email already exists.")
        verified = firebase_sign_up_with_password(
            body.email,
            body.password,
            body.full_name,
            api_key=api_key,
            project_id=project_id,
        )
        user, _tokens, _created = auth_service.authenticate_or_provision_firebase(
            email=verified["email"],
            full_name=body.full_name,
            email_verified=bool(verified.get("email_verified", False)),
        )
    except (FirebaseAuthError, AuthError, DomainError) as exc:
        logger.warning(
            "Firebase registration failed",
            extra={"request_id": _req_id(request), "reason": str(exc)},
        )
        audit.log_event(
            user_email=body.email,
            action="auth.firebase.register.failed",
            endpoint=request.url.path,
            status_code=status.HTTP_400_BAD_REQUEST,
            request_id=_req_id(request),
        )
        public_msg = (
            str(exc)
            if isinstance(exc, (AuthError, DomainError))
            else "Unable to register Firebase account."
        )
        raise HTTPException(status.HTTP_400_BAD_REQUEST, public_msg) from exc
    audit.log_event(
        user_email=user.email,
        action="auth.firebase.register",
        endpoint=request.url.path,
        status_code=201,
        request_id=_req_id(request),
    )
    return _to_response(user)


@router.get("/users/me", response_model=UserResponse, summary="Get the current user's profile", tags=["users"])
def get_me(user: User = Depends(get_current_user)):
    return _to_response(user)


@router.put("/users/me", response_model=UserResponse, summary="Update the current user's profile", tags=["users"])
def update_me(body: UpdateProfileRequest, user: User = Depends(get_current_user), user_service: UserService = Depends(get_user_service)):
    updated = user_service.update_profile(user.email, body.full_name)
    return _to_response(updated)


@router.post("/users/me/change-password", status_code=204, summary="Change the current user's password", tags=["users"])
def change_password(
    body: ChangePasswordRequest,
    request: Request,
    user: User = Depends(get_current_user),
    auth_service: AuthService = Depends(get_auth_service),
    audit: AuditService = Depends(get_audit_service),
):
    try:
        auth_service.change_password(user.email, body.old_password, body.new_password)
    except (AuthError, DomainError) as exc:
        audit.log_event(
            user_email=user.email,
            action="users.change_password.failed",
            endpoint=request.url.path,
            status_code=status.HTTP_400_BAD_REQUEST,
            request_id=_req_id(request),
        )
        raise HTTPException(status.HTTP_400_BAD_REQUEST, str(exc)) from exc
    audit.log_event(
        user_email=user.email,
        action="users.change_password",
        endpoint=request.url.path,
        status_code=204,
        request_id=_req_id(request),
    )
    return None


@router.get("/users", response_model=list[UserResponse], summary="List all users (administrator only)", tags=["users"])
def list_users(
    request: Request,
    user_service: UserService = Depends(get_user_service),
    admin: User = Depends(require_role(UserRole.ADMINISTRATOR)),
    audit: AuditService = Depends(get_audit_service),
):
    audit.log_event(
        user_email=admin.email,
        action="users.list",
        endpoint=request.url.path,
        status_code=200,
        request_id=_req_id(request),
    )
    return [_to_response(u) for u in user_service.list_users()]


@router.put("/users/{email}/role", response_model=UserResponse, summary="Assign a role to a user (administrator only)", tags=["users"])
def assign_role(
    email: str,
    body: RoleAssignmentRequest,
    request: Request,
    user_service: UserService = Depends(get_user_service),
    admin: User = Depends(require_role(UserRole.ADMINISTRATOR)),
    audit: AuditService = Depends(get_audit_service),
):
    try:
        updated = user_service.assign_role(email, body.role)
    except AuthError as exc:
        audit.log_event(
            user_email=admin.email,
            action=f"users.assign_role.not_found:{email}",
            endpoint=request.url.path,
            status_code=status.HTTP_404_NOT_FOUND,
            request_id=_req_id(request),
        )
        raise HTTPException(status.HTTP_404_NOT_FOUND, str(exc)) from exc
    audit.log_event(
        user_email=admin.email,
        action=f"users.assign_role:{email}->{body.role.value}",
        endpoint=request.url.path,
        status_code=200,
        request_id=_req_id(request),
    )
    return _to_response(updated)


@router.put("/users/{email}/status", response_model=UserResponse, summary="Activate/deactivate a user (administrator only)", tags=["users"])
def set_status(
    email: str,
    body: StatusUpdateRequest,
    request: Request,
    user_service: UserService = Depends(get_user_service),
    admin: User = Depends(require_role(UserRole.ADMINISTRATOR)),
    audit: AuditService = Depends(get_audit_service),
):
    try:
        updated = user_service.set_active_status(email, body.is_active)
    except AuthError as exc:
        audit.log_event(
            user_email=admin.email,
            action=f"users.set_status.not_found:{email}",
            endpoint=request.url.path,
            status_code=status.HTTP_404_NOT_FOUND,
            request_id=_req_id(request),
        )
        raise HTTPException(status.HTTP_404_NOT_FOUND, str(exc)) from exc
    audit.log_event(
        user_email=admin.email,
        action=f"users.set_status:{email}->{body.is_active}",
        endpoint=request.url.path,
        status_code=200,
        request_id=_req_id(request),
    )
    return _to_response(updated)


@router.get("/audit-logs", summary="List recent audit log entries (administrator only)", tags=["audit"])
def get_audit_logs(
    limit: int = 100,
    _: User = Depends(require_role(UserRole.ADMINISTRATOR)),
    audit: AuditService = Depends(get_audit_service),
):
    return audit.list_recent(limit=limit)
