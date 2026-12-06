"""
Institutional Visual Design System (Phase 0.6 Premium Refinement).

Supports both Dark Navy (default) and Institutional Light themes cleanly via CSS tokens
and restrained, high-clarity typography with tabular-nums alignment.
"""

from __future__ import annotations

import streamlit as st

DARK_PALETTE = {
    "mode": "dark",
    "bg": "#070E17",
    "bg_chart": "#09121E",
    "surface": "#0F1D2C",
    "surface_alt": "#15273B",
    "surface_hover": "#1A3047",
    "teal": "#20C6D2",
    "teal_deep": "#167D83",
    "teal_soft": "rgba(32, 198, 210, 0.13)",
    "amber": "#E2A94F",
    "amber_soft": "rgba(226, 169, 79, 0.14)",
    "warning": "#EB8242",
    "critical": "#E05260",
    "ivory": "#F0EEE6",
    "ink_secondary": "#CBD5E1",
    "muted": "#8DA1B5",
    "border": "rgba(32, 198, 210, 0.22)",
    "border_subtle": "rgba(141, 161, 181, 0.22)",
    "gridline": "rgba(141, 161, 181, 0.14)",
    "hist_fill": "rgba(240, 238, 230, 0.05)",
    "sidebar_bg": "#060C14",
    "btn_sec_bg": "rgba(15, 29, 44, 0.72)",
    "btn_sec_ink": "#CBD5E1",
}

LIGHT_PALETTE = {
    "mode": "light",
    "bg": "#F3F6FA",
    "bg_chart": "#FFFFFF",
    "surface": "#FFFFFF",
    "surface_alt": "#EDF2F7",
    "surface_hover": "#E2EBF3",
    "teal": "#0E8A94",
    "teal_deep": "#0A6670",
    "teal_soft": "rgba(14, 138, 148, 0.11)",
    "amber": "#B87314",
    "amber_soft": "rgba(184, 115, 20, 0.12)",
    "warning": "#C85A17",
    "critical": "#C03240",
    "ivory": "#0F1E2E",
    "ink_secondary": "#2D4052",
    "muted": "#52667A",
    "border": "rgba(14, 138, 148, 0.28)",
    "border_subtle": "rgba(15, 30, 46, 0.14)",
    "gridline": "rgba(15, 30, 46, 0.09)",
    "hist_fill": "rgba(15, 30, 46, 0.06)",
    "sidebar_bg": "#EAEFF5",
    "btn_sec_bg": "#FFFFFF",
    "btn_sec_ink": "#1E3042",
}

PALETTE = DARK_PALETTE


def get_active_palette(dark_mode: bool | None = None) -> dict[str, str]:
    if dark_mode is None:
        dark_mode = bool(st.session_state.get("dark_mode", True))
    return DARK_PALETTE if dark_mode else LIGHT_PALETTE


