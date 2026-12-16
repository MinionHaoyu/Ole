# Olé! visual direction

Use Airbnb as a reference for browsing and Apple Sports for compact, legible statistics. Keep the sport, comparison group and reason for a result visible together.

## Proposed screen hierarchy

1. Home shows the Olé! wordmark, short tagline and two clearly labeled entries, Football and Boxing.
2. A sport page keeps navigation, the current comparison group and a reset action in view. Put the main result above detailed statistics.
3. A detail view pairs each value with its unit, reference group and source date. Explain the score in ordinary language.

## Starting values for prototyping

Use a white canvas, near-black text (#222222), a restrained berry accent (#B42350) and pale neutral surfaces (#F6F7F8). Try 16 px body type, tabular figures, an 8 px spacing grid and 16 px card corners. Reserve accent color for the active choice or primary action.

On narrow screens, stack the controls above the chart and keep labels readable without hover. Use visible keyboard focus, text labels alongside color and a short text summary for each chart.

## State checks

| Situation | Expected response |
| --- | --- |
| Loading | Reserve chart space and identify what is loading |
| No matches | Clear the result and offer Reset filters |
| Missing metric | Show “Unavailable” and explain the gap |
| Refresh failed | Show the last successful update time if cached data exists |
| Long names or small screen | Wrap names and retain numeric units |
