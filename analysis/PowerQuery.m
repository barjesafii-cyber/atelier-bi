// Optional editable query for a CSV file. The PBIP already includes compressed snapshots.
(path as text) as table =>
let
    Source = Csv.Document(File.Contents(path),[Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
    Headers = Table.PromoteHeaders(Source,[PromoteAllScalars=true]),
    Typed = Table.TransformColumnTypes(Headers, {{"OrderID", Int64.Type}, {"DayID", Int64.Type}, {"CustomerID", Int64.Type}, {"ProductID", Int64.Type}, {"MarketID", Int64.Type}, {"ChannelID", Int64.Type}, {"Units", Int64.Type}, {"FirstOrder", Int64.Type}, {"Returned", Int64.Type}, {"Gross", Currency.Type}, {"Discount", Currency.Type}, {"Refund", Currency.Type}, {"Revenue", Currency.Type}, {"COGS", Currency.Type}, {"Shipping", Currency.Type}, {"Fees", Currency.Type}, {"Spend", Currency.Type}, {"Profit", Currency.Type}, {"Clicks", Int64.Type}, {"Impressions", Int64.Type}}, "en-US")
in Typed
