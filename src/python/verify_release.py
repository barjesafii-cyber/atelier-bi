"""Verify offline data, links and (optionally) the downloadable snapshot."""

import csv
import json
import re
import sys
from pathlib import Path
from zipfile import ZipFile

from generate_paths import root


def check_dashboard(folder: Path, name: str, expected: int) -> None:
    html = (folder / name).read_text(encoding="utf8")
    payload = html.split("<script>const data=", 1)[1].split(";</script>", 1)[0]
    data = json.loads(payload)
    assert len(data["Orders"]) == expected
    assert len({row[0] for row in data["Orders"]}) == expected
    assert "/* STYLE */" not in html and "/* APP */" not in html
    for key, rows in data.items():
        if key == "small":
            continue
        source = folder / (key + ".csv")
        if not source.exists():
            source = root / "data" / (key + ".csv")
        with source.open(newline="", encoding="utf8") as f:
            reader = csv.reader(f)
            next(reader)
            for i, (line, row) in enumerate(zip(reader, rows, strict=True)):
                for x, y in zip(line, row, strict=True):
                    assert type(y)(x) == y, (key, i)
    print(name, expected, "orders and embedded values verified")


check_dashboard(root, "Dashboard.html", 50000)
check_dashboard(root / "SmallStore", "Dashboard-1440.html", 1440)
for name in ["README.md", "METHODS.md"]:
    for link in re.findall(r"\]\(([^)]+)\)", (root / name).read_text(encoding="utf8")):
        if link.startswith("https://"):
            continue
        path = link.split("#")[0]
        if path != "ATELIER.zip":
            assert (root / path).exists(), link
print("Local documentation links verified")

if "--archive" in sys.argv:
    with ZipFile(root / "ATELIER.zip") as archive:
        assert archive.testzip() is None
        for member in archive.namelist():
            relative = Path(member).relative_to("atelier-bi")
            assert (root / relative).read_bytes() == archive.read(member), member
        print(len(archive.namelist()), "archive entries verified")
