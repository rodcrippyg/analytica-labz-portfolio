# PURPO$3 candidates in the Analytica Labz Portfolio — proof

Run: Dec 30, 2026, local app (`streamlit run app.py`, port 8765),
headless Chromium via `shoot.py` in this folder. Nothing deployed;
no GitHub repo created. The local server was left running on port 8765.

Scope (Rod's clarification, Dec 30, 2026): the app is a **showroom
only** — faithful full views of each candidate's pages, exactly as
designed, so Rod can see and pick. Nothing in this build
re-implements a candidate in Streamlit: the viewer renders each
candidate's own files, and the single data stub (V1, below) exists
only so that candidate's own pages display their real content rather
than a blank. The real client websites deploy later as real sites
from their files; they will not be Streamlit apps.

## What was built

- **Sidebar navigation** ("View a website") under the existing sidebar
  index: a "Show" radio (Portfolio — all sites / City Boy Ink) and,
  under the heading "PURPO$3 Grooming Lounge — candidates", a radio
  with the four candidates. Picking a top-level view clears a candidate
  pick, so every control lands where its label says.
- **Viewer**: the picked website renders in full in the main area
  (iframe, 1050px tall, internal scroll). Driven by the new
  `candidates.json`; the catalog and card grid are untouched.
- **Rename**: "BR Portfolio" → "Analytica Labz Portfolio" in
  `catalog.json`'s title (which drives the browser title, the page H1
  and the sidebar heading), the `app.py` docstring, the README heading,
  and the old proof tool's title check. Business names inside the
  portfolio are unchanged.
- **Static serving**: `.streamlit/config.toml` gained
  `enableStaticServing = true`. Without it, every `/app/static/…`
  request silently returns the app shell with HTTP 200 — caught during
  this build (see "Not done right").

## How each candidate is served

| Candidate | Source | Method |
|---|---|---|
| Barbershop Model V1 | `ts-spaces/barbershop-model-v1` (React app) | Built client copied to `static/sites/v1/`; `tools/build_v1_viewer.py` bakes the shop's **current** data from the space's own `app.db` into a read-only actions stub — `getSite` returns the real current data, `getAvailability` recomputes slots with the server's own algorithm (the bookings table is empty), writes are refused with an error. As built, this model's shop is the demo "Copperline Barber Co." — that is the model's own content, reproduced exactly. |
| PURPO$3 Grooming Lounge — New Model | `ts-spaces/purpo-3-grooming-lounge-new-model/index.html` | Byte-for-byte copy + its `assets/` into `static/sites/new-model/`. |
| PURPO$3 Grooming Lounge BR | `ts-spaces/purpo-3-grooming-lounge-br/index.html` | Byte-for-byte copy + its `assets/` into `static/sites/br/`. |
| Main website build (Dec 8 files) | `purpo3-website-src/purpo3-website/Main.dc.html` | **Cannot be rendered** — see below. Files copied to `static/sites/main/` for the record. |

## Click-test results (every sidebar entry, both widths)

| Entry | Desktop 1280 | Mobile 390 | What rendered |
|---|---|---|---|
| Portfolio — all sites | PASS | PASS | The baseline grid: "17 sites in the book", all 17 entries, 0 page errors |
| City Boy Ink | WIRED, NOT VERIFIED FROM THIS MACHINE | WIRED, NOT VERIFIED | The viewer points at the live address with `?embed=true` plus an "Open the live site" button. This sandbox's Chromium cannot reach `*.streamlit.app` (direct navigation fails with `ERR_TUNNEL_CONNECTION_FAILED`; the text fetcher hit a redirect loop), so the embedded app could not be observed booting here. City Boy Ink's baseline card, "Open" sidebar link and "View" button are untouched and remain the working route. |
| Barbershop Model V1 | PASS | PASS | "COPPERLINE BARBER CO." — nav, live "Open now · until 7 PM" state computed from the shop's real hours, hero photo, 11 images loaded, 0 page errors |
| PURPO$3 Grooming Lounge — New Model | PASS | PASS | Full site: Booksy bar, PURPO$3 masthead, services, Build Your Cut with real barber photos (Los, Ty), 12 images, 0 page errors |
| PURPO$3 Grooming Lounge BR | PASS | PASS | Full site: PURPO$3 logo hero, "5.0 ON BOOKSY", Book a Chair, 6 Atlas Street address, marquee, 24 images, 0 page errors |
| Main website build (Dec 8 files) | PASS (as a notice) | PASS (as a notice) | The cannot-render panel: reason, the facts recorded in the file, and the design's own six image files |

