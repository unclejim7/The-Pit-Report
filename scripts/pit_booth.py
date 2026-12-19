"""Milestone watch, The Receipts, Jab Hall of Fame, Tale of the Tape, and the home-screen app bits.

Called from build.py. Sources, all in editions.json:
  stats.results        finished comps (ranks, P&L)
  stats.jabs           [{from, to, text, comp, time?}] jabs quoted in that edition
  stats.calls_graded   [{call, about: [names], result: hit|miss}] calls scored in that edition
  stats.comps[]        live / upcoming comps, with optional starts and entrants
"""
from __future__ import annotations

import html
import re
from datetime import date

from pit_extras import (TYPE_LABEL, TYPE_ORDER, chg, fmt_money, is_trader, nice_date, page, trader_href)
from pit_more import (WIPEOUT, _set_auto, allplay, appearances, badge_html, badges, head_to_head,
                      power_rankings, results_until, win_type_streaks)

e = html.escape


def _who(n: str) -> str:
    return f'<a href="{trader_href(n)}">{e(n)}</a>' if is_trader(n) else e(n)


def _plural(n: int, word: str) -> str:
    return f"{n} {word}{'' if n == 1 else 's'}"


# ---------------------------------------------------------------- milestone watch

def milestones(data: dict, as_of: str) -> list[str]:
    """Short "watch for this next" lines, most interesting first. At most 4."""
    results = results_until(data, as_of)
    apps = appearances(results)
    out: list[tuple[int, str]] = []

    # streaks: active win streaks and the season record for that comp type
    for ctype in TYPE_ORDER:
        streaks = win_type_streaks(results, ctype)
        if not streaks:
            continue
        record = max(n for _, n, _ in streaks)
        w, n, active = streaks[-1]
        if not active or n < 2 or not is_trader(w):
            continue
        label = TYPE_LABEL[ctype]
        if n + 1 > record:
            out.append((0, f"{_who(w)} goes for <strong>W{n + 1}</strong> in {label}. That breaks the season record (W{record})."))
        elif n + 1 == record:
            out.append((0, f"{_who(w)} goes for <strong>W{n + 1}</strong> in {label}. That ties the season record."))
        else:
            out.append((1, f"{_who(w)} goes for <strong>W{n + 1}</strong> in {label}. Season record: W{record}."))

    titles: dict[str, int] = {}
    for r in results:
        w = next((x["trader"] for x in r.get("rows", []) if x.get("rank") == 1), None)
        if w and is_trader(w):
            titles[w] = titles.get(w, 0) + 1
    for n, t in titles.items():
        if (t + 1) % 5 == 0:
            out.append((2, f"{_who(n)} is one title from <strong>{t + 1}</strong>."))

    h2h = head_to_head(results)
    seen = set()
    for (a, b), rec in h2h.items():
        key = tuple(sorted((a, b), key=str.lower))
        if key in seen:
            continue
        seen.add(key)
        meet = rec["w"] + rec["l"]
        if meet >= 10 and abs(rec["w"] - rec["l"]) <= 1:
            lead = a if rec["w"] > rec["l"] else b if rec["l"] > rec["w"] else None
            other = b if lead == a else a
            hi, lo = max(rec["w"], rec["l"]), min(rec["w"], rec["l"])
            if lead:
                out.append((3, f"{_who(lead)} leads {_who(other)} <strong>{hi}-{lo}</strong> head to head. One finish evens it."))
            else:
                out.append((3, f"{_who(a)} and {_who(b)} are dead even head to head at <strong>{hi}-{lo}</strong>."))

    pr = power_rankings(data, as_of, False)
    if len(pr) >= 2 and pr[0]["score"] - pr[1]["score"] <= 1.0:
        out.append((4, f"Power #1 is up for grabs: {_who(pr[0]['name'])} {pr[0]['score']:.1f}, {_who(pr[1]['name'])} {pr[1]['score']:.1f}."))

    for n, lst in apps.items():
        w = sum(1 for _, x in lst if x.get("pnl") is not None and x["pnl"] <= WIPEOUT)
        if w and (w + 1) % 5 == 0:
            out.append((5, f"{_who(n)} is one wipeout from <strong>{w + 1}</strong> on the season."))
        c = len(lst)
        if (c + 1) % 25 == 0:
            out.append((6, f"{_who(n)} plays comp No. <strong>{c + 1}</strong> next."))

    out.sort(key=lambda t: t[0])
    return [s for _, s in out[:4]]


