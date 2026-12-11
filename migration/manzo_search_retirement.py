"""Fail-closed legacy migration coverage. Do not index redirect destinations on the old host."""
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlsplit
import concurrent.futures
import json
import re
import subprocess
import xml.etree.ElementTree as ET

OLD = "https://manzo8b.github.io/manzo-ai/"
NEW = "https://marcelojfc.github.io/manzo-ai/"
NS = "{http://www.sitemaps.org/schemas/sitemap/0.9}"
SITEMAPS = ("sitemap.xml", "sitemap-index.xml", "sitemap-common.xml", "sitemap-it.xml", "sitemap-en.xml", "sitemap-es.xml")
NEW_ROUTES = {
    f"{loc}/{segment}/{route}/"
    for loc,segment,enterprise in (("it","formazione","sistema-nervoso-impresa"),("en","learning","enterprise-nervous-system"),("es","formacion","sistema-nervioso-empresa"))
    for route in ["human-intelligence-lab",enterprise,*[enterprise+f"/unita{i:02}" for i in range(1,5)]]
}

class Page(HTMLParser):
    def __init__(self, html):
        super().__init__(convert_charrefs=True)
        self.lang="";self.canonical=[];self.refresh=[];self.noindex=False
        self.h1=[];self.in_h1=False
        self.feed(html)
    def handle_starttag(self,tag,attributes):
        a=dict(attributes)
        if tag=="html":self.lang=a.get("lang","")
        if tag=="h1":self.in_h1=True
        if tag=="link" and a.get("rel")=="canonical":self.canonical.append(a.get("href",""))
        if tag=="meta":
            if a.get("name","").lower() in ("robots","googlebot") and "noindex" in a.get("content","").lower():self.noindex=True
            if a.get("http-equiv","").lower()=="refresh":self.refresh.append(a.get("content",""))
    def handle_endtag(self,tag):
        if tag=="h1":self.in_h1=False
    def handle_data(self,data):
        if self.in_h1:self.h1.append(data)
    @property
    def heading(self):return " ".join(" ".join(self.h1).split())

def path_for(site, url, base):
    if not url.startswith(base):raise ValueError("Unexpected route: "+url)
    return site / url[len(base):] / "index.html"

def public_inventory(site):
    result={};private={}
    for path in sorted(site.rglob("index.html")):
        relative=path.parent.relative_to(site).as_posix()
        url=OLD+("" if relative=="." else relative+"/")
        raw=path.read_bytes()
        page=Page(raw.decode("utf-8"))
        if page.noindex:private[url]=raw
        else:result[url]=page
    return result,private

def preflight(site,rows,verify_targets):
    public,private=public_inventory(site)
    mapping={r["old_url"]:r["new_url"] for r in rows}
    if set(mapping)!=set(public):
        raise RuntimeError("Legacy public coverage mismatch: "+json.dumps({"unmapped":sorted(set(public)-set(mapping)),"not_public":sorted(set(mapping)-set(public))}))
    if any(v!=NEW+k[len(OLD):] for k,v in mapping.items()):
        raise RuntimeError("Non-equivalent path in legacy migration")
    old_sitemap={e.text for e in ET.parse(site/"sitemap.xml").findall(".//"+NS+"loc")}
    if old_sitemap!=set(public):raise RuntimeError("Legacy sitemap differs from public inventory before overlay")
    # These 18 formerly unredirected pages must have a real, indexable, canonical
    # counterpart of the same language and heading. The old course content may
    # differ in UI; match the released pedagogical route and title, not a byte hash.
    if not {OLD+x for x in NEW_ROUTES}<=set(public):raise RuntimeError("Missing new-route coverage")
    if verify_targets:
        def check(relative):
            url=NEW+relative
            r=subprocess.run(["curl","-fsSL","--max-time","25",url],capture_output=True,text=True)
            if r.returncode:return url
            target=Page(r.stdout);source=public[OLD+relative]
            if target.noindex or target.refresh or target.canonical!=[url] or target.lang!=source.lang or target.heading!=source.heading:return url
        with concurrent.futures.ThreadPoolExecutor(max_workers=6) as pool:
            failures=[v for v in pool.map(check,sorted(NEW_ROUTES)) if v]
        if failures:raise RuntimeError("Public counterpart mismatch: "+json.dumps(failures))
    return mapping,private

def retire(site,mapping,private):
    for url,target in mapping.items():
        page=Page(path_for(site,url,OLD).read_text(encoding="utf-8"))
        if page.canonical!=[target] or page.refresh!=["0;url="+target]:
            raise RuntimeError("Incorrect redirect: "+url)
    for url,raw in private.items():
        if path_for(site,url,OLD).read_bytes()!=raw:
            raise RuntimeError("Private page changed: "+url)
    removed=[]
    for name in SITEMAPS:
        p=site/name
        if p.is_file():p.unlink();removed.append(name)
    if list(site.glob("sitemap*.xml")):
        raise RuntimeError("Unexpected sitemap remaining at legacy project root")
    # Project-path robots.txt is not host-root robots.txt. Preserve rules; remove
    # only stale old-domain Sitemap directives, not crawler access.
    robots=site/"robots.txt"
    if robots.is_file():
        raw=robots.read_text(encoding="utf-8")
        raw=re.sub(r"(?mi)^Sitemap:\s*https://manzo8b\.github\.io/manzo-ai/[^\r\n]*\r?\n?","",raw)
        robots.write_text(raw,encoding="utf-8")
    return {"public_redirects":len(mapping),"private_preserved":len(private),"old_sitemaps_removed":removed}
