# Boxing Career Dominance Index (BCDI)

Which champions sustained dominance in world title bouts? For fans and analysts, V1.0 compares recorded title careers across divisions and eras. Opportunity, opponent strength and small samples limit comparisons.

[Open Boxing](https://openboxing.org/api) → requests → Pandas / NumPy → SQLite → Dash / Plotly

From this directory with Python 3.11+ run

    python -m pip install -r requirements.txt
    python data_pipeline.py
    python app.py

Open http://127.0.0.1:8050/ . BCDI.ipynb runs independently with the same pipeline. The local database is regenerated, excluded from Git pending redistribution review. No API key required. Rate limits unverified.

Fetch /champions/all/index.json, /reigns/all/index.json and /bouts/all/index.json under the API root. One row per champion, reign or bout ID. Missing opponent IDs remain null. Only dated finished bouts through the cutoff count. NC excluded. A winning defense requires a matching organization and title division held before and through fight day. Count once per bout. Union reign intervals before measuring years.

Cap each ratio at one and sum weighted points for defenses (25 at 12), win rate (25 at 85%), years (25 at 10), KO/TKO/RTD wins per win (15 at 60%) and divisions (10 at 4). Missing rates prevent ranking. Ties retained.

On 2026-12-16, 1,553 ranked, 29 reached 90 and two reached 100. Search Mayweather for 94.62. Reset, choose one division and 100–100 for no matches. Reset restores all charts. Refresh rebuilds a temporary snapshot before replacement.

For Haoyu's review, mount layout() at /boxing, call register_callbacks(app) once and load assets/boxing.css. Keep the module database separate. Dependencies are in requirements.txt.

![Dashboard](dashboard.png)