def patch_watch(text: str, data: dict, ed: dict) -> str:
    lines = milestones(data, ed["date"])
    inner = None
    if lines:
        inner = ('<div class="watch"><div class="watch-label">Milestone watch</div><ul>'
                 + "".join(f"<li>{s}</li>" for s in lines) + "</ul></div>")
    return _set_auto(text, "watch", inner, r'<section class="top-story">.*?(?=\n\s*</section>)')


# ---------------------------------------------------------------- Tale of the Tape

def tape_comps(ed: dict) -> list[dict]:
    comps = [c for c in ed.get("stats", {}).get("comps", [])
             if c.get("status") in ("upcoming", "live") and len([n for n in c.get("entrants", []) if is_trader(n)]) >= 3]
    comps.sort(key=lambda c: -len(c["entrants"]))
    return comps[:2]


def _ctype(name: str) -> str:
    n = name.lower()
    if "late night" in n:
        return "late-night"
    if "college" in n or "cfb" in n:
        return "cfb"
    if "nfl" in n:
        return "nfl"
    if "crypto daily" in n:
        return "crypto-daily"
    return "other"


def tape_section(data: dict, ed: dict) -> str | None:
    comps = tape_comps(ed)
    if not comps:
        return None
    as_of = ed["date"]
    results = results_until(data, as_of)
    apps = appearances(results)
    h2h = head_to_head(results)
    pr = {t["name"]: t for t in power_rankings(data, as_of, False)}
    bs = badges(data, as_of)
    blocks = []
    for c in comps:
        field = [n for n in c["entrants"] if is_trader(n)]
        ctype = _ctype(c["name"])
        rows = []
        for n in field:
            mine = [(r, x) for r, x in apps.get(n, []) if r["type"] == ctype]
            wins = sum(1 for _, x in mine if x.get("rank") == 1)
            w = sum(h2h.get((n, o), {}).get("w", 0) for o in field if o != n)
            l = sum(h2h.get((n, o), {}).get("l", 0) for o in field if o != n)
            p = pr.get(n)
            rows.append(dict(name=n, wins=wins, played=len(mine), w=w, l=l,
                             rank=p["rank"] if p else None, form=p["form"] if p else None))
        rows.sort(key=lambda t: (-(t["w"] / (t["w"] + t["l"]) if t["w"] + t["l"] else 0), -t["wins"], t["name"].lower()))
        fav = rows[0] if rows and rows[0]["w"] + rows[0]["l"] else None
        lis = "".join(
            f'<li><a class="nm" href="{trader_href(t["name"])}">{e(t["name"])}{badge_html(bs.get(t["name"], []))}</a>'
            f'<span class="pl">{t["w"]}-{t["l"]}</span>'
            f'<span class="roast">{TYPE_LABEL[ctype]}: {t["wins"]}W in {t["played"]}'
            + (f' · Power #{t["rank"]}' if t["rank"] else "")
            + (f' · form {t["form"]:.0%}' if t["form"] is not None else "") + "</span></li>"
            for t in rows)
        when = ""
        if c.get("starts"):
            try:
                from datetime import datetime
                dt = datetime.fromisoformat(c["starts"])
                when = f' · {dt.strftime("%a")} {dt.strftime("%I:%M %p").lstrip("0")} CT'
            except ValueError:
                pass
        blocks.append(f"""
      <div class="phase">
        <div class="phase-head"><span class="pill next">On deck</span> {e(c["name"])}{when} <span class="phase-meta">{len(field)} crew in</span></div>
        <ol class="board tape">{lis}</ol>
        {f'<p class="fine">Tape favorite: <strong>{e(fav["name"])}</strong>, best head-to-head record against this field ({fav["w"]}-{fav["l"]}).</p>' if fav else ""}
      </div>""")
    return f"""
  <section class="comp tape" id="tape">
    <div class="comp-top"><h2>🥊 Tale of the Tape</h2><div class="comp-sub">Head to head vs this field · auto-built</div></div>
    <div class="comp-body">{''.join(blocks)}
    </div>
  </section>"""


