let
    Source = Csv.Document(File.Contents(RetailIQDataFolder & "\" & "fact_item.csv"), [Delimiter=",", Columns=11, Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
    Headers = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    Expected = {"order_id", "order_item_id", "product_id", "seller_id", "shipping_limit_date", "price_cents", "freight_value_cents", "customer_id", "purchase_date_key", "order_status", "is_delivered"},
    Checked = if Table.ColumnNames(Headers) = Expected then Headers else error "Unexpected CSV headers: fact_item",
    Blanks = Table.ReplaceValue(Checked, "", null, Replacer.ReplaceValue, Table.ColumnNames(Checked)),
    Typed = Table.TransformColumnTypes(Blanks, {{"order_id", type text}, {"order_item_id", Int64.Type}, {"product_id", type text}, {"seller_id", type text}, {"shipping_limit_date", type datetime}, {"price_cents", Int64.Type}, {"freight_value_cents", Int64.Type}, {"customer_id", type text}, {"purchase_date_key", Int64.Type}, {"order_status", type text}}, "en-US"),
    Result = Table.TransformColumns(Typed, {{"is_delivered", each if _ = null then null else if Text.Lower(Text.From(_)) = "true" then true else if Text.Lower(Text.From(_)) = "false" then false else error "Invalid boolean", type logical}})
in
    Result
