# Football · Scouting Room

## How much does a preference for goals change the ranking?

Football fans can choose a position, change the minutes threshold and adjust six weights. For the December 17, 2026 local Premier League snapshot, select ST and 450+ minutes. Open Erling Haaland and compare him with João Pedro. Haaland recorded 13 goals in 1,340 minutes across 15 games. That gives 0.873 goals per 90. He ranks fifth of 25 at 72.6 with equal weights. Raising Goals from 1 to 5 gives it 50% of the score and moves him to second at 83.5. With 900+ minutes the comparison shrinks to 13 and his weighted rank rises to first. The changing reference group and correlated finishing measures limit interpretation.

## Reproduction

From the repository root in Python 3.12, install the project requirements or use the notebook requirements below. For online access set `SOCCER_DATA_API_KEY` in the environment or the ignored root `.env`. The account tested required an active API subscription. Never put a key in the notebook. Keep the raw responses, database and local execution output private.

    python -m pip install -r modules/football/requirements-notebook.txt
    python -m modules.football.data_pipeline
    python -m modules.football.data_pipeline --offline
    python -m unittest modules.football.test_football
    python app.py

Open /football. The first import lists [finished fixtures](https://soccer-data.co/docs/reference/matches/list) by competition and season and downloads [player stats](https://soccer-data.co/docs/reference/matches/player-stats) once per match. The December snapshot used two fixture pages and 150 player-stat responses. [Season totals](https://soccer-data.co/docs/reference/players/stats) are a separate cross-check only. A refresh reuses cached finished matches, so later corrections require refreshing those cached responses. Offline replay uses the last locally cached fixture list. A failed build leaves the prior SQLite snapshot in place. See the [data terms](https://soccer-data.co/terms) before distributing materials.

[Football.ipynb](../modules/football/Football.ipynb) runs with the repository available on the Python path. Use the repository root or the football directory as the working directory. It replays the private cache if present and can read an existing database or import with a key. A standalone notebook upload needs the project modules available too.

## Data audit · 2026/27 through December 14

- 6,001 roster records from 150 games yielded 4,626 played appearances and 467 distinct players. The remaining 1,375 records were unused roster entries. Exact duplicates are removed and conflicting match/player keys abort the build. Eleven starts are required on each side. Five player IDs appeared for multiple clubs. Aggregate across clubs once and display the last club played for. Last 5 shows that club's results oldest first.
- The provider's broad G/D/M/F positions require an [editorial position map](../modules/football/soccer_roles.csv) for outfield players. The initial mapping carried forward project labels by club and name with manual exceptions. Refresh it for new players. Keepers are identified by G. Labels do not imply all minutes were played in that role.
- 403 players reached 90 minutes. Two full-backs lacked cross attempts, leaving 401 rankable at 90 minutes. At 450 minutes all 277 qualified across ST 25, LW 21, RW 22, CM 59, DM 27, LB 21, RB 21, CB 60 and GK 21.
- A zero-shot appearance with full coverage contributes zero xG. Missing xA in 69 appearances removes 630 minutes from xA exposure only. Count and divide using covered matches. Summed match values can differ from provider season totals. Haaland's match xG sums to 11.07 versus 11.00 in the season endpoint. All five sampled season rows lacked aerial win percentage, so ST and CB use wins per 90.
- The private soccer.db stores football_matches (match ID), football_appearances (match and player IDs), football_players (one eligible candidate per player ID) and football_meta (scope, counts and fixture retrieval time). Dash reads the last two with SQL. The notebook joins players to appearances to verify a displayed rate.

## Live axes

| Role | Six measures in weight order |
| --- | --- |
| ST | Goals, xG, shots on target %, assists, aerial wins, goals per shot % |
| LW / RW | Goals, assists, xA, successful take-ons, key passes, accurate crosses |
| CM | Pass %, key passes, xA, completed passes, tackles, interceptions |
| DM | Tackles, interceptions, duel win %, pass %, completed passes, recoveries |
| LB / RB | Tackles, interceptions, cross accuracy %, accurate crosses, assists, key passes |
| CB | Tackles, interceptions, clearances, recoveries, aerial wins, pass % |
| GK | Saves, save %, clean sheets, goals conceded (lower is better), long ball completion %, pass % |

Counts use 90 × total / covered minutes. Percentages use 100 × summed successes / summed attempts. Duels use wins plus losses. Save % approximates saves / (saves + goals conceded), so own goals can affect it. Only full matches with one keeper count for save %, clean sheets and goals conceded. Two team appearances involved keeper changes. Saves per 90 uses all appearances. Zero denominators are undefined. Small samples can exaggerate percentages.

Filter by position and minutes and drop incomplete profiles. Rank each axis with average ties. Percentile = 100 × (rank − 1) / (group size − 1), with 50 for a single player. Compute the weighted mean, round to one decimal and assign tied scores the best shared place. Zero weights across all six restore equal weights with a warning. Sort and Totals change display only. The compact radar shows only the selected player. Its tooltip retains the actual metric median. Open Player stats for the personal report. Select Compare players for an overlaid radar, paired percentile bars and a shared distribution with the same selected metric. Search can lower the threshold to 90. Reset restores 450 and ST.

### Roster and badges

Select a column heading to sort by rank, name, starts, club, Last 5, minutes or Olé! Rating. Select it again to reverse direction. Last 5 uses club points (3 per win, 1 per draw, 0 per loss) over the five displayed results. Ties resolve by descending rating then player name. Sorting preserves the original position ranks. The sort menu also includes the primary stat and fields hidden on narrow screens.

The league mark and club crests use ESPN's [league logo](https://a.espncdn.com/i/leaguelogos/soccer/500/23.png) and [team directory](https://site.api.espn.com/apis/site/v2/sports/soccer/eng.1/teams). For offline use, run `python -m modules.football.badges` once while connected. The app prefers the ignored local cache, uses CDN links for uncached badges and shows abbreviations if loading fails. Player portraits still use a placeholder. Check permissions before redistributing artwork.

### Player report

Six equal-angle sectors use the same position percentiles as the compact radar. Pink area as a share of each sector outside the hub equals the percentile divided by 100. Labels show the per-90 rate or percentage, even in Totals mode. In the December snapshot at 450+ minutes, Bart Verbruggen's 38 saves in 1,350 minutes give 2.53 per 90 (25th percentile among 21 goalkeepers). His 77.6% save rate ranks at the 85th percentile. Save volume depends on shots faced. Select a sector, number or measure dropdown to update both charts.

- The upper value is the season total or ratio of sums. Bars show the actual count or percentage in each appearance, oldest first. Hover for fixture, date and minutes. A dot marks a recorded zero and a cross marks unavailable data or zero attempts. Missed matches are omitted.
- The lower chart counts eligible players in each range of the selected rate or percentage. The red line marks the player. The median is calculated directly from eligible observations. Tied zero counts may have a nonzero percentile due to average ranks.
- Comparison uses the same role and minutes threshold. The radar and distribution share the top row on desktop, with Head-to-head across the full width below. Each bar uses the same 0–100 position percentile scale, with axis numbers hidden. The label shows the actual rate per 90 or percentage. Hover to see the percentile. For goals conceded a lower rate earns a longer bar. Percentiles use no weights. The overall score and position rank in the header retain the visitor's weights.

---

# Archived December 16 prototype

The following notes preserve the earlier FPL/ESPN exploration and tooltip design. They do not describe the current data source, scoring inputs or startup procedure.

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

## Radar tooltip

Hover over a vertex or axis label, or focus a label with Tab. The name and formula appear immediately. After five seconds the card adds the definition, player rate, median, percentile, role and eligible count. Moving to another target restarts the delay. Click, tap or press Enter for instant details. Escape dismisses the card. The radar always uses per-90 values, including in Totals mode. Chance Creation means FPL xA per 90. The [design candidates](FOOTBALL_DESIGN.md#role-specific-measures) have not replaced the current rating inputs.

## Field coverage review · December 16, 2026

- Local FPL bootstrap sample includes expected assists, cards, penalties saved and missed, and expected goals conceded. Only some are imported. Expected goals conceded is not post-shot xG. No player pass or cross totals were present.
- Local ESPN match 401878742 had 40 roster entries with shot totals and shots on target. Commentary contained only one pass event. Do not infer passing rates from commentary or extrapolate match fields to season coverage.
- [Sportmonks player statistics](https://docs.sportmonks.com/v3/definitions/types/statistics/player-statistics) lists accurate pass percentage, total crosses (98), accurate crosses (99), key passes, successful dribbles and interceptions. [Premier League access](https://www.sportmonks.com/football-api/premier-league-api/) requires a trial or paid plan. Documentation only. Verify player-season coverage, transfer splits, missing values, attempt counts and identity matches before using any rates. Check progressive passes, carries, goalkeeper PSxG and event coordinates separately.
- [API-Football](https://www.api-football.com/pricing) limits free seasons and daily requests. Current-season player coverage and cross counts remain unverified. [StatsBomb open competitions](https://raw.githubusercontent.com/statsbomb/open-data/master/data/competitions.json) list historical English Premier League seasons only. Keep any historical demo separate and follow [attribution guidance](https://github.com/hudl/open-data).
- Review [Premier League terms](https://www.premierleague.com/en/terms-and-conditions) and provider permissions before public use. No new provider has been enabled.

## Rating rules

Filter by role and minimum minutes (default 450). Exclude incomplete rows for the six [role measures](../modules/football/analysis.py). Rates are 90 times season totals divided by minutes. Use FPL definitions for assists, expected goals (xG), expected assists (xA), Threat, Creativity, points and defensive counts. CBI is combined clearances, blocks and interceptions. Clean sheets and goals conceded reflect team context. Some axes are correlated.

Rank each rate from low to high, reversing goals conceded. Average tied ranks. Percentile equals 100 × (rank − 1) / (count − 1). A singleton receives 50. The rating is the weighted mean of six percentiles rounded to one decimal. Equal rounded scores share the best tied place. Default weights are all 1. All-zero input displays a warning and equal-weight fallback. Switching positions resets weights. Totals / Per 90 affects displayed measures and primary-stat sorting only. Football and boxing are independent.

## Checks

Run `python -m unittest modules.football.test_football` for rate, tie, weight, coordinate and density checks. Verify the local UI at desktop and mobile sizes, including keyboard changes, an empty selection, Reset and switching sports. Recheck the walkthrough values after any data refresh.
