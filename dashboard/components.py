"""Shared UI Components, Epistemic Badges & Mission-Control Plotly Charts (Phase 0.6 Refined)."""

from __future__ import annotations

from typing import Any

import numpy as np
import plotly.graph_objects as go
import streamlit as st

from dashboard.theme import PALETTE, get_active_palette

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


def synced_selectbox(
    label: str,
    options: list[str],
    state_key: str,
    widget_key: str,
    default_val: str,
    format_func=None,
) -> str:
    """Sync a per-screen selectbox cleanly with shared session_state without index bugs."""
    cur = st.session_state.get(state_key, default_val)
    if cur not in options:
        cur = default_val
    if st.session_state.get(widget_key) != cur:
        st.session_state[widget_key] = cur

    def _on_pick() -> None:
        st.session_state[state_key] = st.session_state[widget_key]

    return st.selectbox(
        label,
        options,
        key=widget_key,
        format_func=format_func or str,
        on_change=_on_pick,
    )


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


def format_interval_pair(target: str, lower: float | None, upper: float | None) -> dict[str, Any]:
    """Preserve exact raw conformal intervals and label non-negative display floor separately."""
    if lower is None or upper is None:
        return {
            "raw_text": "N/A",
            "display_text": None,
            "has_display_floor": False,
            "is_signed": target == "transfer_discharge_imbalance_proxy",
        }
    is_signed = target == "transfer_discharge_imbalance_proxy"
    raw_text = f"[{lower:,.1f}, {upper:,.1f}]"
    if not is_signed and lower < 0.0:
        disp_lo = max(0.0, float(lower))
        return {
            "raw_text": raw_text,
            "display_text": f"[{disp_lo:,.1f}, {upper:,.1f}]",
            "has_display_floor": True,
            "is_signed": False,
        }
    return {
        "raw_text": raw_text,
        "display_text": None,
        "has_display_floor": False,
        "is_signed": is_signed,
    }


def plotly_layout_defaults(title: str = "", height: int = 360) -> dict[str, Any]:
    p = get_active_palette()
    legend_bg = "rgba(7,14,23,0.78)" if p["mode"] == "dark" else "rgba(255,255,255,0.92)"
    return {
        "title": {"text": title, "font": {"size": 14, "color": p["ivory"]}, "x": 0.02, "y": 0.96},
        "height": height,
        "paper_bgcolor": p["surface"],
        "plot_bgcolor": p["bg_chart"],
        "font": {"color": p["ivory"], "size": 12},
        "margin": {"l": 50, "r": 22, "t": 46, "b": 62},
        "xaxis": {
            "gridcolor": p["gridline"],
            "zerolinecolor": p["border_subtle"],
            "tickformat": "%b %d, %Y",
            "hoverformat": "%Y-%m-%d",
        },
        "yaxis": {"gridcolor": p["gridline"], "zerolinecolor": p["border_subtle"]},
        "legend": {
            "bgcolor": legend_bg,
            "bordercolor": p["border_subtle"],
            "borderwidth": 1,
            "orientation": "h",
            "yanchor": "top",
            "y": -0.19,
            "xanchor": "center",
            "x": 0.5,
            "font": {"size": 11},
        },
        "hovermode": "x unified",
    }


