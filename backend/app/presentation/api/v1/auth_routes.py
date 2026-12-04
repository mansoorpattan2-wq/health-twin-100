from __future__ import annotations
from fastapi import APIRouter, Depends, HTTPException, Request, status

from app.application.services.audit_service import AuditService
from app.application.services.auth_service import AuthError, AuthService, UserService
from app.domain.entities.user import DomainError, User, UserRole
from app.presentation.dependencies.deps import get_audit_service, get_auth_service, get_current_user, get_user_service, require_role
from app.presentation.schemas.auth_schemas import (
    ChangePasswordRequest, LoginRequest, RefreshRequest, RegisterRequest,
    RoleAssignmentRequest, StatusUpdateRequest, TokenResponse, UpdateProfileRequest, UserResponse,
)

router = APIRouter()


def _to_response(user: User) -> UserResponse:
    return UserResponse(id=user.id, email=user.email, full_name=user.full_name, role=user.role, is_active=user.is_active, created_at=user.created_at)


def _req_id(request: Request) -> str:
    return getattr(request.state, "request_id", "unknown")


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
    try:
        tokens = auth_service.login(body.email, body.password)
    except AuthError as exc:
        audit.log_event(
            user_email=body.email,
            action="auth.login.failed",
            endpoint=request.url.path,
            status_code=status.HTTP_401_UNAUTHORIZED,
            request_id=_req_id(request),
        )
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, str(exc)) from exc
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
    audit: AuditService = Depends(get_audit_service),
):
    try:
        tokens = auth_service.refresh(body.refresh_token)
    except AuthError as exc:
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


@router.post("/auth/logout", status_code=204, summary="Log out (stateless JWT; client discards tokens)", tags=["auth"])
def logout(
    request: Request,
    user: User = Depends(get_current_user),
    audit: AuditService = Depends(get_audit_service),
):
    audit.log_event(
        user_email=user.email,
        action="auth.logout",
        endpoint=request.url.path,
        status_code=204,
        request_id=_req_id(request),
    )
    return None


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
