# The Pit Report · Page Structure Reference (v2, condensed)

The newest edition with `<main class="pit2">` is the canonical template (first:
`2026-12-17.html`, No. 22). Copy it and change content only. Editions before
No. 22 use the retired v1 layout (`.pit-body`, `.lead-story`, `.pit-table`);
they still render, but never copy them.

Design follows the PitViper app's tokens (all in `style.css`): light "paper"
default, cobalt `#0a21c0`, green up, red down, obsidian dark mode. Each comp
type has its own color: Crypto Daily cobalt, Late Night teal, NFL green,
College Football amber, Crew gray.

Budget: 600 to 800 visible words, hard cap 850 (build.py enforces it).

## `<head>` (copy verbatim, change title and description)

```html
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>The Pit Report · No. [N] · [Month D, YYYY]</title>
<meta name="description" content="[one-line teaser]">
<meta name="theme-color" content="#f2f3f7">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Bricolage+Grotesque:opsz,wght@12..96,500..800&family=Archivo:wght@400;500;600;700&family=IBM+Plex+Mono:wght@400;500;600&family=Kaushan+Script&display=swap" rel="stylesheet">
<link rel="stylesheet" href="style.css">
<link rel="alternate" type="application/rss+xml" title="The Pit Report RSS Feed" href="feed.xml">
```

## Nav and ticker

```html
<nav class="edition-nav" aria-label="The Pit Report">
  <!-- build.py replaces this whole block on every run; keep whatever was copied -->
</nav>

<div class="ticker-wrap" aria-hidden="true">
  <div class="ticker-track">
    <span>[SHORT ALL CAPS ITEM]</span><span class="ticker-dot">◆</span>
    <!-- 5 to 7 items, then the SAME items again for a seamless loop -->
  </div>
</div>
```

## Masthead and jump bar

```html
<header class="mast2">
  <h1 class="masthead-title">The Pit Report</h1>
  <div class="mast2-meta">
    <span>No. [N]</span><span>[Weekday], [Month D, YYYY]</span><span>Bone Daddy Crew</span><span class="readtime">[X] min read</span>
  </div>
  <hr class="masthead-rule">
</header>

<nav class="jumpbar" aria-label="Jump to a competition">
  <div class="jumpbar-inner">
    <a href="#crypto-daily"><span class="dot crypto"></span>Crypto Daily</a>
    <a href="#late-night"><span class="dot night"></span>Late Night</a>
    <a href="#nfl"><span class="dot nfl"></span>NFL</a>
    <a href="#cfb"><span class="dot cfb"></span>College FB</a>
    <a href="#crew"><span class="dot crew"></span>Crew Board</a>
    <a href="#call"><span class="dot call"></span>The Call</a>
  </div>
</nav>
```

Only include chips for sections that exist on the page today.

## Main column

Everything below lives in `<main class="pit2">`.

### Top story, 30-second version, strip

```html
<section class="top-story">
  <div class="lead-kicker">[Comp(s)] · [Day Mon D]</div>
  <h2 class="lead-headline">[Headline, ~14 words max]</h2>
  <p class="dek">[One sentence.]</p>

  <div class="tldr">
    <div class="tldr-label">The 30-second version</div>
    <ul>
      <li><strong>[Who did what]</strong> at <span class="chg-up">+$X</span>. [Short kicker.]</li>
      <!-- 3 or 4 bullets total; last one is usually "Tonight: ..." -->
    </ul>
  </div>

  <div class="strip">
    <div class="strip-item"><div class="strip-label">Crypto Daily</div><div class="strip-value">[Winner]</div><div class="strip-sub chg-up">+$X</div></div>
    <!-- 4 tiles: comp winners first, then a crew stat or streak, then Bitcoin -->
  </div>
</section>
```

### Sunday Awards (Sundays only, right after the top story)

```html
<section class="awards" id="awards">
  <h3 class="section-head">Sunday Awards</h3>
  <div class="award-grid">
    <div class="award"><div class="award-name">MVP</div><div class="award-who">[Trader]</div><p>[≤25 words]</p></div>
    <div class="award"><div class="award-name">Bust of the Week</div><div class="award-who">[Trader]</div><p>[≤25 words]</p></div>
    <div class="award"><div class="award-name">Jab of the Week</div><div class="award-who">[Trader]</div><p>"[jab]" [≤25 words]</p></div>
    <div class="award"><div class="award-name">Biggest Choke</div><div class="award-who">[Trader]</div><p>[≤25 words]</p></div>
  </div>
</section>
```

Jump bar chip, first: `<a href="#awards"><span class="dot awards"></span>Awards</a>`.

### Comp section (one per competition)

Classes and ids: `comp crypto` / `#crypto-daily`, `comp night` / `#late-night`,
`comp nfl` / `#nfl`, `comp cfb` / `#cfb`. A new comp type gets its own id and
the closest color class.

