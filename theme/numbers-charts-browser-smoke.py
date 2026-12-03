#!/usr/bin/env python3
"""Actual learner flows: arithmetic, chart origin, counter direction, quality and exports."""
from pathlib import Path
from importlib.util import spec_from_file_location,module_from_spec
from playwright.sync_api import sync_playwright,expect
ROOT=Path(__file__).resolve().parent.parent
spec=spec_from_file_location('number_course',ROOT/'theme/publish-numbers-charts.py');course=module_from_spec(spec);spec.loader.exec_module(course)
BASE='http://127.0.0.1:8765/manzo-ai/'
def main():
 with sync_playwright() as pw:
  browser=pw.chromium.launch()
  for lang,route in course.ROUTES.items():
   t=course.load(lang);c=course.load(lang,True)
   for width in (1440,390):
    page=browser.new_page(viewport={'width':width,'height':900});errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
    page.goto(BASE+route+'/',wait_until='load')
    assert page.locator('.dc-unit').count()==6
    page.locator('[data-nc-unit="unit-3"]').first.click();expect(page.locator('#unit-3')).to_have_attribute('open','')
    for i,value in enumerate(['75','15','25','6,3','20','83,33']):page.locator('#nc-q'+str(i)).fill(value)
    page.locator('#nc-check').click();expect(page.locator('#nc-score')).to_contain_text('6 / 6')
    page.locator('#nc-q3').fill('7,5');expect(page.locator('#nc-score')).to_have_text('')
    page.locator('#nc-check').click();expect(page.locator('#nc-score')).to_contain_text('5 / 6');expect(page.locator('#nc-q3')).to_have_attribute('aria-invalid','true')
    page.locator('#nc-baseline').select_option('55');expect(page.locator('#nc-chart-note')).to_have_text(t['ui']['chartNotes'][1]);expect(page.locator('#nc-axis-start')).to_have_text('55%')
    # Width transitions are intentional: wait for the observable visual result.
    page.wait_for_function("() => { const a=document.querySelector('#nc-bar-a').getBoundingClientRect().width, b=document.querySelector('#nc-bar-b').getBoundingClientRect().width; return a>0 && Math.abs(b/a-4)<0.05; }")
    assert page.locator('#nc-bar-b').evaluate('(el)=>el.getBoundingClientRect().width')/page.locator('#nc-bar-a').evaluate('(el)=>el.getBoundingClientRect().width')>3.9
    page.locator('#nc-baseline').select_option('0');expect(page.locator('#nc-chart-note')).to_have_text(t['ui']['chartNotes'][0])
    page.locator('#nc-conclusion').fill('My conclusion <literal> è ñ')
    with page.expect_download() as downloaded:page.locator('#nc-export').click()
    assert 'My conclusion <literal> è ñ' in Path(downloaded.value.path()).read_text()
    assert page.evaluate('document.documentElement.scrollWidth <= innerWidth+2')
    page.goto(BASE+route+'/'+course.SLUGS[lang]+'/',wait_until='load')
    assert page.locator('#tools article').count()==6
    assert page.locator('#language li a').count()==3
    page.locator('#cr-compare').click();expect(page.locator('#cr-result')).to_have_text(c['ui']['invalid'])
    for key,_ in c['fields']:
     if key not in ('unit','mode'):page.locator('#cr-'+key).fill('Same task / context '+key)
    for run,before,after in [('a','100','92'),('b','92','87')]:
     page.locator('#cr-'+run+'-material').fill('Plain text, same source')
     page.locator('#cr-'+run+'-before').fill(before);page.locator('#cr-'+run+'-after').fill(after)
    page.locator('#cr-same').check();page.locator('#cr-compare').click();expect(page.locator('#cr-result')).to_contain_text(c['ui']['pending'])
    for run in ('a','b'):
     for i in range(3):page.locator('#cr-'+run+'-q'+str(i)).select_option('pass')
    page.locator('#cr-compare').click();expect(page.locator('#cr-result')).to_contain_text(c['ui']['qualityPass']);expect(page.locator('#cr-result')).to_contain_text('37')
    page.locator('#cr-b-q1').select_option('fail');expect(page.locator('#cr-result')).to_have_text('');page.locator('#cr-compare').click();expect(page.locator('#cr-result')).to_contain_text(c['ui']['qualityFail'])
    page.locator('#cr-unit').select_option('quota');page.locator('#cr-compare').click();expect(page.locator('#cr-result')).to_contain_text(c['ui']['quota'])
    page.locator('#cr-b-after').fill('95');page.locator('#cr-compare').click();expect(page.locator('#cr-result')).to_have_text(c['ui']['reset'])
    page.locator('#cr-notes').fill('Current state <literal> è ñ')
    with page.expect_download() as downloaded:page.locator('#cr-export').click()
    md=Path(downloaded.value.path()).read_text();assert 'Current state <literal> è ñ' in md and c['ui']['reset'] in md
    page.locator('#cr-mode').select_option('used');page.locator('#cr-unit').select_option('credits')
    for run,before,after in [('a','0','8'),('b','8','13')]:page.locator('#cr-'+run+'-before').fill(before);page.locator('#cr-'+run+'-after').fill(after)
    page.locator('#cr-compare').click();expect(page.locator('#cr-result')).to_contain_text('37')
    page.locator('#cr-a-after').fill('0');page.locator('#cr-compare').click();expect(page.locator('#cr-result')).to_contain_text(c['ui']['zeroA'])
    assert page.evaluate('document.documentElement.scrollWidth <= innerWidth+2');assert not errors,errors
    page.close()
   for credit in (False,True):
    page=browser.new_page(java_script_enabled=False);page.goto(BASE+route+('/'+course.SLUGS[lang] if credit else '')+'/')
    assert page.locator('noscript').is_visible()
    expect(page.locator('#cr-fields' if credit else '#nc-fields')).to_have_attribute('disabled','')
    expect(page.locator('#cr-compare' if credit else '#nc-check')).to_be_disabled();page.close()
  browser.close()
 print('PASS data/usage IT/EN/ES desktop/mobile: lessons, chart, arithmetic, direction/reset/zero guards, quality, actual exports and no-JS')
if __name__=='__main__':main()
