"""Power Rankings, rivalries, badges, next-up countdowns and Pit Wrapped.

Called from build.py. Everything is computed from editions.json
(stats.results and stats.comps), never from PitViper directly, and every
number on these pages traces back to a recapped result.

Time windows use the edition date a comp was recapped in ("ed_date"): an
edition dated Sunday covers comps that finished Saturday night and earlier.
"""
from __future__ import annotations

import html
import json
import re
from datetime import date, timedelta

from pit_extras import (TYPE_LABEL, TYPE_ORDER, all_results, chg, fmt_money, is_trader, nice_date, page,
                        trader_href)

e = html.escape

WIPEOUT = -9500          # P&L at or below this counts as a wipeout (sim bankrolls are $10,000)
POWER_MIN_SEASON = 5     # comps on the season to be ranked
POWER_WINDOW = 7         # days of "form" and "this week"
PRIOR = 5                # comps of average performance blended into every score
WRAPPED_YEAR = 2026
WRAPPED_LAST_ED = f"{WRAPPED_YEAR + 1}-01-01"   # the Jan 1 edition recaps Dec 31's comps
WRAPPED_LIVE_FROM = f"{WRAPPED_YEAR}-12-31"     # Wrapped tab appears once an edition this new exists


# ---------------------------------------------------------------- basics

def _d(iso: str) -> date:
    return date.fromisoformat(iso)


def results_until(data: dict, as_of: str | None = None, since: str | None = None) -> list[dict]:
    out = []
    for r in all_results(data):
        if as_of and r["ed_date"] > as_of:
            continue
        if since and r["ed_date"] <= since:
            continue
        out.append(r)
    return out


def field_of(r: dict) -> int:
    ranks = [x.get("rank") or 0 for x in r.get("rows", [])]
    return max([r.get("field") or 0] + ranks)


def allplay(r: dict, x: dict) -> float | None:
    """Share of the field this finish beat: 1.0 for first, 0.0 for last."""
    n = field_of(r)
    if not x.get("rank") or n < 2:
        return None
    return (n - x["rank"]) / (n - 1)


def appearances(results: list[dict]) -> dict[str, list[tuple[dict, dict]]]:
    out: dict[str, list[tuple[dict, dict]]] = {}
    for r in results:
        for x in r.get("rows", []):
            if is_trader(x.get("trader", "")):
                out.setdefault(x["trader"], []).append((r, x))
    return out


def _days_before(iso: str, n: int) -> str:
    return (_d(iso) - timedelta(days=n)).isoformat()


def win_type_streaks(results: list[dict], ctype: str) -> list[tuple[str, int, bool]]:
    """(winner, length, active) for each win streak in one comp type, oldest first.

    Only the last streak can be active, and only if that comp type ran in the 3 days
    before the newest recapped comp.
    """
    typed = [r for r in results if r["type"] == ctype and r.get("rows")]
    if not typed:
        return []
    out: list[list] = []
    for r in typed:
        w = next((x["trader"] for x in r["rows"] if x.get("rank") == 1), None)
        if out and out[-1][0] == w:
            out[-1][1] += 1
        else:
            out.append([w, 1, False])
    newest = max(r["ed_date"] for r in results)
    out[-1][2] = (_d(newest) - _d(typed[-1]["ed_date"])).days <= 3
    return [(w, n, a) for w, n, a in out if w]


# ---------------------------------------------------------------- power rankings

