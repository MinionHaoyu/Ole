# Football · The Scouting Room

**Design handoff · 2026-12-16 · Owner: Haoyu**

This records the agreed direction for `/football`. The first local implementation is available. This document preserves the design intent. See [current behavior and limitations](FOOTBALL_SPEC.md) before resuming work.

Read alongside the [football specification](FOOTBALL_SPEC.md), [shared design system](DESIGN_SYSTEM.md), [course checklist](COURSE_REQUIREMENTS.md) and [integration plan](../ARCHITECTURE.md).

## Current demonstration · December 17

The [Soccer Data specification](FOOTBALL_SPEC.md) supersedes the earlier proposals below. Keep nine separate position cohorts and show only six measures at a time. The roster has sortable headings and club crests. Player stats opens a single-player report. Each pink sector's area represents a position percentile and links to match values and the position distribution. Compare players places the distribution beside the six-axis overlay and gives paired percentile bars the full width below. Match logs, extra tabs and the spatial demo are deferred.

All six report charts use uppercase headings on a pale blue strip with a decorative chevron. The personal charts use larger, heavier axis labels. In Compare players, all three charts share light paper, fine rules and dark ink. The radar labels the percentile rings. The histogram counts players and shows the selected values and cohort median. The paired bars use a common 0–100 scale, actual per-90 rates or percentages outside the ends, hidden horizontal tick labels and subtle vertical shading. The legend keeps both names visible when the upper charts scroll away. The notebook uses the same observations and scales.

## Earlier design notes

| Topic | Decision |
| --- | --- |
| First release | Start with the Premier League. Prioritize the current or most recent completed season. Verify coverage before choosing the exact season. Add La Liga, Bundesliga and other leagues later. |
| Position picker | A deep green magnetic tactics board with a wooden frame and nine selectable roles. Use original full-body 3D miniatures with the polished detail of Airbnb-style illustrations and a little of the softness of clay toys. |
| Player portrait | Reserve the portrait area now. Use a 2D cartoon avatar in the first version. Real photos can replace it later if permitted. |
| Player exploration | Pick a position, scan players, expand a row, then open detailed charts without leaving the page. |
| Analysis | Visualization takes priority. Include a simple Olé! Rating and adjustable weights. Keep the calculation easy to explain. |
| Bonus | My XI can follow the main experience. Keep the nine-role selector independent of any eleven-player formation. |

The sections below propose specific layout, motion, copy, metrics and defaults for the first mockup. They can change after visual review and a real data audit.

## Desktop composition

Desktop viewports at least 901 px wide and 540 px high keep navigation, search, the tactics board, filters and column headings in view. The player list and its source notes share an independent scroll area. Switching roles starts at the first row. Opening a profile aligns it below the column headings where space allows. Narrow or short screens use normal page scrolling.

Keep the shared burgundy navigation and football mark. Leave walnut texture in the gutters. Place the green board beside an opaque ivory scouting sheet. Keep numbers aligned and use fine horizontal rules between rows. Start with a 36/64 split within the shared 1,280 px content width.

~~~text
  Olé!         Home       Football       Boxing
  Football
  [ Premier League v ]  [ Season v ]                       [ Search a player ]

  +----------------------------+   Strikers                         N eligible
  |            ST              |   [ Sort by v ] [ Min minutes v ] [ Reset ]
  |     LW             RW      |   [ Totals | Per 90 ]       [ Edit weights ]
  |                            |
  |------------CM--------------|   Player       Age   Club   Last 5   Last rating
  |                            |   ----------------------------------------------
  |            DM              |   Name          24   Crest   WDWLL       7.4   v
  |                            |   ----------------------------------------------
  |     LB             RB      |   Name          26   Crest   WLWDW       8.1   ^
  |            CB              |   +--------------------------------------------+
  |                            |   | Profile     | Radar      | Season stats    |
  |            GK              |   | Olé! Rating | vs median  | Detailed Stats  |
  +----------------------------+   +--------------------------------------------+
  Source · Season coverage · Last successful refresh
~~~

All example rows are fictional. Start with ST selected and keep the board visible while scrolling the list. Show the current role, eligibility count and sort criterion together. Search across positions within the chosen league and season. Selecting a result should activate its role and open the player. Explain exclusions if a minutes filter hides a match.

## Magnetic tactics board

