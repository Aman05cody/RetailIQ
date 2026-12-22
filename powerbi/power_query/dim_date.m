let
    Source = Csv.Document(File.Contents(RetailIQDataFolder & "\" & "dim_date.csv"), [Delimiter=",", Columns=11, Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
    Headers = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    Expected = {"date_key", "calendar_date", "year", "quarter", "month", "month_start", "year_month", "is_complete_purchase_month", "is_comparable_month", "year_month_sort", "month_label"},
    Checked = if Table.ColumnNames(Headers) = Expected then Headers else error "Unexpected CSV headers: dim_date",
    Blanks = Table.ReplaceValue(Checked, "", null, Replacer.ReplaceValue, Table.ColumnNames(Checked)),
    Typed = Table.TransformColumnTypes(Blanks, {{"date_key", Int64.Type}, {"calendar_date", type date}, {"year", Int64.Type}, {"quarter", Int64.Type}, {"month", Int64.Type}, {"month_start", type date}, {"year_month", type text}, {"year_month_sort", Int64.Type}, {"month_label", type text}}, "en-US"),
    Result = Table.TransformColumns(Typed, {{"is_complete_purchase_month", each if _ = null then null else if Text.Lower(Text.From(_)) = "true" then true else if Text.Lower(Text.From(_)) = "false" then false else error "Invalid boolean", type logical}, {"is_comparable_month", each if _ = null then null else if Text.Lower(Text.From(_)) = "true" then true else if Text.Lower(Text.From(_)) = "false" then false else error "Invalid boolean", type logical}})
in
    Result