def power_rankings(data: dict, as_of: str, with_prev: bool = True) -> list[dict]:
    """Ranked list of active traders as of an edition date.

    Score (0 to 100) = 35% season all-play + 30% form (all-play over the last
    7 days) + 20% average P&L per comp (-$10k maps to 0, +$10k to 1) + 15% win rate.
    Ranked: 5+ comps on the season and at least one in the last 7 days.
    """
    season = appearances(results_until(data, as_of))
    week_start = _days_before(as_of, POWER_WINDOW)
    rows = []
    for name, apps in season.items():
        week = [(r, x) for r, x in apps if r["ed_date"] > week_start]
        if len(apps) < POWER_MIN_SEASON or not week:
            continue
        ap = [a for a in (allplay(r, x) for r, x in apps) if a is not None]
        ap_w = [a for a in (allplay(r, x) for r, x in week) if a is not None]
        pnl = [x["pnl"] for _, x in apps if x.get("pnl") is not None]
        wins = sum(1 for _, x in apps if x.get("rank") == 1)
        wk_wins = sum(1 for _, x in week if x.get("rank") == 1)
        wk_pnl = [x["pnl"] for _, x in week if x.get("pnl") is not None]
        # small samples are pulled toward average (PRIOR comps' worth of a middling result)
        s_ap = (sum(ap) + .5 * PRIOR) / (len(ap) + PRIOR)
        s_form = (sum(ap_w) + s_ap * 3) / (len(ap_w) + 3)
        avg = sum(pnl) / len(pnl) if pnl else 0
        s_money = min(1, max(0, (sum(pnl) / (len(pnl) + PRIOR) + 10000) / 20000))
        s_win = wins / (len(apps) + PRIOR)
        score = 100 * (.35 * s_ap + .30 * s_form + .20 * s_money + .15 * s_win)
        rows.append(dict(name=name, score=round(score, 1), comps=len(apps), wins=wins, allplay=s_ap,
                         form=s_form, avg=avg, week_comps=len(week), week_wins=wk_wins,
                         week_pnl=sum(wk_pnl) if wk_pnl else None))
    rows.sort(key=lambda t: (-t["score"], -t["wins"], t["name"].lower()))
    for i, t in enumerate(rows, 1):
        t["rank"] = i
    prev = {t["name"]: t["rank"] for t in power_rankings(data, _days_before(as_of, POWER_WINDOW), False)} if with_prev else {}
    for t in rows:
        t["prev"] = prev.get(t["name"])
    return rows


def luck(data: dict, as_of: str) -> tuple[tuple | None, tuple | None]:
    """(luckiest, unluckiest) of the week: the thinnest winning margin and the thinnest second place."""
    margins = []
    for r in results_until(data, as_of, _days_before(as_of, POWER_WINDOW)):
        rows = {x.get("rank"): x for x in r.get("rows", [])}
        a, b = rows.get(1), rows.get(2)
        if not a or not b or a.get("pnl") is None or b.get("pnl") is None:
            continue
        m = a["pnl"] - b["pnl"]
        if m <= 0 or not (is_trader(a["trader"]) and is_trader(b["trader"])):
            continue
        margins.append((m, r, a, b))
    if not margins:
        return None, None
    margins.sort(key=lambda t: t[0])
    m, r, a, b = margins[0]
    return (a["trader"], m, r), (b["trader"], m, r)


def _move(t: dict) -> str:
    if t["prev"] is None:
        return '<span class="mv new" title="New to the rankings">NEW</span>'
    d = t["prev"] - t["rank"]
    if d > 0:
        return f'<span class="mv up" title="Up {d} from last week">▲{d}</span>'
    if d < 0:
        return f'<span class="mv dn" title="Down {-d} from last week">▼{-d}</span>'
    return '<span class="mv eq" title="Same as last week">=</span>'


def power_board(rows: list[dict], badges: dict[str, list] | None = None, limit: int | None = None) -> str:
    items = []
    for t in rows[:limit]:
        n = t["name"]
        wk = f'{t["week_wins"]}W in {t["week_comps"]} this week'
        if t["week_pnl"] is not None:
            wk += f' · <span class="{chg(t["week_pnl"])}">{fmt_money(t["week_pnl"])}</span>'
        items.append(
            f'<li><span class="rk">{t["rank"]}</span>'
            f'<a class="nm" href="{trader_href(n)}">{e(n)}{badge_html((badges or {}).get(n, []))}</a>'
            f'<span class="pl pw-score">{t["score"]:.1f}{_move(t)}</span>'
            f'<span class="roast pw-line">{wk} · season {t["wins"]}W in {t["comps"]} · '
            f'beats {t["allplay"]:.0%} of fields</span></li>')
    return '<ol class="board power">' + "\n".join(items) + "</ol>"


POWER_NOTE = ("Score out of 100: 35% season all-play (share of each field you beat), 30% form (all-play over the "
              "last 7 days), 20% average P&amp;L per comp, 15% win rate. Small samples are pulled toward average. "
              "Ranked: 5+ comps and active in the last 7 days. Arrows compare to a week earlier.")


# ---------------------------------------------------------------- rivalries

def head_to_head(results: list[dict]) -> dict[tuple[str, str], dict]:
    """(a, b) -> {w, l, last} where w counts comps a finished above b."""
    h2h: dict[tuple[str, str], dict] = {}
    for r in results:
        rows = [x for x in r.get("rows", []) if x.get("rank") and is_trader(x.get("trader", ""))]
        for x in rows:
            for y in rows:
                if x is y or x["trader"] == y["trader"]:
                    continue
                rec = h2h.setdefault((x["trader"], y["trader"]), {"w": 0, "l": 0, "last": None})
                if x["rank"] < y["rank"]:
                    rec["w"] += 1
                elif x["rank"] > y["rank"]:
                    rec["l"] += 1
                rec["last"] = r
    return h2h


