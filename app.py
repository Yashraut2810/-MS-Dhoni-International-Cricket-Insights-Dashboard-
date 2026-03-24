"""
app.py — MS Dhoni International Career Dashboard
Run: streamlit run app.py
"""

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import base64
import os

from data_loader import load_all
from data_processing import (
    clean_batting, clean_keeping, clean_captaincy,
    batting_kpis, keeping_kpis, captaincy_kpis,
    runs_by_format, avg_sr_by_format, milestones_by_format, runs_by_year,
    dismissals_by_format, apply_filters,
)

# ---------------------------------------------------------------------------
# Helper: encode local image to base64 for HTML embedding
# ---------------------------------------------------------------------------
def img_to_base64(path: str) -> str:
    with open(path, "rb") as f:
        return base64.b64encode(f.read()).decode()

DHONI_IMG = img_to_base64("MS.jpg") if os.path.exists("MS.jpg") else None

# ---------------------------------------------------------------------------
# Page config
# ---------------------------------------------------------------------------
st.set_page_config(
    page_title="MS Dhoni Career Dashboard",
    page_icon="🏏",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ---------------------------------------------------------------------------
# India-blue colour palette
# ---------------------------------------------------------------------------
BLUE_DARK   = "#003366"   # Navy blue
BLUE_MID    = "#0056A8"   # India blue
BLUE_LIGHT  = "#4A90D9"   # Sky blue
BLUE_PALE   = "#A8C8F0"   # Pale blue
GOLD        = "#FF9933"   # Saffron / gold accent
GREEN_IND   = "#138808"   # India green
WHITE       = "#FFFFFF"

FORMAT_COLORS = {
    "ODI":   BLUE_MID,
    "Test":  BLUE_DARK,
    "T20I":  GOLD,
}

# ---------------------------------------------------------------------------
# CSS theming
# ---------------------------------------------------------------------------
st.markdown(f"""
<style>
    /* App background */
    .stApp {{ background-color: #f0f4f9; }}

    /* Sidebar */
    [data-testid="stSidebar"] {{
        background: linear-gradient(180deg, {BLUE_DARK} 0%, {BLUE_MID} 100%);
        color: {WHITE};
    }}
    [data-testid="stSidebar"] * {{ color: {WHITE} !important; }}
    [data-testid="stSidebar"] .stMultiSelect > div > div {{
        background-color: rgba(255,255,255,0.15) !important;
        border: 1px solid rgba(255,255,255,0.4) !important;
    }}

    /* Section headers */
    .section-header {{
        background: linear-gradient(90deg, {BLUE_DARK}, {BLUE_MID});
        color: {WHITE};
        padding: 10px 20px;
        border-radius: 8px;
        font-size: 1.15rem;
        font-weight: 700;
        margin: 20px 0 12px 0;
        letter-spacing: 0.5px;
    }}

    /* KPI cards */
    .kpi-card {{
        background: {WHITE};
        border-radius: 12px;
        padding: 16px 20px;
        text-align: center;
        border-left: 5px solid {BLUE_MID};
        box-shadow: 0 2px 8px rgba(0,0,0,0.08);
    }}
    .kpi-value {{
        font-size: 1.9rem;
        font-weight: 800;
        color: {BLUE_DARK};
        line-height: 1.1;
    }}
    .kpi-label {{
        font-size: 0.78rem;
        color: #555;
        margin-top: 4px;
        text-transform: uppercase;
        letter-spacing: 0.6px;
    }}

    /* Profile card */
    .profile-card {{
        background: linear-gradient(135deg, {BLUE_DARK} 0%, {BLUE_MID} 100%);
        border-radius: 16px;
        padding: 24px;
        color: {WHITE};
        margin-bottom: 18px;
    }}

    /* Divider */
    hr {{ border-color: {BLUE_PALE}; }}
</style>
""", unsafe_allow_html=True)


# ---------------------------------------------------------------------------
# Data loading (cached)
# ---------------------------------------------------------------------------
@st.cache_data
def get_data():
    raw = load_all()
    batting   = clean_batting(raw["batting"])
    keeping   = clean_keeping(raw["keeping"])
    captaincy_raw = raw["captaincy"]
    captaincy = clean_captaincy(captaincy_raw)
    return batting, keeping, captaincy, captaincy_raw

batting_full, keeping_full, captaincy_df, captaincy_raw = get_data()

ALL_FORMATS = ["ODI", "Test", "T20I"]
year_min = int(batting_full["Year"].min())
year_max = int(batting_full["Year"].max())

# ---------------------------------------------------------------------------
# Sidebar
# ---------------------------------------------------------------------------
with st.sidebar:
    st.markdown(f"""
    <div style='text-align:center; padding: 10px 0 20px 0;'>
        <div style='font-size:2.5rem;'>🏏</div>
        <div style='font-size:1.1rem; font-weight:700; letter-spacing:1px;'>
            DHONI STATS HUB
        </div>
        <div style='font-size:0.75rem; opacity:0.8;'>International Career</div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("### 🎛️ Filters")

    selected_formats = st.multiselect(
        "Format",
        options=ALL_FORMATS,
        default=ALL_FORMATS,
    )
    if not selected_formats:
        selected_formats = ALL_FORMATS

    year_range = st.slider(
        "Year Range",
        min_value=year_min,
        max_value=year_max,
        value=(year_min, year_max),
        step=1,
    )

    st.markdown("---")
    st.markdown("### 📊 Analysis Sections")
    show_batting   = st.checkbox("Batting Analysis",      value=True)
    show_keeping   = st.checkbox("Wicketkeeping Analysis", value=True)
    show_captaincy = st.checkbox("Captaincy Analysis",    value=True)

    st.markdown("---")
    st.markdown(
        "<div style='font-size:0.72rem; opacity:0.7; text-align:center;'>"
        "Data: ESPNcricinfo<br>Built with Streamlit & Plotly"
        "</div>",
        unsafe_allow_html=True,
    )

# ---------------------------------------------------------------------------
# Apply filters
# ---------------------------------------------------------------------------
batting, keeping = apply_filters(batting_full, keeping_full, selected_formats, year_range)

# Filter captaincy by format
cap_fmt_map = {"T20I": "T20I", "ODI": "ODI", "Test": "Test"}
captaincy_filtered = captaincy_df[captaincy_df["Format"].isin(selected_formats)]

# ---------------------------------------------------------------------------
# Header — Player Profile
# ---------------------------------------------------------------------------
img_html = (
    f"<img src='data:image/jpeg;base64,{DHONI_IMG}' "
    f"style='width:130px; height:145px; object-fit:cover; object-position:top; "
    f"border-radius:12px; border:3px solid {GOLD}; box-shadow:0 4px 15px rgba(0,0,0,0.4);'/>"
    if DHONI_IMG else "<div style='font-size:4rem;'>🏆</div>"
)

st.markdown(f"""
<div class='profile-card'>
    <table style='width:100%; border:none; color:white;'>
        <tr>
            <td style='width:140px; vertical-align:middle; text-align:center; padding-right:20px;'>
                {img_html}
            </td>
            <td style='vertical-align:middle; padding-left:8px;'>
                <div style='font-size:1.8rem; font-weight:900; letter-spacing:1px;'>MS DHONI</div>
                <div style='font-size:0.9rem; opacity:0.85; margin-top:4px;'>
                    Mahendra Singh Dhoni &nbsp;|&nbsp; India &nbsp;|&nbsp;
                    Wicketkeeper-Batsman &nbsp;|&nbsp; Right-hand bat
                </div>
                <div style='margin-top:10px; font-size:0.82rem; opacity:0.75; line-height:1.6;'>
                    Born: 7 July 1981, Ranchi, Jharkhand &nbsp;•&nbsp;
                    International debut: December 2004 &nbsp;•&nbsp;
                    Retired: August 2020 (Tests: December 2014) &nbsp;•&nbsp;
                    ICC World Cup 2011 Champion • ICC T20 World Cup 2007 Champion
                    • ICC Champions Trophy 2013 Champion
                </div>
            </td>
        </tr>
    </table>
</div>
""", unsafe_allow_html=True)

st.markdown(
    "<h1 style='text-align:center; color:#003366; margin-bottom:4px; font-size:1.7rem;'>"
    "🏏 MS Dhoni — International Career Dashboard"
    "</h1>",
    unsafe_allow_html=True,
)
st.markdown(
    f"<p style='text-align:center; color:#666; font-size:0.85rem; margin-bottom:20px;'>"
    f"Filters active: <b>{', '.join(selected_formats)}</b> &nbsp;|&nbsp; "
    f"Years: <b>{year_range[0]}–{year_range[1]}</b></p>",
    unsafe_allow_html=True,
)

# ---------------------------------------------------------------------------
# KPI Row
# ---------------------------------------------------------------------------
b_kpis  = batting_kpis(batting)
k_kpis  = keeping_kpis(keeping)
c_kpis  = captaincy_kpis(captaincy_raw)

def kpi_card(value, label, icon=""):
    return (
        f"<div class='kpi-card'>"
        f"<div class='kpi-value'>{icon} {value}</div>"
        f"<div class='kpi-label'>{label}</div>"
        f"</div>"
    )

k1, k2, k3, k4, k5, k6, k7 = st.columns(7)
cards = [
    (k1, f"{b_kpis['total_runs']:,}",       "Total Runs",        "🏅"),
    (k2, f"{b_kpis['average']}",             "Batting Avg",       "📈"),
    (k3, f"{b_kpis['strike_rate']}",         "Strike Rate",       "⚡"),
    (k4, f"{k_kpis['total_catches']}",       "Catches",           "🧤"),
    (k5, f"{k_kpis['total_stumpings']}",     "Stumpings",         "🎯"),
    (k6, f"{b_kpis['matches']}",             "Matches",           "🏟️"),
    (k7, f"{c_kpis['win_pct']}%",           "Win % (Captain)",   "🏆"),
]
for col, val, lbl, icon in cards:
    col.markdown(kpi_card(val, lbl, icon), unsafe_allow_html=True)

# ---------------------------------------------------------------------------
# Helper: plotly chart theme
# ---------------------------------------------------------------------------
AXIS_STYLE = dict(
    color=BLUE_DARK,
    tickfont=dict(color=BLUE_DARK, family="Arial, sans-serif", size=12),
    tickcolor=BLUE_DARK,
    linecolor=BLUE_DARK,
)

PLOT_LAYOUT = dict(
    plot_bgcolor="white",
    paper_bgcolor="white",
    font=dict(family="Arial, sans-serif", color="#333"),
    margin=dict(l=30, r=30, t=50, b=40),
    legend=dict(bgcolor="rgba(0,0,0,0)", bordercolor="rgba(0,0,0,0)"),
    xaxis=AXIS_STYLE,
    yaxis=AXIS_STYLE,
)


def fmt_colors(formats):
    return [FORMAT_COLORS.get(f, BLUE_LIGHT) for f in formats]


# ===========================================================================
# BATTING ANALYSIS
# ===========================================================================
if show_batting:
    st.markdown("<div class='section-header'>🏏 Batting Analysis</div>", unsafe_allow_html=True)

    col_a, col_b = st.columns(2)

    # --- Runs by Format (bar) ---
    with col_a:
        rbf = runs_by_format(batting)
        fig = px.bar(
            rbf, x="Format", y="Runs",
            color="Format",
            color_discrete_map=FORMAT_COLORS,
            title="Runs by Format",
            text="Runs",
            template="plotly_white",
        )
        fig.update_traces(texttemplate="%{text:,}", textposition="outside", marker_line_width=0)
        fig.update_layout(**PLOT_LAYOUT, title_font_color=BLUE_DARK, showlegend=False)
        fig.update_yaxes(title="Total Runs")
        st.plotly_chart(fig, use_container_width=True)

    # --- Avg & SR combo ---
    with col_b:
        asr = avg_sr_by_format(batting)
        fig2 = make_subplots(specs=[[{"secondary_y": True}]])
        fig2.add_trace(
            go.Bar(
                x=asr["Format"], y=asr["Average"],
                name="Average", marker_color=[FORMAT_COLORS.get(f, BLUE_LIGHT) for f in asr["Format"]],
                text=asr["Average"], textposition="outside",
            ),
            secondary_y=False,
        )
        fig2.add_trace(
            go.Scatter(
                x=asr["Format"], y=asr["StrikeRate"],
                name="Strike Rate", mode="lines+markers+text",
                line=dict(color=GOLD, width=3),
                marker=dict(size=10, color=GOLD),
                text=asr["StrikeRate"], textposition="top center",
            ),
            secondary_y=True,
        )
        fig2.update_layout(
            title="Average & Strike Rate by Format",
            title_font_color=BLUE_DARK,
            **PLOT_LAYOUT,
        )
        fig2.update_yaxes(title_text="Batting Average", secondary_y=False,
                          tickfont=dict(color=BLUE_DARK), title_font_color=BLUE_DARK)
        fig2.update_yaxes(title_text="Strike Rate", secondary_y=True,
                          tickfont=dict(color=BLUE_DARK), title_font_color=BLUE_DARK)
        fig2.update_xaxes(tickfont=dict(color=BLUE_DARK), title_font_color=BLUE_DARK)
        st.plotly_chart(fig2, use_container_width=True)

    col_c, col_d = st.columns(2)

    # --- Milestones (50s and 100s) ---
    with col_c:
        ms = milestones_by_format(batting)
        ms_melt = ms.melt(id_vars="Format", value_vars=["Fifties", "Hundreds"],
                          var_name="Milestone", value_name="Count")
        fig3 = px.bar(
            ms_melt, x="Format", y="Count", color="Milestone",
            barmode="group",
            color_discrete_map={"Fifties": BLUE_LIGHT, "Hundreds": GOLD},
            title="50s and 100s by Format",
            text="Count",
            template="plotly_white",
        )
        fig3.update_traces(textposition="outside")
        fig3.update_layout(**PLOT_LAYOUT, title_font_color=BLUE_DARK)
        st.plotly_chart(fig3, use_container_width=True)

    # --- Runs over Years ---
    with col_d:
        rby = runs_by_year(batting)
        fig4 = px.line(
            rby, x="Year", y="Runs", color="Format",
            color_discrete_map=FORMAT_COLORS,
            markers=True,
            title="Runs Scored Over the Years",
            template="plotly_white",
        )
        fig4.update_traces(line_width=2.5, marker_size=7)
        fig4.update_layout(**PLOT_LAYOUT, title_font_color=BLUE_DARK)
        fig4.update_xaxes(title="Year", tickformat="d")
        fig4.update_yaxes(title="Runs")
        st.plotly_chart(fig4, use_container_width=True)

    # --- Extra: Top Opponents ---
    st.markdown("#### 🔎 Batting Breakdown vs Opponents")
    top_opp = (
        batting.groupby(["Opponent", "Format"])["Runs"]
        .sum()
        .reset_index()
        .sort_values("Runs", ascending=False)
        .head(20)
    )
    fig5 = px.bar(
        top_opp, x="Runs", y="Opponent", color="Format",
        orientation="h",
        color_discrete_map=FORMAT_COLORS,
        title="Top 20 Run Tallies vs Opponents",
        template="plotly_white",
        text="Runs",
    )
    fig5.update_traces(textposition="outside")
    fig5.update_layout(**PLOT_LAYOUT, title_font_color=BLUE_DARK, height=500)
    st.plotly_chart(fig5, use_container_width=True)


# ===========================================================================
# WICKETKEEPING ANALYSIS
# ===========================================================================
if show_keeping:
    st.markdown("<div class='section-header'>🧤 Wicketkeeping Analysis</div>", unsafe_allow_html=True)

    col_e, col_f = st.columns(2)

    # --- Pie: Catches vs Stumpings ---
    with col_e:
        total_c = k_kpis["total_catches"]
        total_s = k_kpis["total_stumpings"]
        fig6 = go.Figure(go.Pie(
            labels=["Catches", "Stumpings"],
            values=[total_c, total_s],
            hole=0.45,
            marker_colors=[BLUE_MID, GOLD],
            textinfo="label+percent+value",
            hovertemplate="%{label}: %{value} (%{percent})<extra></extra>",
        ))
        fig6.update_layout(
            title="Total Catches vs Stumpings",
            title_font_color=BLUE_DARK,
            **PLOT_LAYOUT,
        )
        st.plotly_chart(fig6, use_container_width=True)

    # --- Dismissals by Format (stacked bar) ---
    with col_f:
        dbf = dismissals_by_format(keeping)
        dbf_filt = dbf[dbf["Format"].isin(selected_formats)]
        fig7 = go.Figure()
        fig7.add_trace(go.Bar(
            x=dbf_filt["Format"], y=dbf_filt["Catches"],
            name="Catches", marker_color=BLUE_MID,
            text=dbf_filt["Catches"], textposition="inside",
        ))
        fig7.add_trace(go.Bar(
            x=dbf_filt["Format"], y=dbf_filt["Stumped"],
            name="Stumpings", marker_color=GOLD,
            text=dbf_filt["Stumped"], textposition="inside",
        ))
        fig7.update_layout(
            barmode="stack",
            title="Dismissals by Format",
            title_font_color=BLUE_DARK,
            **PLOT_LAYOUT,
        )
        st.plotly_chart(fig7, use_container_width=True)

    # --- Dismissals over years ---
    if not keeping.empty and "Year" in keeping.columns:
        yr_keep = keeping.groupby("Year")[["Catches", "Stumped"]].sum().reset_index()
        yr_keep_melt = yr_keep.melt(id_vars="Year", value_vars=["Catches", "Stumped"],
                                     var_name="Type", value_name="Count")
        fig8 = px.line(
            yr_keep_melt, x="Year", y="Count", color="Type",
            color_discrete_map={"Catches": BLUE_MID, "Stumped": GOLD},
            markers=True,
            title="Wicketkeeping Dismissals Over the Years",
            template="plotly_white",
        )
        fig8.update_traces(line_width=2.5, marker_size=7)
        fig8.update_layout(**PLOT_LAYOUT, title_font_color=BLUE_DARK)
        fig8.update_xaxes(title="Year", tickformat="d")
        fig8.update_yaxes(title="Dismissals")
        st.plotly_chart(fig8, use_container_width=True)


# ===========================================================================
# CAPTAINCY ANALYSIS
# ===========================================================================
if show_captaincy:
    st.markdown("<div class='section-header'>🏆 Captaincy Analysis</div>", unsafe_allow_html=True)

    # KPI sub-row
    ck1, ck2, ck3, ck4 = st.columns(4)
    ck1.markdown(kpi_card(f"{c_kpis['capt_matches']}",  "Matches as Captain", "🏟️"), unsafe_allow_html=True)
    ck2.markdown(kpi_card(f"{c_kpis['capt_wins']}",     "Wins",               "✅"), unsafe_allow_html=True)
    ck3.markdown(kpi_card(f"{c_kpis['capt_losses']}",   "Losses",             "❌"), unsafe_allow_html=True)
    ck4.markdown(kpi_card(f"{c_kpis['win_pct']}%",      "Win Percentage",     "📊"), unsafe_allow_html=True)

    st.markdown("")

    col_g, col_h = st.columns(2)

    # --- Format-wise stacked bar ---
    with col_g:
        cap_filt = captaincy_df[captaincy_df["Format"].isin(selected_formats)].copy()
        for col in ["Won", "Lost"]:
            cap_filt[col] = pd.to_numeric(cap_filt[col], errors="coerce").fillna(0).astype(int)

        fig9 = go.Figure()
        fig9.add_trace(go.Bar(
            x=cap_filt["Format"], y=cap_filt["Won"],
            name="Won", marker_color=GREEN_IND,
            text=cap_filt["Won"], textposition="inside",
        ))
        fig9.add_trace(go.Bar(
            x=cap_filt["Format"], y=cap_filt["Lost"],
            name="Lost", marker_color="#CC0000",
            text=cap_filt["Lost"], textposition="inside",
        ))
        fig9.update_layout(
            barmode="stack",
            title="Format-wise Captaincy Record",
            title_font_color=BLUE_DARK,
            **PLOT_LAYOUT,
        )
        st.plotly_chart(fig9, use_container_width=True)

    # --- Win % gauge ---
    with col_h:
        fig10 = go.Figure(go.Indicator(
            mode="gauge+number+delta",
            value=c_kpis["win_pct"],
            delta={"reference": 50, "valueformat": ".1f"},
            number={"suffix": "%", "font": {"size": 40, "color": BLUE_DARK}},
            gauge={
                "axis": {"range": [0, 100], "tickwidth": 1},
                "bar":  {"color": BLUE_MID},
                "bgcolor": "white",
                "steps": [
                    {"range": [0, 40],  "color": "#ffcccc"},
                    {"range": [40, 60], "color": "#fff2cc"},
                    {"range": [60, 100],"color": "#ccffcc"},
                ],
                "threshold": {
                    "line": {"color": GOLD, "width": 4},
                    "thickness": 0.75,
                    "value": 50,
                },
            },
            title={"text": "Overall Win % as Captain", "font": {"color": BLUE_DARK}},
        ))
        fig10.update_layout(**PLOT_LAYOUT)
        st.plotly_chart(fig10, use_container_width=True)

    # --- Win % bar by format ---
    cap_filt2 = captaincy_df[captaincy_df["Format"].isin(selected_formats)].copy()
    cap_filt2["Matches"]  = pd.to_numeric(cap_filt2["Matches"], errors="coerce").fillna(0).astype(int)
    cap_filt2["Won"]      = pd.to_numeric(cap_filt2["Won"],     errors="coerce").fillna(0).astype(int)
    cap_filt2["Win%"]     = (cap_filt2["Won"] / cap_filt2["Matches"] * 100).round(1)

    fig11 = px.bar(
        cap_filt2, x="Format", y="Win%",
        color="Format",
        color_discrete_map=FORMAT_COLORS,
        title="Win Percentage by Format (as Captain)",
        text="Win%",
        template="plotly_white",
    )
    fig11.update_traces(texttemplate="%{text}%", textposition="outside")
    fig11.update_layout(**PLOT_LAYOUT, title_font_color=BLUE_DARK, showlegend=False)
    fig11.update_yaxes(range=[0, 100], title="Win %")
    st.plotly_chart(fig11, use_container_width=True)


# ===========================================================================
# FORMAT COMPARISON TABLE
# ===========================================================================
st.markdown("<div class='section-header'>📋 Format Comparison</div>", unsafe_allow_html=True)

comparison_rows = []
for fmt in selected_formats:
    b_fmt = batting[batting["Format"] == fmt]
    k_fmt = keeping[keeping["Format"] == fmt]
    if b_fmt.empty:
        continue
    kp = batting_kpis(b_fmt)
    kk = keeping_kpis(k_fmt)
    comparison_rows.append({
        "Format":       fmt,
        "Matches":      kp["matches"],
        "Innings":      kp["innings"],
        "Runs":         f"{kp['total_runs']:,}",
        "Highest":      kp["highest_score"],
        "Average":      kp["average"],
        "Strike Rate":  kp["strike_rate"],
        "100s":         kp["hundreds"],
        "50s":          kp["fifties"],
        "4s":           kp["fours"],
        "6s":           kp["sixes"],
        "Catches":      kk["total_catches"],
        "Stumpings":    kk["total_stumpings"],
    })

if comparison_rows:
    cmp_df = pd.DataFrame(comparison_rows).set_index("Format")
    st.dataframe(
        cmp_df.style
            .set_properties(**{"text-align": "center"})
            .set_table_styles([
                {"selector": "th",
                 "props": [("background-color", BLUE_DARK), ("color", "white"),
                            ("font-weight", "bold"), ("text-align", "center")]},
            ]),
        use_container_width=True,
    )

# ---------------------------------------------------------------------------
# Footer
# ---------------------------------------------------------------------------
st.markdown("---")
st.markdown(
    "<p style='text-align:center; color:#999; font-size:0.78rem;'>"
    "🏏 MS Dhoni Career Analytics &nbsp;|&nbsp; Data: ESPNcricinfo &nbsp;|&nbsp;"
    " Built with ❤️ using Streamlit & Plotly"
    "</p>",
    unsafe_allow_html=True,
)
