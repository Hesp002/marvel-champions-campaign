#!/usr/bin/env python3
"""Build data/heroes.json (every hero, with its wave) from MarvelCDB.

Usage: build-heroes.py <packs.json> <all-cards.json> <output json>
  packs.json:     https://marvelcdb.com/api/public/packs/
  all-cards.json: https://marvelcdb.com/api/public/cards/?encounter=1
"""
import json, re, sys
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

def set_aside(name, hero, ae):
    """True if the hero's or alter-ego's text sets this card aside at setup (Valkyrie's Death-Glow, Rogue's Touched)."""
    text = re.sub(r"<[^>]+>", "", (hero.get("text") or "") + "\n" + (ae.get("text") or ""))
    pat = re.escape(name).replace(r"\-", "[- ]")
    return any(re.search(pat, line, re.I) and "Setup" in line and "aside" in line for line in text.split("\n"))

# Starter aspect: Core Set heroes are listed by hand; a pack with one hero comes with the aspect
# it has the most cards of. Boxes with two heroes (and their decks) are left blank.
CORE_STARTER = {"spider_man": "Justice", "captain_marvel": "Leadership", "she_hulk": "Aggression",
                "iron_man": "Aggression", "black_panther": "Protection"}
# Heroes from boxes with two heroes, from the roster in ~/Work/marvel-champions (marvel-champions-roster.html).
BOX_STARTER = {
 "hawkeye": "Leadership",
 "spider_woman": "Aggression + Justice",
 "groot": "Protection",
 "rocket": "Aggression",
 "spectrum": "Leadership",
 "warlock": "All four",
 "ghost_spider": "Protection",
 "spider_man_morales": "Justice",
 "colossus": "Protection",
 "shadowcat": "Aggression",
 "cable": "Leadership",
 "domino": "Justice",
 "bishop": "Leadership",
 "magik": "Aggression",
 "maria_hill": "Leadership",
 "nick_fury": "Justice",
 "tigra": "Aggression",
 "hulkling": "Protection",
 "daredevil": "Justice",
 "echo": "Protection"
}
ASPECTS = ("aggression", "justice", "leadership", "protection", "pool")
def starter(pack):
    heroes_in_pack = {x["card_set_code"] for x in cards if x["pack_code"] == pack and x["type_code"] == "hero"}
    if len(heroes_in_pack) != 1: return None
    counts = {}
    for x in json.load(open(CARDS)):  # include reprints: a pack's own copies count
        if x["pack_code"] == pack and x["faction_code"] in ASPECTS:
            counts[x["faction_code"]] = counts.get(x["faction_code"], 0) + x["quantity"]
    if not counts: return None
    best = max(counts, key=counts.get)
    return "'Pool" if best == "pool" else best.capitalize()

heroes = OrderedDict()
for c in cards:
    if c["type_code"] != "hero" or c["card_set_code"] in heroes: continue
    ae = c.get("linked_card") or {}
    # Signature cards that count toward deck size: the hero's own set, minus the hero card,
    # obligation/nemesis (encounter cards), cards that start in play (permanent) and card backs (hidden).
    # Faction can be an aspect (Spider-Woman's events), so it isn't used to filter.
    sig = [x for x in cards if x.get("card_set_code") == c["card_set_code"]
           and x["type_code"] not in ("hero", "alter_ego", "obligation")
           and x["faction_code"] != "encounter" and not x.get("permanent") and not x.get("hidden")
           and not set_aside(x["name"], c, ae)]
    heroes[c["card_set_code"]] = {
        "code": c["card_set_code"], "name": c["name"], "alter_ego": ae.get("name", ""),
        "pack": packs[c["pack_code"]]["name"], "wave": wave_of(c["pack_code"]),
        "hp": c.get("health"), "thw": c.get("thwart"), "atk": c.get("attack"), "def": c.get("defense"),
        "hand": c.get("hand_size"), "ae_hand": ae.get("hand_size"), "rec": ae.get("recover"),
        "traits": c.get("traits", ""), "ae_traits": ae.get("traits", ""), "signature": sum(x["quantity"] for x in sig),
        "text": clean(c.get("text")), "ae_text": clean(ae.get("text")), "starter": starter(c["pack_code"]),
        "url": f"https://marvelcdb.com/card/{c['code']}",
    }
for code, aspect in {**CORE_STARTER, **BOX_STARTER}.items(): heroes[code]["starter"] = aspect
json.dump(list(heroes.values()), open(OUT, "w"), indent=1, ensure_ascii=False)
from collections import Counter
print(len(heroes), "heroes;", dict(Counter(h["wave"] for h in heroes.values())))
