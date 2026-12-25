#!/usr/bin/env python3
import argparse,html,json,re
from collections import Counter
from html.parser import HTMLParser
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]; WEB=ROOT/"web"; PAGES=[WEB/"index.html",*sorted((WEB/"pages").glob("*.html"))]
ATTRS={"placeholder","title","aria-label","alt"}; SKIP={"script","style","code","pre","noscript"}
TECH=re.compile(r"^(API|GPU|CPU|RAM|VRAM|FFmpeg|HTML|CSS|JavaScript|Python|JSON|HTTP|HTTPS|MCP|CLI|SSH|URL|MP4|MOV|PNG|JPG|SVG|WebSocket|CUDA|H\.264|9:16|16:9|480p|720p|1080p)([\s\d./:+-].*)?$",re.I)
BRAND=re.compile(r"\b(Open Higgsfield|Nano Banana(?: Pro| 3| 2\.1)?|Seed Audio 1\.5|Fal|H3 Max Lip Sync|OmniHuman|InfiniteTalk|HeyGen|Sync Lipsync|Vidu|SkyReels|VEED|LongCat|P-Video|Genjutsu|WaveSpeed|OpenSand|SandBase|Atlas Cloud|MachGen|SoCheap|OpenRouter|VideoRouter|Vercel|Suno|MiniMax|Mureka|StepFun|Artificial Analysis|Wan2GP|Wan\s?2\.[12]|Kling|Veo|Seedance|ByteDance|Topaz|FLUX|Qwen|GPT|OpenAI|Google|Anthropic|Claude|Codex|ComfyUI|Hugging Face|YouTube|GitHub|Discord|TikTok)\b",re.I)
VOICE_NAMES={"Alloy","Toby","Griffin","Jolene","Marian","Kyle"}
JS_TOKENS={"Escape","Enter","ArrowDown","ArrowUp","Home","End","Tab","DOMContentLoaded","noopener noreferrer","Video1","Btn","Tile","Img","Target","Empty","Drop","Err","GenBtn","Gallery","Rich","Consent","Form","Lang","File","Pick","Go","Status","Code","FilterPop","FilterBtn","@Image","@Video","@Audio","curl -fsSL","-- python3 /path/to/oh.py mcp","tm cur"}
CODE_TOKEN=re.compile(r"^(?:#[0-9a-fA-F]{6}|EN\s*→|tts-\d+|[a-z][a-z0-9]*_[a-z0-9_]*(?:,\s*[a-z][a-z0-9]*_[a-z0-9_]*)*|[a-z][a-z0-9]*[A-Z][A-Za-z0-9]*|[A-Z][A-Z0-9_]{2,})$")
JS_NON_TEXT=re.compile(r"^(?:[/#.<\[]|(?:aria|data)-[a-z0-9-]+$|[A-Za-z0-9_.-]+/[A-Za-z0-9_.+-]+$|[A-Za-z0-9_.-]+\.(?:js|css|html|png|jpg|svg|mp3|wav|mp4)$|[A-Za-z0-9_-]+-[A-Za-z0-9_-]+$)")
BT=chr(96); LIT=re.compile(r'"((?:\\.|[^"\\])*)"|\'((?:\\.|[^\'\\])*)\'|'+re.escape(BT)+r'((?:\\.|[^'+re.escape(BT)+r'\\])*)'+re.escape(BT))
SINK=re.compile(r"\b(textContent|innerHTML|innerText|outerHTML|insertAdjacentHTML|alert|confirm|prompt|placeholder|setAttribute)\b")
PY_ERROR_PATTERNS=[
 re.compile(r"""ProviderError\(\s*f?["']([^"']{4,})["']"""),
 re.compile(r"""error\(\s*\d+\s*,\s*f?["']([^"']{4,})["']"""),
 re.compile(r"""HTTPException\([^)]*?detail\s*=\s*f?["']([^"']{4,})["']""",re.S),
 re.compile(r"""JSONResponse\([^)]*?["'](?:error|detail)["']\s*:\s*f?["']([^"']{4,})["']""",re.S),
]
def norm(s): return re.sub(r"\s+"," ",html.unescape(str(s))).strip()
def readable(s):
 s=norm(s); letters=re.findall(r"[A-Za-z\u0600-\u06ff]",s)
 return 2<=len(letters) and 2<=len(s)<=300 and not re.search(r"https?://|=>|\b(function|return|const|let|var|class|new)\b|[{};]",s.replace("{0}",""))
