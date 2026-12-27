// Events. One row per sign-in attempt, from auth-log-analyzer's events.csv.
let
    Source = Csv.Document(File.Contents(DataFolder & "events.csv"), [Delimiter = ",", Encoding = 65001, QuoteStyle = QuoteStyle.Csv]),
    Headers = Table.PromoteHeaders(Source, [PromoteAllScalars = true]),
    Typed = Table.TransformColumnTypes(Headers, {
        {"timestamp", type datetime}, {"host", type text}, {"source", type text}, {"user", type text},
        {"source_ip", type text}, {"outcome", type text}, {"method", type text}}, "en-US"),
    WithDate = Table.AddColumn(Typed, "date", each DateTime.Date([timestamp]), type date),
    WithHour = Table.AddColumn(WithDate, "hour", each Time.Hour([timestamp]), Int64.Type),
    WithZone = Table.AddColumn(WithHour, "network_zone", each fnNetworkZone([source_ip]), type text),
    WithBusiness = Table.AddColumn(WithZone, "is_business_hours", each [hour] >= 6 and [hour] < 20, type logical)
in
    WithBusiness
