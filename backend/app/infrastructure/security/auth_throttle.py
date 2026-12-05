"""Per-app failed-login exponential backoff tracker for authentication hardening."""

from __future__ import annotations

import threading
import time


class AuthThrottleTracker:
    """Tracks consecutive authentication failures per (client_ip, identifier) with bounded backoff."""

    def __init__(self, max_failed_attempts: int = 5, base_backoff_seconds: int = 15, max_lockout_seconds: int = 300) -> None:
        self.max_failed_attempts = max_failed_attempts
        self.base_backoff_seconds = base_backoff_seconds
        self.max_lockout_seconds = max_lockout_seconds
        self._lock = threading.Lock()
        self._records: dict[tuple[str, str], tuple[int, float]] = {}

    def check_lockout(self, client_ip: str, identifier: str) -> float:
        key = (client_ip or "unknown", (identifier or "").strip().lower())
        now = time.monotonic()
        with self._lock:
            entry = self._records.get(key)
            if not entry:
                return 0.0
            _count, locked_until = entry
            if locked_until > now:
                return locked_until - now
            return 0.0

    def record_failure(self, client_ip: str, identifier: str) -> float:
        key = (client_ip or "unknown", (identifier or "").strip().lower())
        now = time.monotonic()
        with self._lock:
            count, _locked_until = self._records.get(key, (0, 0.0))
            count += 1
            lockout = 0.0
            if count >= self.max_failed_attempts:
                exp = min(6, count - self.max_failed_attempts)
                lockout = float(min(self.max_lockout_seconds, self.base_backoff_seconds * (2 ** exp)))
            self._records[key] = (count, now + lockout if lockout > 0 else 0.0)
            return lockout

    def clear(self, client_ip: str, identifier: str) -> None:
        key = (client_ip or "unknown", (identifier or "").strip().lower())
        with self._lock:
            self._records.pop(key, None)