Screenshots in this folder: `sidebar-{desktop-1280,mobile-390}.png`
(sidebar open, all five entries), `grid-{…}.png`, and per candidate
`{stem}-{tag}.png`, `{stem}-{tag}-site-first.png`,
`{stem}-{tag}-site-scrolled.png`. Mobile candidate shots were re-taken
with the sidebar drawer closed, the way Rod sees the site after
picking. (Run 1's Main iframe shots were deleted — they showed the
pre-fix "File not found" state and are superseded by the panel shots.)

## Candidate that could not be rendered in full: Main website build

`Main.dc.html` is a design-canvas export. It loads a runtime,
`./support.js`, and its body is a template for that runtime
(`<x-dc>`, `<sc-for>` loops, `{{…}}` bindings, a `DCLogic` component
class with the roster/services data). The Dec 8 folder contains no
`support.js`, and a full-workspace `find` on Dec 30, 2026 (excluding
node_modules) found **no copy anywhere in the workspace**. Opened
directly, the file shows its static skeleton with raw `{{clockLabel}}`
/ `{{T.t1}}` placeholders and unexpanded loops — see
`main-raw-file-desktop-1280.png`. Per the brief, nothing was
substituted or rebuilt: the entry shows the reason, the facts recorded
in the file (title, headings, team list, service tabs), and the
design's own photos. If a `support.js` from the original canvas tool
ever surfaces, the same entry can iframe the real file unchanged.

## Baseline diff

Baseline captured before any edit (`baseline/` in this folder:
screenshots + rendered HTML at both widths; grid checks passed —
17 sites, all names, 0 errors).

- `catalog.json`: git diff is exactly one line — the title (the
  rename). All 17 entries byte-identical.
- `app.py`: changes are pure additions (viewer nav, viewer renderers,
  the `main()` branch) plus the docstring name line. Card, grid and
  sidebar-index code untouched.
- Final grid render matches baseline on every check (count line, all
  names, 0 page errors, both widths).
- Other changes: `candidates.json` (new), `static/` (new),
  `tools/build_v1_viewer.py` (new), `.streamlit/config.toml` (+2
  lines), `README.md` (name + a viewer section),
  `tools/proof_screenshots.py` (title string only).

## Candid build report

**Done right**
- Baseline first, and the diff is provable in git: one catalog line
  (the rename) plus additive code only.
- Three of four candidates render in full from their actual sources —
  no redesign, no rewording, real photos at full resolution. V1's copy
  runs on the shop's real current database contents, not a screenshot
  or a scrape.
- The Main failure is stated plainly in the app itself, with what
  exists shown and labeled — Rod can't mistake it for the site.
- Every sidebar control was click-tested at both widths; the mobile
  shots were re-taken when the first set showed the drawer covering
  the site.

**Not done right**
- Streamlit's static serving was off by default and its fallback
  returns HTTP 200 with the app shell, so the first smoke test's
  "200" hid the failure until the content was checked. Cost one
  restart cycle; the config comment in `config.toml` and the README
  now warn about it.
- City Boy Ink's embed is unverifiable from this sandbox (egress
  proxy refuses the tunnel to `streamlit.app`). It is wired to the
  real live address, but nobody has seen it boot inside this viewer
  yet — first open on Rod's phone is the real test, and the "Open the
  live site" button under the frame is the fallback.
- V1's viewing copy is a snapshot: if the V1 space's data changes,
  `tools/build_v1_viewer.py` must be re-run to refresh it. Its booking
  and owner actions answer "read-only" by design — faithful for
  viewing, not a working booking demo.

**Where a better version should replace what exists**
- The candidate sites live as full copies under `static/sites/` —
  right for a showroom, but copies are snapshots. Per Rod's ruling
  the winner deploys later as a real site from its own files (not a
  Streamlit app); when it does, the portfolio entry should point at
  the real site the way City Boy Ink's does, and the stale copy
  should come out so nobody judges an old snapshot by mistake.
- If Rod picks V1, its snapshot stub would silently go stale as the
  space's data changes — another reason the pick should graduate to
  the real site from its files rather than live in the showroom.