def patch_tape(text: str, data: dict, ed: dict) -> str:
    sec = tape_section(data, ed)
    text = _set_auto(text, "tape", sec, r'<section id="storylines">', before=True)
    chip = '<a href="#tape"><span class="dot tape"></span>Tape</a>' if sec else None
    anchor = r'<a href="#crew">' if '<a href="#crew">' in text else r'<a href="#call">'
    return _set_auto(text, "tape-chip", chip, anchor, before=True)


# ---------------------------------------------------------------- The Receipts

def all_graded(data: dict) -> list[tuple[dict, dict]]:
    out = []
    for ed in sorted(data["editions"], key=lambda x: x["date"]):
        for c in ed.get("stats", {}).get("calls_graded", []):
            out.append((ed, c))
    return out


def open_calls(data: dict) -> list[str]:
    from pathlib import Path
    from pit_extras import ROOT
    newest = data["editions"][0]
    text = (ROOT / newest["filename"]).read_text(encoding="utf-8")
    m = re.search(r'<ol class="call-list">(.*?)</ol>', text, re.S)
    if not m:
        return []
    return [html.unescape(re.sub(r"<[^>]+>", "", li)).strip() for li in re.findall(r"<li>(.*?)</li>", m.group(1), re.S)]


def build_receipts(data: dict, fonts: str, theme_script: str) -> str:
    base = data["site_url"]
    graded = all_graded(data)
    booth = [(ed, ed["stats"]["booth"]) for ed in sorted(data["editions"], key=lambda x: x["date"]) if ed.get("stats", {}).get("booth")]
    now = booth[-1][1] if booth else None

    # by trader
    per: dict[str, list[str]] = {}
    for _, c in graded:
        for n in c.get("about", []):
            per.setdefault(n, []).append(c["result"])
    rows = sorted(per.items(), key=lambda kv: (-len(kv[1]), kv[0].lower()))
    by_trader = "".join(
        f'<li><a class="nm" href="{trader_href(n)}">{e(n)}</a>'
        f'<span class="pl">{r.count("hit")}-{r.count("miss")}</span>'
        f'<span class="roast">{r.count("hit") / len(r):.0%} when the Booth talks about them</span></li>'
        for n, r in rows if len(r) >= 3)

    # streaks
    best = worst = cur_h = cur_m = 0
    for _, c in graded:
        if c["result"] == "hit":
            cur_h, cur_m = cur_h + 1, 0
        else:
            cur_h, cur_m = 0, cur_m + 1
        best, worst = max(best, cur_h), max(worst, cur_m)

    log = "".join(
        f'<li class="{c["result"]}"><span class="rc-mark">{"✓" if c["result"] == "hit" else "✗"}</span>'
        f'<span class="rc-call">{e(c["call"])}</span><a class="rc-ed" href="{ed["filename"]}">{nice_date(ed["date"])}</a></li>'
        for ed, c in reversed(graded))
    pending = "".join(f"<li>{e(c)}</li>" for c in open_calls(data))
    hits = sum(1 for _, c in graded if c["result"] == "hit")
    strip = ""
    if now:
        strip += (f'<div class="strip-item"><div class="strip-label">Season</div><div class="strip-value">'
                  f'{now["season_hits"]} for {now["season_calls"]}</div><div class="strip-sub">'
                  f'{now["season_hits"] / now["season_calls"]:.3f}</div></div>')
    strip += (f'<div class="strip-item"><div class="strip-label">Itemized here</div><div class="strip-value">{len(graded)} calls</div>'
              f'<div class="strip-sub">{hits}-{len(graded) - hits}</div></div>'
              f'<div class="strip-item"><div class="strip-label">Best run</div><div class="strip-value">{best} straight</div><div class="strip-sub chg-up">hits</div></div>'
              f'<div class="strip-item"><div class="strip-label">Worst run</div><div class="strip-value">{worst} straight</div><div class="strip-sub chg-dn">misses</div></div>')
    body = f"""
  <section class="top-story">
    <div class="lead-kicker">The Booth, audited</div>
    <h2 class="lead-headline">The Receipts</h2>
    <p class="dek">Every call The Call has made and how it landed. The season record is the Booth's own count; the itemized log below starts with the calls each edition graded line by line.</p>
    <div class="strip">{strip}</div>
  </section>

  {f'''<section class="comp crew" id="open">
    <div class="comp-top"><h2>On the Record</h2><div class="comp-sub">Today's calls, graded tomorrow</div></div>
    <div class="comp-body"><ol class="call-list">{pending}</ol></div>
  </section>''' if pending else ""}

  <section class="comp crypto" id="by-trader">
    <div class="comp-top"><h2>Calls by Trader</h2><div class="comp-sub">Hit-miss on calls that name them · 3+ calls</div></div>
    <div class="comp-body"><ol class="board norank">{by_trader}</ol></div>
  </section>

  <section id="log">
    <h3 class="section-head">The Log</h3>
    <ol class="receipts">{log}</ol>
  </section>
"""
    desc = "The Receipts: every Pit Report prediction, graded. Hits, misses, and the Booth's record on each trader."
    return page("The Receipts · The Pit Report", desc, base + "receipts.html", base + "og/default.png",
                fonts, theme_script, "The Pit Report", ["The Receipts", f"{len(graded)} calls itemized", "Season 1"], body,
                here="season")


