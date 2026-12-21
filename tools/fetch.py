"""Fetch Steam details, review scores and images for every matched app id."""
import json, sys, time, urllib.request
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
root = Path(sys.argv[1])
matches = json.loads((root / "data/matches.json").read_text(encoding="utf-8"))
out_path = root / "data/details.json"
details = json.loads(out_path.read_text(encoding="utf-8")) if out_path.exists() else {}
img_dir = root / "site/img"
img_dir.mkdir(parents=True, exist_ok=True)

def get(url, raw=False, tries=4):
    for attempt in range(tries):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
            with urllib.request.urlopen(req, timeout=30) as r:
                return r.read() if raw else json.load(r)
        except Exception as e:
            print("  retry", attempt, e)
            if tries > 1: time.sleep(20 * (attempt + 1))
    return None

ids = sorted({str(v["id"]) for v in matches.values() if v["id"]})
for n, a in enumerate(ids, 1):
    if a in details:
        continue
    r = get(f"https://store.steampowered.com/api/appdetails?appids={a}&cc=us&l=english")
    d = (r or {}).get(a, {})
    if not d.get("success"):
        details[a] = {"ok": False}
        print(n, a, "no store data")
    else:
        d = d["data"]
        rv = get(f"https://store.steampowered.com/appreviews/{a}?json=1&language=all&purchase_type=all&num_per_page=0", tries=1) or {}
        qs = rv.get("query_summary", {})
        p = d.get("price_overview") or {}
        shots = [s["path_thumbnail"] for s in d.get("screenshots", [])[:3]]
        rec = {
            "ok": True, "name": d.get("name"), "type": d.get("type"),
            "desc": d.get("short_description", ""),
            "genres": [g["description"] for g in d.get("genres", [])],
            "dev": d.get("developers", []), "released": d.get("release_date", {}).get("date", ""),
            "free": d.get("is_free", False),
            "price": p.get("initial"), "now": p.get("final"), "off": p.get("discount_percent", 0),
            "meta": (d.get("metacritic") or {}).get("score"),
            "recs": (d.get("recommendations") or {}).get("total"),
            "reviews": qs.get("total_reviews"), "positive": qs.get("total_positive"),
            "rating": qs.get("review_score_desc"),
            "shots": 0,
        }
        img = get(d["header_image"], raw=True) if d.get("header_image") else None
        if img:
            (img_dir / f"{a}.jpg").write_bytes(img)
        for i, s in enumerate(shots, 1):
            b = get(s, raw=True)
            if b:
                (img_dir / f"{a}_{i}.jpg").write_bytes(b)
                rec["shots"] = i
        details[a] = rec
        print(n, a, rec["name"], rec["price"])
    out_path.write_text(json.dumps(details, indent=1, ensure_ascii=False), encoding="utf-8")
    time.sleep(1.6)
print("DONE", len(details))
