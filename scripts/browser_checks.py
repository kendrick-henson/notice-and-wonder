"""Browser checks for core portfolio pages. Run with Playwright and axe-core."""
from pathlib import Path
from playwright.sync_api import sync_playwright
import json

ROOT = Path(__file__).resolve().parents[1]
PAGES = ["index.html", "about/index.html", "contact/index.html", "collections/index.html"] + [
    f"collections/{slug}/index.html" for slug in ("earth", "urban", "moments", "closer-looks")
]
errors = []
with sync_playwright() as p:
    browser = p.chromium.launch()
    for width, height, touch in [(1440,900,False),(390,844,True),(320,720,True)]:
        context = browser.new_context(viewport={"width":width,"height":height}, has_touch=touch, is_mobile=touch, reduced_motion="reduce")
        page = context.new_page()
        for path in PAGES:
            page.goto("http://127.0.0.1:8000/" + path)
            page.evaluate("document.fonts.ready")
            prefix = f"{width}px {path}"
            if page.locator("h1").count()!=1:
                errors.append(prefix+": expected one h1")
            if page.evaluate("document.documentElement.scrollWidth > innerWidth + 1"):
                errors.append(prefix+": horizontal overflow")
            if page.locator("img:not([alt]), img[alt=''], img[alt*='description pending']").count():
                errors.append(prefix+": missing photograph description")
            page.keyboard.press("Tab")
            if page.evaluate("document.activeElement.className") != "skip":
                errors.append(prefix+": skip link not first")
            page.keyboard.press("Enter")
            if page.evaluate("document.activeElement.id") != "main":
                errors.append(prefix+": skip link did not focus main")
            cards=page.locator(".collection")
            if cards.count():
                for i in range(cards.count()):
                    card=cards.nth(i)
                    overlay=card.locator(".collection-overlay")
                    if not touch:
                        card.focus()
                    if float(overlay.evaluate("(e)=>getComputedStyle(e).opacity")) < .99:
                        errors.append(prefix+": collection overlay not visible")
            page.add_script_tag(path=str(ROOT / "node_modules/axe-core/axe.min.js"))
            result=page.evaluate("async () => await axe.run({runOnly:{type:'tag',values:['wcag2a','wcag2aa','wcag21a','wcag21aa']}})")
            for v in result["violations"]:
                errors.append(prefix+": "+v["id"]+" "+json.dumps([n["target"] for n in v["nodes"]]))
            print(prefix, "checked", flush=True)
        context.close()
    browser.close()
print("\n".join(errors) if errors else "All browser checks passed.")
raise SystemExit(bool(errors))
