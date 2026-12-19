#!/usr/bin/env python3
"""Rebuild The Pit Report's generated files from editions.json.

Run from the repo root after writing today's YYYY-MM-DD.html and adding its
entry to the top of editions.json:

    python3 scripts/build.py

It does these things, and nothing else:
  1. previous edition: its disabled forward arrow becomes a live link to today
  2. link previews: og/YYYY-MM-DD.png for the newest edition (and any missing),
     plus Open Graph tags in every edition's <head>
  3. v2 editions: trader names link to their card (with badges), copy button,
     Sunday Power Rankings block, next-up countdown, Milestone watch, Tale of
     the Tape, home-screen app tags, and the nav ribbon
  4. index.html   <- exact copy of the newest edition's file
  5. archive.html, feed.xml, season.html, wrapped.html, receipts.html, jabs.html
     and trader-<name>.html, all
     regenerated from editions.json

It also fails loudly if any edition HTML contains an em dash, or if the newest
edition uses the v2 layout (<main class="pit2">) and runs over WORD_CAP words
(SUNDAY_CAP on a Sunday, which carries the weekly awards).
"""
import html
import json
import re
import shutil
import sys
from datetime import date, datetime
from email.utils import format_datetime
from pathlib import Path
from zoneinfo import ZoneInfo

import pit_extras
import pit_more
import pit_booth

ROOT = Path(__file__).resolve().parent.parent
CENTRAL = ZoneInfo("America/Chicago")
WORD_CAP = 850
SUNDAY_CAP = 950
FONTS = ("https://fonts.googleapis.com/css2?family=Bricolage+Grotesque:opsz,wght@12..96,500..800"
         "&family=Archivo:wght@400;500;600;700&family=IBM+Plex+Mono:wght@400;500;600"
         "&family=Kaushan+Script&display=swap")

THEME_SCRIPT = """<script>
  (function () {
    var btn = document.getElementById('modeToggle');
    function apply(dark) {
      document.body.classList.toggle('dark-mode', dark);
      btn.textContent = dark ? '☀️' : '\U0001F319';
    }
    var saved = null;
    try { saved = localStorage.getItem('pit-theme'); } catch (e) {}
    apply(saved === 'dark');
    btn.addEventListener('click', function () {
      var dark = !document.body.classList.contains('dark-mode');
      apply(dark);
      try { localStorage.setItem('pit-theme', dark ? 'dark' : 'light'); } catch (e) {}
    });
  })();
</script>"""

SEARCH_SCRIPT = """<script>
  (function () {
    var input = document.getElementById('archiveSearch');
    input.addEventListener('input', function () {
      var q = input.value.toLowerCase().trim();
      document.querySelectorAll('.archive-entry').forEach(function (entry) {
        var text = entry.getAttribute('data-search') || '';
        entry.style.display = (!q || text.indexOf(q) !== -1) ? '' : 'none';
      });
      document.querySelectorAll('.archive-month').forEach(function (month) {
        var el = month.nextElementSibling, any = false;
        while (el && !el.classList.contains('archive-month')) {
          if (el.style.display !== 'none') { any = true; }
          el = el.nextElementSibling;
        }
        month.style.display = any ? '' : 'none';
      });
    });
  })();
</script>"""


def short_date(d: date) -> str:
    return f"{d.strftime('%b')} {d.day}"


def long_date(d: date) -> str:
    return f"{d.strftime('%A')}, {d.strftime('%B')} {d.day}, {d.year}"


def build_archive(data: dict) -> str:
    e = html.escape
    parts = []
    current_month = None
    for i, ed in enumerate(data["editions"]):
        d = date.fromisoformat(ed["date"])
        month = d.strftime("%B %Y")
        if month != current_month:
            parts.append(f'  <div class="archive-month">{month}</div>')
            current_month = month
        search = " ".join([ed["date"], ed["day_of_week"], ed["headline"], ed["teaser"]]).lower()
        badge = '\n      <span class="badge-latest">Latest</span>' if i == 0 else ""
        parts.append(f"""  <div class="archive-entry" data-search="{e(search)}">
    <div class="ae-meta">
      <span class="ae-num">No. {ed['edition']}</span>
      <span class="ae-date">{long_date(d)}</span>{badge}
    </div>
    <a class="ae-headline" href="{e(ed['filename'])}">{e(ed['headline'])}</a>
    <p class="ae-teaser">{e(ed['teaser'])}</p>
  </div>""")
    entries = "\n".join(parts)
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>The Pit Report · Archive</title>
  <meta name="theme-color" content="#f2f3f7">
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="{FONTS}" rel="stylesheet">
  <link rel="stylesheet" href="style.css">
  <link rel="alternate" type="application/rss+xml" title="The Pit Report RSS Feed" href="feed.xml">