class Parser(HTMLParser):
 def __init__(self): super().__init__(convert_charrefs=True); self.stack=[]; self.rows=[]
 def handle_starttag(self,t,a):
  self.stack.append(t); d=dict(a)
  if t not in SKIP:
   for k in ATTRS:
    if d.get(k) and readable(d[k]): self.rows.append((norm(d[k]),"html-attr:"+k,self.getpos()[0]))
 def handle_endtag(self,t):
  if t in self.stack: self.stack=self.stack[:len(self.stack)-1-self.stack[::-1].index(t)]
 def handle_data(self,d):
  if not any(t in SKIP for t in self.stack) and readable(d): self.rows.append((norm(d),"html-text",self.getpos()[0]))
def table_ar():
 s=(WEB/"js/i18n-ar.js").read_text(encoding="utf-8"); m=re.search(r"\.ar\s*=\s*(\{.*\})\s*;?\s*$",s,re.S)
 if not m: raise ValueError("Cannot parse i18n-ar.js")
 pairs=[]
 def hook(items): pairs.extend(k for k,v in items); return dict(items)
 t=json.loads(m.group(1),object_pairs_hook=hook); dup=[k for k,n in Counter(pairs).items() if n>1]
 if dup: raise ValueError("Duplicate keys: "+", ".join(dup))
 return t
def classify(s,t,src):
 if re.search(r"[\u0600-\u06ff]",s): return "translated","Arabic text is already present in source"
 if s in t and str(t[s]).strip() and re.search(r"[\u0600-\u06ff]",str(t[s])): return "translated","exact Arabic dictionary entry"
 if BRAND.search(s) or s in VOICE_NAMES: return "brand_model","brand/model/voice name; excluded"
 if CODE_TOKEN.fullmatch(s) or ("_" in s and re.fullmatch(r"[a-z0-9_, ]+",s)) or s in {"✦ Aa",">_ MCP","EN →","#FFFFFF"} or TECH.fullmatch(s) or (re.fullmatch(r"[A-Z0-9 ._:/+-]{2,24}",s) and not re.search(r"[a-z]",s)): return "technical","technical/decorative/API token; excluded"
 if src=="js:camera-prompt": return "prompt_template","English prompt fragment sent to the model; not displayed as UI copy"
 if src=="python-error-dynamic" and ("{" in s or "}" in s): return "human_review","server error includes runtime interpolation"
 if src.startswith("js:"):
  if CODE_TOKEN.fullmatch(s) or JS_NON_TEXT.match(s) or s in JS_TOKENS or ("<" in s and ">" in s) or s.startswith("(?!") or s.startswith("+ (") or " + " in s or any(x in s for x in ("data-","viewBox=","height=","stroke-width=","onclick=","loading=","role=","aria-","alt=","download=","calc(","(hover: none)",".style.display",".classList","escapeHtml(","tm dur")) or (" " not in s and s.islower()) or (re.fullmatch(r"[a-z0-9_-]+(?: [a-z0-9_-]+)+",s) and any("-" in w or "_" in w for w in s.split())) or re.fullmatch(r"[MmLlHhVvCcSsQqTtAaZz0-9., -]+",s): return "technical","code, selector, enum or protocol token; excluded"
  return "human_review","dynamic text candidate; review in runtime context"
 if re.search(r"\{\d+\}|\b(error|failed|loading|working|wait|generat)\b",s,re.I): return "human_review","dynamic candidate; review in runtime context"
 return "untranslated","no exact Arabic dictionary key"
def scan_python_file(path):
 import ast
 src=path.read_text(encoding="utf-8",errors="replace")
 try: name=str(path.relative_to(ROOT))
 except ValueError: name=path.name
 try: tree=ast.parse(src)
 except SyntaxError: return []
 rows=[]
 def literal(node):
  if isinstance(node,ast.Constant) and isinstance(node.value,str): return node.value
  if isinstance(node,ast.JoinedStr):
   out=""
   for value in node.values:
    if isinstance(value,ast.Constant) and isinstance(value.value,str): out+=value.value
    elif isinstance(value,ast.FormattedValue): out+="{"+(value.format_spec.values[0].value if value.format_spec and value.format_spec.values and isinstance(value.format_spec.values[0],ast.Constant) else "0")+"}"
   return out
  return None
 for node in ast.walk(tree):
  if not isinstance(node,ast.Call): continue
  fn=node.func.id if isinstance(node.func,ast.Name) else node.func.attr if isinstance(node.func,ast.Attribute) else ""
  candidates=[]
  if fn in {"ProviderError","error","HTTPException"}:
   candidates=node.args[:2] if fn=="error" else node.args[:1]
   if fn=="HTTPException":
    candidates=[kw.value for kw in node.keywords if kw.arg=="detail"]
  elif fn=="JSONResponse":
   candidates=[node.args[0]] if node.args else []
  for candidate in candidates:
   s=literal(candidate)
   if s is None: continue
   s=norm(s)
   if not readable(re.sub(r"\{[^{}]+\}","value",s)): continue
   kind="python-error-dynamic" if "{" in s or "}" in s else "python-error"
   rows.append({"text":s,"file":name,"source_type":kind,"line":node.lineno})
 return rows

