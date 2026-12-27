# Building the report in Power BI Desktop

About an hour from a blank file to the finished three-page report. Everything you paste comes from this repository.

## 1. Get the data ready

The `data` folder already holds `events.csv`, `alerts.csv`, `hosts.csv` and `incidents.csv`. To rebuild them from scratch you need Python 3 and the auth-log-analyzer jar.

```bash
cd data
python3 generate_logs.py
java -jar path/to/auth-log-analyzer.jar --year 2026 --out . raw/auth.log raw/windows-security.csv
python3 make_incidents.py
```

## 2. Point Power BI at the data folder

1. Open Power BI Desktop and start a blank report.
2. Home > Transform data. In the Power Query editor choose Manage parameters > New.
3. Name it `DataFolder`, type Text, and set the current value to the full path of the `data` folder **with a trailing backslash**, for example `C:\Projects\security-ops-dashboard\data\`.

## 3. Add the queries

For each file in `powerquery`, in this order, choose New source > Blank query, open Advanced editor, paste the file, and rename the query to the file name without `.pq`.

1. `fnNetworkZone`
2. `Events`
3. `Alerts`
4. `Hosts`
5. `Incidents`

Check that each preview shows typed columns with no errors, then Close & apply.

## 4. Build the model

1. Modeling > New table and paste `dax/Date.dax`. Then Table tools > Mark as date table, using `Date[Date]`.
2. In Model view create these relationships, all single direction.

| From (many) | To (one) | Column |
|---|---|---|
| Events | Date | `Events[date]` to `Date[Date]` |
| Alerts | Date | `Alerts[date]` to `Date[Date]` |
| Events | Hosts | `Events[host]` to `Hosts[host]` |
| Incidents | Alerts | `Incidents[alert_id]` to `Alerts[alert_id]` |

3. Sort `Date[Weekday]` by `Date[Weekday number]`, and `Alerts[severity]` by `Alerts[severity_rank]`.
4. Hide the helper columns `severity_rank`, `criticality_rank` and `Weekday number` from report view.

## 5. Add the measures

1. Home > Enter data, name the table `_Measures`, and load it empty.
2. Add each measure from `dax/measures.dax` with Modeling > New measure, homing them all to `_Measures`.
3. Format `Failure rate`, `Failed sign-ins change vs previous 7 days` and `Off-hours share of successful sign-ins` as percentages with one decimal place.

## 6. Apply the theme

View > Themes > Browse for themes, and pick `theme/security-ops.json`.

## 7. Build the pages

Follow [report-layout.md](report-layout.md) for the three pages and their visuals.

## 8. Check the numbers

With no slicers applied the Overview cards should read as follows. If one is off, the usual cause is a missing relationship or the wrong measure filter.

| Card | Expected |
|---|---|
| Failed sign-ins | 2,133 |
| Failure rate | 32.5% |
| Distinct attacking IPs | 379 |
| High alerts | 3 |
| Open incidents | 3 |
| Mean time to close | 13.4 h |

## 9. Save and share

* Save as `security-ops-dashboard.pbix` in the repository root.
* Export a screenshot of the Overview page to `docs/screenshot.png` and link it at the top of the README in place of the preview.
* File > Export > PDF gives a version anyone can open without Power BI.
