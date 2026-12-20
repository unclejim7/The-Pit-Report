"""Extra generated pieces for The Pit Report, called from build.py.

  - link previews: Open Graph / Twitter tags in every edition's <head>, plus a
    1200x630 preview image per edition (og/YYYY-MM-DD.png)
  - season.html: titles, crew records, all-time records, Booth scorecard,
    Sunday awards history
  - trader-<slug>.html: one card per trader (record, best and worst comp,
    results log, roast history)
  - v2 editions: trader names link to their card, "Copy for the group chat"
    button on the 30-second version, Season link in the nav

Everything is generated from editions.json. Nothing here touches PitViper.
"""
from __future__ import annotations

import html
import re
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FONT_DIR = ROOT / "assets" / "fonts"
OG_DIR = ROOT / "og"

TYPE_LABEL = {
    "crypto-daily": "Crypto Daily",
    "late-night": "Late Night",
    "nfl": "NFL",
    "cfb": "College FB",
    "other": "Other",
}
TYPE_ORDER = ["crypto-daily", "late-night", "nfl", "cfb", "other"]
TYPE_DOT = {"crypto-daily": "crypto", "late-night": "night", "nfl": "nfl", "cfb": "cfb", "other": "crew"}

# Seasons, by edition date (the Jan 1 edition recaps Dec 31, so it closes Season 1).
SEASONS = [
    (1, "2026-11-25", "2027-01-01"),
    (2, "2027-01-02", None),
]


def season_of(iso: str) -> tuple[int, str, str | None]:
    for n, start, end in SEASONS:
        if iso >= start and (end is None or iso <= end):
            return n, start, end
    return SEASONS[-1]


def season_label(iso: str) -> str:
    return f"Season {season_of(iso)[0]}"


def season_data(data: dict, as_of: str | None = None) -> dict:
    """A copy of data holding only the editions in the season that contains as_of (default: newest)."""
    as_of = as_of or data["editions"][0]["date"]
    n, start, end = season_of(as_of)
    eds = [ed for ed in data["editions"] if ed["date"] >= start and (end is None or ed["date"] <= end)]
    return dict(data, editions=eds or data["editions"][:1], season=n)


# Placeholder names PitViper shows for members without a handle. Not real traders.
NOT_A_TRADER = re.compile(r"^(PitViper member|Member)\b", re.I)

e = html.escape


# ---------------------------------------------------------------- helpers

