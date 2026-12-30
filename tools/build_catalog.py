#!/usr/bin/env python3
"""Regenerate catalog.json from the DCA Navigator admin portfolio seed.

Source of truth: PORTFOLIO_SEED in
  ~/workspace/dca-navigator-main-sync/server/src/modules/admin/portfolio.ts

Run:  python3 tools/build_catalog.py [path-to-portfolio.ts]
Writes catalog.json next to app.py. The app ships its own copy of the
data, so the deployed app resolves only what is in its own repo; re-run
this whenever the admin seed changes, then re-copy any new stills into
assets/ and commit.
"""

import json
import re
import sys
from pathlib import Path

DEFAULT_SOURCE = (
    Path.home()
    / "workspace/dca-navigator-main-sync/server/src/modules/admin/portfolio.ts"
)
PROJECT_DIR = Path(__file__).resolve().parent.parent

FIELDS = ["name", "style", "industry", "description", "url", "thumbnail",
          "status", "shareState"]


def js_value(raw: str):
    raw = raw.strip()
    if raw == "null":
        return None
    return json.loads(raw)  # JS double-quoted strings here are JSON-safe


def main() -> int:
    source = Path(sys.argv[1]) if len(sys.argv) > 1 else DEFAULT_SOURCE
    text = source.read_text(encoding="utf-8")

    block = text.split("const PORTFOLIO_SEED", 1)[1].split("];", 1)[0]
    chunks = ["name: " + c for c in block.split("{ name: ")[1:]]
    if not chunks:
        print("ERROR: no seed entries found", file=sys.stderr)
        return 1

    sites = []
    for chunk in chunks:
        entry = {}
        for field in FIELDS:
            m = re.search(rf'{field}: (\"(?:[^\"\\]|\\.)*\"|null)', chunk)
            if not m:
                print(f"ERROR: field {field!r} missing in entry", file=sys.stderr)
                return 1
            entry[field] = js_value(m.group(1))
        thumb = entry.pop("thumbnail")
        sites.append({
            "name": entry["name"],
            "style": entry["style"],
            "industry": entry["industry"],
            "description": entry["description"],
            "url": entry["url"],
            "image": Path(thumb).name if thumb else None,
            "status": entry["status"],
            "share_state": entry["shareState"],
        })

    catalog = {
        "title": "Analytical Labs Web Portfolio",
        "subtitle": "Websites designed and built for local businesses.",
        # Owner contact line. The portfolio catalog still carries this as
        # "[owner to fill]". Set "contact" to the real line (e.g. name +
        # phone or email) and the app renders it in the footer; while it
        # is null, NO footer is rendered — no invented contact info.
        "contact": None,
        "sites": sites,
    }
    out = PROJECT_DIR / "catalog.json"
    out.write_text(json.dumps(catalog, ensure_ascii=False, indent=2) + "\n",
                   encoding="utf-8")
    print(f"wrote {out} — {len(sites)} sites")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
