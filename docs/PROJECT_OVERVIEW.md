# Olé!

*Every athlete. Every stat. Your call.*

Olé! is a two-person interactive sports data project for Programming for Data Science. Visitors choose football or boxing and explore the evidence behind athlete ratings.

## Product decisions

| Area | Owner | Responsibility |
| --- | --- | --- |
| Shared experience | Haoyu | Home page, navigation, visual system, integration |
| Football | Haoyu | Football data, analysis, scoring and visualizations |
| Boxing | Boxing contributor | Boxing data, analysis, scoring and visualizations |
| Release | Haoyu | Review pull requests, merge, verify and prepare release documentation |

The two sports share a visual language. Each sport defines what a meaningful comparison looks like and explains its own ratings.

## Proposed demonstration

A visitor picks a sport, narrows the comparison group, then inspects the statistics behind a result. A useful demonstration shows a change in a ranking and explains which observation or filter caused it. See the [football draft](FOOTBALL_SPEC.md). The boxing contributor will define the boxing journey.

## Milestones

1. Publish the planning documents and agree on module boundaries.
2. Verify one real API sample per sport. Record coverage, access limits, field meanings and permitted use before choosing metrics.
3. Build one working interaction per sport and integrate through the shared navigation.
4. Validate the results against source records. Assemble the [course deliverables](COURSE_REQUIREMENTS.md) and write the README before launch.

Data providers, scoring formulas, final screens and hosting remain open.
