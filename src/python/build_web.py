from generate_paths import root, D
from render import render
import csv


def coerce(x):
    try:
        return int(x)
    except ValueError:
        try:
            return float(x)
        except ValueError:
            return x


data = {
    p.stem: [[coerce(x) for x in r] for r in list(csv.reader(p.open(encoding="utf8")))[1:]]
    for p in sorted(D.glob("*.csv"))
}

render(root / "Dashboard.html", data)
