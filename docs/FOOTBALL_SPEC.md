# Football · Working specification

Haoyu owns this module. The following research question and interaction are proposals pending data validation.

## Proposed question

Among players in a comparable role and season, how does the ranking change when we account for time on the pitch?

## Example interaction

Choose a competition, season and position. Adjust minimum minutes. Show the eligible player count and a ranked chart together. Select a player to inspect the numerator, minutes and comparison group. Switching between totals and rates should update labels and ordering together.

For an illustrative check, player A scores 10 goals in 1,800 minutes and player B scores 6 in 900. A leads on total goals. B leads on goals per 90 minutes, 0.60 against 0.50. A minimum of 1,000 minutes removes B. These are synthetic examples for testing.

## Data needed

- Verify player, team, competition and season identifiers. Establish whether the API returns appearances, team-season rows or season totals.
- Confirm the definitions of position, minutes and goals. For transferred players, avoid combining an aggregate season row with its team-level components.
- Calculate goals per 90 as 90 × total goals / total minutes. Exclude unknown or zero minutes from rate calculations. Preserve a recorded zero goals as zero.
- Report the number of eligible players and explain any exclusions. Avoid presenting a single attacking measure as an overall player rating.

## Open decisions

Select a provider, verify coverage, define position groups and agree on eligibility, ties and the scoring formula. Keep the football rating independent of boxing.

## Acceptance checks

Changing season removes stale player details. An empty cohort offers a reset. Equal values receive consistent treatment. Every displayed rate can be traced to its underlying totals. Switching to boxing leaves football-specific controls behind.
