# Football module

Haoyu owns this directory. Read the [football draft](../../docs/FOOTBALL_SPEC.md) and [integration plan](../../ARCHITECTURE.md).

- Keep football ingestion, transformations, metrics, scoring, page layout and callbacks here when implementation starts.
- Verify the observation level before aggregating. Check transfers, missing minutes, duplicate rows and empty cohorts.
- Document metric units, comparison groups and score changes in the football specification.
- Leave boxing logic independent. Coordinate shared navigation and styling through the main application.
