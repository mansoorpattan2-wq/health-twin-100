"""
Institutional Executive PDF Reporting Generator for UAC Operational Intelligence (Phase 0.6).

Generates reproducible, multi-page ReportLab PDF briefs consuming strictly verified
Phase 0.1-0.5 artifacts (historical processed series, benchmark results, ExplainX summaries,
reliability/conformal interval audits, drift/regime reports, decision insights, and optional
saved hypothetical scenarios) without calling scenarios forecasts, without labeling
reliability indicators as probabilities, and without inventing HHS shelter/staffing data.
"""

from __future__ import annotations

import io
import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import pandas as pd
from reportlab.lib import colors
from reportlab.lib.pagesizes import LETTER
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import inch
from reportlab.pdfgen import canvas
from reportlab.platypus import (
    Image,
    PageBreak,
    Paragraph,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)

from src.uac.domain import EXPLICIT_NON_CLAIMS, OFFICIAL_PROJECT_TITLE, PROJECT_DOMAIN, UAC_TARGET_NAMES

NAVY = colors.HexColor("#101F30")
SLATE = colors.HexColor("#17283A")
TEAL = colors.HexColor("#167D83")
AMBER = colors.HexColor("#C28B38")
LIGHT_BG = colors.HexColor("#F4F6F8")
BORDER = colors.HexColor("#D2D8DF")
TEXT_DARK = colors.HexColor("#1B2632")
TEXT_MUTED = colors.HexColor("#5B6B79")

VALID_REPORT_TYPES = {
    "executive",
    "forecast_summary",
    "reliability",
    "drift_regime",
    "scenario_comparison",
    "target_focus",
}


class _NumberedCanvas(canvas.Canvas):
    """Canvas subclass adding institutional header bar and Page X of Y footer."""

    def __init__(self, *args: Any, report_title: str = "HealthTwin AI Executive Report", **kwargs: Any) -> None:
        super().__init__(*args, **kwargs)
        self._saved_page_states: list[dict[str, Any]] = []
        self._report_title = report_title

    def showPage(self) -> None:
        self._saved_page_states.append(dict(self.__dict__))
        self._startPage()

    def save(self) -> None:
        total_pages = len(self._saved_page_states)
        for state in self._saved_page_states:
            self.__dict__.update(state)
            self._draw_chrome(total_pages)
            super().showPage()
        super().save()

    def _draw_chrome(self, total_pages: int) -> None:
        w, h = LETTER
        self.saveState()
        # Top subtle institutional hairline + label
        self.setStrokeColor(TEAL)
        self.setLineWidth(1.2)
        self.line(0.65 * inch, h - 0.52 * inch, w - 0.65 * inch, h - 0.52 * inch)
        self.setFont("Helvetica-Bold", 8)
        self.setFillColor(NAVY)
        self.drawString(0.65 * inch, h - 0.44 * inch, "HEALTHTWIN AI  |  U.S. HHS UAC OPERATIONAL INTELLIGENCE")
        self.setFont("Helvetica", 8)
        self.setFillColor(TEXT_MUTED)
        self.drawRightString(w - 0.65 * inch, h - 0.44 * inch, self._report_title[:60])

        # Bottom footer with page numbering & strict non-clinical/non-forecast reminder
        self.setStrokeColor(BORDER)
        self.setLineWidth(0.75)
        self.line(0.65 * inch, 0.58 * inch, w - 0.65 * inch, 0.58 * inch)
        self.setFont("Helvetica", 7.5)
        self.setFillColor(TEXT_MUTED)
        self.drawString(
            0.65 * inch,
            0.42 * inch,
            "Decision-support brief only; aggregated series (no individual child or facility capacity data).",
        )
        self.drawRightString(w - 0.65 * inch, 0.42 * inch, f"Page {self._pageNumber} of {total_pages}")
        self.restoreState()


