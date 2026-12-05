#!/usr/bin/env python3
"""Build data/heroes.json (every hero, with its wave) from MarvelCDB.

Usage: build-heroes.py <packs.json> <all-cards.json> <output json>
  packs.json:     https://marvelcdb.com/api/public/packs/
  all-cards.json: https://marvelcdb.com/api/public/cards/?encounter=1
"""
import json, sys
from collections import OrderedDict

PACKS, CARDS, OUT = sys.argv[1:4]
# First pack of each wave (by MarvelCDB position); a pack belongs to the latest wave started at or before it.
WAVE_STARTS = [("core", 1), ("trors", 2), ("gmw", 3), ("mts", 4), ("sm", 5), ("mut_gen", 6),
               ("next_evol", 7), ("aoa", 8), ("aos", 9), ("cw", 10), ("fne", 11)]
packs = {p["code"]: p for p in json.load(open(PACKS))}
starts = sorted((packs[c]["position"], w) for c, w in WAVE_STARTS)
def wave_of(pack):
    pos = packs[pack]["position"]
    return max(w for s, w in starts if s <= pos)

cards = [c for c in json.load(open(CARDS)) if not c.get("duplicate_of_code")]
cards.sort(key=lambda c: (packs[c["pack_code"]]["position"], c["position"]))
heroes = OrderedDict()
for c in cards:
    if c["type_code"] != "hero" or c["card_set_code"] in heroes: continue
    ae = c.get("linked_card") or {}
    sig = [x for x in cards if x.get("card_set_code") == c["card_set_code"]
           and x["type_code"] not in ("hero", "alter_ego") and x["faction_code"] == "hero"]
    heroes[c["card_set_code"]] = {
        "code": c["card_set_code"], "name": c["name"], "alter_ego": ae.get("name", ""),
        "pack": packs[c["pack_code"]]["name"], "wave": wave_of(c["pack_code"]),
        "hp": c.get("health"), "thw": c.get("thwart"), "atk": c.get("attack"), "def": c.get("defense"),
        "hand": c.get("hand_size"), "ae_hand": ae.get("hand_size"), "rec": ae.get("recover"),
        "traits": c.get("traits", ""), "signature": sum(x["quantity"] for x in sig),
        "url": f"https://marvelcdb.com/card/{c['code']}",
    }
json.dump(list(heroes.values()), open(OUT, "w"), indent=1, ensure_ascii=False)
from collections import Counter
print(len(heroes), "heroes;", dict(Counter(h["wave"] for h in heroes.values())))
