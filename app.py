#!/usr/bin/env python3
"""Analytica Labz Portfolio — a public showroom of the websites in
the portfolio catalog, styled as a native-Streamlit copy of the DCA
Navigator admin Developer Portfolio page (Editorial dark palette, panel
section, card grid, same card treatment, naming and order).

The page is a generic renderer over ONE data file, catalog.json:
adding a site = adding one entry there (plus its still in assets/).
Layout code never changes per site. Regenerate catalog.json from the
admin seed with tools/build_catalog.py.

The sidebar also carries a site viewer, driven by candidates.json:
picking a website there renders that whole website in the main area.
City Boy Ink streams from its live address; the four PURPO$3 candidate
builds are served as faithful viewing copies from static/sites/ (see
tools/build_v1_viewer.py for how the V1 copy is made). Candidates are
viewing-only — none is in the catalog until the owner picks one.

This app is a SHOWROOM only (owner's ruling, Dec 30, 2026): it shows
what a website looks like, at a glance, exactly as designed. It never
re-implements a client's website in Streamlit — the viewer renders
each candidate's own files, and the one data stub (V1) exists only so
that candidate's own pages display their real content instead of a
blank. Real client websites deploy later as real sites from their
files; they will not be Streamlit apps.

Rules carried from the admin book:
- No prices anywhere. No platform branding anywhere.
- A card links out ONLY when its entry carries a real public URL;
  entries without one render no link — never a dead control.
- The footer renders ONLY when the catalog's contact value is set.
"""

import json
import re
from pathlib import Path

import streamlit as st

BASE = Path(__file__).resolve().parent
CATALOG_PATH = BASE / "catalog.json"
CANDIDATES_PATH = BASE / "candidates.json"
ASSETS = BASE / "assets"

# The admin page's own English status labels (i18n adm.pf.status*).
STATUS_LABELS = {
    "live": "Live site",
    "specimen": "Specimen",
    "showing_copy": "Showing copy",
}

COLUMNS = 4  # admin grid at desktop width: auto-fill minmax(250px, 1fr)

STYLE_CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Archivo:wght@400;500;600;700&family=Fraunces:wght@500;600;700&display=swap');

html, body, [class*="css"] {
  font-family: "Archivo", system-ui, -apple-system, "Segoe UI", Roboto, sans-serif;
}
h1, h2, h3 { font-family: "Fraunces", Georgia, "Times New Roman", serif; }

/* Hide platform chrome so the page reads as a showroom, not a tool. */
#MainMenu, footer,
[data-testid="stDecoration"],
[data-testid="stStatusWidget"] { display: none !important; }
/* Keep the header shell so the sidebar open/close control stays reachable
   on phones; only its chrome is removed above. */
