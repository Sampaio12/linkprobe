
import re, html.parser, urllib.parse
from dataclasses import dataclass

@dataclass
class Link:
    source: str; line: int; raw: str; url: str; kind: str

MD_LINK=re.compile(r'!?\[[^\]]*\]\(\s*(?:<([^>]+)>|((?:[^()\s]|\([^()]*\))+))(?:\s+"[^"]*")?\s*\)')
MD_REF=re.compile(r'^\s*\[[^\]]+\]:\s*(\S+)', re.M)
HTML_ATTR=re.compile(r'(?:href|src)\s*=\s*["\']([^"\']+)["\']', re.I)
BARE=re.compile(r'https?://[^\s<>"\')\]]+')

def classify(url):
    low=url.lower()
    if url.startswith("#"): return "anchor"
    if low.startswith("mailto:"): return "mailto"
    if low.startswith("tel:"): return "tel"
    if low.startswith("data:"): return "data"
    if low.startswith(("http://","https://")): return "external"
    if url.startswith("//"): return "external"
    return "internal"

def extract_text(text, source):
    links=[]; seen=set()
    def add(line,url):
        url=url.strip()
        if not url: return
        key=(line,url)
        if key in seen: return
        seen.add(key); links.append(Link(source,line,url,url,classify(url)))
    lines=text.splitlines()
    low=source.lower()
    if low.endswith((".md",".markdown",".txt",".rst")):
        in_fence=False
        for i,line in enumerate(lines,1):
            if line.strip().startswith("```") or line.strip().startswith("~~~"): in_fence=not in_fence; continue
            if in_fence: continue
            # strip inline code
            line2=re.sub(r'`[^`]*`','',line)
            for m in MD_LINK.finditer(line2): add(i,m.group(1) or m.group(2))
            for m in MD_REF.finditer(line2): add(i,m.group(1))
            for m in BARE.finditer(line2):
                u=m.group(0).rstrip(".,;")
                if not any(l.url==u for l in links): add(i,u)
    elif low.endswith((".html",".htm")):
        text=re.sub(r'<!--.*?-->','',text,flags=re.S); lines=text.splitlines()
        for i,line in enumerate(lines,1):
            for m in HTML_ATTR.finditer(line): add(i,m.group(1))
    else:
        for i,line in enumerate(lines,1):
            for m in BARE.finditer(line): add(i,m.group(0).rstrip(".,;"))
    return links

def extract_file(path):
    text=path.read_text(encoding="utf-8",errors="replace")
    return extract_text(text, str(path))
