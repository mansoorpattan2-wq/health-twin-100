"""
Change Point Lab (Module 6).

Design rationale
-----------------
Uses the `ruptures` library's PELT algorithm (Pruned Exact Linear Time) as
the primary detector — it finds an exact, penalized-optimal segmentation
without needing to pre-specify the number of change points, which matters
here since we generally don't know in advance how many structural breaks
(if any) a given facility's data contains. `binseg` (binary segmentation)
is offered as a configurable alternative since it is faster and more
stable on longer series if the exact PELT optimum proves too sensitive to
the penalty parameter in practice.

Every detected change point is reported with a concrete magnitude (the
mean-shift between the segments before and after it) rather than just a
timestamp, since a change point with negligible magnitude is operationally
uninteresting even if statistically detected — this keeps the report
honest about which breaks actually matter.
"""

from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np
import pandas as pd
import ruptures as rpt

from src.utils.logging_config import StageTimer, get_logger

logger = get_logger(__name__)


@dataclass
class ChangePoint:
    index: int
    timestamp: str
    magnitude: float
    mean_before: float
    mean_after: float
    operational_interpretation: str


@dataclass
class ChangePointDiagnostics:
    column: str
    method: str
    change_points: list[ChangePoint]

    def to_dict(self) -> dict:
        return {
            "column": self.column,
            "method": self.method,
            "change_points": [
                {
                    "index": cp.index, "timestamp": cp.timestamp, "magnitude": round(cp.magnitude, 4),
                    "mean_before": round(cp.mean_before, 4), "mean_after": round(cp.mean_after, 4),
                    "operational_interpretation": cp.operational_interpretation,
                }
                for cp in self.change_points
            ],
        }

    def to_markdown(self) -> str:
        lines = [f"### `{self.column}` (method: {self.method})", ""]
        if not self.change_points:
            lines.append("No structural breaks detected.")
        for cp in self.change_points:
            lines.append(
                f"- **{cp.timestamp}** — mean shifted from {cp.mean_before:.2f} to {cp.mean_after:.2f} "
                f"(magnitude={cp.magnitude:.2f}). {cp.operational_interpretation}"
            )
        lines.append("")
        return "\n".join(lines)


class ChangePointLab:
    """Detects structural breaks in target time series using ruptures (PELT/BinSeg)."""

    def __init__(self, method: str = "pelt", penalty: float = 10.0, min_size: int = 7):
        self.method = method
        self.penalty = penalty
        self.min_size = min_size

    def analyze(
        self, df: pd.DataFrame, target_columns: list[str], date_column: str
    ) -> dict[str, ChangePointDiagnostics]:
        with StageTimer(logger, "change_point_lab") as timer:
            df = df.sort_values(date_column).reset_index(drop=True)
            results = {}
            for col in target_columns:
                if col not in df.columns:
                    logger.warning(f"change_point_lab: column '{col}' not present, skipping", extra={"stage": "change_point_lab"})
                    continue
                series = df[col]
                dates = pd.to_datetime(df[date_column])
                valid_mask = series.notna()
                if valid_mask.sum() < self.min_size * 3:
                    logger.warning(f"change_point_lab: '{col}' too short for change-point detection", extra={"stage": "change_point_lab"})
                    continue
                results[col] = self._detect(col, series[valid_mask].values, dates[valid_mask].reset_index(drop=True))
            timer.rows_processed = len(df)
            return results

    def _detect(self, col: str, values: np.ndarray, dates: pd.Series) -> ChangePointDiagnostics:
        signal = values.reshape(-1, 1)
        try:
            if self.method == "binseg":
                algo = rpt.Binseg(model="rbf", min_size=self.min_size).fit(signal)
            elif self.method == "window":
                algo = rpt.Window(width=self.min_size * 2, model="rbf").fit(signal)
            else:
                algo = rpt.Pelt(model="rbf", min_size=self.min_size).fit(signal)
            breakpoints = algo.predict(pen=self.penalty)
        except Exception as exc:  # noqa: BLE001
            logger.warning(f"change_point_lab: detection failed for '{col}': {exc}", extra={"stage": "change_point_lab"})
            return ChangePointDiagnostics(column=col, method=self.method, change_points=[])

        breakpoints = [b for b in breakpoints if b < len(values)]  # ruptures includes len(series) as a terminal marker

        change_points = []
        prev = 0
        for bp in breakpoints:
            before = values[prev:bp]
            after_end = breakpoints[breakpoints.index(bp) + 1] if breakpoints.index(bp) + 1 < len(breakpoints) else len(values)
            after = values[bp:after_end]
            if len(before) == 0 or len(after) == 0:
                prev = bp
                continue
            mean_before, mean_after = float(np.mean(before)), float(np.mean(after))
            magnitude = abs(mean_after - mean_before)
            change_points.append(
                ChangePoint(
                    index=int(bp),
                    timestamp=str(dates.iloc[min(bp, len(dates) - 1)].date()),
                    magnitude=magnitude,
                    mean_before=mean_before,
                    mean_after=mean_after,
                    operational_interpretation=self._interpret(mean_before, mean_after, magnitude),
                )
            )
            prev = bp

        return ChangePointDiagnostics(column=col, method=self.method, change_points=change_points)

    def _interpret(self, mean_before: float, mean_after: float, magnitude: float) -> str:
        direction = "increase" if mean_after > mean_before else "decrease"
        relative = magnitude / mean_before if mean_before else float("inf")
        size_desc = "large" if relative > 0.3 else "moderate" if relative > 0.1 else "small"
        return (
            f"A {size_desc} level {direction} (~{relative:.0%} relative change) — worth reviewing against "
            f"known operational events (policy change, capacity change, reporting-system migration) around this date; "
            f"if confirmed as a genuine regime change, consider segmenting or reweighting training data at this point."
        )
