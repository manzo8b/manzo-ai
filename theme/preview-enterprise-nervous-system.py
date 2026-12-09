#!/usr/bin/env python3
"""Italian-only native-shell review build. NOT connected to production publisher.
The original local-only lab, quiz and crossword remain intact. Missing locales
are a hard release blocker; this tool intentionally does not generate EN/ES
fallback pages or register an Academy card.
"""
from pathlib import Path
from html import escape
import argparse, re, shutil
import markdown

ROOT=Path(__file__).resolve().parents[1]
SOURCE=ROOT/"editorial/learning/enterprise-nervous-system"
HEAD=re.compile(r"(?m)^## Lettura ([1-6]) · ([^\n]+)\n")
TOOLS=re.compile(r"(?m)^## Laboratorio[^\n]*\n")
def md(s):
    # Link bare URLs in the supplied editorial Markdown.
    s=re.sub(r'(?<![<(])https://[^\s<>]+',lambda m:"<"+m.group()+">",s)
    return markdown.markdown(s,extensions=["tables","fenced_code","sane_lists"])
def e(s): return escape(str(s),quote=True)
def source(unit):
    folder=SOURCE/f"unita{unit:02}"
    text=(folder/"it.md").read_text(encoding="utf-8")
    headings=list(HEAD.finditer(text)); tool=TOOLS.search(text)
    if [int(m.group(1)) for m in headings]!=list(range(1,7)) or not tool or tool.start()<=headings[-1].end():
        raise ValueError(f"U{unit}: editorial sections missing")
    intro=text.split("\n",1)[1][:headings[0].start()-text.index("\n")-1].strip()
    title=text.splitlines()[0].removeprefix("# ").strip()
    readings=[(m.group(2),text[m.end():(headings[i+1].start() if i<5 else tool.start())].strip()) for i,m in enumerate(headings)]
    if any(len(body)<900 for _,body in readings): raise ValueError("truncated reading")
    return title,intro,readings,text[tool.start():]
def activities(unit):
    raw=(SOURCE/f"unita{unit:02}"/"it-preview-source.html").read_text(encoding="utf-8")
    # These are known, repository-controlled static prototypes, not external input.
    start=raw.index('<section id="mappe">')
    finish=raw.index('</main>',start)
    markup=raw[start:finish]
    if any(markup.count(f'<section id="{x}">')!=1 for x in ("mappe","lab","quiz","crossword")):
        raise ValueError(f"U{unit}: missing interactive section")
    scripts=re.findall(r'<script>(.*?)</script>',raw,re.S)
    if len(scripts)!=1 or len(re.findall(r'<svg\b',markup))!=4:
        raise ValueError(f"U{unit}: interactive source incomplete")
    js=scripts[0]
    if unit==1:
        old="let data={version:'0.1',scenario:'simulato'"
        new="let data={unit:1,simulation:true,version:'0.1',scenario:'simulato'"
        if old in js:js=js.replace(old,new,1)
        elif new not in js:raise ValueError("U1 dossier envelope changed")
    css=raw.split("<style>",1)[1].split("</style>",1)[0]
    cols=re.findall(r'\.cross\s*\{[^}]*grid-template-columns:repeat\((\d+),',css)
    if not cols:raise ValueError(f"U{unit}: crossword geometry missing")
    return markup,js,int(cols[-1])
