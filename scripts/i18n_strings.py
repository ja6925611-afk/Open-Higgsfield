"""Extract candidate UI strings from HTML and JavaScript."""
import argparse,glob,html,json,re
from html.parser import HTMLParser
from pathlib import Path
ROOT=Path(__file__).resolve().parent.parent; WEB=ROOT/"web"; BT=chr(96)
ATTRS={"placeholder","title","aria-label","alt"}; SKIP={"script","style","code","pre","noscript"}
LIT=re.compile(r'"((?:[^"\\\n]|\\.)*)"|\'((?:[^\'\\\n]|\\.)*)\'|'+re.escape(BT)+r'((?:[^'+re.escape(BT)+r'\\]|\\.)*)'+re.escape(BT))
def norm(s): return re.sub(r"\s+"," ",html.unescape(re.sub(r"\\[nrt]"," ",s))).strip()
def readable(s):
 s=norm(s); return 2<=len(re.findall(r"[A-Za-z]{2,}",s)) and 2<=len(s)<=400 and not re.search(r"https?://|=>|\b(function|return|const|let|var)\b|[{};]",s)
class P(HTMLParser):
 def __init__(self): super().__init__(convert_charrefs=True); self.stack=[]; self.rows=[]
 def handle_starttag(self,t,a):
  self.stack.append(t)
  if t not in SKIP:
   for k,v in a:
    if k in ATTRS and v and readable(v): self.rows.append(norm(v))
 def handle_endtag(self,t):
  if t in self.stack: self.stack=self.stack[:len(self.stack)-1-self.stack[::-1].index(t)]
 def handle_data(self,d):
  if not any(t in SKIP for t in self.stack) and readable(d): self.rows.append(norm(d))
def from_html(path):
 p=P(); p.feed(Path(path).read_text(encoding="utf-8",errors="replace")); return [{"text":v,"file":str(path),"source_type":"html"} for v in p.rows]
def from_source(src,name="<memory>"):
 out=[]
 for m in LIT.finditer(src):
  raw=next(v for v in m.groups() if v is not None)
  if m.group(3) is not None:
   i=[0]
   def repl(_): n=i[0]; i[0]+=1; return "{"+str(n)+"}"
   raw=re.sub(r"\$\{[^{}]*\}",repl,raw)
  v=norm(raw)
  if readable(re.sub(r"\{\d+\}","",v)): out.append({"text":v,"file":name,"source_type":"js-template" if m.group(3) is not None else "js-literal","line":src.count("\n",0,m.start())+1})
 return out
def main():
 a=argparse.ArgumentParser(); a.add_argument("dom_json",nargs="?"); a.add_argument("--html",action="append",default=[]); a.add_argument("--html-dir"); a.add_argument("--json-out"); x=a.parse_args()
 paths=x.html+(glob.glob(str(Path(x.html_dir)/"*.html")) if x.html_dir else [])
 if not paths: paths=[p for p in glob.glob(str(WEB/"js"/"*.js"))+glob.glob(str(WEB/"*.js")) if "/i18n" not in p]+[str(WEB/"index.html")]+glob.glob(str(WEB/"pages"/"*.html"))
 rows=[]
 for p in sorted(set(paths)): rows.extend(from_html(p) if p.endswith(".html") else from_source(Path(p).read_text(encoding="utf-8",errors="replace"),p))
 if x.dom_json:
  for s in json.loads(Path(x.dom_json).read_text(encoding="utf-8")):
   if isinstance(s,str) and readable(s): rows.append({"text":norm(s),"file":"<dom-json>","source_type":"dom-runtime"})
 if x.json_out: Path(x.json_out).write_text(json.dumps(rows,ensure_ascii=False,indent=2),encoding="utf-8")
 print(json.dumps(sorted({r["text"] for r in rows}),ensure_ascii=False,indent=2))
if __name__=="__main__": main()
