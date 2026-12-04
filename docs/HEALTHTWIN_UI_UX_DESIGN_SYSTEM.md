# HealthTwin AI — UI/UX Design System Specification (Phase 0.6)

Implemented in [`dashboard/theme.py`](../dashboard/theme.py), [`.streamlit/config.toml`](../.streamlit/config.toml), and [`dashboard/components.py`](../dashboard/components.py).

---

## 1. Institutional Intelligence Palette

| Token | Hex / Value | Usage |
| :--- | :--- | :--- |
| Deep Navy Background | `#101F30` | Main application canvas and Plotly plot interior |
| Dark Surface | `#17283A` | Structured surface cards, Plotly outer frame, 1px hairline borders |
| Primary Teal | `#167D83` | Active accents, forecast highlights, primary buttons, conformal intervals |
| Muted Amber Accent | `#D5A45B` | Warning/hypothetical distinctions, point markers, governance boundary left border |
| Warm Ivory Ink | `#E9E7DF` | Primary headings, numerical metrics (`tabular-nums`), observed series trace |
| Muted Slate Grey | `#8493A1` | Metadata labels, axis ticks, secondary captions |

---

## 2. Epistemic & Severity Differentiation Rules

1. **Data Provenance Badges (`badge_html`):**
   - `OBSERVED HISTORY` (ivory border pill) vs `PERSISTED FORECAST` (teal pill) vs `HYPOTHETICAL SCENARIO` (amber pill).
2. **Operational Alert Severity (`severity_html`):**
   - `INFO` (muted slate/grey, calm)
   - `WATCH` (soft muted amber)
   - `WARNING` (amber-orange)
   - `CRITICAL` (muted crimson — reserved strictly for severe distribution drift/threshold breaches)
3. **Accessibility & Motion:**
   - Responsive CSS Auto-Fit Grid (`repeat(auto-fit, minmax(205px, 1fr))`) on target summary cards prevents wrapping cramp at `768px` tablet widths while preserving a balanced 5-card row at `1440px`.
   - `@media (prefers-reduced-motion: reduce)` plus explicit sidebar **Reduced Motion** checkbox disable UI fade animations cleanly.
4. **3D Visualization With 2D Fallback:**
   - Screen 01 provides an optional **3D Horizon Manifold** (`Plotly go.Surface` visualizing `80% Lower`, `Point Forecast`, and `80% Upper` across all 7 horizons) with a crisp one-click fallback to **2D Trajectory + Intervals**.
