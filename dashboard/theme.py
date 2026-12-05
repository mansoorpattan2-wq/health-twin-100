"""
Institutional Mission-Control Visual Design System (Phase 0.6 Refined).

Obsidian Command Palette:
- Deep Canvas:        #070E17
- Frosted Surface:    rgba(15, 29, 44, 0.90)
- Elevated Surface:   #15273B
- Luminous Teal:      #20C6D2
- Deep Teal:          #167D83
- Hypothetical Amber: #E2A94F
- Warm Ivory Ink:     #F0EEE6
- Muted Slate:        #8699AA
"""

from __future__ import annotations

import streamlit as st

PALETTE = {
    "bg": "#070E17",
    "surface": "#0F1D2C",
    "surface_alt": "#15273B",
    "teal": "#20C6D2",
    "teal_deep": "#167D83",
    "teal_soft": "rgba(32, 198, 210, 0.14)",
    "amber": "#E2A94F",
    "amber_soft": "rgba(226, 169, 79, 0.15)",
    "warning": "#EB8242",
    "critical": "#E05260",
    "ivory": "#F0EEE6",
    "muted": "#8699AA",
    "border": "rgba(32, 198, 210, 0.18)",
    "border_subtle": "rgba(134, 153, 170, 0.20)",
}


def inject_theme_css(reduced_motion: bool = False) -> None:
    anim_css = (
        ""
        if reduced_motion
        else """
        @keyframes htSlideIn {
          from { opacity: 0; transform: translateY(4px); }
          to   { opacity: 1; transform: translateY(0); }
        }
        .ht-fade-panel { animation: htSlideIn 0.20s ease-out; }
        @media (prefers-reduced-motion: reduce) {
          .ht-fade-panel { animation: none !important; }
        }
        """
    )

    st.markdown(
        f"""
        <style>
          {anim_css}
          .stApp {{
            background: radial-gradient(circle at 50% 0%, #0E1F33 0%, #070E17 58%, #050A11 100%);
            color: {PALETTE['ivory']};
            font-variant-numeric: tabular-nums;
          }}
          /* Trim excess Streamlit chrome top padding & deploy badge for terminal density */
          .block-container {{
            padding-top: 1.15rem !important;
            padding-bottom: 1.5rem !important;
            max-width: 1520px !important;
          }}
          header[data-testid="stHeader"] {{
            background: transparent !important;
            height: 2.2rem !important;
          }}
          section[data-testid="stSidebar"] {{
            background-color: #060C14;
            border-right: 1px solid {PALETTE['border_subtle']};
          }}
          .ht-cmd-topbar {{
            background: rgba(11, 22, 35, 0.94);
            border: 1px solid {PALETTE['border']};
            border-radius: 8px;
            padding: 0.65rem 1rem;
            margin-bottom: 0.65rem;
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
            width: 10px;
            height: 10px;
            border-radius: 50%;
            background: {PALETTE['teal']};
            box-shadow: 0 0 8px rgba(32, 198, 210, 0.55);
            display: inline-block;
          }}
          .ht-kicker {{
            font-size: 0.68rem;
            font-weight: 700;
            letter-spacing: 0.13em;
            color: {PALETTE['teal']};
            text-transform: uppercase;
            margin-bottom: 0.15rem;
          }}
          .ht-hero-title {{
            font-size: 2.1rem;
            font-weight: 700;
            color: {PALETTE['ivory']};
            margin: 0;
            letter-spacing: -0.02em;
          }}
          .ht-hero-sub {{
            color: {PALETTE['muted']};
            font-size: 0.94rem;
            margin-top: 0.2rem;
          }}
          .ht-page-header {{
            border-bottom: 1px solid {PALETTE['border_subtle']};
            padding-bottom: 0.5rem;
            margin-bottom: 0.85rem;
          }}
          .ht-page-title {{
            font-size: 1.38rem;
            font-weight: 700;
            color: {PALETTE['ivory']};
            margin: 0.05rem 0 0.15rem 0;
            letter-spacing: -0.01em;
          }}
          .ht-page-desc {{
            font-size: 0.84rem;
            color: {PALETTE['muted']};
            margin: 0;
          }}
          .ht-surface-card {{
            background: rgba(15, 29, 44, 0.88);
            border: 1px solid {PALETTE['border_subtle']};
            border-top: 2px solid rgba(32, 198, 210, 0.35);
            border-radius: 8px;
            padding: 0.82rem 0.95rem;
            margin-bottom: 0.65rem;
          }}
          .ht-surface-active {{
            border: 1px solid rgba(32, 198, 210, 0.65) !important;
            border-top: 2px solid {PALETTE['teal']} !important;
            background: rgba(21, 39, 59, 0.95) !important;
          }}
          .ht-center-stage {{
            background: radial-gradient(circle at 50% 25%, rgba(22, 125, 131, 0.22) 0%, rgba(15, 29, 44, 0.94) 70%);
            border: 1px solid rgba(32, 198, 210, 0.34);
            border-radius: 10px;
            padding: 1.0rem 1.15rem;
            margin-bottom: 0.7rem;
          }}
          .ht-card-label {{
            font-size: 0.67rem;
            font-weight: 700;
            letter-spacing: 0.10em;
            color: {PALETTE['muted']};
            text-transform: uppercase;
          }}
          .ht-kpi-value {{
            font-size: 1.48rem;
            font-weight: 700;
            color: {PALETTE['ivory']};
            font-variant-numeric: tabular-nums;
            line-height: 1.22;
            margin-top: 0.18rem;
          }}
          .ht-kpi-sub {{
            font-size: 0.77rem;
            color: {PALETTE['muted']};
            margin-top: 0.2rem;
          }}
          .ht-progress-track {{
            width: 100%;
            height: 5px;
            background: rgba(134, 153, 170, 0.20);
            border-radius: 99px;
            overflow: hidden;
            margin-top: 5px;
          }}
          .ht-progress-fill {{
            height: 100%;
            border-radius: 99px;
            background: linear-gradient(90deg, #167D83 0%, #20C6D2 100%);
          }}
          .ht-trace-grid {{
            display: grid;
            grid-template-columns: repeat(2, 1fr);
            gap: 6px;
            margin-top: 8px;
          }}
          .ht-trace-step {{
            background: rgba(7, 14, 23, 0.65);
            border: 1px solid {PALETTE['border_subtle']};
            border-radius: 6px;
            padding: 6px 8px;
            font-size: 0.75rem;
          }}
          .ht-badge {{
            display: inline-block;
            padding: 2px 7px;
            border-radius: 4px;
            font-size: 0.66rem;
            font-weight: 700;
            letter-spacing: 0.06em;
            text-transform: uppercase;
            border: 1px solid transparent;
          }}
          .ht-badge-observed {{
            background: rgba(240, 238, 230, 0.09);
            color: {PALETTE['ivory']};
            border-color: rgba(240, 238, 230, 0.22);
          }}
          .ht-badge-forecast {{
            background: {PALETTE['teal_soft']};
            color: #6CECF4;
            border-color: rgba(32, 198, 210, 0.45);
          }}
          .ht-badge-hypothetical {{
            background: {PALETTE['amber_soft']};
            color: {PALETTE['amber']};
            border-color: rgba(226, 169, 79, 0.50);
          }}
          .ht-sev-INFO {{
            background: rgba(134, 153, 170, 0.16);
            color: #C3CFD9;
            border-color: rgba(134, 153, 170, 0.35);
          }}
          .ht-sev-WATCH {{
            background: rgba(226, 169, 79, 0.16);
            color: #ECC07A;
            border-color: rgba(226, 169, 79, 0.45);
          }}
          .ht-sev-WARNING {{
            background: rgba(235, 130, 66, 0.18);
            color: #F6A46E;
            border-color: rgba(235, 130, 66, 0.50);
          }}
          .ht-sev-CRITICAL {{
            background: rgba(224, 82, 96, 0.19);
            color: #F48993;
            border-color: rgba(224, 82, 96, 0.52);
          }}
          .ht-disclaimer {{
            background: rgba(11, 22, 35, 0.88);
            border-left: 3px solid {PALETTE['amber']};
            border-top: 1px solid {PALETTE['border_subtle']};
            border-right: 1px solid {PALETTE['border_subtle']};
            border-bottom: 1px solid {PALETTE['border_subtle']};
            border-radius: 5px;
            padding: 0.58rem 0.85rem;
            font-size: 0.78rem;
            color: #C9D2DB;
            margin: 0.45rem 0 0.75rem 0;
          }}
          .ht-rule {{
            border: 0;
            border-top: 1px solid {PALETTE['border_subtle']};
            margin: 0.65rem 0;
          }}
          .ht-clean-list {{
            margin: 0.4rem 0 0 1.05rem;
            padding: 0;
            font-size: 0.83rem;
            color: #CFD6DD;
            line-height: 1.48;
          }}
          .ht-body-text {{
            font-size: 0.84rem;
            color: {PALETTE['ivory']};
            line-height: 1.45;
          }}
          .ht-login-wrap {{
            padding: 0.8rem 0 0.75rem 0;
            border-bottom: 1px solid {PALETTE['border_subtle']};
            margin-bottom: 1rem;
          }}
          /* Left sidebar vertical Mission Control navigation styling */
          section[data-testid="stSidebar"] div.stButton > button {{
            justify-content: flex-start !important;
            text-align: left !important;
            border-radius: 7px !important;
            font-size: 0.81rem !important;
            font-weight: 600 !important;
            padding: 0.44rem 0.72rem !important;
            border: 1px solid rgba(134, 153, 170, 0.16) !important;
            transition: border-color 0.15s ease, background 0.15s ease !important;
          }}
          section[data-testid="stSidebar"] div.stButton > button[kind="primary"] {{
            background: linear-gradient(90deg, rgba(22, 125, 131, 0.36) 0%, rgba(32, 198, 210, 0.14) 100%) !important;
            border: 1px solid rgba(32, 198, 210, 0.65) !important;
            border-left: 3px solid {PALETTE['teal']} !important;
            color: #F0EEE6 !important;
          }}
          section[data-testid="stSidebar"] div.stButton > button[kind="secondary"] {{
            background: rgba(15, 29, 44, 0.55) !important;
            color: #C9D2DB !important;
          }}
          section[data-testid="stSidebar"] div.stButton > button[kind="secondary"]:hover {{
            border-color: rgba(32, 198, 210, 0.45) !important;
            color: #F0EEE6 !important;
          }}
          /* Compact action pills & responsive wrap */
          div.stButton > button {{
            border-radius: 6px !important;
            font-size: 0.78rem !important;
            font-weight: 600 !important;
            padding: 0.34rem 0.55rem !important;
          }}
          @media (max-width: 900px) {{
            .block-container {{
              padding-left: 0.8rem !important;
              padding-right: 0.8rem !important;
            }}
          }}
          div[data-testid="stDataFrame"] {{
            border: 1px solid {PALETTE['border_subtle']};
            border-radius: 6px;
          }}
        </style>
        """,
        unsafe_allow_html=True,
    )
