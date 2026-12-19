# The Pit Report

A ruthless, ESPN-booth-style daily roast column on the Bone Daddy crew's
PitViper sim trading competitions. All money is simulated.

**Live:** https://unclejim7.github.io/The-Pit-Report/

## How it's laid out

| File | What it is |
|---|---|
| `index.html` | Today's edition (copy of the newest dated file) |
| `YYYY-MM-DD.html` | Permanent archive copy of each edition |
| `archive.html` | Searchable list of every edition |
| `editions.json` | Edition index: number, date, headline, teaser, stats |
| `feed.xml` | RSS feed |
| `season.html` | Season standings: Power Rankings, rivalries, titles, crew profit, records, awards, Booth scorecard |
| `trader-<name>.html` | One card per trader: badges, power rank, head to head, record, results, roasts |
| `wrapped.html` | Pit Wrapped: year-in-review story cards per trader, saved as images (tab goes live Dec 31) |
| `receipts.html` | The Receipts: every graded call, the Booth's record by trader |
| `jabs.html` | Jab Hall of Fame: every Jab of the Day, scored against the result |
| `manifest.webmanifest`, `assets/icon-*.png` | Add to Home Screen app icon and settings |
| `og/` | Link-preview images (one per edition, plus `default.png`) |
| `style.css` | Shared styles, matched to the PitViper app's colors and fonts |
| `pit.js` | "Copy for the group chat" button, Next up countdown, Wrapped card saving |
| `scripts/build.py` | Regenerates everything generated (index, archive, feed, season, trader cards, previews) |
| `scripts/pit_extras.py` | Season page, trader cards, preview images and tags, nav ribbon |
| `scripts/pit_more.py` | Power Rankings, rivalries, badges, Next up countdown, Pit Wrapped |
| `scripts/pit_booth.py` | Milestone watch, Tale of the Tape, The Receipts, Jab Hall of Fame, app icons |
| `assets/fonts/` | Open-license fonts used to draw the preview images |
| `skill/the-pit-report/` | The "run tpr" production skill |

## Daily run

1. Write `YYYY-MM-DD.html` (copy yesterday's, change content).
2. Prepend the new entry to `editions.json` and bump `latest_edition`.
3. `python3 scripts/build.py`
4. Commit to `main` and push. GitHub Pages redeploys in about a minute.

Full instructions: `skill/the-pit-report/SKILL.md`.
