let
    Source = Csv.Document(File.Contents(RetailIQDataFolder & "\" & "fact_review.csv"), [Delimiter=",", Columns=10, Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
    Headers = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    Expected = {"review_row_id", "review_id", "order_id", "review_score", "review_creation_date", "review_answer_timestamp", "customer_id", "purchase_date_key", "order_status", "is_delivered"},
    Checked = if Table.ColumnNames(Headers) = Expected then Headers else error "Unexpected CSV headers: fact_review",
    Blanks = Table.ReplaceValue(Checked, "", null, Replacer.ReplaceValue, Table.ColumnNames(Checked)),
    Typed = Table.TransformColumnTypes(Blanks, {{"review_row_id", Int64.Type}, {"review_id", type text}, {"order_id", type text}, {"review_score", Int64.Type}, {"review_creation_date", type datetime}, {"review_answer_timestamp", type datetime}, {"customer_id", type text}, {"purchase_date_key", Int64.Type}, {"order_status", type text}}, "en-US"),
    Result = Table.TransformColumns(Typed, {{"is_delivered", each if _ = null then null else if Text.Lower(Text.From(_)) = "true" then true else if Text.Lower(Text.From(_)) = "false" then false else error "Invalid boolean", type logical}})
in
    Result
