#!/usr/bin/env python3
"""Add mobile navigation assets to the final MANZO AI GitHub Pages build.
The original ZIP remains immutable; work after editorial and SEO overlays.
"""
from __future__ import annotations

import argparse
import hashlib
from pathlib import Path
import re
import shutil
from navigation_catalog import render as render_navigation

CLOSE = re.compile(r"</head\s*>", re.IGNORECASE)
MARKER = 'data-manzo-nav-overlay="1"'

def publish(site: Path, theme: Path, verify_only: bool = False):
    assets = site / 'assets'
    css = theme / 'mobile-nav.css'
    js = theme / 'mobile-nav.js'
    site_css=theme/'site-navigation.css'
    if not css.is_file() or not js.is_file():
        raise RuntimeError('Missing navigation assets')
    if not verify_only:
        assets.mkdir(parents=True, exist_ok=True)
        shutil.copy2(css, assets/css.name)
        shutil.copy2(js, assets/js.name)
        shutil.copy2(site_css,assets/site_css.name)
    for filename, source in [('mobile-nav.css',css),('mobile-nav.js',js),('site-navigation.css',site_css)]:
        dest=assets/filename
        if not dest.is_file() or dest.read_bytes()!=source.read_bytes():
            raise RuntimeError(f'Navigation asset mismatch: {filename}')
    revision=hashlib.sha256(css.read_bytes()+js.read_bytes()+site_css.read_bytes()).hexdigest()[:12]
    tag=(f'<link data-manzo-nav-overlay="1" rel="stylesheet" '
         f'href="/manzo-ai/assets/mobile-nav.css?v={revision}">'
         f'<script src="/manzo-ai/assets/mobile-nav.js?v={revision}" defer></script>')
    tag+=f'<link data-ma-site-nav-assets="v1" rel="stylesheet" href="/manzo-ai/assets/site-navigation.css?v={revision}">'
    pages=sorted(site.rglob('index.html'))
    if len(pages)<82:
        raise RuntimeError(f'Incomplete MANZO AI site: {len(pages)} HTML pages')
    for page in pages:
        html=page.read_text(encoding='utf-8')
        if verify_only:
            if html.count(MARKER)!=1 or f'mobile-nav.js?v={revision}' not in html:
                raise RuntimeError(f'Mobile navigation missing/duplicated: {page}')
            continue
        if MARKER in html:
            raise RuntimeError(f'Duplicate mobile enhancement: {page}')
        closing=CLOSE.search(html)
        if not closing:
            raise RuntimeError(f'HTML head missing: {page}')
        html=html[:closing.start()]+tag+html[closing.start():]
        page.write_text(html,encoding='utf-8')
    for rel in ('index.html','it/index.html','es/index.html','en/index.html',
                'it/academy/index.html','it/risorse/index.html',
                'it/video-e-slide/prompt-engineering/index.html'):
        if not (site/rel).is_file():
            raise RuntimeError('Required navigation page missing: '+rel)
    print(f'MANZO AI navigation: {len(pages)} HTML pages, portal /manzo-ai/, IT/ES/EN, verified={verify_only}')

def publish_sidebars(site):
    # Final assembly only: legacy course publishers count links outside the main.
    # Render after all Home/catalog publishers, retaining the existing shell.
    for page in sorted(site.rglob('index.html')):
        html=page.read_text(encoding='utf-8');relative=page.relative_to(site).as_posix();locale=relative.split('/')[0]
        if locale not in ('it','en','es'):continue
        path='/manzo-ai/'+relative.removesuffix('index.html')
        rail=re.search(r'<aside\b[^>]*\bclass="rail"[^>]*>.*?</aside>',html,re.S)
        if rail:
            original=rail.group()
            updated=re.sub(r'<nav\b[^>]*>.*?</nav>',render_navigation(locale,path),original,count=1,flags=re.S)
            page.write_text(html[:rail.start()]+updated+html[rail.end():],encoding='utf-8')
    from importlib.util import spec_from_file_location,module_from_spec
    spec=spec_from_file_location('nav_audit',Path(__file__).with_name('audit-site-navigation.py'));audit=module_from_spec(spec);spec.loader.exec_module(audit);audit.audit(site)

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--site',required=True,type=Path)
    p.add_argument('--theme',default=Path(__file__).resolve().parent,type=Path)
    p.add_argument('--verify-only',action='store_true')
    p.add_argument('--sidebar-only',action='store_true')
    a=p.parse_args()
    publish_sidebars(a.site) if a.sidebar_only else publish(a.site,a.theme,a.verify_only)
