"""Shared UI Components, Epistemic Badges & Interactive Plotly Chart Builders (Phase 0.6)."""

from __future__ import annotations

from typing import Any

import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from dashboard.theme import PALETTE

TARGET_DISPLAY_NAMES = {
    "hhs_care_population": "Children in HHS Care",
    "hhs_discharges": "HHS Discharges",
    "cbp_custody_population": "Children in CBP Custody",
    "cbp_transfers": "CBP Transfers Out",
    "transfer_discharge_imbalance_proxy": "Transfer–Discharge Imbalance Proxy",
}

HORIZON_OPTIONS = [
    ("obs_1", "obs", 1, "obs_1 (Next 1 Reporting Obs)"),
    ("obs_2", "obs", 2, "obs_2 (Next 2 Reporting Obs)"),
    ("obs_3", "obs", 3, "obs_3 (Next 3 Reporting Obs)"),
    ("obs_6", "obs", 6, "obs_6 (Next 6 Reporting Obs)"),
    ("cal_7d", "cal", 7, "cal_7d (7 Calendar Days)"),
    ("cal_14d", "cal", 14, "cal_14d (14 Calendar Days)"),
    ("cal_30d", "cal", 30, "cal_30d (30 Calendar Days)"),
]


def parse_horizon_label(label: str) -> tuple[str, str, int]:
    for hk, ht, hv, lbl in HORIZON_OPTIONS:
        if lbl == label or hk == label:
            return hk, ht, hv
    return "cal_7d", "cal", 7


def render_screen_header(kicker: str, title: str, description: str) -> None:
    st.markdown(
        f"""
        <div class="ht-page-header ht-fade-panel">
          <div class="ht-kicker">{kicker}</div>
          <h2 class="ht-page-title">{title}</h2>
          <p class="ht-page-desc">{description}</p>
        </div>
        """,
        unsafe_allow_html=True,
    )


def badge_html(kind: str, text: str) -> str:
    cls = {
        "observed": "ht-badge-observed",
        "forecast": "ht-badge-forecast",
        "hypothetical": "ht-badge-hypothetical",
    }.get(kind, "ht-badge-observed")
    return f'<span class="ht-badge {cls}">{text}</span>'


def severity_html(severity: str) -> str:
    sev = str(severity).upper()
    return f'<span class="ht-badge ht-sev-{sev}">{sev}</span>'


