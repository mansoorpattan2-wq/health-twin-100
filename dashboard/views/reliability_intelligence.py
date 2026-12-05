"""SCREEN 04 — Reliability & Model Intelligence (Phase 0.6 Refined)."""

from __future__ import annotations

from concurrent.futures import ThreadPoolExecutor

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from dashboard.api_client import HealthTwinAPIClient
from dashboard.components import (
    HORIZON_OPTIONS,
    TARGET_DISPLAY_NAMES,
    parse_horizon_label,
    plotly_layout_defaults,
    render_non_causal_banner,
    render_screen_header,
    render_unavailable_panel,
    synced_selectbox,
)
from dashboard.theme import get_active_palette
from dashboard.views.common import (
    _tok_key,
    cached_get_benchmarks,
    cached_get_champions,
    cached_get_reliability,
    cached_get_target_reliability,
    safe_call,
)


def render(cli: HealthTwinAPIClient, user: dict) -> None:
    p = get_active_palette()
    render_screen_header(
        "04 · RELIABILITY & MODEL INTELLIGENCE",
        "Historical Performance, Interval Calibration & Model Rankings",
        "Composite operational reliability index (0–100, non-probability), historical vs recent 2025 error, and conformal calibration sample disclosures.",
    )

    tok = _tok_key(cli)
    t_order = list(TARGET_DISPLAY_NAMES.keys())
    cur_t = st.session_state.get("selected_target", t_order[0])
    if cur_t not in t_order:
        cur_t = t_order[0]
    with ThreadPoolExecutor(max_workers=4) as pool:
        f_r = pool.submit(safe_call, cached_get_reliability, tok, cli.base_url, cli.access_token)
        f_b = pool.submit(safe_call, cached_get_benchmarks, tok, cli.base_url, cli.access_token)
        f_c = pool.submit(safe_call, cached_get_champions, tok, cli.base_url, cli.access_token)
        f_tr = pool.submit(safe_call, cached_get_target_reliability, tok, cli.base_url, cli.access_token, cur_t)
        rel_all, err_r = f_r.result()
        bench, _ = f_b.result()
        champs, _ = f_c.result()
        tgt_rel, _ = f_tr.result()

    if err_r is not None or not rel_all:
        render_unavailable_panel("Reliability Report", err_r.message if err_r else "Unavailable")
        return

    emp_val = rel_all.get("empirical_validation", {})
    int_sum = rel_all.get("interval_comparison_summary", {})
    st.markdown(
        f"""
        <div class="ht-surface-card">
          <div class="ht-card-label">METRIC DEFINITIONS &amp; COMPOSITE RELIABILITY INDEX (0–100, NOT A PROBABILITY)</div>
          <div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(220px,1fr));gap:12px;margin-top:8px;font-size:0.84rem;color:{p['ink_secondary']};">
            <div><strong>Reliability Index (0–100):</strong> Weighted diagnostic summary: Accuracy Efficiency (30%), Fold Stability (25%), Bias Control (15%), Interval Calibration (15%), Freshness/Readiness (15%). <em>Not a probability of being correct.</em></div>
            <div><strong>Historical vs Recent Performance:</strong> Full expanding-window MAE/RMSE reflects 2023–2025 history; Locked 2025 MAE reflects recent post-shift regime error (Spearman corr={emp_val.get('spearman_corr_vs_locked_2025_norm_mae')}, p={emp_val.get('spearman_p_value')}).</div>
            <div><strong>Conformal Calibration Disclosure:</strong> Empirical coverage over small evaluation sets (<strong>n_eval=8–9</strong>; flagged on <strong>{int_sum.get('champions_with_small_sample_warning')}/{int_sum.get('total_champions')}</strong> champions) carries wide uncertainty and does NOT guarantee future coverage.</div>
          </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    h_order = ["obs_1", "obs_2", "obs_3", "obs_6", "cal_7d", "cal_14d", "cal_30d"]
    z_mat, txt_mat = [], []
    for t in t_order:
        h_map = {h["horizon_key"]: h for h in (rel_all["targets"].get(t, {}).get("horizons") or [])}
        row_z, row_t = [], []
        for hk in h_order:
            rec = h_map.get(hk, {})
            val = rec.get("reliability_indicator", 0.0)
            row_z.append(val)
            row_t.append(f"{val:.1f}<br>({rec.get('champion_model', '?')})")
        z_mat.append(row_z)
        txt_mat.append(row_t)

    fig_hm = go.Figure(
        data=go.Heatmap(
            z=z_mat,
            x=h_order,
            y=[TARGET_DISPLAY_NAMES[t] for t in t_order],
            text=txt_mat,
            texttemplate="%{text}",
            colorscale=[[0.0, "#17283A"], [0.5, "#167D83"], [1.0, "#E2A94F"]],
            zmin=45,
            zmax=85,
            colorbar={"title": "Index (0–100)"},
        )
    )
    fig_hm.update_layout(**plotly_layout_defaults("Reliability Index (0–100, NOT a Probability) Across All 5 Targets & 7 Horizons", height=350))
    st.plotly_chart(fig_hm, use_container_width=True)

    c1, c2 = st.columns([1.4, 1.4])
    with c1:
        target = synced_selectbox(
            "Inspect Target Metrics",
            t_order,
            "selected_target",
            "rel_tgt",
            t_order[0],
            format_func=lambda k: TARGET_DISPLAY_NAMES[k],
        )
    with c2:
        h_labels = [h[3] for h in HORIZON_OPTIONS]
        h_label = synced_selectbox(
            "Inspect Horizon Rankings",
            h_labels,
            "selected_horizon_label",
            "rel_hor",
            "cal_7d (7 Calendar Days)",
        )
    hk, _, _ = parse_horizon_label(h_label)

    if target != cur_t:
        tgt_rel, _ = safe_call(cached_get_target_reliability, tok, cli.base_url, cli.access_token, target)
    champ_map = {(c["target"], c["horizon_key"]): c for c in ((champs or {}).get("champions") or [])}

    if tgt_rel:
        st.subheader(f"Historical vs Recent Performance & Calibration Sample Sizes — {TARGET_DISPLAY_NAMES[target]}")
        rows = []
        for h in tgt_rel.get("horizons", []):
            km = h.get("key_metrics", {})
            c80 = (h.get("interval_summary_80") or {}).get("rolling_oos_conformal", {})
            c95 = (h.get("interval_summary_95") or {}).get("rolling_oos_conformal", {})
            cm = champ_map.get((target, h["horizon_key"]), {}).get("metrics", {})
            rows.append(
                {
                    "Horizon": h["horizon_key"],
                    "Champion": h["champion_model"],
                    "Rel. Index (0-100)": round(float(h["reliability_indicator"]), 1),
                    "Band": h["reliability_band"],
                    "Full MAE (Hist)": round(float(km["full_mae"]), 2) if km.get("full_mae") is not None else None,
                    "2025 MAE (Recent)": round(float(km["locked_2025_mae"]), 2) if km.get("locked_2025_mae") is not None else None,
                    "RMSE": round(float(km["full_rmse"]), 2) if km.get("full_rmse") is not None else None,
                    "WAPE": round(float(cm["wape"]), 3) if cm.get("wape") is not None else None,
                    "sMAPE": round(float(km["full_smape"]), 2) if km.get("full_smape") is not None else None,
                    "Bias": round(float(km["full_bias"]), 2) if km.get("full_bias") is not None else None,
                    "Cal n": c80.get("calibration_sample_size"),
                    "Eval n": c80.get("evaluated_sample_size"),
                    "Emp 80% Cov": f"{c80['empirical_coverage']:.1%}" if c80.get("empirical_coverage") is not None else None,
                    "Emp 95% Cov": f"{c95['empirical_coverage']:.1%}" if c95.get("empirical_coverage") is not None else None,
                    "Width 80%": round(float(c80["average_width"]), 1) if c80.get("average_width") is not None else None,
                }
            )
        st.dataframe(
            pd.DataFrame(rows),
            use_container_width=True,
            hide_index=True,
            column_config={
                "Rel. Index (0-100)": st.column_config.ProgressColumn(
                    "Rel. Index (0-100)",
                    help="Operational composite index (NOT a probability)",
                    min_value=0,
                    max_value=100,
                    format="%.1f",
                )
            },
        )

    rank_list = (
        ((bench or {}).get("targets") or {})
        .get(target, {})
        .get("horizons", {})
        .get(hk, {})
        .get("champion_selection", {})
        .get("rankings", [])
    )
    if rank_list:
        st.subheader(f"All Candidate Models Ranked at ({TARGET_DISPLAY_NAMES[target]}, {hk})")
        df_rk = pd.DataFrame(
            [
                {
                    "Model": r["model_name"],
                    "Category": r["category"],
                    "Composite Score": r["composite_score"],
                    "Full MAE (Hist)": r["full_mae"],
                    "Locked 2025 MAE (Recent)": r["locked_test_mae"],
                    "Emp 80% Cov": r["empirical_cov_80"],
                    "Avg Width 80%": r["avg_width_80"],
                }
                for r in rank_list
            ]
        )
        c_bar, c_tbl = st.columns([1.15, 1.35], gap="medium")
        with c_bar:
            fig_rk = go.Figure(
                go.Bar(
                    x=df_rk["Full MAE (Hist)"][::-1],
                    y=df_rk["Model"][::-1],
                    orientation="h",
                    marker_color=[p["amber"] if i == len(df_rk) - 1 else p["teal"] for i in range(len(df_rk))],
                )
            )
            fig_rk.update_layout(**plotly_layout_defaults("Candidate Model Walk-Forward MAE (Lower = Better)", height=350))
            st.plotly_chart(fig_rk, use_container_width=True)
        with c_tbl:
            st.dataframe(df_rk, use_container_width=True, hide_index=True)

    render_non_causal_banner("Empirical conformal coverage over n_eval=8–9 out-of-sample points reflects past window performance only and does NOT guarantee future coverage.")