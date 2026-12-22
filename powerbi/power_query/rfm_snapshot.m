let
    Source = Csv.Document(File.Contents(RetailIQDataFolder & "\" & "rfm_snapshot.csv"), [Delimiter=",", Columns=9, Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
    Headers = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    Expected = {"customer_unique_id", "as_of_date", "recency_days", "frequency", "monetary_cents", "r_score", "f_score", "m_score", "segment"},
    Checked = if Table.ColumnNames(Headers) = Expected then Headers else error "Unexpected CSV headers: rfm_snapshot",
    Blanks = Table.ReplaceValue(Checked, "", null, Replacer.ReplaceValue, Table.ColumnNames(Checked)),
    Typed = Table.TransformColumnTypes(Blanks, {{"customer_unique_id", type text}, {"as_of_date", type date}, {"recency_days", Int64.Type}, {"frequency", Int64.Type}, {"monetary_cents", Int64.Type}, {"r_score", Int64.Type}, {"f_score", Int64.Type}, {"m_score", Int64.Type}, {"segment", type text}}, "en-US"),
    Result = Typed
in
    Result