# ---------------------------------------------------------------- Jab Hall of Fame

def all_jabs(data: dict) -> list[dict]:
    from pit_extras import all_results
    by_comp = {r["comp"]: r for r in all_results(data)}
    out = []
    for ed in sorted(data["editions"], key=lambda x: x["date"]):
        for j in ed.get("stats", {}).get("jabs", []):
            r = by_comp.get(j.get("comp", ""))
            rows = {x["trader"]: x for x in (r or {}).get("rows", [])}
            s, t = rows.get(j.get("from")), rows.get(j.get("to"))
            verdict, gap = None, None
            if s and t and s.get("rank") and t.get("rank"):
                verdict = "backfired" if s["rank"] > t["rank"] else "called it"
                if s.get("pnl") is not None and t.get("pnl") is not None:
                    gap = t["pnl"] - s["pnl"]
            out.append(dict(j, ed=ed, sender=s, target=t, verdict=verdict, gap=gap))
    return out


def _jab_card(j: dict) -> str:
    s, t = j["sender"], j["target"]
    out = ""
    if j["verdict"]:
        cls = "dn" if j["verdict"] == "backfired" else "up"
        def fin(x):
            return f"{x['rank']}" + ("" if x.get("pnl") is None else f' (<span class="nw">{fmt_money(x["pnl"])}</span>)')
        word = "Backfired" if j["verdict"] == "backfired" else "Called it"
        out = (f'<span class="jab-verdict {cls}">{word}</span> '
               f'{e(j["from"])} finished {fin(s)}, {e(j["to"])} finished {fin(t)}.')
    meta = " · ".join(x for x in [e(j.get("comp", "")), e(j.get("time", ""))] if x)
    return (f'<li class="jab"><blockquote>“{e(j["text"])}”</blockquote>'
            f'<div class="jab-who">{_who(j["from"])} <span class="jab-arrow">→</span> {_who(j["to"])}</div>'
            f'<div class="jab-meta">{meta} · <a href="{j["ed"]["filename"]}">No. {j["ed"]["edition"]}</a></div>'
            f'{f"<p class=jab-out>{out}</p>" if out else ""}</li>')


