"""Merge the key list, Steam matches and Steam details into site/data.json."""
import csv, json, re, sys
from pathlib import Path

root = Path(sys.argv[1])
rows = list(csv.DictReader(open(root / "data/games.tsv", encoding="utf-8"), delimiter="\t"))
matches = json.loads((root / "data/matches.json").read_text(encoding="utf-8"))
details = json.loads((root / "data/details.json").read_text(encoding="utf-8"))
img = root / "site/img"
MONTHS = "january february march april may june july august september october november december".split()

# Approximate dates for the non-Choice bundles, so "newest first" sorting puts them sensibly.
EXTRA = {"PLAYISM Publisher Bundle - 2026": "2026-01", "Doom and Wolfenstein MAYhem": "2025-05",
         "Capcom Summer 2022 Bundle": "2022-07", "Springtide Indies Bundle": "2022-04",
         "The Indie Houses Bundle": "2022-01", "Brain Tickler Bundle": "2022-01",
         "Humble Be the Bad Guy Bundle": "2021-11", "Humble Sweet Farm Fall Bundle": "2020-10",
         "Humble Conquer COVID-19 Bundle": "2020-04"}

def when(bundle):
    m = re.match(r"(\w+) (\d{4}) Humble Choice", bundle)
    if m and m.group(1).lower() in MONTHS:
        return f"{m.group(2)}-{MONTHS.index(m.group(1).lower()) + 1:02d}"
    return EXTRA.get(bundle, "")

# Reuse ids from the last build: visitors' saved picks refer to them, so they must not shift.
data_path = root / "site/data.json"
old = json.loads(data_path.read_text(encoding="utf-8")) if data_path.exists() else []
ids = {(g["name"], g["bundle"]): g["i"] for g in old}
next_id = max(ids.values(), default=-1) + 1

out = []
for r in rows:
    i = ids.get((r["name"], r["bundle"]))
    if i is None:
        i, next_id = next_id, next_id + 1
    appid = matches.get(r["name"], {}).get("id")
    d = details.get(str(appid), {}) if appid else {}
    g = {"i": i, "name": r["name"], "bundle": r["bundle"], "when": when(r["bundle"]),
         "choice": "Humble Choice" in r["bundle"], "note": r.get("note") or "", "appid": appid}
    if d.get("ok"):
        g.update({k: d.get(k) for k in ("desc", "genres", "dev", "released", "free", "price", "now", "off",
                                     "meta", "recs", "reviews", "positive", "rating", "type")})
        g["steam_name"] = d["name"]
        g["img"] = (root / f"site/s/{appid}.jpg").exists()
        g["shots"] = d.get("shots", 0) if g["img"] else 0
    out.append(g)

(root / "site/data.json").write_text("[\n" + ",\n".join(json.dumps(g, ensure_ascii=False) for g in out) + "\n]",
                                    encoding="utf-8")
priced = [g["price"] for g in out if g.get("price")]
print(len(out), "keys;", len(priced), "with a price; total $%.2f" % (sum(priced) / 100))
print("No store data:", [g["name"] for g in out if "steam_name" not in g])