Keep the wood-framed board flat and front-facing. Use a dark forest green surface (#235744), warm white pitch lines (#E8E5D0), a rounded wood frame and subtle contact shadows. Keep the pitch legible behind the pieces. Use ivory bases, burgundy Olé! kits and a mustard keeper kit. Give the figures varied builds, skin tones and hairstyles, slightly oversized heads, matte materials and consistent lighting. Put the role abbreviation on or just below each base.

Prepare two poses per role, 18 poses in total. Align each pair to the same base and camera. Allow extra space around the diving keeper. The following pairs are art direction for the first mockup.

| Role | Rest | Hover action |
| --- | --- | --- |
| ST · Striker | Wind up | Strike the ball |
| LW · Left winger | Right foot on ball | Cut left |
| RW · Right winger | Control with left foot | Change direction right |
| CM · Central midfielder | Look up in possession | Play a side-foot pass |
| DM · Defensive midfielder | Crouch and watch | Stretch to intercept |
| LB · Left back | Carry upfield | Cross |
| RB · Right back | Defend side-on | Slide tackle |
| CB · Centre back | Track a high ball | Jump to head clear |
| GK · Goalkeeper | Set with open hands | Dive for a save |

- **Hover or keyboard focus** lifts the base 4–6 px, scales it to about 108% and shows the full role name. Alternate the poses in discrete frames while the base moves smoothly. Only the focused piece animates.
- **Selection** gives a short press response, then holds the action pose with a yellow base, burgundy ring and visible selected label. Hovering alone leaves the results unchanged.
- **Touch and reduced motion** support direct selection and a static selected pose. Keep targets at least 44 px wide and high. On narrow screens place a compact board above the list and allow it to collapse to the selected role.

The board groups roles. It does not specify an eleven-player formation. Mapping attacking midfielders to CM is a proposal. Validate winger, full-back, multi-role and side assignments against source records before adopting a mapping.

## Scouting sheet

### Collapsed row

Show the English player name, age, club crest and name, five recent club league results, latest match rating and an expansion chevron. Use a light paper tint and subtle lift on hover or focus. Keep the entire row easy to activate.

- Read the last five completed league matches from oldest to newest. Use small rounded vertical bars with green W, amber D and red L. Reserve gray dashes for unavailable results.
- Show opponent, date, score and player minutes on hover, focus or tap. Where participation is known, mark a missed match with a hollow dot and “Did not play”. A club win does not imply a player appearance.
- Proposed rating label **Last appearance** uses the provider's score from the player's latest league appearance, with its date and scale. If that appearance was unrated, show a dash. Keep it distinct from the season-long Olé! Rating. Confirm this convention before finalizing the column heading.
- If sorting by Olé! Rating or another hidden measure, display that value beside the player's name so the ordering is visible. Keep the latest match score separately labeled.

### Expanded row

Expand in place. Start with one open profile at a time. Use the existing row as its header and preserve the scroll position on collapse.

| Left · 28% | Center · 34% | Right · 38% |
| --- | --- | --- |
| Fixed 2D avatar slot, full name, age, nationality, club and crest, role, preferred foot if known, club form and Olé! Rating | Six-axis role radar with a dashed cohort median | Seven or eight season measures with units and a **Detailed Statistics** button at bottom right |

Keep identity details compact on one line where space permits. Let long names wrap. Stack the sections on small screens. Keep portrait dimensions stable when artwork changes.

### Role-specific measures

The next design replaces winger defending with chance creation, CM goal threat with pass completion and full-back progression with cross accuracy. The field choices below are proposals pending coverage checks. See [current implementation](FOOTBALL_SPEC.md) for the live axes. Each count uses a per-90 rate unless another denominator is shown. Keep left and right cohorts separate.

| Role | Six proposed radar measures |
| --- | --- |
| ST | Non-penalty goals, non-penalty goals minus npxG, npxG, aerial win %, xA, successful lay-offs |
| LW / RW | Non-penalty goals, successful take-ons, progressive passes, accurate crosses, progressive carries, xA |
| CM | Completed passes, xA, progressive passes, dispossessions per 100 touches (lower is better), tackles plus interceptions, pass completion % |
| DM | Tackles won, interceptions, recoveries, ground duel win %, pass completion %, progressive passes |
| LB / RB | Tackles won, dribblers tackled %, interceptions, accurate crosses, xA, cross accuracy % |
| CB | Aerial win %, tackles won, interceptions, shots blocked, clearances, progressive passes |
| GK | Goals prevented, save %, crosses stopped %, defensive actions outside the box, short pass completion %, long pass completion % |

Use xA for chance creation and progressive passes for forward distribution on the wings. Review overlap between accurate cross volume and accuracy before assigning weights. Calculate percentages from summed successes and attempts over the same scope. Show attempts and flag small samples. A zero denominator is unavailable. Verify provider definitions and minimum attempts before scoring.

For GK, calculate save percentage from compatible totals across matches. Check the provider's treatment of own goals and penalties. Goals prevented requires compatible post-shot expected goals faced (PSxG or xGOT) and goals conceded. Divide the difference by minutes and multiply by 90 for the rate. Leave unsupported measures out of the initial set and disclose any gap. Never infer distance from touches.

## Radar and Olé! Rating

Use a burgundy outline and translucent fill for the player, with a labeled dashed ring at the 50th percentile. Hovering a vertex or axis label first shows only the metric name and formula. After five continuous seconds on that target, add the definition, observed value, unit, cohort median, percentile and sample size. Leaving cancels the timer. Keyboard focus follows the same timing. Tap, click or press Enter for immediate details. Escape dismisses the card. Show the direction for lower-is-better measures. State league, season, role and minimum minutes above the comparison. Document any pooling of roles.

**Proposed first model** — choose one auditable measure per supported axis, orient each so a higher percentile means stronger performance, then average the percentiles with equal default weights. For custom weights, divide the sum of weighted percentiles by the sum of weights. Show the result on a 0–100 scale. Label it as a relative score within the cohort.

- Open **Edit weights** to adjust nonnegative sliders for the active role. Show effective percentages, recompute scores and ordering, retain the selected player and show their rank change. Keep raw radar values unchanged when only weights change.
- Offer **Reset weights** and prevent an all-zero selection. Keep custom values local to this visitor and role. Explain the calculation in plain language.
- Confirm missing-data rules, ties, sample thresholds and correlated measures before publishing a score. Avoid silently treating missing values as zero or comparing players scored on different criteria.
- Totals / Per 90 changes eligible count measures and their sort order. Keep percentages, minutes and the rating model on their documented scales. Show the underlying numerator and minutes.

## Detailed Statistics

Open a dialog around 85–90% of the viewport width over a dimmed page. Keep the player, club, role, rating and close control visible. Start with a two-column chart grid and stack it on narrow screens. Support keyboard navigation, Escape, focus return and restoration of the same filters, row and scroll position.

Proposed field inventory. Show only verified fields and identify the selected match range. Keep the six radar inputs available alongside the supporting fields below. Detail-only measures do not affect the rating.

- **Overview** includes appearances, starts, minutes, role percentile comparisons and trends.
- **Match Log** includes date, opponent, home or away, result, participation, minutes, available match-level role measures and BPS when recorded. Mark missed games separately.

| Role | Detail tabs and candidate fields |
| --- | --- |
| ST | Shooting — goals, penalties scored and taken, shots, shots on target, accuracy, conversion, xG, npxG per non-penalty shot. Link-up — box touches, assists, key passes, lay-offs, aerial attempts and wins. |
| LW / RW | Shooting — goals, shots, shots on target, npxG. Carrying — take-ons attempted and won, success %, progressive carries, carries into the box. Creation — assists, xA, key passes, progressive passes, passes into the box, attempted and accurate crosses, cross accuracy. |
| CM | Passing — attempts, completions, completion %, progressive passes, final-third passes, long pass accuracy. Creation — key passes, assists, xA. Retention and defending — touches, dispossessions, miscontrols, recoveries, tackles, interceptions. |
| DM | Ball winning — tackles won, interceptions, recoveries, ground and aerial duel attempts and wins, fouls. Distribution — attempts, completions, progressive passes, final-third passes, long pass accuracy, dispossessions. |
| LB / RB | Defending — tackles won, dribblers faced and stopped, interceptions, recoveries, blocked crosses. Delivery — crosses attempted and completed, accuracy, key passes, assists, xA, passes into the box, progressive carries. |
| CB | Defending — ground and aerial duel attempts and wins, tackles won, interceptions, shots blocked, clearances, errors leading to shots. Distribution — passes attempted and completed, progressive passes, long passes attempted and completed. |
| GK | Shot stopping — shots on target faced, saves, save %, goals conceded, PSxG, goals prevented, clean sheets. Area control — crosses faced and stopped, defensive actions outside the box. Distribution — short and long pass attempts, completions and completion rates. |

| Question | Proposed interactive chart |
| --- | --- |
| Where does the player act? | Pitch heatmap with event-type and match filters |
| How has form changed? | Match ratings, five-appearance rolling mean and season reference line. Leave gaps for missed matches. |
| How does the player compare? | Horizontal bars against same-role medians, with separate labeled scales for different units |
| Where do shots come from? | Pitch scatter with xG encoded by area and outcome by shape and color. Show shots faced for keepers. |
| Who scores above expectation? | Goals/90 against xG/90 with an equality line, peers and a highlighted selected player |

### Presentation highlight · Raw Events → Density Grid → Heatmap

Use the same player, matches and event selection across all three views. Show the number of observations and attacking direction.

1. **Raw Events** plots recorded event locations. Check coordinate bounds, pitch dimensions and direction conventions before aligning attacks. Avoid flipping data already normalized by the source.
2. **Density Grid** divides the pitch into cells and counts valid locations. Verify that the grid total matches the number of plotted events.
3. **Heatmap** displays a smoothed density surface over pitch markings. Document grid size, smoothing, normalization and legend units. Keep scales consistent for comparisons.

Event locations support an **Activity Map** or a specifically labeled touch, pass or defensive event map. A running heatmap needs suitable tracking coverage, including off-ball movement. Running distance needs tracking or a verified provider metric. If coordinates are unavailable, keep the recent Premier League scope and feature another verified chart. Discuss any historical demonstration dataset separately.

## Bonus · My XI

A future **Add to My XI** action could pin player names to a separate formation view. Decide on formation, duplicate selections and role eligibility later. The core scouting journey must work without squad building.

## Archived next steps

1. Review the local preview with Haoyu, especially the toy silhouettes, expanded row, weight editor and ESPN shot chart. The first version uses club initials on original shields and a shared cartoon portrait.
2. Verify source permissions and refresh conventions before publication. Review manual role labels against observed formations, including transfers and new players. Investigate stable identifiers for cross-provider joins.
3. Extend the shot history with validated coverage. Keep the scope of a shot map separate from any future tracking or touch heatmap. Defer additional leagues and My XI until the core experience is reviewed.
