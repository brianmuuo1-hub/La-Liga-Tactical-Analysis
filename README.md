# La Liga 2020/21 Tactical Fingerprints

**A deep tactical analysis of La Liga's most recent complete StatsBomb season.**

This project goes beyond basic player stats to fingerprint how teams actually played — their pressing intensity, build-up directness, and attacking threat patterns.

## Key Features
- **PPDA (Passes Per Defensive Action)**: Measures pressing intensity.
- **Field Tilt & Possession Profile**: Volume vs. accuracy to identify control vs. counter-attacking sides.
- **Head-to-Head Comparator**: Pick any two teams and compare their fingerprints in Streamlit.
- **Rich EDA**: 3 publication-ready bar/scatter charts saved to `outputs/`.

## Findings Snapshot (from data)
- **Barcelona** were the league's possession outliers: 752 passes/game at 89% completion, generating 2.06 xG/game.
- **Real Madrid** matched Barça's threat (2.11 xG) from just 2 sampled matches at higher directness.
- Pressing leaders in the sample (Huesca, Alavés, Getafe) applied 210+ pressures/game vs. Barça's 132 — a clear high-press vs. possession contrast.

## Run It
```powershell
pip install -r requirements.txt
python -X utf8 ingest.py           # Pulls La Liga 2020/21 (35 matches in open data subset)
python -X utf8 tactical_features.py # Builds laliga_team_tactics.csv
python -X utf8 eda_charts.py        # Generates outputs/*.png
streamlit run app/streamlit_app.py
```

> Note: StatsBomb's open-data release for La Liga 2020/21 currently covers 35 matches (all Barcelona fixtures). Metrics are match-sample based; the fingerprint method generalises to a full season. See Limitations.

## Limitations
- Open-data subset: only Barcelona matches available for 2020/21 in this release; team averages for Barcelona are full-sample (35 games) while opponents are 1–2 game samples. Interpret opponent rows as match-level fingerprints, not season ranks.
- Event data only: no tracking/freeze-frame positioning.
- Data: StatsBomb Open Data (CC BY-NC-SA 4.0).

## Next Steps
- Add reason-specific PPDA and possession-value (xT) once full-season data is available.
- Opposition dossier generator: pick an opponent → pitch maps + tactical notes.
