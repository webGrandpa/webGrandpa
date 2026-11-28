#!/usr/bin/env python3
"""
webGrandpa · profile plates
===========================
Generates every visual in ../README.md as a pair of animated SVGs
(<name>-dark.svg / <name>-light.svg) — GitHub picks one through <picture> and
prefers-color-scheme — and then writes README.md itself from the same data.

    pip install fonttools brotli
    python3 design/build.py            # all plates + README.md
    python3 design/build.py hero how   # only these plates
    python3 design/preview.py          # ../preview.html, to look before pushing

Copy, projects, links and numbers live in the DATA section at the bottom.
kit.py holds the engine, scenes.py the illustrations, README.md in this folder the rest.
"""
import datetime
import json
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from kit import (EASE, HOLD, NARROW, SNAP, THEMES, THIRD_N, THIRD_W, WIDE, Doc, arrow_e, arrow_ne, check,
                 clip_rect, corner_marks, led, mix, n, pills, rule_sweep, tile, tw, wrap)
import scenes

HERE = os.path.dirname(os.path.abspath(__file__))
OUT_DIR = os.path.normpath(os.path.join(HERE, "..", "assets"))


# ──────────────────────────────── hero ─────────────────────────────────
def name_shimmer(s, span):
    """Ink gradient with one slow band of light crossing the name."""
    t = s.t
    sh = s.uid("sh")
    # the band travels by animating x1/x2: WebKit (Safari) does not animate gradientTransform
    move = (f'keyTimes="0;.45;1" dur="11s" repeatCount="indefinite" calcMode="spline" keySplines="{EASE};{HOLD}"')
    s.d(f'<linearGradient id="{sh}" gradientUnits="userSpaceOnUse" x1="{n(-span)}" y1="0" x2="{n(-span * .2)}" y2="0">'
        f'<stop offset="0" stop-color="{t["ink"]}"/><stop offset=".36" stop-color="{t["ink"]}"/>'
        f'<stop offset=".5" stop-color="{t["hi"]}"/><stop offset=".64" stop-color="{t["ink"]}"/>'
        f'<stop offset="1" stop-color="{t["ink"]}"/>'
        f'<animate attributeName="x1" values="{n(-span)};{n(span * 1.2)};{n(span * 1.2)}" {move}/>'
        f'<animate attributeName="x2" values="{n(-span * .2)};{n(span * 2)};{n(span * 2)}" {move}/></linearGradient>')
    return f"url(#{sh})"


def ticker(s, x, y, rows, size, keyw, width, lh=None, slot=3.3, move=.55):
    """One line of status that rolls through `rows` = [(key, value)]."""
    t = s.t
    lh = lh or round(size * 2.1)
    cid = clip_rect(s, x - 2, y - size - 4, width, size + 10)
    M, T = len(rows), slot * len(rows)
    vals, kts, kss = [], [], []
    for i in range(M):
        vals += [f"0 {-i * lh}", f"0 {-i * lh}"]
        kts += [i * slot / T, (i * slot + slot - move) / T]
        kss += [HOLD, SNAP]
    vals.append(f"0 {-M * lh}")
    kts.append(1)
    g = [f'<g clip-path="url(#{cid})"><g>',
         f'<animateTransform attributeName="transform" type="translate" values="{";".join(vals)}" '
         f'keyTimes="{";".join(f"{k:.4f}" for k in kts)}" calcMode="spline" keySplines="{";".join(kss)}" '
         f'dur="{T:.2f}s" repeatCount="indefinite"/>']
    s.note(x - 2, y - size - 4, x - 2 + width, y + 6)          # the visible row; the rows waiting below claim nothing
    s.quiet += 1
    for i, (k, v) in enumerate(rows + rows[:1]):
        g.append(s.text(x, y + i * lh, k, "mono", size, "ink3"))
        g.append(s.text(x + keyw, y + i * lh, v, "monoM", size, "ink"))
        cw = keyw + tw(v, "monoM", size)
        if cw > width - size:
            print(f"  ! {s.name}: ticker row too long — {v!r}")
        g.append(f'<rect x="{n(x + cw + 5)}" y="{n(y + i * lh - size * .82)}" width="{n(size * .56)}" height="{n(size * 1.02)}" '
                 f'fill="{t["gold"]}"><animate attributeName="opacity" values="1;0" calcMode="discrete" dur="1.1s" repeatCount="indefinite"/></rect>')
    s.quiet -= 1
    g.append("</g></g>")
    s.add(*g)


def hero(theme):
    H = 480
    doc = Doc("hero", H, theme, "Giorgi Khiladze — frontend developer & designer",
              "Giorgi Khiladze (გიორგი ხილაძე) — frontend developer and designer in Batumi, Georgia. "
              + " ".join(f"{k}: {v}." for k, v in NOW))

    # ── wide
    s = doc.d
    scenes.seascape(s, horizon=356, sun_x=636, sun_r=88, bottom=H, fade=(.52, .72), seed=11, count=17, star_k=1.5)
    s.add(corner_marks(s))
    s.add(s.label(36, 46, "No. 00 — PROFILE", "gold", 10.5, 1.8, font="monoM"))
    lbl = "BATUMI, GEORGIA · UTC+04:00"
    s.add(s.label(810, 46, lbl, "ink2", 10.5, 1.8, anchor="end"))
    s.add(led(s, 810 - tw(lbl, "mono", 10.5, 1.8) - 12, 42.5, 3))
    s.add(s.label(810, 63, "41.6168° N · 41.6367° E", "ink3", 9.5, 1.6, anchor="end"))
    ink = name_shimmer(s, 640)
    s.add(s.text(30, 152, "Giorgi", "serif", 114, ink, ls=-1.6))
    s.add(s.text(30, 248, "Khiladze", "serif", 114, ink, ls=-1.6))
    s.add(s.text(37, 284, "გიორგი ხილაძე", "geo", 19, "gold", ls=1.2))
    s.add(s.text(36, 327, "Frontend developer & designer", "serifI", 31, "ink2"))
    s.add(led(s, 41, 399.5, 3))
    ticker(s, 58, 404, NOW, 13.5, 84, 440)
    s.add(s.label(36, 450, "FRONTEND · DESIGN · MOTION · SYSTEMS", "ink3", 10.5, 2.2))

    # ── narrow
    s = doc.m
    scenes.seascape(s, horizon=352, sun_x=226, sun_r=60, bottom=H, fade=(0, .34), seed=11, count=14, glitter=24, gulls=False,
                    ring_fade=(282, 326), star_k=1.6)
    s.add(s.label(20, 34, "No. 00 — PROFILE", "gold", 9.5, 1.6, font="monoM"))
    s.add(s.label(300, 34, "BATUMI · GE", "ink2", 9.5, 1.6, anchor="end"))
    s.add(led(s, 300 - tw("BATUMI · GE", "mono", 9.5, 1.6) - 10, 30.5, 2.6))
    ink = name_shimmer(s, 300)
    s.add(s.text(17, 106, "Giorgi", "serif", 76, ink, ls=-1))
    s.add(s.text(17, 170, "Khiladze", "serif", 76, ink, ls=-1))
    s.add(s.text(21, 198, "გიორგი ხილაძე", "geo", 15, "gold", ls=1))
    s.add(s.text(20, 232, "Frontend developer & designer", "serifI", 22, "ink2"))
    s.add(led(s, 24, 265.5, 2.6))
    ticker(s, 36, 269, NOW_SHORT, 10.5, 0, 268)
    return doc



# ─────────────────────────────── headers ───────────────────────────────
def header(theme, key, num, title, meta):
    """Section header — no plate, it sits straight on GitHub's page."""
    doc = Doc(f"h-{key}", 72, theme, f"{num} — {title}", plate=False)
    t = doc.t
    s = doc.d
    s.add(s.text(1, 49, num, "monoM", 12.5, "gold", ls=1))
    s.add(s.text(33, 55, title, "serif", 46, "ink", ls=-.5))
    x0 = 33 + tw(title, "serif", 46, -.5) + 22
    s.add(f'<path d="M{n(x0)} 40.5H{WIDE - 9}" stroke="{t["line2"]}"/>')
    s.add(f'<rect x="{WIDE - 7}" y="37" width="6" height="7" fill="{t["gold"]}"/>')
    s.add(rule_sweep(s, x0, WIDE - 10, 40.5, dur=8, seg=64))
    s.add(s.label(WIDE - 1, 27, meta, "ink3", 10, 1.8, anchor="end"))
    s = doc.m
    s.add(s.text(1, 46, num, "monoM", 11, "gold", ls=.8))
    s.add(s.text(26, 52, title, "serif", 38, "ink", ls=-.4))
    x0 = 26 + tw(title, "serif", 38, -.4) + 14
    if x0 < NARROW - 30:
        s.add(f'<path d="M{n(x0)} 38.5H{NARROW - 8}" stroke="{t["line2"]}"/>')
        s.add(f'<rect x="{NARROW - 6}" y="35.5" width="5" height="6" fill="{t["gold"]}"/>')
        s.add(rule_sweep(s, x0, NARROW - 9, 38.5, dur=8, seg=30))
    return doc


