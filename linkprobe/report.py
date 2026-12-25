
import json, html
from collections import Counter
def summary(results):
    c=Counter(r.status for r in results)
    return {"total":len(results),"ok":c.get("ok",0),"broken":c.get("broken",0),"skipped":c.get("skipped",0)}
def to_text(results):
    s=summary(results); lines=[]
    for r in results:
        if r.status!="ok": lines.append(f"{r.status.upper():7} {r.source}:{r.line}  {r.url}  ({r.detail})")
    lines.append(f"\nChecked {s['total']} link(s): {s['ok']} ok, {s['broken']} broken, {s['skipped']} skipped")
    return "\n".join(lines)
def to_json(results):
    s=summary(results)
    return json.dumps({"summary":s,"results":[{"source":r.source,"line":r.line,"url":r.url,"kind":r.kind,"status":r.status,"detail":r.detail} for r in results]},indent=2,ensure_ascii=False)
def to_html(results):
    s=summary(results); rows=""
    for r in results:
        rows+=f"<tr><td>{html.escape(r.status)}</td><td>{html.escape(r.source)}:{r.line}</td><td>{html.escape(r.url)}</td><td>{html.escape(r.detail)}</td></tr>"
    return f"<!DOCTYPE html><html lang='en'><head><meta charset='utf-8'><title>LinkProbe Report</title></head><body><h1>LinkProbe Report</h1><p>{s['total']} links: {s['ok']} ok, {s['broken']} broken, {s['skipped']} skipped</p><table border='1'><tr><th>Status</th><th>Location</th><th>URL</th><th>Detail</th></tr>{rows}</table></body></html>"
