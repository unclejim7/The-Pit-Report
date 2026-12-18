---
name: the-pit-report
description: Produce a new edition of The Pit Report, a ruthless ESPN-booth-style daily roast column on ALL of the Bone Daddy crew's daily and nightly PitViper sim trading competitions (Crypto Daily, Late Night Crypto, NFL, College Football and any others), published to GitHub Pages at unclejim7/The-Pit-Report (unclejim7.github.io/The-Pit-Report). Use whenever the user types "run tpr", "run the pit report", "new pit report", or the Daily Pit Report scheduled task fires. Governs the full sequence: read PitViper (read-only), write the edition HTML, update editions.json, run the build script, and push.
---

# The Pit Report · Production Skill

A daily roast-comic recap of J's PitViper sim trading competitions. J trades as
**Uncle_Jim** in the crew **Bone Daddy**. All money is simulated.

**Live site:** unclejim7.github.io/The-Pit-Report
**Repo:** github.com/unclejim7/The-Pit-Report (publishes from `main`, repo root)

---

## Files Per Run

You hand-write TWO things. The build script writes the rest.

| File | Who writes it |
|---|---|
| `YYYY-MM-DD.html` | You. Today's edition. |
| `editions.json` | You. Prepend today's entry, bump `latest_edition`. |
| `index.html` | `scripts/build.py` (copy of today's file) |
| `archive.html` | `scripts/build.py` (from editions.json) |
| `feed.xml` | `scripts/build.py` (from editions.json) |
| `[prev-date].html` | `scripts/build.py` (forward arrow becomes a live link) |
| `style.css` | Nobody, unless the design changes. Shared by every page. |

Never hand-edit `index.html`, `archive.html` or `feed.xml`.

---

## Step 1 · Orient

1. Get today's date in America/Chicago.
2. Get the repo: use the local clone if there is one (`git pull` first), otherwise
   read files from GitHub.
3. From `editions.json`: `latest_edition` + 1 is today's number. The top entry is
   the previous edition (its `filename` and `date`). Read that previous edition's
   HTML: it is your template AND your memory of running storylines and jokes
   already used.

---

## Step 2 · Gather Data (PitViper MCP, READ-ONLY)

NEVER place bets, click trade buttons, or send jabs. Read only.

**Coverage rule: EVERY daily and nightly competition, not just the Crypto Daily.**
That means the Bone Daddy Crypto Daily plus every other comp Uncle_Jim or any
Bone Daddy member entered: Late Night Crypto, NFL (Sunday, Monday, Thursday,
Wednesday slates), College Football, and anything new that shows up. If a crew
member was in it, it gets covered.

1. `pitviper_status`: confirm signed in, list current competitions.
2. `pitviper_open /groups/369a398b-7825-4c43-b736-52022e8c8b46`: Bone Daddy crew
   page (past results, streaks, competition record table, crew leaderboard).
3. `pitviper_open /discover` (toggle "Show finished") plus `pitviper_status` and
   `pitviper_portfolio`: build the **comp list**:
   - **Finished**: every comp that went Final since the previous edition was
     written. Check the previous edition's `stats.comps` in editions.json: any
     comp it listed as `live` or `upcoming` that is now Final MUST be recapped
     today, even if it finished two days ago. Nothing falls through the cracks.
   - **Live**: every comp in progress right now.
   - **Upcoming**: every comp opening in the next ~36 hours.
4. `pitviper_open /competitions/<id>` (or `pitviper_competition_book`) for EVERY
   finished and live comp on the list: field size, rank, equity, P&L, open
   positions, jabs. For big public fields (NFL, Late Night Crypto), capture the
   winner and top 3 plus EVERY Bone Daddy member's rank out of the field.
5. `pitviper_open /leaderboard`: global all-time board.
6. BTC price from the discover page.

Every number in the edition comes from these pages. Compute differences
exactly. If a comp's page fails to load, say so in that comp's block rather
than guessing, and keep it on the list so tomorrow's edition retries it.

---

## Step 3 · Write `YYYY-MM-DD.html` (v2 condensed format)

**Readers skim. The whole edition must read in about 3 minutes: 600 to 800
visible words, hard cap 850 (ticker not counted).** Count before you publish.
If you're over, cut roasts and storylines, never numbers in the result rows.

Start from the newest edition that uses `<main class="pit2">` (No. 22, Dec 17,
2026 is the first). Copy it and change content only: same `<head>`, nav,
ticker, `.mast2` masthead, `.jumpbar`, comp sections, footer and theme script.
Older editions use the retired v1 layout; never copy them. Read
`references/page-structure.md` for every block's markup.

Update:
- `<title>`: `The Pit Report · No. [N] · [Month D, YYYY]`
- Nav: `← [Prev Mon D]` links to the previous file; forward arrow is
  `<span class="nav-disabled">[Next Mon D] →</span>` (build.py turns it live
  tomorrow).
- Ticker: 5 to 7 short ALL CAPS items, then the exact same items again.
- `.mast2-meta`: `No. [N]`, `[Weekday], [Month D, YYYY]`, `Bone Daddy Crew`,
  and the read time (`[words ÷ 250, rounded to nearest] min read`; build.py prints the number).
- `.jumpbar`: one chip per comp section on the page, then Crew Board and The
  Call. Only link sections that exist today.
- Footer: `The Pit Report · Vol. I, No. [N] · [Month D, YYYY]`.

Page order:
1. **Top story** (`.top-story`): kicker naming the comp(s), headline (max ~14
   words, from ANY comp), one-sentence dek, then:
   - **The 30-second version** (`.tldr`): exactly 3 or 4 bullets, each one line
     on a phone where possible. Whole story here; someone who reads only this
     box knows what happened and what's on tonight.
   - **Strip** (`.strip`): 4 tiles: each finished comp's winner (Crypto Daily
     first), crew comps finished or a streak, and BTC.
