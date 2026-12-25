import sys,unittest,tempfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]; sys.path.insert(0,str(ROOT/"scripts"))
import i18n_audit,i18n_strings,i18n_build
class AuditTests(unittest.TestCase):
 def test_thirteen_pages(self):
  self.assertEqual(len(i18n_audit.PAGES),13); self.assertTrue(all(p.exists() for p in i18n_audit.PAGES))
 def test_arabic_values(self):
  t=i18n_audit.table_ar(); self.assertTrue(t)
  self.assertTrue(all(str(v).strip() and any(chr(0x0600)<=c<=chr(0x06ff) for c in str(v)) for v in t.values()))
 def test_inventory_counts(self):
  r=i18n_audit.scan(); self.assertGreater(r["total_detected"],0); self.assertEqual(r["total_detected"],sum(r["counts"].values()))
 def test_html_text_and_attributes(self):
  with tempfile.TemporaryDirectory() as d:
   p=Path(d)/"x.html"; p.write_text('<button title="Create video">Generate video</button><input placeholder="Enter prompt" aria-label="Search items">')
   self.assertTrue({"Create video","Generate video","Enter prompt","Search items"}<={x["text"] for x in i18n_strings.from_html(p)})
 def test_template_literal(self):
  tick=chr(96); src="const s = "+tick+"Hello ${user}, welcome to studio"+tick+";"
  rows=i18n_strings.from_source(src)
  self.assertTrue(any("{0}" in x["text"] for x in rows), rows)
 def test_duplicate_json_keys(self):
  with tempfile.TemporaryDirectory() as d:
   p=Path(d)/"dup.json"; p.write_text('{"A":"x","A":"y"}')
   with self.assertRaises(ValueError): i18n_build.load_json(p)
 def test_placeholder_validation(self):
  self.assertTrue(i18n_build.valid_translation("Hello {0}","مرحبا {0}")[0])
  self.assertFalse(i18n_build.valid_translation("Hello {0}","مرحبا")[0])
if __name__=="__main__": unittest.main()