@st.cache_data(show_spinner=False)
def _build_theme_css(reduced_motion: bool = False, dark_mode: bool = True) -> str:
    p = DARK_PALETTE if dark_mode else LIGHT_PALETTE
    anim_css = (
        ""
        if reduced_motion
        else """
        @keyframes htFadeIn {
          from { opacity: 0; }
          to   { opacity: 1; }
        }
        .ht-fade-panel { animation: htFadeIn 0.16s ease-out; }
        @media (prefers-reduced-motion: reduce) {
          .ht-fade-panel { animation: none !important; }
        }
        """
    )

    is_dark = p["mode"] == "dark"
    badge_obs_bg = "rgba(240, 238, 230, 0.08)" if is_dark else "rgba(15, 30, 46, 0.07)"
    badge_fc_ink = "#6CECF4" if is_dark else "#0A6670"
    sev_info_ink = "#CBD5E1" if is_dark else "#334155"
    sev_watch_ink = "#ECC07A" if is_dark else "#9A5B06"
    sev_warn_ink = "#F6A46E" if is_dark else "#B4490B"
    sev_crit_ink = "#F48993" if is_dark else "#A61C2B"
    disc_bg = "rgba(11, 22, 35, 0.90)" if is_dark else "#FFFBF3"
    active_bg = (
        "linear-gradient(90deg, rgba(22, 125, 131, 0.34) 0%, rgba(32, 198, 210, 0.14) 100%)"
        if is_dark
        else "rgba(14, 138, 148, 0.12)"
    )

    return f"""
        <style>
          {anim_css}
          :root {{
            color-scheme: {'dark' if is_dark else 'light'};
            --primary-color: {p['teal']};
            --background-color: {p['bg']};
            --secondary-background-color: {p['surface']};
            --text-color: {p['ivory']};
          }}
          .stApp {{
            background-color: {p['bg']} !important;
            color: {p['ivory']} !important;
            font-variant-numeric: tabular-nums;
          }}
          .stApp p, .stApp label, .stApp li, .stApp span, .stApp h1, .stApp h2, .stApp h3, .stApp h4 {{
            color: {p['ivory']};
          }}
          .stApp code {{
            background-color: {p['surface_alt']} !important;
            color: {p['ivory']} !important;
            border: 1px solid {p['border_subtle']};
            padding: 1px 5px;
            border-radius: 4px;
          }}
          div[data-baseweb="select"] > div,
          div[data-baseweb="select"] > div > div,
          div[data-baseweb="input"] > div {{
            background-color: {p['surface']} !important;
            border-color: {p['border_subtle']} !important;
            color: {p['ivory']} !important;
          }}
          ul[role="listbox"] {{
            background-color: {p['surface']} !important;
            color: {p['ivory']} !important;
          }}
          .block-container {{
            padding-top: 1.05rem !important;
            padding-bottom: 1.5rem !important;
            max-width: 1520px !important;
          }}
          header[data-testid="stHeader"] {{
            background: transparent !important;
            height: 2.1rem !important;
          }}
          section[data-testid="stSidebar"] {{
            background-color: {p['sidebar_bg']};
            border-right: 1px solid {p['border_subtle']};
          }}
          section[data-testid="stSidebar"] * {{
            color: {p['ivory']};
          }}
          .ht-cmd-topbar {{
            background: {p['surface']};
            border: 1px solid {p['border']};
            border-radius: 6px;
            padding: 0.62rem 1rem;
            margin-bottom: 0.72rem;
            display: flex;
            justify-content: space-between;
            align-items: center;
            flex-wrap: wrap;
            gap: 10px;
          }}
          .ht-brand-wrap {{
            display: flex;
            align-items: center;
            gap: 10px;
          }}
          .ht-brand-dot {{
            width: 8px;
            height: 8px;
            border-radius: 50%;
            background: {p['teal']};
            display: inline-block;
          }}
          .ht-kicker {{
            font-size: 0.72rem;
            font-weight: 700;
            letter-spacing: 0.11em;
            color: {p['teal']};
            text-transform: uppercase;
            margin-bottom: 0.18rem;
          }}
          .ht-hero-title {{
            font-size: 2.1rem;
            font-weight: 700;
            color: {p['ivory']};
            margin: 0;
            letter-spacing: -0.02em;
          }}
          .ht-hero-sub {{
            color: {p['muted']};
            font-size: 0.96rem;
            margin-top: 0.2rem;
          }}
          .ht-page-header {{
            border-bottom: 1px solid {p['border_subtle']};
            padding-bottom: 0.55rem;
            margin-bottom: 0.9rem;
          }}
          .ht-page-title {{
            font-size: 1.46rem;
            font-weight: 700;
            color: {p['ivory']};
            margin: 0.05rem 0 0.2rem 0;
            letter-spacing: -0.01em;
          }}
          .ht-page-desc {{
            font-size: 0.88rem;
            color: {p['muted']};
            margin: 0;
          }}
          .ht-surface-card {{
            background: {p['surface']};
            border: 1px solid {p['border_subtle']};
            border-top: 2px solid {p['border']};
            border-radius: 6px;
            padding: 0.85rem 1rem;
            margin-bottom: 0.7rem;
          }}
          .ht-surface-active {{
            border: 1px solid {p['teal']} !important;
            border-left: 3px solid {p['teal']} !important;
            background: {p['surface_alt']} !important;
          }}
          .ht-center-stage {{
            background: {p['surface']};
            border: 1px solid {p['border']};
            border-top: 2px solid {p['teal']};
            border-radius: 6px;
            padding: 1rem 1.15rem;
            margin-bottom: 0.75rem;
          }}
          .ht-section-heading {{
            font-size: 0.76rem;
            font-weight: 700;
            letter-spacing: 0.10em;
            color: {p['teal']};
            text-transform: uppercase;
            margin: 0.35rem 0 0.45rem 0;
          }}
          .ht-card-label {{
            font-size: 0.72rem;
            font-weight: 700;
            letter-spacing: 0.08em;
            color: {p['muted']};
            text-transform: uppercase;
          }}
          .ht-kpi-value {{
            font-size: 1.62rem;
            font-weight: 700;
            color: {p['ivory']};
            font-variant-numeric: tabular-nums;
            line-height: 1.22;
            margin-top: 0.2rem;
          }}
          .ht-kpi-sub {{
            font-size: 0.83rem;
            color: {p['muted']};
            margin-top: 0.24rem;
            line-height: 1.4;
          }}
          .ht-progress-track {{
            width: 100%;
            height: 5px;
            background: {p['border_subtle']};
            border-radius: 3px;
            overflow: hidden;
            margin-top: 6px;
          }}
          .ht-progress-fill {{
            height: 100%;
            border-radius: 3px;
            background: {p['teal']};
          }}
          .ht-trace-grid {{
            display: grid;
            grid-template-columns: repeat(2, 1fr);
            gap: 8px;
            margin-top: 8px;
          }}
          .ht-trace-step {{
            background: {p['surface_alt']};
            border: 1px solid {p['border_subtle']};
            border-radius: 5px;
            padding: 7px 9px;
            font-size: 0.80rem;
            color: {p['ink_secondary']};
          }}
          .ht-badge {{
            display: inline-block;
            padding: 2px 7px;
            border-radius: 4px;
            font-size: 0.69rem;
            font-weight: 700;
            letter-spacing: 0.05em;
            text-transform: uppercase;
            border: 1px solid transparent;
          }}
          .ht-badge-observed {{
            background: {badge_obs_bg};
            color: {p['ivory']};
            border-color: {p['border_subtle']};
          }}
          .ht-badge-forecast {{
            background: {p['teal_soft']};
            color: {badge_fc_ink};
            border-color: {p['border']};
          }}
          .ht-badge-hypothetical {{
            background: {p['amber_soft']};
            color: {p['amber']};
            border-color: {p['amber']};
          }}
          .ht-sev-INFO {{
            background: rgba(134, 153, 170, 0.16);
            color: {sev_info_ink};
            border-color: {p['border_subtle']};
          }}
          .ht-sev-WATCH {{
            background: {p['amber_soft']};
            color: {sev_watch_ink};
            border-color: {p['amber']};
          }}
          .ht-sev-WARNING {{
            background: rgba(235, 130, 66, 0.18);
            color: {sev_warn_ink};
            border-color: {p['warning']};
          }}
          .ht-sev-CRITICAL {{
            background: rgba(224, 82, 96, 0.18);
            color: {sev_crit_ink};
            border-color: {p['critical']};
          }}
          .ht-disclaimer {{
            background: {disc_bg};
            border-left: 3px solid {p['amber']};
            border-top: 1px solid {p['border_subtle']};
            border-right: 1px solid {p['border_subtle']};
            border-bottom: 1px solid {p['border_subtle']};
            border-radius: 5px;
            padding: 0.65rem 0.9rem;
            font-size: 0.82rem;
            color: {p['ink_secondary']};
            margin: 0.5rem 0 0.75rem 0;
          }}
          .ht-rule {{
            border: 0;
            border-top: 1px solid {p['border_subtle']};
            margin: 0.7rem 0;
          }}
          .ht-clean-list {{
            margin: 0.4rem 0 0 1.05rem;
            padding: 0;
            font-size: 0.86rem;
            color: {p['ink_secondary']};
            line-height: 1.5;
          }}
          .ht-body-text {{
            font-size: 0.90rem;
            color: {p['ivory']};
            line-height: 1.48;
          }}
          .ht-login-wrap {{
            padding: 0.8rem 0 0.75rem 0;
            border-bottom: 1px solid {p['border_subtle']};
            margin-bottom: 1rem;
          }}
          section[data-testid="stSidebar"] div.stButton > button {{
            justify-content: flex-start !important;
            text-align: left !important;
            border-radius: 6px !important;
            font-size: 0.84rem !important;
            font-weight: 600 !important;
            padding: 0.48rem 0.75rem !important;
            border: 1px solid {p['border_subtle']} !important;
          }}
          section[data-testid="stSidebar"] div.stButton > button[kind="primary"] {{
            background: {active_bg} !important;
            border: 1px solid {p['teal']} !important;
            border-left: 3px solid {p['teal']} !important;
            color: {p['ivory']} !important;
          }}
          section[data-testid="stSidebar"] div.stButton > button[kind="secondary"] {{
            background: {p['btn_sec_bg']} !important;
            color: {p['btn_sec_ink']} !important;
          }}
          section[data-testid="stSidebar"] div.stButton > button[kind="secondary"]:hover {{
            border-color: {p['teal']} !important;
            color: {p['ivory']} !important;
          }}
          div.stButton > button {{
            border-radius: 6px !important;
            font-size: 0.81rem !important;
            font-weight: 600 !important;
            padding: 0.36rem 0.65rem !important;
          }}
          @media (max-width: 900px) {{
            .block-container {{
              padding-left: 0.75rem !important;
              padding-right: 0.75rem !important;
            }}
            .ht-cmd-topbar {{
              flex-wrap: wrap !important;
              gap: 6px !important;
            }}
            .ht-trace-grid {{
              grid-template-columns: 1fr !important;
            }}
            .ht-hero-title {{
              font-size: 1.55rem !important;
            }}
          }}
          div[data-testid="stDataFrame"] {{
            border: 1px solid {p['border_subtle']};
            border-radius: 6px;
          }}
        </style>
        """


def inject_theme_css(reduced_motion: bool = False, dark_mode: bool = True) -> None:
    st.markdown(_build_theme_css(reduced_motion=reduced_motion, dark_mode=dark_mode), unsafe_allow_html=True)
