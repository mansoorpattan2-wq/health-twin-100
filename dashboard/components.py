"""Shared UI Components, Epistemic Badges & Mission-Control Plotly Charts (Phase 0.6 Refined)."""

from __future__ import annotations

from typing import Any

import numpy as np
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

EXPLAIN_METHOD_LABELS = {
    "shap_tree_explainer": "SHAP TreeExplainer",
    "linear_ridge_standardized_decomposition": "Regularized Linear (Ridge)",
    "statistical_structural_decomposition": "Statistical State-Space / Smoothing",
    "deterministic_baseline_rule": "Deterministic Baseline Rule",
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


def plotly_layout_defaults(title: str = "", height: int = 360) -> dict[str, Any]:
    return {
        "title": {"text": title, "font": {"size": 13.5, "color": PALETTE["ivory"]}, "x": 0.02, "y": 0.96},
        "height": height,
        "paper_bgcolor": "rgba(15, 29, 44, 0.92)",
        "plot_bgcolor": PALETTE["bg"],
        "font": {"color": PALETTE["ivory"], "size": 11.5},
        "margin": {"l": 46, "r": 18, "t": 44, "b": 56},
        "xaxis": {"gridcolor": "rgba(134,153,170,0.12)", "zerolinecolor": "rgba(134,153,170,0.25)"},
        "yaxis": {"gridcolor": "rgba(134,153,170,0.12)", "zerolinecolor": "rgba(134,153,170,0.25)"},
        "legend": {
            "bgcolor": "rgba(7,14,23,0.75)",
            "bordercolor": "rgba(32,198,210,0.22)",
            "borderwidth": 1,
            "orientation": "h",
            "yanchor": "top",
            "y": -0.18,
            "xanchor": "center",
            "x": 0.5,
            "font": {"size": 10.5},
        },
        "hovermode": "x unified",
    }


def build_history_plus_forecast_chart(
    history_obs: list[dict[str, Any]],
    forecast_points: list[dict[str, Any]],
    target_label: str,
    use_non_neg_display: bool = False,
    height: int = 355,
    show_95_band: bool = True,
) -> go.Figure:
    """Renders observed gradient-filled trajectory cleanly separated from persisted forecast & intervals."""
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
                fill="tozeroy" if all(v >= 0 for v in vals) else None,
                fillcolor="rgba(240, 238, 230, 0.04)",
            )
        )
        anchor_date, anchor_val = dates[-1], vals[-1]
    else:
        anchor_date, anchor_val = None, None

    if forecast_points:
        valid_pts = [p for p in forecast_points if p.get("point_forecast") is not None]
        f_dates = [p["expected_observation_timestamp"] for p in valid_pts]
        f_pts = [p["point_forecast"] for p in valid_pts]
        lo80 = [
            max(0.0, p["lower_80"]) if (use_non_neg_display and p.get("lower_80") is not None) else p.get("lower_80")
            for p in valid_pts
        ]
        hi80 = [p.get("upper_80") for p in valid_pts]
        lo95 = [
            max(0.0, p["lower_95"]) if (use_non_neg_display and p.get("lower_95") is not None) else p.get("lower_95")
            for p in valid_pts
        ]
        hi95 = [p.get("upper_95") for p in valid_pts]

        x_line = ([anchor_date] + f_dates) if (anchor_date and f_dates) else f_dates
        y_line = ([anchor_val] + f_pts) if (anchor_date and f_dates) else f_pts

        if show_95_band and f_dates and all(x is not None for x in lo95) and all(x is not None for x in hi95):
            fig.add_trace(
                go.Scatter(
                    x=f_dates + f_dates[::-1],
                    y=hi95 + lo95[::-1],
                    fill="toself",
                    fillcolor="rgba(32, 198, 210, 0.11)",
                    line={"color": "rgba(32, 198, 210, 0.0)"},
                    name="95% Conformal PI",
                    hoverinfo="skip",
                )
            )
        if f_dates and all(x is not None for x in lo80) and all(x is not None for x in hi80):
            fig.add_trace(
                go.Scatter(
                    x=f_dates + f_dates[::-1],
                    y=hi80 + lo80[::-1],
                    fill="toself",
                    fillcolor="rgba(32, 198, 210, 0.25)",
                    line={"color": "rgba(32, 198, 210, 0.35)", "width": 0.8},
                    name="80% Conformal PI",
                    hoverinfo="skip",
                )
            )
        if f_dates:
            fig.add_trace(
                go.Scatter(
                    x=x_line,
                    y=y_line,
                    mode="lines+markers",
                    name="Persisted Forecast",
                    line={"color": PALETTE["teal"], "width": 2.8, "dash": "dot"},
                    marker={"size": 7.5, "color": PALETTE["amber"], "symbol": "diamond"},
                )
            )

    fig.update_layout(**plotly_layout_defaults(f"{target_label} — Observed Trajectory & Persisted Forecast", height=height))
    fig.update_yaxes(title_text="Children")
    return fig


