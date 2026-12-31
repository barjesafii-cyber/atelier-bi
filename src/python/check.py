from generate_paths import root, D, A
import csv, sqlite3

with sqlite3.connect(":memory:") as con:
    for f in D.glob("*.csv"):
        with f.open(encoding="utf8") as stream:
            it = csv.reader(stream)
            cols = next(it)
            first = next(it)

            def typ(x):
                try:
                    float(x)
                    return "real" if "." in x else "integer"
                except:
                    return "text"

            con.execute(
                "create table "
                + f.stem
                + " ("
                + ",".join('"' + k + '" ' + typ(v) for k, v in zip(cols, first))
                + ")"
            )
            con.executemany(
                "insert into "
                + f.stem
                + " values ("
                + ",".join("?" for _ in cols)
                + ")",
                [first, *it],
            )
    con.executescript((root / "src/sql/queries.sql").read_text(encoding="utf8"))
    get = lambda s: con.execute(s).fetchall()
    assert get(
        "select count(*),count(distinct OrderID),count(distinct CustomerID),count(distinct ProductID),count(distinct Month),count(distinct Market),count(distinct Channel),sum(FirstOrder) from Detail"
    )[0] == (50000, 50000, 15000, 120, 24, 6, 5, 15000)
    assert (
        max(
            get(
                "select max(abs(Gross-Discount-Refund-Revenue)),max(abs(Revenue-COGS-Shipping-Fees-Spend-Profit)) from Orders"
            )[0]
        )
        < 0.001
    )
    assert not get(
        "select customerid from Orders group by customerid having sum(FirstOrder)!=1"
    )
    assert not get(
        "select orderid from Orders where abs(Revenue-COGS-Shipping-Fees-Spend-Profit)>.001 or Clicks>Impressions or Revenue<0"
    )
    assert not get(
        "select CustomerID from Orders join Customers using(CustomerID) group by CustomerID having abs(sum(Profit)-ObservedValue)>.01 or count(*)<>Frequency or abs(sum(Revenue)-Monetary)>.01"
    )
    for view in [
        "Growth",
        "Acquisition",
        "ProductMix",
        "Geography",
        "CustomerValue",
        "Retention",
    ]:
        a = con.execute("select * from " + view)
        with (A / (view + ".csv")).open("w", newline="") as f:
            w = csv.writer(f)
            w.writerow([x[0] for x in a.description])
            w.writerows(a)
    for sql in [
        "select Year,count(*),round(sum(Revenue)),round(sum(Profit)),round(sum(Profit)*100/sum(Revenue),2) from Detail group by Year",
        "select * from Acquisition",
        "select * from Geography",
        "select Category,round(sum(Profit)),round(avg(Returned)*100,2) from Detail group by Category",
        "select * from CustomerValue",
        "select round(sum(Revenue)),round(sum(Profit)),round(sum(Spend)) from Detail",
    ]:
        print(get(sql))
