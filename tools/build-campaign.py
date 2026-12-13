#!/usr/bin/env python3
"""Build data/campaign.json: player cards from the campaign boxes' campaign sets (Shawarma, Pouches...).

Usage: build-campaign.py <packs.json> <all-cards.json> <output json>
  packs.json:     https://marvelcdb.com/api/public/packs/
  all-cards.json: https://marvelcdb.com/api/public/cards/?encounter=1

Only cards a player can put in a deck (ally, event, resource, support, upgrade, player side scheme).
Double-sided cards are one entry under the front's code; the back's name is added when it differs.
A back face whose front is not a player card (Cosmo, Magneto...) is kept under its own code.
"""
import json, re, sys
from collections import Counter

PACKS, CARDS, OUT = sys.argv[1:4]
here = __file__.rsplit("/", 1)[0]
src = open(f"{here}/build-wave1.py").read()
exec(src[src.index("def clean(t):"):src.index("def resources(c):")])
exec(src[src.index("def resources(c):"):src.index("cards = []")])
hb = open(f"{here}/build-heroes.py").read()
exec(hb[hb.index("WAVE_STARTS"):hb.index("def wave_of")])
packs = {p["code"]: p for p in json.load(open(PACKS))}
starts = sorted((packs[c]["position"], w) for c, w in WAVE_STARTS)
wave_of = lambda pack: max(w for s, w in starts if s <= packs[pack]["position"])

PLAYER = {"ally", "event", "resource", "support", "upgrade", "player_side_scheme"}
cards = [c for c in json.load(open(CARDS)) if c.get("faction_code") == "campaign"]
cards.sort(key=lambda c: (packs[c["pack_code"]]["position"], c["position"], c["code"]))
by_code = {c["code"]: c for c in cards}

out = []
for c in cards:
    if c["type_code"] not in PLAYER: continue
    code = c["code"]
    if code.endswith("b") and by_code.get(code[:-1] + "a", {}).get("type_code") in PLAYER: continue  # back of a player card
    name = c["name"]
    back = by_code.get(code[:-1] + "b") if code.endswith("a") else None
    if back and back["type_code"] in PLAYER and back["name"] != name: name += " / " + back["name"]
    out.append({"code": code, "name": name, "type": c["type_name"], "cost": c.get("cost"),
        "limit": c.get("deck_limit"), "unique": c.get("is_unique", False), "traits": c.get("traits", ""),
        "resources": resources(c), "text": clean(c.get("text")), "wave": wave_of(c["pack_code"]),
        "copies": c["quantity"], "box": packs[c["pack_code"]]["name"], "set": c.get("card_set_name") or "",
        "url": f"https://marvelcdb.com/card/{code}"})

json.dump({"source": "MarvelCDB public API", "cards": out}, open(OUT, "w"), indent=1, ensure_ascii=False)
print(len(out), "campaign cards;", dict(Counter(x["box"] for x in out)))
