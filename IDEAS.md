# The Pit Report: idea backlog

A running list of upgrades. Newest thinking at the top of each section. When
one ships, move it to "Shipped" with the PR number. Daily runs never touch this
file; it's for build sessions.

## Next up (best bang for the buck)

1. **Auto-post to the group chat.** After each nightly build, post the 30-second
   version plus link straight into the crew chat (Discord webhook, GroupMe bot
   or Telegram bot; iMessage can't be automated). The report comes to them
   instead of waiting to be opened. Needs: which app the crew uses, and a
   webhook URL stored on the Minisforum, never in the repo.
2. **The Pit Line.** Vegas-style odds for tonight's comps (Uncle_Jim +150,
   PindaV69er +2500), auto-built from power score, form and head to head. Next
   day the Booth grades the line. Pure ESPN, and it gives every crew member a
   number to be offended by.
3. **Trader vs Trader.** A compare page: pick two handles and see head to head,
   side-by-side results, shared comps and who jabbed whom. Shareable URL per
   matchup (compare.html#Uncle_Jim-vs-SlowPonies), so arguments end with a link.
4. **Season 2 rollover and Record Book.** Jan 1 is close: freeze Season 1
   standings to `season-1.html`, start Season 2 fresh, and add an all-time Record
   Book page where each record shows who set it, when, and who it beat.
5. **Data guardrails.** build.py warns when the nightly run skips the new
   fields: `calls_graded` doesn't add up to `booth.day_hits`, a Jab of the Day
   is quoted with no `jabs` entry, an upcoming comp has no `starts` or
   `entrants`. Keeps the Receipts, Jab Hall of Fame and the Tape from going
   quietly stale.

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
- **Season 2 rollover.** On Jan 1: archive Season 1 standings to
  `season-1.html` and reset the season page.

## Needs a backend (parked)

- Crew picks game (everyone predicts tonight's winner).
- Push notifications when the edition drops.
- Audio "booth radio" version of the 30-second recap.

## Shipped

- PR #8: Milestone watch, The Receipts, Jab Hall of Fame, Tale of the Tape, Add to Home Screen
- PR #6: Power Rankings, rivalries, badges, two-voice booth, Next up countdown, Pit Wrapped
- PR #5: nav ribbon redesign
- PR #4: season page, trader cards, link previews, Sunday Awards, catch-up runs, copy button
- PR #3: condensed v2 layout, sectioned by competition
- PR #2: every daily and nightly comp covered
