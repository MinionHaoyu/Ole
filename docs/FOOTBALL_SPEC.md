# Football · Local implementation

Haoyu owns this module. See the [design handoff](FOOTBALL_DESIGN.md) and [local startup commands](../ARCHITECTURE.md#running-the-preview). This describes the December 16, 2026 local sample. No public football deployment or redistribution rights have been verified.

## Question and walkthrough

How does the order of comparable players change with exposure and priorities? Open Football, choose ST, set 450+ minutes and search for Erling Haaland. In the observed 2026/27 snapshot he has 13 goals in 1,339 minutes, or 0.87 per 90. Among 25 eligible strikers, changing the goals weight from 1 to 5 with the other five at 1 moves him from 6th (64.2) to 3rd (78.5). This illustrates sensitivity to preferences. It does not establish a player's objective quality.

Choose Primary stat and switch Totals / Per 90 to reorder by the first displayed measure. The rank number always refers to Olé! Rating. Use Reset to recover from an empty minutes filter. Search may reduce the minimum to 90 to reveal the chosen player.

## Sources and observations

- [Fantasy Premier League bootstrap](https://fantasy.premierleague.com/api/bootstrap-static/) provides one season row per element ID, club, player code, minutes and season statistics. [Fixtures](https://fantasy.premierleague.com/api/fixtures/) supply completed scores and match BPS. [Regions](https://fantasy.premierleague.com/api/regions/) supplies the region label. Age is calculated at import. See [FPL help](https://fantasy.premierleague.com/help/faqs) for provider conventions. Last 5 is the current club's league form, oldest first. BPS is the most recent recorded Bonus Points System value, distinct from a ten-point match rating and the awarded fantasy bonus.
- The local import received 683 rows. It retained 398 non-removed players with at least 90 minutes and a known role, and 150 finished matches. It uses player-season totals once even if a player changed teams. The club label reflects the snapshot. No independent transfer reconciliation has been performed.
- Goalkeepers and forwards use GK and ST. The [editorial mapping](../modules/football/roles.csv) assigns other roles by player code. It is provisional and specific to this cohort. Review new and multi-position players on refresh. Unknown roles are excluded. Do not interpret a label as minutes actually played in that role.
- ESPN's [daily scoreboard](https://site.api.espn.com/apis/site/v2/sports/soccer/eng.1/scoreboard?dates=20261212) and [match commentary example](https://site.api.espn.com/apis/site/v2/sports/soccer/eng.1/summary?event=401878742) provided 298 located shots over 10 games on December 12–14. Counts matched summed roster shots for each match. Own goals are excluded. Location coverage is limited to this sample. The importer requests the date span of the last completed gameweek. Rescheduled games may require review.
- Match a shot by club alias and normalized player name only. Missing matches can reflect naming differences. The dropdown states player, club or league and sample count. The player option is omitted without a match. The graph uses normalized pitch coordinates, attack upwards. The grid bins events into 10 × 10 cells. Gaussian smoothing uses bandwidths of 5 across and 3 along the field, normalized to unit mass per shot. Each heat view colors its own peak. This measures shot density only. Running distance, off-ball coverage, PSxG and ten-point ratings are unavailable.
- Both imports are manual and use ignored local SQLite files. The optional shot view checks the date span against the primary snapshot. Provider access, availability, limits and permitted public use need review before release. No team logos or player photos are bundled.

## Rating rules

Filter by role and minimum minutes (default 450). Exclude incomplete rows for the six [role measures](../modules/football/analysis.py). Rates are 90 times season totals divided by minutes. Use FPL definitions for assists, expected goals (xG), expected assists (xA), Threat, Creativity, points and defensive counts. CBI is combined clearances, blocks and interceptions. Clean sheets and goals conceded reflect team context. Some axes are correlated.

Rank each rate from low to high, reversing goals conceded. Average tied ranks. Percentile equals 100 × (rank − 1) / (count − 1). A singleton receives 50. The rating is the weighted mean of six percentiles rounded to one decimal. Equal rounded scores share the best tied place. Default weights are all 1. All-zero input displays a warning and equal-weight fallback. Switching positions resets weights. Totals / Per 90 affects displayed measures and primary-stat sorting only. Football and boxing are independent.

## Checks

Run `python -m unittest modules.football.test_football` for rate, tie, weight, coordinate and density checks. Verify the local UI at desktop and mobile sizes, including keyboard changes, an empty selection, Reset and switching sports. Recheck the walkthrough values after any data refresh.
