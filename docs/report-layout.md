# Report layout

Three pages at 16:9. Every page carries the same slicers down the left edge so filters stay in sync (View > Sync slicers).

**Shared slicers.** `Date[Date]` as a between slider, `Hosts[site]` as a dropdown, and `Events[source]` as buttons (linux, windows).

## Page 1. Overview

The question it answers. *Are we under attack right now, and has anything got through?*

| Visual | Fields | Notes |
|---|---|---|
| Title text box | `[Report title]` | Use a card with no category label, large bold text |
| Six cards across the top | `[Failed sign-ins]`, `[Failure rate]`, `[Distinct attacking IPs]`, `[High alerts]`, `[Open incidents]`, `[Mean time to close (hours)]` | Colour High alerts red when above zero (Conditional formatting > Rules) |
| Combo chart | X `Date[Date]`, columns `[Failed sign-ins]`, line `[Failed sign-ins 7-day average]` | Grey columns, blue line |
| Stacked bar | Y `Alerts[type_label]`, X `[Alerts]`, legend `Alerts[severity]` | Colours High red, Medium amber, Low grey |
| Table | `Alerts[alert_id]`, `first_seen`, `type_label`, `severity`, `source_ip`, `user`, `event_count`, `description` | Filter severity to High and Medium, sort by `first_seen` descending, font colour on severity from `[Severity colour]` |

## Page 2. Threat activity

The question it answers. *Who is attacking, when, and what are they going after?*

| Visual | Fields | Notes |
|---|---|---|
| Matrix heatmap | Rows `Date[Weekday]`, columns `Events[hour]`, values `[Failed sign-ins]` | Cell elements > Background colour, white to red gradient. Turn off totals |
| Bar chart | Y `Events[source_ip]`, X `[External failed sign-ins]` | Filter pane, Top N 10 by the same measure |
| Bar chart | Y `Events[user]`, X `[Failed sign-ins]` | Top N 10. Names like root and administrator show what attackers guess |
| Bar chart | Y `Hosts[host]`, X `[Failed sign-ins]`, legend `Hosts[criticality]` | Shows which critical servers face the internet |
| Card | `[Accounts targeted]` | Small, beside the accounts chart |

## Page 3. Incident response

The question it answers. *How quickly does the team respond, and how do incidents end?*

| Visual | Fields | Notes |
|---|---|---|
| Four cards | `[Incidents]`, `[Open incidents]`, `[Mean time to acknowledge (minutes)]`, `[Mean time to close (hours)]` | |
| Stacked column | X `Incidents[week_start]`, Y `[Incidents]`, legend `Incidents[status]` | |
| Bar chart | Y `Incidents[resolution]`, X `[Incidents]` | Filter out blank resolutions |
| Table | `Incidents[incident_id]`, `alert_id`, `Alerts[type_label]`, `Alerts[severity]`, `owner`, `opened`, `closed`, `hours_to_close`, `resolution` | Data bars on `hours_to_close` |

## Drill-through

Add a hidden fourth page named **Source IP detail** with `Events[source_ip]` as its drill-through field. Show a card for the IP, a table of its events and a table of its alerts. Right-clicking any IP elsewhere in the report then opens its full history.
