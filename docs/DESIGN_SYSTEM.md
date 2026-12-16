# Olé! · Shared visual design

Open the [interactive home preview](visual-preview.html) in a browser from a local clone. Switch between Wood and Paper, select a sport to see its logo, or expand the ranking guide. The preview includes its illustrations and runs offline. Sport selection only demonstrates the shared navigation.

Proposed baseline for parallel development. The home preview explores a printed sports almanac with miniature sports illustrations. The final surface choice is open. This guide defines appearance and handoff points only. It leaves each sport's screens, metrics, and data sources to its owner.

## What each contributor owns

| Shared application · Haoyu | Each sport · module owner |
| --- | --- |
| Page background, typography, navigation, Olé! mark, responsive content width and shared controls | Page title, brief user guidance, filters, chart grid, details and result states |
| Shared styles and Plotly defaults, including spacing, labels, focus, units and missing values | Sport-specific content, chart types, metric definitions, rules and data attribution |
| Route changes and the active sport indicator | Scoped component IDs, callbacks and any local styling |

Use the same content area for both sports. Each module starts with its own title inside that area. Render the header and backdrop once in the host. Prefix local selectors and IDs with the sport name. Avoid global body, button or chart overrides in either module. Follow [Architecture](../ARCHITECTURE.md) for integration decisions still to be agreed.

## Shared palette

These names describe proposed CSS variables for the host. Both surfaces use the same foreground, control and chart colors.

| Variable | Value | Purpose |
| --- | --- | --- |
| `--ole-paper` | #F9F5E9 | Opaque sheet, chart background, light text on burgundy |
| `--ole-ink` | #242723 | Headings, data and primary text |
| `--ole-muted` | #5E5C53 | Secondary labels and source notes |
| `--ole-rule` | #BCB7A8 | Decorative dividers and chart gridlines |
| `--ole-brand` | #99253B | Masthead, active text and primary action |
| `--ole-marker` | #F3D575 | Underline behind dark text or active navigation |
| `--ole-green` | #23604A | Secondary series and section marks |
| `--ole-focus` | #177BB2 | Focus outline on paper |

**Wood** places the sheets on a warm walnut desk. **Paper** uses a quiet #DFDBCE backdrop. Start with Wood on the home page. For dense views, keep the desk texture in the gutters and use solid paper behind data. Paper also works as a fallback when imagery is unavailable. The preview switch is for comparing finishes. Shipping a theme picker is optional.

## Layout and typography

- Home has a burgundy navigation bar, a paper title strip, two equally prominent sports cards and a short expandable guide. Keep the tagline “Every athlete. Every stat. Your call.” The O in Olé! changes with the active sport. Keep the remaining letters fixed.
- Use a condensed bold face such as Avenir Next Condensed or Arial Narrow for short section headings, with a sans-serif fallback. Use a system sans-serif at 16 px for body text and 14 px for labels. Use tabular figures for numeric comparisons. Reserve italic Georgia and the marker underline for short brand accents.
- Use an 8 px spacing rhythm with 4 px adjustments. Allow 4% outer margins and 16–24 px gaps, reducing to 12–16 px on narrow screens. The home content is capped at 1,000 px. A sport grid can expand to 1,280 px.
- Use 3 px sheet corners, a subtle downward shadow, 1 px dividers and 2 px heading rules. Keep paper grain, tape, tilted elements and 3D illustrations on decorative surfaces. Keep chart axes and data rows straight.
- Below 600 px, move navigation to a second row and stack the filter panel and charts. Keep both short home entries alongside each other while labels fit. Check at 320, 768 and 1,024 px. Allow long labels and units to wrap.

## Interaction and chart conventions

- Make each home card a single keyboard-accessible target. Use a slight lift on hover and a small press response. Support reduced motion. Use 44 px touch targets and visible high-contrast focus indicators.
- Pair active colors with an underline, text or shape. Use color plus a direct label, symbol or line style to distinguish series. Avoid red and green as the only signals of performance.
- State the comparison group and research question above the main result. Keep filters and reset easy to find. Place supporting detail below or beside the main chart. Keep sport comparisons independent.
- Give each chart a descriptive title, named axes with units, a legend, useful hover details and a short visible takeaway. Include the source, coverage and last successful refresh. Make essential values available on touch and keyboard.
- Check the [course checklist](COURSE_REQUIREMENTS.md) for project-wide chart and interaction requirements. Agree on coverage together before integration.

| Situation | Expected response |
| --- | --- |
| Loading | Reserve chart space and name what is loading |
| No matches | Clear stale charts, values and selections together. Show Reset filters |
| Missing metric | Show “Unavailable” with a reason. Preserve actual zero values |
| Refresh failure | Identify cached data and its date, or show an unavailable state |
| Filter change | Update the cohort, count, charts and affected details together |
| Sport change | Replace sport-specific controls and results. Keep the shared shell |

## Handoff check

Before merging, compare both modules at the same viewport width. Check heading sizes, gutters, focus order, source notes, chart readability and recovery from empty results. Include a normal and empty view in the pull request. Coordinate changes to shared defaults with Haoyu.
