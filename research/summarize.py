"""Turn Agent Reach JSON results into a short ranked list (most viewed first)."""
import json, pathlib, sys

out = pathlib.Path(sys.argv[1])

def load(p):
    try:
        txt = p.read_text()
        return json.loads(txt[txt.index("{"):])
    except Exception as e:
        return {"ok": False, "error": {"message": f"unreadable: {e}"}}

def items(d):
    r = d.get("items") if d.get("items") is not None else d.get("result")
    if isinstance(r, dict):
        r = r.get("items") or r.get("results") or []
    return r if isinstance(r, list) else []

print("# Agent Reach research\n")
seen, yt = set(), []
for p in sorted(out.glob("yt_*.json")):
    for it in items(load(p)):
        raw = it.get("raw") or {}
        if it.get("url") in seen:
            continue
        seen.add(it.get("url"))
        yt.append((raw.get("view_count") or 0, raw.get("duration") or 0, it))
yt.sort(key=lambda x: -x[0])
shorts = [x for x in yt if 0 < (x[1] or 0) <= 90]
print(f"## YouTube Shorts ({len(shorts)} of {len(yt)} unique, most viewed first)\n")
for v, dur, it in shorts[:30]:
    print(f"- {v:,} views | {int(dur or 0)} s | {it.get('author')} | {it.get('title')} | {it.get('url')}")
print(f"\n## YouTube long videos (top 15)\n")
for v, dur, it in [x for x in yt if x not in shorts][:15]:
    print(f"- {v:,} views | {int(dur or 0)} s | {it.get('author')} | {it.get('title')} | {it.get('url')}")
for kind in ("web",):
    print(f"\n## {kind}\n")
    for p in sorted(out.glob(f"{kind}_*.json")):
        d = load(p)
        if not d.get("ok"):
            print(f"- {p.name}: FAILED: {(d.get('error') or {}).get('message','')[:200]} | hint: {(d.get('error') or {}).get('hint','')[:200]}")
            continue
        for it in items(d)[:8]:
            print(f"- {it.get('title')} | {it.get('url')}")
