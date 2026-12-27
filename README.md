# security-ops-dashboard

A Power BI report for a small security operations team. It turns raw Linux and Windows sign-in logs into a three-page view of attack activity, alerts and incident response, so a manager can see in one glance whether the organisation is under attack and whether anything got through.

![Design preview of the Overview page](docs/preview.png)

*Design preview drawn from the sample data with Python. Build the real report from the steps in [docs/BUILD.md](docs/BUILD.md).*

## What it shows

* **Overview.** Failed sign-ins, failure rate, attacking addresses, high alerts, open incidents and mean time to close, with the daily trend and the latest serious alerts.
* **Threat activity.** A weekday by hour heatmap of failed sign-ins, the top attacking addresses, the accounts attackers guess most, and which servers take the most fire.
* **Incident response.** Incidents per week, time to acknowledge and close, and how incidents were resolved.

## How the data flows

```text
Linux auth.log  ┐
                ├─ auth-log-analyzer ─> events.csv, alerts.csv ┐
Windows 4624/   ┘                                              ├─ Power Query ─> model ─> report
4625 CSV export                          hosts.csv, incidents.csv ┘
```

The detection itself happens in the companion Java tool, `auth-log-analyzer`. This report reads its CSV output, so pointing it at real logs needs no change to the report.

## Data model

```mermaid
erDiagram
    Date ||--o{ Events : date
    Date ||--o{ Alerts : date
    Hosts ||--o{ Events : host
    Alerts ||--o| Incidents : alert_id
```

| Table | Grain | Source |
|---|---|---|
| Events | one sign-in attempt | `data/events.csv` |
| Alerts | one finding from the analyzer | `data/alerts.csv` |
| Incidents | one incident raised from a high or medium alert | `data/incidents.csv` |
| Hosts | one server, with site, role and criticality | `data/hosts.csv` |
| Date | one day, built in DAX | `dax/Date.dax` |

Power Query adds a network zone to every address (internal, external or unknown), a business-hours flag, readable alert type labels and time to close.

## Key measures

| Measure | What it tells you |
|---|---|
| Failed sign-ins and Failure rate | How much hostile or mistaken traffic is hitting sign-in |
| Failed sign-ins 7-day average | The trend with the daily noise smoothed out |
| Failed sign-ins change vs previous 7 days | Whether this week is worse than last |
| Distinct attacking IPs | How many outside addresses are trying |
| High alerts | Sign-ins that succeeded after repeated failures, the ones to act on |
| Mean time to acknowledge and Mean time to close | How fast the team responds |
| Off-hours share of successful sign-ins | How much access happens outside the working day |

All measures are in [dax/measures.dax](dax/measures.dax).

## Repository layout

```text
data/          sample data and the scripts that make it
powerquery/    one .pq file per query, paste into Advanced editor
dax/           the Date table and every measure
theme/         report colours, importable from View > Themes
docs/          build guide, page layout and the preview image
```

## Sample data

Twelve weeks of synthetic activity, 5 October to 27 December 2026, across nine invented servers at three sites. It includes ordinary staff sign-ins, constant background scanning of the public web servers, regular brute force bursts, a handful of password sprays and three planted break-ins for the report to surface. Names are invented and every public address comes from the documentation ranges 192.0.2.0/24, 198.51.100.0/24 and 203.0.113.0/24.

## License

MIT
