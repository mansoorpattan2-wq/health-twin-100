from __future__ import annotations
from sqlalchemy.orm import Session
from app.application.interfaces.user_repository import UserRepository
from app.domain.entities.user import User, UserRole
from app.infrastructure.database.models import UserModel


def _to_entity(row: UserModel) -> User:
    return User(id=row.id, email=row.email, hashed_password=row.hashed_password, full_name=row.full_name,
                role=UserRole(row.role), is_active=row.is_active, created_at=row.created_at)


class SqlAlchemyUserRepository(UserRepository):
    def __init__(self, db: Session):
        self.db = db

    def get_by_id(self, user_id: int) -> User | None:
        row = self.db.get(UserModel, user_id)
        return _to_entity(row) if row else None

    def get_by_email(self, email: str) -> User | None:
        row = self.db.query(UserModel).filter(UserModel.email == email).first()
        return _to_entity(row) if row else None

    def create(self, user: User) -> User:
        row = UserModel(email=user.email, hashed_password=user.hashed_password, full_name=user.full_name,
                         role=user.role.value, is_active=user.is_active)
        self.db.add(row)
        self.db.commit()
        self.db.refresh(row)
        return _to_entity(row)

    def update(self, user: User) -> User:
        row = self.db.get(UserModel, user.id)
        if row is None:
            raise ValueError(f"User {user.id} not found")
        row.full_name = user.full_name
        row.role = user.role.value
        row.is_active = user.is_active
        row.hashed_password = user.hashed_password
        self.db.commit()
        self.db.refresh(row)
        return _to_entity(row)

    def list_all(self) -> list[User]:
        return [_to_entity(r) for r in self.db.query(UserModel).all()]
