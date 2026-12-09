from pathlib import Path
import json, sys
from playwright.sync_api import sync_playwright
root=Path(sys.argv[1]).resolve()
with sync_playwright() as pw:
    browser=pw.chromium.launch(headless=True)
    for n in range(1,5):
        page=browser.new_page(viewport={"width":390,"height":900},accept_downloads=True)
        errors=[];page.on("pageerror",lambda e: errors.append(str(e)))
        page.goto((root/f"unita{n:02}"/"index.html").as_uri())
        assert page.locator(".ps-reading").count()==6
        assert page.locator("#mappe svg").count()==4
        assert page.locator("#quiz fieldset").count()==10
        assert page.locator("#crossword input[data-letter]").count()>20
        page.locator(".ps-toc-card").nth(1).click()
        assert page.locator("#reading-2 details").get_attribute("open") is not None
        page.locator("#reading-2 .enx-read").check()
        assert page.locator("#enx-progress").inner_text()=="1 / 6"
        page.locator("#run").click()
        page.locator("#score").click()
        page.locator("#checkcross").click()
        for width in (390,768,1440):
            page.set_viewport_size({"width":width,"height":900})
            assert page.evaluate("document.documentElement.scrollWidth <= innerWidth+1"), (f"U{n}: overflow {width}",page.evaluate("Array.from(document.querySelectorAll('body *')).filter(e => e.getBoundingClientRect().right > innerWidth+1 && e.offsetWidth > 0).slice(0,20).map(e => [e.tagName,e.className?.baseVal ?? e.className,Math.round(e.getBoundingClientRect().right)])"))
        with page.expect_download() as downloaded:
            page.locator("#export").click()
        obj=json.loads(Path(downloaded.value.path()).read_text())
        assert obj["unit"]==n and obj["simulation"] is True
        assert not errors,errors
        print(f"U{n}: interactive smoke PASS")
        page.close()
    browser.close()
