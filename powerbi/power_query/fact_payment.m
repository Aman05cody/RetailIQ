let
    Source = Csv.Document(File.Contents(RetailIQDataFolder & "\" & "fact_payment.csv"), [Delimiter=",", Columns=9, Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
    Headers = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    Expected = {"order_id", "payment_sequential", "payment_type", "payment_installments", "payment_value_cents", "customer_id", "purchase_date_key", "order_status", "is_delivered"},
    Checked = if Table.ColumnNames(Headers) = Expected then Headers else error "Unexpected CSV headers: fact_payment",
    Blanks = Table.ReplaceValue(Checked, "", null, Replacer.ReplaceValue, Table.ColumnNames(Checked)),
    Typed = Table.TransformColumnTypes(Blanks, {{"order_id", type text}, {"payment_sequential", Int64.Type}, {"payment_type", type text}, {"payment_installments", Int64.Type}, {"payment_value_cents", Int64.Type}, {"customer_id", type text}, {"purchase_date_key", Int64.Type}, {"order_status", type text}}, "en-US"),
    Result = Table.TransformColumns(Typed, {{"is_delivered", each if _ = null then null else if Text.Lower(Text.From(_)) = "true" then true else if Text.Lower(Text.From(_)) = "false" then false else error "Invalid boolean", type logical}})
in
    Result