def render(unit,assets):
    title,intro,readings,toolkit=source(unit)
    interactive,js,cols=activities(unit)
    nav="".join(f'<a href="../unita{n:02}/"'+(' aria-current="page"' if n==unit else '')+f'>Unità {n:02}</a>' for n in range(1,5))
    toc="".join(f'<a class="ps-toc-card" href="#reading-{n}" data-enx-open="reading-{n}"><span class="ps-toc-count">Lettura {n}</span><strong>{e(title)}</strong><small>Apri la lettura ↗</small></a>' for n,(title,_) in enumerate(readings,1))
    panels="".join(f'<section class="ps-reading" id="reading-{n}"><details {"open" if n==1 else ""}><summary><span class="ps-reading-index">Lettura <em>{n} / 6</em></span><span class="ps-reading-title">{e(title)}</span><span class="ps-reading-toggle" aria-hidden="true">+</span></summary><div class="ps-reading-copy">{md(body)}<label class="ps-completion"><input type="checkbox" class="enx-read"> Lettura completata</label><a class="ps-back" href="#letture">Torna alle letture ↑</a></div></details></section>' for n,(title,body) in enumerate(readings,1))
    return f'''<!doctype html><html lang="it"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="robots" content="noindex,nofollow"><title>{e(title)} · MANZO AI · RC1</title>
<link rel="stylesheet" href="{assets}/prompt-vs-skill.css"><link rel="stylesheet" href="{assets}/final-two-courses.css"><link rel="stylesheet" href="{assets}/enterprise-preview.css"></head>
<body data-ma-prompt-skill="course-v1" data-enterprise-preview="it"><a class="ps-skip" href="#main">Vai al contenuto</a><header class="ps-topbar"><div class="ps-shell ps-topbar-row"><span class="ps-brand">MANZO<span>AI</span></span><nav aria-label="Navigazione unità">{nav}</nav></div></header>
<main id="main"><section class="ps-hero ft-hero"><div class="ps-shell"><p class="ps-eyebrow">MANZO AI / PROFESSIONAL SERIES</p><p class="ps-context">Il sistema nervoso dell'impresa · Unità {unit}/4 · 5 ore</p><h1>{e(title)}</h1><p class="ps-subtitle">Anteprima italiana RC1 · non pubblicata · dati simulati</p><a class="ps-main-cta" href="#letture">Inizia il percorso ↘</a></div></section>
<section class="ps-shell ft-overview"><div class="ft-markdown">{md(intro)}</div></section><section id="letture" class="ps-shell ps-guide"><h2>Le sei letture</h2><div class="ps-toc">{toc}</div><p id="enx-progress" role="status" aria-live="polite">0 / 6</p></section><div class="ps-shell ps-readings">{panels}</div>
<div class="ps-shell enx-activity" style="--enx-cross-cols:{cols}">{interactive}</div><section class="ps-shell ft-tools"><details><summary>Strumenti operativi, glossario e fonti</summary><div class="ft-markdown">{md(toolkit)}</div></details></section></main>
<footer class="ps-footer"><div class="ps-shell">MANZO AI · RC1 · Non pubblicata</div></footer><script>(()=>{{{js}}})();document.querySelectorAll('[data-enx-open]').forEach(a=>a.addEventListener('click',()=>{{document.getElementById(a.dataset.enxOpen).querySelector('details').open=true;}}));document.querySelectorAll('.enx-read').forEach(x=>x.addEventListener('change',()=>{{document.getElementById('enx-progress').textContent=document.querySelectorAll('.enx-read:checked').length+' / 6';}}));</script></body></html>'''
def run(out,assets_src):
    out=out.resolve()
    # Do not silently write into the production site.
    if out.name in {"_site","docs","public","dist"}:raise ValueError("review output only: choose a dedicated preview directory")
    assets=out/"assets";assets.mkdir(parents=True,exist_ok=True)
    for name in ("prompt-vs-skill.css","final-two-courses.css"):
        if not (assets_src/name).is_file():raise ValueError("missing native Academy style: "+name)
        shutil.copy2(assets_src/name,assets/name)
    shutil.copy2(ROOT/"theme/enterprise-preview.css",assets/"enterprise-preview.css")
    for n in range(1,5):
        d=out/f"unita{n:02}";d.mkdir(parents=True,exist_ok=True)
        page=render(n,"../assets")
        assert page.count('class="ps-reading"')==6
        assert page.count('<svg')==4
        assert 'noindex,nofollow' in page
        ids=re.findall(r'\sid="([^"]+)"',page)
        if len(set(ids))!=len(ids):raise ValueError(f"U{n}: duplicate HTML IDs")
        (d/"index.html").write_text(page,encoding="utf-8")
        print(f"U{n}: structural preview PASS")
    print("ITALIAN PREVIEW ONLY. Native browser QA, complete EN/ES, catalogue, capstone aggregation and release remain pending.")
if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("--preview-out",type=Path,required=True)
    p.add_argument("--academy-assets",type=Path,required=True)
    a=p.parse_args();run(a.preview_out,a.academy_assets)
