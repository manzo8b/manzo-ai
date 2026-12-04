#!/usr/bin/env python3
"""One unique menu shared between static desktop and responsive drawer."""
from playwright.sync_api import sync_playwright,expect
from navigation_catalog import entries
BASE='http://127.0.0.1:8765/manzo-ai/'

def main():
 with sync_playwright() as pw:
  browser=pw.chromium.launch()
  for locale,hub in (('it','academy'),('en','academy'),('es','academia')):
   expected=[row['href'] for row in entries(locale)]
   page=browser.new_page(viewport={'width':1440,'height':900})
   for route in (locale+'/',locale+'/'+hub+'/'):
    page.goto(BASE+route,wait_until='load')
    desktop=page.locator('[data-ma-site-nav] .nav-link')
    assert desktop.count()==14
    assert desktop.evaluate_all('(links)=>links.map(a=>a.getAttribute("href"))')==expected
    assert page.locator('[data-ma-site-nav] [aria-current]').count()==1
    if route==locale+'/':
     groups=page.locator('.ma-home-nav-group')
     assert groups.count()==4 and page.locator('.ma-home-nav-group[open]').count()==1
     assert len([link for link in desktop.all() if link.is_visible()])==4
     practice=groups.nth(1)
     assert practice.locator('.nav-link').first.is_hidden()
     practice.locator('summary').focus();page.keyboard.press('Enter')
     assert all(link.is_visible() for link in practice.locator('.nav-link').all())
     practice.locator('summary').press('Enter')
    else:assert all(link.is_visible() for link in desktop.all())
   page.set_viewport_size({'width':390,'height':844})
   for route in (locale+'/',locale+'/'+hub+'/'):
    page.goto(BASE+route,wait_until='load');page.locator('.manzo-mobile-toggle').click()
    expect(page.locator('.manzo-mobile-drawer')).to_be_visible()
    drawer=page.locator('.manzo-mobile-navlink')
    assert drawer.evaluate_all('(links)=>links.map(a=>a.getAttribute("href"))')==expected[1:]
    for group in page.locator('.manzo-mobile-group').all():
     if group.get_attribute('open') is None:group.locator('summary').click()
     expect(group).to_have_attribute('open','')
     for link in group.locator('.manzo-mobile-navlink').all():expect(link).to_be_visible()
    assert page.locator('.manzo-mobile-navlink[aria-current]').count()==(0 if route==locale+'/' else 1)
    page.keyboard.press('Escape');assert page.locator('.manzo-mobile-toggle').get_attribute('aria-expanded')=='false'
    assert page.evaluate('document.documentElement.scrollWidth <= innerWidth+2')
   page.close()
  browser.close()
 print('PASS navigation IT/EN/ES: compact Home with keyboard disclosure, all 14 destinations, matching mobile sections, current location, Escape and no overflow')

if __name__=='__main__':main()