class UACPDFReportGenerator:
    """Generates structured, reproducible PDF operational intelligence briefs."""

    def __init__(self, project_root: str | Path) -> None:
        self.project_root = Path(project_root).resolve()

    def _load_json(self, rel_path: str) -> dict[str, Any]:
        p = self.project_root / rel_path
        if not p.exists():
            return {}
        return json.loads(p.read_text(encoding="utf-8"))

    @staticmethod
    def _styled_table(data: list[list[Any]], col_widths: list[float]) -> Table:
        tbl = Table(data, colWidths=col_widths, repeatRows=1)
        tbl.setStyle(
            TableStyle(
                [
                    ("BACKGROUND", (0, 0), (-1, 0), NAVY),
                    ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                    ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                    ("FONTSIZE", (0, 0), (-1, 0), 8.2),
                    ("FONTNAME", (0, 1), (-1, -1), "Helvetica"),
                    ("FONTSIZE", (0, 1), (-1, -1), 7.8),
                    ("TEXTCOLOR", (0, 1), (-1, -1), TEXT_DARK),
                    ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, LIGHT_BG]),
                    ("GRID", (0, 0), (-1, -1), 0.4, BORDER),
                    ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                    ("LEFTPADDING", (0, 0), (-1, -1), 5),
                    ("RIGHTPADDING", (0, 0), (-1, -1), 5),
                    ("TOPPADDING", (0, 0), (-1, -1), 4),
                    ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
                ]
            )
        )
        return tbl

    def _maybe_image(self, rel_path: str, width_in: float = 6.9) -> list[Any]:
        p = self.project_root / rel_path
        if not p.exists():
            return []
        try:
            from PIL import Image as PILImage

            with PILImage.open(p) as im:
                iw, ih = im.size
            aspect = ih / max(1, iw)
            w = width_in * inch
            h = min(3.4 * inch, w * aspect)
            return [Image(str(p), width=w, height=h), Spacer(1, 0.1 * inch)]
        except Exception:
            return []

    def generate_pdf_bytes(
        self,
        report_type: str = "executive",
        target: str | None = None,
        horizon_key: str = "cal_7d",
        date_start: str | None = None,
        date_end: str | None = None,
        scenarios: list[dict[str, Any]] | None = None,
        generated_by: str | None = None,
    ) -> bytes:
        if report_type not in VALID_REPORT_TYPES:
            raise ValueError(f"Invalid report_type '{report_type}'. Valid: {sorted(VALID_REPORT_TYPES)}")
        if target is not None and target not in UAC_TARGET_NAMES:
            raise ValueError(f"Unknown target '{target}'. Valid: {UAC_TARGET_NAMES}")

        df = pd.read_csv(self.project_root / "data/uac_processed/uac_processed_latest.csv")
        df = df.sort_values("date").reset_index(drop=True)
        if date_start:
            df = df[df["date"] >= date_start]
        if date_end:
            df = df[df["date"] <= date_end]

        ins_all = self._load_json("reports/uac_decision_engine/uac_decision_insights_summary.json")
        rel_rep = self._load_json("reports/uac_explainability/uac_reliability_report.json")
        exp_rep = self._load_json("reports/uac_explainability/uac_explainx_summary.json")
        drift_rep = self._load_json("reports/uac_explainability/uac_drift_monitoring.json")
        reg_rep = self._load_json("reports/uac_explainability/uac_regime_analysis.json")
        scen_suite = self._load_json("reports/uac_decision_engine/uac_scenario_benchmark_suite.json")

        buf = io.BytesIO()
        title_map = {
            "executive": "Executive Operational Intelligence Brief",
            "forecast_summary": "Multi-Horizon Forecast Summary Report",
            "reliability": "Forecast Reliability & Conformal Interval Audit",
            "drift_regime": "Drift Monitoring & Regime Comparison Report",
            "scenario_comparison": "Hypothetical Scenario Comparison Brief",
            "target_focus": f"Target Deep-Dive Report ({target or 'hhs_care_population'})",
        }
        rep_title = title_map[report_type]

        doc = SimpleDocTemplate(
            buf,
            pagesize=LETTER,
            leftMargin=0.65 * inch,
            rightMargin=0.65 * inch,
            topMargin=0.72 * inch,
            bottomMargin=0.72 * inch,
            title=rep_title,
            author="HealthTwin AI",
        )

        styles = getSampleStyleSheet()
        h1 = ParagraphStyle("HTH1", parent=styles["Heading1"], fontSize=17, textColor=NAVY, spaceAfter=6)
        h2 = ParagraphStyle("HTH2", parent=styles["Heading2"], fontSize=11.5, textColor=TEAL, spaceBefore=10, spaceAfter=4)
        body = ParagraphStyle("HTBody", parent=styles["Normal"], fontSize=8.8, leading=12.2, textColor=TEXT_DARK)
        small = ParagraphStyle("HTSmall", parent=styles["Normal"], fontSize=7.8, leading=10.5, textColor=TEXT_MUTED)
        warn_style = ParagraphStyle(
            "HTWarn", parent=styles["Normal"], fontSize=8.3, leading=11.5, textColor=NAVY, backColor=LIGHT_BG
        )

        story: list[Any] = []
        gen_ts = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
        active_hk = horizon_key if horizon_key in (ins_all.get("horizons") or {}) else "cal_7d"
        hk_digest = (ins_all.get("horizons") or {}).get(active_hk, {})
        active_targets = [target] if target else list(UAC_TARGET_NAMES)

        # 1. Title & Provenance
        story.append(Paragraph(f"{rep_title}", h1))
        story.append(Paragraph(f"<b>{OFFICIAL_PROJECT_TITLE}</b> — {PROJECT_DOMAIN}", body))
        story.append(Spacer(1, 0.06 * inch))
        date_min = str(df["date"].iloc[0]) if not df.empty else "N/A"
        date_max = str(df["date"].iloc[-1]) if not df.empty else "N/A"
        prov_text = (
            f"Generated: {gen_ts} | Report Type: {report_type} | Horizon Focus: {active_hk} | "
            f"Observed Window: {date_min} to {date_max} ({len(df)} populated obs)"
            + (f" | Requested By: {generated_by}" if generated_by else "")
        )
        story.append(Paragraph(prov_text, small))
        story.append(Spacer(1, 0.08 * inch))

        # 2. Scope & Boundary Banner
        story.append(
            Paragraph(
                "<b>Strict Scope & Methodological Notice:</b> Aggregated program-level operational series only. "
                "Reliability indicators (0–100) are composite operational metrics, <b>NOT probabilities of forecast correctness</b>. "
                "Hypothetical scenario outputs represent deterministic arithmetic exploration, <b>NOT independently trained forecasts</b>. "
                "Official UAC source records contain zero shelter bed capacities, staffing levels, budgets, or child-level clinical data.",
                warn_style,
            )
        )

        # 3. Latest Historical Observations & Horizon Forecasts Summary
        if report_type in {"executive", "forecast_summary", "target_focus"}:
            story.append(Paragraph(f"1. Historical Observations & {active_hk} Baseline Forecast Summary", h2))
            rows = [
                [
                    "Target",
                    "Champion",
                    "Latest Obs",
                    f"Forecast ({active_hk})",
                    "Direction",
                    "Raw 80% Conformal PI",
                    "Rel. Ind.",
                ]
            ]
            for t in active_targets:
                t_ins = (hk_digest.get("targets") or {}).get(t, {})
                itp = t_ins.get("interpretation", {})
                fs = itp.get("forecast_summary", {})
                hc = itp.get("historical_context", {})
                unc = itp.get("uncertainty_context", {})
                pi80 = unc.get("prediction_interval_80", {})
                prov = itp.get("provenance", {})
                pi_str = (
                    f"[{pi80.get('raw_calibrated_lower'):.1f}, {pi80.get('raw_calibrated_upper'):.1f}]"
                    if pi80.get("status") == "ready"
                    else "unavailable"
                )
                rows.append(
                    [
                        t,
                        str(prov.get("champion_model", "N/A")),
                        f"{hc.get('latest_observed_value', 'N/A')}",
                        f"{fs.get('point_forecast', 'N/A')}",
                        str(fs.get("forecast_direction", "N/A")),
                        pi_str,
                        f"{unc.get('reliability_indicator', 'N/A')}",
                    ]
                )
            story.append(
                self._styled_table(
                    rows,
                    [1.75 * inch, 0.85 * inch, 0.72 * inch, 0.85 * inch, 0.72 * inch, 1.48 * inch, 0.68 * inch],
                )
            )
            story.append(Spacer(1, 0.08 * inch))

            if report_type in {"executive", "forecast_summary"}:
                # Target x Horizon matrix across 7 horizons
                story.append(Paragraph("2. Multi-Horizon Point Forecasts (obs_1..cal_30d)", h2))
                h_cols = ["obs_1", "obs_2", "obs_3", "obs_6", "cal_7d", "cal_14d", "cal_30d"]
                m_rows = [["Target"] + h_cols]
                for t in active_targets:
                    vals = [t]
                    for hk in h_cols:
                        pt = (
                            ((ins_all.get("horizons") or {}).get(hk, {}).get("targets") or {})
                            .get(t, {})
                            .get("interpretation", {})
                            .get("forecast_summary", {})
                            .get("point_forecast")
                        )
                        vals.append(f"{pt:.1f}" if pt is not None else "N/A")
                    m_rows.append(vals)
                story.append(self._styled_table(m_rows, [1.8 * inch] + [0.75 * inch] * 7))
                story.extend(self._maybe_image("reports/uac_decision_engine/figures/fig06_historical_vs_multih_forecast_trend.png"))

        # 4. Reliability, Small-Sample Conformal & ExplainX
        if report_type in {"executive", "reliability", "target_focus"}:
            story.append(Paragraph("3. Reliability Audit, Small-Sample Intervals & ExplainX Provenance", h2))
            rel_rows = [
                ["Target (cal_7d)", "Method (ExplainX)", "SHAP?", "Full MAE", "Locked 2025 MAE", "80% Cov (n_eval)", "Warning"]
            ]
            for t in active_targets:
                rec = None
                for h in ((rel_rep.get("targets") or {}).get(t, {}).get("horizons") or []):
                    if h.get("horizon_key") == active_hk:
                        rec = h
                        break
                ex = ((exp_rep.get("targets") or {}).get(t, {}) or {}).get(active_hk, {})
                if rec:
                    rc80 = (rec.get("interval_summary_80") or {}).get("rolling_oos_conformal", {})
                    km = rec.get("key_metrics", {})
                    rel_rows.append(
                        [
                            t,
                            str(ex.get("explanation_method", "N/A"))[:22],
                            "Yes" if ex.get("shap_applicable") else "No",
                            f"{km.get('full_mae', 'N/A')}",
                            f"{km.get('locked_2025_mae', 'N/A')}",
                            f"{rc80.get('empirical_coverage', 'N/A')} (n={rc80.get('evaluated_sample_size', '?')})",
                            "n<15" if rec.get("small_sample_calibration_warning") else "OK",
                        ]
                    )
            story.append(
                self._styled_table(
                    rel_rows,
                    [1.55 * inch, 1.35 * inch, 0.45 * inch, 0.72 * inch, 0.9 * inch, 1.25 * inch, 0.65 * inch],
                )
            )
            story.append(Spacer(1, 0.06 * inch))
            story.append(
                Paragraph(
                    "Note: Small-sample empirical coverage (n_eval=8–9 out-of-sample origins) carries wide Binomial Wilson intervals "
                    "and does NOT guarantee exact future coverage. Statistical and baseline models do NOT emit SHAP values; "
                    "SHAP attributions reflect statistical association, not causal impact.",
                    small,
                )
            )
            if report_type == "reliability":
                story.extend(self._maybe_image("reports/uac_explainability/figures/fig01_reliability_heatmap_targets_x_horizons.png"))
                story.extend(self._maybe_image("reports/uac_explainability/figures/fig07_interval_coverage_vs_nominal_with_wilson_ci.png"))

        # 5. Drift Monitoring, Regimes & Obs-5 Alignment
        if report_type in {"executive", "drift_regime", "target_focus"}:
            story.append(Paragraph("4. Drift Alerts, 2024 vs 2025 Regimes & Seasonal s=5 Alignment", h2))
            td_map = drift_rep.get("target_distribution_drift") or {}
            d_rows = [["Target", "2024 Mean", "2025 Mean", "Shift %", "PSI", "Severity"]]
            for t in active_targets:
                td = td_map.get(t, {})
                d_rows.append(
                    [
                        t,
                        f"{td.get('mean_2024', 'N/A')}",
                        f"{td.get('mean_2025', 'N/A')}",
                        f"{td.get('mean_shift_pct', 'N/A')}%",
                        f"{td.get('psi', 'N/A')}",
                        str(td.get("severity", "N/A")),
                    ]
                )
            story.append(self._styled_table(d_rows, [1.85 * inch, 0.9 * inch, 0.9 * inch, 0.85 * inch, 0.85 * inch, 0.95 * inch]))
            story.append(Spacer(1, 0.06 * inch))

            s5 = reg_rep.get("seasonal_obs5_alignment_audit") or {}
            rk = (reg_rep.get("regime_comparison") or {}).get("model_rank_stability_summary") or {}
            story.append(
                Paragraph(
                    f"<b>Regime & Cadence Audit:</b> Between 2024 and 2025, best-MAE winner changed on "
                    f"<b>{rk.get('winner_changed_2024_vs_2025_count', '?')}/{rk.get('evaluated_target_horizons', '?')}</b> target-horizons "
                    f"(mean Spearman rank corr = {rk.get('mean_spearman_rank_corr', '?')}). Fixed 5-observation lag (t-5) matches "
                    f"the exact calendar weekday on <b>{s5.get('same_weekday_match_count', '?')}/{s5.get('total_valid_lag5_pairs', '?')} "
                    f"({s5.get('same_weekday_match_rate', 0):.2%})</b> observations, spanning {s5.get('calendar_span_days_min', '?')}–"
                    f"{s5.get('calendar_span_days_max', '?')} calendar days due to Sun–Thu skips and holidays.",
                    body,
                )
            )
            if report_type == "drift_regime":
                story.extend(self._maybe_image("reports/uac_explainability/figures/fig11_drift_psi_and_ks_heatmap.png"))
                story.extend(self._maybe_image("reports/uac_explainability/figures/fig13_obs5_seasonal_alignment_audit.png"))

        # 6. Decision Signals & Recommendations
        if report_type in {"executive", "target_focus"}:
            story.append(Paragraph("5. Operational Signals & Evidence-Backed Review Suggestions", h2))
            recs = [
                r
                for r in (hk_digest.get("recommendations") or [])
                if (target is None or r.get("target") == target)
            ][:6]
            rec_rows = [["Target", "Severity", "Triggering Evidence", "Recommended Review Action"]]
            for r in recs:
                rec_rows.append(
                    [
                        str(r.get("target")),
                        str(r.get("severity")),
                        Paragraph(str(r.get("triggering_evidence", ""))[:110], small),
                        Paragraph(str(r.get("recommended_review_action", ""))[:120], small),
                    ]
                )
            story.append(self._styled_table(rec_rows, [1.55 * inch, 0.72 * inch, 2.25 * inch, 2.53 * inch]))

        # 7. Hypothetical Scenario Comparisons
        if report_type in {"executive", "scenario_comparison"}:
            story.append(PageBreak())
            story.append(
                Paragraph(
                    "6. Hypothetical Scenario Comparisons (HYPOTHETICAL SCENARIO — NOT AN ACTUAL FORECAST)",
                    h2,
                )
            )
            scen_list = scenarios if scenarios else (scen_suite.get("scenarios") or [])
            if scen_list:
                s_rows = [["Scenario Name", "Target", "Horizon", "Baseline", "Hypothetical", "Abs Diff", "Rel Diff"]]
                for s in scen_list[:10]:
                    ho = s.get("hypothetical_output", {})
                    bf = s.get("baseline_forecast", {})
                    pct = ho.get("percentage_difference")
                    s_rows.append(
                        [
                            Paragraph(str(s.get("scenario_name", ""))[:40], small),
                            str(s.get("target")),
                            str(s.get("horizon_key")),
                            f"{bf.get('point_forecast', 'N/A')}",
                            f"{ho.get('adjusted_indicator', 'N/A')}",
                            f"{ho.get('absolute_difference', 'N/A')}",
                            f"{pct:+.2f}%" if pct is not None else "N/A",
                        ]
                    )
                story.append(
                    self._styled_table(
                        s_rows,
                        [2.05 * inch, 1.35 * inch, 0.62 * inch, 0.72 * inch, 0.82 * inch, 0.72 * inch, 0.72 * inch],
                    )
                )
            else:
                story.append(Paragraph("No persisted or reference scenarios supplied.", small))
            story.append(Spacer(1, 0.08 * inch))
            story.extend(self._maybe_image("reports/uac_decision_engine/figures/fig05_scenario_comparison_matrix_chart.png"))

        # 8. Methodology, Caveats & Explicit Non-Claims
        story.append(Paragraph("7. Methodology, Limitations & Governance Disclaimers", h2))
        for item in EXPLICIT_NON_CLAIMS:
            story.append(Paragraph(f"• {item}", small))
        story.append(
            Paragraph(
                "• Transfer-discharge imbalance proxy (`cbp_transfers - hhs_discharges`) is NOT an exact HHS care census accounting identity; adjusting CBP transfers does not imply deterministic or causal changes in HHS care population.",
                small,
            )
        )

        doc.build(
            story,
            canvasmaker=lambda *a, **kw: _NumberedCanvas(*a, report_title=rep_title, **kw),
        )
        return buf.getvalue()
