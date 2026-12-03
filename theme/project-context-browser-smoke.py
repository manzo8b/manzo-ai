#!/usr/bin/env python3
"""Real file export/import, safe rejection and handover content in three locales."""
import json
from pathlib import Path
from playwright.sync_api import sync_playwright,expect
from importlib.util import spec_from_file_location,module_from_spec
ROOT=Path(__file__).resolve().parent.parent
spec=spec_from_file_location('context_course',ROOT/'theme/publish-project-context.py');course=module_from_spec(spec);spec.loader.exec_module(course)
BASE='http://127.0.0.1:8765/manzo-ai/'

def main():
 with sync_playwright() as pw:
  browser=pw.chromium.launch()
  for locale,route in course.ROUTES.items():
   t=course.load(locale)
   for width in (1440,390):
    page=browser.new_page(viewport={'width':width,'height':900});errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
    page.goto(BASE+route+'/',wait_until='load')
    assert page.locator('.dc-unit').count()==6
    assert page.locator('.dc-document').count()==3
    assert page.locator('.manzo-mobile-bar').count()==0
    assert page.locator('#pc-undo').is_hidden()
    page.locator('[data-pc-unit="unit-3"]').first.click();assert page.locator('#unit-3').get_attribute('open') is not None
    page.locator('#pc-check').click();assert '0 / 12' in page.locator('#pc-status').inner_text()
    for key in t['fieldIds']:page.locator('#pc-'+key).fill(t['example'][key])
    page.locator('#pc-check').click();assert t['ui']['complete'] in page.locator('#pc-status').inner_text()
    with page.expect_download() as downloaded:page.locator('#pc-json').click()
    saved=Path(downloaded.value.path()).read_bytes();assert json.loads(saved)['fields']==t['example']
    with page.expect_download() as md:page.locator('#pc-md').click()
    assert t['example']['goal'] in Path(md.value.path()).read_text()
    page.locator('#pc-goal').fill('Before import')
    page.locator('#pc-file').set_input_files({'name':'project.json','mimeType':'application/json','buffer':saved})
    expect(page.locator('#pc-status')).to_have_text(t['ui']['imported'])
    expect(page.locator('#pc-goal')).to_have_value(t['example']['goal'])
    page.locator('#pc-undo').click();expect(page.locator('#pc-goal')).to_have_value('Before import')
    for bad in (b'{"format":"wrong"}',b'x'*100001):
     page.locator('#pc-goal').fill('Before import')
     page.locator('#pc-file').set_input_files({'name':'invalid.json','mimeType':'application/json','buffer':bad})
     expect(page.locator('#pc-status')).to_have_text(t['ui']['importError'])
     expect(page.locator('#pc-goal')).to_have_value('Before import')
    assert page.evaluate('document.documentElement.scrollWidth <= innerWidth+2')
    assert not errors,errors
    page.close()
   page=browser.new_page(java_script_enabled=False);page.goto(BASE+route+'/')
   assert page.locator('.dc-unit').count()==6;assert page.locator('.pc-example').count()==1;page.close()
  browser.close()
 print('PASS project context IT/EN/ES: lessons, portable files, import, undo, invalid-file preservation, mobile and no-JS')

if __name__=='__main__':main()