def build_history_plus_forecast_chart(
    history_obs: list[dict[str, Any]],
    forecast_points: list[dict[str, Any]],
    target_label: str,
    use_non_neg_display: bool = False,
    height: int = 390,
    show_95_band: bool = True,
    origin_date: str | None = None,
    target_obs_date: str | None = None,
) -> go.Figure:
    """Renders observed historical trajectory clearly separated from forecast, origin marker & intervals."""
    p = get_active_palette()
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
                line={"color": p["ivory"], "width": 2.3},
                marker={"size": 4.2, "color": p["ivory"]},
                fill="tozeroy" if all(v >= 0 for v in vals) else None,
                fillcolor=p["hist_fill"],
                hovertemplate="<b>Observed Observation</b><br>Date: %{x|%b %d, %Y}<br>Value: %{y:,.2f}<extra></extra>",
            )
        )
        anchor_date, anchor_val = dates[-1], vals[-1]
    else:
        anchor_date, anchor_val = None, None

    eff_origin = origin_date or anchor_date
    if forecast_points:
        valid_pts = [pt for pt in forecast_points if pt.get("point_forecast") is not None]
        f_dates = [pt["expected_observation_timestamp"] for pt in valid_pts]
        f_pts = [pt["point_forecast"] for pt in valid_pts]
        lo80 = [
            max(0.0, pt["lower_80"]) if (use_non_neg_display and pt.get("lower_80") is not None) else pt.get("lower_80")
            for pt in valid_pts
        ]
        hi80 = [pt.get("upper_80") for pt in valid_pts]
        lo95 = [
            max(0.0, pt["lower_95"]) if (use_non_neg_display and pt.get("lower_95") is not None) else pt.get("lower_95")
            for pt in valid_pts
        ]
        hi95 = [pt.get("upper_95") for pt in valid_pts]

        x_line = ([anchor_date] + f_dates) if (anchor_date and f_dates) else f_dates
        y_line = ([anchor_val] + f_pts) if (anchor_date and f_dates) else f_pts

        band_suffix = " (Display Floor >=0)" if use_non_neg_display else " (Raw Unclipped)"
        if show_95_band and f_dates and all(x is not None for x in lo95) and all(x is not None for x in hi95):
            fig.add_trace(
                go.Scatter(
                    x=f_dates + f_dates[::-1],
                    y=hi95 + lo95[::-1],
                    fill="toself",
                    fillcolor="rgba(32, 198, 210, 0.11)",
                    line={"color": "rgba(32, 198, 210, 0.0)"},
                    name=f"95% Conformal PI{band_suffix}",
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
                    line={"color": p["teal"], "width": 0.8},
                    name=f"80% Conformal PI{band_suffix}",
                    hoverinfo="skip",
                )
            )
        if f_dates:
            fig.add_trace(
                go.Scatter(
                    x=x_line,
                    y=y_line,
                    mode="lines+markers",
                    name="Persisted Point Forecast",
                    line={"color": p["teal"], "width": 2.8, "dash": "dot"},
                    marker={"size": 8, "color": p["amber"], "symbol": "diamond"},
                    hovertemplate="<b>Persisted Forecast</b><br>Target Obs: %{x|%b %d, %Y}<br>Estimate: %{y:,.2f}<extra></extra>",
                )
            )

    if eff_origin:
        fig.add_vline(x=eff_origin, line_width=1.2, line_dash="dash", line_color=p["muted"])
        fig.add_annotation(
            x=eff_origin,
            y=1.0,
            yref="paper",
            text=f"Origin ({eff_origin})",
            showarrow=False,
            xanchor="right",
            yanchor="bottom",
            font={"size": 10.5, "color": p["muted"]},
        )
    if target_obs_date:
        fig.add_vline(x=target_obs_date, line_width=1.2, line_dash="dot", line_color=p["amber"])
        fig.add_annotation(
            x=target_obs_date,
            y=1.0,
            yref="paper",
            text=f"Target Obs ({target_obs_date})",
            showarrow=False,
            xanchor="left",
            yanchor="bottom",
            font={"size": 10.5, "color": p["amber"]},
        )

    fig.update_layout(**plotly_layout_defaults(f"{target_label} — Observed vs Persisted Forecast", height=height))
    fig.update_yaxes(title_text="Operational Count / Proxy")
    return fig


def build_reliability_radar_chart(
    component_scores: dict[str, float],
    target_label: str,
    benchmark_means: dict[str, float] | None = None,
    height: int = 300,
) -> go.Figure:
    """5-axis institutional reliability radar chart (0–100 non-probability index)."""
    p = get_active_palette()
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
                fillcolor="rgba(134, 153, 170, 0.14)",
                line={"color": p["muted"], "width": 1.3, "dash": "dash"},
                name="5-Target Mean",
            )
        )
    fig.add_trace(
        go.Scatterpolar(
            r=vals_closed,
            theta=lbls_closed,
            fill="toself",
            fillcolor="rgba(32, 198, 210, 0.24)",
            line={"color": p["teal"], "width": 2.2},
            name=target_label,
        )
    )
    fig.update_layout(
        title={"text": f"Reliability Index Profile (0–100, Not Probability) — {target_label}", "font": {"size": 12.5, "color": p["ivory"]}},
        height=height,
        paper_bgcolor=p["surface"],
        font={"color": p["ivory"], "size": 10.5},
        margin={"l": 44, "r": 44, "t": 44, "b": 34},
        polar={
            "bgcolor": p["bg_chart"],
            "radialaxis": {"visible": True, "range": [0, 100], "gridcolor": p["gridline"], "tickfont": {"size": 9}},
            "angularaxis": {"gridcolor": p["gridline"]},
        },
        legend={"orientation": "h", "yanchor": "bottom", "y": -0.20, "xanchor": "center", "x": 0.5, "font": {"size": 10}},
    )
    return fig


def build_care_load_3d_landscape(
    insights_by_horizon: dict[str, dict[str, Any]],
    target: str = "hhs_care_population",
) -> go.Figure | None:
    """Interactive 3D temporal uncertainty manifold across forecast horizons (optional view)."""
    p = get_active_palette()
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
        title={"text": f"3D Horizon Uncertainty Manifold — {TARGET_DISPLAY_NAMES.get(target, target)}", "font": {"size": 13.5, "color": p["ivory"]}},
        height=410,
        paper_bgcolor=p["surface"],
        font={"color": p["ivory"], "size": 11.5},
        margin={"l": 10, "r": 10, "t": 42, "b": 10},
        scene={
            "xaxis": {"title": "Horizon", "tickvals": xs, "ticktext": labels, "backgroundcolor": p["bg_chart"], "gridcolor": p["gridline"]},
            "yaxis": {"title": "Band Slice", "tickvals": [0, 1, 2], "ticktext": ["80% Lo", "Point", "80% Hi"], "backgroundcolor": p["bg_chart"], "gridcolor": p["gridline"]},
            "zaxis": {"title": "Children", "backgroundcolor": p["bg_chart"], "gridcolor": p["gridline"]},
            "bgcolor": p["bg_chart"],
        },
    )
    return fig