def scan():
 t=table_ar(); rec={}
 for p in PAGES:
  if p.exists():
   x=Parser(); x.feed(p.read_text(encoding="utf-8",errors="replace"))
   for s,k,n in x.rows: rec[(s,str(p.relative_to(ROOT)),k)]={"text":s,"file":str(p.relative_to(ROOT)),"source_type":k,"line":n}
 for p in WEB.rglob("*.js"):
  if p.name.startswith("i18n-"): continue
  src=p.read_text(encoding="utf-8",errors="replace")
  for m in LIT.finditer(src):
   raw=next(v for v in m.groups() if v is not None)
   if m.group(3) is not None: raw=re.sub(r"\$\{[^{}]*\}","{0}",raw)
   raw=re.sub(r"\\[nrt]"," ",raw)
   if len(raw)>300 or not readable(raw): continue
   kind="js:camera-prompt" if p.name=="camera.js" else ("js:dom-sink-candidate" if SINK.search(src[max(0,m.start()-400):m.start()+400]) else "js:string-candidate"); s=norm(raw); n=src.count("\n",0,m.start())+1
   rec[(s,str(p.relative_to(ROOT)),kind)]={"text":s,"file":str(p.relative_to(ROOT)),"source_type":kind,"line":n}
 for p in ROOT.rglob("*.py"):
  if any(part in {".git",".venv","venv","__pycache__","node_modules","tests","scripts","build","dist"} for part in p.parts): continue
  for x in scan_python_file(p): rec[(x["text"],x["file"],x["source_type"])]=x
 out=list(rec.values())
 for x in out: x["status"],x["reason"]=classify(x["text"],t,x["source_type"])
 out.sort(key=lambda x:(x["status"],x["file"],x["line"])); c=Counter(x["status"] for x in out); eligible=c["translated"]+c["untranslated"]+c["human_review"]
 return {"pages_found":sum(p.exists() for p in PAGES),"expected_pages":13,"arabic_keys":len(t),"total_detected":len(out),"counts":dict(c),"translatable":eligible,"translated":c["translated"],"remaining":c["untranslated"]+c["human_review"],"coverage_percent":round(100*c["translated"]/eligible,2) if eligible else 100.0,"strings":out,"coverage_note":"Static HTML/JS inventory; concatenated runtime strings and unexecuted branches may remain undiscovered. Arabic source literals are counted as translated; brands/technical tokens are excluded."}
def main():
 a=argparse.ArgumentParser(); a.add_argument("--json",default="artifacts/i18n-audit.json"); a.add_argument("--markdown",default="artifacts/i18n-audit.md"); x=a.parse_args(); r=scan()
 p=ROOT/x.json; p.parent.mkdir(parents=True,exist_ok=True); p.write_text(json.dumps(r,ensure_ascii=False,indent=2),encoding="utf-8")
 lines=["# Arabic UI audit","",f"Pages: {r['pages_found']}/{r['expected_pages']}",f"Detected: {r['total_detected']}",f"Translatable: {r['translatable']}",f"Translated: {r['translated']}",f"Remaining: {r['remaining']}",f"Coverage: {r['coverage_percent']}%",r["coverage_note"],"","| Status | Count |","|---|---:|"]+[f"| {k} | {v} |" for k,v in sorted(r["counts"].items())]+["","## Untranslated / excluded",""]+[f"- {z['text']} — {z['file']}:{z['line']} [{z['status']}; {z['reason']}]" for z in r["strings"] if z["status"]!="translated"]
 p=ROOT/x.markdown; p.parent.mkdir(parents=True,exist_ok=True); p.write_text("\n".join(lines)+"\n",encoding="utf-8"); print(json.dumps({k:v for k,v in r.items() if k!="strings"},ensure_ascii=False,indent=2))
if __name__=="__main__": main()
