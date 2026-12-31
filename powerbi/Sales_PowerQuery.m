let
    Source = Csv.Document(File.Contents("C:\REPLACE_WITH_YOUR_FOLDER\sales_raw.csv"), [Delimiter=",", Columns=9, Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
    Headers = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),
    CleanText = Table.TransformColumns(Headers, {
        {"OrderID", each if _ = null then null else Text.Trim(_), type text},
        {"Region", each if _ = null then null else Text.Proper(Text.Trim(_)), type text},
        {"Category", each if _ = null then null else Text.Proper(Text.Trim(_)), type text},
        {"Product", each if _ = null then null else Text.Trim(_), type text}
    }),
    Typed = Table.TransformColumnTypes(CleanText, {{"OrderDate", type date}, {"Quantity", Int64.Type}, {"UnitPrice", Currency.Type}, {"UnitCost", Currency.Type}, {"Discount", type number}}, "en-US"),
    NoErrors = Table.RemoveRowsWithErrors(Typed),
    ValidOrders = Table.SelectRows(NoErrors, each [OrderID] <> null and [OrderID] <> "" and [OrderDate] <> null and [Quantity] <> null and [Quantity] > 0 and [UnitPrice] <> null and [UnitPrice] > 0 and [UnitCost] <> null and [UnitCost] >= 0 and [Discount] <> null and [Discount] >= 0 and [Discount] <= 1 and List.Contains({"North","South","East","West","Central"}, [Region]) and List.Contains({"Electronics Accessories","Fashion Accessories","Home & Kitchen","Office Supplies","Personal Care"}, [Category]) and [Product] <> null and [Product] <> ""),
    UniqueOrders = Table.Distinct(ValidOrders, {"OrderID"}),
    Month = Table.AddColumn(UniqueOrders, "Month", each Date.ToText([OrderDate], "yyyy-MM", "en-US"), type text),
    Revenue = Table.AddColumn(Month, "Revenue", each Number.Round(Value.Multiply(Value.Multiply([Quantity], [UnitPrice], Precision.Decimal), Value.Subtract(1, [Discount], Precision.Decimal), Precision.Decimal), 2, RoundingMode.AwayFromZero), Currency.Type),
    Cost = Table.AddColumn(Revenue, "Cost", each Number.Round(Value.Multiply([Quantity], [UnitCost], Precision.Decimal), 2, RoundingMode.AwayFromZero), Currency.Type),
    Profit = Table.AddColumn(Cost, "Profit", each Value.Subtract([Revenue], [Cost], Precision.Decimal), Currency.Type),
    Sorted = Table.Sort(Profit, {{"OrderID", Order.Ascending}})
in
    Sorted
