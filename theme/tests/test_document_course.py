import importlib.util
from pathlib import Path
import unittest

ROOT=Path(__file__).resolve().parents[2]
spec=importlib.util.spec_from_file_location('documents',ROOT/'theme/publish-document-course.py')
course=importlib.util.module_from_spec(spec);spec.loader.exec_module(course)

class DocumentCourseTests(unittest.TestCase):
 def test_language_and_assessment_parity(self):
  data=[course.load(loc) for loc in course.ROUTES]
  for t in data:
   self.assertEqual(set(t),set(data[0]))
   self.assertEqual(set(t['ui']),set(data[0]['ui']))
   self.assertEqual([c['source'] for c in t['claims']],['D1','D2','D1','D1','all','all'])
   self.assertEqual([d['id'] for d in t['documents']],['D1','D2','D3'])
   self.assertIn('24',t['documents'][0]['sections'][1][1])
   self.assertIn('18',t['documents'][1]['sections'][1][1])
   self.assertTrue(all(c['feedback'] and c['reference'] for c in t['claims']))
 def test_box_artwork_is_unchanged(self):
  import ast,hashlib
  source=(ROOT/'theme/publish-home-magic-v2.py').read_text(encoding='utf-8')
  node=next(n for n in ast.parse(source).body if isinstance(n,ast.FunctionDef) and n.name=='magic_box')
  # Hash source text: ast.dump formatting and fields vary across Python versions.
  actual=hashlib.sha256(ast.get_source_segment(source,node).encode()).hexdigest()
  # Hash of the Scatola artwork function from the published 7587ce6 release.
  self.assertEqual(actual,"9cae5e456826b75da8936e0cd9b1422f81e231351befe972bc7c84b7efb12aa9")

if __name__=='__main__':unittest.main()
