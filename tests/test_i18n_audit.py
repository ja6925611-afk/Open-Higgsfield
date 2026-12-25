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
 def test_brand_and_decorative_tokens(self):
  self.assertEqual(i18n_audit.classify("Open Higgsfield",{}, "html-text")[0],"brand_model")
  self.assertEqual(i18n_audit.classify("Nano Banana Pro",{}, "html-text")[0],"brand_model")
  self.assertEqual(i18n_audit.classify("✦ Aa",{}, "html-text")[0],"technical")
  self.assertEqual(i18n_audit.classify(">_ MCP",{}, "html-text")[0],"technical")
 def test_code_and_voice_names_are_not_mistranslated(self):
  self.assertEqual(i18n_audit.classify("generate_image",{}, "html-text")[0],"technical")
  self.assertEqual(i18n_audit.classify("text_to_speech, generate_music, change_voice, clone_voice",{}, "html-text")[0],"technical")
  self.assertEqual(i18n_audit.classify("#FFFFFF",{}, "html-text")[0],"technical")
  self.assertEqual(i18n_audit.classify("EN →",{}, "html-text")[0],"technical")
  self.assertEqual(i18n_audit.classify("Alloy",{}, "html-text")[0],"brand_model")
  self.assertEqual(i18n_audit.classify("Please try again.",{}, "js:string-candidate")[0],"human_review")
 def test_js_scanner_excludes_code_but_keeps_runtime_copy(self):
  self.assertEqual(i18n_audit.classify("studiosOv",{}, "js:string-candidate")[0],"technical")
  self.assertEqual(i18n_audit.classify("/studio/api/providers",{}, "js:dom-sink-candidate")[0],"technical")
  self.assertEqual(i18n_audit.classify("stroke-width=\"2\" <path>",{}, "js:dom-sink-candidate")[0],"technical")
  self.assertEqual(i18n_audit.classify("Upload failed.",{}, "js:dom-sink-candidate")[0],"human_review")
  self.assertEqual(i18n_audit.classify("A heavy build doesn't go with a tall height.",{}, "js:string-candidate")[0],"human_review")
 def test_model_names_and_dom_events_are_excluded(self):
  self.assertEqual(i18n_audit.classify("H3 Max Lip Sync (default)",{}, "js:string-candidate")[0],"brand_model")
  self.assertEqual(i18n_audit.classify("OmniHuman 2.0 (Atlas, default)",{}, "js:string-candidate")[0],"brand_model")
  self.assertEqual(i18n_audit.classify("DOMContentLoaded",{}, "js:string-candidate")[0],"technical")
  self.assertEqual(i18n_audit.classify("btn btn-accent",{}, "js:string-candidate")[0],"technical")
 def test_html_attribute_fragments_and_internal_ids_are_excluded(self):
  self.assertEqual(i18n_audit.classify('data-id="x" loading="lazy"/>',{}, "js:string-candidate")[0],"technical")
  self.assertEqual(i18n_audit.classify("calc(100vh - 2rem)",{}, "js:string-candidate")[0],"technical")
  self.assertEqual(i18n_audit.classify("FilterPop",{}, "js:string-candidate")[0],"technical")
  self.assertEqual(i18n_audit.classify("Fal",{}, "js:string-candidate")[0],"brand_model")
  self.assertEqual(i18n_audit.classify("Share this song, with its prompt, to the Creator Community",{}, "js:dom-sink-candidate")[0],"human_review")
 def test_camera_prompt_fragments_are_not_counted_as_ui_copy(self):
  self.assertEqual(i18n_audit.classify("shot on a modular 8K digital cinema camera",{}, "js:camera-prompt")[0],"prompt_template")
  self.assertEqual(i18n_audit.classify("Modular 8K digital",{"Modular 8K digital":"كاميرا رقمية معيارية"}, "js:camera-prompt")[0],"translated")
  self.assertEqual(i18n_audit.classify("@Image",{}, "js:string-candidate")[0],"technical")
 def test_python_api_errors_are_included_in_audit(self):
  import tempfile
  from pathlib import Path
  with tempfile.TemporaryDirectory() as folder:
   p=Path(folder)/"routes.py"
   p.write_text('def handler(name):\n raise ProviderError("Pick a model.", 400)\n raise ProviderError(f"Missing file {name}", 400)\n return error(400, "Request failed.")\n raise HTTPException(status_code=400, detail="Upload failed.")',encoding="utf-8")
   rows=i18n_audit.scan_python_file(p)
  texts={x["text"]:x["source_type"] for x in rows}
  self.assertEqual(texts["Pick a model."],"python-error")
  self.assertEqual(texts["Missing file {name}"],"python-error-dynamic")
  self.assertEqual(texts["Request failed."],"python-error")
  self.assertEqual(texts["Upload failed."],"python-error")
  self.assertEqual(i18n_audit.classify("Missing file {name}",{},"python-error-dynamic")[0],"human_review")
 def test_inventory_counts(self):
  r=i18n_audit.scan(); self.assertGreater(r["total_detected"],0); self.assertEqual(r["total_detected"],sum(r["counts"].values()))
 def test_html_text_and_attributes(self):
  with tempfile.TemporaryDirectory() as d:
   p=Path(d)/"x.html"; p.write_text('<button title="Create video">Generate video</button><input placeholder="Enter prompt" aria-label="Search items">')
   self.assertTrue({"Create video","Generate video","Enter prompt","Search items"}<={x["text"] for x in i18n_strings.from_html(p)})
 def test_template_literal_interpolation(self):
  tick=chr(96); src="const s = "+tick+"Hello $"+"{user}, welcome to studio"+tick+";"
  rows=i18n_strings.from_source(src)
  self.assertTrue(any(x["text"]=="Hello {0}, welcome to studio" for x in rows),rows)
 def test_direct_arabic_js_literal(self):
  rows=i18n_strings.from_source('button.textContent = "إنشاء فيديو";')
  self.assertIn("إنشاء فيديو",{x["text"] for x in rows})
 def test_concatenated_js_string(self):
  rows=i18n_strings.from_source('node.textContent = "Hello " + user + " welcome";')
  self.assertIn("Hello {0} welcome",{x["text"] for x in rows})
 def test_dom_api_strings(self):
  src='el.setAttribute("aria-label", "Create video"); el.textContent = "Open settings";'
  self.assertTrue({"Create video","Open settings"}<={x["text"] for x in i18n_strings.from_source(src)})
 def test_duplicate_json_keys(self):
  with tempfile.TemporaryDirectory() as d:
   p=Path(d)/"dup.json"; p.write_text('{"A":"x","A":"y"}')
   with self.assertRaises(ValueError): i18n_build.load_json(p)
 def test_placeholder_validation(self):
  self.assertTrue(i18n_build.valid_translation("Hello {0}","مرحبا {0}")[0])
  self.assertFalse(i18n_build.valid_translation("Hello {0}","مرحبا")[0])
if __name__=="__main__": unittest.main()
