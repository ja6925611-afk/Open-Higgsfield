#!/usr/bin/env python3
"""Conservative audit for the existing OH_I18N dictionaries."""
import argparse, html, json, re
from collections import Counter
from html.parser import HTMLParser
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]; WEB=ROOT/"web"
PAGES=[WEB/"index.html",*sorted((WEB/"pages").glob("*.html"))]
ATTRS={"placeholder","title","aria-label","alt"}; SKIP={"script","style","code","pre","noscript"}
TECH=re.compile(r"^(API|GPU|CPU|RAM|VRAM|FFmpeg|HTML|CSS|JavaScript|Python|JSON|HTTP|HTTPS|MCP|CLI|SSH|URL|MP4|MOV|PNG|JPG|SVG|WebSocket|CUDA|H\\.264|9:16|16:9|480p|720p|1080p)([\\s\\d./:+-].*)?$",re.I)
BRAND=re.compile(r"\\b(Wan\\s?2\\.[12]|Kling|Veo|Seedance|ByteDance|Topaz|Nano Banana|FLUX|Qwen|GPT|OpenAI|Google|Anthropic|Claude|Codex|ComfyUI|Hugging Face|YouTube|GitHub|Discord|TikTok)\\b",re.I)
LITERAL=re.compile(r'"((?:\\\\.|[^"\\\\])*)"|\'((?:\\\\.|[^\'\\\\])*)\'')
SINK=re.compile(r"\\b(textContent|innerHTML|innerText|outerHTML|insertAdjacentHTML|alert|confirm|prompt|placeholder|setAttribute)\\b")
def norm(s): return re.sub(r"\\s+"," ",html.unescape(str(s))).strip()
def readable(s):
 s=norm(s)
 return 2<=len(re.findall(r"[A-Za-z]{2,}",s)) and 2<=len(s)<=300 and not re.search(r"https?://|=>|\\b(function|return|const|let|var)\\b|[{};]",s)
class Parser(HTMLParser):
 def __init__(self): super().__init__(convert_charrefs=True); self.stack=[]; self.rows=[]
 def handle_starttag(self,tag,attrs):
  self.stack.append(tag); d=dict(attrs)
  if tag not in SKIP:
   for a in ATTRS:
    if d.get(a) and readable(d[a]): self.rows.append((norm(d[a]),"html-attr:"+a,self.getpos()[0]))
 def handle_endtag(self,tag):
  if tag in self.stack: self.stack=self.stack[:len(self.stack)-1-self.stack[::-1].index(tag)]
 def handle_data(self,data):
  if not any(t in SKIP for t in self.stack) and readable(data): self.rows.append((norm(data),"html-text",self.getpos()[0]))
def table_ar():
 src=(WEB/"js/i18n-ar.js").read_text(encoding="utf-8")
 m=re.search(r"\\.ar\\s*=\\s*(\\{.*\\})\\s*;?\\s*$",src,re.S)
 if not m: raise ValueError("Cannot parse i18n-ar.js")
 pairs=[]
 def hook(items): pairs.extend(k for k,v in items); return dict(items)
 table=json.loads(m.group(1),object_pairs_hook=hook)
 dup=[k for k,n in Counter(pairs).items() if n>1]
 if dup: raise ValueError("Duplicate keys: "+", ".join(dup))
 return table
def classify(s,table,source):
 if s in table and str(table[s]).strip() and re.search(r"[\\u0600-\\u06ff]",str(table[s])): return "translated","exact key has Arabic value"
 if BRAND.search(s): return "brand_model","model/provider/brand name; preserved"
 if TECH.fullmatch(s) or (re.fullmatch(r"[A-Z0-9 ._:/+-]{2,24}",s) and not re.search(r"[a-z]",s)): return "technical","technical token/acronym; excluded by explicit rule"
 if source.startswith("js:") or re.search(r"\\{\\d+\\}|\\b(error|failed|loading|working|wait|generat)\\b",s,re.I): return "human_review","dynamic/runtime text; requires contextual review"
 return "untranslated","English candidate has no exact Arabic key"
def scan():
 table=table_ar(); records={}
 for p in PAGES:
  if not p.exists(): continue
  parser=Parser(); parser.feed(p.read_text(encoding="utf-8",errors="replace"))
  for s,k,line in parser.rows: records[(s,str(p.relative_to(ROOT)),k)]={"text":s,"file":str(p.relative_to(ROOT)),"source_type":k,"line":line}
 for p in WEB.rglob("*.js"):
  if p.name.startswith("i18n-"): continue
  src=p.read_text(encoding="utf-8",errors="replace"); sink=bool(SINK.search(src))
  for m in LITERAL.finditer(src):
   raw=next(x for x in m.groups() if x is not None)
   if "\\\\" in raw:
    try: raw=bytes(raw,"utf-8").decode("unicode_escape")
    except UnicodeDecodeError: pass
   if len(raw)>300: continue
   if readable(raw):
    line=src.count("\\n",0,m.start())+1; kind="js:dom-dialog-candidate" if sink else "js:string-candidate"
    s=norm(raw); records[(s,str(p.relative_to(ROOT)),kind)]={"text":s,"file":str(p.relative_to(ROOT)),"source_type":kind,"line":line}
 out=[]
 for r in records.values(): r["status"],r["reason"]=classify(r["text"],table,r["source_type"]); out.append(r)
 out.sort(key=lambda x:(x["status"],x["file"],x["line"],x["text"]))
 counts=Counter(x["status"] for x in out); denominator=sum(counts[k] for k in ("translated","untranslated","human_review"))
 return {"pages_found":sum(p.exists() for p in PAGES),"expected_pages":13,"arabic_keys":len(table),"counts":dict(counts),"coverage_percent_excluding_technical_and_brands":round(100*counts["translated"]/denominator,2) if denominator else 100.0,"exclusion_policy":{"technical":"excluded; retained with reason in strings[]","brand_model":"excluded; retained with reason in strings[]","human_review":"included in denominator until resolved"},"strings":out}
def main():
 ap=argparse.ArgumentParser(); ap.add_argument("--json",default="artifacts/i18n-audit.json"); ap.add_argument("--markdown",default="artifacts/i18n-audit.md"); a=ap.parse_args()
 r=scan(); jp=ROOT/a.json; jp.parent.mkdir(parents=True,exist_ok=True); jp.write_text(json.dumps(r,ensure_ascii=False,indent=2),encoding="utf-8")
 mp=ROOT/a.markdown; mp.parent.mkdir(parents=True,exist_ok=True)
 lines=["# Arabic UI audit","",f"Pages: {r['pages_found']}/{r['expected_pages']}",f"Arabic keys: {r['arabic_keys']}",f"Coverage excluding technical/brands: {r['coverage_percent_excluding_technical_and_brands']}%","","| Category | Count |","|---|---:|"]
 lines += [f"| {k} | {v} |" for k,v in sorted(r["counts"].items())]
 lines += ["","## Untranslated and review candidates",""]+[f"- {x['text']} — {x['file']}:{x['line']} [{x['status']}; {x['reason']}]" for x in r["strings"] if x["status"] in ("untranslated","human_review")]
 mp.write_text("\\n".join(lines)+"\\n",encoding="utf-8")
 print(json.dumps({k:v for k,v in r.items() if k!="strings"},ensure_ascii=False,indent=2))
if __name__=="__main__": main()
