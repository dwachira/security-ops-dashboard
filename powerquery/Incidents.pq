// Incidents. One row per incident raised from a HIGH or MEDIUM alert.
let
    Source = Csv.Document(File.Contents(DataFolder & "incidents.csv"), [Delimiter = ",", Encoding = 65001, QuoteStyle = QuoteStyle.Csv]),
    Headers = Table.PromoteHeaders(Source, [PromoteAllScalars = true]),
    Blanks = Table.ReplaceValue(Headers, "", null, Replacer.ReplaceValue, {"closed", "resolution"}),
    Typed = Table.TransformColumnTypes(Blanks, {
        {"incident_id", type text}, {"alert_id", type text}, {"opened", type datetime}, {"closed", type datetime},
        {"status", type text}, {"owner", type text}, {"resolution", type text}}, "en-US"),
    WithHours = Table.AddColumn(Typed, "hours_to_close", each
        if [closed] = null then null else Duration.TotalHours([closed] - [opened]), type nullable number),
    WithWeek = Table.AddColumn(WithHours, "week_start", each Date.StartOfWeek(DateTime.Date([opened]), Day.Monday), type date)
in
    WithWeek