def render_unavailable_panel(title: str, reason: str) -> None:
    st.markdown(
        f"""
        <div class="ht-surface-card">
          <div class="ht-card-label">DATA / SERVICE UNAVAILABLE</div>
          <div class="ht-body-text" style="margin-top:4px;"><strong>{title}:</strong> {reason}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_non_causal_banner(extra: str = "") -> None:
    txt = (
        "<strong>Decision-Support Boundary:</strong> Aggregated U.S. HHS UAC operational metrics only. "
        "Feature attributions do NOT prove causation, reliability indicators (0–100) are NOT probabilities "
        "of forecast correctness, and hypothetical scenarios are deterministic arithmetic — NOT live HHS forecasts or shelter capacity estimates."
    )
    if extra:
        txt += f" {extra}"
    st.markdown(f'<div class="ht-disclaimer">{txt}</div>', unsafe_allow_html=True)


def plotly_layout_defaults(title: str = "", height: int = 380) -> dict[str, Any]:
    return {
        "title": {"text": title, "font": {"size": 14, "color": PALETTE["ivory"]}},
        "height": height,
        "paper_bgcolor": PALETTE["surface"],
        "plot_bgcolor": PALETTE["bg"],
        "font": {"color": PALETTE["ivory"], "size": 12},
        "margin": {"l": 48, "r": 24, "t": 44, "b": 42},
        "xaxis": {"gridcolor": "rgba(132,147,161,0.14)", "zerolinecolor": "rgba(132,147,161,0.28)"},
        "yaxis": {"gridcolor": "rgba(132,147,161,0.14)", "zerolinecolor": "rgba(132,147,161,0.28)"},
        "legend": {"bgcolor": "rgba(16,31,48,0.65)", "bordercolor": "rgba(132,147,161,0.25)", "borderwidth": 1},
        "hovermode": "x unified",
    }


def build_history_plus_forecast_chart(
    history_obs: list[dict[str, Any]],
    forecast_points: list[dict[str, Any]],
    target_label: str,
    use_non_neg_display: bool = False,
) -> go.Figure:
    """Renders observed trajectory cleanly separated from persisted forecast & 80%/95% intervals."""
    fig = go.Figure()
    if history_obs:
        dates = [o["date"] for o in history_obs]
        vals = [o["value"] for o in history_obs]
        fig.add_trace(
            go.Scatter(
                x=dates,
                y=vals,
                mode="lines+markers",
                name="Observed Agency Series",
                line={"color": PALETTE["ivory"], "width": 2.2},
                marker={"size": 4, "color": PALETTE["ivory"]},
            )
        )
        anchor_date = dates[-1]
        anchor_val = vals[-1]
    else:
        anchor_date, anchor_val = None, None

    if forecast_points:
        f_dates = [p["expected_observation_timestamp"] for p in forecast_points if p.get("point_forecast") is not None]
        f_pts = [p["point_forecast"] for p in forecast_points if p.get("point_forecast") is not None]
        lo80 = [
            max(0.0, p["lower_80"]) if (use_non_neg_display and p.get("lower_80") is not None) else p.get("lower_80")
            for p in forecast_points
            if p.get("point_forecast") is not None
        ]
        hi80 = [p.get("upper_80") for p in forecast_points if p.get("point_forecast") is not None]
        lo95 = [
            max(0.0, p["lower_95"]) if (use_non_neg_display and p.get("lower_95") is not None) else p.get("lower_95")
            for p in forecast_points
            if p.get("point_forecast") is not None
        ]
        hi95 = [p.get("upper_95") for p in forecast_points if p.get("point_forecast") is not None]

        if anchor_date is not None and f_dates:
            x_line = [anchor_date] + f_dates
            y_line = [anchor_val] + f_pts
        else:
            x_line, y_line = f_dates, f_pts

        if all(x is not None for x in lo95) and all(x is not None for x in hi95) and f_dates:
            fig.add_trace(
                go.Scatter(
                    x=f_dates + f_dates[::-1],
                    y=hi95 + lo95[::-1],
                    fill="toself",
                    fillcolor="rgba(22, 125, 131, 0.14)",
                    line={"color": "rgba(22, 125, 131, 0.0)"},
                    name="95% Conformal Interval",
                    hoverinfo="skip",
                )
            )
        if all(x is not None for x in lo80) and all(x is not None for x in hi80) and f_dates:
            fig.add_trace(
                go.Scatter(
                    x=f_dates + f_dates[::-1],
                    y=hi80 + lo80[::-1],
                    fill="toself",
                    fillcolor="rgba(22, 125, 131, 0.28)",
                    line={"color": "rgba(22, 125, 131, 0.0)"},
                    name="80% Conformal Interval",
                    hoverinfo="skip",
                )
            )
        if f_dates:
            fig.add_trace(
                go.Scatter(
                    x=x_line,
                    y=y_line,
                    mode="lines+markers",
                    name="Persisted Champion Forecast",
                    line={"color": "#4FD1D8", "width": 2.6, "dash": "dot"},
                    marker={"size": 7, "color": PALETTE["amber"], "symbol": "diamond"},
                )
            )

    fig.update_layout(**plotly_layout_defaults(f"{target_label} — Observed vs Persisted Multi-Horizon Trajectory", height=390))
    fig.update_yaxes(title_text="Children (Aggregate Count / Proxy)")
    return fig


def build_care_load_3d_landscape(
    insights_by_horizon: dict[str, dict[str, Any]],
    target: str = "hhs_care_population",
) -> go.Figure | None:
    """
    Purposeful 3D temporal surface visualizing Baseline Forecast, 80% Lower & 80% Upper
    bounds across all 7 forecast horizons simultaneously (with 2D fallback supported cleanly).
    """
    ordered = ["obs_1", "obs_2", "obs_3", "obs_6", "cal_7d", "cal_14d", "cal_30d"]
    xs, labels, lo_vals, pt_vals, hi_vals = [], [], [], [], []
    for idx, hk in enumerate(ordered):
        t_itp = ((insights_by_horizon.get(hk) or {}).get("targets") or {}).get(target, {}).get("interpretation", {})
        if t_itp.get("status") != "ready":
            continue
        pt = t_itp["forecast_summary"]["point_forecast"]
        pi80 = t_itp["uncertainty_context"].get("prediction_interval_80") or {}
        lo = pi80.get("raw_calibrated_lower")
        hi = pi80.get("raw_calibrated_upper")
        if lo is None or hi is None:
            continue
        xs.append(idx)
        labels.append(hk)
        lo_vals.append(float(lo))
        pt_vals.append(float(pt))
        hi_vals.append(float(hi))

    if len(xs) < 2:
        return None

    z_mat = np.array([lo_vals, pt_vals, hi_vals], dtype=float)
    fig = go.Figure(
        data=[
            go.Surface(
                x=xs,
                y=[0, 1, 2],
                z=z_mat,
                colorscale=[[0.0, "#17283A"], [0.5, "#167D83"], [1.0, "#D5A45B"]],
                opacity=0.92,
                showscale=True,
                colorbar={"title": "Children"},
                hovertemplate="Horizon idx: %{x}<br>Band tier (0=Lo,1=Pt,2=Hi): %{y}<br>Value: %{z:.1f}<extra></extra>",
            )
        ]
    )
    fig.update_layout(
        title={"text": f"3D Forecast & 80% Uncertainty Manifold — {TARGET_DISPLAY_NAMES.get(target, target)}", "font": {"size": 14, "color": PALETTE["ivory"]}},
        height=410,
        paper_bgcolor=PALETTE["surface"],
        font={"color": PALETTE["ivory"], "size": 11},
        margin={"l": 10, "r": 10, "t": 44, "b": 10},
        scene={
            "xaxis": {"title": "Horizon", "tickvals": xs, "ticktext": labels, "backgroundcolor": PALETTE["bg"], "gridcolor": "rgba(132,147,161,0.2)"},
            "yaxis": {"title": "Interval Slice", "tickvals": [0, 1, 2], "ticktext": ["80% Lower", "Point Forecast", "80% Upper"], "backgroundcolor": PALETTE["bg"], "gridcolor": "rgba(132,147,161,0.2)"},
            "zaxis": {"title": "Children", "backgroundcolor": PALETTE["bg"], "gridcolor": "rgba(132,147,161,0.2)"},
            "bgcolor": PALETTE["bg"],
        },
    )
    return fig