def rivals_of(name: str, h2h: dict, min_meet: int = 3) -> list[tuple[str, dict]]:
    out = [(b, rec) for (a, b), rec in h2h.items() if a == name and rec["w"] + rec["l"] >= min_meet]
    out.sort(key=lambda t: (-(t[1]["w"] + t[1]["l"]), t[0].lower()))
    return out


def nemesis_and_victim(name: str, h2h: dict) -> tuple[tuple | None, tuple | None]:
    """Nemesis: the rival you trail by the most finishes. Owns: the one you lead by the most. 5+ meetings."""
    rivals = rivals_of(name, h2h, 5)
    if not rivals:
        return None, None
    worst = max(rivals, key=lambda t: (t[1]["l"] - t[1]["w"], t[1]["w"] + t[1]["l"]))
    best = max(rivals, key=lambda t: (t[1]["w"] - t[1]["l"], t[1]["w"] + t[1]["l"]))
    return (worst if worst[1]["l"] > worst[1]["w"] else None), (best if best[1]["w"] > best[1]["l"] else None)


def rivalry_board(h2h: dict, limit: int = 6, min_meet: int = 5) -> list[tuple[str, str, dict]]:
    seen, out = set(), []
    for (a, b), rec in h2h.items():
        key = tuple(sorted((a, b), key=str.lower))
        if key in seen:
            continue
        seen.add(key)
        a, b = key
        rec = h2h[(a, b)]
        n = rec["w"] + rec["l"]
        if n >= min_meet:
            out.append((a, b, rec))
    out.sort(key=lambda t: (-(t[2]["w"] + t[2]["l"]), abs(t[2]["w"] - t[2]["l"]), t[0].lower()))
    return out[:limit]


def rivalry_of_week(data: dict, as_of: str) -> tuple[str, str, dict, dict] | None:
    week = head_to_head(results_until(data, as_of, _days_before(as_of, POWER_WINDOW)))
    season = head_to_head(results_until(data, as_of))
    pairs = rivalry_board(week, limit=1, min_meet=3)
    if not pairs:
        return None
    a, b, rec = pairs[0]
    return a, b, rec, season[(a, b)]


def past_links() -> str:
    import pit_extras
    return "".join(f'<a class="w-chip" href="season-{n}.html">🏆 Season {n} final</a>' for n in pit_extras.PAST_SEASONS)


def compare_href(a: str, b: str) -> str:
    from urllib.parse import quote
    return f"compare.html?a={quote(a)}&amp;b={quote(b)}"


def _rec(rec: dict) -> str:
    return f'{rec["w"]}-{rec["l"]}'


# ---------------------------------------------------------------- badges

BADGE_INFO = {
    "fire": ("🔥", "On fire"),
    "crown": ("👑", "Most titles this season"),
    "skull": ("💀", "Wipeout club: two or more wipeouts in the last 7 days"),
    "ice": ("🧊", "Ice cold: no top-half finish in the last 5 comps"),
}


def badges(data: dict, as_of: str) -> dict[str, list[tuple[str, str]]]:
    """name -> [(emoji, tooltip)] as of an edition date."""
    results = results_until(data, as_of)
    apps = appearances(results)
    week_start = _days_before(as_of, POWER_WINDOW)
    out: dict[str, list[tuple[str, str]]] = {}

    def add(n, key, tip=None):
        emoji, default = BADGE_INFO[key]
        out.setdefault(n, []).append((emoji, tip or default))

    # 🔥 active win streak of 2+ in any comp type
    for ctype in TYPE_ORDER:
        winners = [next((x["trader"] for x in r.get("rows", []) if x.get("rank") == 1), None)
                   for r in results if r["type"] == ctype and r.get("rows")]
        if not winners or not winners[-1] or not is_trader(winners[-1]):
            continue
        w, n = winners[-1], 0
        for x in reversed(winners):
            if x != w:
                break
            n += 1
        if n >= 2 and _d(as_of) - _d(next(r["ed_date"] for r in reversed(results) if r["type"] == ctype)) <= timedelta(days=3):
            if not any(b[0] == "🔥" for b in out.get(w, [])):
                add(w, "fire", f"On fire: {TYPE_LABEL[ctype]} W{n}")
    # 👑 most titles (outright)
    titles: dict[str, int] = {}
    for r in results:
        w = next((x["trader"] for x in r.get("rows", []) if x.get("rank") == 1), None)
        if w and is_trader(w):
            titles[w] = titles.get(w, 0) + 1
    if titles:
        top = sorted(titles.values(), reverse=True)
        if len(top) == 1 or top[0] > top[1]:
            w = max(titles, key=titles.get)
            add(w, "crown", f"Most titles this season ({titles[w]})")
    for name, lst in apps.items():
        # 💀 two or more wipeouts in the last 7 days
        wk = [x for r, x in lst if r["ed_date"] > week_start]
        n_wipe = sum(1 for x in wk if x.get("pnl") is not None and x["pnl"] <= WIPEOUT)
        if n_wipe >= 2:
            add(name, "skull", f"Wipeout club: {n_wipe} wipeouts in the last 7 days")
        # 🧊 last 5 comps all in the bottom half, none in the last 7 days... still cold if recent
        last5 = lst[-5:]
        if len(last5) == 5 and lst[-1][0]["ed_date"] > week_start and all(
                (allplay(r, x) is not None and allplay(r, x) < .5) for r, x in last5):
            add(name, "ice")
    return out


