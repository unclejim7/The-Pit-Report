# The Pit Report: idea backlog

A running list of upgrades. Newest thinking at the top of each section. When
one ships, move it to "Shipped" with the PR number. Daily runs never touch this
file; it's for build sessions.

## Next up (best bang for the buck)

1. **Milestone watch.** An auto block in each edition: "Uncle_Jim is 1 Crypto
   Daily win from tying his own W8 record", "SlowPonies is 1 wipeout from 10 on
   the year". Built from stats.results, so the run doesn't write it. Gives
   readers a reason to check back tomorrow.
2. **The Receipts.** Save every call The Call makes (`stats.calls`: call,
   subject, hit or miss) and build a receipts page: the Booth's record by
   trader ("0 for 6 picking SlowPonies to finish green"), best and worst calls.
3. **Jab Hall of Fame.** Save every Jab of the Day (`stats.jabs`: from, to,
   text, time, and how the sender finished). The page ranks jabs by irony:
   sender jabbed and then lost the most.
4. **Tale of the Tape.** Before a big comp (NFL Sunday, any public comp with 4+
   crew), an auto-built preview: each entrant's form, power rank and head to
   head vs the rest of the field.
5. **Add to Home Screen.** Web app manifest and icon so the site opens like an
   app from the home screen. No server needed.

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

- PR #6: Power Rankings, rivalries, badges, two-voice booth, Next up countdown, Pit Wrapped
- PR #5: nav ribbon redesign
- PR #4: season page, trader cards, link previews, Sunday Awards, catch-up runs, copy button
- PR #3: condensed v2 layout, sectioned by competition
- PR #2: every daily and nightly comp covered
