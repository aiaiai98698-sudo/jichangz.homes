#!/usr/bin/env python3
"""Verify every internal href and img src in docs/.vitepress/dist resolves to a real built file."""

import re
from pathlib import Path

dist = Path(__file__).resolve().parent.parent / "docs" / ".vitepress" / "dist"
broken = []
checked_links = 0

for html_file in dist.rglob("*.html"):
    txt = html_file.read_text(encoding="utf-8")
    for attr, url in re.findall(r'(href|src)="(/[^"#?]+)(?:[#?][^"]*)?"', txt):
        checked_links += 1
        rel = url.lstrip("/")
        if rel == "":
            target = dist / "index.html"
            ok = target.is_file()
        else:
            ok = (
                (dist / rel).is_file()
                or (dist / rel / "index.html").is_file()
                or (dist / f"{rel}.html").is_file()
            )
        if not ok:
            broken.append((str(html_file.relative_to(dist)), attr, url))

print(f"Checked {checked_links} internal links/assets across dist; broken={len(broken)}")
for b in broken[:25]:
    print(" BROKEN:", b)
if broken:
    raise SystemExit(1)
