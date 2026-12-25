
import json
from pathlib import Path
DEFAULTS={"timeout":10,"workers":8,"external":False,"ignore":[]}
def load_config(path):
    if path is None: return dict(DEFAULTS)
    p=Path(path)
    if not p.is_file(): raise ValueError(f"config not found: {path}")
    try: data=json.loads(p.read_text(encoding="utf-8"))
    except Exception as e: raise ValueError(f"invalid JSON in config: {e}")
    if not isinstance(data,dict): raise ValueError("config must be a JSON object")
    unknown=set(data)-set(DEFAULTS)
    if unknown: raise ValueError(f"unknown config keys: {sorted(unknown)}")
    cfg=dict(DEFAULTS); cfg.update(data)
    if isinstance(cfg["timeout"],bool) or not isinstance(cfg["timeout"],(int,float)) or cfg["timeout"]<=0: raise ValueError("timeout must be > 0")
    if isinstance(cfg["workers"],bool) or not isinstance(cfg["workers"],int) or cfg["workers"]<1 or cfg["workers"]>64: raise ValueError("workers must be 1..64")
    if not isinstance(cfg["external"],bool): raise ValueError("external must be boolean")
    if not isinstance(cfg["ignore"],list) or not all(isinstance(x,str) for x in cfg["ignore"]): raise ValueError("ignore must be list of strings")
    for pat in cfg["ignore"]:
        import re
        try: re.compile(pat)
        except re.error as e: raise ValueError(f"invalid ignore regex {pat!r}: {e}")
    return cfg
