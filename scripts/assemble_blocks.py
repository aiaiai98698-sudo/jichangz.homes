#!/usr/bin/env python3
"""
Expands <!-- STATIC_BLOCK:name.md --> markers inside docs/**/*.md using verified
files from research/static_blocks/, and prints exact character counts.
"""

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BLOCKS = ROOT / "research" / "static_blocks"
DOCS = ROOT / "docs"

targets = sys.argv[1:]
files = [DOCS / t for t in targets] if targets else sorted(DOCS.rglob("*.md"))

for f in files:
    if not f.exists():
        continue
    txt = f.read_text(encoding="utf-8")
    if "<!-- STATIC_BLOCK:" in txt:
        def repl(m):
            bname = m.group(1).strip()
            bpath = BLOCKS / bname
            if not bpath.exists():
                raise FileNotFoundError(f"Missing block {bpath}")
            return bpath.read_text(encoding="utf-8")
        new_txt = re.sub(r"<!--\s*STATIC_BLOCK:([a-zA-Z0-9_.-]+)\s*-->", repl, txt)
        f.write_text(new_txt, encoding="utf-8")
        txt = new_txt
    rel = f.relative_to(DOCS).as_posix()
    print(f"{len(txt):>6} chars  /{rel.replace('index.md', '')}")
