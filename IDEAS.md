# The Pit Report: idea backlog

A running list of upgrades. Newest thinking at the top of each section. When
one ships, move it to "Shipped" with the PR number. Daily runs never touch this
file; it's for build sessions.

## Simplify (weekly review, Dec 27)

Last week's three are still open and still hold, rechecked against Dec 21 to 27:

1. **One "Today" box instead of three mentions.** All seven editions carried
   a "Today:" bullet plus the Next up countdown, and the newest adds the Tonight
   link too. Fold the Tonight link into the Next up box and drop the bullet.
   Removes one box and one bullet from the top of every edition.
2. **Crew Board: roast only who moved.** Still the longest or second-longest
   section every day (137 to 151 words). StankGravy, PoliticallyCorrect and
   nagurski got a new "never shows up" joke all seven days. Give non-movers a
   plain row, and cut the Global board paragraph to changes only ("CrucialTaunt
   #1 at +$19,130.23" ran all seven days). Saves about 60 words a day.
3. **Storylines down to Jab of the Day.** The Streaks card restated the
   30-second version again (Dec 27: Pinda's two titles, Xgon's crew win, both
   already bullets). Keep the jab card, drop Streaks. About 35 words.

New this week:

4. **Merge three side pages into one.** The Receipts, Jab Hall of Fame and
   Record Book are all "the history books" and each gets its own chip on the
   Season page (7 chips). One `books.html` with three sections and one chip
   would cut the Season chips to 5 and two pages from the site.

Bugs: none on the site (newest edition, season.html and PindaV69er's card are
clean at 390px, no script errors). In this file, the "Next up" heading went
missing in the Dec 20 review; restored below. Note for the next few days: with
the lights, countdown and sleigh, the headline starts about halfway down a
phone screen. That clears on its own on Jan 2.

## Next up (best bang for the buck)

**On hold (Dec 20):** the edition got crowded, so PR #13 slimmed it down. No new
features on the daily edition until it's had a few weeks to breathe; anything
new goes on its own page or the Season page, not the edition.

1. **A picture with the chat post.** Build writes `og/latest.png` (today's
   preview card). Add one Shortcut step so the morning iMessage arrives with the
   image above the text. Posts with pictures get opened; walls of text get
   skimmed.
2. **Props.** Over/unders next to the Pit Line: "Uncle_Jim Late Night P&L,
   over/under −$2,500", "PindaV69er places a trade: yes +900". Built from each
   trader's history, graded next day in the Receipts alongside the line.
3. **Revenge games.** The Tape flags matchups with history: "Rematch: SlowPonies
   beat Jim by $9 last time", "Jim has lost 3 straight to PindaV69er". Gives
   every on-deck comp a storyline before it starts.
4. **Comp calendar on trader cards.** A GitHub-style grid of every day this
   season: green for wins, red for wipeouts, grey for no-shows. One glance tells
   the story of someone's season.
5. **Pit Fantasy League.** Each crew member drafts three traders at the start
   of Season 2 (J writes the picks into `fantasy.json`). Teams score from
   wins, P&L and power rank; standings update nightly with their own page and
   a weekly Booth roast of the worst GM.

## Later

- **Monthly report card.** On the first edition of each month: a letter grade
  per trader (A to F) from the month's power scores, with a one-line comment.
- **Trader link previews.** A preview image per trader card, so sharing a card
  in the chat shows their record and badges.
- **Comp pages.** One page per finished comp with the full board, roasts and
  jabs, linked from trader logs.
- **Follow system dark mode.** Default to the phone's light or dark setting
  until someone taps the toggle.
- **Site search.** Search every edition, roast and jab from the archive page.
- **Works offline.** A service worker so the home-screen app opens the latest
  edition with no signal.
- **Multi-crew site.** One site where any reader picks their crew and every
  page (masthead, crew board, power, rivalries) switches to it. The hard part
  is collecting every crew's results each night, not the pages; it means a
  much bigger nightly run. Needed if the site takes off beyond Bone Daddy.

## Needs a backend (parked)

- Crew picks game (everyone predicts tonight's winner).
- Push notifications when the edition drops.
- Audio "booth radio" version of the 30-second recap.

## Shipped

- PR #13: slimmer edition (no ticker or stat strip, Tape and odds moved to Season · Tonight, Power as a one-line link)
- PR #12: Sunday jump-bar fix
- PR #10: iMessage auto-post (chat.txt + Shortcut), The Pit Line odds, Trader vs Trader, Season 2 rollover and Record Book, data guardrails
- PR #8: Milestone watch, The Receipts, Jab Hall of Fame, Tale of the Tape, Add to Home Screen
- PR #6: Power Rankings, rivalries, badges, two-voice booth, Next up countdown, Pit Wrapped
- PR #5: nav ribbon redesign
- PR #4: season page, trader cards, link previews, Sunday Awards, catch-up runs, copy button
- PR #3: condensed v2 layout, sectioned by competition
- PR #2: every daily and nightly comp covered
