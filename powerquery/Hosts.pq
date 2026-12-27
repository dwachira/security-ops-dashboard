// Hosts. One row per server, with its site, operating system, role and criticality.
let
    Source = Csv.Document(File.Contents(DataFolder & "hosts.csv"), [Delimiter = ",", Encoding = 65001, QuoteStyle = QuoteStyle.Csv]),
    Headers = Table.PromoteHeaders(Source, [PromoteAllScalars = true]),
    Typed = Table.TransformColumnTypes(Headers, {
        {"host", type text}, {"site", type text}, {"os", type text}, {"role", type text}, {"criticality", type text}}),
    WithRank = Table.AddColumn(Typed, "criticality_rank", each
        if [criticality] = "Critical" then 1 else if [criticality] = "High" then 2 else if [criticality] = "Medium" then 3 else 4, Int64.Type)
in
    WithRank
