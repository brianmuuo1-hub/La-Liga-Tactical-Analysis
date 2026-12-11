"""Ingest La Liga 2020/21 from StatsBomb open data."""
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import pandas as pd
from statsbombpy import sb

RAW = Path("data/raw")
RAW.mkdir(parents=True, exist_ok=True)
COMP_ID = 11  # La Liga
SEASON_ID = 90 # 2020/2021

def main():
    print(f"Fetching La Liga 2020/21 (Comp {COMP_ID}, Season {SEASON_ID})...")
    matches = sb.matches(competition_id=COMP_ID, season_id=SEASON_ID)
    matches.to_pickle(RAW / "matches.pkl")
    ids = matches["match_id"].tolist()
    print(f"Found {len(ids)} matches.")

    # Simplified ingest to just get events + lineups
    def fetch(mid):
        try:
            return mid, sb.events(match_id=mid), sb.lineups(match_id=mid)
        except:
            return mid, None, None

    with ThreadPoolExecutor(max_workers=8) as ex:
        results = list(ex.map(fetch, ids))

    events = pd.concat([r[1] for r in results if r[1] is not None], ignore_index=True)
    events.to_pickle(RAW / "events.pkl")

    # lineups are dicts of teams, flatten them
    lineups_list = []
    for mid, ev, lu in results:
        if lu:
            for team, df in lu.items():
                df = df.copy()
                df["team"] = team
                df["match_id"] = mid
                lineups_list.append(df)
    pd.concat(lineups_list, ignore_index=True).to_pickle(RAW / "lineups.pkl")
    print("Ingestion complete.")

if __name__ == "__main__":
    main()
