let
    Source = Csv.Document(File.Contents(RetailIQDataFolder & "\" & "cohort_retention.csv"), [Delimiter=",", Columns=9, Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
    Headers = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    Expected = {"first_month", "offset_month", "activity_month", "cohort_size", "complete_cohort", "observed", "comparable_activity_month", "active_customers", "retention_rate"},
    Checked = if Table.ColumnNames(Headers) = Expected then Headers else error "Unexpected CSV headers: cohort_retention",
    Blanks = Table.ReplaceValue(Checked, "", null, Replacer.ReplaceValue, Table.ColumnNames(Checked)),
    Typed = Table.TransformColumnTypes(Blanks, {{"first_month", type date}, {"offset_month", Int64.Type}, {"activity_month", type date}, {"cohort_size", Int64.Type}, {"active_customers", Int64.Type}, {"retention_rate", type number}}, "en-US"),
    Result = Table.TransformColumns(Typed, {{"complete_cohort", each if _ = null then null else if Text.Lower(Text.From(_)) = "true" then true else if Text.Lower(Text.From(_)) = "false" then false else error "Invalid boolean", type logical}, {"observed", each if _ = null then null else if Text.Lower(Text.From(_)) = "true" then true else if Text.Lower(Text.From(_)) = "false" then false else error "Invalid boolean", type logical}, {"comparable_activity_month", each if _ = null then null else if Text.Lower(Text.From(_)) = "true" then true else if Text.Lower(Text.From(_)) = "false" then false else error "Invalid boolean", type logical}})
in
    Result
