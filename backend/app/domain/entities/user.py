from __future__ import annotations
from dataclasses import dataclass
from datetime import datetime
from enum import Enum


class UserRole(str, Enum):
    ADMINISTRATOR = "administrator"
    HEALTHCARE_MANAGER = "healthcare_manager"
    ANALYST = "analyst"
    VIEWER = "viewer"


_ROLE_RANK = {UserRole.VIEWER: 0, UserRole.ANALYST: 1, UserRole.HEALTHCARE_MANAGER: 2, UserRole.ADMINISTRATOR: 3}


def role_satisfies(actual: UserRole, required: UserRole) -> bool:
    return _ROLE_RANK[actual] >= _ROLE_RANK[required]


class DomainError(Exception):
    pass


class InvalidEmailError(DomainError):
    pass


class WeakPasswordError(DomainError):
    pass


@dataclass
class User:
    id: int | None
    email: str
    hashed_password: str
    full_name: str
    role: UserRole
    is_active: bool = True
    created_at: datetime | None = None

    def __post_init__(self) -> None:
        if "@" not in self.email or "." not in self.email.split("@")[-1]:
            raise InvalidEmailError(f"'{self.email}' is not a valid email address")

    def can_access(self, required_role: UserRole) -> bool:
        return self.is_active and role_satisfies(self.role, required_role)

    @staticmethod
    def validate_password_strength(plain_password: str) -> None:
        if len(plain_password) < 8:
            raise WeakPasswordError("Password must be at least 8 characters long")
        if plain_password.isalpha() or plain_password.isdigit():
            raise WeakPasswordError("Password must contain a mix of letters and numbers")