header[data-testid="stHeader"] { background: transparent; }
[data-testid="stExpandSidebarButton"] { color: #e8ecf3; background: #171c28;
  border: 1px solid #232a38; border-radius: 8px; }

/* The admin section panel: #12161f card on the #0b0e13 ground. */
[data-testid="stMainBlockContainer"], section.main > div.block-container {
  background: #12161f;
  border: 1px solid #232a38;
  border-radius: 12px;
  padding: 20px 22px 26px;
  margin-top: 18px;
  margin-bottom: 18px;
}

/* Admin card treatment: panel-2 ground, line border, radius 10px. */
div[data-testid="stVerticalBlockBorderWrapper"] {
  background: #171c28;
  border: 1px solid #232a38 !important;
  border-radius: 10px;
}
div[data-testid="stVerticalBlockBorderWrapper"] img { border-radius: 8px; }

.pf-muted { color: #9aa6b8; }
.pf-does { color: #9aa6b8; font-size: 0.88rem; line-height: 1.45; margin: 0; }
.pf-style { font-weight: 500; color: #9aa6b8; }
.pf-badge {
  display: inline-block; padding: 2px 8px; margin-top: 2px;
  border: 1px solid #e3b341; color: #e3b341; border-radius: 999px;
  font-size: 0.75rem; letter-spacing: 0.08em;
}
.pf-cardtitle { margin: 4px 0 0; font-size: 1.05rem; line-height: 1.3; }
section[data-testid="stSidebar"] { background: #0b0e13; border-right: 1px solid #232a38; }
section[data-testid="stSidebar"] a { color: #e8ecf3; text-decoration: none; }
section[data-testid="stSidebar"] a:hover { color: #e3b341; }
.pf-index { line-height: 1.9; font-size: 0.92rem; }
.pf-index .pf-style { font-size: 0.82rem; }

/* Approximate the admin grid's auto-fill: 2 across on tablets,
   1 across on phones (the admin drops a column the same way). */
@media (max-width: 1024px) {
  [data-testid="stHorizontalBlock"] { flex-wrap: wrap; }
  [data-testid="stColumn"] { flex: 1 1 45% !important; min-width: 45% !important; }
}
@media (max-width: 640px) {
  [data-testid="stColumn"] { flex: 1 1 100% !important; min-width: 100% !important; }
  [data-testid="stMainBlockContainer"], section.main > div.block-container {
    padding: 14px 12px 20px;
  }
}
</style>
"""


def load_catalog():
    try:
        return json.loads(CATALOG_PATH.read_text(encoding="utf-8"))
    except Exception:
        return None


def load_candidates():
    try:
        return json.loads(CANDIDATES_PATH.read_text(encoding="utf-8"))
    except Exception:
        return None


def slug(site: dict) -> str:
    label = site.get("name", "") + " " + (site.get("style") or "")
    return "site-" + re.sub(r"[^a-z0-9]+", "-", label.lower()).strip("-")


def render_sidebar(catalog: dict, sites: list) -> None:
    """Collapsible index: every website build in the portfolio, one
    entry per build. An entry jumps to its card; a build with a real
    public address also carries an open link. No dead controls."""
    with st.sidebar:
        st.markdown(f"## {catalog.get('title', '')}")
        st.markdown(f'<p class="pf-muted">{len(sites)} website builds</p>',
                    unsafe_allow_html=True)
        lines = []
        for site in sites:
            name = site.get("name", "")
            style = site.get("style")
            style_html = (f' <span class="pf-style">{style}</span>'
                          if style else "")
            line = f'<a href="#{slug(site)}">{name}</a>{style_html}'
            if site.get("url"):
                line += f' &middot; <a href="{site["url"]}" target="_blank">Open</a>'
            lines.append(line)
        st.markdown('<div class="pf-index">' + "<br>".join(lines) + "</div>",
                    unsafe_allow_html=True)


PORTFOLIO_VIEW = "Portfolio — all sites"


def _clear_candidate() -> None:
    st.session_state["nav_candidate"] = None


def render_viewer_nav(viewer: dict) -> str:
    """Sidebar navigation for the site viewer. Returns the view key:
    'portfolio', 'live', or a candidate key from candidates.json.
    Picking a top-level view clears any candidate pick, so every
    control lands where its label says — no dead controls."""
    live = viewer.get("live", {})
    candidates = viewer.get("candidates", [])
    with st.sidebar:
        st.divider()
        st.markdown("### View a website")
        top = st.radio(
            "Show",
            [PORTFOLIO_VIEW, live.get("name", "City Boy Ink")],
            key="nav_top",
            on_change=_clear_candidate,
        )
        st.markdown("#### PURPO$3 Grooming Lounge — candidates")
        st.radio(
            "PURPO$3 candidate",
            [c["name"] for c in candidates],
            index=None,
            key="nav_candidate",
        )
    picked = st.session_state.get("nav_candidate")
    if picked:
        for c in candidates:
            if c["name"] == picked:
                return c["key"]
    return "live" if top != PORTFOLIO_VIEW else "portfolio"


def render_site_view(name: str, src: str, height: int = 1050,
                     note: str | None = None, url: str | None = None) -> None:
    st.markdown(f"## {name}")
    if note:
        st.markdown(f'<p class="pf-muted">{note}</p>',
                    unsafe_allow_html=True)
    st.markdown(
        f'<iframe src="{src}" title="{name}" '
        f'style="width:100%;height:{height}px;border:1px solid #232a38;'
        f'border-radius:10px;background:#ffffff"></iframe>',
        unsafe_allow_html=True,
    )
    if url:  # a real public address only — never a dead control
        st.link_button("Open the live site", url)


def render_unavailable_view(entry: dict) -> None:
    """A candidate whose source cannot be rendered as a website (its
    runtime file is missing) still gets a working sidebar entry: the
    reason, the facts recorded in its file, and its own photos —
    labeled as what exists, never dressed up as the site."""
    st.markdown(f"## {entry['name']}")
    st.warning(entry["unavailable"])
    for fact in entry.get("facts", []):
        st.markdown(f"- {fact}")
    photos = entry.get("photos", [])
    if photos:
        st.markdown("#### The design's own image files, as stored")
        cols = st.columns(3)
        for i, photo in enumerate(photos):
            path = BASE / "static" / "sites" / entry["key"] / photo
            if path.exists():
                with cols[i % 3]:
                    st.image(str(path), caption=photo,
                             use_container_width=True)


def render_card(site: dict) -> None:
    with st.container(border=True):
        image = site.get("image")
        if image and (ASSETS / image).exists():
            st.image(str(ASSETS / image), use_container_width=True)
        name = site.get("name", "")
        style = site.get("style")
        style_html = f' <span class="pf-style">&mdash; {style}</span>' if style else ""
        st.markdown(
            f'<h3 class="pf-cardtitle" id="{slug(site)}">{name}{style_html}</h3>',
            unsafe_allow_html=True,
        )
        industry = site.get("industry")
        if industry:
            st.markdown(f'<span class="pf-muted">{industry}</span>',
                        unsafe_allow_html=True)
        description = site.get("description")
        if description:
            st.markdown(f'<p class="pf-does">{description}</p>',
                        unsafe_allow_html=True)
        label = STATUS_LABELS.get(site.get("status", ""))
        if label:
            st.markdown(f'<span class="pf-badge">{label}</span>',
                        unsafe_allow_html=True)
        url = site.get("url")
        if url:  # link renders only for a real public address in the data
            st.link_button("View", url)


def main() -> None:
    catalog = load_catalog()
    title = catalog["title"] if catalog else "BR Portfolio"
    st.set_page_config(page_title=title, layout="wide",
                       initial_sidebar_state="auto")
    st.markdown(STYLE_CSS, unsafe_allow_html=True)

    if catalog is None:
        st.error("The portfolio catalog could not be loaded.")
        return

    sites = catalog.get("sites", [])
    render_sidebar(catalog, sites)

    viewer = load_candidates()
    view = render_viewer_nav(viewer) if viewer else "portfolio"
    if view != "portfolio":
        st.title(catalog.get("title", ""))
        if view == "live":
            live = viewer["live"]
            render_site_view(
                live["name"], live["embed"], url=live.get("url"),
                note="Live site — streamed from its public address.")
        else:
            entry = next(c for c in viewer["candidates"]
                         if c["key"] == view)
            if entry.get("unavailable"):
                render_unavailable_view(entry)
            else:
                render_site_view(
                    entry["name"], entry["static"],
                    height=entry.get("height", 1050),
                    note="PURPO$3 candidate — viewing copy, shown in full. "
                         "Not added to the portfolio yet; the pick is the "
                         "owner's.")
        return

    st.title(catalog.get("title", ""))
    subtitle = catalog.get("subtitle")
    if subtitle:
        st.markdown(f'<p class="pf-muted">{subtitle}</p>',
                    unsafe_allow_html=True)
    # The admin page's own count line: "{count} sites in the book".
    st.markdown(f"**{len(sites)} sites in the book**")

    for start in range(0, len(sites), COLUMNS):
        row = sites[start:start + COLUMNS]
        cols = st.columns(len(row))
        for col, site in zip(cols, row):
            with col:
                render_card(site)

    contact = catalog.get("contact")
    if contact:  # footer exists only when the owner has filled it in
        st.divider()
        st.markdown(f'<p class="pf-muted" style="text-align:center">'
                    f'{contact}</p>', unsafe_allow_html=True)


if __name__ == "__main__":
    main()