def badge_html(bs: list[tuple[str, str]]) -> str:
    if not bs:
        return ""
    return ('<span class="bdgs">' + "".join(f'<span class="bdg" title="{e(t)}" aria-label="{e(t)}">{em}</span>'
                                            for em, t in bs) + "</span>")


BDG_RE = re.compile(r'<span class="bdgs">(?:<span class="bdg"[^>]*>[^<]*</span>)*</span>')


def patch_badges(text: str, bs: dict[str, list]) -> str:
    """Badges inside every linked trader name of a v2 edition, as of that edition's date. Idempotent."""
    text = BDG_RE.sub("", text)

    def add(m):
        name = html.unescape(m.group(2))
        return f'{m.group(1)}{m.group(2)}{badge_html(bs.get(name, []))}</a>'
    return re.sub(r'(<a class="nm" href="trader-[^"]+">)([^<]+)</a>', add, text)


# ---------------------------------------------------------------- auto blocks inside editions

def _auto(key: str, inner: str) -> str:
    return f"<!-- auto:{key}:start -->{inner}<!-- auto:{key}:end -->"


def _set_auto(text: str, key: str, inner: str | None, anchor_re: str, before: bool = False) -> str:
    """Replace or insert an auto block. inner=None removes it."""
    pat = re.compile(rf"\n?<!-- auto:{key}:start -->.*?<!-- auto:{key}:end -->", re.S)
    text = pat.sub("", text)
    if inner is None:
        return text
    m = re.search(anchor_re, text, re.S)
    if not m:
        return text
    pos = m.start() if before else m.end()
    return text[:pos] + "\n" + _auto(key, inner) + text[pos:]


def power_section(data: dict, as_of: str) -> str | None:
    rows = power_rankings(data, as_of)
    if len(rows) < 3:
        return None
    bs = badges(data, as_of)
    lucky, unlucky = luck(data, as_of)
    riv = rivalry_of_week(data, as_of)
    extras = []
    if lucky:
        n, m, r = lucky
        extras.append(f'<li><strong>Luckiest:</strong> <a href="{trader_href(n)}">{e(n)}</a> won {e(r["comp"])} by '
                      f'<span class="chg-up">{fmt_money(m, sign=False)}</span>.</li>')
    if unlucky:
        n, m, r = unlucky
        extras.append(f'<li><strong>Unluckiest:</strong> <a href="{trader_href(n)}">{e(n)}</a> lost {e(r["comp"])} by '
                      f'<span class="chg-dn">{fmt_money(m, sign=False)}</span>.</li>')
    if riv:
        a, b, wk, season = riv
        extras.append(f'<li><strong>Rivalry of the Week:</strong> <a href="{trader_href(a)}">{e(a)}</a> vs '
                      f'<a href="{trader_href(b)}">{e(b)}</a>, {_rec(wk)} this week, {_rec(season)} on the season.</li>')
    return f"""
  <section class="comp power" id="power">
    <div class="comp-top"><h2>📈 Power Rankings</h2><div class="comp-sub">Week ending {nice_date(as_of)} · auto-scored</div></div>
    <div class="comp-body">
      {power_board(rows, bs, limit=8)}
      <ul class="pw-extras">{''.join(extras)}</ul>
      <p class="fine">{POWER_NOTE} <a href="season.html#power">Full rankings</a>.</p>
    </div>
  </section>"""


