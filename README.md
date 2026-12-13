# Marvel Champions Campaign

A custom fan campaign for *Marvel Champions: The Card Game*, published with GitHub Pages.

- **index.html**: overview and campaign premise
- **scenarios.html**: scenarios in play order, with setup and campaign effects
- **rules.html**: campaign rules that add to the base game
- **players.html**: one tab per player (4) with hero, aspect, card pool and deck, plus deck checks; reads `data/players.json`
- **log.html**: a campaign log that saves in the browser, with export/import and print
- **style.css**: shared styles (light and dark)

Plain static HTML, no build step. Placeholder text is marked with a yellow dashed box (`<span class="tbd">`).

Marvel Champions is a trademark of Fantasy Flight Games, and Marvel characters are owned by Marvel. This is an unofficial fan project, not affiliated with or endorsed by either.

## Wave 1 data

`heroes.html` and `pools.html` read `data/wave1.json`, built from the MarvelCDB public API:

```sh
mkdir -p /tmp/mcdb && for p in core gob twc cap msm thor bkw drs hlk; do
  curl -s "https://marvelcdb.com/api/public/cards/$p.json" -o /tmp/mcdb/$p.json; done
python3 tools/build-wave1.py /tmp/mcdb data/wave1.json
```

Reprinted cards (MarvelCDB `duplicate_of_code`) are merged into one row, and their copies are added together.

## Player data

`data/players.json` is the shared record of each player's hero, aspect, pool and deck (card codes → copies). Edits made on the Players page are kept as a draft in that browser; use **Download players.json** and commit it over `data/players.json` to make them live for everyone. The Card Pools page's **Left** column subtracts every player's pool from the wave 1 totals.

## All heroes

`data/heroes.json` (every hero with its wave, used by **Buy hero** on the Players page) is built from MarvelCDB too:

```sh
curl -s https://marvelcdb.com/api/public/packs/ -o /tmp/mcdb/packs.json
curl -s "https://marvelcdb.com/api/public/cards/?encounter=1" -o /tmp/mcdb/all.json
python3 tools/build-heroes.py /tmp/mcdb/packs.json /tmp/mcdb/all.json data/heroes.json
```

When a new wave starts, add its first pack to `WAVE_STARTS` in the script.

## All player cards

`data/cards.json` (every aspect, 'Pool and basic card from every wave, used by Card Pools and the Players page) is built with:

```sh
python3 tools/build-cards.py /tmp/mcdb/packs.json /tmp/mcdb/all.json data/cards.json
```

`data/campaign.json` (campaign box reward cards such as Shawarma and Pouches, added to pools by hand on the Players page) is built from the same files:

```sh
python3 tools/build-campaign.py /tmp/mcdb/packs.json /tmp/mcdb/all.json data/campaign.json
```

`data/wave1.json` is still used for each player's starting pool (every wave 1 copy).