```html
<section class="comp night" id="late-night">
  <div class="comp-top">
    <h2>🌙 Late Night Crypto</h2>
    <div class="comp-sub">Public · 9:00 PM · $2,500</div>
  </div>
  <div class="comp-body">

    <div class="phase">
      <div class="phase-head"><span class="pill final">Final</span> Wed Dec 16 <span class="phase-meta">4 entered</span></div>
      <ol class="board">
        <li class="win"><span class="rk">1</span><span class="nm">[Winner]</span><span class="pl chg-up">+$X</span><span class="roast">[≤15 words]</span></li>
        <li><span class="rk">2</span><span class="nm">[Trader]</span><span class="pl">$0</span><span class="roast">[≤15 words]</span></li>
        <!-- public field: after top 3, every Bone Daddy member with real rank, e.g. <span class="rk">14</span> -->
        <li class="bust"><span class="rk">4</span><span class="nm">[Wiped]</span><span class="pl chg-dn">−$9,786</span><span class="roast">[≤15 words]</span></li>
      </ol>
      <p class="take"><b>Booth's take:</b> [≤35 words]</p>
      <!-- or, in 1 or 2 comps per edition, the two-voice booth instead of .take: -->
      <div class="booth2">
        <p class="pbp"><b>Chip</b>[play-by-play, hype, ALL CAPS energy, ≤20 words]</p>
        <p class="color"><b>The Professor</b>[color, dry, cites one exact number, ≤20 words]</p>
      </div>
    </div>

    <div class="phase">
      <div class="phase-head"><span class="pill live">Live</span> Thu Dec 17 <span class="phase-meta">1 entered</span></div>
      <ol class="board">...</ol>
    </div>

    <div class="phase">
      <div class="phase-head"><span class="pill next">Tonight</span> Thu Dec 17, 9:00 PM <span class="phase-meta">4 entered</span></div>
      <p class="entered">Entered: <span class="who-list">[names]</span>. [Optional short kicker.]</p>
    </div>

    <p class="fine">[Optional: carryover or missing-data note]</p>
  </div>
</section>
```

Pills: `final` (Final), `live` (Live), `next` (Tonight, or a date like `Sat Dec 19`).
Skip any phase that has nothing in it.

### Storylines (exactly 2 cards)

```html
<section id="storylines">
  <h3 class="section-head">Storylines</h3>
  <div class="stories">
    <article class="story-card gold"><h4 class="card-head">Streaks</h4><p>[≤45 words]</p></article>
    <article class="story-card hot"><h4 class="card-head">Jab of the Day</h4><p>[quote the jab, ≤45 words]</p></article>
  </div>
</section>
```

### Crew Board with folded Global board

```html
<section class="comp crew" id="crew">
  <div class="comp-top">
    <h2>Crew Board</h2>
    <div class="comp-sub">Crew comp profit · [N] finished</div>
  </div>
  <div class="comp-body">
    <ol class="board">
      <li><span class="rk">1</span><span class="nm">[Member]</span><span class="pl chg-up">+$X</span><span class="roast">[≤12 words]</span></li>
    </ol>
    <details class="more">
      <summary>Global board</summary>
      <div class="more-body"><ul><li><strong>[Name]</strong> [one line]</li></ul></div>
    </details>
  </div>
</section>
```

### The Call and sign-off

```html
<section id="call">
  <h3 class="section-head">The Call</h3>
  <div class="prediction">
    <p class="scorecard">Yesterday X for Y · Season A for B (.CCC)</p>
    <ol class="call-list"><li>[One-line call]</li></ol>
  </div>
</section>

<div class="sign-off">That's the Pit Report. Trade responsibly. Jab irresponsibly.</div>
```

## Added by build.py (don't write these yourself)

- Open Graph / Twitter preview tags between `<!-- og:start -->` and `<!-- og:end -->` in `<head>`
- `<a class="nm" href="trader-<name>.html">` links around trader names in `.board` rows
- The "Copy for the group chat" button in `.tldr` and `<script src="pit.js" defer>`
- The entire nav ribbon: `‹ No. N Mon D ›` date pager, Latest / Archive / Season
  tabs and the theme toggle, worked out from editions.json
- Badges inside trader names (🔥 hot streak, 👑 most titles, 💀 wipeout club,
  🧊 ice cold), computed as of each edition's date
- `<!-- auto:power:start -->` Sunday Power Rankings section (after the awards)
  plus its `Power` jump-bar chip
- `<!-- auto:nextup:start -->` Next up countdown under the 30-second version,
  from `starts` in `stats.comps`
- `<!-- auto:watch:start -->` Milestone watch at the end of the top story
- `<!-- auto:tape:start -->` Tale of the Tape before Storylines, plus its `Tape`
  jump-bar chip, from `entrants` in `stats.comps`
- `<!-- app:start -->` home-screen app tags in `<head>`

Anything between `<!-- auto:...:start -->` and `<!-- auto:...:end -->` is
rebuilt every run and does not count toward the word cap. Leave those blocks
alone when you copy yesterday's file.

Copying yesterday's file already brings these along. That's fine: build.py
re-checks them every run.

## Footer and theme script

```html
<footer class="page-footer">
  <p>The Pit Report · Vol. I, No. [N] · [Month D, YYYY]</p>
  <p>A Bone Daddy crew column. All money simulated. Not affiliated with PitViper. Roasts are friendly fire.</p>
  <p><a href="archive.html">📁 Archive</a> · <a href="feed.xml">RSS Feed</a></p>
</footer>
```

Copy the `<script>` block before `</body>` from the previous edition exactly. It
toggles `body.dark-mode` and remembers the choice in localStorage (key `pit-theme`).