def power_line(data: dict, as_of: str) -> str | None:
    """Sunday one-liner: the top 3 and a link. The full board lives on season.html#power."""
    rows = power_rankings(data, as_of)
    if len(rows) < 3:
        return None
    top = " · ".join(f'#{i} <a href="{trader_href(t["name"])}">{e(t["name"])}</a>' for i, t in enumerate(rows[:3], 1))
    return (f'<p class="slim-link"><span class="sl-label">📈 Power Rankings updated</span> {top} · '
            f'<a href="season.html#power">Full rankings ›</a></p>')


def patch_power(text: str, data: dict, ed: dict) -> str:
    """Sunday v2 editions get a one-line Power Rankings link (after the awards, or after the top story)."""
    is_sunday = _d(ed["date"]).weekday() == 6
    sec = power_line(data, ed["date"]) if is_sunday else None
    anchor = r'<section class="awards".*?</section>' if '<section class="awards"' in text else r'<section class="top-story">.*?</section>'
    text = _set_auto(text, "power", sec, anchor)
    return _set_auto(text, "power-chip", None, "")


def next_up(ed: dict) -> list[tuple[str, str]]:
    out = []
    for c in ed.get("stats", {}).get("comps", []):
        if c.get("status") in ("upcoming", "live") and c.get("starts"):
            out.append((c["name"], c["starts"]))
    out.sort(key=lambda t: t[1])
    return out


def patch_nextup(text: str, ed: dict) -> str:
    """Countdown strip under the 30-second version, from stats.comps[].starts. pit.js runs the clock."""
    items = next_up(ed)
    inner = None
    if items:
        lis = "".join(f'<li data-starts="{e(s)}"><span class="nu-name">{e(n)}</span><span class="nu-clock"></span></li>'
                      for n, s in items)
        inner = f'<div class="nextup" hidden><span class="nu-label">Next up</span><ul>{lis}</ul></div>'
    return _set_auto(text, "nextup", inner, r'<div class="tldr">.*?</ul>\s*</div>')


# ---------------------------------------------------------------- season + trader additions

def season_sections(data: dict, final: bool = False) -> str:
    as_of = data["editions"][0]["date"]
    rows = power_rankings(data, as_of)
    bs = badges(data, as_of)
    h2h = head_to_head(results_until(data, as_of))
    riv = rivalry_board(h2h)
    riv_html = "".join(
        f'<li><a href="{trader_href(a)}">{e(a)}</a> <span class="riv-rec">{_rec(rec)}</span> '
        f'<a href="{trader_href(b)}">{e(b)}</a><span class="riv-sub">{rec["w"] + rec["l"]} meetings · <a href="{compare_href(a, b)}">full matchup</a></span></li>'
        for a, b, rec in riv)
    legend = "".join(f'<li><span class="bdg">{em}</span> {e(t)}</li>' for em, t in BADGE_INFO.values())
    return f"""
  <nav class="w-chips more-links" aria-label="More from the season">
    {'<a class="w-chip" href="#tonight">🎯 Tonight</a>' if not final else ''}<a class="w-chip" href="#power">📈 Power Rankings</a><a class="w-chip" href="#rivalries">⚔️ Rivalries</a>
    <a class="w-chip" href="receipts.html">🧾 The Receipts</a><a class="w-chip" href="jabs.html">🗯️ Jab Hall of Fame</a>
    <a class="w-chip" href="records.html">📕 Record Book</a><a class="w-chip" href="compare.html">🥊 Trader vs Trader</a>{past_links()}
  </nav>
  <section class="comp power" id="power">
    <div class="comp-top"><h2>📈 Power Rankings</h2><div class="comp-sub">{"Final" if final else "As of " + nice_date(as_of) + " · updates nightly"}</div></div>
    <div class="comp-body">
      {power_board(rows, bs) if rows else '<p class="dek">Not enough comps yet.</p>'}
      <p class="fine">{POWER_NOTE}</p>
      <ul class="bdg-legend">{legend}</ul>
    </div>
  </section>

  <section id="rivalries">
    <h3 class="section-head">Rivalries</h3>
    <p class="dek">Head to head: who finished higher in comps they both played.</p>
    <ol class="rivals">{riv_html}</ol>
  </section>
"""


