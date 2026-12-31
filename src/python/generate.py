"""Rebuild deterministic order-level demo data. Python 3.11+, standard library."""

import csv, random, datetime as dt, itertools
from pathlib import Path

root = Path(__file__).resolve().parents[2]
D = root / "data"
A = root / "analysis"
for f in (D, A):
    f.mkdir(exist_ok=True)
rng = random.Random(71629)


def write(name, cols, rows, path=D):
    with (path / (name + ".csv")).open("w", newline="", encoding="utf8") as f:
        w = csv.writer(f)
        w.writerow(cols.split())
        w.writerows(rows)


markets = ["Morocco", "France", "Germany", "United Kingdom", "United States", "Canada"]
channels = ["Paid search", "Paid social", "Affiliate", "Display", "Shopping"]
cats = ["Lighting", "Rugs", "Wall art", "Tableware", "Cushions", "Vases"]
write(
    "Markets",
    "MarketID Market Region",
    [
        [
            i,
            m,
            ["Africa", "Europe", "Europe", "Europe", "North America", "North America"][
                i
            ],
        ]
        for i, m in enumerate(markets)
    ],
)
write("Channels", "ChannelID Channel", enumerate(channels))
products = []
for i in range(120):
    k = i // 20
    products.append(
        [
            i,
            cats[k],
            ["Lamp", "Rug", "Canvas", "Dinner set", "Cushion", "Vase"][k]
            + " "
            + ["Lune", "Mira", "Sol", "Dune", "Alba"][i % 5]
            + " "
            + str(i % 20 // 5 + 1),
            round([98, 159, 73, 62, 31, 46][k] * rng.uniform(0.67, 1.65), 2),
        ]
    )
write("Products", "ProductID Category Product ListUSD", products)
dates = [dt.date(2024, 1, 1) + dt.timedelta(days=i) for i in range(731)]
month = lambda d: (d.year - 2024) * 12 + d.month - 1
write(
    "Calendar",
    "DayID Date Year Month Quarter MonthNo",
    [
        [
            i,
            d,
            d.year,
            d.strftime("%Y-%m"),
            str(d.year) + " Q" + str((d.month - 1) // 3 + 1),
            month(d),
        ]
        for i, d in enumerate(dates)
    ],
)
# Acquisition and subsequent purchases are generated separately to preserve cohorts.
events = []
homes = []
pool = []
for i in range(15000):
    day = rng.choices(range(731), weights=None)[0]
    m = rng.choices(range(6), [24, 21, 11, 13, 22, 9])[0]
    ch = rng.choices(range(5), [30, 28, 12, 10, 20])[0]
    homes.append((day, m, ch))
    events.append((day, i, ch, 1))
    if day < 710:
        pool.extend([i] * rng.choice([1, 1, 2, 3, 6, 10]))
min_day = min(homes[i][0] for i in pool)
weights = [
    (1.12 if d.year == 2025 else 1)
    * [0.91, 0.88, 1.02, 1, 0.97, 0.84, 0.83, 0.92, 1.02, 1.12, 1.55, 1.39][d.month - 1]
    for d in dates
]
cum = list(itertools.accumulate(weights))
for j in range(35000):
    day = rng.choices(range(731), cum_weights=cum)[0]
    if day < 3:
        day += 4
    if day <= min_day:
        day = min_day + 1
    while True:
        i = rng.choice(pool)
        if homes[i][0] < day:
            break
    ch = rng.choices(range(5), [29, 18, 17, 9, 27])[0]
    events.append((day, i, ch, 0))
rows = []
baskets = [[] for _ in homes]
monthly = [0] * 24
for oid, (day, i, ch, new) in enumerate(sorted(events), 1):
    m = homes[i][1]
    t = month(dates[day])
    k = rng.choices(range(6), [16, 12, 23, 18, 19, 12])[0]
    sku = k * 20 + int(rng.random() ** 1.55 * 20)
    qty = rng.choices([1, 2, 3], [74, 21, 5])[0]
    gross = round(qty * products[sku][3], 2)
    disc = round(
        gross
        * rng.choice([0, 0, 0.05, 0.10, 0.15] + ([0.2, 0.25] if t % 12 >= 10 else [0])),
        2,
    )
    ret = int(
        rng.random() < [0.073, 0.134, 0.041, 0.068, 0.03, 0.093][k] + 0.019 * (ch == 1)
    )
    refund = round((gross - disc) * ret, 2)
    net = round(gross - disc - refund, 2)
    cost = round(
        gross
        * ([0.44, 0.52, 0.32, 0.44, 0.39, 0.43][k] + 0.02 * (sku % 4))
        * (0.18 if ret else 1),
        2,
    )
    ship = round(
        ([4, 6, 6.5, 7, 9, 9.5][m] + [2, 7, 1, 2, 0, 2][k]) * (1 + 0.65 * ret), 2
    )
    fees = round(0.029 * (gross - disc) + 0.3, 2)
    clicks = max(1, int(rng.gammavariate(4, [27, 43, 24, 70, 29][ch] / 4)))
    imp = round(
        clicks / [0.044, 0.018, 0.029, 0.009, 0.036][ch] * rng.uniform(0.85, 1.15)
    )
    spend = round(
        clicks
        * [0.61, 0.53, 0.42, 0.46, 0.54][ch]
        * [0.61, 0.97, 1.01, 1.03, 1.21, 1.13][m]
        * (1.17 if t >= 12 and ch in [1, 3] else 1)
        * rng.uniform(0.86, 1.14),
        2,
    )
    profit = round(net - cost - ship - fees - spend, 2)
    rows.append(
        [
            oid,
            day,
            i,
            sku,
            m,
            ch,
            qty,
            new,
            ret,
            gross,
            disc,
            refund,
            net,
            cost,
            ship,
            fees,
            spend,
            profit,
            clicks,
            imp,
        ]
    )
    monthly[t] += net
    baskets[i].append((day, net, profit))
write(
    "Orders",
    "OrderID DayID CustomerID ProductID MarketID ChannelID Units FirstOrder Returned Gross Discount Refund Revenue COGS Shipping Fees Spend Profit Clicks Impressions",
    rows,
)
customers = []
for i, b in enumerate(baskets):
    rec = 730 - b[-1][0]
    freq = len(b)
    mon = round(sum(x[1] for x in b), 2)
    seg = (
        "Champions"
        if rec <= 90 and freq >= 4 and mon >= 350
        else "At risk"
        if rec > 180 and freq >= 2
        else "Dormant"
        if rec > 180
        else "Repeat"
        if freq >= 2
        else "Recent one-time"
    )
    customers.append(
        [
            i,
            dates[b[0][0]].strftime("%Y-%m"),
            rec,
            freq,
            mon,
            round(sum(x[2] for x in b), 2),
            seg,
        ]
    )
write(
    "Customers",
    "CustomerID Cohort Recency Frequency Monetary ObservedValue Segment",
    customers,
)
write("Scenario", "Change", [[v] for v in range(-20, 21, 5)])


# Seasonality with a trailing six-month year-over-year scale, assessed out of sample.
def growth(n):
    return sum(monthly[n - 6 : n]) / sum(monthly[n - 18 : n - 12])


g = growth(24)
test = growth(18)
write(
    "Forecast",
    "Month Base Low High",
    [
        [
            f"2026-{j + 1:02}",
            *[round(monthly[12 + j] * g * f, 2) for f in [1, 0.9, 1.1]],
        ]
        for j in range(6)
    ],
)
write(
    "Backtest",
    "Month Actual Forecast",
    [
        [f"2025-{j - 11:02}", round(monthly[j], 2), round(monthly[j - 12] * test, 2)]
        for j in range(18, 24)
    ],
    A,
)
write(
    "Targets",
    "MonthNo Target",
    [[j, round(monthly[j - 12] * 1.10, 2)] for j in range(12, 24)],
)
print(
    "Orders:",
    len(rows),
    "Revenue:",
    round(sum(monthly), 2),
    "Forecast factor:",
    round(g, 3),
)
