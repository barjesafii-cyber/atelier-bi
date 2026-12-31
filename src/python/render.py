"""Assemble standalone HTML documents without external assets or a server."""

import json
from generate_paths import root


def render(destination, data):
    web = root / "web"
    page = (web / "template.html").read_text(encoding="utf8")
    payload = json.dumps(data, separators=(",", ":"), allow_nan=False).replace(
        "<", r"\u003c"
    )
    for marker, text in [
        ("/* STYLE */", (web / "dashboard.css").read_text(encoding="utf8")),
        ("/* APP */", (web / "dashboard.js").read_text(encoding="utf8")),
        ("__DATA__", payload),
    ]:
        if page.count(marker) != 1:
            raise ValueError(f"Expected one {marker} in template")
        page = page.replace(marker, text)
    destination.write_text(page, encoding="utf8", newline="\n")
