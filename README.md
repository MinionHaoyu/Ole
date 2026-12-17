# Olé! · Football and boxing statistics

**Haoyu Wu and Jialin Yang · Programming for Data Science**

[Live dashboard](https://ole-boxing.onrender.com/) · [Open in Colab](https://colab.research.google.com/github/MinionHaoyu/Ole/blob/main/Ole_Final_Project.ipynb) · [View the notebook](Ole_Final_Project.ipynb)

Olé! lets fans inspect the numbers behind athlete rankings. In football, change how much each skill counts and see who moves up. In boxing, explore a champion’s record and see how each achievement contributes to a fixed score. Each sport uses its own comparison group and scoring rules.

## What changes a striker’s rank?

Choose **ST** and **450+ minutes** in the [Scouting Room](https://ole-boxing.onrender.com/football). Open **Rating weights** and increase Goals from 1 to 5, leaving the other five weights at 1.

In our Premier League sample through December 14, 2026, Erling Haaland moved from fifth to second among 25 strikers. Increasing the minimum to 900 minutes left 13 strikers and moved him to first. His performance stayed the same throughout.

![Football dashboard showing the position selector, minutes filter and ranked strikers](docs/football-dashboard.png)

## Why can an unbeaten champion score below 100?

In [Boxing](https://ole-boxing.onrender.com/boxing), set the points range to **90–100**. On December 16, 2026, just 29 of 1,553 ranked champions qualified. Search for **Mayweather** to see how the Boxing Career Dominance Index (BCDI) works.

Floyd Mayweather Jr won all 26 recorded title fights. Ten wins came by stoppage. His 38.46% finish rate earned 9.62 of 15 points because the model awards full credit at 60%. He reached the cap in all four other categories for a total of **94.62**.

![Boxing dashboard with champion filters, leaderboard, tenure and defenses, and score distribution](docs/boxing-dashboard.png)

## Run the analysis without a key

Open [Ole_Final_Project.ipynb](https://colab.research.google.com/github/MinionHaoyu/Ole/blob/main/Ole_Final_Project.ipynb) and choose **Runtime → Run all**. The notebook includes English and Chinese comments and runs independently of the Dash server.

- **Boxing** downloads public records, applies the December 16 cutoff and builds SQLite tables. Set `BOXING_ONLINE = False` to recompute scores from embedded career aggregates offline. Download failures also use this fallback.
- **Football** uses derived December rankings and scoring totals by default. A separate fictional fixture tests the parser and database writes. It never enters the findings. Use `FOOTBALL_MODE = 'local'` for the project database, `'cache'` for complete private JSON responses or `'live'` for a subscription import using the environment variable below.

The notebook creates temporary databases. Follow the next steps to build persistent snapshots for the website. Fresh imports may differ from the dated examples.

## Run the dashboard locally

Use Python 3.12. From a macOS or Linux terminal run

```bash
git clone https://github.com/MinionHaoyu/Ole.git
cd Ole
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m modules.boxing.data_pipeline
```

The home and boxing pages can run now. To add football, set `SOCCER_DATA_API_KEY` in your environment or an ignored root `.env` file using a Soccer Data subscription with match and player-stat access. Run the following command once. It consumes API quota.

```bash
python -m modules.football.data_pipeline
```

With a complete local cache, use `python -m modules.football.data_pipeline --offline` instead. Keep credentials, raw responses and databases out of Git.

Start the server with `python app.py` and visit [localhost:8050](http://127.0.0.1:8050/). Stop it with Ctrl+C. For local notebook execution, install `python -m pip install -r modules/football/requirements-notebook.txt` and select this environment as the Jupyter kernel.

## Data sources and architecture

| Source | REST requests | Observation |
| --- | --- | --- |
| [Soccer Data](https://soccer-data.co/docs/reference/matches/player-stats) | GET `https://api.soccer-data.co/v1/matches` with competition, season, finished status and pagination, then `/v1/matches/{id}/player-stats` | One player per match |
| [Open Boxing](https://openboxing.org/api) | GET `https://openboxing.org/api/{resource}/all/index.json` for `champions`, `reigns` and `bouts` | One champion, title reign or bout per source record |

1. **Requests** checks HTTP responses and parses JSON. Imports run separately from dashboard filtering.
2. **Pandas and NumPy** normalize nested fields, validate identifiers and calculate metrics. The [football pipeline](modules/football/data_pipeline.py) excludes unused substitutes and groups transfers by player ID. The [boxing pipeline](modules/boxing/data_pipeline.py) counts overlapping reigns once and separates multiple titles attached to one bout.
3. **SQLite** stores football matches, appearances and player totals in `modules/football/soccer.db`. Match and player IDs connect the tables. In `modules/boxing/bcdi.db`, champion IDs connect scores and reigns to names, while bout IDs link fights to titles.
4. **Dash and Plotly** share [one application](app.py). [Football callbacks](modules/football/app.py) rerank the selected cohort using six weighted percentiles. [Boxing callbacks](modules/boxing/app.py) query stored scores by champion, division count and points range. Filters update the charts without another API call.

### Limits and checks

Football positions depend on an editorial mapping. Goals, expected goals and conversion capture related skills. Boxing records may be incomplete because 3,725 of 7,290 usable bouts lacked at least one fighter ID in our snapshot. The index does not adjust for opponent strength.

Run `python -m unittest modules.football.test_football` for football checks. To test empty results in Boxing, select Mayweather, set the range to 100–100 and confirm that the charts clear. Restore 0–100 to recover his record.

See the [football methods](docs/FOOTBALL_SPEC.md) and [boxing notes](modules/boxing/README.md) for more detail.