def build_jabs(data: dict, fonts: str, theme_script: str) -> str:
    base = data["site_url"]
    jabs = all_jabs(data)
    fame = sorted([j for j in jabs if j["verdict"] == "backfired" and j["gap"] is not None], key=lambda j: -j["gap"])[:5]
    sent: dict[str, list[dict]] = {}
    recv: dict[str, int] = {}
    lines: dict[str, int] = {}
    for j in jabs:
        sent.setdefault(j["from"], []).append(j)
        recv[j["to"]] = recv.get(j["to"], 0) + 1
        key = re.sub(r"[^a-z0-9$ ]", "", j["text"].lower()).strip()
        lines[key] = lines.get(key, 0) + 1
    board = "".join(
        f'<li><a class="nm" href="{trader_href(n)}">{e(n)}</a><span class="pl">{len(js)}</span>'
        f'<span class="roast">featured jabs sent · {recv.get(n, 0)} received · '
        f'{sum(1 for j in js if j["verdict"] == "backfired")} backfired</span></li>'
        for n, js in sorted(sent.items(), key=lambda kv: (-len(kv[1]), kv[0].lower())))
    reused = sorted(((k, v) for k, v in lines.items() if v >= 2), key=lambda kv: -kv[1])
    reused_html = "".join(
        f'<li><span class="nm">“{e(next(j["text"] for j in jabs if re.sub(r"[^a-z0-9$ ]", "", j["text"].lower()).strip() == k))}”</span>'
        f'<span class="pl">×{v}</span></li>' for k, v in reused)
    body = f"""
  <section class="top-story">
    <div class="lead-kicker">Bone Daddy trash talk, archived</div>
    <h2 class="lead-headline">Jab Hall of Fame</h2>
    <p class="dek">Every Jab of the Day, scored against how the comp actually ended. "Backfired" means the sender finished below the target.</p>
  </section>

  <section class="comp cfb" id="fame">
    <div class="comp-top"><h2>🏆 Most Ironic</h2><div class="comp-sub">Backfired by the most money</div></div>
    <div class="comp-body"><ol class="jabs">{''.join(_jab_card(j) for j in fame)}</ol></div>
  </section>

  <section class="comp crew" id="senders">
    <div class="comp-top"><h2>The Senders</h2><div class="comp-sub">Featured jabs only</div></div>
    <div class="comp-body"><ol class="board norank">{board}</ol>
      {f'<details class="more"><summary>Recycled lines ({len(reused)})</summary><div class="more-body"><ol class="board reused">{reused_html}</ol></div></details>' if reused else ""}
    </div>
  </section>

  <section id="all">
    <h3 class="section-head">Every Jab of the Day</h3>
    <ol class="jabs">{''.join(_jab_card(j) for j in reversed(jabs))}</ol>
  </section>
"""
    desc = "Jab Hall of Fame: every Bone Daddy Jab of the Day, ranked by how badly it backfired."
    return page("Jab Hall of Fame · The Pit Report", desc, base + "jabs.html", base + "og/default.png",
                fonts, theme_script, "The Pit Report", ["Jab Hall of Fame", _plural(len(jabs), "jab"), "Season 1"], body,
                here="season")


# ---------------------------------------------------------------- home-screen app