def trader_sections(name: str, data: dict) -> tuple[str, str]:
    """(badges + power line for the header, rivalries section)."""
    as_of = data["editions"][0]["date"]
    bs = badges(data, as_of).get(name, [])
    pr = next((t for t in power_rankings(data, as_of) if t["name"] == name), None)
    h2h = head_to_head(results_until(data, as_of))
    nem, vic = nemesis_and_victim(name, h2h)
    head = ""
    if bs:
        head += '<ul class="bdg-legend inline">' + "".join(f'<li><span class="bdg">{em}</span> {e(t)}</li>' for em, t in bs) + "</ul>"
    if pr:
        head += (f'<p class="pw-pill">Power Ranking <strong>#{pr["rank"]}</strong> · {pr["score"]:.1f} '
                 f'{_move(pr)} <a href="season.html#power">see all</a></p>')
    rivals = rivals_of(name, h2h)
    if not rivals:
        return head, ""
    lis = []
    for b, rec in rivals:
        tag = ""
        if nem and nem[0] == b:
            tag = '<span class="riv-tag dn">Nemesis</span>'
        elif vic and vic[0] == b:
            tag = '<span class="riv-tag up">Owns them</span>'
        cls = "chg-up" if rec["w"] > rec["l"] else "chg-dn" if rec["w"] < rec["l"] else ""
        lis.append(f'<li><span class="nm"><a href="{trader_href(b)}">{e(b)}</a>{tag}</span>'
                   f'<a class="pl {cls}" href="{compare_href(name, b)}" title="Full matchup">{_rec(rec)} ›</a></li>')
    sec = f"""
  <section class="comp night" id="rivals">
    <div class="comp-top"><h2>Head to Head</h2><div class="comp-sub">Finished higher in comps you both played · 3+ meetings</div></div>
    <div class="comp-body"><ol class="board h2h">{''.join(lis)}</ol></div>
  </section>
"""
    return head, sec


# ---------------------------------------------------------------- Pit Wrapped

PERSONAS = [
    # key, title, line
    ("tourist", "The Tourist", "Bought a ticket, took a photo, went home. The Pit barely got to know you."),
    ("kamikaze", "The Kamikaze", "Every comp is a cliff and you love the view on the way down."),
    ("closer", "The Closer", "You don't play comps. You collect them."),
    ("ghost", "The Ghost", "Entered everything, touched nothing. A $0 finish is still a finish."),
    ("grinder", "The Grinder", "Never pretty, always there, usually ahead of somebody."),
    ("wildcard", "The Wildcard", "Nobody, including you, knows what happens next."),
]


def persona(apps: list[tuple[dict, dict]]) -> tuple[str, str]:
    n = len(apps)
    pnl = [x["pnl"] for _, x in apps if x.get("pnl") is not None]
    wins = sum(1 for _, x in apps if x.get("rank") == 1)
    wipes = sum(1 for p in pnl if p <= WIPEOUT)
    ap = [a for a in (allplay(r, x) for r, x in apps) if a is not None]
    if n < 5:
        key = "tourist"
    elif wipes / n >= .25 and wins / n < .35:
        key = "kamikaze"
    elif wins / n >= .35:
        key = "closer"
    elif pnl and sum(abs(p) for p in pnl) / len(pnl) < 300:
        key = "ghost"
    elif ap and sum(ap) / len(ap) >= .5:
        key = "grinder"
    else:
        key = "wildcard"
    return next((t, l) for k, t, l in PERSONAS if k == key)


def wrapped_data(data: dict) -> dict:
    results = [r for r in all_results(data) if r["ed_date"] <= WRAPPED_LAST_ED and r["ed_date"][:4] in (str(WRAPPED_YEAR), str(WRAPPED_YEAR + 1))]
    apps = appearances(results)
    h2h = head_to_head(results)
    titles = {n: sum(1 for _, x in a if x.get("rank") == 1) for n, a in apps.items()}
    title_rank = sorted(titles.values(), reverse=True)
    crew = {
        "comps": len(results),
        "wipeouts": sum(1 for a in apps.values() for _, x in a if x.get("pnl") is not None and x["pnl"] <= WIPEOUT),
        "traders": len(apps),
        "first": min(r["ed_date"] for r in results) if results else None,
    }
    people = []
    for name, a in sorted(apps.items(), key=lambda kv: (-len(kv[1]), kv[0].lower())):
        scored = [(r, x) for r, x in a if x.get("pnl") is not None]
        best = max(scored, key=lambda t: t[1]["pnl"]) if scored else None
        worst = min(scored, key=lambda t: t[1]["pnl"]) if scored else None
        by_type: dict[str, int] = {}
        for r, x in a:
            if x.get("rank") == 1:
                by_type[r["type"]] = by_type.get(r["type"], 0) + 1
        streak = 0
        for ctype in TYPE_ORDER:
            cur = 0
            for r in results:
                if r["type"] != ctype or not r.get("rows"):
                    continue
                w = next((x["trader"] for x in r["rows"] if x.get("rank") == 1), None)
                cur = cur + 1 if w == name else 0
                streak = max(streak, cur)
        nem, vic = nemesis_and_victim(name, h2h)
        title, line = persona(a)
        net = sum(x["pnl"] for _, x in scored)
        people.append(dict(
            name=name, comps=len(a), wins=titles[name], by_type=by_type, streak=streak, net=net,
            title_rank=title_rank.index(titles[name]) + 1, title_tied=title_rank.count(titles[name]) > 1,
            wipeouts=sum(1 for _, x in scored if x["pnl"] <= WIPEOUT),
            best=best, worst=worst, nemesis=nem, victim=vic, persona=title, persona_line=line,
            roast=(worst[1].get("roast") if worst and worst[1].get("roast") else
                   next((x.get("roast") for _, x in reversed(a) if x.get("roast")), "")),
        ))
    return {"crew": crew, "people": people}