def build_reliability_radar_chart(
    component_scores: dict[str, float],
    target_label: str,
    benchmark_means: dict[str, float] | None = None,
    height: int = 290,
) -> go.Figure:
    """5-axis institutional reliability radar chart inspired by Mission Control telemetry."""
    axes = [
        ("accuracy_efficiency", "Accuracy<br>Efficiency"),
        ("stability_consistency", "Stability &<br>Consistency"),
        ("bias_control", "Bias<br>Control"),
        ("interval_calibration", "Interval<br>Calibration"),
        ("freshness_and_readiness", "Freshness &<br>Readiness"),
    ]
    labels = [lbl for _, lbl in axes]
    vals = [float(component_scores.get(k, 0.0)) for k, _ in axes]
    vals_closed = vals + [vals[0]]
    lbls_closed = labels + [labels[0]]

    fig = go.Figure()
    if benchmark_means:
        b_vals = [float(benchmark_means.get(k, 0.0)) for k, _ in axes]
        fig.add_trace(
            go.Scatterpolar(
                r=b_vals + [b_vals[0]],
                theta=lbls_closed,
                fill="toself",
                fillcolor="rgba(134, 153, 170, 0.12)",
                line={"color": PALETTE["muted"], "width": 1.3, "dash": "dash"},
                name="5-Target Mean",
            )
        )
    fig.add_trace(
        go.Scatterpolar(
            r=vals_closed,
            theta=lbls_closed,
            fill="toself",
            fillcolor="rgba(32, 198, 210, 0.28)",
            line={"color": PALETTE["teal"], "width": 2.2},
            name=target_label,
        )
    )
    fig.update_layout(
        title={"text": f"Reliability Radar (0–100, Non-Prob) — {target_label}", "font": {"size": 12.5, "color": PALETTE["ivory"]}},
        height=height,
        paper_bgcolor="rgba(15, 29, 44, 0.92)",
        font={"color": PALETTE["ivory"], "size": 10},
        margin={"l": 44, "r": 44, "t": 44, "b": 28},
        polar={
            "bgcolor": PALETTE["bg"],
            "radialaxis": {"visible": True, "range": [0, 100], "gridcolor": "rgba(134,153,170,0.18)", "tickfont": {"size": 8.5}},
            "angularaxis": {"gridcolor": "rgba(134,153,170,0.20)"},
        },
        legend={"orientation": "h", "yanchor": "bottom", "y": -0.18, "xanchor": "center", "x": 0.5, "font": {"size": 9.5}},
    )
    return fig


def build_care_load_3d_landscape(
    insights_by_horizon: dict[str, dict[str, Any]],
    target: str = "hhs_care_population",
) -> go.Figure | None:
    """Interactive 3D temporal uncertainty manifold across all 7 forecast horizons with 2D fallback."""
    ordered = ["obs_1", "obs_2", "obs_3", "obs_6", "cal_7d", "cal_14d", "cal_30d"]
    xs, labels, lo_vals, pt_vals, hi_vals = [], [], [], [], []
    for idx, hk in enumerate(ordered):
        t_itp = ((insights_by_horizon.get(hk) or {}).get("targets") or {}).get(target, {}).get("interpretation", {})
        if t_itp.get("status") != "ready":
            continue
        pt = t_itp["forecast_summary"]["point_forecast"]
        pi80 = t_itp["uncertainty_context"].get("prediction_interval_80") or {}
        lo, hi = pi80.get("raw_calibrated_lower"), pi80.get("raw_calibrated_upper")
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
                colorscale=[[0.0, "#15273B"], [0.5, "#20C6D2"], [1.0, "#E2A94F"]],
                opacity=0.92,
                showscale=True,
                colorbar={"title": "Children"},
                hovertemplate="Horizon idx: %{x}<br>Band slice (0=Lo,1=Pt,2=Hi): %{y}<br>Value: %{z:.1f}<extra></extra>",
            )
        ]
    )
    fig.update_layout(
        title={"text": f"3D Horizon Uncertainty Manifold — {TARGET_DISPLAY_NAMES.get(target, target)}", "font": {"size": 13.5, "color": PALETTE["ivory"]}},
        height=390,
        paper_bgcolor="rgba(15, 29, 44, 0.92)",
        font={"color": PALETTE["ivory"], "size": 11},
        margin={"l": 10, "r": 10, "t": 42, "b": 10},
        scene={
            "xaxis": {"title": "Horizon", "tickvals": xs, "ticktext": labels, "backgroundcolor": PALETTE["bg"], "gridcolor": "rgba(134,153,170,0.2)"},
            "yaxis": {"title": "Band Slice", "tickvals": [0, 1, 2], "ticktext": ["80% Lo", "Point", "80% Hi"], "backgroundcolor": PALETTE["bg"], "gridcolor": "rgba(134,153,170,0.2)"},
            "zaxis": {"title": "Children", "backgroundcolor": PALETTE["bg"], "gridcolor": "rgba(134,153,170,0.2)"},
            "bgcolor": PALETTE["bg"],
        },
    )
    return fig
