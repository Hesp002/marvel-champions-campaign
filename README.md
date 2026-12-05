# Marvel Champions Campaign

A custom fan campaign for *Marvel Champions: The Card Game*, published with GitHub Pages.

- **index.html**: overview and campaign premise
- **scenarios.html**: scenarios in play order, with setup and campaign effects
- **rules.html**: campaign rules that add to the base game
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