def _short(text: str, limit: int = 130) -> str:
    """The punchline: the last sentence(s) of a roast that fit on a story card."""
    text = " ".join(text.split())
    if len(text) <= limit:
        return text
    out = ""
    for sent in reversed(re.split(r"(?:(?<=[.!?])|(?<=[.!?][\"”]))\s+", text)):
        if len(out) + len(sent) + 1 > limit:
            break
        out = (sent + " " + out).strip()
    if not out:
        out = text[:limit].rsplit(" ", 1)[0].rstrip(",;:") + "…"
    return out


def _nm(name: str, base: str = "") -> str:
    """Class list for a handle on a card: long handles get a smaller size so they don't break mid-word."""
    n = len(name)
    return (base + (" xl" if n > 16 else " l" if n > 11 else "")).strip()


def _ord(n: int) -> str:
    return f"{n}{'th' if 10 <= n % 100 <= 20 else {1: 'st', 2: 'nd', 3: 'rd'}.get(n % 10, 'th')}"


def _cards(p: dict) -> list[str]:
    n = p["name"]
    cards = []
    cards.append(f"""<div class="wcard c1"><div class="wc-top">Pit Wrapped {WRAPPED_YEAR}</div>
      <div class="wc-mid"><div class="wc-kick">Your year in the Pit</div><div class="wc-big {_nm(n, "name")}">{e(n)}</div>
      <div class="wc-stat"><b>{p["comps"]}</b> comps played</div>
      <div class="wc-stat"><b>{p["wins"]}</b> {"title" if p["wins"] == 1 else "titles"} · {"tied " if p["title_tied"] else ""}{_ord(p["title_rank"])} in the crew</div></div>
      <div class="wc-foot">The Pit Report · Bone Daddy</div></div>""")
    types = " · ".join(f"{TYPE_LABEL[t]} {p['by_type'][t]}" for t in TYPE_ORDER if t in p["by_type"]) or "Zero. Not one."
    cards.append(f"""<div class="wcard c2"><div class="wc-top">{e(n)} · the record</div>
      <div class="wc-mid"><div class="wc-kick">You won</div><div class="wc-big">{p["wins"]}</div><div class="wc-sub">{e(types)}</div>
      <div class="wc-stat">Longest streak <b>W{p["streak"]}</b></div>
      <div class="wc-stat">Net P&amp;L, every comp recapped<b class="blk {chg(p["net"])}">{fmt_money(round(p["net"]))}</b></div></div>
      <div class="wc-foot">The Pit Report · Bone Daddy</div></div>""")
    if p["best"]:
        r, x = p["best"]
        cards.append(f"""<div class="wcard c3"><div class="wc-top">{e(n)} · best night</div>
      <div class="wc-mid"><div class="wc-kick">{e(r["comp"])}</div><div class="wc-big money {chg(x["pnl"])}">{fmt_money(round(x["pnl"]))}</div>
      <div class="wc-sub">{_ord(x["rank"])} of {field_of(r)}</div>
      {f'<div class="wc-quote">“{e(_short(x["roast"]))}”</div>' if x.get("roast") else ""}</div>
      <div class="wc-foot">The Pit Report · Bone Daddy</div></div>""")
    if p["worst"] and p["worst"] is not p["best"]:
        r, x = p["worst"]
        cards.append(f"""<div class="wcard c4"><div class="wc-top">{e(n)} · the crater</div>
      <div class="wc-mid"><div class="wc-kick">{e(r["comp"])}</div><div class="wc-big money {chg(x["pnl"])}">{fmt_money(round(x["pnl"]))}</div>
      <div class="wc-sub">{p["wipeouts"]} wipeout{"" if p["wipeouts"] == 1 else "s"} on the year</div>
      {f'<div class="wc-quote">“{e(_short(x["roast"]))}”</div>' if x.get("roast") else ""}</div>
      <div class="wc-foot">The Pit Report · Bone Daddy</div></div>""")
    if p["nemesis"] or p["victim"]:
        lines = ""
        if p["nemesis"]:
            b, rec = p["nemesis"]
            lines += f'<div class="wc-kick">Your nemesis</div><div class="wc-big {_nm(b, "name")}">{e(b)}</div><div class="wc-sub">You went {_rec(rec)} against them</div>'
        if p["victim"]:
            b, rec = p["victim"]
            lines += f'<div class="wc-kick gap">You own</div><div class="wc-big {_nm(b, "name sm")}">{e(b)}</div><div class="wc-sub">{_rec(rec)} head to head</div>'
        cards.append(f"""<div class="wcard c5"><div class="wc-top">{e(n)} · rivals</div>
      <div class="wc-mid">{lines}</div><div class="wc-foot">The Pit Report · Bone Daddy</div></div>""")
    cards.append(f"""<div class="wcard c6"><div class="wc-top">{e(n)} · your Pit persona</div>
      <div class="wc-mid"><div class="wc-kick">You are</div><div class="wc-big name">{e(p["persona"])}</div>
      <div class="wc-sub">{e(p["persona_line"])}</div></div>
      <div class="wc-foot">unclejim7.github.io/The-Pit-Report</div></div>""")
    return cards


