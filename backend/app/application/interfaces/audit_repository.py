from __future__ import annotations
from abc import ABC, abstractmethod
from dataclasses import dataclass


@dataclass
class AuditEntry:
    user_email: str | None
    action: str
    endpoint: str
    status_code: int
    request_id: str


class AuditRepository(ABC):
    @abstractmethod
    def record(self, entry: AuditEntry) -> None: ...

    @abstractmethod
    def list_recent(self, limit: int = 100) -> list[dict]: ...
