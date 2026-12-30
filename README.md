# Analytica Labz Portfolio

A public showroom of the websites in the portfolio catalog, built with
Streamlit and styled after the DCA Navigator admin Developer Portfolio
page. One page: a card per site — preview still, business name, type,
what it does — in catalog order.

## The catalog is the engine

Everything on the page comes from `catalog.json`. To add a site, add
one entry there (and drop its preview still in `assets/`) — the layout
code never changes. A card links out only when its entry carries a
real `url`; the footer appears only when the catalog's `contact`
value is filled in.

`catalog.json` is generated from the admin portfolio seed
(`server/src/modules/admin/portfolio.ts` in the DCA Navigator repo)
by `tools/build_catalog.py` — re-run it there after the seed changes,
re-copy any new stills into `assets/`, and commit.

## The site viewer (sidebar)

This app is a showroom only: it shows what a website looks like,
exactly as designed, so the owner can view and pick. It never
re-implements a client's website in Streamlit, and real client
websites deploy later as real sites from their files — not as
Streamlit apps.

The sidebar's "View a website" navigation renders whole websites in
the main area, driven by `candidates.json`. City Boy Ink streams from
its live public address. The four PURPO$3 candidate builds are served
as viewing copies from `static/sites/<key>/` — Streamlit's static
serving is switched on in `.streamlit/config.toml`
(`enableStaticServing`), without which those routes return the app
shell instead of the files.

- `static/sites/br/` and `static/sites/new-model/` are byte-for-byte
  copies of those spaces' `index.html` + `assets/`.
- `static/sites/v1/` is regenerated from the Barbershop Model V1
  space's built client by `tools/build_v1_viewer.py`, which also bakes
  the shop's current data (from the space's own `app.db`) into a
  read-only actions stub — reads are faithful, writes are refused.
  Re-run it after the space's data or build changes.
- The Main website build (Dec 8 files) cannot be rendered: its export
  is a design-canvas file that needs a `support.js` runtime the files
  don't contain. Its entry shows that reason, the facts recorded in
  the file, and its own photos instead. Its files sit in
  `static/sites/main/` for the record.

## Run it locally

```bash
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
.venv/bin/streamlit run app.py
```

## Put it live (owner steps)

1. Create a public GitHub repo named `analytical-labs-web-portfolio`
   and push this repo to it (origin is already set).
2. At share.streamlit.io, sign in with GitHub, choose
   "New app" → the `analytical-labs-web-portfolio` repo → `app.py`.
   Streamlit Cloud builds and hosts it from the repo; every push
   redeploys.