def build_wrapped(data: dict, fonts: str, theme_script: str) -> str:
    base = data["site_url"]
    w = wrapped_data(data)
    crew = w["crew"]
    final = data["editions"][0]["date"] >= WRAPPED_LAST_ED
    chips = "".join(f'<a class="w-chip" href="#w-{re.sub(r"[^a-z0-9]+", "-", p["name"].lower())}">{e(p["name"])}</a>'
                    for p in w["people"])
    blocks = []
    for p in w["people"]:
        sid = "w-" + re.sub(r"[^a-z0-9]+", "-", p["name"].lower())
        blocks.append(f"""
  <section class="wrapped-person" id="{sid}">
    <div class="wp-head"><h3><a href="{trader_href(p["name"])}">{e(p["name"])}</a></h3>
      <span class="wp-persona">{e(p["persona"])}</span></div>
    <div class="wdeck" data-name="{e(p["name"])}">{''.join(_cards(p))}</div>
    <div class="wp-actions"><button type="button" class="copy-tldr" data-save-cards>Save these cards</button>
      <span class="wp-hint">Swipe through · one image per card</span></div>
  </section>""")
    status = ("Final. Season 1 is in the books." if final
              else f"Preview: numbers keep moving until the Jan 1 edition locks it.")
    body = f"""
  <section class="top-story">
    <div class="lead-kicker">Pit Wrapped {WRAPPED_YEAR} · {status}</div>
    <h2 class="lead-headline">Your Year in the Pit</h2>
    <p class="dek">{crew["comps"]} comps recapped, {crew["wipeouts"]} wipeouts, {crew["traders"]} traders. Find yourself, save the cards, post them in the chat.</p>
    <nav class="w-chips" aria-label="Jump to a trader">{chips}</nav>
  </section>
  {''.join(blocks)}
"""
    desc = f"Pit Wrapped {WRAPPED_YEAR}: every Bone Daddy trader's year in the Pit, as story cards made for the group chat."
    out = page(f"Pit Wrapped {WRAPPED_YEAR} · The Pit Report", desc, base + "wrapped.html", base + "og/default.png",
               fonts, theme_script, "Pit Wrapped",
               [f"{WRAPPED_YEAR}", f"{crew['comps']} comps", "Bone Daddy Crew"], body, here="wrapped")
    lib = '<script src="https://cdnjs.cloudflare.com/ajax/libs/html2canvas/1.4.1/html2canvas.min.js" defer></script>'
    return out.replace("</body>", f'{lib}\n<script src="pit.js" defer></script>\n</body>', 1)


def wrapped_live(data: dict) -> bool:
    return data["editions"][0]["date"] >= WRAPPED_LIVE_FROM
