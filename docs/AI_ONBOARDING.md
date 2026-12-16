# Starting an Olé! work session

Read the [repository guide](../AGENTS.md), [overview](PROJECT_OVERVIEW.md) and [architecture](../ARCHITECTURE.md). Check the current branch and local edits before changing files. Preserve work already in progress.

| Task | Start here | First useful check |
| --- | --- | --- |
| Shared experience | [Design](DESIGN_SYSTEM.md) | Can a visitor identify the sport and recover from empty results? |
| Football | [Module guide](../modules/football/AGENTS.md), [design handoff](FOOTBALL_DESIGN.md) and [specification](FOOTBALL_SPEC.md) | Resume at [Next steps](FOOTBALL_DESIGN.md#next-steps). Check recent Premier League coverage before choosing metrics. |
| Boxing | [Module guide](../modules/boxing/AGENTS.md) | Which measures has the boxing contributor chosen? |
| Submission | [Course checklist](COURSE_REQUIREMENTS.md) | Can another person reproduce the displayed result? |

## Next research task

For each sport, review one candidate API response. Record the observation unit, stable identifiers, time coverage, missing fields, rate limits and reuse conditions. Separate observed fields from derived measures. Never put access tokens in examples.

When handing work back, name the changed files, evidence checked and unresolved decisions. If the requested scope is documentation only, leave application files and dependencies untouched.
