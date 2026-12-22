let
    Source = Csv.Document(File.Contents(RetailIQDataFolder & "\" & "dim_seller.csv"), [Delimiter=",", Columns=4, Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
    Headers = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    Expected = {"seller_id", "seller_zip_code_prefix", "seller_city", "seller_state"},
    Checked = if Table.ColumnNames(Headers) = Expected then Headers else error "Unexpected CSV headers: dim_seller",
    Blanks = Table.ReplaceValue(Checked, "", null, Replacer.ReplaceValue, Table.ColumnNames(Checked)),
    Typed = Table.TransformColumnTypes(Blanks, {{"seller_id", type text}, {"seller_zip_code_prefix", type text}, {"seller_city", type text}, {"seller_state", type text}}, "en-US"),
    Result = Typed
in
    Result