def slug(name: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-")


def trader_href(name: str) -> str:
    return f"trader-{slug(name)}.html"


def fmt_money(v: float | None, sign: bool = True) -> str:
    if v is None:
        return "n/a"
    cents = abs(v) != int(abs(v))
    body = f"${abs(v):,.2f}" if cents else f"${abs(v):,.0f}"
    if v < 0:
        return "\u2212" + body
    if v > 0 and sign:
        return "+" + body
    return body


def chg(v: float | None) -> str:
    if v is None or v == 0:
        return ""
    return "chg-up" if v > 0 else "chg-dn"


def nice_date(iso: str) -> str:
    d = date.fromisoformat(iso)
    return f"{d.strftime('%b')} {d.day}"


def is_trader(name: str) -> bool:
    return bool(name) and not NOT_A_TRADER.match(name)


# ---------------------------------------------------------------- data

def all_results(data: dict) -> list[dict]:
    """Every finished comp once, oldest first, tagged with the edition that recapped it.

    A comp recapped in more than one edition (carryovers) keeps the most complete copy.
    """
    best: dict[str, dict] = {}
    order: list[str] = []
    for ed in sorted(data["editions"], key=lambda x: x["date"]):
        for i, r in enumerate(ed.get("stats", {}).get("results", [])):
            key = r["comp"]
            known = sum(1 for x in r.get("rows", []) if x.get("pnl") is not None)
            item = dict(r, edition=ed["edition"], ed_date=ed["date"], ed_file=ed["filename"], _known=known, _i=i)
            if key not in best:
                order.append(key)
                best[key] = item
            elif known > best[key]["_known"]:
                best[key] = item
    return [best[k] for k in order]


def crew_history(data: dict) -> dict[str, list[tuple[int, str, float]]]:
    hist: dict[str, list[tuple[int, str, float]]] = {}
    for ed in sorted(data["editions"], key=lambda x: x["date"]):
        for c in ed.get("stats", {}).get("crew_board", []):
            if c.get("profit") is not None and is_trader(c.get("name", "")):
                hist.setdefault(c["name"], []).append((ed["edition"], ed["date"], c["profit"]))
    return hist


def latest_crew_record(data: dict) -> tuple[int | None, dict[str, dict]]:
    """Newest crew board that carries wins, and the edition number it came from."""
    for ed in data["editions"]:
        board = ed.get("stats", {}).get("crew_board", [])
        if board and any(c.get("won") is not None for c in board):
            return ed["edition"], {c["name"]: c for c in board if is_trader(c.get("name", ""))}
    return None, {}


def latest_profit(data: dict) -> dict[str, float]:
    for ed in data["editions"]:
        board = ed.get("stats", {}).get("crew_board", [])
        if board:
            return {c["name"]: c["profit"] for c in board if c.get("profit") is not None}
    return {}


def trader_names(data: dict) -> list[str]:
    names = set()
    for r in all_results(data):
        for row in r.get("rows", []):
            if is_trader(row.get("trader", "")):
                names.add(row["trader"])
    for name in crew_history(data):
        names.add(name)
    return sorted(names, key=str.lower)


def win_streaks(results: list[dict], ctype: str) -> list[tuple[str, int, str, str]]:
    """(winner, length, first comp, last comp) for every streak in one comp type."""
    streaks = []
    cur, n, first, last = None, 0, "", ""
    for r in results:
        if r["type"] != ctype or not r.get("rows"):
            continue
        w = next((x["trader"] for x in r["rows"] if x.get("rank") == 1), None)
        if w == cur:
            n += 1
            last = r["comp"]
        else:
            if cur:
                streaks.append((cur, n, first, last))
            cur, n, first, last = w, 1, r["comp"], r["comp"]
    if cur:
        streaks.append((cur, n, first, last))
    return streaks


# ---------------------------------------------------------------- svg

def sparkline(points: list[float], w: int = 140, h: int = 32, cls: str = "spark") -> str:
    if len(points) < 2:
        return ""
    lo, hi = min(points + [0]), max(points + [0])
    span = (hi - lo) or 1
    def y(v): return h - 3 - (v - lo) / span * (h - 6)
    step = w / (len(points) - 1)
    pts = " ".join(f"{i * step:.1f},{y(v):.1f}" for i, v in enumerate(points))
    zero = y(0)
    end_cls = "up" if points[-1] >= 0 else "dn"
    return (f'<svg class="{cls}" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" '
            f'aria-label="Crew comp profit over time, now {e(fmt_money(points[-1]))}">'
            f'<line class="spark-zero" x1="0" y1="{zero:.1f}" x2="{w}" y2="{zero:.1f}"/>'
            f'<polyline class="spark-line" points="{pts}"/>'
            f'<circle class="spark-end {end_cls}" cx="{(len(points) - 1) * step:.1f}" cy="{y(points[-1]):.1f}" r="3"/></svg>')


def booth_chart(series: list[tuple[int, float]]) -> str:
    if len(series) < 2:
        return ""
    w, h, pad_l, pad_b, pad_t = 640, 170, 34, 24, 10
    xs = [s[0] for s in series]
    x0, x1 = min(xs), max(xs)
    def X(v): return pad_l + (v - x0) / ((x1 - x0) or 1) * (w - pad_l - 8)
    def Y(p): return pad_t + (1 - p) * (h - pad_t - pad_b)
    pts = " ".join(f"{X(n):.1f},{Y(p):.1f}" for n, p in series)
    grid = "".join(
        f'<line class="grid" x1="{pad_l}" x2="{w - 8}" y1="{Y(p):.1f}" y2="{Y(p):.1f}"/>'
        f'<text class="axis" x="{pad_l - 6}" y="{Y(p) + 4:.1f}" text-anchor="end">{int(p * 100)}%</text>'
        for p in (0, .25, .5, .75, 1))
    ticks = "".join(
        f'<text class="axis" x="{X(n):.1f}" y="{h - 6}" text-anchor="{"start" if n == x0 else "end" if n == x1 else "middle"}">No. {n}</text>'
        for n in sorted({x0, x1, xs[len(xs) // 2]}))
    last_n, last_p = series[-1]
    return (f'<svg class="chart" viewBox="0 0 {w} {h}" role="img" aria-label="Booth season hit rate by edition, now {last_p:.1%}">'
            f'{grid}<line class="ref" x1="{pad_l}" x2="{w - 8}" y1="{Y(.5):.1f}" y2="{Y(.5):.1f}"/>'
            f'<polyline class="chart-line" points="{pts}"/>'
            f'<circle class="chart-end" cx="{X(last_n):.1f}" cy="{Y(last_p):.1f}" r="4"/>'
            f'<text class="chart-label" x="{X(last_n) - 6:.1f}" y="{Y(last_p) - 9:.1f}" text-anchor="end">{last_p:.1%}</text>'
            f'{ticks}</svg>')


# ---------------------------------------------------------------- page shell

def og_tags(title: str, desc: str, url: str, image: str) -> str:
    return (
        "<!-- og:start -->\n"
        f'  <meta property="og:type" content="article">\n'
        f'  <meta property="og:site_name" content="The Pit Report">\n'
        f'  <meta property="og:title" content="{e(title)}">\n'
        f'  <meta property="og:description" content="{e(desc)}">\n'
        f'  <meta property="og:url" content="{e(url)}">\n'
        f'  <meta property="og:image" content="{e(image)}">\n'
        f'  <meta property="og:image:width" content="1200">\n'
        f'  <meta property="og:image:height" content="630">\n'
        f'  <meta name="twitter:card" content="summary_large_image">\n'
        f'  <meta name="twitter:title" content="{e(title)}">\n'
        f'  <meta name="twitter:description" content="{e(desc)}">\n'
        f'  <meta name="twitter:image" content="{e(image)}">\n'
        "  <!-- og:end -->")


CURRENT_SEASON = "Season 1"   # set by build.py from the newest edition
PAST_SEASONS: list[int] = []   # finished seasons with editions; build.py writes season-N.html for each
APP_HEAD = ""   # set by build.py (pit_booth.APP_HEAD) so generated pages get the home-screen tags


def page(title: str, desc: str, url: str, image: str, fonts: str, theme_script: str,
         heading: str, meta: list[str], body: str, back: str = "index.html", back_label: str = "← Latest Edition",
         here: str = "") -> str:
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>{e(title)}</title>
  <meta name="description" content="{e(desc)}">
  <meta name="theme-color" content="#f2f3f7">
  {og_tags(title, desc, url, image)}
  {APP_HEAD}
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="{fonts}" rel="stylesheet">
  <link rel="stylesheet" href="style.css">
  <link rel="alternate" type="application/rss+xml" title="The Pit Report RSS Feed" href="feed.xml">
</head>
<body>

{nav_html(here=here)}

<header class="mast2">
  <h1 class="masthead-title">{heading}</h1>
  <div class="mast2-meta">{''.join(f'<span>{m}</span>' for m in meta)}</div>
  <hr class="masthead-rule">
</header>

<main class="pit2">
{body}
</main>

<footer class="page-footer">
  <p>The Pit Report · {CURRENT_SEASON}</p>
  <p>A Bone Daddy crew column. All money simulated. Not affiliated with PitViper. Roasts are friendly fire.</p>
  <p><a href="index.html">Latest Edition</a> · <a href="archive.html">Archive</a> · <a href="season.html">Season</a> · <a href="receipts.html">The Receipts</a> · <a href="jabs.html">Jab Hall of Fame</a> · <a href="feed.xml">RSS Feed</a></p>
</footer>

{theme_script}
</body>
</html>
"""


# ---------------------------------------------------------------- season page

def build_season(data: dict, fonts: str, theme_script: str, filename: str = "season.html", final: bool = False,
                 tonight: str = "") -> str:
    """data should already be one season (season_data)."""
    base = data["site_url"]
    label = f"Season {data.get('season', 1)}"
    results = all_results(data)
    names = trader_names(data)
    rec_ed, crew_rec = latest_crew_record(data)
    profit_now = latest_profit(data)
    hist = crew_history(data)
    eds = data["editions"]

    # titles per type
    titles: dict[str, dict[str, int]] = {}
    for r in results:
        w = next((x["trader"] for x in r.get("rows", []) if x.get("rank") == 1), None)
        if w and is_trader(w):
            titles.setdefault(w, {}).setdefault(r["type"], 0)
            titles[w][r["type"]] += 1
    types = [t for t in TYPE_ORDER if any(t in v for v in titles.values())]
    trows = sorted(titles.items(), key=lambda kv: (-sum(kv[1].values()), kv[0].lower()))
    title_rows = "\n".join(
        f'<tr><td class="who"><a href="{trader_href(n)}">{e(n)}</a></td>'
        + "".join(f'<td class="num">{v.get(t, 0) or "·"}</td>' for t in types)
        + f'<td class="num"><strong>{sum(v.values())}</strong></td></tr>'
        for n, v in trows)
    title_head = "".join(f"<th>{TYPE_LABEL[t]}</th>" for t in types)

    # crew record cards
    crew_names = sorted(profit_now, key=lambda n: -profit_now[n])
    cards = []
    for n in crew_names:
        if not is_trader(n):
            continue
        rec = crew_rec.get(n, {})
        won, ent = rec.get("won"), rec.get("entered")
        pct = f"{won / ent:.0%}" if won is not None and ent else "n/a"
        rec_line = (f"{won}W in {ent} · {pct}" if won is not None and ent is not None
                    else f"{won} crew wins" if won is not None else "record n/a")
        pts = [p for _, _, p in hist.get(n, [])]
        cards.append(
            f'<a class="tcard" href="{trader_href(n)}">'
            f'<div class="tcard-top"><span class="tcard-name">{e(n)}</span>'
            f'<span class="tcard-pl {chg(profit_now[n])}">{fmt_money(profit_now[n])}</span></div>'
            f'<div class="tcard-meta">{rec_line}</div>{sparkline(pts)}</a>')

    # records
    rows = [(x, r) for r in results for x in r.get("rows", []) if x.get("pnl") is not None and is_trader(x["trader"])]
    best = max(rows, key=lambda t: t[0]["pnl"]) if rows else None
    streaks = sorted(win_streaks(results, "crypto-daily"), key=lambda s: -s[1])
    ln_streaks = sorted(win_streaks(results, "late-night"), key=lambda s: -s[1])
    most = trows[0] if trows else None

    def rec_card(label, who, val, sub, cls=""):
        return (f'<div class="strip-item"><div class="strip-label">{label}</div>'
                f'<div class="strip-value">{who}</div><div class="strip-sub {cls}">{val}</div>'
                f'<div class="strip-sub">{sub}</div></div>')

    records = []
    if best:
        x, r = best
        records.append(rec_card("Biggest single comp", f'<a href="{trader_href(x["trader"])}">{e(x["trader"])}</a>', fmt_money(x["pnl"]), e(r["comp"]), "chg-up"))
    wipes: dict[str, int] = {}
    for x, r in rows:
        if x["pnl"] <= -9500:
            wipes[x["trader"]] = wipes.get(x["trader"], 0) + 1
    if wipes:
        w = max(wipes, key=lambda n: (wipes[n], n == "Uncle_Jim"))
        records.append(rec_card("Most wipeouts", f'<a href="{trader_href(w)}">{e(w)}</a>', f"{wipes[w]} comps", "lost $9,500 or more", "chg-dn"))
    if streaks:
        w, n, f, l = streaks[0]
        records.append(rec_card("Longest Crypto Daily streak", f'<a href="{trader_href(w)}">{e(w)}</a>', f"W{n}", e(f"{f.split(', ', 1)[-1]} to {l.split(', ', 1)[-1]}")))
    if ln_streaks:
        w, n, f, l = ln_streaks[0]
        records.append(rec_card("Longest Late Night streak", f'<a href="{trader_href(w)}">{e(w)}</a>', f"W{n}", e(f"{f.split(', ', 1)[-1]} to {l.split(', ', 1)[-1]}")))

    # booth
    booth = [(ed["edition"], ed["stats"]["booth"]) for ed in sorted(eds, key=lambda x: x["date"]) if ed.get("stats", {}).get("booth")]
    series = [(n, b["season_hits"] / b["season_calls"]) for n, b in booth if b.get("season_calls")]
    booth_now = booth[-1][1] if booth else None
    booth_html = ""
    if booth_now:
        booth_html = (f'<p class="dek">{booth_now["season_hits"]} for {booth_now["season_calls"]} on the season '
                      f'({booth_now["season_hits"] / booth_now["season_calls"]:.3f}). The dashed line is a coin flip.</p>'
                      f'<div class="chart-wrap">{booth_chart(series)}</div>')

    # awards
    award_eds = [ed for ed in eds if ed.get("stats", {}).get("awards")]
    if award_eds:
        blocks = []
        for ed in award_eds:
            items = "".join(
                f'<li><strong>{e(a["award"])}:</strong> '
                + (f'<a href="{trader_href(a["winner"])}">{e(a["winner"])}</a>' if is_trader(a.get("winner", "")) else e(a.get("winner", "")))
                + (f'. {e(a["note"])}' if a.get("note") else "") + "</li>"
                for a in ed["stats"]["awards"])
            blocks.append(f'<details class="more"{" open" if ed is award_eds[0] else ""}><summary>Week ending {nice_date(ed["date"])} · '
                          f'<a href="{ed["filename"]}">No. {ed["edition"]}</a></summary><div class="more-body"><ul>{items}</ul></div></details>')
        awards_html = "\n".join(blocks)
    else:
        awards_html = '<p class="dek">The first Sunday Awards land with the next Sunday edition.</p>'

    n_comps = len(results)
    first = min(ed["date"] for ed in eds)
    import pit_more
    more_sections = pit_more.season_sections(data, final)
    body = f"""
  <section class="top-story">
    <div class="lead-kicker">{label} · {"final" if final else "since " + nice_date(first)}</div>
    <h2 class="lead-headline">The Standings</h2>
    <p class="dek">Every comp The Pit Report has recapped: {n_comps} final{"" if n_comps == 1 else "s"} across {len(eds)} edition{"" if len(eds) == 1 else "s"}. Tap any name for their card.</p>
    <div class="strip">{''.join(records)}</div>
  </section>
{tonight}
{more_sections}
  <section class="comp crew" id="crew-record">
    <div class="comp-top"><h2>Crew Comp Profit</h2><div class="comp-sub">Bone Daddy all-time{f" · record as of No. {rec_ed}" if rec_ed else ""}</div></div>
    <div class="comp-body"><div class="tcards">{''.join(cards)}</div></div>
  </section>

  <section class="comp crypto" id="titles">
    <div class="comp-top"><h2>Titles</h2><div class="comp-sub">Comps won, by competition</div></div>
    <div class="comp-body">
      <div class="table-wrap flat"><table class="pit-table compact">
        <thead><tr><th>Trader</th>{title_head}<th>Total</th></tr></thead>
        <tbody>{title_rows}</tbody>
      </table></div>
      <p class="fine">Counts comps recapped here since {nice_date(first)}. Crew-comp wins before that are in the crew record above.</p>
    </div>
  </section>

  <section id="awards">
    <h3 class="section-head">Sunday Awards</h3>
    {awards_html}
  </section>

  <section id="booth">
    <h3 class="section-head">The Booth's Scorecard</h3>
    {booth_html}
  </section>
"""
    desc = f"{label} standings: titles, crew comp profit, records and the Booth's scorecard across {n_comps} PitViper comp{'' if n_comps == 1 else 's'}."
    return page(f"The Pit Report · {label} Standings", desc, base + filename, base + "og/default.png",
                fonts, theme_script, "The Pit Report",
                [label + (" (final)" if final else ""), f"{len(eds)} editions", f"{n_comps} comps", "Bone Daddy Crew"], body,
                here="" if final else "season")


# ---------------------------------------------------------------- trader pages

def build_trader(name: str, data: dict, fonts: str, theme_script: str) -> str:
    base = data["site_url"]
    results = all_results(data)
    rec_ed, crew_rec = latest_crew_record(data)
    profit_now = latest_profit(data)
    hist = crew_history(data).get(name, [])

    mine = []
    for r in results:
        for x in r.get("rows", []):
            if x.get("trader") == name:
                mine.append((r, x))
    titles: dict[str, int] = {}
    for r, x in mine:
        if x.get("rank") == 1:
            titles[r["type"]] = titles.get(r["type"], 0) + 1
    scored = [(r, x) for r, x in mine if x.get("pnl") is not None]
    best = max(scored, key=lambda t: t[1]["pnl"]) if scored else None
    worst = min(scored, key=lambda t: t[1]["pnl"]) if scored else None
    net = sum(x["pnl"] for _, x in scored)

    rec = crew_rec.get(name, {})
    tiles = []
    if name in profit_now:
        if rec.get("won") is None:
            rec_txt = "crew record n/a"
        else:
            rec_txt = f'{rec["won"]}W in {rec["entered"]}' if rec.get("entered") is not None else f'{rec["won"]} crew wins'
            if rec_ed != data["editions"][0]["edition"]:
                rec_txt += f" as of No. {rec_ed}"
        tiles.append(("Crew comp profit", fmt_money(profit_now[name]), chg(profit_now[name]), rec_txt))
    tiles.append(("Titles here", str(sum(titles.values())),
                  "", " · ".join(f"{TYPE_LABEL[t]} {titles[t]}" for t in TYPE_ORDER if t in titles) or "none yet"))
    if best:
        r, x = best
        tiles.append(("Best comp", fmt_money(x["pnl"]), chg(x["pnl"]), e(r["comp"])))
    if worst:
        r, x = worst
        tiles.append(("Worst comp", fmt_money(x["pnl"]), chg(x["pnl"]), e(r["comp"])))
    strip = "".join(f'<div class="strip-item"><div class="strip-label">{a}</div><div class="strip-value {c}">{b}</div>'
                    f'<div class="strip-sub">{d}</div></div>' for a, b, c, d in tiles)

    spark = ""
    if len(hist) >= 2:
        spark = (f'<div class="tcard-spark-big">{sparkline([p for _, _, p in hist], w=640, h=90, cls="spark big")}'
                 f'<p class="fine">Crew comp profit, No. {hist[0][0]} to No. {hist[-1][0]}.</p></div>')

    def log_li(r, x):
        return (f'<li class="{"win" if x.get("rank") == 1 else ""}"><span class="rk">{x.get("rank") or "?"}</span>'
                f'<span class="nm"><a href="{r["ed_file"]}">{e(r["comp"])}</a>'
                f'<span class="of">{(" of " + str(r["field"])) if r.get("field") else ""}</span></span>'
                f'<span class="pl {chg(x.get("pnl"))}">{fmt_money(x.get("pnl"))}</span></li>')
    newest_first = list(reversed(mine))
    log = "\n".join(log_li(r, x) for r, x in newest_first[:10])
    log_more = ""
    if len(newest_first) > 10:
        log_more = (f'<details class="more"><summary>Older results ({len(newest_first) - 10} more)</summary>'
                    '<div class="more-body"><ol class="board log">'
                    + "\n".join(log_li(r, x) for r, x in newest_first[10:]) + "</ol></div></details>")
    roasts = [(r, x) for r, x in reversed(mine) if x.get("roast")][:10]
    roast_html = "\n".join(
        f'<li><a class="roast-date" href="{r["ed_file"]}">{e(r["comp"])}</a><p>{e(x["roast"])}</p></li>' for r, x in roasts)

    import pit_more
    head_extra, rivals_sec = pit_more.trader_sections(name, season_data(data))
    body = f"""
  <section class="top-story">
    <div class="lead-kicker">Trader card</div>
    <h2 class="lead-headline">{e(name)}</h2>
    <p class="dek">{len(mine)} comps recapped · net <span class="{chg(net)}">{fmt_money(net)}</span> across them.</p>
    {head_extra}
    <div class="strip">{strip}</div>
    {spark}
  </section>
{rivals_sec}
  <section class="comp crypto" id="log">
    <div class="comp-top"><h2>Results</h2><div class="comp-sub">Newest first · tap a comp for that edition</div></div>
    <div class="comp-body"><ol class="board log">{log}</ol>{log_more}</div>
  </section>

  <section id="roasts">
    <h3 class="section-head">Roast History</h3>
    <ol class="roast-list">{roast_html or "<li><p>Somehow unroasted. Give it time.</p></li>"}</ol>
  </section>
"""
    desc = f"{name}'s Pit Report trader card: record, best and worst comps, and every roast."
    return page(f"{name} · The Pit Report", desc, base + trader_href(name), base + "og/default.png",
                fonts, theme_script, "The Pit Report", ["Trader card", e(name), "All-time"], body,
                back="season.html", back_label="← Season")


# ---------------------------------------------------------------- edition patching

def inject_og(text: str, ed: dict, base: str, image_file: str) -> str:
    title = f"The Pit Report No. {ed['edition']}: {ed['headline']}"
    tags = og_tags(title, ed["teaser"], base + ed["filename"], base + image_file)
    if "<!-- og:start -->" in text:
        return re.sub(r"<!-- og:start -->.*?<!-- og:end -->", lambda m: tags, text, count=1, flags=re.S)
    anchor = re.search(r'(<meta name="theme-color"[^>]*>)', text)
    if anchor:
        return text[:anchor.end()] + "\n  " + tags + text[anchor.end():]
    return text.replace("</head>", "  " + tags + "\n</head>", 1)


COPY_BTN = '<button class="copy-tldr" type="button" data-copy-tldr>Copy for the group chat</button>'


def patch_v2(text: str, traders: set[str]) -> str:
    """Idempotent touch-ups for v2 editions only."""
    if 'class="pit2"' not in text:
        return text

    def link(m):
        name = html.unescape(m.group(1))
        return f'<a class="nm" href="{trader_href(name)}">{m.group(1)}</a>' if name in traders else m.group(0)
    text = re.sub(r'<span class="nm">([^<]+)</span>', link, text)
    if "data-copy-tldr" not in text:
        text = re.sub(r'(<div class="tldr-label">[^<]*</div>)', r'<div class="tldr-head">\1' + COPY_BTN + "</div>", text, count=1)
    if 'src="pit.js"' not in text:
        text = text.replace("</body>", '<script src="pit.js" defer></script>\n</body>', 1)
    return text


# ---------------------------------------------------------------- nav ribbon

NAV_RE = re.compile(r'<nav class="edition-nav"[^>]*>.*?</nav>', re.S)
SHOW_WRAPPED = False   # build.py turns this on once Pit Wrapped goes live
TOGGLE = '<button class="mode-toggle" id="modeToggle" aria-label="Toggle light and dark mode">🌙</button>'


def nav_html(here: str = "", prev: dict | None = None, cur: dict | None = None, nxt: dict | None = None,
             is_latest: bool = False) -> str:
    """One ribbon for every page: a date pager on editions, then Latest / Archive / Season tabs, then the theme toggle."""
    out = ['<nav class="edition-nav" aria-label="The Pit Report">']
    if cur is not None:
        def arrow(ed, cls, glyph, word):
            if ed is None:
                return f'<span class="nav-arrow {cls} is-off" aria-hidden="true">{glyph}</span>'
            return (f'<a class="nav-arrow {cls}" href="{ed["filename"]}" '
                    f'aria-label="{word} edition, {nice_date(ed["date"])}">{glyph}</a>')
        out.append('  <div class="nav-pager">')
        out.append("    " + arrow(prev, "prev", "‹", "Previous"))
        out.append(f'    <span class="nav-cur"><span class="nav-no">No. {cur["edition"]}</span>'
                   f'<span class="nav-date">{nice_date(cur["date"])}</span></span>')
        out.append("    " + arrow(nxt, "next", "›", "Next"))
        out.append("  </div>")
    out.append('  <div class="nav-tabs">')
    tabs = [("latest", "index.html", "Latest"), ("archive", "archive.html", "Archive"), ("season", "season.html", "Season")]
    if SHOW_WRAPPED or here == "wrapped":
        tabs.append(("wrapped", "wrapped.html", "Wrapped"))
    for key, href, label in tabs:
        on = key == here or (key == "latest" and is_latest)
        attrs = ' is-here" aria-current="page' if on else ""
        out.append(f'    <a class="nav-tab{attrs}" href="{href}">{label}</a>')
    out.append("  </div>")
    out.append("  " + TOGGLE)
    out.append("</nav>")
    return "\n".join(out)


def set_nav(text: str, nav: str) -> str:
    new, n = NAV_RE.subn(lambda _m: nav, text, count=1)
    if n != 1:
        raise SystemExit("ERROR: page has no <nav class=\"edition-nav\">")
    return new


def edition_navs(data: dict) -> dict[str, str]:
    """filename -> canonical nav, worked out from editions.json so forward arrows never go stale."""
    eds = sorted(data["editions"], key=lambda x: x["date"])
    out = {}
    for i, ed in enumerate(eds):
        prev = eds[i - 1] if i else None
        nxt = eds[i + 1] if i + 1 < len(eds) else None
        out[ed["filename"]] = nav_html(prev=prev, cur=ed, nxt=nxt, is_latest=nxt is None)
    return out


# ---------------------------------------------------------------- preview images

def _font(name: str, size: int):
    from PIL import ImageFont
    return ImageFont.truetype(str(FONT_DIR / name), size)


def _wrap(draw, text: str, font, width: int) -> list[str]:
    lines, cur = [], ""
    for word in text.split():
        trial = (cur + " " + word).strip()
        if draw.textlength(trial, font=font) <= width:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def _thermal(img, x, y, w, h):
    stops = [(0, (2, 5, 32)), (.42, (18, 48, 232)), (.72, (31, 195, 214)), (1, (230, 251, 253))]
    from PIL import ImageDraw
    d = ImageDraw.Draw(img)
    for i in range(w):
        t = i / max(w - 1, 1)
        for (a, ca), (b, cb) in zip(stops, stops[1:]):
            if a <= t <= b:
                k = (t - a) / (b - a)
                col = tuple(int(ca[j] + (cb[j] - ca[j]) * k) for j in range(3))
                d.line([(x + i, y), (x + i, y + h)], fill=col)
                break


def render_og(path: Path, kicker: str, headline: str, chips: list[tuple[str, str, str]]) -> bool:
    try:
        from PIL import Image, ImageDraw
    except ImportError:
        return False
    W, H, M = 1200, 630, 64
    img = Image.new("RGB", (W, H), (242, 243, 247))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([24, 24, W - 24, H - 24], radius=36, fill=(251, 251, 253), outline=(217, 219, 227), width=2)
    d.text((M, 46), "The Pit Report", font=_font("KaushanScript-Regular.ttf", 66), fill=(20, 22, 25))
    d.text((W - M, 92), "unclejim7.github.io/The-Pit-Report", font=_font("IBMPlexMono-Medium.ttf", 19),
           fill=(101, 105, 122), anchor="rs")
    d.text((M + 2, 152), kicker.upper(), font=_font("IBMPlexMono-Medium.ttf", 24), fill=(10, 33, 192))
    _thermal(img, M, 192, 240, 6)

    top, bottom = 226, H - 104 - 18          # headline box sits above the winner chips
    size, lines = 72, []
    while size >= 36:
        f = _font("BricolageGrotesque.ttf", size)
        lines = _wrap(d, headline, f, W - 2 * M)
        if len(lines) * size * 1.12 <= bottom - top:
            break
        size -= 2
    max_lines = int((bottom - top) // (size * 1.12))
    if len(lines) > max_lines:
        lines = lines[:max_lines]
        lines[-1] = lines[-1].rstrip(".,") + "…"
    y = 226
    for ln in lines:
        d.text((M, y), ln, font=f, fill=(20, 22, 25))
        y += int(size * 1.12)

    x, cy = M, H - 104
    fchip = _font("Archivo.ttf", 22)
    for label, value, tone in chips[:3]:
        txt = f"{label}: {value}"
        tw = d.textlength(txt, font=fchip)
        if x + tw + 28 > W - M:
            break
        bg = {"up": (234, 245, 238), "dn": (253, 236, 235)}.get(tone, (228, 231, 251))
        fg = {"up": (31, 122, 77), "dn": (179, 32, 44)}.get(tone, (10, 33, 192))
        d.rounded_rectangle([x, cy, x + tw + 28, cy + 42], radius=21, fill=bg)
        d.text((x + 14, cy + 9), txt, font=fchip, fill=fg)
        x += tw + 38
    path.parent.mkdir(exist_ok=True)
    img.save(path, optimize=True)
    return True


def edition_chips(ed: dict) -> list[tuple[str, str, str]]:
    chips = []
    for r in ed.get("stats", {}).get("results", []):
        w = next((x for x in r.get("rows", []) if x.get("rank") == 1), None)
        if not w:
            continue
        label = TYPE_LABEL.get(r["type"], r["comp"].split(",")[0])
        val = w["trader"] + (f" {fmt_money(w['pnl'])}" if w.get("pnl") not in (None, 0) else "")
        chips.append((label, val, "up" if (w.get("pnl") or 0) > 0 else ""))
    return chips


def build_og_images(data: dict, force_newest: bool = True) -> str:
    made = 0
    if not (OG_DIR / "default.png").exists():
        if render_og(OG_DIR / "default.png", "Bone Daddy crew · Season 1",
                     "Daily roast-booth recaps of every PitViper comp. Trade responsibly. Jab irresponsibly.", []):
            made += 1
    for i, ed in enumerate(data["editions"]):
        out = OG_DIR / f"{ed['date']}.png"
        if out.exists() and not (force_newest and i == 0):
            continue
        d = date.fromisoformat(ed["date"])
        kicker = f"No. {ed['edition']} · {d.strftime('%A')}, {d.strftime('%b')} {d.day}, {d.year}"
        if render_og(out, kicker, ed["headline"], edition_chips(ed)):
            made += 1
        else:
            return "preview images: Pillow not installed, skipped (pages fall back to og/default.png if present)"
    return f"preview images: {made} rendered"


def og_image_for(ed: dict) -> str:
    return f"og/{ed['date']}.png" if (OG_DIR / f"{ed['date']}.png").exists() else "og/default.png"