</head>
<body>

{pit_extras.nav_html(here="archive")}

<header class="masthead">
  <div class="masthead-vol">Vol. I · Est. November 2026 · Bone Daddy Crew</div>
  <h1 class="masthead-title">The Pit Report</h1>
  <div><span class="masthead-diamond">◆</span><span class="masthead-tagline">Every edition. Every wipeout. Forever.</span><span class="masthead-diamond">◆</span></div>
  <hr class="masthead-rule">
  <div class="masthead-dateline">Archive · All Editions</div>
</header>

<div class="archive-wrap">
  <div class="archive-search-bar">
    <input type="text" id="archiveSearch" placeholder="Search by date, trader, or headline…" autocomplete="off" aria-label="Search editions">
  </div>

{entries}
</div>

<footer class="page-footer">
  <p>The Pit Report · Vol. I · Archive</p>
  <p>A Bone Daddy crew column. All money simulated. Not affiliated with PitViper.</p>
  <p><a href="index.html">← Latest Edition</a> · <a href="feed.xml">RSS Feed</a></p>
</footer>

{SEARCH_SCRIPT}

{THEME_SCRIPT}
</body>
</html>
"""


def build_feed(data: dict) -> str:
    base = data["site_url"]
    items = []
    for ed in data["editions"]:
        d = date.fromisoformat(ed["date"])
        pub = format_datetime(datetime(d.year, d.month, d.day, 6, 42, tzinfo=CENTRAL))
        url = base + ed["filename"]
        items.append(f"""    <item>
      <title>No. {ed['edition']}: {html.escape(ed['headline'])}</title>
      <link>{url}</link>
      <pubDate>{pub}</pubDate>
      <description><![CDATA[{ed['teaser']}]]></description>
      <guid>{url}</guid>
    </item>""")
    now = format_datetime(datetime.now(CENTRAL).replace(microsecond=0))
    body = "\n\n".join(items)
    return f"""<?xml version="1.0" encoding="UTF-8"?>
<rss version="2.0">
  <channel>
    <title>The Pit Report</title>
    <link>{base}</link>
    <description>Daily roast-booth recap of the Bone Daddy crew's PitViper sim trading competitions. All money simulated.</description>
    <language>en-us</language>
    <lastBuildDate>{now}</lastBuildDate>

{body}
  </channel>
