"""
Structured logging configuration for the HealthTwin AI data platform.

Design rationale
-----------------
Every module in this platform logs through a logger obtained from
`get_logger(__name__)` rather than ad-hoc `print()` calls. Logs are emitted
as single-line JSON so they can be ingested by a log aggregator (e.g.
CloudWatch, ELK, Loki) without a custom parser, while still being readable
in a terminal during local development.

Each pipeline run gets a `run_id` bound to every log line it emits (via
`bind_run_id`), so every log line for a given execution can be filtered
and reconstructed into a single timeline — this is what "start / finish /
warnings / errors / runtime / rows processed / output location" (required
by every module) resolves to in practice: structured fields on every line,
not free-text sentences.
"""

from __future__ import annotations

import json
import logging
import sys
import time
import uuid
from contextvars import ContextVar
from pathlib import Path
from typing import Any

_run_id_ctx: ContextVar[str] = ContextVar("run_id", default="unbound")


def bind_run_id(run_id: str | None = None) -> str:
    """Bind a run ID to the current execution context. Generates one if not given."""
    run_id = run_id or uuid.uuid4().hex[:12]
    _run_id_ctx.set(run_id)
    return run_id


class JsonFormatter(logging.Formatter):
    """Formats log records as single-line JSON with structured extra fields."""

    RESERVED = {
        "name", "msg", "args", "levelname", "levelno", "pathname", "filename",
        "module", "exc_info", "exc_text", "stack_info", "lineno", "funcName",
        "created", "msecs", "relativeCreated", "thread", "threadName",
        "processName", "process", "taskName", "message",
    }

    def format(self, record: logging.LogRecord) -> str:
        payload: dict[str, Any] = {
            "timestamp": time.strftime("%Y-%m-%dT%H:%M:%S", time.gmtime(record.created)),
            "level": record.levelname,
            "logger": record.name,
            "message": record.getMessage(),
            "run_id": _run_id_ctx.get(),
        }
        for key, value in record.__dict__.items():
            if key not in self.RESERVED and not key.startswith("_"):
                payload[key] = value
        if record.exc_info:
            payload["exception"] = self.formatException(record.exc_info)
        return json.dumps(payload, default=str)


def get_logger(
    name: str,
    log_dir: str | Path = "logs",
    level: str = "INFO",
) -> logging.Logger:
    """
    Return a module-level logger configured with a JSON stream handler and a
    JSON file handler (logs/<name>.log). Idempotent: calling this twice for
    the same name will not duplicate handlers.
    """
    logger = logging.getLogger(name)
    if logger.handlers:
        return logger

    logger.setLevel(getattr(logging, level.upper(), logging.INFO))
    formatter = JsonFormatter()

    stream_handler = logging.StreamHandler(sys.stdout)
    stream_handler.setFormatter(formatter)
    logger.addHandler(stream_handler)

    log_path = Path(log_dir)
    log_path.mkdir(parents=True, exist_ok=True)
    file_handler = logging.FileHandler(log_path / "pipeline.log")
    file_handler.setFormatter(formatter)
    logger.addHandler(file_handler)

    logger.propagate = False
    return logger


class StageTimer:
    """
    Context manager that logs a stage's start/finish/runtime/error state
    consistently across every module, so "start, finish, warnings, errors,
    runtime, rows processed, output location" is enforced by structure
    rather than left to each module to remember to log manually.

    Usage:
        with StageTimer(logger, "ingestion", extra={"file": path}) as t:
            ... do work ...
            t.rows_processed = len(df)
            t.output_location = str(out_path)
    """

    def __init__(self, logger: logging.Logger, stage_name: str, extra: dict[str, Any] | None = None):
        self.logger = logger
        self.stage_name = stage_name
        self.extra = extra or {}
        self.rows_processed: int | None = None
        self.output_location: str | None = None
        self._start: float = 0.0

    def __enter__(self) -> "StageTimer":
        self._start = time.perf_counter()
        self.logger.info(f"{self.stage_name}: start", extra={"stage": self.stage_name, **self.extra})
        return self

    def __exit__(self, exc_type, exc_val, exc_tb) -> bool:
        runtime_seconds = round(time.perf_counter() - self._start, 4)
        if exc_type is not None:
            self.logger.error(
                f"{self.stage_name}: failed",
                extra={
                    "stage": self.stage_name,
                    "runtime_seconds": runtime_seconds,
                    "error_type": exc_type.__name__,
                    "error_message": str(exc_val),
                    **self.extra,
                },
            )
            return False  # do not suppress the exception
        self.logger.info(
            f"{self.stage_name}: finish",
            extra={
                "stage": self.stage_name,
                "runtime_seconds": runtime_seconds,
                "rows_processed": self.rows_processed,
                "output_location": self.output_location,
                **self.extra,
            },
        )
        return False
