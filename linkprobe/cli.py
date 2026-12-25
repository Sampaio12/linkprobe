
import argparse, sys
from pathlib import Path
from . import __version__
from .checker import scan_path, check_links
from .config import load_config
from . import report as rep

def build_parser():
    p=argparse.ArgumentParser(prog="linkprobe", description="Find broken links in Markdown, HTML and text files — offline by default.")
    p.add_argument("--version", action="version", version=f"linkprobe {__version__}")
    sub=p.add_subparsers(dest="cmd", required=True)
    c=sub.add_parser("check", help="check links in a file or directory")
    c.add_argument("path"); c.add_argument("--external", dest="ext_flags", action="append_const", const=True, default=None); c.add_argument("--no-external", dest="ext_flags", action="append_const", const=False)
    c.add_argument("--timeout", type=float); c.add_argument("--workers", type=int)
    c.add_argument("--format", choices=["text","json","html"], default="text"); c.add_argument("--output")
    c.add_argument("--config"); c.add_argument("--ignore", action="append", default=[]); c.add_argument("--no-recursive", action="store_true")
    e=sub.add_parser("extract", help="list links without checking")
    e.add_argument("path"); e.add_argument("--no-recursive", action="store_true")
    return p

def main(argv=None):
    args=build_parser().parse_args(argv)
    try:
        links, files = scan_path(args.path, recursive=not getattr(args,"no_recursive",False))
    except FileNotFoundError:
        print(f"error: path not found: {args.path}", file=sys.stderr); return 2
    except ValueError as e:
        print(f"error: {e}", file=sys.stderr); return 2
    if args.cmd=="extract":
        for l in links: print(f"{l.source}:{l.line} [{l.kind}] {l.url}")
        print(f"\n{len(links)} link(s) in {len(files)} file(s)")
        return 0
    try: cfg=load_config(args.config)
    except ValueError as e: print(f"error: {e}", file=sys.stderr); return 2
    external=cfg["external"]
    if args.ext_flags: external=args.ext_flags[-1]  # last flag on the command line wins
    timeout=args.timeout if args.timeout is not None else cfg["timeout"]
    workers=args.workers if args.workers is not None else cfg["workers"]
    if timeout<=0 or workers<1 or workers>64: print("error: timeout must be > 0 and workers must be 1..64", file=sys.stderr); return 2
    ignore=list(cfg["ignore"])+list(args.ignore)
    import re as _re
    for pat in ignore:
        try: _re.compile(pat)
        except _re.error as e: print(f"error: invalid --ignore regex {pat!r}: {e}", file=sys.stderr); return 2
    scan_root = str(Path(args.path) if Path(args.path).is_dir() else Path(args.path).parent)
    try: results=check_links(links, check_external_flag=external, timeout=timeout, workers=workers, ignore=ignore, root=scan_root)
    except Exception as e: print(f"error: {e}", file=sys.stderr); return 2
    out={"text":rep.to_text,"json":rep.to_json,"html":rep.to_html}[args.format](results)
    if args.output:
        try: Path(args.output).write_text(out, encoding="utf-8")
        except OSError as e: print(f"error: cannot write output: {e}", file=sys.stderr); return 2
    else: print(out)
    return 1 if any(r.status=="broken" for r in results) else 0
if __name__=="__main__": raise SystemExit(main())