APP_HEAD = ('<!-- app:start -->\n'
            '  <link rel="manifest" href="manifest.webmanifest">\n'
            '  <link rel="icon" type="image/png" sizes="32x32" href="assets/icon-32.png">\n'
            '  <link rel="apple-touch-icon" href="assets/apple-touch-icon.png">\n'
            '  <meta name="apple-mobile-web-app-capable" content="yes">\n'
            '  <meta name="mobile-web-app-capable" content="yes">\n'
            '  <meta name="apple-mobile-web-app-title" content="Pit Report">\n'
            '  <meta name="apple-mobile-web-app-status-bar-style" content="default">\n'
            '  <!-- app:end -->')


def inject_app(text: str) -> str:
    if "<!-- app:start -->" in text:
        return re.sub(r"<!-- app:start -->.*?<!-- app:end -->", lambda m: APP_HEAD, text, count=1, flags=re.S)
    m = re.search(r'<meta name="theme-color"[^>]*>', text)
    if m:
        return text[:m.end()] + "\n  " + APP_HEAD + text[m.end():]
    return text.replace("</head>", "  " + APP_HEAD + "\n</head>", 1)


MANIFEST = """{
  "name": "The Pit Report",
  "short_name": "Pit Report",
  "description": "Daily roast-booth recaps of every Bone Daddy PitViper comp.",
  "start_url": "./index.html",
  "scope": "./",
  "display": "standalone",
  "background_color": "#07080f",
  "theme_color": "#0a21c0",
  "icons": [
    {"src": "assets/icon-192.png", "sizes": "192x192", "type": "image/png"},
    {"src": "assets/icon-512.png", "sizes": "512x512", "type": "image/png"},
    {"src": "assets/icon-maskable-512.png", "sizes": "512x512", "type": "image/png", "purpose": "maskable"}
  ]
}
"""


def build_icons() -> str:
    """Home-screen icons. Rendered once; delete assets/icon-*.png to redraw."""
    from pit_extras import FONT_DIR, ROOT
    targets = {"icon-512.png": (512, False), "icon-192.png": (192, False), "apple-touch-icon.png": (180, True),
               "icon-maskable-512.png": (512, True), "icon-32.png": (32, False)}
    todo = {k: v for k, v in targets.items() if not (ROOT / "assets" / k).exists()}
    if not todo:
        return "icons: up to date"
    try:
        from PIL import Image, ImageDraw, ImageFont
    except ImportError:
        return "icons: Pillow not installed, skipped"
    S = 1024
    img = Image.new("RGB", (S, S), (7, 8, 15))
    px = img.load()
    stops = [(0, (2, 5, 32)), (.55, (18, 48, 232)), (1, (31, 195, 214))]
    for y in range(S):
        for x in range(0, S):
            t = min(1, max(0, (x * .35 + y * .65) / S))
            for (a, ca), (b, cb) in zip(stops, stops[1:]):
                if a <= t <= b:
                    k = (t - a) / (b - a)
                    px[x, y] = tuple(int(ca[i] + (cb[i] - ca[i]) * k) for i in range(3))
                    break
    d = ImageDraw.Draw(img)
    f = ImageFont.truetype(str(FONT_DIR / "KaushanScript-Regular.ttf"), 600)
    d.text((S / 2 + 10, S / 2 - 20), "P", font=f, fill=(244, 245, 255), anchor="mm")
    fm = ImageFont.truetype(str(FONT_DIR / "IBMPlexMono-Medium.ttf"), 92)
    d.text((S / 2, S - 150), "PIT", font=fm, fill=(230, 251, 253), anchor="mm")
    (ROOT / "assets").mkdir(exist_ok=True)
    for name, (size, full_bleed) in todo.items():
        im = img.resize((size, size), Image.LANCZOS)
        if not full_bleed and size >= 64:
            mask = Image.new("L", (size, size), 0)
            ImageDraw.Draw(mask).rounded_rectangle([0, 0, size - 1, size - 1], radius=int(size * .22), fill=255)
            out = Image.new("RGBA", (size, size), (0, 0, 0, 0))
            out.paste(im, (0, 0), mask)
            im = out
        im.save(ROOT / "assets" / name, optimize=True)
    return f"icons: {len(todo)} rendered"