2. **One `<section class="comp ...">` per competition**, in this order: Crypto
   Daily (`crypto`), Late Night Crypto (`night`), NFL (`nfl`), College Football
   (`cfb`), then any other comp (`crypto` for crypto markets, otherwise pick
   the closest). Each comp section holds its own timeline, in order:
   - `Final` phase: last night's result as a `.board` (rank, name, P&L, one
     roast line of 15 words max). Crew comps: full field. Public comps: top 3,
     then every Bone Daddy member with their real rank. Winner row gets
     `class="win"`, a wipeout ($0 or near it) `class="bust"`.
   - Optional `.take`: one "Booth's take" line, 35 words max.
   - `Live` phase: today's board if it's running.
   - `Tonight` / upcoming phase: time, matchup, who from the crew is entered.
   - Optional `.fine` line for carryovers or missing data.
   A comp with nothing finished, live or upcoming today does not get a section.
3. **Storylines** (`.stories`): exactly 2 cards, 45 words max each. Usually
   streaks (`gold`) and Jab of the Day (`hot`, quote the jab).
4. **Crew Board** (`.comp.crew`): crew comp profit, best to worst, one roast
   line per member (12 words max), members with a real record only. Global
   board goes inside `<details class="more">` as 3 to 4 bullets max.
5. **The Call** (`.prediction`): one scorecard line (yesterday X for Y, season
   record and average), then 3 or 4 numbered calls, one line each.
6. Sign-off (`.sign-off`): `That's the Pit Report. Trade responsibly. Jab irresponsibly.`

Number conventions: `.pl` gets `chg-up` / `chg-dn`; negatives use the true
minus sign `−` (U+2212), e.g. `−$2,614.46`. Inline money in prose gets a
`<span class="chg-up">` / `chg-dn` too.

---

## Step 4 · Style Rules (non-negotiable)

- SHORT beats long. One great line, not three good ones. If a joke needs a
  setup paragraph, cut it.
- RUTHLESS roast-comic energy. Everyone gets roasted, Uncle_Jim included (he's an
  accountant, use it).
- Absurd comparisons. Call out all-in bets, tiny profit on huge risk, wipeouts,
  choking, no-shows, hypocritical jabs.
- ALL CAPS for emphasis. Fresh jokes daily: check the previous edition and do not
  recycle lines.
- Build running storylines across days (streaks, rivalries, grudges). Reference
  what the Booth predicted yesterday and whether it came true.
- Friendly fire only: roast trading, handles, results, comp behavior. Nothing
  about real life, looks, identity, nothing hateful.
- **NO EM DASHES. Ever.** (build.py refuses to run if it finds one.)

---

## Step 5 · Update `editions.json`

Prepend (newest first) and set `latest_edition` to N:

```json
{
  "edition": 2,
  "date": "2026-11-26",
  "day_of_week": "Thursday",
  "filename": "2026-11-26.html",
  "headline": "[Lead headline]",
  "teaser": "[2 to 3 sentence roast teaser]",
  "stats": {
    "btc": 59115,
    "winner": "[yesterday's winner]",
    "winner_pnl": 6068.13,
    "leader": "[today's live leader]",
    "uncle_jim_pnl": 1284.39,
    "uncle_jim_rank": 3,
    "streak": "Uncle_Jim W4",
    "crew_comps_finished": 29,
    "comps": [
      {"name": "Crypto Daily, Wed Nov 25", "id": "<competition id>", "status": "final", "winner": "Uncle_Jim", "winner_pnl": 10964.94, "field": 5, "uncle_jim_rank": 1},
      {"name": "Late Night Crypto, Wed Nov 25", "id": "<competition id>", "status": "final", "winner": "<handle>", "winner_pnl": 0, "field": 140, "uncle_jim_rank": 37},
      {"name": "Crypto Daily, Thu Nov 26", "id": "<competition id>", "status": "live"},
      {"name": "NFL Thursday", "id": "<competition id>", "status": "upcoming"}
    ]
  }
}
```

Include whatever stats you gathered; omit any you could not get. `stats.comps`
is REQUIRED: list every comp you recapped (`final`), showed live (`live`), or
put On Deck (`upcoming`), with its competition id. Tomorrow's run uses it to
make sure every `live`/`upcoming` comp gets its final recap.

---

## Step 6 · Build

From the repo root:

```bash
python3 scripts/build.py
```

It copies today's file to `index.html`, regenerates `archive.html` and
`feed.xml`, patches the previous edition's forward arrow, and checks for em
dashes and missing files. Fix anything it reports and re-run.

---

## Step 7 · Publish

Commit everything to `main` in one commit, message
`The Pit Report No. [N]: [Month D, YYYY]`, and push (local `git push`, or the
GitHub tools' multi-file push if there is no clone). GitHub Pages redeploys in
about a minute.

Finish with a short production note: edition number, lead headline, yesterday's
winner, the live link (`https://unclejim7.github.io/The-Pit-Report/YYYY-MM-DD.html`),
and any data gaps.
