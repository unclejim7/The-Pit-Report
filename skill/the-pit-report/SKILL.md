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

## Step 3 · Write `YYYY-MM-DD.html`

Start from the previous edition's file and keep its exact structure, class
names, `<head>`, fonts and theme script. Read `references/page-structure.md`
for each block's markup.

Update:
- `<title>`: `The Pit Report · No. [N] · [Month D, YYYY]`
- Nav: `← [Prev Mon D]` links to the previous file; forward arrow is
  `<span class="nav-disabled">[Next Mon D] →</span>` (build.py turns it live
  tomorrow).
- Ticker: 6 to 10 ALL CAPS items covering every comp (winners, wipeouts, crew
  ranks in public fields), then the exact same items again (seamless loop).
- Masthead vol line: `Vol. I · No. [N] · Est. November 2026 · Bone Daddy Crew`;
  dateline: `From the PitViper Trenches · [Weekday], [Month D, YYYY]`.
- Scoreboard: 4 tiles: Crypto Daily winner, best crew finish in any other comp
  (or "Comps Recapped: N" on a Crypto-only day), active streak, BTC.
- Footer: `The Pit Report · Vol. I, No. [N] · [Month D, YYYY]`.

Sections, in order (morning-recap format):
1. **Headline story** (`.lead-story`): the single best story from ANY comp. The
   Crypto Daily is the default, but an NFL bad beat or a Late Night Crypto
   wipeout takes the headline if it's funnier or bigger. Kicker names the comp.
2. **Last Night's Finals**: one block per finished comp, Crypto Daily first,
   then the rest in the order they finished. Each block: an `h4.comp-head` with
   `.comp-tag` chips (sport/market and Daily/Nightly/Weekly), a one-line
   `.section-sub` roast, and a `.pit-table` final. Crew comps show the whole
   field. Public comps show the winner and top 3, then every Bone Daddy member
   with their real rank (`#14 of 212`).
3. **Today's Live Board**: same block format for every comp in progress, with a
   one-line "Booth says" roast per crew trader. Crypto Daily always; others if
   they've started.
4. **Streak Watch**: streaks and the jab war across ALL comps. Quote jabs and
   dunk on them. Use `.story-card`, `.story-card.gold` (streaks) and
   `.story-card.hot` (wipeouts, jab wars), plus an optional `.pull-quote`.
5. **Crew Hall of Fame (and Mostly Shame)**: record table with brutal scouting
   reports. Mention how each member is doing outside the crew comp when it's
   notable (e.g. "won the Crypto Daily, finished 180th in NFL Sunday").
6. **Global Board Check-In** (`.pit-list`).
7. **On Deck** (`.pit-list`): every upcoming comp, with who from the crew is
   entered, plus the BTC line.
8. **The Booth's Prediction** (`.prediction`): call results across multiple
   comps, and score yesterday's calls (keep the running average).
9. Sign-off (`.sign-off`): `That's the Pit Report. Trade responsibly. Jab irresponsibly.`

Table conventions: money cells get `class="num"`, plus `chg-up` / `chg-dn`.
Leader row gets `class="leader"`; a trader at $0.00 gets `class="wiped"`.
Negative money uses the true minus sign `−` (U+2212), e.g. `−$2,614.46`.

---

## Step 4 · Style Rules (non-negotiable)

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
