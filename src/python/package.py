"""Build a deterministic source archive after rebuilding and verifying the project."""
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo
from generate_paths import root

files = [
    root / name
    for name in (".gitattributes", ".gitignore", "Dashboard.html",
                 "README.md", "METHODS.md", "Atelier-Case-Study.pdf")
]
for folder in ("PowerBI", "SmallStore", "src", "web", "data", "analysis", "screenshots"):
    for path in (root / folder).rglob("*"):
        if path.is_file() and path.suffix in {
            ".py", ".js", ".css", ".html", ".png", ".csv", ".sql", ".dax",
            ".pq", ".pbip", ".pbir", ".pbism", ".bim", ".json"
        } and ".pbi" not in path.parts:
            files.append(path)

with ZipFile(root / "ATELIER.zip", "w") as archive:
    for path in sorted(files):
        name = "atelier-bi/" + path.relative_to(root).as_posix()
        info = ZipInfo(name, date_time=(2026, 12, 31, 0, 0, 0))
        info.create_system = 3
        info.external_attr = 0o100644 << 16
        archive.writestr(info, path.read_bytes(), compress_type=ZIP_DEFLATED)
print("Packaged", len(files), "files")
