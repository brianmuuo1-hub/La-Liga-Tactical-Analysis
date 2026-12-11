# La Liga 2020/21 Tactical Fingerprints

A tactical and opposition analysis engine profiling the 2020/21 La Liga season using StatsBomb open data. This project moves beyond raw stats to map team "fingerprints" — how they press, how they build up, and where they generate threat.

## The Analyst Brief
*“We're analyzing upcoming opponents. How do they build up, how intense is their press, and what is their primary attacking threat?”*

This tool provides a rapid-response analysis framework:
- **Possession-based teams** (e.g., Barcelona) vs. **Direct/Pressing-based sides** (e.g., Alavés).
- **Pressing intensity** (High Pressures vs. Mid-block).
- **Comparative tactical fingerprints** for any two teams in the dataset.

## Methodology

### 1. Data Pipeline
*   **Ingestion (`ingest.py`)**: 35 La Liga 2020/21 matches ingested (StatsBomb open-data subset).
*   **Feature Engineering (`tactical_features.py`)**:
    *   **Pressing**: Aggregated `Pressure` events; defined `high_press` as pressures occurring in the attacking third (x ≥ 80m).
    *   **Build-up**: Defined `is_build_up_pass` (Passes in defensive/middle thirds, x ≤ 80m).
    *   **Attacking Threat**: Non-penalty shots, Expected Goals (xG), and progressive pass/carry volumes.
    *   **PPDA (Passes Per Defensive Action)**: While a full-season PPDA requires tracking-level pass precision, we use an event-data proxy: `Barça buildup passes / Opponent defensive actions` to measure how teams approached the league's dominant possession side.

### 2. Tactical Metrics
Metrics are aggregated by match and team, then averaged for season profiles:
- **Attacking Threat**: Average xG and shots per game.
- **Possession Volume**: Passes per game and pass completion %.
- **Pressing Intensity**: Pressures in the final third per game.

## The Dashboard (`app/streamlit_app.py`)
- **Style Scatter**: Teams plotted by Passes (volume) vs Pressures (intensity).
- **Role Leaderboards**: Teams ranked by xG threat and defensive active-actions.
- **Fingerprint Comparator**: Head-to-head comparison table for any two teams, enabling rapid opposition scouting notes.

## Run It
```powershell
pip install -r requirements.txt
python -X utf8 ingest.py           # Pulls raw data
python -X utf8 tactical_features.py # Generates data/processed/laliga_team_tactics.csv
python -X utf8 eda_charts.py        # Generates publication-ready PNGs in outputs/
streamlit run app/streamlit_app.py
```

## Key Findings (2020/21 Data subset)
- **Barça Style**: 752 passes/game, 89% completion, 2.06 xG/game — the clear possession/threat baseline.
- **Pressing Contrast**: High-press outliers like **Getafe** and **Alavés** recorded ~210 pressures/match vs. Barça, contrasted with Barça's own ~132 pressures/match — illustrating the high-intensity defensive strategy often deployed *against* them.

## Limitations
- **Data Subset**: Open-data release covers 35 matches — all Barcelona fixtures. Opponent metrics are accurate *as played vs. Barcelona* but not representative of full-season averages.
- **Event-only**: Pressing analysis lacks tracking context for off-ball positioning.
- **Data Source**: StatsBomb Open Data (CC BY-NC-SA 4.0).
