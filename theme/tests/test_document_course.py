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
  source=ROOT/'theme/publish-home-magic-v2.py'
  node=next(n for n in ast.parse(source.read_text()).body if isinstance(n,ast.FunctionDef) and n.name=='magic_box')
  actual=hashlib.sha256(ast.dump(node,include_attributes=False).encode()).hexdigest()
  # Hash of the Scatola artwork function from the published 7587ce6 release.
  self.assertEqual(actual,"91c7361078ea885e31522286e1233c258f99ae5d7b11983c22a0aa404cdd5b38")

if __name__=='__main__':unittest.main()
