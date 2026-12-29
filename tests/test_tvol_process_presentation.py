"""Static presentation contract; no runtime decisions or factory connection."""
from pathlib import Path
import re
import unittest

ROOT = Path(__file__).resolve().parents[1]

class TVOLPresentationTests(unittest.TestCase):
    def test_bilingual_process_first_and_same_stations(self):
        for file in ('industrymodel.html', 'industrymodel-de.html'):
            page = (ROOT / file).read_text()
            with self.subTest(file=file):
                process = page.split('id="production-process"', 1)[1].split('</section>', 1)[0]
                self.assertLess(page.index('id="production-process"'), page.index('id="industrial-decision-architecture"'))
                self.assertEqual(re.findall(r'class="biw-op">(.*?)</span>', process),
                    ['OP00','OP10','OP20','OP30 · Q1','OP40','OP50','OP60','OP70A','OP70B','OP80 · Q2','OP90'])
                self.assertEqual(process.count('class="biw-node biw-gate"'),2)
                self.assertIn('biw-primary',process)
                self.assertIn('biw-alt',process)
                self.assertIn('WM-001',process)
                self.assertIn('v0.1',process)
                self.assertEqual(len(re.findall(r'id="production-process"',page)),1)
                for key in ('cdd-001','wm-001','iddt-001'):
                    self.assertIn(f'id="{key}"',page)

    def test_german_presentation_boundaries(self):
        page=(ROOT/'industrymodel-de.html').read_text()
        for text in ('Festigkeit lässt sich nicht durch bloße Sichtprüfung belegen',
                     'keine automatische Freigabe','Entscheidungsbestand','Stationäre Falzstation','Rollfalzen'):
            self.assertIn(text,page)
        for text in ('Simulated Reality','World Model','Decision Layer','CWD pattern','Open System Status','Nachvollziehbarkeitierbarkeit'):
            self.assertNotIn(text,page)

    def test_navigation_opens_process_not_cdd(self):
        for file in ('index.html','index-de.html','virtauto-os.html','virtauto-os-de.html'):
            page=(ROOT/file).read_text()
            self.assertNotRegex(page,r'industrymodel(?:-de)?\.html#cdd-001"[^>]*>(?:Industry Model|Branchenmodell|Explore Industry Model|Branchenmodell öffnen)</a>')
        self.assertIn('industrymodel-de.html#cdd-001',(ROOT/'decision-model-de.html').read_text())
