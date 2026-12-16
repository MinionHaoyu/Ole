# Proposed architecture

One Dash application hosts two independently developed sport modules. The following describes the intended implementation. No runtime is included in the planning milestone.

## Data flow

| Stage | Responsibility | Verification |
| --- | --- | --- |
| API | Each sport fetches its own records and records query scope and retrieval time | Check response status, pagination and sample coverage |
| Pandas | Parse types, normalize units and identify duplicates at the documented observation level | Reconcile input, rejected and output counts |
| SQLite | Store cleaned records with stable keys and source metadata | Repeat an import and check that counts stay stable |
| Sport analysis | Query the selected cohort, apply eligibility rules and compute ratings | Reproduce a sample result by hand |
| Dash and Plotly | Connect filters to the selected sport's visualizations | Verify chart, summary and sample size change together |

Keep data refresh separate from interactive filtering. A failed refresh should preserve the last valid dataset and expose its date. If no dataset exists, display an unavailable state.

## Integration proposal

- Haoyu owns the Dash instance, routing, database connection settings, shared styles and navigation. Suggested routes are /, /football and /boxing.
- Each module supplies its page layout and a way to register callbacks once on the shared app. The host should be able to open one sport while the other lacks data.
- Prefix component IDs with football- or boxing- and tables with football_ or boxing_. Keep page state scoped to the visitor and sport.
- Share display conventions for source, date, units, missing values and errors. Each module defines its own measures and score explanation.
- A module should read only its own sport tables. Changing a football filter must leave boxing results unchanged.

Before integration, agree on route names, registration signatures, database location and dependencies. Record changes here and test both routes after merging.
