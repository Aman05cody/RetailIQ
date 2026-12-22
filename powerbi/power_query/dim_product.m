let
    Source = Csv.Document(File.Contents(RetailIQDataFolder & "\" & "dim_product.csv"), [Delimiter=",", Columns=10, Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
    Headers = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    Expected = {"product_id", "product_category_name", "category_name", "product_name_length", "product_description_length", "product_photos_qty", "product_weight_g", "product_length_cm", "product_height_cm", "product_width_cm"},
    Checked = if Table.ColumnNames(Headers) = Expected then Headers else error "Unexpected CSV headers: dim_product",
    Blanks = Table.ReplaceValue(Checked, "", null, Replacer.ReplaceValue, Table.ColumnNames(Checked)),
    Typed = Table.TransformColumnTypes(Blanks, {{"product_id", type text}, {"product_category_name", type text}, {"category_name", type text}, {"product_name_length", Int64.Type}, {"product_description_length", Int64.Type}, {"product_photos_qty", Int64.Type}, {"product_weight_g", type number}, {"product_length_cm", type number}, {"product_height_cm", type number}, {"product_width_cm", type number}}, "en-US"),
    Result = Typed
in
    Result
