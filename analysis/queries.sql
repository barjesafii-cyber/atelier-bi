-- SQLite. One row represents one single-SKU order. USD.
CREATE VIEW Detail AS
 SELECT o.*,d.Year,d.Month,d.MonthNo,p.Category,p.Product,m.Market,h.Channel,c.Segment
 FROM Orders o JOIN Calendar d USING(DayID) JOIN Products p USING(ProductID)
 JOIN Markets m USING(MarketID) JOIN Channels h USING(ChannelID) JOIN Customers c USING(CustomerID);
CREATE VIEW Monthly AS
 SELECT Month, count(*) Orders, round(sum(Revenue),2) RevenueUSD, round(sum(Profit),2) ContributionUSD,
 round(sum(Profit)*100/nullif(sum(Revenue),0),2) MarginPct,round(sum(Revenue)/count(*),2) AOV,
 round(avg(Returned)*100,2) ReturnPct FROM Detail GROUP BY Month;
CREATE VIEW Growth AS
 SELECT *,round(100.0*(RevenueUSD/lag(RevenueUSD,12) over(order by Month)-1),2) YoYPct FROM Monthly;
CREATE VIEW Acquisition AS
 SELECT Channel,round(sum(Spend),2) Spend,round(sum(Revenue)/sum(Spend),2) ROAS,
 round(sum(Spend)/sum(FirstOrder),2) BlendedCAC,round(100.0*sum(Clicks)/sum(Impressions),2) CTRpct,
 round(count(*)*100.0/sum(Clicks),2) ConversionPct,round(sum(Profit),2) ContributionUSD FROM Detail GROUP BY Channel;
CREATE VIEW ProductMix AS
 SELECT Category,Product, sum(Units) Units, round(avg(Returned)*100,2) ReturnPct,round(sum(Revenue),2) RevenueUSD,
 round(sum(Profit),2) ContributionUSD, rank() over(partition by Category order by sum(Profit) desc) CategoryRank
 FROM Detail GROUP BY Category,Product;
CREATE VIEW Geography AS
 SELECT Market,count(*) Orders,round(sum(Revenue),2) RevenueUSD, round(sum(Profit),2) ContributionUSD,
 round(sum(Profit)*100/sum(Revenue),2) MarginPct FROM Detail GROUP BY Market ORDER BY RevenueUSD DESC;
CREATE VIEW CustomerValue AS
 SELECT Segment,count(*) Customers,round(avg(Frequency),2) Frequency,round(avg(Monetary),2) RevenuePerCustomer,
 round(avg(ObservedValue),2) ContributionPerCustomer FROM Customers GROUP BY Segment;
CREATE VIEW Retention AS
 WITH Activity AS (SELECT DISTINCT CustomerID,Cohort,MonthNo FROM Orders JOIN Customers USING(CustomerID) JOIN Calendar USING(DayID)),
 Sizes AS (SELECT Cohort,count(*) n FROM Customers GROUP BY Cohort)
 SELECT Cohort,MonthNo-(cast(substr(Cohort,1,4) AS integer)-2024)*12-cast(substr(Cohort,6,2) AS integer)+1 AgeMonths,
 count(*) ActiveCustomers,round(count(*)*100.0/n,2) RetentionPct FROM Activity JOIN Sizes USING(Cohort) GROUP BY Cohort,MonthNo ORDER BY Cohort,MonthNo;
