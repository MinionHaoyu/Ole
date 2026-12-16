# Application architecture

The boxing branch runs a shared Dash application in app.py. The home page and boxing dashboard are active. Football serves the Scouting Room from its own local snapshots. A missing football snapshot leaves the other pages available.

## Data flow

| Stage | Responsibility | Verification |
| --- | --- | --- |
| API | Each sport fetches its own records and records query scope and retrieval time | Check response status, pagination and sample coverage |
| Pandas | Parse types, normalize units and identify duplicates at the documented observation level | Reconcile input, rejected and output counts |
| SQLite | Store cleaned records with stable keys and source metadata | Repeat an import and check that counts stay stable |
| Sport analysis | Query the selected cohort, apply eligibility rules and compute ratings | Reproduce a sample result by hand |
| Dash and Plotly | Connect filters to the selected sport's visualizations | Verify chart, summary and sample size change together |

Keep data refresh separate from interactive filtering. A failed refresh should preserve the last valid dataset and expose its date. If no dataset exists, display an unavailable state.

## Integration

- Haoyu owns the Dash instance, routing, database connection settings, shared styles and navigation. Routes are /, /football and /boxing.
- Each module supplies its page layout and a way to register callbacks once on the shared app. The host should be able to open one sport while the other lacks data.
- Prefix component IDs with football- or boxing- and tables with football_ or boxing_. Keep page state scoped to the visitor and sport.
- Share display conventions for source, date, units, missing values and errors. Each module defines its own measures and score explanation.
- A module should read only its own sport tables. Changing a football filter must leave boxing results unchanged.

## Running the preview

Use Python 3.12 in a virtual environment at the repository root.

    python -m pip install -r requirements.txt
    python -m modules.boxing.data_pipeline
    python -m modules.football.data_pipeline
    python -m modules.football.shots
    python app.py

The football import creates an ignored football.db. The optional shots command creates shots.db for the latest finished gameweek. See the [football data notes](docs/FOOTBALL_SPEC.md) for provenance and limitations. The existing Render build still imports only boxing. Review provider permissions before public football deployment.

Open http://127.0.0.1:8050/ and select Boxing. The host calls `modules.boxing.app.layout()` on entry and registers `register_callbacks(app)` once. It serves the scoped boxing stylesheet separately. The sport owns its ignored SQLite snapshot at `modules/boxing/bcdi.db`. On the December 16 sample, searching Mayweather returns 94.62 points. Reset, select one division and set both bounds to 100 to clear all charts.

Render builds the boxing branch with the commands in render.yaml. Each build fetches public records and creates a new snapshot. Failed imports must fail the build. OLE_READ_ONLY=1 disables visitor refreshes on the public preview. The /healthz endpoint checks for ranked data. No local database is uploaded. A fresh deployment requires Open Boxing to be reachable.
