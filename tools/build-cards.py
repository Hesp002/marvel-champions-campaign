#!/usr/bin/env python3
"""Build data/cards.json: every aspect, basic and 'Pool player card from every pack, by wave.

Usage: build-cards.py <packs.json> <all-cards.json> <output json>
  packs.json:     https://marvelcdb.com/api/public/packs/
  all-cards.json: https://marvelcdb.com/api/public/cards/?encounter=1

Hero signature cards (anything in a card set) and encounter cards are left out.
Reprints (duplicate_of_code) are merged into the original card and their copies added.
"""
import json, re, sys, importlib.util
from collections import OrderedDict, Counter

PACKS, CARDS, OUT = sys.argv[1:4]
here = __file__.rsplit("/", 1)[0]
spec = importlib.util.spec_from_file_location("w1", f"{here}/build-wave1.py")
clean_src = open(f"{here}/build-wave1.py").read()
clean_src = clean_src[clean_src.index("def clean(t):"):clean_src.index("def resources(c):")]
resources_src = open(f"{here}/build-wave1.py").read()
resources_src = resources_src[resources_src.index("def resources(c):"):resources_src.index("cards = []")]
exec(clean_src); exec(resources_src)

hb = open(f"{here}/build-heroes.py").read()
exec(hb[hb.index("WAVE_STARTS"):hb.index("def wave_of")])
packs = {p["code"]: p for p in json.load(open(PACKS))}
starts = sorted((packs[c]["position"], w) for c, w in WAVE_STARTS)
wave_of = lambda pack: max(w for s, w in starts if s <= packs[pack]["position"])

POOLS = ["aggression", "justice", "leadership", "protection", "pool", "basic"]
cards = json.load(open(CARDS))
cards.sort(key=lambda c: (packs[c["pack_code"]]["position"], c["position"]))
by_code = {c["code"]: c for c in cards}
pools = {p: OrderedDict() for p in POOLS}
for c in cards:
    f = c["faction_code"]
    if f not in pools or c.get("card_set_code"): continue
    key = c["code"]
    while by_code.get(key, {}).get("duplicate_of_code"):  # reprints can chain: X-23 -> Storm -> Ms. Marvel
        key = by_code[key]["duplicate_of_code"]
    orig = by_code.get(key, c)
    e = pools[f].setdefault(key, {"code": key, "name": orig["name"], "type": orig["type_name"], "cost": orig.get("cost"),
        "limit": orig.get("deck_limit"), "unique": orig.get("is_unique", False), "traits": orig.get("traits", ""),
        "resources": resources(orig), "text": clean(orig.get("text")), "wave": wave_of(orig["pack_code"]),
        "copies": 0, "packs": [], "url": f"https://marvelcdb.com/card/{key}"})
    e["copies"] += c["quantity"]
    e["packs"].append(f"{packs[c['pack_code']]['name']} ×{c['quantity']}")

out = {"source": "MarvelCDB public API", "pools": {p: list(v.values()) for p, v in pools.items()}}
json.dump(out, open(OUT, "w"), indent=1, ensure_ascii=False)
for p, v in out["pools"].items():
    print(f"{p:11}", len(v), "cards", sum(x["copies"] for x in v), "copies; by wave", dict(sorted(Counter(x["wave"] for x in v).items())))
