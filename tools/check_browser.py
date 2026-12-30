"""Optional browser integration: pip install playwright; python -m playwright install chromium."""

import json
import os
from pathlib import Path

from playwright.sync_api import sync_playwright


def main():
    root = Path(__file__).resolve().parents[1]
    opts = {}
    if path := os.environ.get("CHROMIUM_EXECUTABLE"):
        opts["executable_path"] = path
    with sync_playwright() as p:
        browser = p.chromium.launch(**opts)
        page = browser.new_page(viewport={"width": 1280, "height": 770})
        page.goto((root / "demo/index.html").as_uri())
        for case, status in [("clean", "PASS"), ("flagged", "REVIEW"), ("weights", "PASS")]:
            page.locator("#" + case).click()
            assert page.locator("#status").inner_text() == status
            data = json.loads((root / "examples" / f"{case}.json").read_text(encoding="utf-8"))
            expected = json.loads(
                (root / "examples" / f"{case}.report.json").read_text(encoding="utf-8")
            )
            assert page.evaluate("(x)=>window.analyze(x)", data) == expected
        page.locator("#clean").click()
        if os.environ.get("RENDER_SCREENSHOT"):
            page.screenshot(path=str(root / "assets/browser.png"), full_page=True)
        page.set_viewport_size({"width": 400, "height": 860})
        assert page.evaluate("document.documentElement.scrollWidth<=window.innerWidth")
        page.locator("#input").fill("{")
        page.locator("#run").click()
        assert page.locator("#status").inner_text() == "INVALID INPUT"
        browser.close()
    print("3 parity cases, invalid-input and mobile overflow checks passed")


if __name__ == "__main__":
    main()
