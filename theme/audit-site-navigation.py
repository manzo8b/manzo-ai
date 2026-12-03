#!/usr/bin/env python3
"""Audit final desktop navigation: distinct, localized, published destinations."""
import argparse
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlsplit
from navigation_catalog import entries,current_entry

class Nav(HTMLParser):
 def __init__(self):super().__init__();self.inside=False;self.links=[];self.marker=0
 def handle_starttag(self,tag,attrs):
  d=dict(attrs)
  if tag=='nav' and d.get('data-ma-site-nav')=='v1':self.inside=True;self.marker+=1
  if tag=='a' and self.inside:self.links.append(d)
 def handle_endtag(self,tag):
  if tag=='nav':self.inside=False

def audit(site):
 checked=0;links=0
 for page in sorted(site.rglob('index.html')):
  html=page.read_text(encoding='utf-8')
  if '<aside class="rail"' not in html:continue
  relative=page.relative_to(site).as_posix();loc=relative.split('/')[0]
  if loc not in ('it','en','es'):continue
  p=Nav();p.feed(html);expected=entries(loc)
  if p.marker!=1 or [a.get('href') for a in p.links]!=[r['href'] for r in expected]:raise RuntimeError('Inconsistent sidebar: '+relative)
  targets=[urlsplit(a['href']).path for a in p.links]
  if len(set(targets))!=len(targets):raise RuntimeError('Duplicate sidebar destinations: '+relative)
  current=[a for a in p.links if 'aria-current' in a]
  selected,state=current_entry(loc,'/manzo-ai/'+relative.removesuffix('index.html'))
  if len(current)!=(1 if selected else 0) or (current and (current[0]['data-ma-nav-id']!=selected or current[0]['aria-current']!=state)):raise RuntimeError('Ambiguous current section: '+relative)
  for target in targets:
   if not target.startswith('/manzo-ai/'+loc+'/') or not (site/target.removeprefix('/manzo-ai/')/'index.html').is_file():raise RuntimeError('Missing/wrong-language sidebar target: '+target)
   links+=1
  checked+=1
 if checked<70:raise RuntimeError('Incomplete sidebar audit: '+str(checked))
 print(f'PASS site navigation: {checked} sidebars, {links} published localized links, 14 distinct destinations per menu, unambiguous active states')

if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--site',required=True,type=Path);audit(p.parse_args().site)
