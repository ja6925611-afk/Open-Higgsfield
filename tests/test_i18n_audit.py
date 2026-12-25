import sys, unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"scripts"))
import i18n_audit
class AuditTests(unittest.TestCase):
 def test_thirteen_pages(self):
  self.assertEqual(len(i18n_audit.PAGES),13)
  self.assertTrue(all(p.exists() for p in i18n_audit.PAGES))
 def test_arabic_values(self):
  table=i18n_audit.table_ar()
  self.assertTrue(table)
  self.assertTrue(all(str(v).strip() and any("\\u0600"<=c<="\\u06ff" for c in str(v)) for v in table.values()))
 def test_classification_reasons(self):
  report=i18n_audit.scan()
  self.assertTrue(report["strings"])
  for row in report["strings"]:
   self.assertIn(row["status"],{"translated","untranslated","technical","brand_model","human_review"})
   self.assertTrue(row["reason"])
if __name__=="__main__": unittest.main()
