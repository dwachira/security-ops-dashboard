// Alerts. One row per finding, from auth-log-analyzer's alerts.csv.
let
    Source = Csv.Document(File.Contents(DataFolder & "alerts.csv"), [Delimiter = ",", Encoding = 65001, QuoteStyle = QuoteStyle.Csv]),
    Headers = Table.PromoteHeaders(Source, [PromoteAllScalars = true]),
    Typed = Table.TransformColumnTypes(Headers, {
        {"alert_id", type text}, {"type", type text}, {"severity", type text}, {"source_ip", type text},
        {"user", type text}, {"first_seen", type datetime}, {"last_seen", type datetime},
        {"event_count", Int64.Type}, {"distinct_users", Int64.Type}, {"description", type text}}, "en-US"),
    WithDate = Table.AddColumn(Typed, "date", each DateTime.Date([first_seen]), type date),
    WithLabel = Table.AddColumn(WithDate, "type_label", each
        if [type] = "BRUTE_FORCE" then "Brute force"
        else if [type] = "PASSWORD_SPRAY" then "Password spray"
        else if [type] = "SUCCESS_AFTER_FAILURES" then "Success after failures"
        else if [type] = "OFF_HOURS_LOGIN" then "Off-hours login"
        else [type], type text),
    WithRank = Table.AddColumn(WithLabel, "severity_rank", each
        if [severity] = "HIGH" then 1 else if [severity] = "MEDIUM" then 2 else 3, Int64.Type),
    WithMinutes = Table.AddColumn(WithRank, "duration_minutes", each Duration.TotalMinutes([last_seen] - [first_seen]), type number),
    WithZone = Table.AddColumn(WithMinutes, "network_zone", each fnNetworkZone([source_ip]), type text)
in
    WithZone
