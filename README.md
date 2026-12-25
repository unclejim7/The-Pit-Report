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
| `season.html` | Season standings: Tonight (odds, Tale of the Tape, Milestone watch), Power Rankings, rivalries, titles, crew profit, records, awards, Booth scorecard |
| `trader-<name>.html` | One card per trader: badges, power rank, head to head, record, results, roasts |
| `wrapped.html` | Pit Wrapped: year-in-review story cards per trader, saved as images (tab goes live Dec 31) |
| `receipts.html` | The Receipts: every graded call, the Booth's record by trader |
| `jabs.html` | Jab Hall of Fame: every Jab of the Day, scored against the result |
| `records.html` | The Record Book: all-time records, who holds them and whose they broke |
| `compare.html`, `compare.js` | Trader vs Trader: pick two handles, shareable link per matchup |
| `season-N.html` | Frozen final standings for each finished season |
| `chat.txt` | Today's 30-second version as plain text, for the iMessage Shortcut |
| `manifest.webmanifest`, `assets/icon-*.png` | Add to Home Screen app icon and settings |
| `og/` | Link-preview images (one per edition, plus `default.png`) |
| `style.css` | Shared styles, matched to the PitViper app's colors and fonts |
| `pit.js` | "Copy for the group chat" button, Next up countdown, Wrapped card saving |
| `snow.js` | New Year and Season 2 countdown, holiday snow, Christmas lights plus Santa and reindeer over the masthead, Dec 1 through Jan 1 (Central), off for "reduce motion" |
| `scripts/build.py` | Regenerates everything generated (index, archive, feed, season, trader cards, previews) |
| `scripts/pit_extras.py` | Season page, trader cards, preview images and tags, nav ribbon |
| `scripts/pit_more.py` | Power Rankings, rivalries, badges, Next up countdown, Pit Wrapped |
| `scripts/pit_booth.py` | Milestone watch, Tale of the Tape, The Pit Line odds, The Receipts, Jab Hall of Fame, Record Book, Trader vs Trader, app icons |
| `assets/fonts/` | Open-license fonts used to draw the preview images |
| `skill/the-pit-report/` | The "run tpr" production skill |

## Daily run

1. Write `YYYY-MM-DD.html` (copy yesterday's, change content).
2. Prepend the new entry to `editions.json` and bump `latest_edition`.
3. `python3 scripts/build.py`
4. Commit to `main` and push. GitHub Pages redeploys in about a minute.

Full instructions: `skill/the-pit-report/SKILL.md`.

## Posting to the iMessage group chat

iMessage can't be posted to from a server, so the phone does it. Every build
writes `chat.txt` (the 30-second version plus the link), and an iPhone
Shortcuts automation sends it to the group each morning:

1. Shortcuts app → **Automation** → **+** → **Time of Day**: 7:00 AM, Daily,
   **Run Immediately** (turn off "Notify When Run" if you like).
2. Action **Get Contents of URL**:
   `https://unclejim7.github.io/The-Pit-Report/chat.txt`
3. (Optional, skips stale posts) **Format Date**: Current Date, custom format
   `MMMM d, yyyy`. Then **If** Contents of URL **contains** Formatted Date.
4. Action **Send Message**: Message = Contents of URL, Recipients = the crew
   group chat. Tap the arrow and turn **Show When Run** off.
5. (Optional) **End If**.

The report posts from your number, so it looks like you sent it. To test, tap
the automation and choose Run.