# ──────────────────────────────── about ────────────────────────────────
def stat_glyph(s, i, x, y):
    """40×28 animated mark for each number."""
    t = s.t
    g, l2 = t["gold"], t["line3"]
    out = []
    if i == 0:      # eight apps
        for k in range(8):
            cx, cy = x + (k % 4) * 10, y + 6 + (k // 4) * 11
            out.append(f'<rect x="{cx}" y="{cy}" width="7" height="7" rx="1.5" fill="{l2}"><animate attributeName="fill" '
                       f'values="{l2};{g};{l2};{l2}" keyTimes="0;.08;.3;1" dur="4.8s" begin="{k * .22:.2f}s" repeatCount="indefinite"/></rect>')
    elif i == 1:    # nine agents, nine bars
        for k in range(9):
            cx, cy = x + (k % 3) * 13, y + 2 + (k // 3) * 9
            w = (5, 9, 7, 10, 4, 8, 6, 9, 10)[k]
            out.append(f'<rect x="{cx}" y="{cy}" width="10" height="3" rx="1.5" fill="{l2}"/>'
                       f'<rect x="{cx}" y="{cy}" width="{w}" height="3" rx="1.5" fill="{g}"><animate attributeName="width" '
                       f'values="1;{w};{w};1" keyTimes="0;.45;.9;1" dur="{4 + k * .3:.1f}s" repeatCount="indefinite"/></rect>')
    elif i == 2:    # six years on shift
        for k in range(6):
            cx = x + k * 7
            out.append(f'<rect x="{cx}" y="{y + 4}" width="4" height="20" rx="1" fill="{l2}"><animate attributeName="fill" '
                       f'values="{l2};{g};{g}" keyTimes="0;.1;1" dur="6s" begin="{k * .5:.1f}s" repeatCount="indefinite" calcMode="discrete"/>'
                       f'<animate attributeName="fill" values="{g};{l2}" keyTimes="0;1" dur=".01s" begin="0s" fill="freeze"/></rect>')
    else:           # tenfold
        for k in range(10):
            cx, cy = x + 2 + (k % 5) * 8, y + 8 + (k // 5) * 10
            out.append(f'<circle cx="{cx}" cy="{cy}" r="2.4" fill="{l2}"><animate attributeName="fill" values="{g};{l2};{l2}" '
                       f'keyTimes="0;.3;1" dur="3.4s" begin="{k * .18:.2f}s" repeatCount="indefinite"/></circle>')
    return "".join(out)


def seal(s, cx, cy, r):
    """A slowly turning stamp: the craft in a ring, initials in the middle."""
    t = s.t
    pid = s.uid("sl")
    txt = "FRONTEND · DESIGN · MOTION · SYSTEMS · BATUMI · "
    s.d(f'<path id="{pid}" d="M{n(cx)} {n(cy)}m{-r} 0a{r} {r} 0 1 1 {2 * r} 0a{r} {r} 0 1 1 {-2 * r} 0"/>')
    size = 8.6
    ls = (math.tau * r - tw(txt, "monoM", size)) / len(txt)
    F = s._use("monoM", txt)
    return (f'<circle cx="{n(cx)}" cy="{n(cy)}" r="{n(r + 13)}" fill="none" stroke="{t["line2"]}"/>'
            f'<circle cx="{n(cx)}" cy="{n(cy)}" r="{n(r - 10)}" fill="none" stroke="{t["line2"]}" stroke-dasharray="1.5 5" stroke-linecap="round"/>'
            f'<g><animateTransform attributeName="transform" type="rotate" from="0 {n(cx)} {n(cy)}" to="360 {n(cx)} {n(cy)}" dur="48s" repeatCount="indefinite"/>'
            f'<text font-family="{F.family}, {F.fallback}" font-size="{size}" fill="{t["ink3"]}" letter-spacing="{ls:.3f}">'
            f'<textPath xlink:href="#{pid}">{txt}</textPath></text></g>'
            + s.text(cx, cy + 15, "gk", "serifI", 46, "gold", anchor="middle", ls=-1))


def stats_text():
    return "; ".join(f"{a}{'×' if b == '×' else (' ' + b if b else '')} {c}" for a, b, c in STATS)


def about(theme):
    H = 432
    doc = Doc("about", H, theme, "I design interfaces — and build everything behind them.",
              ABOUT_BODY + " " + stats_text() + ".", glow=(.96, -.05, .7, .7))
    # ── wide
    s = doc.d
    s.add(s.label(36, 50, "FIG. 1 — IN SHORT", "gold", 10.5, 1.8, font="monoM"))
    s.add(s.text(33, 124, "I design interfaces — and build", "serif", 54, "ink", ls=-.6))
    s.add(s.text(33, 180, "everything behind them.", "serifI", 54, "gold", ls=-.6))
    s.add(s.text(36, 220, ABOUT_BODY, "sans", 15, "ink2"))
    s.add(seal(s, 744, 136, 46))
    tw_, th_, gap = (774 - 3 * 10) / 4, 150, 10
    for i, (num, unit, label) in enumerate(STATS):
        x, y = 36 + i * (tw_ + gap), 252
        s.add(tile(s, x, y, tw_, th_, 14))
        s.add(stat_glyph(s, i, x + tw_ - 56, y + 20))
        s.add(s.text(x + 16, y + 78, num, "serif", 66, "gold", ls=-1))
        nx = x + 16 + tw(num, "serif", 66, -1)
        if unit == "×":
            s.add(s.text(nx + 3, y + 78, unit, "serif", 44, "gold"))
        elif unit:
            s.add(s.text(nx + 6, y + 78, unit.upper(), "monoM", 12, "gold", ls=1))
        for j, L in enumerate(wrap(label.upper(), "mono", 9.5, tw_ - 30, 1.1)[:3]):
            s.add(s.label(x + 18, y + 104 + j * 15, L, "ink3", 9.5, 1.1))
    # ── narrow
    s = doc.m
    s.add(s.label(20, 34, "FIG. 1 — IN SHORT", "gold", 9.5, 1.6, font="monoM"))
    s.add(s.text(18, 78, "I design interfaces —", "serif", 32, "ink", ls=-.4))
    s.add(s.text(18, 112, "and build", "serif", 32, "ink", ls=-.4))
    s.add(s.text(18 + tw("and build ", "serif", 32, -.4), 112, "everything", "serifI", 32, "gold", ls=-.4))
    s.add(s.text(18, 146, "behind them.", "serifI", 32, "gold", ls=-.4))
    s.para(20, 174, ABOUT_BODY, "sans", 13, "ink2", 282, 19, maxlines=3)
    tw_, th_, gap = (280 - 8) / 2, 92, 8
    for i, (num, unit, label) in enumerate(STATS):
        x, y = 20 + (i % 2) * (tw_ + gap), 232 + (i // 2) * (th_ + gap)
        s.add(tile(s, x, y, tw_, th_, 12))
        s.add(s.text(x + 11, y + 46, num, "serif", 44, "gold", ls=-.8))
        nx = x + 11 + tw(num, "serif", 44, -.8)
        if unit == "×":
            s.add(s.text(nx + 2, y + 46, unit, "serif", 30, "gold"))
        elif unit:
            s.add(s.text(nx + 5, y + 46, unit.upper(), "monoM", 10, "gold", ls=.8))
        for j, L in enumerate(wrap(STATS_SHORT[i].upper(), "mono", 8.6, tw_ - 20, .7)[:3]):
            s.add(s.label(x + 12, y + 63 + j * 12, L, "ink3", 8.6, .7))
    return doc


# ─────────────────────────────── features ──────────────────────────────
def feature(theme, key, d):
    """A full-width project plate: words on one side, a living vignette on the other."""
    H = 440
    doc = Doc(f"card-{key}", H, theme, f'{d["title"]} — {d["tagline"]}',
              f'{d["title"]}: {d["tagline"]} {d.get("extra", "")} Built with {", ".join(d["tags"])}.',
              glow=d.get("glow"))
    t = doc.t
    flip = d.get("flip", False)
    tagline = d["tagline"].replace(" — ", "\u00a0— ")       # a dash closes a line, it never opens one

    # ── wide
    s = doc.d
    TX, TW_, VW, VH = (450, 360, 372, 368) if flip else (36, 360, 372, 368)
    VX = 36 if flip else 846 - 36 - VW
    d["visual"](s, VX, 36, VW, VH, False)
    s.add(s.label(TX, 53, d["no"], "gold", 10.5, 1.7, font="monoM"))
    if d.get("status"):
        sx = TX + tw(d["no"], "monoM", 10.5, 1.7) + 14
        s.add(led(s, sx + 2, 49.5, 2.6))
        s.add(s.label(sx + 15, 53, d["status"], "ink2", 9.5, 1.5))
    s.add(s.text(TX + TW_ - 17, 53, d["domain"], "mono", 11, "gold", anchor="end", ls=.5))
    s.add(arrow_ne(TX + TW_ - 10.5, 43.5, 9.5, t["gold"], 1.4))
    s.add(s.text(TX - 3, 121, d["title"], "serif", 64, "ink", ls=-.8))
    if d.get("aka"):
        s.add(s.rich(TX + tw(d["title"], "serif", 64, -.8) + 12, 121, d["aka"], "serifI", 17))
    s.add(s.label(TX, 146, d["role"], "ink3", 10, 1.6))
    y = s.para(TX, 177, tagline, "sans", 15, "ink2", TW_ - 4, 23, maxlines=4, bal="auto")
    d["detail"](s, TX, max(y + 2, 262), TW_)
    pills(s, TX, 397, d["tags"], TX + TW_ + 6)

    # ── narrow
    s = doc.m
    d["visual"](s, 20, 20, 280, 172, True)
    head = [(d.get("no_m", d["no"]), "gold"), (f'  —  {d["role_short"]}', "ink3")]
    if tw("".join(part for part, _ in head), "monoM", 9.5, 1.4) > 262:
        print(f"  ! card-{key}: the phone header line runs into its arrow")
    s.add(s.rich(20, 217, head, "monoM", 9.5, ls=1.4))
    s.add(arrow_ne(291, 208.5, 8.5, t["gold"], 1.4))
    s.add(s.text(18, 258, d["title"], "serif", 42, "ink", ls=-.5))
    if d.get("aka"):
        s.add(s.rich(18 + tw(d["title"], "serif", 42, -.5) + 9, 258, d["aka"], "serifI", 14))
    y = s.para(20, 283, tagline, "sans", 13.5, "ink2", 282, 20, maxlines=5, bal="auto")
    lm = d.get("line_m", [])
    floor = 380
    if lm and y <= 384 - 12.5 * (len(lm) - 1):
        for i, L in enumerate(lm):
            s.add(s.label(20, 388 - 12.5 * (len(lm) - 1 - i), L, "gold", 8.8, .9))
        floor = 388 - 12.5 * (len(lm) - 1) - 19
    for i, row in enumerate(d.get("facts_m", [])):         # a short tagline leaves room: a fact or two fills it
        yy = y + 12 + i * 19
        if yy > floor:
            break
        if tw(row, "sans", 12.2) > 300 - 38:
            print(f"  ! card-{key}: phone fact too long — {row!r}")
        s.add(check(21, yy - 4.5, 8, t["gold"], 1.5))
        s.add(s.text(38, yy, row, "sans", 12.2, "ink2"))
    pills(s, 20, 411, d["tags_m"], 304, size=9.5, ls=1, padx=8, h=21)
    return doc


def detail_sportgen(s, x, y, w):
    """Eight apps, each with its platform glyph and who it is for; they light up in turn."""
    t = s.t
    apps = SPORTGEN["apps"]
    cw, ch, gap = (w - 3 * 6) / 4, 38, 6
    for i, (name, who, mobile) in enumerate(apps):
        cx, cy = x + (i % 4) * (cw + gap), y + (i // 4) * (ch + gap)
        a = (f'<animate attributeName="stroke" values="{t["line2"]};{t["gold"]};{t["line2"]};{t["line2"]}" keyTimes="0;.06;.22;1" '
             f'dur="6.4s" begin="{i * .32:.2f}s" repeatCount="indefinite"/>')
        s.add(f'<rect x="{n(cx + .5)}" y="{n(cy + .5)}" width="{n(cw - 1)}" height="{ch - 1}" rx="8" fill="{t["bg2"]}" stroke="{t["line2"]}">{a}</rect>')
        gx, gy = cx + 8, cy + ch / 2
        if mobile:
            s.add(f'<rect x="{n(gx + 2)}" y="{n(gy - 8)}" width="9" height="16" rx="2.4" fill="none" stroke="{t["gold"]}" stroke-width="1.2"/>'
                  f'<path d="M{n(gx + 5)} {n(gy + 5)}h3" stroke="{t["gold"]}" stroke-width="1.2" stroke-linecap="round"/>')
        else:
            s.add(f'<rect x="{n(gx)}" y="{n(gy - 6.5)}" width="14" height="11" rx="2" fill="none" stroke="{t["gold"]}" stroke-width="1.2"/>'
                  f'<path d="M{n(gx)} {n(gy - 3)}h14M{n(gx + 4)} {n(gy + 7.5)}h6" stroke="{t["gold"]}" stroke-width="1.2" stroke-linecap="round"/>')
        s.add(s.text(cx + 28, cy + 16.5, name, "monoM", 10.5, "ink", ls=.8))
        s.add(s.text(cx + 28, cy + 28.5, who, "mono", 7.8, "ink3"))
    s.add(s.label(x, y + 2 * ch + gap + 16, "6 WEB · NEXT.JS", "ink3", 9, 1.3))
    s.add(s.label(x + w, y + 2 * ch + gap + 16, "2 MOBILE · EXPO / REACT NATIVE", "ink3", 9, 1.3, anchor="end"))


def visual_sportgen(s, x, y, w, h, compact):
    if compact:
        scenes.sportgen_radar(s, x + w / 2, y + h / 2 + 2, 60, compact=True)
    else:
        scenes.sportgen_panel(s, x, y, w, h)


def detail_kvali(s, x, y, w):
    """Nine agents as chips, and the one command that starts it."""
    t = s.t
    rows = [["Claude Code", "Codex", "Gemini CLI", "Antigravity", "Copilot"],
            ["Cline", "Roo Code", "Kilo Code", "OpenCode", "AGENTS.md"]]
    for r, row in enumerate(rows):
        cx = x
        for name in row:
            agent = name != "AGENTS.md"                  # the last chip is a convention, not an agent
            cwid = tw(name, "sansM", 10) + (22 if agent else 16)
            s.add(f'<rect x="{n(cx + .5)}" y="{n(y + r * 28 + .5)}" width="{n(cwid - 1)}" height="21" rx="10.5" fill="{t["bg2"]}" stroke="{t["line2"]}"/>')
            if agent:
                s.add(f'<circle cx="{n(cx + 10)}" cy="{n(y + r * 28 + 11)}" r="2.6" fill="{t["gold"]}"/>')
            s.add(s.text(cx + (17 if agent else 8), y + r * 28 + 14.6, name, "sansM", 10, "ink2" if agent else "ink3"))
            cx += cwid + 5
        if cx - 5 > x + w + 4:
            print(f"  ! card-kvali: agent row {r} overflows ({cx - x:.0f} > {w})")
    by = y + 64
    cmd = "npx @kvali/cli"
    bw = tw("$ " + cmd, "mono", 12.5) + 40
    s.add(f'<rect x="{n(x + .5)}" y="{n(by + .5)}" width="{n(bw)}" height="31" rx="8" fill="{t["sunk"]}" stroke="{t["line2"]}"/>')
    s.add(s.rich(x + 13, by + 20.5, [("$ ", "gold"), (cmd, "ink")], "mono", 12.5))
    s.add(f'<rect x="{n(x + 13 + tw("$ " + cmd, "mono", 12.5) + 4)}" y="{n(by + 9.5)}" width="7" height="13" fill="{t["gold"]}">'
          f'<animate attributeName="opacity" values="1;0" calcMode="discrete" dur="1.1s" repeatCount="indefinite"/></rect>')
    s.add(s.text(x + bw + 14, by + 14.5, "or search “Kvali”", "sans", 11, "ink3"))
    s.add(s.text(x + bw + 14, by + 28, "in your editor’s Extensions", "sans", 11, "ink3"))


def visual_kvali(s, x, y, w, h, compact):
    if compact:
        scenes.kvali_panel(s, x, y + 11, w, 150, compact=True)
    else:
        scenes.kvali_panel(s, x, y, w, h)


def facts(rows):
    """A short list of checked facts under the tagline (four rows, or three set a little wider apart)."""
    step = 25 if len(rows) > 3 else 31

    def draw(s, x, y, w):
        t = s.t
        for i, row in enumerate(rows):
            yy = y + 6 + i * step
            s.add(check(x + 1, yy - 1, 9, t["gold"], 1.6))
            s.add(s.text(x + 20, yy + 3.5, row, "sans", 13, "ink2"))
            if tw(row, "sans", 13) > w - 20:
                print(f"  ! fact too long: {row!r}")
    return draw


def visual_zoy(s, x, y, w, h, compact):
    scenes.zoy_playroom(s, x, y, w, h, compact)



# ─────────────────────────────── bench ─────────────────────────────────
def bench(theme):
    """What is still being built — three items, each with a bar that has not arrived yet."""
    H = 250
    doc = Doc("bench", H, theme, "In progress — " + ", ".join(b["title"] for b in BENCH),
              " ".join(f'{b["title"]}: {b["body"]} ({", ".join(b["stack"])})' for b in BENCH))
    t = doc.t

    def bar(s, x, y, w, i):
        seg = w * .34
        cid = clip_rect(s, x, y - 2, w, 4, 2)
        return (f'<rect x="{n(x)}" y="{n(y - 1.5)}" width="{n(w)}" height="3" rx="1.5" fill="{t["line2"]}"/>'
                f'<g clip-path="url(#{cid})"><rect x="{n(x - seg)}" y="{n(y - 1.5)}" width="{n(seg)}" height="3" rx="1.5" fill="{t["gold"]}">'
                f'<animate attributeName="x" values="{n(x - seg)};{n(x + w)}" dur="{2.6 + i * .5:.1f}s" repeatCount="indefinite" '
                f'calcMode="spline" keyTimes="0;1" keySplines="{EASE}"/></rect></g>')

    s = doc.d
    s.add(s.label(36, 46, "ON THE BENCH", "gold", 10.5, 1.8, font="monoM"))
    s.add(s.label(810, 46, "3 IN PROGRESS", "ink3", 10.5, 1.8, anchor="end"))
    cw = (774 - 2 * 30) / 3
    for i, b in enumerate(BENCH):
        x = 36 + i * (cw + 30)
        if i:
            s.add(f'<path d="M{n(x - 15.5)} 66V{H - 30}" stroke="{t["line"]}"/>')
        s.add(bar(s, x, 70, cw, i))
        s.add(s.text(x - 1, 108, b["title"], "serif", 29, "ink", ls=-.3))
        y = s.para(x, 131, b["body"], "sans", 12.8, "ink2", cw, 19, maxlines=4)
        s.add(s.label(x, H - 26, " · ".join(b["stack"]).upper(), "gold", 9.5, 1.3))
    s = doc.m
    s.add(s.label(20, 32, "ON THE BENCH", "gold", 9.5, 1.6, font="monoM"))
    s.add(s.label(300, 32, "3 IN PROGRESS", "ink3", 9.5, 1.6, anchor="end"))
    for i, b in enumerate(BENCH):
        y = 56 + i * 65
        s.add(bar(s, 20, y, 280, i))
        s.add(s.text(19, y + 26, b.get("title_m", b["title"]), "serif", 22, "ink", ls=-.2))
        s.add(s.label(300, y + 24, " · ".join(b["stack"][:2]).upper(), "gold", 8.5, .9, anchor="end"))
        s.add(s.text(20, y + 44, b["short"], "sans", 12, "ink2"))
    return doc


# ────────────────────────────── how I work ─────────────────────────────
def how_glyph(s, i):
    """64×40 line glyphs, one per principle."""
    t = s.t
    g, i3, l2, bg = t["gold"], t["ink3"], t["line3"], t["bg2"]
    if i == 0:  # artboard → markup
        return (f'<rect x=".5" y="6.5" width="28" height="22" rx="2" fill="none" stroke="{i3}"/>'
                f'<circle cx="9" cy="15" r="3" fill="none" stroke="{i3}"/><path d="M5 25l7-6 5 4 6-6" fill="none" stroke="{i3}"/>'
                f'<path d="M43 10l-6 7.5 6 7.5M57 10l6 7.5-6 7.5M52 8l-4 19" fill="none" stroke="{g}" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/>'
                f'<circle r="1.7" fill="{g}"><animateMotion dur="2.6s" repeatCount="indefinite" path="M29 17.5H36"/>'
                f'<animate attributeName="opacity" values="0;1;0" dur="2.6s" repeatCount="indefinite"/></circle>')
    if i == 1:  # one root, many packages
        kids = [(6, 34), (32, 34), (58, 34)]
        out = '<path d="' + "".join(f"M32 6L{x} {y}" for x, y in kids) + f'" stroke="{l2}"/>'
        for k, (x, y) in enumerate(kids):
            out += (f'<circle r="2" fill="{g}"><animateMotion dur="3s" begin="{k * .35:.2f}s" repeatCount="indefinite" '
                    f'path="M32 6L{x} {y}" keyPoints="0;1;1" keyTimes="0;.4;1" calcMode="linear"/>'
                    f'<animate attributeName="opacity" values="0;1;1;0;0" keyTimes="0;.05;.38;.42;1" dur="3s" begin="{k * .35:.2f}s" repeatCount="indefinite"/></circle>'
                    f'<rect x="{x - 4.5}" y="{y - 4.5}" width="9" height="9" rx="2" fill="{bg}" stroke="{i3}"/>')
        return out + f'<circle cx="32" cy="6" r="4.5" fill="{bg}" stroke="{g}" stroke-width="1.3"/>'
    if i == 2:  # nightly review
        out = (f'<circle cx="20" cy="20" r="13" fill="{g}" fill-opacity=".9"/><circle cx="27" cy="14" r="11.5" fill="{bg}"/>'
               + check(42, 21, 14, g, 1.6))
        for k, (x, y) in enumerate(((52, 6), (60, 30), (36, 34))):
            out += (f'<circle cx="{x}" cy="{y}" r="1.3" fill="{i3}"><animate attributeName="opacity" values=".2;1;.2" '
                    f'dur="{2.2 + k * .7:.1f}s" repeatCount="indefinite"/></circle>')
        return out
    # docs first
    out = (f'<path d="M14.5 .5H40L48.5 9V39.5H14.5Z" fill="none" stroke="{i3}"/><path d="M40 .5V9H48.5" fill="none" stroke="{i3}"/>')
    for k, w in enumerate((22, 26, 18)):
        y = 15 + k * 7
        out += (f'<rect x="20" y="{y}" width="{w}" height="2" rx="1" fill="{l2}"/>'
                f'<rect x="20" y="{y}" width="0" height="2" rx="1" fill="{g}"><animate attributeName="width" '
                f'values="0;0;{w};{w};0" keyTimes="0;{.1 + k * .18:.2f};{.25 + k * .18:.2f};.92;1" dur="4s" repeatCount="indefinite"/></rect>')
    return out


def how(theme):
    H = 372
    doc = Doc("how", H, theme, "How I work",
              " ".join(f"{i + 1:02d}. {a.replace('→', 'to')}: {b}" for i, (a, b, _) in enumerate(HOW)))
    t = doc.t

    def title(s, x, y, text, size):
        for j, part in enumerate(text.split("→")):
            part = part.strip()
            if j:
                s.add(arrow_e(x + size * .2, y - size * .28, size * .7, t["gold"], 1.6))
                x += size * 1.15
            s.add(s.text(x, y, part, "serif", size, "ink", ls=-.3))
            x += tw(part, "serif", size, -.3)

    s = doc.d
    TW_, TH_, G = (WIDE - 28 - 12) / 2, (H - 28 - 12) / 2, 12
    for i, (ttl, body, _) in enumerate(HOW):
        tx, ty = 14 + (i % 2) * (TW_ + G), 14 + (i // 2) * (TH_ + G)
        s.add(tile(s, tx, ty, TW_, TH_, 14))
        if i == 2:  # the nightly review bot gets a sweep
            cid, gid = clip_rect(s, tx, ty, TW_, TH_, 14), s.uid("sw")
            s.d(f'<linearGradient id="{gid}" x1="0" x2="1"><stop offset="0" stop-color="{t["gold"]}" stop-opacity="0"/>'
                f'<stop offset=".9" stop-color="{t["gold"]}" stop-opacity=".07"/><stop offset="1" stop-color="{t["gold"]}" stop-opacity=".22"/></linearGradient>')
            s.add(f'<g clip-path="url(#{cid})"><g><rect x="{n(tx - 160)}" y="{n(ty)}" width="160" height="{n(TH_)}" fill="url(#{gid})"/>'
                  f'<rect x="{n(tx - 1)}" y="{n(ty)}" width="1" height="{n(TH_)}" fill="{t["gold"]}" opacity=".55"/>'
                  f'<animateTransform attributeName="transform" type="translate" values="0 0;{n(TW_ + 160)} 0;{n(TW_ + 160)} 0" '
                  f'keyTimes="0;.55;1" dur="7s" repeatCount="indefinite" calcMode="spline" keySplines="{EASE};{HOLD}"/></g></g>')
        s.add(s.label(tx + 22, ty + 36, f"{i + 1:02d}", "gold", 10.5, 1.8, font="monoM"))
        s.add(f'<g transform="translate({n(tx + TW_ - 104)} {n(ty + 18)}) scale(1.28)">{how_glyph(s, i)}</g>')
        title(s, tx + 20, ty + 84, ttl, 31)
        s.para(tx + 22, ty + 110, body, "sans", 13.5, "ink2", TW_ - 44, 20, maxlines=3)
    s = doc.m
    TW_, TH_, G = (NARROW - 16 - 8) / 2, (H - 16 - 8) / 2, 8
    for i, (ttl, _, short) in enumerate(HOW):
        tx, ty = 8 + (i % 2) * (TW_ + G), 8 + (i // 2) * (TH_ + G)
        s.add(tile(s, tx, ty, TW_, TH_, 12))
        s.add(s.label(tx + 13, ty + 26, f"{i + 1:02d}", "gold", 9.5, 1.5, font="monoM"))
        s.add(f'<g transform="translate({n(tx + TW_ - 58)} {n(ty + 12)}) scale(.7)">{how_glyph(s, i)}</g>')
        lines = wrap(ttl.replace(" → ", " → "), "serif", 20, TW_ - 22, -.2)
        yy = ty + 62
        for L in lines[:2]:
            title(s, tx + 12, yy, L, 20)
            yy += 22
        s.para(tx + 13, yy + 2, short, "sans", 11.5, "ink2", TW_ - 24, 16, maxlines=5)
    return doc


# ─────────────────────────────── toolkit ───────────────────────────────
def toolkit(theme):
    """The stack as a small periodic table: one element per tool, grouped by layer."""
    H = 412
    total = sum(len(i) for _, i in TOOLKIT)
    doc = Doc("toolkit", H, theme, "Toolkit, grouped by layer",
              ". ".join(f"{g.title()}: {', '.join(nm for _, nm in items)}" for g, items in TOOLKIT) + ".",
              glow=(.5, 1.1, .7, .55))
    t = doc.t
    s = doc.d
    s.add(s.label(36, 46, "FIG. 4 — TOOLKIT", "gold", 10.5, 1.8, font="monoM"))
    s.add(s.label(810, 46, f"{total} TOOLS · {len(TOOLKIT)} LAYERS · ONE WORKSPACE", "ink3", 10.5, 1.8, anchor="end"))
    GW, GAP = (774 - 3 * 26) / 4, 26
    TWd, THd, tg = (GW - 8) / 2, 62, 8
    idx = 0
    for gi, (name, items) in enumerate(TOOLKIT):
        gx = 36 + gi * (GW + GAP)
        s.add(s.rich(gx, 84, [(f"{gi + 1:02d}  ", "gold"), (name, "ink2")], "monoM", 10, ls=1.6))
        s.add(f'<path d="M{n(gx)} 96.5H{n(gx + GW)}" stroke="{t["line2"]}"/>')
        for k, (sym, nm) in enumerate(items):
            x, y = gx + (k % 2) * (TWd + tg), 110 + (k // 2) * (THd + tg)
            s.add(f'<rect x="{n(x + .5)}" y="{n(y + .5)}" width="{n(TWd - 1)}" height="{THd - 1}" rx="8" fill="{t["bg2"]}" stroke="{t["line"]}"/>')
            s.add(f'<rect x="{n(x + .5)}" y="{n(y + .5)}" width="{n(TWd - 1)}" height="{THd - 1}" rx="8" fill="none" stroke="{t["gold"]}" '
                  f'stroke-opacity="0"><animate attributeName="stroke-opacity" values="0;1;0;0" keyTimes="0;.04;.14;1" dur="9s" '
                  f'begin="{idx * .32:.2f}s" repeatCount="indefinite"/></rect>')
            s.add(s.text(x + 8, y + 14, f"{idx + 1:02d}", "mono", 8, "ink4"))
            s.add(s.text(x + TWd - 9, y + 34, sym, "serif", 28, "gold", anchor="end", ls=-.3))
            for j, L in enumerate(wrap(nm, "sansM", 10, TWd - 16)[:2]):
                s.add(s.text(x + 8, y + 40 + j * 12 if len(wrap(nm, "sansM", 10, TWd - 16)) > 1 else y + 51, L, "sansM", 10, "ink2"))
            idx += 1
    s.add(s.label(810, 110 + 3 * (THd + tg) + 38, "PNPM + TURBOREPO BY DEFAULT", "gold", 9.5, 1.6, anchor="end"))
    s.add(s.label(810, 110 + 3 * (THd + tg) + 55, "CLAUDE CODE IN EVERY REPO", "ink3", 9.5, 1.6, anchor="end"))
    # ── narrow
    s = doc.m
    s.add(s.label(20, 32, "FIG. 4 — TOOLKIT", "gold", 9.5, 1.6, font="monoM"))
    s.add(s.label(300, 32, f"{total} TOOLS", "ink3", 9.5, 1.6, anchor="end"))
    y = 58
    for gi, (name, items) in enumerate(TOOLKIT):
        s.add(s.rich(20, y, [(f"{gi + 1:02d}  ", "gold"), (name, "ink3")], "monoM", 9.5, ls=1.4))
        s.add(f'<path d="M20 {n(y + 9.5)}H300" stroke="{t["line"]}"/>')
        y = s.para(20, y + 29, "  ·  ".join(nm for _, nm in items), "sansM", 12.8, "ink", 282, 19.5, maxlines=2) + 24
    return doc


# ──────────────────────────────── path ─────────────────────────────────
def path_plate(theme):
    H = 412
    doc = Doc("path", H, theme, "Path — from operator to instructor",
              " ".join(f"{spoken(p)}: {r}, {spoken(o)}. {nt}" for p, r, o, nt in PATH) +
              " Languages: " + ", ".join(f"{a} ({b})" for a, b in LANGS) + ".", glow=(.05, .2, .6, .6))
    t = doc.t
    s = doc.d
    s.add(s.label(36, 50, "FIG. 5 — TRAJECTORY", "gold", 10.5, 1.8, font="monoM"))
    s.add(s.label(810, 50, "2020 — NOW", "ink3", 10.5, 1.8, anchor="end"))
    ys = [98, 170, 242, 314]
    lx = 50
    s.add(f'<path d="M{lx + .5} {ys[0]}V{ys[-1]}" stroke="{t["line2"]}"/>')
    s.add(f'<circle cx="{lx + .5}" cy="{ys[-1]}" r="3" fill="{t["gold"]}" opacity="0">'
          f'<animate attributeName="cy" values="{ys[-1]};{ys[0]};{ys[0]}" keyTimes="0;.6;1" calcMode="spline" keySplines="{EASE};{HOLD}" dur="5s" repeatCount="indefinite"/>'
          f'<animate attributeName="opacity" values="0;1;1;0;0" keyTimes="0;.1;.5;.6;1" dur="5s" repeatCount="indefinite"/></circle>')
    for i, ((period, role, org, note), y) in enumerate(zip(PATH, ys)):
        if period == "NOW":
            s.add(led(s, lx + .5, y, 5, 2.6 + i * .4))
        else:
            s.add(f'<circle cx="{lx + .5}" cy="{y}" r="5" fill="{t["bg"]}" stroke="{t["gold"]}"/>')
        s.add(s.label(78, y + 4, period, "gold", 10.5, 1.8, font="monoM"))
        s.add(s.text(196, y + 9, role, "serif", 33, "ink", ls=-.3))
        s.add(s.label(198, y + 29, org, "ink3", 9.5, 1.4))
        s.para(548, y - 3, note, "sans", 13.5, "ink2", 262, 20, maxlines=2)
        if i < len(PATH) - 1:
            s.add(f'<path d="M78 {y + 44.5}H810" stroke="{t["line"]}"/>')
    yl = 381
    s.add(f'<path d="M36 {yl - 25.5}H810" stroke="{t["line2"]}"/>')
    s.add(s.label(78, yl + 1, "LANGUAGES", "gold", 10.5, 1.8, font="monoM"))
    parts = []
    for i, (a, b) in enumerate(LANGS):
        parts += [(("    ·    " if i else "") + a, "ink", "sansM"), (f"  {b}", "ink3")]
    s.add(s.rich(196, yl + 2, parts, "sans", 14.5))
    # ── narrow
    s = doc.m
    s.add(s.label(20, 32, "FIG. 5 — TRAJECTORY", "gold", 9.5, 1.6, font="monoM"))
    ys = [66, 140, 214, 288]
    lx = 26
    s.add(f'<path d="M{lx + .5} {ys[0]}V{ys[-1]}" stroke="{t["line2"]}"/>')
    for i, ((period, role, org, note), y) in enumerate(zip(PATH, ys)):
        if period == "NOW":
            s.add(led(s, lx + .5, y, 4.2, 2.6 + i * .4))
        else:
            s.add(f'<circle cx="{lx + .5}" cy="{y}" r="4.2" fill="{t["bg"]}" stroke="{t["gold"]}"/>')
        s.add(s.label(44, y + 3.5, period, "gold", 9.5, 1.5, font="monoM"))
        s.add(s.text(43, y + 30, role, "serif", 24, "ink", ls=-.2))
        s.add(s.label(44, y + 46, PATH_ORG_SHORT[i], "ink3", 8.6, 1))
    s.add(f'<path d="M20 348.5H300" stroke="{t["line2"]}"/>')
    s.add(s.label(20, 370, "LANGUAGES", "gold", 9.5, 1.5, font="monoM"))
    parts = []
    for i, (a, b) in enumerate(LANGS):
        parts += [((" · " if i else "") + a, "ink", "sansM"), (f" {b}", "ink3")]
    s.add(s.rich(20, 391, parts, "sans", 11.2))
    return doc


# ─────────────────────────────── signal ────────────────────────────────
def load_signal():
    """A year of contribution counts (design/data/signal.json, refreshed by fetch_signal.py) and what it adds up to."""
    with open(os.path.join(HERE, "data", "signal.json"), encoding="utf-8") as fh:
        raw = json.load(fh)
    days = [(datetime.date.fromisoformat(d), c) for d, c in raw["days"]]
    counts = [c for _, c in days]
    nz = sorted(c for c in counts if c)
    q = [nz[min(len(nz) - 1, int(len(nz) * f))] for f in (.45, .72, .9)] if nz else [1, 2, 3]

    def level(c):
        return 0 if c == 0 else 1 + sum(c > t for t in q)

    longest = cur = 0
    for c in counts:
        cur = cur + 1 if c else 0
        longest = max(longest, cur)
    tail = counts if counts[-1] else counts[:-1]          # today may still be empty
    streak = 0
    for c in reversed(tail):
        if not c:
            break
        streak += 1
    best = max(days, key=lambda dc: dc[1])
    wd = [0] * 7
    for d, c in days:
        wd[(d.weekday() + 1) % 7] += c                    # Sunday first, as GitHub draws it
    return dict(days=days, level=level, total=raw.get("total", sum(counts)), streak=streak, longest=longest, best=best,
                active=sum(1 for c in counts if c), weekdays=wd, fetched=datetime.date.fromisoformat(raw["fetched"]))


def heat_colors(t):
    return [t["bg3"] if t["dark"] else t["sunk"], mix(t["bg"], t["gold"], .30), mix(t["bg"], t["gold"], .55),
            mix(t["bg"], t["gold"], .82), t["hi"] if t["dark"] else mix(t["gold"], "#000000", .25)]


def heatmap(s, sig, x0, y0, cell, gap, weeks, months=True, wk_labels=True):
    """GitHub's calendar in gold: one column per week, Sunday on top. Returns (width, height)."""
    t = s.t
    cols = heat_colors(t)
    days = sig["days"]
    first = days[0][0] - datetime.timedelta(days=(days[0][0].weekday() + 1) % 7)
    ncols = ((days[-1][0] - first).days // 7) + 1
    skip = max(0, ncols - weeks)
    pitch = cell + gap
    out, lit, last_month = [], [], None
    for d, c in days:
        col = (d - first).days // 7 - skip
        if col < 0:
            continue
        row = (d.weekday() + 1) % 7
        x, y = x0 + col * pitch, y0 + row * pitch
        out.append(f'<rect x="{n(x)}" y="{n(y)}" width="{n(cell)}" height="{n(cell)}" rx="{n(cell * .22)}" fill="{cols[sig["level"](c)]}"/>')
        if c:
            lit.append(f'<rect x="{n(x)}" y="{n(y)}" width="{n(cell)}" height="{n(cell)}" rx="{n(cell * .22)}" fill="#fff"/>')
        if months and row == 0 and d.month != last_month and d.day <= 7:
            if col < weeks - 2:
                s.add(s.label(x, y0 + 7 * pitch + 12, d.strftime("%b").upper(), "ink3", 8.5, 1.2))
            last_month = d.month
    s.add("".join(out))
    W = min(weeks, ncols) * pitch - gap
    # a slow light crossing the year, catching only the days with work in them
    gid, mid = s.uid("hs"), s.uid("hm")
    s.d(f'<linearGradient id="{gid}" x1="0" x2="1"><stop offset="0" stop-color="{t["hi"]}" stop-opacity="0"/>'
        f'<stop offset=".5" stop-color="{t["hi"]}" stop-opacity="{.75 if t["dark"] else .6}"/><stop offset="1" stop-color="{t["hi"]}" stop-opacity="0"/></linearGradient>'
        f'<mask id="{mid}" maskUnits="userSpaceOnUse" x="{n(x0)}" y="{n(y0)}" width="{n(W)}" height="{n(7 * pitch)}">{"".join(lit)}</mask>')
    s.add(f'<g mask="url(#{mid})"><rect x="{n(x0 - 120)}" y="{n(y0)}" width="120" height="{n(7 * pitch)}" fill="url(#{gid})">'
          f'<animate attributeName="x" values="{n(x0 - 120)};{n(x0 + W)};{n(x0 + W)}" keyTimes="0;.62;1" dur="9s" repeatCount="indefinite"/></rect></g>')
    # today
    d, c = days[-1]
    col, row = (d - first).days // 7 - skip, (d.weekday() + 1) % 7
    tx, ty = x0 + col * pitch + cell / 2, y0 + row * pitch + cell / 2
    s.add(f'<rect x="{n(tx - cell / 2 - 2)}" y="{n(ty - cell / 2 - 2)}" width="{n(cell + 4)}" height="{n(cell + 4)}" rx="{n(cell * .3)}" fill="none" stroke="{t["gold"]}">'
          f'<animate attributeName="opacity" values="1;.2;1" dur="2.4s" repeatCount="indefinite"/></rect>')
    if wk_labels:
        for row, lab in ((1, "MON"), (3, "WED"), (5, "FRI")):
            s.add(s.label(x0 - 8, y0 + row * pitch + cell * .78, lab, "ink4", 7.5, .8, anchor="end"))
    return W, 7 * pitch - gap


def signal(theme):
    H = 318
    sig = load_signal()
    total = f'{sig["total"]:,}'
    best_d, best_c = sig["best"]
    doc = Doc("signal", H, theme, "Signal — a year of contributions on GitHub",
              f"{total} contributions in the last twelve months; longest streak {sig['longest']} days; "
              f"busiest day {best_c} on {best_d.strftime('%-d %B %Y')}.", glow=(.02, 1.0, .6, .5))
    t = doc.t
    upd = sig["fetched"].strftime("%-d %b %Y").upper()
    stats = [(str(sig["streak"]), "DAYS", "CURRENT STREAK"), (str(sig["longest"]), "DAYS", "LONGEST STREAK"),
             (str(best_c), best_d.strftime("%-d %b").upper(), "BEST DAY"), (str(sig["active"]), "", "ACTIVE DAYS")]

    def weekdays(s, x, y, w, h):
        wd, mx = sig["weekdays"], max(sig["weekdays"]) or 1
        bw = (w - 6 * 5) / 7
        for i, v in enumerate(wd):
            bh = max(2, h * v / mx)
            top = v == mx
            s.add(f'<rect x="{n(x + i * (bw + 5))}" y="{n(y + h - bh)}" width="{n(bw)}" height="{n(bh)}" rx="2" '
                  f'fill="{t["gold"] if top else t["line3"]}"/>')
            s.add(s.label(x + i * (bw + 5) + bw / 2, y + h + 13, "SMTWTFS"[i], "gold" if top else "ink4", 8, 0, anchor="middle",
                          font="monoM" if top else "mono"))

    # ── wide
    s = doc.d
    s.add(s.label(36, 50, "FIG. 6 — CONTRIBUTIONS", "gold", 10.5, 1.8, font="monoM"))
    s.add(s.label(810, 50, f"LAST 12 MONTHS · UPDATED {upd}", "ink3", 10.5, 1.8, anchor="end"))
    s.add(s.text(32, 132, total, "serif", 82, "gold", ls=-1.6))
    s.add(s.label(36, 154, "CONTRIBUTIONS IN THE LAST YEAR", "ink3", 9.5, 1.5))
    x = 272
    for i, (val, unit, lab) in enumerate(stats[:3]):
        if i:
            s.add(f'<path d="M{n(x - 16.5)} 86V150" stroke="{t["line"]}"/>')
        s.add(s.text(x - 1, 126, val, "serif", 44, "ink", ls=-.6))
        if unit:
            s.add(s.label(x + tw(val, "serif", 44, -.6) + 5, 126, unit, "ink3", 9.5, 1.2))
        s.add(s.label(x, 148, lab, "ink3", 9, 1.2))
        x += 128
    s.add(f'<path d="M{n(x - 16.5)} 86V150" stroke="{t["line"]}"/>')
    s.add(s.label(x, 92, "BUSIEST WEEKDAY", "ink3", 9, 1.2))
    weekdays(s, x, 102, 810 - x, 32)
    gx = 68
    cell, gap = 11.56, 2.44
    heatmap(s, sig, gx, 180, cell, gap, 53)
    # ── narrow
    s = doc.m
    s.add(s.label(20, 32, "FIG. 6 — CONTRIBUTIONS", "gold", 9.5, 1.6, font="monoM"))
    s.add(s.text(17, 92, total, "serif", 62, "gold", ls=-1.2))
    s.add(s.label(20, 111, "CONTRIBUTIONS IN THE LAST YEAR", "ink3", 8.6, 1))
    x = 20
    for i, (val, unit, lab) in enumerate(stats[:3]):
        if i:
            s.add(f'<path d="M{n(x - 9.5)} 128V164" stroke="{t["line"]}"/>')
        s.add(s.text(x, 148, val, "serif", 25, "ink", ls=-.3))
        if unit:
            s.add(s.label(x + tw(val, "serif", 25, -.3) + 3, 148, unit, "ink3", 7.6, .6))
        s.add(s.label(x, 162, lab, "ink3", 7.6, .6))
        x += 96
    cell, gap = 8.7, 2.14
    heatmap(s, sig, 20, 182, cell, gap, 26, wk_labels=False)
    s.add(s.label(20, 296, "LAST 26 WEEKS", "ink3", 8.6, 1.2))
    s.add(s.label(300, 296, f"UPDATED {upd}", "ink3", 8.6, 1.2, anchor="end"))
    return doc


# ────────────────────────────── contact ────────────────────────────────
def button(theme, key, label, handle, i=0):
    H = 84
    doc = Doc(f"btn-{key}", H, theme, f"{label} — {handle}", wide=THIRD_W, narrow=THIRD_N, rx=42,
              stroke=THEMES[theme]["gold"], stroke_op=.7)
    t = doc.t

    def arrow(s, cx, cy, r, sz):
        return (f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="{t["line2"]}"/>'
                f'<g>{arrow_ne(cx - sz / 2, cy - sz / 2, sz, t["gold"], 1.6)}'
                f'<animateTransform attributeName="transform" type="translate" values="0 0;0 0;3 -3;0 0" keyTimes="0;.7;.85;1" '
                f'dur="3s" begin="{i * .45:.2f}s" repeatCount="indefinite"/></g>')

    s = doc.d
    s.add(s.text(30, 45, label, "serif", 31, "ink", ls=-.3))
    s.add(s.text(31, 63, handle, "mono", 9.8, "ink3", ls=.6))
    s.add(arrow(s, THIRD_W - 43, H / 2, 21, 13))
    s = doc.m
    s.add(s.text(THIRD_N / 2, 39, label, "serif", 21, "ink", anchor="middle", ls=-.2))
    s.add(f'<g>{arrow_ne(THIRD_N / 2 - 5, 51, 10, t["gold"], 1.5)}'
          f'<animateTransform attributeName="transform" type="translate" values="0 0;0 0;2.5 -2.5;0 0" keyTimes="0;.7;.85;1" '
          f'dur="3s" begin="{i * .45:.2f}s" repeatCount="indefinite"/></g>')
    return doc


def footer(theme):
    H = 300
    doc = Doc("footer", H, theme, QUOTE, "Giorgi Khiladze · Batumi, Georgia. Set in Instrument Serif, Inter and JetBrains Mono.")
    s = doc.d
    scenes.seascape(s, horizon=214, sun_x=WIDE / 2, sun_r=74, bottom=H, fade=(0, .16), seed=4, count=13, glitter=22,
                    sink=.72, ship=False, rings=False, gulls=False, star_box=(16, WIDE - 16, 16, 196))
    s.add(corner_marks(s))
    s.add(s.label(36, 46, "COLOPHON", "gold", 10.5, 1.8, font="monoM"))
    s.add(s.label(810, 46, "SET IN INSTRUMENT SERIF · INTER · JETBRAINS MONO", "ink3", 10, 1.6, anchor="end"))
    s.add(s.text(WIDE / 2, 124, f"“{QUOTE}”", "serifI", 41, "ink", anchor="middle", ls=-.2))
    s.add(s.label(WIDE / 2, 160, "GIORGI KHILADZE  ·  BATUMI, GEORGIA", "ink3", 10.5, 2.4, anchor="middle"))
    s = doc.m
    scenes.seascape(s, horizon=222, sun_x=NARROW / 2, sun_r=52, bottom=H, fade=(0, .1), seed=4, count=11, glitter=16,
                    sink=.72, ship=False, rings=False, gulls=False, star_box=(10, NARROW - 10, 14, 204))
    s.add(s.label(NARROW / 2, 32, "COLOPHON", "gold", 9.5, 1.6, anchor="middle", font="monoM"))
    for i, L in enumerate(["“I am mentoring to learn,", "and learning to lead.”"]):
        s.add(s.text(NARROW / 2, 82 + i * 34, L, "serifI", 28, "ink", anchor="middle", ls=-.2))
    s.add(s.label(NARROW / 2, 150, "GIORGI KHILADZE · BATUMI", "ink3", 9.5, 1.8, anchor="middle"))
    return doc


# ──────────────────────────────── DATA ─────────────────────────────────
NOW = [("building", "SportGen — a multi-sport SaaS ecosystem"),
       ("shipping", "Kvali — open-source agent progress tracker"),
       ("shipped", "Zoy Toy · Artisser · FixMob"),
       ("teaching", "JavaScript & React @ 10x Academy"),
       ("into", "shaders, scroll scenes, clean architecture")]
NOW_SHORT = [("", "building SportGen — multi-sport SaaS"),
             ("", "shipping Kvali — agent progress tracker"),
             ("", "shipped Zoy Toy · Artisser · FixMob"),
             ("", "teaching JS & React @ 10x Academy"),
             ("", "into shaders, scroll scenes & motion")]


SPORTGEN = dict(
    no="01 / FLAGSHIP", status="NOW BUILDING", role="ARCHITECTURE · DESIGN · FRONTEND", role_short="NOW BUILDING",
    title="SportGen", domain="sportgen.org", url="https://sportgen.org/",
    tagline="Multi-sport SaaS ecosystem for youth sports, starting with Georgian football — eight apps "
            "connecting federations, clubs, coaches, referees and scouts.",
    extra="Apps: FMS (federations), CMS (clubs), Scout, Arena (tournaments), Web, Admin, Coach and Referee. "
          "Ships a 30-criteria player evaluation framework with age-phase weighting and RAE correction.",
    apps=[("FMS", "federations", False), ("CMS", "clubs", False), ("SCOUT", "scouting", False), ("ARENA", "tournaments", False),
          ("WEB", "public site", False), ("ADMIN", "platform", False), ("COACH", "3 roles", True), ("REFEREE", "match day", True)],
    tags=["NEXT.JS", "REACT NATIVE", "GRAPHQL", "TURBOREPO"], tags_m=["NEXT.JS", "REACT NATIVE", "TURBOREPO"],
    line_m=["FMS · CMS · SCOUT · ARENA", "WEB · ADMIN · COACH · REFEREE"],
    visual=visual_sportgen, detail=detail_sportgen, glow=(.8, .45, .62, .8))

KVALI = dict(
    no="02 / OPEN SOURCE", role="MIT · IN YOUR EDITOR, TERMINAL AND PHONE", role_short="MIT LICENSED",
    title="Kvali", aka=[("კვალი", "gold", "geo"), (" — Georgian for “trace”", "ink3")], domain="webGrandpa/kvali", url="https://github.com/webGrandpa/kvali",
    tagline="One progress bar for every AI coding agent — the plan, the current step, time left, tokens and plan "
            "limits. Local and read-only: it reads what each agent already writes to disk.",
    extra="Reads Claude Code, Codex, Gemini CLI, Antigravity, GitHub Copilot, Cline, Roo Code, Kilo Code and OpenCode, "
          "and anything that follows AGENTS.md. Install: npx @kvali/cli, or search Kvali in your editor's extensions.",
    tags=["TYPESCRIPT", "VS CODE EXTENSION", "CLI", "PREACT"], tags_m=["TYPESCRIPT", "VS CODE", "CLI"],
    line_m=["$ npx @kvali/cli"],
    visual=visual_kvali, detail=detail_kvali, flip=True, glow=(.2, .5, .62, .8))

ZOYTOY = dict(
    no="03 / E-COMMERCE", role="DESIGN · FULL STACK", role_short="FULL STACK",
    line_m=["RENTALS · 4 MINI-GAMES · KA / RU / EN"],
    title="Zoy Toy", domain="zoytoy.vercel.app", url="https://zoytoy.vercel.app/",
    tagline="Online shop for a toy store in Batumi — pre-loved toys from the USA and Europe, rentals, "
            "and mini-games that win real discounts.",
    extra="Storefront and admin in one Next.js app with Payload CMS; four mini-games, each round replayed on the server; "
          "orders arrive in Telegram with one-tap status buttons; Georgian, Russian and English.",
    tags=["NEXT.JS", "PAYLOAD CMS", "POSTGRESQL", "TURBOREPO"], tags_m=["NEXT.JS", "PAYLOAD CMS", "POSTGRES"],
    visual=visual_zoy, glow=(.8, .55, .62, .75),
    detail=facts(["Storefront + admin in one Next.js app, on Payload CMS",
                  "4 mini-games — every round replayed on the server",
                  "Orders land in Telegram with one-tap status buttons",
                  "Georgian, Russian and English from day one"]))


ARTISSER = dict(
    no="04 / STUDIO WEBSITE", no_m="04 / STUDIO SITE", role="DESIGN · FRONTEND", role_short="DESIGN + BUILD",
    title="Artisser", domain="artisser.io", url="https://www.artisser.io/",
    tagline="Engineering-studio website built around a starling murmuration — interactive flock, engraved plates.",
    extra="The flock is simulated from scratch: every bird steers by its seven nearest neighbours. The engraved plates "
          "are printed on a single WebGL2 canvas. No animation library; light and dark themes.",
    tags=["NEXT.JS", "TYPESCRIPT", "WEBGL2", "TAILWIND"], tags_m=["NEXT.JS", "WEBGL2", "TAILWIND"],
    line_m=["FLOCK SIM · ENGRAVED PLATES · NO LIBRARIES"],
    visual=scenes.artisser_plate, flip=True, glow=(.2, .5, .62, .75),
    facts_m=["Each bird follows its 7 nearest neighbours", "Engraved plates on one WebGL2 canvas"],
    detail=facts(["Flock simulated from scratch — each bird follows 7",
                  "Engraved plates printed on one WebGL2 canvas",
                  "No animation library: Next.js, React, TypeScript",
                  "Light and dark · careers and contact forms"]))

FIXMOB = dict(
    no="05 / SERVICE WEBSITE", no_m="05 / SERVICE SITE", role="DESIGN · FRONTEND", role_short="DESIGN + BUILD",
    title="FixMob", domain="fixmob.ge", url="https://www.fixmob.ge/",
    tagline="Phone repair studio in Batumi — trilingual site with a scroll-driven phone-anatomy story.",
    extra="A 3D phone built in code comes apart layer by layer as you scroll, then snaps back repaired. "
          "Three.js, GSAP ScrollTrigger and Lenis, no framework; Georgian, English and Russian.",
    tags=["THREE.JS", "GSAP", "LENIS", "KA · EN · RU"], tags_m=["THREE.JS", "GSAP", "KA · EN · RU"],
    line_m=["3D PHONE · SCROLL-DRIVEN · NO FRAMEWORK"],
    visual=scenes.fixmob_sheet, glow=(.8, .5, .62, .75),
    facts_m=["Design to launch, for a shop since 2009", "Georgian, English and Russian"],
    detail=facts(["A 3D phone built in code — scroll takes it apart",
                  "Three.js, GSAP ScrollTrigger, Lenis — no framework",
                  "Georgian, English and Russian",
                  "Design to launch, for a shop repairing since 2009"]))

DENSI = dict(
    no="06 / DENTAL CLINIC", role="SITE + MANAGEMENT SYSTEM", role_short="SITE + SYSTEM",
    title="DENSI", domain="view live", url="https://dental-clinic-densi.vercel.app/",
    tagline="Dental clinic, end to end — cinematic 300-frame scroll hero, patient CRM and appointment booking.",
    extra="The hero scrubs three hundred frames of a turning molar as the page scrolls, on Lenis and GSAP ScrollTrigger. "
          "Appointment booking is built into the site, with a patient CRM for the clinic behind it.",
    tags=["REACT", "GSAP", "NEXT.JS", "SUPABASE"], tags_m=["REACT", "GSAP", "SUPABASE"],
    line_m=["300 FRAMES · BOOKING · PATIENT CRM"],
    visual=scenes.densi_sheet, flip=True, glow=(.2, .5, .62, .75),
    facts_m=["Lenis for the scroll, GSAP for the timing", "A patient CRM for the clinic behind it"],
    detail=facts(["Hero scrubs 300 frames of a turning molar on scroll",
                  "Lenis for the scroll, GSAP ScrollTrigger for the timing",
                  "Appointment booking built into the site",
                  "A patient CRM for the clinic behind it"]))

FITFACTORY = dict(
    no="07 / GYM PLATFORM", role="FRONTEND · WEB + MOBILE", role_short="WEB + MOBILE",
    title="Fit Factory", domain="view live", url="https://fitfactory-webgrandpas-projects.vercel.app/ka",
    tagline="Management platform for a sports complex: public site, member portal and staff workspaces, "
            "fronted by a custom WebGL shader hero.",
    extra="One web app holds the public site, the member portal and the admin, staff and reception workspaces; an Expo app "
          "serves members and trainers on phones and reception on tablets. Built against a typed contract, in Georgian and English.",
    tags=["NEXT.JS", "EXPO", "WEBGL · GLSL", "TURBOREPO"], tags_m=["NEXT.JS", "EXPO", "GLSL"],
    line_m=["WEB + MOBILE · KA / EN · TYPED CONTRACT"],
    visual=scenes.fitfactory_sheet, glow=(.8, .45, .62, .75),
    facts_m=["Expo app for members, trainers, front desk", "Built against a typed contract"],
    detail=facts(["One web app: site, member portal, admin, reception",
                  "Expo app for members, trainers and the front desk",
                  "Typed contract: Zod to OpenAPI, with a full mock API",
                  "Georgian and English · Vitest and Playwright"]))

FINCOTIME = dict(
    no="08 / WORKFORCE", role="WEB APP · BILINGUAL", role_short="BILINGUAL WEB APP",
    title="FincoTime", domain="view live", url="https://fincotime.vercel.app/",
    tagline="Bilingual workforce management — tasks and notifications with live translation.",
    extra="A task is written in one language and read in the other; notifications arrive already translated.",
    tags=["NEXT.JS", "SUPABASE", "GOOGLE TRANSLATE API"], tags_m=["NEXT.JS", "SUPABASE", "TRANSLATE API"],
    line_m=["TASKS · NOTIFICATIONS · LIVE TRANSLATION"],
    visual=scenes.fincotime_sheet, flip=True, glow=(.2, .5, .62, .75),
    facts_m=["Written in one language, read in the other", "Next.js on Supabase, Google Translate API"],
    detail=facts(["Tasks written in one language, read in the other",
                  "Notifications arrive already translated",
                  "Next.js on Supabase, Google Translate API between"]))

OVERTAP = dict(
    no="09 / MOBILE GAME", role="ANDROID · ON GOOGLE PLAY", role_short="ON GOOGLE PLAY",
    title="overtap", domain="google play",
    url="https://play.google.com/store/apps/details?id=com.giorgikhiladze.overtapme&hl=en",
    tagline="Multiplayer tap game — duels, party rounds and a bill-split mode where the losers pay.",
    extra="Ten-second rounds, the highest tap count wins. Five modes: duel, party, bill split, ranked 1v1 and a five-player "
          "battle royale, with a ranked ladder and a global top 100. English and Georgian.",
    tags=["REACT NATIVE", "EXPO", "FIREBASE"], tags_m=["REACT NATIVE", "EXPO", "FIREBASE"],
    line_m=["5 MODES · RANKED LADDER · 10-SECOND ROUNDS"],
    visual=scenes.overtap_sheet, glow=(.8, .5, .62, .75),
    facts_m=["The highest tap count wins the round", "4-letter room codes · English and Georgian"],
    detail=facts(["10-second rounds — the highest tap count wins",
                  "5 modes: duel, party, bill split, ranked, royale",
                  "Ranked ladder with a global top 100",
                  "Rooms by 4-letter code · English and Georgian"]))

# Every project gets the same full-width plate, in this order.
FEATURES = [("sportgen", SPORTGEN), ("kvali", KVALI), ("zoytoy", ZOYTOY), ("artisser", ARTISSER), ("fixmob", FIXMOB),
            ("densi", DENSI), ("fitfactory", FITFACTORY), ("fincotime", FINCOTIME), ("overtap", OVERTAP)]

ABOUT_BODY = "From GLSL shaders and scroll-driven scenes to Postgres schemas and multi-tenant SaaS architecture."
STATS = [("8", "", "apps in the SportGen ecosystem"),
         ("9", "", "AI coding agents read by Kvali, my open-source tracker"),
         ("6", "yrs", "operating critical systems at Batumi Oil Terminal"),
         ("10", "×", "explore tenfold for every concept taught")]
STATS_SHORT = ["apps in the SportGen ecosystem", "AI coding agents read by Kvali", "operating critical systems",
               "explored for every concept taught"]

BENCH = [
    dict(title="Booking SaaS", short="Multi-tenant booking engine + widget",
         body="Multi-tenant booking engine — standalone availability core, embeddable widget, "
              "DB-level double-booking prevention. Team of 3.",
         stack=["TypeScript", "PostgreSQL", "RLS"]),
    dict(title="lifeOS · Task Tracker", title_m="lifeOS", short="Life system + habit tracker, neobrutalist",
         body="Personal life system and habit tracker with flexible repeat intervals, "
              "styled in neobrutalism / neumorphism.",
         stack=["React Native", "Firebase"]),
    dict(title="OTP Gateway", short="SMS gateway on a spare Android phone",
         body="Self-hosted SMS gateway on a spare Android phone — OTP verification "
              "without paid SMS APIs.",
         stack=["Node.js", "Android"]),
]

HEADERS = [
    ("about", "01", "About", "THE SHORT VERSION"),
    ("work", "02", "Selected work", f"{len(FEATURES)} PROJECTS · 3 MORE IN PROGRESS"),
    ("how", "03", "How I work", "4 PRINCIPLES"),
    ("toolkit", "04", "Toolkit", "GROUPED BY LAYER"),
    ("path", "05", "Path", "OPERATOR · MENTOR · INSTRUCTOR"),
    ("signal", "06", "Signal", "A YEAR ON GITHUB"),
    ("contact", "07", "Contact", "SAY HELLO"),
]

# (title, body, body for phones)
HOW = [
    ("Design → code", "One pair of hands: I design the interface and build it, so nothing gets lost in handoff.",
     "I design the interface and build it — nothing lost in handoff."),
    ("Monorepo by default", "pnpm + Turborepo. SportGen alone spans an 8-app ecosystem in one workspace.",
     "pnpm + Turborepo. SportGen alone is 8 apps in one workspace."),
    ("AI-assisted engineering", "Codebases onboarded for Claude Code — CLAUDE.md router, conventions and architecture "
                                "docs — plus a nightly senior code-review bot sweeping every app.",
     "Codebases onboarded for Claude Code, plus a nightly code-review bot."),
    ("Docs before code", "Build briefs, architecture decisions and handoff documents come first. "
                         "Code follows the plan, not the other way round.",
     "Briefs and architecture decisions first. Code follows the plan."),
]

# (symbol, name) — a home-made periodic table, no logos
TOOLKIT = [
    ("INTERFACE", [("Ts", "TypeScript"), ("Js", "JavaScript"), ("Re", "React"), ("Nx", "Next.js"), ("Tw", "Tailwind CSS"),
                   ("Sa", "Sass"), ("Vi", "Vite")]),
    ("MOTION & GRAPHICS", [("Gs", "GSAP"), ("Fm", "Framer Motion"), ("Le", "Lenis"), ("Th", "Three.js"), ("Gl", "WebGL · GLSL"),
                           ("Rm", "Remotion"), ("Ae", "After Effects")]),
    ("DATA & BACKEND", [("No", "Node.js"), ("Pg", "PostgreSQL"), ("Sb", "Supabase"), ("Fb", "Firebase"), ("Pr", "Prisma"),
                        ("Pl", "Payload CMS")]),
    ("MOBILE & TOOLING", [("Rn", "React Native"), ("Pn", "pnpm"), ("Tr", "Turborepo"), ("Gi", "Git"), ("Ji", "Jira"),
                          ("Cc", "Claude Code")]),
]

PATH = [
    ("NOW", "Programming Instructor", "10X ACADEMY · TENIXI LLC", "Teaching JavaScript & React. For every concept taught, I explore tenfold."),
    ("NOW", "Frontend Developer", "SPORTGEN · ARCHITECTURE, DESIGN, FRONTEND", "Designing and building the eight apps of a multi-sport ecosystem."),
    ("EARLIER", "Mentor", "10X ACADEMY", "Same team, earlier role — mentoring to learn."),
    ("2020 — 2026", "Operator", "BATUMI OIL TERMINAL", "Complex systems where failure is not an option. That discipline came with me."),
]
PATH_ORG_SHORT = ["10X ACADEMY · TENIXI LLC", "SPORTGEN · DESIGN + FRONTEND", "10X ACADEMY", "BATUMI OIL TERMINAL"]
LANGS = [("Georgian", "native"), ("Russian", "C2"), ("English", "B2"), ("Turkish", "A2")]

BUTTONS = [("linkedin", "LinkedIn", "in/giorgi-khiladze"), ("instagram", "Instagram", "@goga.khilo"),
           ("email", "Email", "goga.khilo@gmail.com")]
LINKS = ["https://www.linkedin.com/in/giorgi-khiladze-55bab334a/", "https://instagram.com/goga.khilo", "mailto:goga.khilo@gmail.com"]
QUOTE = "I am mentoring to learn, and learning to lead."


def plates(theme):
    return {
        "hero": lambda: hero(theme),
        "about": lambda: about(theme),
        **{f"h-{h[0]}": (lambda h=h: header(theme, *h)) for h in HEADERS},
        **{f"card-{k}": (lambda k=k, d=d: feature(theme, k, d)) for k, d in FEATURES},
        "bench": lambda: bench(theme),
        "how": lambda: how(theme),
        "toolkit": lambda: toolkit(theme),
        "path": lambda: path_plate(theme),
        "signal": lambda: signal(theme),
        **{f"btn-{b[0]}": (lambda b=b, i=i: button(theme, *b, i)) for i, b in enumerate(BUTTONS)},
        "footer": lambda: footer(theme),
    }


# ─────────────────────────────── README ────────────────────────────────
def pic(name, alt, width="100%", href=None, indent="  "):
    """<picture> that swaps the dark and light plate with GitHub's theme."""
    img = (f'<picture><source media="(prefers-color-scheme: dark)" srcset="assets/{name}-dark.svg">'
           f'<img src="assets/{name}-light.svg" width="{width}" alt="{alt}"></picture>')
    return f'{indent}<a href="{esc(href)}">{img}</a>' if href else f"{indent}{img}"


def esc(s):
    return s.replace("&", "&amp;").replace('"', "&quot;").replace("<", "&lt;").replace(">", "&gt;")


def spoken(s):
    """A caps-set label the way a sentence would write it — for alt text and <desc>."""
    out = s.title()
    for was, now in (("Llc", "LLC"), ("Sportgen", "SportGen"), ("10X", "10x")):
        out = out.replace(was, now)
    return out


def readme():
    def section(key):
        h = next(h for h in HEADERS if h[0] == key)
        return pic(f"h-{key}", f"{h[1]} — {h[2]}", indent="")

    def feat(key, d):
        return f'<p>\n{pic(f"card-{key}", esc(d["title"] + " — " + d["tagline"] + " " + d.get("extra", "")).strip(), href=d["url"])}\n</p>'

    stats = stats_text()
    out = [
        "<!--\n  Every visual below lives in /assets and is generated by design/build.py\n"
        "  (dark + light variants — GitHub swaps them through <picture>), and so is this file.\n"
        "  Edit copy/projects in design/build.py → run `python3 design/build.py` → commit.\n"
        "  The plates are fluid: each one carries a desktop and a phone layout and picks by its own width.\n-->",
        f'<p align="center">\n{pic("hero", "Giorgi Khiladze — frontend developer &amp; designer · Batumi, Georgia")}\n</p>',
        section("about"),
        f'<p>\n{pic("about", esc(f"I design interfaces — and build everything behind them. {ABOUT_BODY} {stats}."))}\n</p>',
        section("work"),
        *[feat(k, d) for k, d in FEATURES],
        "<p>\n" + pic("bench", esc("In progress — " + " ".join(f'{b["title"]}: {b["body"]} ({", ".join(b["stack"])}).' for b in BENCH))) + "\n</p>",
        section("how"),
        "<p>\n" + pic("how", esc(" ".join(f"{a.replace('→', 'to')}: {b}" for a, b, _ in HOW))) + "\n</p>",
        section("toolkit"),
        "<p>\n" + pic("toolkit", esc(" ".join(f"{g.title()}: {', '.join(nm for _, nm in items)}." for g, items in TOOLKIT))) + "\n</p>",
        section("path"),
        "<p>\n" + pic("path", esc(" ".join(f"{spoken(p_)}: {r}, {spoken(o)}." for p_, r, o, _ in PATH)
                                  + " Languages: " + ", ".join(f"{a} {b}" for a, b in LANGS) + ".")) + "\n</p>",
        section("signal"),
        "<p>\n" + pic("signal", "Contribution calendar for the last twelve months") + "\n</p>",
        section("contact"),
        '<p align="center">\n' + "\n".join(pic(f"btn-{k}", lab, "32%", href) for (k, lab, _), href in zip(BUTTONS, LINKS)) + "\n</p>",
        "<p>\n" + pic("footer", esc(f"“{QUOTE}” — Giorgi Khiladze, Batumi")) + "\n</p>",
    ]
    return "\n\n".join(out) + "\n"


def build(only=None):
    os.makedirs(OUT_DIR, exist_ok=True)
    total = 0
    for theme in THEMES:
        for key, make in plates(theme).items():
            if only and not any(key == o or key.startswith(o + "-") for o in only):
                continue
            p = make()
            path = os.path.join(OUT_DIR, f"{p.name}-{theme}.svg")
            data = p.render()
            with open(path, "w", encoding="utf-8") as fh:
                fh.write(data)
            total += len(data.encode())
            print(f"  {p.name}-{theme}.svg  {len(data.encode()) / 1024:6.1f} KB")
    print(f"total {total / 1024:.0f} KB")
    if not only:
        keep = {f"{k}-{th}.svg" for th in THEMES for k in plates(th)}
        for f in sorted(os.listdir(OUT_DIR)):
            if f.endswith(".svg") and f not in keep:
                os.remove(os.path.join(OUT_DIR, f))
                print(f"  removed stale {f}")
        with open(os.path.join(HERE, "..", "README.md"), "w", encoding="utf-8") as fh:
            fh.write(readme())
        print("README.md written")


if __name__ == "__main__":
    build([a for a in sys.argv[1:] if not a.startswith("-")] or None)
