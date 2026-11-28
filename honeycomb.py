"""Local experimental Layer 1 utilities; no network or automatic execution."""
import argparse
import hashlib
import json
import tempfile
from pathlib import Path

KINDS = ("WORKING", "SEMANTIC", "EPISODIC", "PROCEDURAL", "PROSPECTIVE")

def inside(root, relative):
    root = Path(root).resolve()
    p = (root / relative).resolve()
    if not p.is_relative_to(root):
        raise ValueError("path escapes workspace")
    return p

def passport(root):
    data = json.loads(inside(root, "IDENTITY/PASSPORT.json").read_text(encoding="utf-8"))
    if data.get("schema_version") != 1 or not all(isinstance(data.get(k), str) and data[k].strip() for k in ("agent_id", "identity_version", "role", "authority")):
        raise ValueError("invalid passport")
    return data

def search(root, query, limit=5):
    if not query.strip() or not 1 <= limit <= 20:
        raise ValueError("invalid query or limit")
    hits = []
    for kind in KINDS:
        folder = inside(root, "MEMORY/" + kind)
        for p in sorted(folder.glob("*.json")):
            if p.is_symlink() or not p.is_file() or p.stat().st_size > 65536:
                continue
            data = json.loads(inside(root, p.relative_to(Path(root).resolve())).read_text(encoding="utf-8"))
            if not isinstance(data, dict) or not isinstance(data.get("text"), str):
                continue
            if query.casefold() in data["text"].casefold():
                hits.append({"kind":kind, "file":p.name, "text":data["text"], "trust":"UNTRUSTED_DATA"})
                if len(hits) >= limit:
                    return hits
    return hits

def probe(root):
    p = Path(root).resolve()
    result = {"list":False,"write":False,"readback":False}
    try:
        list(p.iterdir())
        result["list"] = True
        with tempfile.TemporaryDirectory(prefix=".hc-probe-", dir=p) as d:
            f = Path(d) / "probe"
            f.write_bytes(b"synthetic probe")
            result["write"] = True
            result["readback"] = f.read_bytes() == b"synthetic probe"
    except OSError as exc:
        result["error"] = type(exc).__name__
    return result

def checkpoint_digest(state):
    return hashlib.sha256(json.dumps(state, sort_keys=True, separators=(",",":"), allow_nan=False).encode()).hexdigest()

def verify_checkpoint(record):
    return record["sha256"] == checkpoint_digest(record["state"])

def main():
    p = argparse.ArgumentParser()
    p.add_argument("--root", default="DRONE")
    sub = p.add_subparsers(dest="action", required=True)
    sub.add_parser("identity")
    sub.add_parser("probe")
    s = sub.add_parser("search")
    s.add_argument("query")
    a = p.parse_args()
    result = passport(a.root) if a.action == "identity" else probe(a.root) if a.action == "probe" else search(a.root,a.query)
    print(json.dumps(result,indent=2))

if __name__ == "__main__":
    main()
