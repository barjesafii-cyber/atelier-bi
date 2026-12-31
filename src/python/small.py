"""Build a standalone 1,440-order scenario from the synthetic master."""

from generate_paths import root, D
from render import render
import csv, random
from collections import defaultdict

rng = random.Random(102)
out = root / "SmallStore"
out.mkdir(exist_ok=True)


def load(n):
    with (D / (n + ".csv")).open(encoding="utf8") as f:
        return list(csv.reader(f))


def write(name, rows):
    with (out / (name + ".csv")).open("w", newline="") as f:
        csv.writer(f).writerows(rows)


cal = load("Calendar")[1:]
orders = load("Orders")
b = defaultdict(list)
for row in orders[1:]:
    b[cal[int(row[1])][3]].append(row)
counts = [54, 52, 58, 62, 60, 55, 57, 59, 61, 63, 70, 69]
sample = []
customers = defaultdict(list)
for i, m in enumerate(sorted(b)):
    for row in sorted(rng.sample(b[m], counts[i % 12]), key=lambda r: int(r[0])):
        k = row[2]
        row[7] = int(k not in customers)
        customers[k].append(row)
        sample.append(row)
assert len(sample) == 1440
cu = []
for k, rows in sorted(customers.items(), key=lambda x: int(x[0])):
    rec = 730 - int(rows[-1][1])
    freq = len(rows)
    mon = round(sum(float(r[12]) for r in rows), 2)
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
    cu.append(
        [
            int(k),
            cal[int(rows[0][1])][3],
            rec,
            freq,
            mon,
            round(sum(float(r[17]) for r in rows), 2),
            seg,
        ]
    )


def value(v):
    try:
        return float(v) if "." in str(v) else int(v)
    except:
        return v


data = {
    n: [[value(x) for x in row] for row in load(n)[1:]]
    for n in ["Calendar", "Channels", "Markets", "Products", "Scenario"]
}
idx = {r[0]: j for j, r in enumerate(cu)}
for row in sample:
    row[2] = idx[int(row[2])]
for j, row in enumerate(cu):
    row[0] = j
write("Orders", [orders[0]] + sample)
write("Customers", [load("Customers")[0]] + cu)
data.update(
    Orders=[[value(v) for v in row] for row in sample], Customers=cu, small=True
)

render(out / "Dashboard-1440.html", data)
