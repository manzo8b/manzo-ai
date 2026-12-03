#!/usr/bin/env python3
"""One unique menu shared between static desktop and responsive drawer."""
from playwright.sync_api import sync_playwright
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
   page.set_viewport_size({'width':390,'height':844});page.locator('.manzo-mobile-toggle').click()
   drawer=page.locator('.manzo-mobile-navlink')
   assert drawer.evaluate_all('(links)=>links.map(a=>a.getAttribute("href"))')==expected[1:]
   assert page.locator('.manzo-mobile-navlink[aria-current]').count()==1
   page.keyboard.press('Escape');assert page.locator('.manzo-mobile-toggle').get_attribute('aria-expanded')=='false'
   assert page.evaluate('document.documentElement.scrollWidth <= innerWidth+2')
   page.close()
  browser.close()
 print('PASS navigation IT/EN/ES: 14 unique desktop destinations, same mobile sections, current location, Escape and no overflow')

if __name__=='__main__':main()
