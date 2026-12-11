"""Streamlit Tactical Fingerprinting Dashboard for La Liga 2020/21"""
from pathlib import Path
import pandas as pd
import streamlit as st
import plotly.express as px

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "data" / "processed"

st.set_page_config(page_title="La Liga 20/21 Tactical Fingerprints", layout="wide")
st.title("🔍 La Liga 2020/21 Tactical Fingerprints")

@st.cache_data
def load_data():
    tactics = pd.read_csv(OUT / "laliga_team_tactics.csv", encoding="utf-8-sig")
    return tactics

tactics = load_data()

# KPI Row
c1, c2, c3, c4 = st.columns(4)
c1.metric("Highest Attacking Threat (xG)", tactics.loc[tactics["avg_xg"].idxmax(), "team"])
c2.metric("Most Possession-Oriented", tactics.loc[tactics["avg_passes"].idxmax(), "team"])
c3.metric("Most Intense Pressing", tactics.loc[tactics["avg_pressures"].idxmax(), "team"])
c4.metric("Most Passing Accuracy", f"{tactics['pass_completion'].max()*100:.1f}%")

# Bar Charts
tab1, tab2, tab3 = st.tabs(["Attacking Threat (xG)", "Pressing Intensity", "Possession Profile"])

with tab1:
    st.markdown("### Avg expected goals generated per match")
    fig = px.bar(tactics.sort_values("avg_xg", ascending=False), x="avg_xg", y="team", orientation="h", color="avg_xg", color_continuous_scale="Viridis")
    fig.update_layout(yaxis={"categoryorder": "total ascending"}, height=500)
    st.plotly_chart(fig, use_container_width=True)

with tab2:
    st.markdown("### Avg pressures applied per match")
    fig2 = px.bar(tactics.sort_values("avg_pressures", ascending=False), x="avg_pressures", y="team", orientation="h", color="avg_pressures", color_continuous_scale="Magma")
    fig2.update_layout(yaxis={"categoryorder": "total ascending"}, height=500)
    st.plotly_chart(fig2, use_container_width=True)

with tab3:
    st.markdown("### Possession volume vs accuracy — bubble size represents xG threat")
    fig3 = px.scatter(tactics, x="avg_passes", y="pass_completion", size="avg_xg", hover_name="team", hover_data=["avg_xg", "avg_pressures"])
    st.plotly_chart(fig3, use_container_width=True)

# Tactical fingerprint comparator
st.markdown("---")
st.subheader("⚖️ Head-to-Head Tactical Fingerprint Comparison")
teams = tactics["team"].tolist()
colA, colB = st.columns(2)
with colA: teamA = st.selectbox("Team A", teams, index=teams.index("Barcelona") if "Barcelona" in teams else 0)
with colB: teamB = st.selectbox("Team B", teams, index=teams.index("Atlético Madrid") if "Atlético Madrid" in teams else 1)

idxA = tactics[tactics["team"] == teamA].iloc[0]
idxB = tactics[tactics["team"] == teamB].iloc[0]

st.markdown(f"**{teamA}** vs **{teamB}**")
st.dataframe(pd.DataFrame({
    "Metric": ["Avg Passes", "Pass Completion %", "Progressive Passes", "Avg Pressures", "Avg xG"],
    teamA: [idxA["avg_passes"], idxA["pass_completion"]*100, idxA["avg_prog_passes"], idxA["avg_pressures"], idxA["avg_xg"]],
    teamB: [idxB["avg_passes"], idxB["pass_completion"]*100, idxB["avg_prog_passes"], idxB["avg_pressures"], idxB["avg_xg"]],
}).style.format(precision=2), use_container_width=True)
