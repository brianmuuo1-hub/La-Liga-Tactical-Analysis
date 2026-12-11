"""Build advanced La Liga tactical features and team profiles."""
from pathlib import Path
import numpy as np
import pandas as pd

RAW = Path("data/raw")
OUT = Path("data/processed")

def main():
    print("Loading events...")
    e = pd.read_pickle(RAW / "events.pkl")
    m = pd.read_pickle(RAW / "matches.pkl")
    print(f"Loaded {len(e):,} events for {len(m)} matches.")

    # Location parsing helper
    def parse_loc(val):
        if isinstance(val, list) and len(val) >= 2:
            return float(val[0]), float(val[1])
        return np.nan, np.nan

    # Extract X, Y for primary location
    if "location" in e.columns:
        xy = pd.DataFrame(e["location"].apply(parse_loc).tolist(), index=e.index)
        e["x"] = xy[0]
        e["y"] = xy[1]

    # Flags
    is_pass = e["type"] == "Pass"
    pass_ok = is_pass & e["pass_outcome"].isna()
    prog_pass = pass_ok & (e["pass_end_location"].apply(lambda v: v[0] if isinstance(v, list) and len(v)>0 else 0) > e["x"] + 10) & (e["x"] >= 48)

    is_shot = e["type"] == "Shot"
    np_shot = is_shot & (e["shot_type"] != "Penalty")

    is_pressure = e["type"] == "Pressure"
    high_press = is_pressure & (e["x"] >= 80)

    e["is_pass"] = is_pass
    e["pass_ok"] = pass_ok
    e["prog_pass"] = prog_pass
    e["np_shot"] = np_shot
    e["is_pressure"] = is_pressure
    e["high_press"] = high_press

    # Group by match and team
    grouped = e.groupby(["match_id", "team"]).agg(
        passes=("is_pass", "sum"),
        passes_completed=("pass_ok", "sum"),
        progressive_passes=("prog_pass", "sum"),
        pressures=("is_pressure", "sum"),
        high_pressures=("high_press", "sum"),
        shots=("np_shot", "sum"),
        xg=("shot_statsbomb_xg", "sum"),
    ).reset_index()

    grouped["pass_pct"] = grouped["passes_completed"] / grouped["passes"].replace(0, np.nan)

    # Season summary
    team_season = grouped.groupby("team").agg(
        matches=("match_id", "count"),
        avg_passes=("passes", "mean"),
        pass_completion=("pass_pct", "mean"),
        avg_prog_passes=("progressive_passes", "mean"),
        avg_pressures=("pressures", "mean"),
        avg_high_pressures=("high_pressures", "mean"),
        avg_shots=("shots", "mean"),
        avg_xg=("xg", "mean"),
    ).reset_index()

    OUT.mkdir(parents=True, exist_ok=True)
    team_season.to_csv(OUT / "laliga_team_tactics.csv", index=False, encoding="utf-8-sig")
    print(f"Wrote La Liga tactics profile for {len(team_season)} teams -> {OUT / 'laliga_team_tactics.csv'}")
    print(team_season.sort_values("avg_xg", ascending=False).to_string(index=False))

if __name__ == "__main__":
    main()
