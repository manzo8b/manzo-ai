from pathlib import Path
import json, sys
from playwright.sync_api import sync_playwright
root=Path(sys.argv[1]).resolve()
with sync_playwright() as pw:
    browser=pw.chromium.launch(headless=True)
    for lang,n in [("it",n) for n in range(1,5)]+[("en",1),("es",1)]:
        page=browser.new_page(viewport={"width":390,"height":900},accept_downloads=True)
        errors=[];page.on("pageerror",lambda e: errors.append(str(e)))
        page.goto(((root if lang=="it" else root/lang)/f"unita{n:02}"/"index.html").as_uri())
        assert page.locator("html").get_attribute("lang")==lang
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
        if n==1:
            assert obj["calculation"]["expected"]==648 and obj["calculation"]["difference"]==152
            for role,request,marker in [("warehouse","revenue",{"it":"NEGATO","en":"DENIED","es":"DENEGADO"}[lang]),("finance","date",{"it":"ASTENSIONE","en":"ABSTENTION","es":"ABSTENCIÓN"}[lang]),("finance","write",{"it":"BLOCCATO","en":"BLOCKED","es":"BLOQUEADO"}[lang])]:
                page.locator("#role").select_option(role)
                page.locator("#request").select_option(request)
                page.locator("#run").click()
                assert marker in page.locator("#result").inner_text()
            for i,answer in enumerate((1,1,2,0,2,0,1,2,0,1)):
                page.locator(f'input[name=q{i}][value="{answer}"]').check()
            page.locator("#score").click()
            assert "10/10" in page.locator("#quizscore").inner_text()
            letters=page.locator("#crossword input[data-letter]")
            for el in letters.all():el.fill(el.get_attribute("data-letter"))
            page.locator("#checkcross").click()
            assert f"{letters.count()}/{letters.count()}" in page.locator("#crossstatus").inner_text()
            assert page.locator(".enx-languages a").count()==3
            if lang!="it":assert obj["locale"]==lang
        assert not errors,errors
        print(f"U{n} {lang}: interactive smoke PASS")
        page.close()
    browser.close()
