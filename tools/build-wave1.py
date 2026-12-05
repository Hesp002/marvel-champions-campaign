#!/usr/bin/env python3
"""Build data/wave1.json from MarvelCDB pack JSON (api/public/cards/<pack>.json).

Usage: build-wave1.py <dir with pack json files> <output json>
"""
import json, re, sys
from collections import OrderedDict

SRC, OUT = sys.argv[1], sys.argv[2]
PACKS = OrderedDict([("core", "Core Set"), ("gob", "The Green Goblin"), ("twc", "The Wrecking Crew"),
    ("cap", "Captain America"), ("msm", "Ms. Marvel"), ("thor", "Thor"), ("bkw", "Black Widow"),
    ("drs", "Doctor Strange"), ("hlk", "Hulk")])
# Aspect each hero's preconstructed deck came with.
STARTER = {"spider_man": "Justice", "captain_marvel": "Leadership", "she_hulk": "Aggression",
    "iron_man": "Aggression", "black_panther": "Protection", "captain_america": "Leadership",
    "ms_marvel": "Protection", "thor": "Aggression", "black_widow": "Justice",
    "doctor_strange": "Protection", "hulk": "Aggression"}
POOLS = ["aggression", "justice", "leadership", "protection", "basic"]

def clean(t):
    if not t: return ""
    # keep only bare <b>, <i>, <p> tags so the page can show MarvelCDB formatting safely
    t = re.sub(r"<(/?)(b|i|p)\b[^>]*>", "\x00\\1\\2\x01", t)
    t = re.sub(r"<[^>]*>", "", t).replace("<", "&lt;").replace(">", "&gt;")
    t = t.replace("\x00", "<").replace("\x01", ">")
    t = re.sub(r"\[\[([^\]]+)\]\]", r"\1", t)
    t = re.sub(r"\[(\w+)\]", lambda m: {"physical": "(physical)", "mental": "(mental)", "energy": "(energy)",
        "wild": "(wild)", "star": "★", "per_hero": "per player"}.get(m.group(1), m.group(1)), t)
    return t

def resources(c):
    r = []
    for k, n in (("physical", "P"), ("mental", "M"), ("energy", "E"), ("wild", "W")):
        r += [n] * (c.get("resource_" + k) or 0)
    return "".join(r)

cards = []
for code in PACKS:
    for c in json.load(open(f"{SRC}/{code}.json")):
        c["_pack"] = code
        cards.append(c)

heroes = []
for c in cards:
    if c["type_code"] != "hero": continue
    ae = c.get("linked_card") or {}
    sig = [x for x in cards if x.get("card_set_code") == c["card_set_code"]
           and x["type_code"] not in ("hero", "alter_ego") and x["faction_code"] == "hero"]
    heroes.append({
        "code": c["card_set_code"], "name": c["name"], "alter_ego": ae.get("name", ""), "pack": PACKS[c["_pack"]],
        "starter": STARTER[c["card_set_code"]], "hp": c.get("health"),
        "thw": c.get("thwart"), "atk": c.get("attack"), "def": c.get("defense"),
        "hand": c.get("hand_size"), "ae_hand": ae.get("hand_size"), "rec": ae.get("recover"),
        "traits": c.get("traits", ""), "ae_traits": ae.get("traits", ""),
        "text": clean(c.get("text")), "ae_text": clean(ae.get("text")),
        "signature": sum(x["quantity"] for x in sig), "url": f"https://marvelcdb.com/card/{c['code']}",
    })

pools = {p: OrderedDict() for p in POOLS}
for c in cards:
    f = c["faction_code"]
    if f not in pools: continue
    key = c.get("duplicate_of_code") or c["code"]
    e = pools[f].setdefault(key, {"code": key, "name": c["name"], "type": c["type_name"], "cost": c.get("cost"),
        "limit": c.get("deck_limit"), "unique": c.get("is_unique", False), "traits": c.get("traits", ""),
        "resources": resources(c), "text": clean(c.get("text")), "copies": 0, "packs": [],
        "url": f"https://marvelcdb.com/card/{key}"})
    e["copies"] += c["quantity"]
    e["packs"].append(f"{PACKS[c['_pack']]} ×{c['quantity']}")

out = {"source": "MarvelCDB public API", "packs": list(PACKS.values()), "heroes": heroes,
       "pools": {p: list(v.values()) for p, v in pools.items()}}
json.dump(out, open(OUT, "w"), indent=1, ensure_ascii=False)
for p, v in out["pools"].items():
    print(p, len(v), "unique", sum(x["copies"] for x in v), "copies")
print(len(heroes), "heroes")
