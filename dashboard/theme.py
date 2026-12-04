"""
Institutional Operational Intelligence Visual Design System & Plotly Theme (Phase 0.6).

Palette:
- Deep Navy Background: #101F30
- Dark Card Surface:    #17283A
- Elevated Surface:     #1E3349
- Primary Teal:         #167D83
- Muted Amber Accent:   #D5A45B
- Warm Ivory Text:      #E9E7DF
- Muted Grey Secondary: #8493A1
"""

from __future__ import annotations

import streamlit as st

PALETTE = {
    "bg": "#101F30",
    "surface": "#17283A",
    "surface_alt": "#1E3349",
    "teal": "#167D83",
    "teal_soft": "rgba(22, 125, 131, 0.18)",
    "amber": "#D5A45B",
    "amber_soft": "rgba(213, 164, 91, 0.16)",
    "warning": "#D97736",
    "critical": "#C94A4A",
    "ivory": "#E9E7DF",
    "muted": "#8493A1",
    "border": "rgba(132, 147, 161, 0.22)",
}


def inject_theme_css(reduced_motion: bool = False) -> None:
    anim_css = (
        ""
        if reduced_motion
        else """
        @keyframes htFadeIn {
          from { opacity: 0; transform: translateY(4px); }
          to   { opacity: 1; transform: translateY(0); }
        }
        .ht-fade-panel { animation: htFadeIn 0.22s ease-out; }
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
            background-color: {PALETTE['bg']};
            color: {PALETTE['ivory']};
            font-variant-numeric: tabular-nums;
          }}
          section[data-testid="stSidebar"] {{
            background-color: #0C1826;
            border-right: 1px solid {PALETTE['border']};
          }}
          .ht-login-wrap {{
            padding: 1.2rem 0 0.9rem 0;
            border-bottom: 1px solid {PALETTE['border']};
            margin-bottom: 1.2rem;
          }}
          .ht-kicker {{
            font-size: 0.72rem;
            font-weight: 700;
            letter-spacing: 0.12em;
            color: {PALETTE['teal']};
            text-transform: uppercase;
            margin-bottom: 0.25rem;
          }}
          .ht-hero-title {{
            font-size: 2.05rem;
            font-weight: 700;
            color: {PALETTE['ivory']};
            margin: 0;
            letter-spacing: -0.02em;
          }}
          .ht-hero-sub {{
            color: {PALETTE['muted']};
            font-size: 0.95rem;
            margin-top: 0.25rem;
          }}
          .ht-page-header {{
            border-bottom: 1px solid {PALETTE['border']};
            padding-bottom: 0.65rem;
            margin-bottom: 1rem;
          }}
          .ht-page-title {{
            font-size: 1.48rem;
            font-weight: 700;
            color: {PALETTE['ivory']};
            margin: 0.1rem 0 0.2rem 0;
          }}
          .ht-page-desc {{
            font-size: 0.88rem;
            color: {PALETTE['muted']};
            margin: 0;
          }}
          .ht-surface-card {{
            background: {PALETTE['surface']};
            border: 1px solid {PALETTE['border']};
            border-radius: 6px;
            padding: 0.95rem 1.05rem;
            margin-bottom: 0.75rem;
          }}
          .ht-card-label {{
            font-size: 0.70rem;
            font-weight: 700;
            letter-spacing: 0.09em;
            color: {PALETTE['muted']};
            text-transform: uppercase;
          }}
          .ht-kpi-value {{
            font-size: 1.55rem;
            font-weight: 700;
            color: {PALETTE['ivory']};
            font-variant-numeric: tabular-nums;
            line-height: 1.25;
            margin-top: 0.2rem;
          }}
          .ht-kpi-sub {{
            font-size: 0.78rem;
            color: {PALETTE['muted']};
            margin-top: 0.22rem;
          }}
          .ht-badge {{
            display: inline-block;
            padding: 2px 8px;
            border-radius: 4px;
            font-size: 0.68rem;
            font-weight: 700;
            letter-spacing: 0.06em;
            text-transform: uppercase;
            border: 1px solid transparent;
          }}
          .ht-badge-observed {{
            background: rgba(233, 231, 223, 0.10);
            color: {PALETTE['ivory']};
            border-color: rgba(233, 231, 223, 0.25);
          }}
          .ht-badge-forecast {{
            background: {PALETTE['teal_soft']};
            color: #6CE0E6;
            border-color: rgba(22, 125, 131, 0.55);
          }}
          .ht-badge-hypothetical {{
            background: {PALETTE['amber_soft']};
            color: {PALETTE['amber']};
            border-color: rgba(213, 164, 91, 0.55);
          }}
          .ht-sev-INFO {{
            background: rgba(132, 147, 161, 0.16);
            color: #C3CFD9;
            border-color: rgba(132, 147, 161, 0.35);
          }}
          .ht-sev-WATCH {{
            background: rgba(213, 164, 91, 0.16);
            color: #E7BE7D;
            border-color: rgba(213, 164, 91, 0.45);
          }}
          .ht-sev-WARNING {{
            background: rgba(217, 119, 54, 0.18);
            color: #F2A56B;
            border-color: rgba(217, 119, 54, 0.5);
          }}
          .ht-sev-CRITICAL {{
            background: rgba(201, 74, 74, 0.20);
            color: #F08787;
            border-color: rgba(201, 74, 74, 0.55);
          }}
          .ht-disclaimer {{
            background: rgba(23, 40, 58, 0.85);
            border-left: 3px solid {PALETTE['amber']};
            border-top: 1px solid {PALETTE['border']};
            border-right: 1px solid {PALETTE['border']};
            border-bottom: 1px solid {PALETTE['border']};
            border-radius: 4px;
            padding: 0.65rem 0.9rem;
            font-size: 0.80rem;
            color: #D5D9DF;
            margin: 0.5rem 0 0.85rem 0;
          }}
          .ht-rule {{
            border: 0;
            border-top: 1px solid {PALETTE['border']};
            margin: 0.7rem 0;
          }}
          .ht-clean-list {{
            margin: 0.4rem 0 0 1.05rem;
            padding: 0;
            font-size: 0.84rem;
            color: #CFD6DD;
            line-height: 1.5;
          }}
          .ht-body-text {{
            font-size: 0.86rem;
            color: {PALETTE['ivory']};
            line-height: 1.48;
          }}
          div[data-testid="stDataFrame"] {{
            border: 1px solid {PALETTE['border']};
            border-radius: 6px;
          }}
        </style>
        """,
        unsafe_allow_html=True,
    )
