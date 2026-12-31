from pathlib import Path
import csv, collections
from decimal import Decimal

root = Path(__file__).resolve().parents[2] / "data"


def rows(name):
    with (root / (name + ".csv")).open(encoding="utf-8-sig") as f:
        yield from csv.DictReader(f)


years = {r["DayID"]: r["Year"] for r in rows("Calendar")}
totals = collections.defaultdict(collections.Counter)
for r in rows("Orders"):
    t = totals[years[r["DayID"]]]
    t["orders"] += 1
    for k in ("Revenue", "COGS", "Shipping", "Fees", "Spend", "Profit"):
        t[k] += Decimal(r[k])
for year, t in sorted(totals.items()):
    assert (
        t["Revenue"] - sum(t[k] for k in ("COGS", "Shipping", "Fees", "Spend"))
        == t["Profit"]
    )
    print(year, t["orders"], t["Revenue"], t["Profit"])
    for k in ("COGS", "Shipping", "Fees", "Spend", "Profit"):
        print(k, format(t[k] / t["Revenue"], ".3%"))
assert sum(t["orders"] for t in totals.values()) == 50000
