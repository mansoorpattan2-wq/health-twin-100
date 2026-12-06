from __future__ import annotations
import secrets
from app.application.interfaces.user_repository import UserRepository
from app.domain.entities.user import User, UserRole
from app.infrastructure.security.jwt_handler import TokenError, create_access_token, create_refresh_token, decode_token
from app.infrastructure.security.password_hasher import hash_password, verify_password


class AuthError(Exception):
    pass


class AuthService:
    def __init__(self, repo: UserRepository):
        self.repo = repo

    def register(
        self,
        email: str,
        password: str,
        full_name: str,
        role: UserRole = UserRole.VIEWER,
        allow_elevated: bool = False,
    ) -> User:
        if role != UserRole.VIEWER and not allow_elevated:
            raise AuthError("Public registration only permits the 'viewer' role")
        if self.repo.get_by_email(email) is not None:
            raise AuthError(f"A user with email '{email}' already exists")
        User.validate_password_strength(password)
        user = User(id=None, email=email, hashed_password=hash_password(password), full_name=full_name, role=role)
        return self.repo.create(user)

    def authenticate(self, email: str, password: str) -> User:
        user = self.repo.get_by_email(email)
        if user is None or not verify_password(password, user.hashed_password):
            raise AuthError("Invalid email or password")
        if not user.is_active:
            raise AuthError("This account has been deactivated")
        return user

    def login(self, email: str, password: str) -> dict:
        user = self.authenticate(email, password)
        return {"access_token": create_access_token(user.email, user.role.value),
                "refresh_token": create_refresh_token(user.email), "token_type": "bearer"}

    def issue_tokens_for_user(self, user: User) -> dict:
        return {
            "access_token": create_access_token(user.email, user.role.value),
            "refresh_token": create_refresh_token(user.email),
            "token_type": "bearer",
        }

    def authenticate_or_provision_firebase(
        self,
        email: str,
        full_name: str | None = None,
        *,
        email_verified: bool = False,
        create_if_missing: bool = True,
    ) -> tuple[User, dict, bool]:
        """Look up user in RBAC repository or provision strictly as VIEWER; never grants elevated claims."""
        normalized = email.strip().lower()
        user = self.repo.get_by_email(email.strip()) or self.repo.get_by_email(normalized)
        was_created = False
        if user is None:
            if not create_if_missing:
                raise AuthError("User account is not provisioned.")
            user = self.repo.create(
                User(
                    id=None,
                    email=normalized,
                    hashed_password=hash_password(secrets.token_urlsafe(36)),
                    full_name=(full_name or normalized.split("@")[0]).strip()[:255],
                    role=UserRole.VIEWER,
                    is_active=True,
                )
            )
            was_created = True
        else:
            if user.role != UserRole.VIEWER and not email_verified:
                raise AuthError(
                    "Verified email is required before linking Firebase authentication to an elevated account"
                )
        if not user.is_active:
            raise AuthError("This account has been deactivated")
        return user, self.issue_tokens_for_user(user), was_created

    def issue_demo_sandbox_session(self, role: UserRole) -> tuple[User, dict]:
        """Issue a JWT session strictly scoped to read-only VIEWER or ANALYST sandbox accounts."""
        if role not in (UserRole.VIEWER, UserRole.ANALYST):
            raise AuthError("Public demo sessions only permit 'viewer' or 'analyst' roles")
        email = f"demo.{role.value}@sandbox.healthtwin.internal"
        display_name = "Demo Viewer (Sandbox)" if role == UserRole.VIEWER else "Demo Analyst (Sandbox)"
        user = self.repo.get_by_email(email)
        if user is None:
            user = self.repo.create(
                User(
                    id=None,
                    email=email,
                    hashed_password=hash_password(secrets.token_urlsafe(36)),
                    full_name=display_name,
                    role=role,
                    is_active=True,
                )
            )
        else:
            changed = False
            if user.role != role:
                user.role = role
                changed = True
            if not user.is_active:
                user.is_active = True
                changed = True
            if changed:
                user = self.repo.update(user)
        return user, self.issue_tokens_for_user(user)

    def refresh(self, refresh_token: str, revoked_repo: object | None = None) -> dict:
        try:
            payload = decode_token(refresh_token, expected_type="refresh")
        except TokenError as exc:
            raise AuthError(str(exc)) from exc
        if revoked_repo is not None and revoked_repo.is_revoked(payload.get("jti")):
            raise AuthError("Refresh token has been revoked")
        user = self.repo.get_by_email(payload["sub"])
        if user is None or not user.is_active:
            raise AuthError("User no longer exists or is inactive")
        return {"access_token": create_access_token(user.email, user.role.value), "token_type": "bearer"}

    def change_password(self, email: str, old_password: str, new_password: str) -> User:
        user = self.authenticate(email, old_password)
        User.validate_password_strength(new_password)
        user.hashed_password = hash_password(new_password)
        return self.repo.update(user)


class UserService:
    def __init__(self, repo: UserRepository):
        self.repo = repo

    def get_profile(self, email: str) -> User:
        user = self.repo.get_by_email(email)
        if user is None:
            raise AuthError("User not found")
        return user

    def update_profile(self, email: str, full_name: str | None) -> User:
        user = self.get_profile(email)
        if full_name:
            user.full_name = full_name
        return self.repo.update(user)

    def assign_role(self, target_email: str, new_role: UserRole) -> User:
        user = self.get_profile(target_email)
        user.role = new_role
        return self.repo.update(user)

    def set_active_status(self, target_email: str, is_active: bool) -> User:
        user = self.get_profile(target_email)
        user.is_active = is_active
        return self.repo.update(user)

    def list_users(self) -> list[User]:
        return self.repo.list_all()
