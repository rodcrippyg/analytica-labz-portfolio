#!/usr/bin/env python3
"""Rendered-output proof for the portfolio app.

Drives the locally running app (streamlit run app.py, port 8765) in
headless Chromium, waits until the catalog has actually rendered, then
saves full-page screenshots at desktop and mobile widths plus the
rendered DOM for text checks.

Run:  .venv/bin/python tools/proof_screenshots.py
"""

import glob
import sys
from pathlib import Path

from playwright.sync_api import sync_playwright

BASE = Path(__file__).resolve().parent.parent
PROOF = BASE / "proof"
URL = "http://localhost:8765/"

EXPECTED_NAMES = [
    "El Pilón Criollo", "SEA Restaurant", "Salena's Mexican Restaurant",
    "La Casa Restaurant", "Fiorella", "Humble Eatz", "The Mafia Hub",
    "Apogee Wine Bar", "Dragonfly Tavern", "Rocky's on Jay Street",
    "A1 Barber Shop", "Avy Beauty Enhancements", "Gallery Salon",
    "Maple Street Goods", "City Boy Ink",
]


def find_shell() -> str:
    hits = sorted(glob.glob(
        str(Path.home() / ".cache/ms-playwright/chromium_headless_shell-*"
            "/chrome-headless-shell-linux64/chrome-headless-shell")))
    if not hits:
        raise SystemExit("headless chromium shell not found")
    return hits[-1]


def shoot(pw, name: str, width: int, height: int) -> str:
    browser = pw.chromium.launch(executable_path=find_shell(),
                                 args=["--no-sandbox"])
    page = browser.new_page(viewport={"width": width, "height": height})
    errors = []
    page.on("pageerror", lambda e: errors.append(str(e)))
    page.goto(URL, wait_until="networkidle", timeout=60000)
    page.wait_for_selector("text=sites in the book", timeout=60000)
    page.wait_for_function(
        """() => {
          const imgs = [...document.querySelectorAll('img')];
          return imgs.length > 0 &&
                 imgs.every(i => i.complete && i.naturalWidth > 0);
        }""", timeout=60000)
    page.wait_for_timeout(1200)
    out = PROOF / name
    page.screenshot(path=str(out), full_page=True)
    html = page.content()
    text = page.inner_text("body")
    el = page.query_selector('[data-testid="stSidebar"]')
    sidebar = el.inner_text() if el else ''
    browser.close()
    missing = [n for n in EXPECTED_NAMES if n not in text]
    print(f"{name}: title_ok={'Analytica Labz Portfolio' in text} sidebar_builds={sidebar.count('website builds')} cityboy_open={'Open' in sidebar} "
          f"count_ok={'17 sites in the book' in text} "
          f"missing_names={missing} page_errors={errors}")
    return html


def main() -> int:
    PROOF.mkdir(exist_ok=True)
    with sync_playwright() as pw:
        html = shoot(pw, "desktop-1280.png", 1280, 900)
        (PROOF / "rendered.html").write_text(html, encoding="utf-8")
        shoot(pw, "mobile-390.png", 390, 844)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
