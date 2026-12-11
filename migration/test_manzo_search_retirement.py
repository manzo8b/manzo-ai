import tempfile
import unittest
from pathlib import Path
import xml.etree.ElementTree as ET
from generate_redirects import document,load_rows
from manzo_search_retirement import OLD,NEW,NEW_ROUTES,NS,preflight,retire,path_for

class RetirementTests(unittest.TestCase):
    def make(self,site):
        rows=load_rows(Path(__file__).with_name("redirect-map.csv"))
        rows=[r for r in rows if r["old_url"].startswith(OLD)]
        self.assertEqual(len(rows),165)
        self.assertEqual(len(NEW_ROUTES),18)
        root=ET.Element(NS+"urlset")
        for r in rows:
            url=r["old_url"];path=path_for(site,url,OLD);path.parent.mkdir(parents=True,exist_ok=True)
            path.write_text('<html lang="it"><head><link rel="canonical" href="'+url+'"></head><h1>Test</h1></html>')
            ET.SubElement(ET.SubElement(root,NS+"url"),NS+"loc").text=url
        ET.ElementTree(root).write(site/"sitemap.xml")
        private=site/"it/private/index.html";private.parent.mkdir(parents=True)
        private.write_text('<meta name="robots" content="noindex,follow"><h1>Private</h1>')
        (site/"robots.txt").write_text("User-agent: *\nAllow: /\nSitemap: "+OLD+"sitemap.xml\n")
        return rows
    def test_complete_retirement(self):
        with tempfile.TemporaryDirectory() as tmp:
            site=Path(tmp);rows=self.make(site);mapping,private=preflight(site,rows,False)
            for url,target in mapping.items():path_for(site,url,OLD).write_text(document(target))
            result=retire(site,mapping,private)
            self.assertEqual(result["public_redirects"],165);self.assertEqual(result["private_preserved"],1)
            self.assertFalse((site/"sitemap.xml").exists());self.assertNotIn("Sitemap:",(site/"robots.txt").read_text())
    def test_fail_closed_missing_route(self):
        with tempfile.TemporaryDirectory() as tmp:
            site=Path(tmp);rows=self.make(site)
            with self.assertRaisesRegex(RuntimeError,"coverage mismatch"):preflight(site,rows[:-1],False)
    def test_fail_closed_changed_private(self):
        with tempfile.TemporaryDirectory() as tmp:
            site=Path(tmp);rows=self.make(site);mapping,private=preflight(site,rows,False)
            for url,target in mapping.items():path_for(site,url,OLD).write_text(document(target))
            (site/"it/private/index.html").write_text("Changed")
            with self.assertRaisesRegex(RuntimeError,"Private page changed"):retire(site,mapping,private)
if __name__=="__main__":unittest.main()