</rss>
"""


def check_no_em_dashes(data: dict) -> None:
    bad = []
    for ed in data["editions"]:
        if "—" in (ROOT / ed["filename"]).read_text(encoding="utf-8"):
            bad.append(ed["filename"])
        if "—" in ed["headline"] + ed["teaser"]:
            bad.append(f"editions.json entry {ed['edition']}")
    if bad:
        sys.exit("ERROR: em dash found in: " + ", ".join(bad))


def visible_words(text: str) -> int:
    text = re.sub(r"<head>.*?</head>", " ", text, flags=re.S)
    text = re.sub(r"<!-- auto:([\w-]+):start -->.*?<!-- auto:\1:end -->", " ", text, flags=re.S)
    text = pit_more.BDG_RE.sub("", text)
    text = re.sub(r"<script.*?</script>", " ", text, flags=re.S)
    text = re.sub(r'<div class="ticker-wrap".*?</div>\s*</div>', " ", text, flags=re.S)
    text = re.sub(r"<[^>]+>", " ", text)
    return len(html.unescape(text).split())


def check_length(data: dict) -> str | None:
    newest = data["editions"][0]
    text = (ROOT / newest["filename"]).read_text(encoding="utf-8")
    if 'class="pit2"' not in text:
        return None
    n = visible_words(text)
    cap = SUNDAY_CAP if date.fromisoformat(newest["date"]).weekday() == 6 else WORD_CAP
    if n > cap:
        sys.exit(f"ERROR: {newest['filename']} is {n} words; the cap is {cap}. Cut roasts and storylines.")
    return f"length: {n} words (cap {cap}), about {max(1, round(n / 250))} min read"


def main() -> None:
    data = json.loads((ROOT / "editions.json").read_text(encoding="utf-8"))
    eds = data["editions"]
    eds.sort(key=lambda x: x["date"], reverse=True)
    if data.get("latest_edition") != eds[0]["edition"]:
        sys.exit(f"ERROR: latest_edition={data.get('latest_edition')} but newest entry is No. {eds[0]['edition']}")
    for ed in eds:
        if not (ROOT / ed["filename"]).exists():
            sys.exit(f"ERROR: missing {ed['filename']}")
    check_no_em_dashes(data)
    length_msg = check_length(data)

    pit_extras.SHOW_WRAPPED = pit_more.wrapped_live(data)
    pit_extras.APP_HEAD = pit_booth.APP_HEAD
    og_msg = pit_extras.build_og_images(data)
    traders = set(pit_extras.trader_names(data))
    navs = pit_extras.edition_navs(data)
    for ed in eds:
        path = ROOT / ed["filename"]
        text = path.read_text(encoding="utf-8")
        new = pit_extras.inject_og(text, ed, data["site_url"], pit_extras.og_image_for(ed))
        new = pit_extras.patch_v2(new, traders)
        if 'class="pit2"' in new:
            new = pit_more.patch_badges(new, pit_more.badges(data, ed["date"]))
            new = pit_more.patch_power(new, data, ed)
            new = pit_more.patch_nextup(new, ed)
            new = pit_booth.patch_watch(new, data, ed)
            new = pit_booth.patch_tape(new, data, ed)
        new = pit_booth.inject_app(new)
        new = pit_extras.set_nav(new, navs[ed["filename"]])
        if new != text:
            path.write_text(new, encoding="utf-8")

    shutil.copyfile(ROOT / eds[0]["filename"], ROOT / "index.html")
    (ROOT / "archive.html").write_text(pit_booth.inject_app(build_archive(data)), encoding="utf-8")
    (ROOT / "feed.xml").write_text(build_feed(data), encoding="utf-8")
    (ROOT / "season.html").write_text(pit_extras.build_season(data, FONTS, THEME_SCRIPT), encoding="utf-8")
    (ROOT / "receipts.html").write_text(pit_booth.build_receipts(data, FONTS, THEME_SCRIPT), encoding="utf-8")
    (ROOT / "jabs.html").write_text(pit_booth.build_jabs(data, FONTS, THEME_SCRIPT), encoding="utf-8")
    (ROOT / "manifest.webmanifest").write_text(pit_booth.MANIFEST, encoding="utf-8")
    icon_msg = pit_booth.build_icons()
    (ROOT / "wrapped.html").write_text(pit_more.build_wrapped(data, FONTS, THEME_SCRIPT), encoding="utf-8")
    for old in ROOT.glob("trader-*.html"):
        old.unlink()
    for name in sorted(traders):
        (ROOT / pit_extras.trader_href(name)).write_text(
            pit_extras.build_trader(name, data, FONTS, THEME_SCRIPT), encoding="utf-8")

    print(f"index.html   <- {eds[0]['filename']} (No. {eds[0]['edition']})")
    print(f"archive.html <- {len(eds)} edition(s)")
    print(f"feed.xml     <- {len(eds)} item(s)")
    print(f"season.html  <- {len(pit_extras.all_results(data))} comps; {len(traders)} trader cards")
    print(f"wrapped.html <- {'live' if pit_extras.SHOW_WRAPPED else 'preview (unlisted until Dec 31)'}")
    print(f"receipts.html, jabs.html <- {len(pit_booth.all_graded(data))} graded calls, {len(pit_booth.all_jabs(data))} jabs")
    print(og_msg)
    print(icon_msg)
    if length_msg:
        print(length_msg)


if __name__ == "__main__":
    main()
