"""Static German surface checks; do not claim a browser or linguistic proof."""
import hashlib
from html.parser import HTMLParser
from pathlib import Path
import re
import json
import unittest
from urllib.parse import urlparse
ROOT=Path(__file__).resolve().parents[1]
PAGES=tuple(p for p in ROOT.rglob('*-de.html') if 'Archive' not in p.parts)
class Page(HTMLParser):
    def __init__(self,path):
        super().__init__(convert_charrefs=True); self.ids=[];self.hrefs=[];self.lang=None
        self.feed(path.read_text(encoding="utf-8"))
    def handle_starttag(self,tag,attrs):
        a=dict(attrs)
        if tag=="html":self.lang=a.get("lang")
        if "id" in a:self.ids.append(a["id"])
        if tag=="a" and "href" in a:self.hrefs.append(a["href"])
class WebsiteGermanTests(unittest.TestCase):
    def test_existing_german_pages(self):
        self.assertEqual(len(PAGES),14)
        for p in PAGES:
            h=Page(p);self.assertEqual(h.lang,"de",str(p))
            self.assertEqual(len(h.ids),len(set(h.ids)),str(p))
    def test_local_html_links_and_anchors(self):
        for p in PAGES:
            h=Page(p)
            for href in h.hrefs:
                u=urlparse(href)
                if u.scheme or u.netloc:continue
                if not u.path:
                    if u.fragment:self.assertIn(u.fragment,h.ids,(str(p),href))
                elif u.path.endswith(".html"):
                    target=(ROOT/u.path.lstrip("/") if u.path.startswith("/") else p.parent/u.path)
                    self.assertTrue(target.is_file(),(str(p),href))
    def test_restored_sections(self):
        h=Page(ROOT/"decision-model-de.html")
        for id in ["problem","model","graph","functions","flow","repo","practice","principles"]:self.assertIn(id,h.ids)
    def test_bilingual_integrated_surface(self):
        for name in ("industrymodel.html","industrymodel-de.html"):
            p=ROOT/name;h=Page(p);self.assertIn("iddt-001",h.ids)
            self.assertIn('src="assets/iddt-001.js"',p.read_text())
            for path in ["ds_001","dc_001","iddt_001","george_iddt_001"]:
                self.assertIn("docs/"+path+"/reference.json",h.hrefs)
    def test_reference_byte_pins(self):
        text=(ROOT/"assets/iddt-001.js").read_text()
        pins=json.loads(re.search(r'const pins=(\{[^\n]+\});',text).group(1))
        self.assertEqual(len(pins),4)
        for name,digest in pins.items():self.assertEqual(hashlib.sha256((ROOT/name).read_bytes()).hexdigest(),digest)
if __name__=="__main__":unittest.main()
