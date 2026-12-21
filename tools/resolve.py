"""Match each game name in data/games.tsv to a Steam app id via Steam store search."""
import csv, json, re, sys, time, urllib.parse, urllib.request
from difflib import SequenceMatcher
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
root = Path(sys.argv[1])
rows = list(csv.DictReader(open(root / "data/games.tsv", encoding="utf-8"), delimiter="\t"))
out_path = root / "data/matches.json"
matches = json.loads(out_path.read_text(encoding="utf-8")) if out_path.exists() else {}

def norm(s):
    s = s.lower().replace("&", "and")
    s = re.sub(r"[™®©:\-–—'’!?.,()~]", " ", s)
    return re.sub(r"\s+", " ", s).strip()

def get(url):
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=20) as r:
        return json.load(r)

for name in dict.fromkeys(r["name"] for r in rows):
    if name in matches:
        continue
    q = re.sub(r"\(.*?\)", "", name).strip().replace("LOTR", "The Lord of the Rings")
    ed = r"\b(complete|ultimate|deluxe|awesome|rad|year one|el prez|standard|enhanced|season one)( edition)?\b"
    variants = list(dict.fromkeys(v.strip(" -:") for v in [
        q, re.sub(r"[—–~]", "-", q), re.sub(ed, "", q, flags=re.I), q.split(" - ")[0], q.split(":")[0],
        re.sub(r"[^\w\s]", " ", q), q.split(" - ")[-1]] if v.strip()))
    items, best, score = [], None, 0
    for v in variants:
        try:
            got = get("https://store.steampowered.com/api/storesearch/?" +
                      urllib.parse.urlencode({"term": v, "l": "english", "cc": "US"})).get("items", [])
        except Exception as e:
            print("ERR", name, e); time.sleep(3); continue
        time.sleep(0.4)
        for i in got:
            s = max(SequenceMatcher(None, norm(q), norm(i["name"])).ratio(),
                    SequenceMatcher(None, norm(v), norm(i["name"])).ratio() - 0.05)
            if s > score:
                best, score = i, s
        items += got
        if score >= 0.9:
            break
    matches[name] = {"id": best["id"] if best else None, "steam_name": best["name"] if best else None,
                     "score": round(score, 2), "cands": [[i["id"], i["name"]] for i in items[:5]]}
    print(f"{score:.2f}  {name}  ->  {matches[name]['steam_name']}")
    out_path.write_text(json.dumps(matches, indent=1, ensure_ascii=False), encoding="utf-8")
    time.sleep(0.4)
