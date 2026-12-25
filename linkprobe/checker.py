
import os, re, urllib.request, urllib.error, urllib.parse, concurrent.futures
from dataclasses import dataclass
from pathlib import Path
from .extractor import extract_file

@dataclass
class Result:
    source: str; line: int; url: str; kind: str; status: str; detail: str
    @property
    def ok(self): return self.status in ("ok","skipped")

def _anchors(path):
    try: text=path.read_text(encoding="utf-8",errors="replace")
    except OSError: return set()
    anchors=set()
    for m in re.finditer(r'id\s*=\s*["\']([^"\']+)["\']', text, re.I): anchors.add(m.group(1))
    for m in re.finditer(r'^#{1,6}\s+(.+)$', text, re.M):
        # GitHub slug: lowercase, drop punctuation except - and _, spaces -> -
        slug=re.sub(r'[^\w\- ]','',m.group(1).strip().lower(), flags=re.U); anchors.add(re.sub(r'\s+','-',slug))
    return anchors

def check_internal(link, base_dir):
    parsed=urllib.parse.urlparse(link.url)
    target=urllib.parse.unquote(parsed.path)
    src=Path(link.source)
    if target.startswith("/") and base_dir:
        # site-root absolute: resolve against the scan root, never the OS root
        dest=(Path(base_dir)/target.lstrip("/")).resolve()
    elif target:
        dest=(src.parent/target).resolve()
    else:
        dest=src.resolve()
    if target and not dest.exists():
        return Result(link.source,link.line,link.url,link.kind,"broken",f"file not found: {target}")
    if parsed.fragment:
        if not dest.is_file():
            return Result(link.source,link.line,link.url,link.kind,"broken",f"anchor target is not a file: #{parsed.fragment}")
        anchors=_anchors(dest)
        if parsed.fragment not in anchors:
            return Result(link.source,link.line,link.url,link.kind,"broken",f"anchor not found: #{parsed.fragment}")
    return Result(link.source,link.line,link.url,link.kind,"ok","exists")

def check_anchor(link):
    src=Path(link.source); frag=link.url[1:]
    if not frag: return Result(link.source,link.line,link.url,link.kind,"ok","top")
    anchors=_anchors(src)
    if frag not in anchors:
        return Result(link.source,link.line,link.url,link.kind,"broken",f"anchor not found: #{frag}")
    return Result(link.source,link.line,link.url,link.kind,"ok","anchor exists")

import ipaddress, socket
def _private_host(url):
    host=(urllib.parse.urlparse(url).hostname or "").lower()
    if host in ("localhost",): return True
    try: return ipaddress.ip_address(host).is_private or ipaddress.ip_address(host).is_loopback or ipaddress.ip_address(host).is_link_local
    except ValueError: return False
class _GuardedRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        if _private_host(newurl): raise urllib.error.URLError("redirect to private/loopback address blocked")
        return super().redirect_request(req, fp, code, msg, headers, newurl)
_OPENER=urllib.request.build_opener(_GuardedRedirect)
def check_external(link, timeout=10):
    url=link.url if not link.url.startswith("//") else "https:"+link.url
    req=urllib.request.Request(url, method="HEAD", headers={"User-Agent":"LinkProbe/1.0.0"})
    try:
        with _OPENER.open(req, timeout=timeout) as r: code=r.status
    except urllib.error.HTTPError as e:
        if e.code in (405,403):
            try:
                req2=urllib.request.Request(url, headers={"User-Agent":"LinkProbe/1.0.0"})
                with _OPENER.open(req2, timeout=timeout) as r: code=r.status
            except urllib.error.HTTPError as e2: code=e2.code
            except Exception as ex: return Result(link.source,link.line,link.url,link.kind,"broken",str(ex)[:120])
        else: code=e.code
    except Exception as ex:
        return Result(link.source,link.line,link.url,link.kind,"broken",str(ex)[:120])
    status="ok" if 200 <= code < 400 else "broken"
    return Result(link.source,link.line,link.url,link.kind,status,f"HTTP {code}")

def check_links(links, check_external_flag=False, timeout=10, workers=8, ignore=None, root=None):
    ignore=ignore or []
    def ignored(u): return any(re.search(p,u) for p in ignore)
    results=[]; ext=[]
    for l in links:
        if ignored(l.url): results.append(Result(l.source,l.line,l.url,l.kind,"skipped","ignored by pattern")); continue
        if l.kind in ("mailto","tel","data"): results.append(Result(l.source,l.line,l.url,l.kind,"skipped",f"{l.kind} not fetched"))
        elif l.kind=="anchor": results.append(check_anchor(l))
        elif l.kind=="internal": results.append(check_internal(l,root))
        elif l.kind=="external":
            if check_external_flag: ext.append(l)
            else: results.append(Result(l.source,l.line,l.url,l.kind,"skipped","external not checked (use --external)"))
    if ext:
        with concurrent.futures.ThreadPoolExecutor(max_workers=max(1,workers)) as ex:
            results.extend(ex.map(lambda l: check_external(l,timeout), ext))
    results.sort(key=lambda r:(r.source,r.line,r.url))
    return results

def scan_path(path, recursive=True):
    p=Path(path); files=[]
    if p.is_file():
        if p.suffix.lower() not in (".md",".markdown",".html",".htm",".txt",".rst"): raise ValueError(f"unsupported file type: {p.suffix} (use .md, .html, .txt or .rst)")
        files=[p]
    elif p.is_dir():
        pat="**/*" if recursive else "*"
        files=[f for f in p.glob(pat) if f.is_file() and f.suffix.lower() in (".md",".markdown",".html",".htm",".txt",".rst")]
    else: raise FileNotFoundError(str(path))
    links=[]
    for f in sorted(files): links.extend(extract_file(f))
    return links, files
