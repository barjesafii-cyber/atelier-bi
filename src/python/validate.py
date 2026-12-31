from generate_paths import root, D
import json, gzip, base64

p = root / "PowerBI"
model = json.loads((p / "Atelier.SemanticModel/model.bim").read_text(encoding="utf8"))["model"]
for t in model["tables"]:
    parts = t["partitions"][0]["source"]["expression"]
    data = gzip.decompress(
        base64.b64decode(
            "".join(
                x.strip().strip(",").strip('"')
                for x in parts
                if x.strip().startswith('"')
            )
        )
    )
    assert data == (D / (t["name"] + ".csv")).read_bytes()
assert len(model["tables"]) == 9
assert sum(len(t.get("measures", [])) for t in model["tables"]) == 44
assert len(model["relationships"]) == 5
fields = {
    t["name"]: {col["name"] for col in t["columns"] + t.get("measures", [])}
    for t in model["tables"]
}
for rel in model["relationships"]:
    for k in ("from", "to"):
        assert rel[k + "Column"] in fields[rel[k + "Table"]]
pages = p / "Atelier.Report/definition/pages"
names = json.loads((pages / "pages.json").read_text(encoding="utf8"))["pageOrder"]
assert len(names) == 8
vis = list(pages.rglob("visual.json"))
assert len(vis) == 79
for name in names:
    assert (pages / name / "page.json").is_file()
for v in vis:
    d = json.loads(v.read_text(encoding="utf8"))
    pos = d["position"]
    assert pos["x"] + pos["width"] <= 1280 and pos["y"] + pos["height"] <= 820
    for r in d["visual"]["query"]["queryState"].values():
        for proj in r["projections"]:
            t, n = proj["queryRef"].split(".")
            assert n in fields[t]
print("PASS: 9 CSV snapshots, 5 relationships, 8 pages, 79 visuals and all references.")
