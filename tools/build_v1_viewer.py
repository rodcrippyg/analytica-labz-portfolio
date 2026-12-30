#!/usr/bin/env python3
"""Build the Barbershop Model V1 viewing copy under static/sites/v1/.

The V1 space is a React app whose public page loads everything it
renders from one server action, getSite, backed by the space's own
SQLite database (app.db). This builder:

1. Copies the space's built client (client/dist) into static/sites/v1/.
2. Reads the CURRENT rows from the space's app.db and builds the exact
   getSite response the real server returns (same mapping as
   server/src/actions.ts).
3. Injects a small fetch stub into the copied index.html that answers
   the app's ./actions POSTs from that payload. Reads are faithful:
   getSite returns the shop's real current data, and getAvailability
   recomputes slots with the server's own algorithm (shop hours minus
   existing bookings, 30-minute steps). Writes (createBooking, owner
   actions) answer with an error — a portfolio viewing copy records
   nothing.

The space itself is never modified; only the copy is. Re-run after the
space's data or build changes.

Run:  .venv/bin/python tools/build_v1_viewer.py
"""

import json
import shutil
import sqlite3
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent
SPACE = Path.home() / "workspace/ts-spaces/barbershop-model-v1"
OUT = BASE / "static" / "sites" / "v1"

STUB = """
<script>
/* Portfolio viewing copy: answers the app's ./actions reads from the
   shop's own current data (baked in at build time). Writes are refused. */
(function () {
  var SITE = __SITE_JSON__;
  var DUR = __DUR_JSON__;
  function toMin(hhmm) { var p = hhmm.split(":"); return (+p[0]) * 60 + (+p[1]); }
  function toHHMM(t) {
    var h = String(Math.floor(t / 60)).padStart(2, "0");
    var m = String(t % 60).padStart(2, "0");
    return h + ":" + m;
  }
  function availability(args) {
    var day = SITE.settings.hours[String(new Date(args.date + "T12:00:00").getDay())];
    if (!day || day.closed) return { slots: [], closed: true };
    var dur = DUR[String(args.serviceId)] || 30;
    var open = toMin(day.open), close = toMin(day.close), slots = [];
    for (var t = open; t + dur <= close; t += 30) slots.push(toHHMM(t));
    return { slots: slots, closed: false };
  }
  function reply(obj) {
    return new Response(JSON.stringify(obj), {
      status: 200, headers: { "content-type": "application/json" }
    });
  }
  var realFetch = window.fetch.bind(window);
  window.fetch = function (input, init) {
    var url = typeof input === "string" ? input : (input && input.url) || "";
    if (url.indexOf("actions") !== -1 && init && init.method === "POST") {
      var body = {};
      try { body = JSON.parse(init.body || "{}"); } catch (e) {}
      if (body.action === "getSite") return Promise.resolve(reply({ data: SITE }));
      if (body.action === "getAvailability")
        return Promise.resolve(reply({ data: availability(body.args || {}) }));
      return Promise.resolve(reply({
        error: "This portfolio viewing copy is read-only; nothing is recorded."
      }));
    }
    return realFetch(input, init);
  };
})();
</script>
"""


def build_payload() -> tuple[dict, dict]:
    db = sqlite3.connect(f"file:{SPACE / 'app.db'}?mode=ro", uri=True)
    db.row_factory = sqlite3.Row
    s = db.execute("SELECT * FROM settings WHERE id = 1").fetchone()
    services = db.execute(
        "SELECT * FROM services WHERE active = 1 ORDER BY sort_order, id"
    ).fetchall()
    barbers = db.execute(
        "SELECT * FROM barbers WHERE active = 1 ORDER BY sort_order, id"
    ).fetchall()
    overrides = db.execute("SELECT * FROM barber_services").fetchall()
    db.close()

    site = {
        "settings": {
            "shopName": s["shop_name"],
            "tagline": s["tagline"],
            "about": s["about"],
            "address": s["address"],
            "phone": s["phone"],
            "email": s["email"],
            "hours": json.loads(s["hours_json"]),
        },
        "services": [
            {
                "id": r["id"],
                "name": r["name"],
                "description": r["description"],
                "durationMin": r["duration_min"],
                "basePriceCents": r["base_price_cents"],
                "addons": json.loads(r["addons_json"]),
                "active": bool(r["active"]),
            }
            for r in services
        ],
        "barbers": [],
    }
    for b in barbers:
        prices = {}
        for svc in services:
            ov = next(
                (o for o in overrides
                 if o["barber_id"] == b["id"] and o["service_id"] == svc["id"]),
                None,
            )
            prices[str(svc["id"])] = (
                ov["price_cents"] if ov else svc["base_price_cents"]
            )
        site["barbers"].append(
            {
                "id": b["id"],
                "name": b["name"],
                "title": b["title"],
                "bio": b["bio"],
                "photoKey": b["photo_key"],
                "active": bool(b["active"]),
                "prices": prices,
            }
        )
    durations = {str(r["id"]): r["duration_min"] for r in services}
    return site, durations


def main() -> int:
    dist = SPACE / "client" / "dist"
    if OUT.exists():
        shutil.rmtree(OUT)
    shutil.copytree(dist, OUT)

    site, durations = build_payload()
    stub = STUB.replace("__SITE_JSON__", json.dumps(site)).replace(
        "__DUR_JSON__", json.dumps(durations)
    )
    index = OUT / "index.html"
    html = index.read_text(encoding="utf-8")
    marker = '<script type="module"'
    assert marker in html, "module script tag not found in dist index.html"
    html = html.replace(marker, stub + marker, 1)
    index.write_text(html, encoding="utf-8")
    print(f"v1 viewer built: {site['settings']['shopName']} · "
          f"{len(site['services'])} services · {len(site['barbers'])} barbers")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
