"""Compute Anti-Barcelona tactical metrics for La Liga 2020/21.
Focus: How teams defended and countered against Koeman's Barca.
WARNING: this file must never be Streamlit's main file -- it reads the
gitignored data/raw/ pickles and will crash with FileNotFoundError on
Streamlit Cloud. Point the app at app/streamlit_app.py.
"""
from pathlib import Path
import numpy as np
import pandas as pd

RAW = Path(__file__).resolve().parent / "data" / "raw"
OUT = Path(__file__).resolve().parent / "data" / "processed"


def main():
    print("Loading events and matches...")
    e = pd.read_pickle(RAW / "events.pkl")
    m = pd.read_pickle(RAW / "matches.pkl")

    # Filter to exclude non-match events
    e = e[e["team"].notna()].copy()

    # This cache keeps raw [x, y] lists (no location_x split like the EPL slim cache)
    def _loc(s, i):
        return s.apply(lambda v: float(v[i]) if isinstance(v, list) and len(v) > i else np.nan)

    if "location_x" not in e.columns and "location" in e.columns:
        e["location_x"] = _loc(e["location"], 0)

    # Identify match teams to distinguish Barca from Opponents
    match_map = m.set_index("match_id")[["home_team", "away_team"]].to_dict('index')

    # 1. PPDA (Passes Per Defensive Action)
    # Standard PPDA = Opponent Passes in first 60m / (Tackles + Interceptions + Challenges + Fouls)
    # We will compute "PPDA allowed" by Barca (how opponents pressed Barca)

    # Define defensive actions
    is_defensive = e["type"].isin(["Duel", "Interception", "Foul Committed", "Block", "Pressure"])
    # Simplify: focus on the 'active' ones
    def_types = ["Interception", "Foul Committed", "Pressure"]
    e["is_def_action"] = e["type"].isin(def_types) | ((e["type"] == "Duel") & (e["duel_type"] == "Tackle"))

    # Passes in the first 60m of the pitch (StatsBomb X: 0-80)
    e["is_build_up_pass"] = (e["type"] == "Pass") & (e["location_x"] <= 80) & (e["pass_outcome"].isna())
    e["np_shot"] = (e["type"] == "Shot") & (e["shot_type"] != "Penalty")

    # Aggregate per match and team
    stats = e.groupby(["match_id", "team"]).agg(
        passes_allowed_build_up=("is_build_up_pass", "sum"),
        defensive_actions=("is_def_action", "sum"),
        shots=("np_shot", "sum"),
        xg=("shot_statsbomb_xg", "sum")
    ).reset_index()

    # To calculate how much TEAM pressed BARCA:
    # We need Team A's defensive actions vs Barca's build-up passes
    results = []
    for mid in stats["match_id"].unique():
        m_stats = stats[stats["match_id"] == mid]
        if len(m_stats) < 2: continue

        teams = list(m_stats["team"].unique())
        barca = "Barcelona"
        if barca not in teams: continue

        opp = [t for t in teams if t != barca][0]

        barca_stats = m_stats[m_stats["team"] == barca].iloc[0]
        opp_stats = m_stats[m_stats["team"] == opp].iloc[0]

        # PPDA of Opponent vs Barca = Barca build-up passes / Opponent defensive actions
        opp_ppda = barca_stats["passes_allowed_build_up"] / opp_stats["defensive_actions"] if opp_stats["defensive_actions"] > 0 else np.nan

        results.append({
            "opponent": opp,
            "match_id": mid,
            "opp_ppda_vs_barca": opp_ppda,
            "opp_xg_vs_barca": opp_stats["xg"],
            "opp_shots_vs_barca": opp_stats["shots"],
            "opp_xg_per_shot": opp_stats["xg"] / opp_stats["shots"] if opp_stats["shots"] > 0 else 0
        })

    anti_barca = pd.DataFrame(results)
    # Average across matches (some might have played twice)
    summary = anti_barca.groupby("opponent").agg(
        avg_ppda=("opp_ppda_vs_barca", "mean"),
        avg_xg=("opp_xg_vs_barca", "mean"),
        avg_xg_per_shot=("opp_xg_per_shot", "mean")
    ).reset_index()

    summary.to_csv(OUT / "anti_barca_tactics.csv", index=False, encoding="utf-8-sig")
    print(f"Computed anti-Barça metrics for {len(summary)} opponents.")
    print(summary.sort_values("avg_ppda").head(10).to_string(index=False))

if __name__ == "__main__":
    # Ensure np_shot exists by adding it if script is run standalone
    # (Simplified for this version)
    main()
