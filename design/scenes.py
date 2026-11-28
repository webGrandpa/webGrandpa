"""
webGrandpa · profile plates — scenes
====================================
The pictures: the Batumi seascape of the hero and footer, and one vignette per project.
Each takes an artboard `s` and a box, and draws for whatever size it is given.
"""
import math
import random

from kit import EASE, HOLD, OUT, SNAP, check, clip_rect, mix, n, n2, smooth, tw

# ─────────────────────────────── seascape ──────────────────────────────
SEA = {
    "dark": dict(sun0="#FFF0D2", sun1="#F3C98A", sun2="#DC9A55", glow="#E8B26B", rim="#FFE6B8",
                 wave="#C9A878", wave_hi="#FFE2A8", ship="#070706", lamp="#FF8A5B", star="#F3EDE3",
                 sky_k=1.0, blend="screen"),
    "light": dict(sun0="#F7C76E", sun1="#EFA548", sun2="#E08433", glow="#F1B45E", rim="#E08433",
                  wave="#8E6B38", wave_hi="#C2742A", ship="#2a241c", lamp="#D8482A", star="#8E6B38",
                  sky_k=1.25, blend="multiply"),
}


def seascape(s, *, horizon, sun_x, sun_r, bottom, x0=-220, x1=None, fade=(.30, .58), seed=11, count=17,
             glitter=34, ship=True, stars=True, rings=True, sink=0.0, drift=1.0, amp=1.0, star_box=None,
             star_k=1.0, ring_fade=None, clouds=True, gulls=True):
    """Golden hour over the Black Sea: a low sun, its glitter path, engraved swell, one tanker.

    horizon/bottom are y's, sun_x/sun_r place the disc on the horizon line; `fade` is where the
    swell fades in, as fractions of the artboard width (text lives to the left of it).

    Stars are drawn late (see Art.add): by then the artboard knows where its words are, and the
    sky keeps clear of them — no star ever lands on a letter and reads as punctuation.
    `ring_fade=(y0, y1)` lets the halo rings dissolve upwards (gone at y0, full at y1) where text
    sits above the sun.
    """
    t, k = s.t, SEA[s.theme]
    x1 = s.w + 220 if x1 is None else x1
    rnd = random.Random(seed)                   # the sea
    sky = random.Random(seed * 7919 + 13)       # the sky has its own dice: changing stars never reshuffles the swell
    depth = bottom - horizon
    cid_sky = clip_rect(s, x0, -200, x1 - x0, horizon + 200)
    cid_sea = clip_rect(s, x0, horizon, x1 - x0, depth + 60)

    # sky: bloom around the sun and a warm band lying on the horizon
    g1, g2, g3 = s.uid("sg"), s.uid("sg"), s.uid("sg")
    a = k["sky_k"]
    s.d(f'<radialGradient id="{g1}" gradientUnits="userSpaceOnUse" cx="{n(sun_x)}" cy="{n(horizon)}" r="{n(sun_r * 4.6)}">'
        f'<stop offset="0" stop-color="{k["glow"]}" stop-opacity="{.62 * a:.2f}"/>'
        f'<stop offset=".2" stop-color="{k["glow"]}" stop-opacity="{.5 * a:.2f}"/>'
        f'<stop offset=".3" stop-color="{k["glow"]}" stop-opacity="{.24 * a:.2f}"/>'
        f'<stop offset=".62" stop-color="{k["glow"]}" stop-opacity="{.07 * a:.2f}"/>'
        f'<stop offset="1" stop-color="{k["glow"]}" stop-opacity="0"/></radialGradient>'
        f'<radialGradient id="{g2}" gradientUnits="userSpaceOnUse" cx="0" cy="0" r="1" '
        f'gradientTransform="translate({n(sun_x)} {n(horizon)}) scale({n(sun_r * 6.2)} {n(sun_r * .62)})">'
        f'<stop offset="0" stop-color="{k["glow"]}" stop-opacity="{.55 * a:.2f}"/>'
        f'<stop offset=".5" stop-color="{k["glow"]}" stop-opacity="{.16 * a:.2f}"/>'
        f'<stop offset="1" stop-color="{k["glow"]}" stop-opacity="0"/></radialGradient>'
        f'<radialGradient id="{g3}" gradientUnits="userSpaceOnUse" cx="{n(sun_x)}" cy="{n(horizon + sun_r * (sink - .08))}" r="{n(sun_r * 1.06)}">'
        f'<stop offset="0" stop-color="{k["sun0"]}"/><stop offset=".55" stop-color="{k["sun1"]}"/>'
        f'<stop offset="1" stop-color="{k["sun2"]}"/></radialGradient>')
    s.add(f'<g clip-path="url(#{cid_sky})">'
          f'<rect x="{n(x0)}" y="{n(horizon - sun_r * 4.7)}" width="{n(x1 - x0)}" height="{n(sun_r * 4.7)}" fill="url(#{g1})"/>'
          f'<rect x="{n(x0)}" y="{n(horizon - sun_r)}" width="{n(x1 - x0)}" height="{n(sun_r)}" fill="url(#{g2})"/>')
    if stars and t["dark"]:
        sx_a, sx_b, sy_a, sy_b = star_box or (s.w * fade[0], s.w - 14, 22, horizon - 22)
        cands = [(sky.uniform(sx_a, sx_b), sky.uniform(sy_a, sy_b), sky.choice((.6, .6, .7, .8, 1.0, 1.2)),
                  sky.uniform(.18, .7), sky.uniform(2.6, 6), sky.uniform(0, 5))
                 for _ in range(round((sx_b - sx_a) * (sy_b - sy_a) * 4.2e-4 * star_k))]

        def draw_stars():
            out = []
            for i, (x, y, r, o, dur, beg) in enumerate(cands):
                dsun = math.hypot(x - sun_x, y - horizon)
                if dsun < sun_r * 1.9 or any(a - 16 < x < c + 16 and b - 5 < y < e + 5 for a, b, c, e in s.boxes):
                    continue
                # dimmer towards the sun, and towards the haze lying on the horizon
                op = o * min(1, (dsun / (sun_r * 4.2)) ** 1.5) * min(1, (horizon - y) / (sun_r * .9)) ** .8
                tw_ = (f'<animate attributeName="opacity" values="{op:.2f};{min(1, op * 2.4):.2f};{op:.2f}" dur="{dur:.1f}s" '
                       f'begin="-{beg:.1f}s" repeatCount="indefinite"/>') if i % 4 == 0 else ""
                out.append(f'<circle cx="{n(x)}" cy="{n(y)}" r="{r}" fill="{k["star"]}" opacity="{op:.2f}">{tw_}</circle>')
            return "".join(out)
        s.add(draw_stars)
    if rings:
        reach = sun_r * 2.28 + 4
        if ring_fade:
            rg_, rm_ = s.uid("rf"), s.uid("rm")
            box = f'x="{n(sun_x - reach)}" y="{n(ring_fade[0])}" width="{n(reach * 2)}" height="{n(horizon + 2 - ring_fade[0])}"'
            s.d(f'<linearGradient id="{rg_}" gradientUnits="userSpaceOnUse" x1="0" y1="{n(ring_fade[0])}" x2="0" y2="{n(ring_fade[1])}">'
                f'<stop offset="0" stop-color="#fff" stop-opacity="0"/><stop offset="1" stop-color="#fff"/></linearGradient>'
                f'<mask id="{rm_}" maskUnits="userSpaceOnUse" {box}><rect {box} fill="url(#{rg_})"/></mask>')
            s.add(f'<g mask="url(#{rm_})">')
        for dr, op, dash, dur in ((sun_r * .30, .34, "1 6", 180), (sun_r * .72, .22, "1 9", -260), (sun_r * 1.28, .13, "1 12", 340)):
            r, hub = sun_r + dr, f"{n(sun_x)} {n(horizon)}"
            s.add(f'<circle cx="{n(sun_x)}" cy="{n(horizon)}" r="{n(r)}" fill="none" stroke="{k["rim"]}" stroke-opacity="{op}" '
                  f'stroke-dasharray="{dash}" stroke-linecap="round">'
                  f'<animateTransform attributeName="transform" type="rotate" from="0 {hub}" to="{360 if dur > 0 else -360} {hub}" '
                  f'dur="{abs(dur)}s" repeatCount="indefinite"/></circle>')
        if ring_fade:
            s.add("</g>")
    # the sun itself; `sink` lowers it behind the horizon (0 = half risen, 1 = gone)
    sy = horizon + sun_r * sink
    s.add(f'<circle cx="{n(sun_x)}" cy="{n(sy)}" r="{n(sun_r)}" fill="url(#{g3})">'
          f'<animate attributeName="r" values="{n(sun_r)};{n(sun_r * 1.012)};{n(sun_r)}" dur="7s" repeatCount="indefinite" '
          f'calcMode="spline" keyTimes="0;.5;1" keySplines="{EASE};{EASE}"/></circle>')
    if clouds:
        # stratus bars lying across the low sun
        cg = s.uid("cl")
        sky = t["bg"]
        s.d(f'<linearGradient id="{cg}" x1="0" x2="1"><stop offset="0" stop-color="{sky}" stop-opacity="0"/>'
            f'<stop offset=".22" stop-color="{sky}" stop-opacity=".9"/><stop offset=".78" stop-color="{sky}" stop-opacity=".9"/>'
            f'<stop offset="1" stop-color="{sky}" stop-opacity="0"/></linearGradient>')
        for (dy, w, h, dx, dur) in ((.30, 3.3, .050, -.5, 70), (.56, 2.5, .034, .7, 54), (.15, 1.9, .024, .1, 86)):
            if sink > .4 and dy > .3:
                continue
            cx, cy = sun_x + sun_r * dx, horizon - sun_r * dy
            W, Hh = sun_r * w, max(2.2, sun_r * h)
            s.add(f'<g><animateTransform attributeName="transform" type="translate" values="0 0;{n(sun_r * .22)} 0;0 0" keyTimes="0;.5;1" '
                  f'calcMode="spline" keySplines="{EASE};{EASE}" dur="{dur}s" repeatCount="indefinite"/>'
                  f'<path d="M{n(cx - W / 2)} {n(cy)}Q{n(cx)} {n(cy - Hh)} {n(cx + W / 2)} {n(cy)}Q{n(cx)} {n(cy + Hh)} {n(cx - W / 2)} {n(cy)}Z" fill="url(#{cg})"/>'
                  f'<path d="M{n(cx - W * .34)} {n(cy - Hh * .42)}Q{n(cx)} {n(cy - Hh * .92)} {n(cx + W * .34)} {n(cy - Hh * .42)}" fill="none" '
                  f'stroke="{k["rim"]}" stroke-opacity=".5" stroke-width=".8" stroke-linecap="round"/></g>')
    if gulls:
        gp = "M-5 0Q-2.6 -3.2 0 0Q2.6 -3.2 5 0"
        for i, (dx, dy, sc_, dur) in enumerate(((-1.75, 1.42, 1.0, 46), (-1.5, 1.6, .7, 52), (-1.98, 1.66, .62, 58))):
            gx, gy = sun_x + sun_r * dx, horizon - sun_r * dy
            s.add(f'<g opacity=".8"><animateTransform attributeName="transform" type="translate" values="0 0;{n(sun_r * .5)} {n(-sun_r * .12)};0 0" '
                  f'keyTimes="0;.5;1" calcMode="spline" keySplines="{EASE};{EASE}" dur="{dur}s" repeatCount="indefinite"/>'
                  f'<path d="{gp}" transform="translate({n(gx)} {n(gy)}) scale({sc_})" fill="none" stroke="{t["ink2"]}" stroke-width="{1.1 / sc_:.2f}" '
                  f'stroke-linecap="round"><animate attributeName="d" values="{gp};M-5 -1.2Q-2.6 -.6 0 0Q2.6 -.6 5 -1.2;{gp}" dur="{1.1 + i * .23:.2f}s" '
                  f'repeatCount="indefinite"/></path></g>')
    if ship:
        # a tanker working along the horizon, right to left, straight across the sun
        L = max(30, sun_r * .62)
        u = L / 54
        sx0, sx1 = sun_x + sun_r * 1.55, sun_x - sun_r * 1.75
        hull = ("M0 0L2 -4.2H36V-9.6H38.5V-13H41.5V-9.6H47V-4.2H52.5L54 0Z"
                "M8 -4.2V-7.4H9V-4.2ZM16 -4.2V-6.4H17V-4.2ZM24 -4.2V-6.4H25V-4.2Z")
        s.add(f'<g opacity="0"><animateTransform attributeName="transform" type="translate" from="{n(sx0)} {n(horizon)}" '
              f'to="{n(sx1)} {n(horizon)}" dur="84s" repeatCount="indefinite"/>'
              f'<animate attributeName="opacity" values="0;1;1;0" keyTimes="0;.06;.92;1" dur="84s" repeatCount="indefinite"/>'
              f'<g transform="scale({n2(u)})"><path d="{hull}" fill="{k["ship"]}"/>'
              f'<circle cx="40" cy="-14.6" r="1.1" fill="{k["lamp"]}"><animate attributeName="opacity" values="1;1;.15;1" '
              f'keyTimes="0;.6;.8;1" dur="2.4s" repeatCount="indefinite"/></circle></g></g>')
    s.add("</g>")

    # horizon: one hairline, hot where the sun touches it
    hg = s.uid("hz")
    f0, f1 = fade
    s.d(f'<linearGradient id="{hg}" gradientUnits="userSpaceOnUse" x1="{n(x0)}" y1="0" x2="{n(x1)}" y2="0">'
        + "".join(f'<stop offset="{(x - x0) / (x1 - x0):.3f}" stop-color="{c}" stop-opacity="{o}"/>' for x, c, o in (
            (0, t["line2"], 1), (max(1, sun_x - sun_r * 3.4), t["line2"], 1), (sun_x - sun_r * 1.3, k["wave"], .9),
            (sun_x, k["wave_hi"], 1), (sun_x + sun_r * 1.3, k["wave"], .9), (min(x1 - 1, sun_x + sun_r * 3.4), t["line2"], 1),
            (x1, t["line2"], 1))) + "</linearGradient>")
    s.add(f'<rect x="{n(x0)}" y="{n(horizon - .5)}" width="{n(x1 - x0)}" height="1" fill="url(#{hg})"/>')

    # sea
    mg, mk, vg, vk = s.uid("mg"), s.uid("mk"), s.uid("vg"), s.uid("vk")
    s.d(f'<linearGradient id="{mg}" gradientUnits="userSpaceOnUse" x1="0" y1="0" x2="{s.w}" y2="0">'
        f'<stop offset="{f0}" stop-color="#fff" stop-opacity="0"/><stop offset="{f1}" stop-color="#fff" stop-opacity="1"/></linearGradient>'
        f'<mask id="{mk}" maskUnits="userSpaceOnUse" x="{n(x0)}" y="{n(horizon - 20)}" width="{n(x1 - x0)}" height="{n(depth + 80)}">'
        f'<rect x="{n(x0)}" y="{n(horizon - 20)}" width="{n(x1 - x0)}" height="{n(depth + 80)}" fill="url(#{mg})"/></mask>'
        f'<linearGradient id="{vg}" gradientUnits="userSpaceOnUse" x1="0" y1="{n(horizon)}" x2="0" y2="{n(bottom)}">'
        f'<stop offset="0" stop-color="#fff" stop-opacity="1"/><stop offset=".72" stop-color="#fff" stop-opacity="1"/>'
        f'<stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>'
        f'<mask id="{vk}" maskUnits="userSpaceOnUse" x="{n(x0)}" y="{n(horizon - 20)}" width="{n(x1 - x0)}" height="{n(depth + 80)}">'
        f'<rect x="{n(x0)}" y="{n(horizon - 20)}" width="{n(x1 - x0)}" height="{n(depth + 80)}" fill="url(#{vg})"/></mask>')
    # the glitter path's glow
    rg = s.uid("rg")
    s.d(f'<radialGradient id="{rg}" gradientUnits="userSpaceOnUse" cx="0" cy="0" r="1" '
        f'gradientTransform="translate({n(sun_x)} {n(horizon)}) scale({n(sun_r * 1.5)} {n(depth * 1.05)})">'
        f'<stop offset="0" stop-color="{k["glow"]}" stop-opacity="{.42 * a:.2f}"/>'
        f'<stop offset=".5" stop-color="{k["glow"]}" stop-opacity="{.13 * a:.2f}"/>'
        f'<stop offset="1" stop-color="{k["glow"]}" stop-opacity="0"/></radialGradient>')
    s.add(f'<g clip-path="url(#{cid_sea})"><g mask="url(#{vk})">')
    s.add(f'<rect x="{n(sun_x - sun_r * 1.6)}" y="{n(horizon)}" width="{n(sun_r * 3.2)}" height="{n(depth)}" fill="url(#{rg})"/>')
    s.add(f'<g mask="url(#{mk})">')
    ph = [rnd.uniform(0, math.tau) for _ in range(3)]
    for i in range(count):
        f = i / (count - 1)
        y = horizon + 5 + (depth - 5) * f ** 1.75
        A = (.5 + 6.8 * f ** 1.25) * amp
        P = 300 + 300 * f                                   # wavelength grows towards the viewer
        pts, x = [], x0
        while x <= x1 + P + .1:
            u = math.tau * x / P
            pts.append((x, y + A * (math.sin(u + ph[0] + f * 2.3) + .42 * math.sin(2 * u + ph[1] + f * 4.1)
                                    + .18 * math.sin(3 * u + ph[2] - f * 2.9))))
            x += P / 10
        op = .22 + .58 * f ** 1.2
        dur = (58 - 30 * f) / drift
        s.add(f'<path d="{smooth(pts)}" stroke="{k["wave"]}" stroke-opacity="{op:.2f}" stroke-width="{.8 + .5 * f:.2f}" fill="none">'
              f'<animateTransform attributeName="transform" type="translate" from="0 0" to="{n(-P)} 0" dur="{dur:.1f}s" '
              f'repeatCount="indefinite"/></path>')
    s.add("</g>")
    # glitter: short strokes of light laid along the path to the sun
    out = []
    for i in range(glitter):
        f = (i + rnd.random()) / glitter
        y = horizon + 4 + (depth - 8) * f ** 1.55
        spread = sun_r * (.34 + 1.0 * f ** .8)
        x = sun_x + rnd.gauss(0, .42) * spread
        Lg = 5 + 30 * f * rnd.uniform(.55, 1.15)
        w = .9 + 1.5 * f
        o1 = rnd.uniform(.55, 1)
        out.append(f'<path d="M{n(x - Lg / 2)} {n(y)}h{n(Lg)}" stroke="{k["wave_hi"]}" stroke-width="{w:.1f}" stroke-linecap="round" opacity=".1">'
                   f'<animate attributeName="opacity" values=".08;{o1:.2f};.08" dur="{rnd.uniform(1.5, 3.6):.1f}s" '
                   f'begin="-{rnd.uniform(0, 3.6):.1f}s" repeatCount="indefinite"/></path>')
    s.add("".join(out))
    s.add("</g></g>")


# ─────────────────────────── small machinery ───────────────────────────
def states(vals, slot, move=.5):
    """Hold each value for `slot` seconds, glide to the next, loop. → SMIL attributes string."""
    S = len(vals)
    T = slot * S
    v, kt, ks = [], [], []
    for i, val in enumerate(vals):
        v += [val, val]
        kt += [i * slot / T, (i * slot + slot - move) / T]
        ks += [HOLD, SNAP]
    v.append(vals[0])
    kt.append(1)
    return (f'values="{";".join(str(x) for x in v)}" keyTimes="{";".join(f"{k:.4f}" for k in kt)}" calcMode="spline" '
            f'keySplines="{";".join(ks)}" dur="{T:.2f}s" repeatCount="indefinite"')


def only(i, S, slot):
    """Opacity animation that shows something only during state i of S."""
    T = slot * S
    if i == 0:
        v, kt = ["1", "0", "0"], [0, 1 / S, 1]
    elif i == S - 1:
        v, kt = ["0", "1", "1"], [0, i / S, 1]
    else:
        v, kt = ["0", "1", "0", "0"], [0, i / S, (i + 1) / S, 1]
    return (f'<animate attributeName="opacity" values="{";".join(v)}" keyTimes="{";".join(f"{k:.4f}" for k in kt)}" '
            f'calcMode="discrete" dur="{T:.2f}s" repeatCount="indefinite"/>')


def spinner(x, y, r, color, sw=1.6, dur=1.2):
    c = math.tau * r
    return (f'<circle cx="{n(x)}" cy="{n(y)}" r="{r}" fill="none" stroke="{color}" stroke-opacity=".28" stroke-width="{sw}"/>'
            f'<circle cx="{n(x)}" cy="{n(y)}" r="{r}" fill="none" stroke="{color}" stroke-width="{sw}" stroke-linecap="round" '
            f'stroke-dasharray="{n2(c * .3)} {n2(c)}"><animateTransform attributeName="transform" type="rotate" '
            f'from="0 {n(x)} {n(y)}" to="360 {n(x)} {n(y)}" dur="{dur}s" repeatCount="indefinite"/></circle>')


def bell(x, y, sz, color):
    u = sz / 12
    return (f'<g transform="translate({n(x)} {n(y)}) scale({n2(u)})"><path d="M6 1.2a3.6 3.6 0 0 0-3.6 3.6c0 3-1.3 3.9-1.3 3.9h9.8s-1.3-.9-1.3-3.9A3.6 3.6 0 0 0 6 1.2z" '
            f'fill="none" stroke="{color}" stroke-width="1.3" stroke-linejoin="round"/><path d="M4.9 10.6a1.2 1.2 0 0 0 2.2 0" fill="none" '
            f'stroke="{color}" stroke-width="1.3" stroke-linecap="round"/></g>')


# ──────────────────────────── Kvali · agents ───────────────────────────
def kv_colors(t):
    """Kvali's Agents view, redrawn in the page's own palette: state is carried by brightness
    and by its icon (spinner, bell, check), never by hue — so the panel belongs to the page."""
    return dict(bg=t["bg2"], card=t["bg3"], line=t["line"], text=t["ink"], mute=t["ink3"], track=t["line2"],
                agent=t["gold"], work=t["gold"], warn=t["hi"], quiet=t["ink2"])


KV_PLAN = [("Writing webhook tests", "3/7", "~20m left"), ("Receipt email", "4/7", "~14m left"),
           ("Run the full suite", "5/7", "~9m left"), ("Open the PR", "6/7", "~3m left")]


def kv_chip(s, x, cy, label, color, k, icon=None, h=17, size=9.5):
    """Small status chip in Kvali's own style. Returns width."""
    pad = 7
    iw = 13 if icon else 0
    w = tw(label, "sansM", size) + pad * 2 + iw
    s.add(f'<rect x="{n(x)}" y="{n(cy - h / 2)}" width="{n(w)}" height="{h}" rx="{h / 2}" fill="{color}" fill-opacity=".14" '
          f'stroke="{color}" stroke-opacity=".45"/>')
    if icon == "spin":
        s.add(spinner(x + pad + 4, cy, 3.6, color, 1.4))
    elif icon == "bell":
        s.add(bell(x + pad - .5, cy - 5, 10, color))
    elif icon == "check":
        s.add(check(x + pad, cy, 7.5, color, 1.5))
    s.add(s.text(x + pad + iw, cy + size * .36, label, "sansM", size, color))
    return w


def kvali_panel(s, x, y, w, h, compact=False):
    """Kvali's Agents view, walking one plan to its end: the bar, the step, the time left."""
    k = kv_colors(s.t)
    cid = clip_rect(s, x, y, w, h, 14)
    s.add(f'<rect x="{n(x + .5)}" y="{n(y + .5)}" width="{n(w - 1)}" height="{n(h - 1)}" rx="14" fill="{k["bg"]}" stroke="{k["line"]}"/>')
    s.add(f'<g clip-path="url(#{cid})">')
    px = x + 16
    yy = y
    if not compact:
        # header + summary
        s.add(s.text(px, yy + 25, "KVALI: AGENTS", "monoM", 9.5, k["mute"], ls=1.5))
        s.add(f'<rect x="{n(x + w - 16 - 54)}" y="{n(yy + 20)}" width="54" height="3" rx="1.5" fill="{k["track"]}"/>'
              f'<rect x="{n(x + w - 16 - 54)}" y="{n(yy + 20)}" width="22" height="3" rx="1.5" fill="{k["work"]}"/>')
        cx_ = px
        s.add(bell(cx_, yy + 41, 11, k["warn"]))
        s.add(s.text(cx_ + 15, yy + 50.5, "1 needs you", "sansB", 11, k["warn"]))
        cx_ += 15 + tw("1 needs you", "sansB", 11) + 14
        s.add(spinner(cx_ + 5, yy + 46.5, 4.2, k["work"], 1.5))
        s.add(s.text(cx_ + 15, yy + 50.5, "4 working", "sansM", 11, k["work"]))
        cx_ += 15 + tw("4 working", "sansM", 11) + 14
        s.add(check(cx_, yy + 47, 9, k["quiet"], 1.6))
        s.add(s.text(cx_ + 13, yy + 50.5, "1 done", "sansM", 11, k["quiet"]))
        # plan limits
        ly = yy + 64
        s.add(f'<rect x="{n(px)}" y="{n(ly)}" width="{n(w - 32)}" height="46" rx="8" fill="{k["card"]}"/>')
        s.add(f'<circle cx="{n(px + 13)}" cy="{n(ly + 16)}" r="3" fill="{k["agent"]}"/>')
        s.add(s.text(px + 22, ly + 19.5, "Claude Code · 5h", "sansM", 11, k["text"]))
        bx, bw = x + w - 16 - 12 - 36 - 96, 96
        s.add(f'<rect x="{n(bx)}" y="{n(ly + 13.5)}" width="{bw}" height="5" rx="2.5" fill="{k["track"]}"/>'
              f'<rect x="{n(bx)}" y="{n(ly + 13.5)}" width="{n(bw * .72)}" height="5" rx="2.5" fill="{k["warn"]}"/>')
        s.add(s.text(x + w - 16 - 12, ly + 19.5, "72%", "sansM", 11, k["text"], anchor="end"))
        s.add(s.rich(px + 22, ly + 35.5, [("Runs out in ~40m", k["warn"], "sansM"), ("  ·  resets in 1h 50m", k["mute"])], "sans", 10))
        # project group
        gy = yy + 130
        s.add(f'<path d="M{n(px + 2)} {n(gy - 6)}l4 4l4 -4" fill="none" stroke="{k["mute"]}" stroke-width="1.4" stroke-linecap="round" stroke-linejoin="round"/>')
        s.add(s.text(px + 17, gy, "storefront", "sansB", 12, k["text"]))
        gx = px + 17 + tw("storefront", "sansB", 12) + 8
        for lab, col in (("this workspace", k["mute"]), ("2 active", k["work"])):
            gx += kv_chip(s, gx, gy - 4, lab, col, k) + 5
        s.add(s.text(px + 17, gy + 16, "2 sessions · 4.65M tokens today", "sans", 10, k["mute"]))
        cy0 = yy + 158
    else:
        cy0 = yy + 12
    # ── the working agent
    ch = 126
    cw = w - 32
    s.add(f'<rect x="{n(px)}" y="{n(cy0)}" width="{n(cw)}" height="{ch}" rx="8" fill="{k["card"]}"/>'
          f'<rect x="{n(px)}" y="{n(cy0)}" width="2.5" height="{ch}" rx="1.2" fill="{k["work"]}"/>')
    s.add(f'<circle cx="{n(px + 15)}" cy="{n(cy0 + 17)}" r="3" fill="{k["agent"]}"/>')
    s.add(s.text(px + 24, cy0 + 20.5, "Claude Code", "sansM", 11, k["mute"]))
    kv_chip(s, px + 24 + tw("Claude Code", "sansM", 11) + 8, cy0 + 17, "Working", k["work"], k, icon="spin")
    s.add(s.text(px + cw - 12, cy0 + 20.5, "just now", "sans", 10, k["mute"], anchor="end"))
    s.add(s.text(px + 14, cy0 + 42, "Stripe checkout with webhooks", "sansB", 12.5, k["text"]))
    # the bar: seven steps, three done, walking to the end
    S, slot = len(KV_PLAN) + 1, 3.2
    lab_w = 108 if not compact else 100
    bx, by, bw = px + 14, cy0 + 53, cw - 28 - lab_w
    done = [bw * (3 + i) / 7 for i in range(S)]
    nxt = [min(bw, bw * (4 + i) / 7) for i in range(S)]
    bc = s.uid("bc")
    s.d(f'<clipPath id="{bc}"><rect x="{n(bx)}" y="{n(by)}" width="{n(bw)}" height="6" rx="3"/></clipPath>')
    s.add(f'<g clip-path="url(#{bc})"><rect x="{n(bx)}" y="{n(by)}" width="{n(bw)}" height="6" fill="{k["track"]}"/>'
          f'<rect x="{n(bx)}" y="{n(by)}" width="{n(nxt[0])}" height="6" fill="{k["work"]}" fill-opacity=".38">'
          f'<animate attributeName="width" {states([n(v) for v in nxt], slot, .6)}/></rect>'
          f'<rect x="{n(bx)}" y="{n(by)}" width="{n(done[0])}" height="6" rx="3" fill="{k["work"]}">'
          f'<animate attributeName="width" {states([n(v) for v in done], slot, .6)}/></rect>'
          f'<rect x="{n(bx - 40)}" y="{n(by)}" width="34" height="6" fill="{k["warn"]}" opacity=".0">'
          f'<animate attributeName="x" values="{n(bx - 40)};{n(bx + bw)}" dur="1.9s" repeatCount="indefinite"/>'
          f'<animate attributeName="opacity" values="0;.34;0" dur="1.9s" repeatCount="indefinite"/></rect></g>')
    for i in range(1, 7):
        s.add(f'<rect x="{n(bx + bw * i / 7 - .6)}" y="{n(by)}" width="1.2" height="6" fill="{k["card"]}"/>')
    lx = px + cw - 12
    sy = cy0 + 70
    s.add(f'<rect x="{n(px + 15)}" y="{n(sy)}" width="1.5" height="46" fill="{k["line"]}"/>')
    for i in range(S):
        if i < len(KV_PLAN):
            step, frac, left = KV_PLAN[i]
            lab = [(frac, k["text"], "sansB"), (f" · {left}", k["mute"])]
        else:
            step, lab = "All seven steps done", [("7/7", k["warn"], "sansB"), (" · done", k["warn"])]
        s.add(f'<g opacity="{1 if i == 0 else 0}">{only(i, S, slot)}'
              + s.rich(lx, by + 6.5, lab, "sans", 11, anchor="end")
              + s.text(px + 26, sy + 11, step, "sansM", 11.5, k["text"]) + "</g>")
    # the step's own clock
    s.add(f'<rect x="{n(px + 26)}" y="{n(sy + 19.5)}" width="64" height="4" rx="2" fill="{k["track"]}"/>'
          f'<rect x="{n(px + 26)}" y="{n(sy + 19.5)}" width="0" height="4" rx="2" fill="{k["work"]}">'
          f'<animate attributeName="width" values="6;60" dur="{slot}s" repeatCount="indefinite"/></rect>')
    s.add(s.text(px + 98, sy + 25, "4m 12s of ~6m 00s", "sans", 10, k["mute"]))
    s.add(f'<circle cx="{n(px + 29.5)}" cy="{n(sy + 38.5)}" r="3" fill="{k["work"]}"><animate attributeName="opacity" values="1;.35;1" dur="1.8s" repeatCount="indefinite"/></circle>')
    s.add(s.text(px + 38, sy + 42, "Active · last action just now", "sans", 10, k["quiet"]))
    if not compact:
        # ── the one waiting for you
        c2 = cy0 + ch + 8
        s.add(f'<rect x="{n(px)}" y="{n(c2)}" width="{n(cw)}" height="96" rx="8" fill="{k["card"]}"/>'
              f'<rect x="{n(px)}" y="{n(c2)}" width="2.5" height="96" rx="1.2" fill="{k["warn"]}"/>')
        s.add(f'<circle cx="{n(px + 15)}" cy="{n(c2 + 17)}" r="3" fill="none" stroke="{k["agent"]}" stroke-width="1.4"/>')
        s.add(s.text(px + 24, c2 + 20.5, "Copilot", "sansM", 11, k["mute"]))
        kv_chip(s, px + 24 + tw("Copilot", "sansM", 11) + 8, c2 + 17, "Needs you", k["warn"], k, icon="bell")
        s.add(s.text(px + cw - 12, c2 + 20.5, "29s ago", "sans", 10, k["mute"], anchor="end"))
        s.add(s.text(px + 14, c2 + 42, "Upgrade the HTTP client to v5", "sansB", 12.5, k["text"]))
        s.add(s.text(px + 14, c2 + 59, "Needs approval: run npm test", "sansM", 11, k["warn"]))
        fg = s.uid("kf")
        s.d(f'<linearGradient id="{fg}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{k["bg"]}" stop-opacity="0"/>'
            f'<stop offset="1" stop-color="{k["bg"]}"/></linearGradient>')
        s.add(f'<rect x="{n(x)}" y="{n(y + h - 44)}" width="{n(w)}" height="44" fill="url(#{fg})"/>')
    s.add("</g>")


# ─────────────────────────── SportGen · radar ──────────────────────────
def sg_colors(t):
    """The scouting sheet in the page's palette: the radar and its numbers in gold, the points a shade brighter."""
    return dict(main=t["gold"], dot=t["hi"])


SG_DIMS = ["TECHNICAL", "TACTICAL", "PHYSICAL", "PSYCHOLOGICAL", "SOCIAL"]
SG_SHORT = ["TEC", "TAC", "PHY", "PSY", "SOC"]
SG_PROFILES = [  # five dimension levels each — illustrative players, not real ones
    ("P-01", "U-15", (.86, .74, .52, .66, .58)),
    ("P-02", "U-17", (.60, .64, .90, .56, .70)),
    ("P-03", "U-19", (.70, .84, .66, .88, .80)),
]


def sportgen_radar(s, cx, cy, R, compact=False, legend=None):
    """The 30-criteria evaluation as a radar: five dimensions of six, morphing between three players."""
    t, k = s.t, sg_colors(s.t)
    N = 30
    ang = [-math.pi / 2 + math.tau * (i + .5) / N for i in range(N)]
    for r in (.25, .5, .75, 1):
        s.add(f'<circle cx="{n(cx)}" cy="{n(cy)}" r="{n(R * r)}" fill="none" stroke="{t["line2"] if r == 1 else t["line"]}"/>')
    s.add('<path d="' + "".join(f"M{n(cx + R * .1 * math.cos(a))} {n(cy + R * .1 * math.sin(a))}L{n(cx + R * math.cos(a))} {n(cy + R * math.sin(a))}"
                                for a in ang) + f'" stroke="{t["line"]}"/>')
    # dimension brackets and names
    for d in range(5):
        a0 = -math.pi / 2 + math.tau * (d * 6 + .32) / N
        a1 = -math.pi / 2 + math.tau * (d * 6 + 5.68) / N
        r = R + (7 if not compact else 5)
        x0, y0, x1, y1 = cx + r * math.cos(a0), cy + r * math.sin(a0), cx + r * math.cos(a1), cy + r * math.sin(a1)
        s.add(f'<path d="M{n(x0)} {n(y0)}A{n(r)} {n(r)} 0 0 1 {n(x1)} {n(y1)}" fill="none" stroke="{k["main"]}" stroke-opacity=".7" '
              f'stroke-width="1.5" stroke-linecap="round"><animate attributeName="stroke-opacity" values=".35;1;.35;.35" '
              f'keyTimes="0;.08;.3;1" dur="7.5s" begin="{d * 1.5:.1f}s" repeatCount="indefinite"/></path>')
        am = -math.pi / 2 + math.tau * (d * 6 + 3) / N
        rl = R + (21 if not compact else 15)
        lx, ly = cx + rl * math.cos(am), cy + rl * math.sin(am)
        anchor = "middle" if abs(math.cos(am)) < .35 else ("start" if math.cos(am) > 0 else "end")
        lab = SG_SHORT[d] if compact else SG_DIMS[d]
        s.add(s.text(lx, ly + 3.4, lab, "monoM", 8.5 if compact else 9, "ink3", anchor=anchor, ls=1.3))
    # three players
    rnd = random.Random(5)
    profs = []
    for _, _, dims in SG_PROFILES:
        profs.append([min(.97, max(.3, dims[i // 6] + rnd.uniform(-.1, .1))) for i in range(N)])
    slot = 4.0

    def poly(v):
        return " ".join(f"{n(cx + R * v[i] * math.cos(a))},{n(cy + R * v[i] * math.sin(a))}" for i, a in enumerate(ang))

    P = [poly(v) for v in profs]
    fg = s.uid("rf")
    s.d(f'<radialGradient id="{fg}" gradientUnits="userSpaceOnUse" cx="{n(cx)}" cy="{n(cy)}" r="{n(R)}">'
        f'<stop offset="0" stop-color="{k["main"]}" stop-opacity=".06"/><stop offset="1" stop-color="{k["main"]}" stop-opacity=".34"/></radialGradient>')
    s.add(f'<polygon points="{P[0]}" fill="url(#{fg})" stroke="{k["main"]}" stroke-width="1.6" stroke-linejoin="round">'
          f'<animate attributeName="points" {states(P, slot, .9)}/></polygon>')
    for i, a in enumerate(ang):
        xs = [n(cx + R * v[i] * math.cos(a)) for v in profs]
        ys = [n(cy + R * v[i] * math.sin(a)) for v in profs]
        s.add(f'<circle cx="{xs[0]}" cy="{ys[0]}" r="{1.6 if compact else 2}" fill="{k["dot"]}">'
              f'<animate attributeName="cx" {states(xs, slot, .9)}/><animate attributeName="cy" {states(ys, slot, .9)}/></circle>')
    s.add(f'<circle cx="{n(cx)}" cy="{n(cy)}" r="2.2" fill="{t["bg"]}" stroke="{k["main"]}"/>')
    if legend:
        lx, ly, gap = legend
        for i, (pid, cohort, dims) in enumerate(SG_PROFILES):
            score = round(sum(profs[i]) / N * 100)
            x = lx + i * gap
            s.add(f'<g opacity="{1 if i == 0 else .32}"><animate attributeName="opacity" '
                  f'{states([1 if j == i else .32 for j in range(3)], slot, .9)}/>'
                  f'<rect x="{n(x)}" y="{n(ly - 7.5)}" width="7" height="7" rx="1.5" fill="{k["main"]}"/>'
                  + s.rich(x + 12, ly, [(pid, t["ink"], "monoM"), (f" {cohort} ", t["ink3"]), (str(score), k["main"], "monoB")], "mono", 10.5, ls=.6)
                  + "</g>")


def sportgen_panel(s, x, y, w, h):
    """A scouting sheet: the radar, the composite it adds up to, ability now and potential, the cohort it is weighted for."""
    t, k = s.t, sg_colors(s.t)
    cid = clip_rect(s, x, y, w, h, 14)
    s.add(f'<rect x="{n(x + .5)}" y="{n(y + .5)}" width="{n(w - 1)}" height="{n(h - 1)}" rx="14" fill="{t["bg2"]}" stroke="{t["line"]}"/>')
    s.add(f'<g clip-path="url(#{cid})">')
    slot, S = 4.0, len(SG_PROFILES)
    # header
    s.add(s.text(x + 16, y + 26, "PLAYER EVALUATION", "monoM", 9.5, "ink3", ls=1.5))
    s.add(f'<path d="M{n(x + 16)} {n(y + 38.5)}H{n(x + w - 16)}" stroke="{t["line"]}"/>')
    rcx, rcy, R = x + 118, y + 150, 80
    sportgen_radar(s, rcx, rcy, R, compact=True)
    rnd = random.Random(5)
    profs = [[min(.97, max(.3, dims[i // 6] + rnd.uniform(-.1, .1))) for i in range(30)] for _, _, dims in SG_PROFILES]
    comp = [round(sum(p) / 30 * 100) for p in profs]
    extra = [(13, 82), (9, 74), (6, 91)]            # potential above current, confidence — illustrative
    cx0 = x + 236
    for i, (pid, cohort, dims) in enumerate(SG_PROFILES):
        g = [f'<g opacity="{1 if i == 0 else 0}">{only(i, S, slot)}']
        g.append(s.rich(x + w - 16, y + 26, [(pid, t["ink"], "monoM"), (f"  ·  {cohort}", k["main"], "monoM")], "mono", 9.5, ls=1.2, anchor="end"))
        g.append(s.text(cx0 - 2, y + 118, str(comp[i]), "serif", 64, k["main"], ls=-1.5))
        g.append(s.text(cx0 + tw(str(comp[i]), "serif", 64, -1.5) + 4, y + 118, "/100", "mono", 10, "ink3"))
        g.append("</g>")
        s.add("".join(g))
    s.add(s.label(cx0, y + 62, "COMPOSITE", "ink3", 9, 1.4))
    # ability now / potential / confidence — bars that move with the player
    rows = [("CA", "CURRENT", [c for c in comp]), ("PA", "POTENTIAL", [min(99, c + e[0]) for c, e in zip(comp, extra)]),
            ("CI", "CONFIDENCE", [e[1] for e in extra])]
    bw = x + w - 16 - cx0
    for r, (code, name, vals) in enumerate(rows):
        yy = y + 148 + r * 29
        s.add(s.text(cx0, yy, code, "monoB", 9.5, "ink", ls=.8))
        s.add(s.text(cx0 + 22, yy, name, "mono", 8.5, "ink3", ls=.8))
        s.add(f'<rect x="{n(cx0)}" y="{n(yy + 6)}" width="{n(bw)}" height="3" rx="1.5" fill="{t["line2"]}"/>'
              f'<rect x="{n(cx0)}" y="{n(yy + 6)}" width="{n(bw * vals[0] / 100)}" height="3" rx="1.5" fill="{k["main"] if r < 2 else t["ink2"]}">'
              f'<animate attributeName="width" {states([n(bw * v / 100) for v in vals], slot, .9)}/></rect>')
        for i, v in enumerate(vals):
            s.add(f'<g opacity="{1 if i == 0 else 0}">{only(i, S, slot)}'
                  + s.text(x + w - 16, yy, f"{v}{'%' if r == 2 else ''}", "monoM", 9.5, "ink", anchor="end") + "</g>")
    # the cohort the weights are tuned for
    by = y + 262
    s.add(f'<path d="M{n(x + 16)} {n(by - 14.5)}H{n(x + w - 16)}" stroke="{t["line"]}"/>')
    s.add(s.label(x + 16, by + 6, "AGE-PHASE WEIGHTING", "ink3", 9, 1.3))
    cohorts = ["U-13", "U-15", "U-17", "U-19", "U-21"]
    cw_ = (w - 32 - 4 * 6) / 5
    active = [cohorts.index(c) for _, c, _ in SG_PROFILES]
    for j, c in enumerate(cohorts):
        cxx = x + 16 + j * (cw_ + 6)
        ops = [1 if a == j else 0 for a in active]
        s.add(f'<rect x="{n(cxx + .5)}" y="{n(by + 18.5)}" width="{n(cw_ - 1)}" height="25" rx="7" fill="none" stroke="{t["line2"]}"/>')
        if any(ops):
            s.add(f'<rect x="{n(cxx + .5)}" y="{n(by + 18.5)}" width="{n(cw_ - 1)}" height="25" rx="7" fill="{k["main"]}" fill-opacity=".16" '
                  f'stroke="{k["main"]}" opacity="{ops[0]}"><animate attributeName="opacity" {states(ops, slot, .6)}/></rect>')
        s.add(s.text(cxx + cw_ / 2, by + 35, c, "monoM", 10, "ink2", anchor="middle", ls=.6))
    s.add(s.label(x + w / 2, y + h - 17, "30 CRITERIA · 5 DIMENSIONS · RAE-CORRECTED", "ink3", 8.6, 1.3, anchor="middle"))
    s.add("</g>")


# ─────────────────────────── Zoy Toy · playroom ────────────────────────
def zt_colors(t):
    """Zoy Toy in the page's palette: gold line work, fills as tints of that gold, one solid accent.
    The shop itself is bright; here it is an engraving of the shop, so the plate belongs to the page."""
    def tint(a):
        return mix(t["bg2"], t["gold"], a)
    dark = t["dark"]
    return dict(line=t["gold"], hi=t["hi"], t1=tint(.08), t2=tint(.18), t3=tint(.32), t4=tint(.52),
                well=t["bg2"], card=t["bg3"], floor=t["sunk"], rule=t["line2"], faint=t["line3"],
                ink=t["ink"], ink2=t["ink2"], soft=t["ink3"],
                eye=t["ink"] if dark else t["bg3"], pupil=t["bg"] if dark else t["ink"],
                on=t["bg"] if dark else t["bg3"])


def zoy_giraffe(z, sw):
    """Zoy, after the shop's own mascot (packages/ui/Giraffe.tsx) — head and a long neck, in line. 220-wide space."""
    L = f'stroke="{z["line"]}" stroke-width="{n2(sw)}"'
    spots = "".join(f'<circle cx="{x}" cy="{y}" r="{r}" fill="{z["t4"]}"/>' for x, y, r in
                    ((104, 118, 6), (117, 146, 7), (103, 178, 5), (116, 212, 6.5), (104, 248, 5.5), (117, 286, 6)))
    return (f'<rect x="94" y="72" width="32" height="270" rx="12" fill="{z["t2"]}" {L}/>{spots}'
            f'<path d="M96 36 L91 16 M124 36 L129 16" fill="none" {L} stroke-linecap="round"/>'
            f'<circle cx="91" cy="15" r="6" fill="{z["line"]}"/><circle cx="129" cy="15" r="6" fill="{z["line"]}"/>'
            f'<ellipse cx="70" cy="46" rx="14" ry="7.5" fill="{z["t2"]}" {L} transform="rotate(-22 70 46)"/>'
            f'<ellipse cx="150" cy="46" rx="14" ry="7.5" fill="{z["t2"]}" {L} transform="rotate(22 150 46)"/>'
            f'<ellipse cx="110" cy="58" rx="36" ry="31" fill="{z["t2"]}" {L}/>'
            f'<circle cx="86" cy="42" r="6" fill="{z["t4"]}"/><circle cx="134" cy="40" r="4.5" fill="{z["t4"]}"/>'
            f'<ellipse cx="110" cy="76" rx="25" ry="15" fill="{z["t3"]}" {L}/>'
            f'<circle cx="102" cy="72" r="2.6" fill="{z["line"]}"/><circle cx="118" cy="72" r="2.6" fill="{z["line"]}"/>'
            f'<path d="M101 81 q9 7 18 0" fill="none" {L} stroke-linecap="round"/>'
            f'<circle cx="96" cy="52" r="11" fill="{z["eye"]}" {L}/><circle cx="124" cy="52" r="11" fill="{z["eye"]}" {L}/>'
            + "".join(f'<ellipse cx="{x}" cy="50" rx="5" ry="5" fill="{z["pupil"]}"><animate attributeName="ry" values="5;5;.6;5;5" '
                      f'keyTimes="0;.9;.93;.96;1" dur="4.6s" repeatCount="indefinite"/></ellipse>' for x in (98, 126))
            + f'<ellipse cx="80" cy="66" rx="6" ry="4" fill="{z["hi"]}" opacity=".45"/>'
              f'<ellipse cx="140" cy="66" rx="6" ry="4" fill="{z["hi"]}" opacity=".45"/>')


def zoy_rocket(z, sw):
    """The rocket from the shop's toy set (packages/ui/ToyArt.tsx), 120×120, in line."""
    L = f'stroke="{z["line"]}" stroke-width="{n2(sw)}"'
    return (f'<g stroke-linejoin="round"><path d="M50 92 Q60 116 70 92Z" fill="{z["hi"]}">'
            f'<animate attributeName="opacity" values="1;.55;1" dur=".9s" repeatCount="indefinite"/></path>'
            f'<path d="M42 70 L26 94 L46 90Z" fill="{z["t4"]}" {L}/><path d="M78 70 L94 94 L74 90Z" fill="{z["t4"]}" {L}/>'
            f'<path d="M60 10 C82 28 86 62 78 92 L42 92 C34 62 38 28 60 10Z" fill="{z["card"]}" {L}/>'
            f'<path d="M48 26 Q60 16 72 26" fill="none" {L} stroke-linecap="round"/>'
            f'<circle cx="60" cy="52" r="11" fill="{z["t3"]}" {L}/><circle cx="56" cy="48" r="3" fill="{z["ink"]}" opacity=".8"/>'
            f'<rect x="46" y="76" width="28" height="7" rx="3.5" fill="{z["line"]}"/></g>')


def zoy_badge(s, x, cy, label, z, solid=True, size=11, h=22, font="fira"):
    """A shop button: solid gold, or its outline. Returns the width."""
    w = tw(label, font, size) + 20
    if solid:
        s.add(f'<rect x="{n(x)}" y="{n(cy - h / 2)}" width="{n(w)}" height="{h}" rx="{h / 2}" fill="{z["line"]}"/>')
    else:
        s.add(f'<rect x="{n(x + .5)}" y="{n(cy - h / 2 + .5)}" width="{n(w - 1)}" height="{h - 1}" rx="{(h - 1) / 2}" fill="none" stroke="{z["line"]}"/>')
    s.add(s.text(x + 10, cy + size * .36, label, font, size, z["on"] if solid else z["line"]))
    return w


def zoy_playroom(s, x, y, w, h, compact=False):
    """Zoy the giraffe peeks out of her toy box; beside her, a rocket whose price was won in a mini-game."""
    t, z = s.t, zt_colors(s.t)
    G = z["line"]
    cid = clip_rect(s, x, y, w, h, 16)
    pid = s.uid("zp")
    s.d(f'<pattern id="{pid}" width="14" height="14" patternUnits="userSpaceOnUse"><circle cx="2" cy="2" r="1" fill="{G}" '
        f'fill-opacity="{.13 if t["dark"] else .16}"/></pattern>')
    s.add(f'<g clip-path="url(#{cid})"><rect x="{n(x)}" y="{n(y)}" width="{n(w)}" height="{n(h)}" fill="{z["well"]}"/>'
          f'<rect x="{n(x)}" y="{n(y)}" width="{n(w)}" height="{n(h)}" fill="url(#{pid})"/>')
    floor = y + h - (54 if not compact else 30)
    # a little weather: two flat clouds drifting behind everything
    for cxp, cyp, sc, dur in (((.20, .16, 1.0, 46), (.78, .30, .72, 60)) if not compact else ((.5, .2, .7, 50),)):
        cx_, cy_ = x + w * cxp, y + h * cyp
        s.add(f'<g><animateTransform attributeName="transform" type="translate" values="0 0;{n(18 * sc)} 0;0 0" '
              f'keyTimes="0;.5;1" dur="{dur}s" repeatCount="indefinite" calcMode="spline" keySplines="{EASE};{EASE}"/>'
              f'<g transform="translate({n(cx_)} {n(cy_)}) scale({sc})" fill="{z["t1"]}">'
              f'<ellipse cx="0" cy="0" rx="26" ry="10"/><circle cx="-10" cy="-7" r="10"/><circle cx="6" cy="-10" r="12"/></g></g>')
    # floor
    s.add(f'<rect x="{n(x)}" y="{n(floor)}" width="{n(w)}" height="{n(y + h - floor)}" fill="{z["floor"]}"/>'
          f'<path d="M{n(x)} {n(floor)}H{n(x + w)}" stroke="{z["rule"]}"/>')
    # ── the box and Zoy
    sc = .74 if not compact else .5
    bw_, bh_ = (150, 104) if not compact else (104, 70)
    bx = x + (w * .29 if not compact else w * .26)
    by = floor + (18 if not compact else 12) - bh_
    box = f'stroke="{G}" stroke-width="1.5" stroke-linejoin="round"'
    s.add(f'<path d="M{n(bx - bw_ / 2)} {n(by)}H{n(bx + bw_ / 2)}V{n(by + 30)}H{n(bx - bw_ / 2)}Z" fill="{z["floor"]}" {box}/>')   # inside, behind Zoy
    gx, gy = bx - 110 * sc, by - 96 * sc * 1.28
    rise = 86 * sc
    zc = clip_rect(s, x, y, w, by + bh_ - y)
    s.add(f'<g clip-path="url(#{zc})"><g><animateTransform attributeName="transform" type="translate" '
          f'values="0 {n(rise)};0 {n(rise)};0 {n(-7 * sc)};0 0;0 0;0 {n(rise)}" keyTimes="0;.10;.19;.24;.86;1" calcMode="spline" '
          f'keySplines="{HOLD};{OUT};{EASE};{HOLD};{SNAP}" dur="7s" repeatCount="indefinite"/>'
          f'<g transform="translate({n(gx)} {n(gy)}) scale({n2(sc)})">{zoy_giraffe(z, 1.5 / sc)}</g></g></g>')
    fl = 26 if not compact else 18
    s.add(f'<path d="M{n(bx - bw_ / 2)} {n(by + 10)}l{-fl} {-fl * .55}l{fl * .42} {-fl * .5}l{fl} {fl * .6}Z" fill="{z["t2"]}" {box}/>'
          f'<path d="M{n(bx + bw_ / 2)} {n(by + 10)}l{fl} {-fl * .55}l{-fl * .42} {-fl * .5}l{-fl} {fl * .6}Z" fill="{z["t2"]}" {box}/>'
          f'<rect x="{n(bx - bw_ / 2)}" y="{n(by + 10)}" width="{n(bw_)}" height="{n(bh_)}" rx="5" fill="{z["t2"]}" {box}/>'
          f'<path d="M{n(bx - bw_ / 2 + 10)} {n(by + 10 + bh_ * .56)}H{n(bx + bw_ / 2 - 10)}" stroke="{G}" stroke-opacity=".7" stroke-width="2" '
          f'stroke-dasharray="1 7" stroke-linecap="round"/>')
    s.add(s.text(bx, by + 10 + bh_ * .46, "ZOY", "firaH", 30 if not compact else 20, z["t4"], anchor="middle", ls=3))
    # ── balloons: one outline, three tints
    bl = (((.60, .34, z["t3"], 0), (.72, .21, z["t1"], .8), (.84, .33, z["t2"], 1.7)) if not compact else
          ((.56, .30, z["t3"], 0), (.68, .2, z["t1"], .8)))
    for fx, fy, col, dl in bl:
        ax, ay = x + w * fx, y + h * fy
        r = 17 if not compact else 11
        s.add(f'<g><animateTransform attributeName="transform" type="translate" values="0 0;0 -7;0 0" keyTimes="0;.5;1" calcMode="spline" '
              f'keySplines="{EASE};{EASE}" dur="{4.6 + dl:.1f}s" begin="-{dl}s" repeatCount="indefinite"/>'
              f'<path d="M{n(ax)} {n(ay + r * 1.2)}q-6 {n(r * 1.3)} 2 {n(r * 2.6)}" fill="none" stroke="{z["faint"]}" stroke-width="1.2" stroke-linecap="round"/>'
              f'<ellipse cx="{n(ax)}" cy="{n(ay)}" rx="{r}" ry="{n(r * 1.18)}" fill="{col}" stroke="{G}" stroke-width="1.5"/>'
              f'<path d="M{n(ax - 3)} {n(ay + r * 1.16)}h6l-3 -4z" fill="{col}" stroke="{G}" stroke-width="1.3" stroke-linejoin="round"/>'
              f'<path d="M{n(ax - r * .45)} {n(ay - r * .5)}q{n(r * .2)} {n(-r * .3)} {n(r * .5)} {n(-r * .34)}" fill="none" stroke="{z["hi"]}" '
              f'stroke-width="1.6" stroke-linecap="round" opacity=".8"/></g>')
    # ── the product card
    if not compact:
        cw_, ch_ = 140, 168
        cx0, cy0 = x + w - cw_ - 22, y + h - ch_ - 34
    else:
        cw_, ch_ = 92, 104
        cx0, cy0 = x + w - cw_ - 14, y + h - ch_ - 16
    s.add(f'<g><animateTransform attributeName="transform" type="rotate" values="2.2 {n(cx0 + cw_ / 2)} {n(cy0 + ch_ / 2)};-1.2 {n(cx0 + cw_ / 2)} {n(cy0 + ch_ / 2)};2.2 {n(cx0 + cw_ / 2)} {n(cy0 + ch_ / 2)}" '
          f'keyTimes="0;.5;1" calcMode="spline" keySplines="{EASE};{EASE}" dur="9s" repeatCount="indefinite"/>')
    s.add(f'<rect x="{n(cx0)}" y="{n(cy0)}" width="{cw_}" height="{ch_}" rx="16" fill="{z["card"]}" stroke="{G}" stroke-width="1.5"/>')
    ih = 84 if not compact else 56
    s.add(f'<rect x="{n(cx0 + 9.5)}" y="{n(cy0 + 9.5)}" width="{cw_ - 19}" height="{ih - 1}" rx="10" fill="{z["well"]}" stroke="{t["line"]}"/>')
    rs = (ih - 8) / 120
    s.add(f'<g transform="translate({n(cx0 + cw_ / 2 - 60 * rs)} {n(cy0 + 13)}) scale({n2(rs)})"><g>'
          f'<animateTransform attributeName="transform" type="translate" values="0 3;0 -5;0 3" keyTimes="0;.5;1" calcMode="spline" '
          f'keySplines="{EASE};{EASE}" dur="3.4s" repeatCount="indefinite"/>{zoy_rocket(z, 1.4 / rs)}</g></g>')
    if not compact:
        s.add(s.text(cx0 + 12, cy0 + ih + 30, "რაკეტა", "fira", 13, z["ink"]))
        s.add(s.text(cx0 + 12, cy0 + ih + 52, "45 ₾", "firaH", 17, z["ink"]))
        ow = tw("45 ₾", "firaH", 17) + 8
        s.add(s.text(cx0 + 12 + ow, cy0 + ih + 51, "64 ₾", "fira", 11, z["soft"]))
        s.add(f'<path d="M{n(cx0 + 11 + ow)} {n(cy0 + ih + 47.5)}h{n(tw("64 ₾", "fira", 11) + 2)}" stroke="{G}" stroke-width="1.4"/>')
        bw1 = zoy_badge(s, cx0 + 12, cy0 + ih + 68, "ყიდვა", z, True, size=9.5, h=17)
        zoy_badge(s, cx0 + 12 + bw1 + 6, cy0 + ih + 68, "ქირა", z, False, size=9.5, h=17)
    else:
        s.add(s.text(cx0 + 10, cy0 + ih + 30, "45 ₾", "firaH", 15, z["ink"]))
    # the discount, popping — the one solid piece of gold in the picture
    dx, dy = cx0 + cw_ - 14, cy0 + 12
    dr = 21 if not compact else 15
    s.add(f'<g transform="translate({n(dx)} {n(dy)})"><g><animateTransform attributeName="transform" type="scale" values="1;1.1;1;1" keyTimes="0;.12;.24;1" '
          f'dur="3.5s" repeatCount="indefinite"/><circle r="{dr + 3}" fill="{z["card"]}"/><circle r="{dr}" fill="{G}"/>'
          + s.text(0, 4.5 if not compact else 3.6, "−30%", "firaH", 13 if not compact else 9.5, z["on"], anchor="middle", attrs='data-own-space="1"') + "</g></g>")
    s.add("</g>")
    # ── score chip: the mini-game that won it
    if not compact:
        lab = "452 ქულა → −30%"
        bw2 = tw(lab, "fira", 11) + 38
        s.add(f'<rect x="{n(x + 16.5)}" y="{n(y + 16.5)}" width="{n(bw2 - 1)}" height="23" rx="11.5" fill="{z["card"]}" stroke="{G}"/>'
              f'<path d="M0 -6.2L1.8 -2L6.2 -1.7L2.8 1.2L3.9 5.6L0 3.2L-3.9 5.6L-2.8 1.2L-6.2 -1.7L-1.8 -2Z" transform="translate({n(x + 31)} {n(y + 28.4)})" '
              f'fill="{G}"/>')
        s.add(s.text(x + 42, y + 32, lab, "fira", 11, z["ink2"]))
    s.add("</g>")
    s.add(f'<rect x="{n(x + .5)}" y="{n(y + .5)}" width="{n(w - 1)}" height="{n(h - 1)}" rx="15.5" fill="none" stroke="{t["line"]}"/>')


# ─────────────────────────── project sheets ────────────────────────────
# One panel per project, all in the same frame: a raised sheet with a header line and a caption at its foot.
# Each draws a full-size panel (the wide plate) and a compact one (the phone plate).


def sheet(s, x, y, w, h, title=None, meta=None, foot=None, rx=14):
    """The frame the project panels share. It leaves a clip group open — the caller closes it with s.add("</g>")."""
    t = s.t
    cid = clip_rect(s, x, y, w, h, rx)
    s.add(f'<rect x="{n(x + .5)}" y="{n(y + .5)}" width="{n(w - 1)}" height="{n(h - 1)}" rx="{rx}" fill="{t["bg2"]}" stroke="{t["line"]}"/>'
          f'<g clip-path="url(#{cid})">')
    if title:
        s.add(s.text(x + 16, y + 26, title, "monoM", 9.5, "ink3", ls=1.5))
        s.add(f'<path d="M{n(x + 16)} {n(y + 38.5)}H{n(x + w - 16)}" stroke="{t["line"]}"/>')
    if meta:
        s.add(s.text(x + w - 16, y + 26, meta, "monoM", 9.5, "gold", ls=1.2, anchor="end"))
    if foot:
        s.add(s.label(x + w / 2, y + h - 17, foot, "ink3", 8.6, 1.3, anchor="middle"))


def show(windows, dur):
    """Opacity animation that shows something during the given (from, to) fractions of a cycle, and hides it otherwise."""
    v, kt = [], []
    edge = 0.0
    for a, b in sorted(windows):
        if a > edge or not kt:
            if a > 0:
                v.append("0")
                kt.append(edge)
        v.append("1")
        kt.append(a)
        edge = b
    if edge < 1:
        v.append("0")
        kt.append(edge)
    if kt[0] != 0:
        kt[0] = 0.0
    return (f'<animate attributeName="opacity" values="{";".join(v)}" keyTimes="{";".join(f"{k:.4f}" for k in kt)}" '
            f'calcMode="discrete" dur="{dur}s" repeatCount="indefinite"/>')


# ── Artisser ────────────────────────────────────────────────────────────
PERCHED = ('<ellipse rx="3.8" ry="2.5" transform="rotate(-32)"/><circle cx="2.9" cy="-3" r="1.8"/>'
           '<path d="M4.3 -3.5l2.4 .6l-2.3 .7zM-2.5 1.3l-3.9 3.2l1.3 .5l3.5 -2.6z"/>')


def artisser_plate(s, x, y, w, h, compact=False):
    """A plate in the site's own manner: the murmuration overhead, starlings gathering on the wires below."""
    t = s.t
    if compact:
        sheet(s, x, y, w, h, rx=12)
        cx, cy, a, b, count, k = x + w / 2, y + 58, w * .37, 84, 80, .72
        wy, inset, sag = y + h - 48, 26, 11
    else:
        sheet(s, x, y, w, h, "MURMURATION", "n = 150", "EVERY BIRD FOLLOWS ITS 7 NEAREST · NO LEADER")
        cx, cy, a, b, count, k = x + w / 2, y + 134, w * .35, 150, 150, 1.2
        wy, inset, sag = y + 252, 44, 18
    # the wires: two poles, two sagging lines, the starlings that have already come down
    p0, p1 = x + inset, x + w - inset
    for px in (p0, p1):
        s.add(f'<path d="M{n(px)} {n(wy - 12)}V{n(wy + 46 if not compact else y + h)}M{n(px - 9)} {n(wy)}h18M{n(px - 6)} {n(wy + 20)}h12" fill="none" '
              f'stroke="{t["ink3"]}" stroke-width="1.3" stroke-linecap="round"/>')
    mid = (p0 + p1) / 2
    s.add(f'<path d="M{n(p0)} {n(wy)}Q{n(mid)} {n(wy + 2 * sag)} {n(p1)} {n(wy)}" fill="none" stroke="{t["ink3"]}"/>'
          f'<path d="M{n(p0)} {n(wy + 20)}Q{n(mid)} {n(wy + 20 + 1.6 * sag)} {n(p1)} {n(wy + 20)}" fill="none" stroke="{t["line3"]}"/>')
    spots = (.12, .19, .3, .37, .5, .58, .7, .81, .88) if not compact else (.16, .3, .42, .63, .8)
    for i, u in enumerate(spots):
        bx, by = p0 + (p1 - p0) * u, wy + 4 * sag * u * (1 - u)
        col = t["gold"] if i == (3 if not compact else 2) else t["ink"]
        hop = (f'<animateTransform attributeName="transform" type="translate" values="0 0;0 -3.5;0 0;0 0" keyTimes="0;.025;.05;1" '
               f'dur="{6 + i * 1.7:.1f}s" begin="{i * .9:.1f}s" repeatCount="indefinite"/>') if i % 2 == 0 else ""
        s.add(f'<g transform="translate({n(bx)} {n(by - 2.7)}) scale({-1 if i % 3 == 1 else 1} 1)"><g fill="{col}">{hop}{PERCHED}</g></g>')
    rnd = random.Random(7)
    if not compact:                      # the ground, ruled the way an engraver lays a tone
        rows = 6
        for r in range(rows):
            yy = wy + 46 + r * 6
            dash = f"{rnd.randint(8, 26)} {rnd.randint(2, 5)} {rnd.randint(3, 12)} {rnd.randint(2, 6)}"
            s.add(f'<path d="M{n(x + 12)} {n(yy)}H{n(x + w - 12)}" stroke="{t["line3"]}" stroke-opacity="{.3 + .6 * r / (rows - 1):.2f}" '
                  f'stroke-dasharray="{dash}" stroke-dashoffset="{rnd.randint(0, 30)}"/>')
    # the flock: one closed path, every bird on it a little late and a little off
    pts = [(cx + a * math.sin(th), cy + b * math.sin(th) * math.cos(th)) for th in (math.tau * i / 72 for i in range(72))]
    fp = s.uid("fp")
    s.add(f'<path id="{fp}" d="{smooth(pts, closed=True)}" fill="none" stroke="{t["line2"]}" stroke-dasharray="1.5 7" stroke-linecap="round"/>')
    dur = 15
    bird = "M-2.6 0L1.9 -1.5L.9 0L1.9 1.5Z"
    out = []
    for _ in range(count):
        lag = rnd.random() ** 1.35 * (3.9 if not compact else 3.2)
        rho, phi = math.sqrt(rnd.random()), rnd.uniform(0, math.tau)
        ox, oy = 17 * k * rho * math.cos(phi), 12 * k * rho * math.sin(phi)
        sc = rnd.uniform(.75, 1.25) if rnd.random() < .85 else rnd.uniform(1.3, 1.7)
        if compact:
            sc *= .85
        col = t["gold"] if rnd.random() < .2 else t["ink"]
        out.append(
            f'<g><animateTransform attributeName="transform" type="translate" '
            f'values="{n(ox)} {n(oy)};{n(ox * 1.9)} {n(oy * .5)};{n(ox * .6)} {n(oy * 1.7)};{n(ox)} {n(oy)}" '
            f'keyTimes="0;.33;.66;1" calcMode="spline" keySplines="{EASE};{EASE};{EASE}" dur="{rnd.uniform(5.5, 8):.1f}s" repeatCount="indefinite"/>'
            f'<path d="{bird}" transform="scale({sc:.2f})" fill="{col}" opacity="{rnd.uniform(.55, 1):.2f}">'
            f'<animateMotion dur="{dur}s" begin="-{lag:.2f}s" rotate="auto" repeatCount="indefinite"><mpath xlink:href="#{fp}"/></animateMotion></path></g>')
    s.add("".join(out))
    s.add("</g>")


# ── FixMob ──────────────────────────────────────────────────────────────
FIX_STEPS = ["Screen replacement", "Motherboard repair", "Battery replacement", "Water damage"]      # the site's own four


def fixmob_sheet(s, x, y, w, h, compact=False):
    """The site's scroll story: a phone taken apart layer by layer, step by step, then put back repaired."""
    t = s.t
    if compact:
        sheet(s, x, y, w, h, rx=12)
        cx, cy, sc, ge = x + 84, y + 124, .5, 26
    else:
        sheet(s, x, y, w, h, "PHONE ANATOMY", "5 LAYERS", "SCROLL TO TAKE IT APART")
        cx, cy, sc, ge = x + 104, y + 222, .78, 33
    iso = "matrix(.866 .5 -.866 .5 0 0)"
    ns = 'vector-effect="non-scaling-stroke"'
    body = 'x="-45" y="-90" width="90" height="180" rx="14"'
    dg = s.uid("dg")
    s.d(f'<linearGradient id="{dg}" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{t["gold"]}" stop-opacity=".42"/>'
        f'<stop offset="1" stop-color="{t["gold"]}" stop-opacity=".05"/></linearGradient>')
    layers = [
        ("BACK COVER", f'<rect {body} fill="{t["bg3"]}" stroke="{t["line3"]}" {ns}/>'
                       f'<rect x="-37" y="-82" width="32" height="32" rx="9" fill="none" stroke="{t["ink3"]}" {ns}/>'
                       f'<circle cx="-28" cy="-73" r="5" fill="none" stroke="{t["ink3"]}" {ns}/>'
                       f'<circle cx="-14" cy="-73" r="5" fill="none" stroke="{t["ink3"]}" {ns}/>'
                       f'<circle cx="-28" cy="-59" r="5" fill="none" stroke="{t["ink3"]}" {ns}/>'),
        ("BOARD + BATTERY", f'<rect x="-38" y="-84" width="76" height="70" rx="6" fill="none" stroke="{t["line3"]}" {ns}/>'
                            f'<rect x="-26" y="-72" width="22" height="22" rx="2" fill="{t["gold"]}" fill-opacity=".18" stroke="{t["gold"]}" {ns}/>'
                            f'<rect x="6" y="-74" width="20" height="12" rx="2" fill="none" stroke="{t["ink3"]}" {ns}/>'
                            f'<rect x="8" y="-56" width="18" height="10" rx="2" fill="none" stroke="{t["ink3"]}" {ns}/>'
                            f'<path d="M-4 -61H6M-15 -50V-30M16 -46V-30H-15" fill="none" stroke="{t["line3"]}" {ns}/>'
                            f'<rect x="-34" y="-6" width="68" height="88" rx="7" fill="{t["gold"]}" fill-opacity=".1" stroke="{t["lo"]}" {ns}/>'
                            f'<path d="M-6 36H6M0 30V42" stroke="{t["lo"]}" {ns}/>'),
        ("FRAME", f'<rect {body} fill="none" stroke="{t["ink3"]}" {ns}/>'
                  f'<rect x="-40" y="-85" width="80" height="170" rx="10" fill="none" stroke="{t["line3"]}" {ns}/>'),
        ("DISPLAY", f'<rect x="-42" y="-87" width="84" height="174" rx="11" fill="url(#{dg})" stroke="{t["line3"]}" {ns}/>'
                    f'<rect x="-30" y="-74" width="34" height="5" rx="2.5" fill="{t["ink3"]}" opacity=".6"/>'
                    f'<rect x="-30" y="-60" width="60" height="38" rx="5" fill="{t["gold"]}" opacity=".28"/>'
                    f'<rect x="-30" y="-14" width="48" height="5" rx="2.5" fill="{t["ink3"]}" opacity=".5"/>'
                    f'<rect x="-30" y="-2" width="30" height="5" rx="2.5" fill="{t["ink3"]}" opacity=".4"/>'),
        ("GLASS", f'<rect {body} fill="{t["ink"]}" fill-opacity=".04" stroke="{t["gold"]}" stroke-width="1.3" {ns}/>'
                  f'<path d="M-30 60L28 -78" stroke="{t["ink"]}" stroke-opacity=".16" {ns}/>'),
    ]
    # one cycle: whole → apart → (four steps) → together → repaired
    T, OPEN, SHUT = 12, (.08, .22), (.76, .9)
    kt = f"0;{OPEN[0]};{OPEN[1]};{SHUT[0]};{SHUT[1]};1"
    ks = f"{HOLD};{SNAP};{HOLD};{SNAP};{HOLD}"
    # whole, the phone sits in the middle of the sheet; it moves aside as it opens, to make room for the stack and its labels
    home = (x + w / 2 - cx, y + h / 2 - (8 if not compact else 0) - cy + 2 * 7 * sc) if not compact else (0, -18)
    s.add(f'<g><animateTransform attributeName="transform" type="translate" values="{n(home[0])} {n(home[1])};{n(home[0])} {n(home[1])};0 0;0 0;'
          f'{n(home[0])} {n(home[1])};{n(home[0])} {n(home[1])}" keyTimes="{kt}" calcMode="spline" keySplines="{ks}" dur="{T}s" repeatCount="indefinite"/>'
          f'<g transform="translate({n(cx)} {n(cy)}) scale({sc})">')
    for zi, (name, shapes) in enumerate(layers):
        a, e = -zi * 7, -zi * ge
        s.add(f'<g><animateTransform attributeName="transform" type="translate" values="0 {a};0 {a};0 {e};0 {e};0 {a};0 {a}" '
              f'keyTimes="{kt}" calcMode="spline" keySplines="{ks}" dur="{T}s" repeatCount="indefinite"/>')
        if not compact:
            s.add(f'<g opacity="0"><animate attributeName="opacity" values="0;0;1;1;0;0" keyTimes="{kt}" calcMode="spline" '
                  f'keySplines="{ks}" dur="{T}s" repeatCount="indefinite"/>'
                  f'<path d="M121 -22.5H176" stroke="{t["line3"]}" {ns}/><circle cx="121" cy="-22.5" r="2.6" fill="{t["gold"]}"/>' +
                  s.text(184, -18, name, "monoM", 12.2, "ink2", ls=1.4, attrs='data-own-space="1"') + "</g>")
        s.add(f'<g transform="{iso}">{shapes}</g></g>')
    s.add("</g></g>")
    # the step ticker, in step with the phone
    span = (SHUT[1] - OPEN[0]) / len(FIX_STEPS)
    wins = [(OPEN[0] + i * span, OPEN[0] + (i + 1) * span) for i in range(len(FIX_STEPS))]
    done = [(0, OPEN[0]), (SHUT[1], 1)]
    if compact:
        rx_ = x + 164
        s.add(s.label(rx_, y + 46, "PHONE ANATOMY", "ink3", 8.5, 1.3))
        for i, (name, win) in enumerate(zip(FIX_STEPS, wins)):
            first, second = name.split(" ", 1)
            s.add(f'<g opacity="0">{show([win], T)}'
                  + s.rich(rx_, y + 84, [(f"0{i + 1}", "gold", "monoB"), (" / 04", "ink3")], "mono", 11)
                  + s.text(rx_, y + 108, first, "sansM", 13, "ink") + s.text(rx_, y + 125, second, "sansM", 13, "ink") + "</g>")
        s.add(f'<g opacity="1">{show(done, T)}' + check(rx_ + 1, y + 78, 11, t["gold"], 1.8)
              + s.text(rx_, y + 108, "Repaired", "sansM", 13, "ink") + s.text(rx_, y + 125, "original parts", "sans", 11.5, "ink3") + "</g>")
    else:
        ty = y + h - 56
        s.add(f'<path d="M{n(x + 16)} {n(ty - 22.5)}H{n(x + w - 16)}" stroke="{t["line"]}"/>')
        for i, (name, win) in enumerate(zip(FIX_STEPS, wins)):
            s.add(f'<g opacity="0">{show([win], T)}'
                  + s.rich(x + 16, ty, [(f"0{i + 1}", "gold", "monoB"), ("  / 04", "ink3")], "mono", 11)
                  + s.text(x + 78, ty, name, "sansM", 13, "ink") + "</g>")
        s.add(f'<g opacity="1">{show(done, T)}' + check(x + 18, ty - 5, 10, t["gold"], 1.8)
              + s.text(x + 38, ty, "Repaired", "sansM", 13, "ink")
              + s.text(x + 38 + tw("Repaired", "sansM", 13) + 8, ty, "original parts, with a warranty", "sans", 11.5, "ink3") + "</g>")
        for i, win in enumerate(wins):                  # four pips that fill as the steps go by
            px = x + w - 16 - (4 - i) * 16 + 4
            s.add(f'<rect x="{n(px)}" y="{n(ty - 7)}" width="12" height="3" rx="1.5" fill="{t["line2"]}"/>'
                  f'<rect x="{n(px)}" y="{n(ty - 7)}" width="12" height="3" rx="1.5" fill="{t["gold"]}" opacity="0">'
                  f'{show([(0, OPEN[0]), (win[0], 1)] if i else [(0, 1)], T)}</rect>')
    s.add("</g>")


# ── DENSI ───────────────────────────────────────────────────────────────
TOOTH = ("M-38 -42C-40 -66 -20 -74 -8 -66C-3 -63 3 -63 8 -66C20 -74 40 -66 38 -42C37 -22 31 -8 28 10"
         "C25 32 22 62 12 66C4 69 4 40 0 30C-4 40 -4 69 -12 66C-22 62 -25 32 -28 10C-31 -8 -37 -22 -38 -42Z")


def densi_sheet(s, x, y, w, h, compact=False):
    """The scroll hero as a contact sheet: one molar, three hundred frames, a counter that keeps turning."""
    t = s.t
    if compact:
        sheet(s, x, y, w, h, rx=12)
        tx, ty, tsc = x + 66, y + h / 2 + 2, .9
        fx, fy, fs = x + 136, y + 82, 34
    else:
        sheet(s, x, y, w, h, "SCROLL-SCRUBBED HERO", "300 FRAMES", "WEBP FRAMES · LENIS + GSAP SCROLLTRIGGER")
        tx, ty, tsc = x + 104, y + 160, 1.42
        fx, fy, fs = x + 208, y + 134, 46
    sg, sc_ = s.uid("ts"), s.uid("tc")
    # the sheen crosses by animating x1/x2 (WebKit does not animate gradientTransform)
    s.d(f'<linearGradient id="{sg}" gradientUnits="userSpaceOnUse" x1="-100" y1="-80" x2="-60" y2="80">'
        f'<stop offset="0" stop-color="{t["hi"]}" stop-opacity="0"/><stop offset=".5" stop-color="{t["hi"]}" stop-opacity=".55"/>'
        f'<stop offset="1" stop-color="{t["hi"]}" stop-opacity="0"/>'
        f'<animate attributeName="x1" values="-100;90;90" keyTimes="0;.5;1" dur="6s" repeatCount="indefinite"/>'
        f'<animate attributeName="x2" values="-60;130;130" keyTimes="0;.5;1" dur="6s" repeatCount="indefinite"/></linearGradient>'
        f'<clipPath id="{sc_}"><path d="{TOOTH}"/></clipPath>')
    s.add(f'<g transform="translate({n(tx)} {n(ty)}) scale({tsc})">'
          f'<path d="{TOOTH}" fill="{t["gold"]}" fill-opacity=".07" stroke="{t["line3"]}" vector-effect="non-scaling-stroke"/>'
          f'<g clip-path="url(#{sc_})"><rect x="-60" y="-80" width="120" height="160" fill="url(#{sg})"/></g>'
          f'<path d="{TOOTH}" fill="none" stroke="{t["gold"]}" stroke-width="1.8" pathLength="1" '
          f'stroke-dasharray="1 1" vector-effect="non-scaling-stroke" stroke-linejoin="round">'
          f'<animate attributeName="stroke-dashoffset" values="1;0;0;-1" keyTimes="0;.45;.72;1" calcMode="spline" '
          f'keySplines="{EASE};{HOLD};{EASE}" dur="6s" repeatCount="indefinite"/></path>'
          f'<path d="M-25 -40C-17 -50 -8 -48 0 -44C8 -48 17 -50 25 -40" fill="none" stroke="{t["ink3"]}" '
          f'vector-effect="non-scaling-stroke"/></g>')
    # frame counter (an odometer)
    cw = fs * .6
    s.add(s.label(fx, fy - fs - (4 if not compact else 2), "FRAME", "ink3", 10 if not compact else 8.5, 2))
    for col, (count, dur) in enumerate(((3, 30), (10, 10), (10, 1))):
        cid = clip_rect(s, fx + col * cw, fy - fs * .78, cw, fs * .98)
        vals = ";".join(f"0 {-i * fs}" for i in range(count))
        digits = "".join(s.text(fx + col * cw, fy + i * fs, str(i), "monoM", fs, "ink") for i in range(count))
        s.add(f'<g clip-path="url(#{cid})"><g><animateTransform attributeName="transform" type="translate" values="{vals}" '
              f'calcMode="discrete" dur="{dur}s" repeatCount="indefinite"/>{digits}</g></g>')
    s.add(s.text(fx + 3 * cw + (8 if not compact else 5), fy, "/ 300", "mono", 17 if not compact else 12, "ink3"))
    bw = x + w - 16 - fx
    s.add(f'<rect x="{n(fx)}" y="{n(fy + 16)}" width="{n(bw)}" height="2" fill="{t["line2"]}"/>'
          f'<rect x="{n(fx)}" y="{n(fy + 16)}" width="0" height="2" fill="{t["gold"]}">'
          f'<animate attributeName="width" values="0;{n(bw)}" dur="30s" repeatCount="indefinite"/></rect>')
    if not compact:                       # what drives it: the scroll wheel
        mx, my = fx + .5, fy + 40.5
        s.add(f'<rect x="{n(mx)}" y="{n(my)}" width="13" height="21" rx="6.5" fill="none" stroke="{t["ink3"]}"/>'
              f'<circle cx="{n(mx + 6.5)}" cy="{n(my + 6)}" r="1.6" fill="{t["gold"]}">'
              f'<animate attributeName="cy" values="{n(my + 6)};{n(my + 13)};{n(my + 6)}" keyTimes="0;.6;1" dur="1.8s" repeatCount="indefinite"/>'
              f'<animate attributeName="opacity" values="1;.2;1" keyTimes="0;.6;1" dur="1.8s" repeatCount="indefinite"/></circle>')
        s.add(s.label(fx + 24, my + 14.5, "SCROLL TO SCRUB", "ink3", 9, 1.5))
    # the film strip
    if compact:
        sx0, sy, fw, fh, gap, P, last = fx, y + h - 50, 30, 22, 6, 6, 9
    else:
        sx0, sy, fw, fh, gap, P, last = x + 16, y + h - 90, 40, 30, 7, 6, 15
    sc2 = clip_rect(s, sx0, sy - 10, x + w - 16 - sx0, fh + 20)
    frames = []
    for i in range(last):
        xx = sx0 + i * (fw + gap)
        ang = -14 + (i % P) * 5.6
        holes = "".join(f"M{n(xx + fw * f - 2.5)} {n(yy)}h5" for yy in (sy - 5, sy + fh + 5) for f in (.18, .5, .82))
        frames.append(f'<rect x="{xx + .5}" y="{sy + .5}" width="{fw - 1}" height="{fh - 1}" rx="3" fill="none" stroke="{t["line2"]}"/>'
                      f'<path d="{TOOTH}" transform="translate({n(xx + fw / 2)} {n(sy + fh / 2)}) rotate({n(ang)}) scale({n2(fh / 190)})" '
                      f'fill="none" stroke="{t["ink3"]}" vector-effect="non-scaling-stroke"/>'
                      f'<path d="{holes}" stroke="{t["line2"]}" stroke-width="2"/>')
    step, slot, move = fw + gap, .9, .28                 # one frame at a time: hold, then advance
    T2 = P * slot
    vals, kts, kss = [], [], []
    for i in range(P):
        vals += [f"{-i * step} 0", f"{-i * step} 0"]
        kts += [i * slot / T2, (i * slot + slot - move) / T2]
        kss += [HOLD, SNAP]
    vals.append(f"{-P * step} 0")
    kts.append(1)
    s.add(f'<g clip-path="url(#{sc2})"><g><animateTransform attributeName="transform" type="translate" values="{";".join(vals)}" '
          f'keyTimes="{";".join(f"{k:.4f}" for k in kts)}" calcMode="spline" keySplines="{";".join(kss)}" dur="{T2:.1f}s" '
          f'repeatCount="indefinite"/>{"".join(frames)}</g></g>')
    hx = sx0 + (3 if not compact else 1) * (fw + gap) - 3
    s.add(f'<rect x="{n(hx)}" y="{n(sy - 3)}" width="{fw + 6}" height="{fh + 6}" rx="4" fill="none" stroke="{t["gold"]}" stroke-width="1.4"/>')
    s.add("</g>")


# ── Fit Factory ─────────────────────────────────────────────────────────
def fitfactory_sheet(s, x, y, w, h, compact=False):
    """The hero in miniature: a grainy gold wave travelling behind the wordmark, and the shader lines that draw it."""
    t = s.t
    dark = t["dark"]
    if compact:
        sheet(s, x, y, w, h, rx=12)
        left, target, top, cap = x + 16, w - 32, y + 24, 70
    else:
        sheet(s, x, y, w, h, "WEBGL HERO", "GLSL · FRAGMENT", "TRAVELLING WAVE · FILM GRAIN · WORDMARK MASK")
        left, target, top, cap = x + 20, w - 40, y + 64, 126
    base = top + cap
    fs, ls = 60, 5
    sx, sy = target / (tw("FITFACTORY", "firaH", fs, ls) - ls), cap / (fs * .7)
    mk = s.uid("fm")
    word = (f'<g transform="translate({n(left)} {n(base)}) scale({sx:.4f} {sy:.4f})">'
            + s.text(0, 0, "FITFACTORY", "firaH", fs, "#fff", ls=ls, attrs='data-own-space="1"') + "</g>")
    s.d(f'<mask id="{mk}" maskUnits="userSpaceOnUse" x="{n(x)}" y="{n(top - 8)}" width="{n(w)}" height="{n(cap + 16)}">'
        f'<rect x="{n(x)}" y="{n(top - 8)}" width="{n(w)}" height="{n(cap + 16)}" fill="#000"/>{word}</mask>')
    s.add(f'<g mask="url(#{mk})">')
    s.add(f'<rect x="{n(x)}" y="{n(top - 6)}" width="{n(w)}" height="{n(cap + 12)}" fill="{t["gold"]}" fill-opacity="{.22 if dark else .42}"/>')
    # two crests half a period apart, so one is always crossing the word; a slower, wider swell behind them
    for i, (yy, ry, dur, lead, bob, col, op) in enumerate(((.78, .55, 9, 0, 5.4, t["hi"] if dark else t["gold"], .95),
                                                           (.5, .42, 13, 2.7, 7.8, t["gold"], .8),
                                                           (.92, .3, 9, 4.5, 4.1, t["gold"], .9))):
        gid = s.uid("fr")
        s.d(f'<radialGradient id="{gid}"><stop offset="0" stop-color="{col}" stop-opacity="{op}"/>'
            f'<stop offset=".6" stop-color="{col}" stop-opacity="{op * .35:.2f}"/><stop offset="1" stop-color="{col}" stop-opacity="0"/></radialGradient>')
        cyb = top + cap * yy
        rx = w * (.42 if i != 1 else .6)
        s.add(f'<ellipse cx="{n(x - rx)}" cy="{n(cyb)}" rx="{n(rx)}" ry="{n(cap * ry)}" fill="url(#{gid})">'
              f'<animate attributeName="cx" values="{n(x - rx)};{n(x + w + rx)}" dur="{dur}s" begin="-{lead}s" repeatCount="indefinite"/>'
              f'<animate attributeName="cy" values="{n(cyb)};{n(cyb - cap * .22)};{n(cyb + cap * .1)};{n(cyb)}" dur="{bob}s" repeatCount="indefinite" '
              f'calcMode="spline" keyTimes="0;.33;.66;1" keySplines="{EASE};{EASE};{EASE}"/></ellipse>')
    pid = s.uid("px")
    s.d(f'<pattern id="{pid}" width="3" height="3" patternUnits="userSpaceOnUse"><rect width="1" height="1" fill="{t["bg2"]}"/>'
        f'<rect x="1.5" y="1.5" width="1" height="1" fill="{t["bg2"]}" opacity=".6"/></pattern>')
    s.add(f'<rect x="{n(x)}" y="{n(top - 6)}" width="{n(w)}" height="{n(cap + 12)}" fill="url(#{pid})" opacity="{.55 if dark else .4}"/>')
    s.add("</g>")
    # the lines that draw it — the shader in outline, not a quotation
    code = [[("uniform ", "gold"), ("float uTime;", "ink2")],
            [("vec3 ", "gold"), ("col = wave(uv, uTime) + grain(uv);", "ink2")],
            [("gl_FragColor", "ink"), (" = vec4(col * mask, 1.0);", "ink2")]]
    if compact:
        for i, parts in enumerate(code[1:]):
            s.add(s.rich(left, base + 30 + i * 16, parts, "mono", 9.2))
    else:
        by, bh = base + 26, 84
        s.add(f'<rect x="{n(left + .5)}" y="{n(by + .5)}" width="{n(target - 1)}" height="{bh - 1}" rx="9" fill="{t["sunk"]}" stroke="{t["line"]}"/>')
        for i, parts in enumerate(code):
            s.add(s.text(left + 14, by + 26 + i * 20, str(i + 1), "mono", 10, "ink4" if "ink4" in t else "ink3"))
            s.add(s.rich(left + 34, by + 26 + i * 20, parts, "mono", 10.8))
    s.add("</g>")


# ── FincoTime ───────────────────────────────────────────────────────────
def fincotime_sheet(s, x, y, w, h, compact=False):
    """One task feed in two languages: what is written on the left arrives translated on the right."""
    t = s.t
    T = 6
    if compact:
        sheet(s, x, y, w, h, rx=12)
        cw_, rh, gap, top, rows = 104, 34, 8, y + 38, 3
        lx, rx_ = x + 14, x + w - 14 - 104
    else:
        sheet(s, x, y, w, h, "TASK FEED", "LIVE TRANSLATION", "ONE WORKSPACE · TWO LANGUAGES")
        cw_, rh, gap, top, rows = 146, 47, 8, y + 76, 3
        lx, rx_ = x + 16, x + w - 16 - 146
    cap_y = top - 10
    s.add(s.label(lx, cap_y, "AS WRITTEN", "ink3", 8.5, 1.4))
    s.add(s.label(rx_ + cw_, cap_y, "AS READ", "gold", 8.5, 1.4, anchor="end"))
    lane0, lane1 = lx + cw_, rx_
    widths = ((.74, .46), (.58, .7), (.66, .38))
    for r in range(rows):
        ry = top + r * (rh + gap)
        cyr = ry + rh / 2
        t0 = .06 + r * .15                          # when this row's message sets off
        for side, bx in enumerate((lx, rx_)):
            s.add(f'<rect x="{n(bx + .5)}" y="{n(ry + .5)}" width="{cw_ - 1}" height="{rh - 1}" rx="9" fill="{t["bg3"]}" stroke="{t["line2"]}"/>')
            # the task's state: done, under way, to do
            ccx, ccy = bx + 15, cyr
            if r == 0:
                s.add(f'<circle cx="{n(ccx)}" cy="{n(ccy)}" r="5.5" fill="{t["gold"]}" fill-opacity=".18" stroke="{t["gold"]}"/>' + check(ccx - 3, ccy, 6, t["gold"], 1.4))
            elif r == 1:
                s.add(f'<circle cx="{n(ccx)}" cy="{n(ccy)}" r="5.5" fill="none" stroke="{t["ink3"]}"/>'
                      f'<path d="M{n(ccx)} {n(ccy - 5.5)}a5.5 5.5 0 0 1 0 11z" fill="{t["ink3"]}"/>')
            else:
                s.add(f'<circle cx="{n(ccx)}" cy="{n(ccy)}" r="5.5" fill="none" stroke="{t["line3"]}"/>')
            for i, f in enumerate(widths[r]):
                L = (cw_ - 44) * f
                by = cyr - 8.5 + i * 11
                if side == 0:
                    s.add(f'<rect x="{n(bx + 30)}" y="{n(by)}" width="{n(L)}" height="5" rx="2.5" fill="{t["ink2"] if i == 0 else t["ink3"]}" opacity="{.9 if i == 0 else .7}"/>')
                else:
                    a0 = t0 + .13 + i * .05
                    s.add(f'<rect x="{n(bx + 30)}" y="{n(by)}" width="{n(L)}" height="5" rx="2.5" fill="{t["line2"]}"/>'
                          f'<rect x="{n(bx + 30)}" y="{n(by)}" width="0" height="5" rx="2.5" fill="{t["gold"]}" opacity="{1 if i == 0 else .75}">'
                          f'<animate attributeName="width" values="0;0;{n(L)};{n(L)};0" keyTimes="0;{a0:.3f};{a0 + .12:.3f};.94;1" dur="{T}s" repeatCount="indefinite"/></rect>')
        # the hop across
        s.add(f'<path d="M{n(lane0 + 4)} {n(cyr)}H{n(lane1 - 4)}" stroke="{t["line3"]}" stroke-dasharray="2 4" stroke-linecap="round"/>'
              f'<circle cy="{n(cyr)}" r="2.6" fill="{t["gold"]}" opacity="0">'
              f'<animate attributeName="cx" values="{n(lane0 + 4)};{n(lane0 + 4)};{n(lane1 - 4)};{n(lane1 - 4)}" keyTimes="0;{t0:.3f};{t0 + .13:.3f};1" dur="{T}s" repeatCount="indefinite"/>'
              f'<animate attributeName="opacity" values="0;0;1;1;0;0" keyTimes="0;{t0:.3f};{t0 + .01:.3f};{t0 + .12:.3f};{t0 + .13:.3f};1" dur="{T}s" repeatCount="indefinite"/></circle>')
    # the translator in the middle of the lane
    mx, my = (lane0 + lane1) / 2, top + (rows * (rh + gap) - gap) / 2
    R = 11 if not compact else 9
    s.add(f'<circle cx="{n(mx)}" cy="{n(my)}" r="{R}" fill="{t["bg2"]}" stroke="{t["gold"]}"/>'
          f'<path d="M{n(mx - 4.5)} {n(my - 2.4)}h8.4m-2.6 -2.6l2.6 2.6l-2.6 2.6M{n(mx + 4.5)} {n(my + 2.6)}h-8.4m2.6 -2.6l-2.6 2.6l2.6 2.6" fill="none" '
          f'stroke="{t["gold"]}" stroke-width="1.2" stroke-linecap="round" stroke-linejoin="round"/>')
    if not compact:                       # and a notification: it lands, then reads in the other language
        ny = top + rows * (rh + gap) + 26
        nw = w - 32
        s.add(s.label(lx, ny - 10, "NOTIFICATION", "ink3", 8.5, 1.4))
        s.add(f'<rect x="{n(lx + .5)}" y="{n(ny + .5)}" width="{n(nw - 1)}" height="43" rx="10" fill="{t["bg3"]}" stroke="{t["line2"]}">'
              f'<animate attributeName="stroke" values="{t["line2"]};{t["line2"]};{t["gold"]};{t["gold"]};{t["line2"]}" keyTimes="0;.5;.56;.94;1" '
              f'dur="{T}s" repeatCount="indefinite"/></rect>'
              f'<circle cx="{n(lx + 22)}" cy="{n(ny + 22)}" r="12" fill="{t["gold"]}" fill-opacity=".12"/>'
              f'<g><animateTransform attributeName="transform" type="rotate" values="0 {n(lx + 22)} {n(ny + 14)};0 {n(lx + 22)} {n(ny + 14)};'
              f'14 {n(lx + 22)} {n(ny + 14)};-12 {n(lx + 22)} {n(ny + 14)};8 {n(lx + 22)} {n(ny + 14)};0 {n(lx + 22)} {n(ny + 14)};0 {n(lx + 22)} {n(ny + 14)}" '
              f'keyTimes="0;.5;.53;.57;.61;.65;1" dur="{T}s" repeatCount="indefinite"/>' + bell(lx + 16, ny + 16, 12, t["gold"]) + "</g>")
        for i, f in enumerate((.56, .34)):
            L = (nw - 110) * f
            by = ny + 14 + i * 11
            s.add(f'<rect x="{n(lx + 44)}" y="{n(by)}" width="{n(L)}" height="5" rx="2.5" fill="{t["line2"]}"/>'
                  f'<rect x="{n(lx + 44)}" y="{n(by)}" width="0" height="5" rx="2.5" fill="{t["ink2"]}" opacity="{1 if i == 0 else .75}">'
                  f'<animate attributeName="width" values="0;0;{n(L)};{n(L)};0" keyTimes="0;{.52 + i * .03:.2f};{.6 + i * .03:.2f};.94;1" dur="{T}s" repeatCount="indefinite"/>'
                  f'<animate attributeName="fill" values="{t["ink2"]};{t["ink2"]};{t["gold"]};{t["gold"]}" keyTimes="0;.7;.76;1" dur="{T}s" repeatCount="indefinite"/></rect>')
        bx_ = x + w - 36
        s.add(f'<g opacity="0"><animate attributeName="opacity" values="0;0;1;1;0" keyTimes="0;.5;.54;.94;1" dur="{T}s" repeatCount="indefinite"/>'
              f'<circle cx="{n(bx_)}" cy="{n(ny + 22)}" r="9" fill="{t["gold"]}"/>'
              + s.text(bx_, ny + 25.6, "1", "monoB", 10, t["bg"] if t["dark"] else t["bg3"], anchor="middle") + "</g>")
    s.add("</g>")


# ── overtap ─────────────────────────────────────────────────────────────
def _taps(total, seed, play):
    """Tap times of one round: `total` taps over `play` seconds, a little uneven, as thumbs are."""
    rnd = random.Random(seed)
    gaps = [rnd.uniform(.6, 1.4) for _ in range(total)]
    k = play * .985 / sum(gaps)
    out, tt = [], 0.0
    for g in gaps:
        tt += g * k
        out.append(tt)
    return out


def _odometer(s, cx_, base, fs, taps, T, color):
    """A two-digit tap counter that rolls up to len(taps) and holds, as one clipped stack per digit."""
    cw = fs * .62
    cols = []
    for place in (10, 1):
        idx = 0 if place == 10 else 1
        xx = cx_ - cw + idx * cw
        states_, times = [0], [0.0]
        for i, tt in enumerate(taps, 1):
            d = (i // place) % 10
            if d != states_[-1]:
                states_.append(d)
                times.append(tt / T)
        vals = ";".join(f"0 {n(-d * fs)}" for d in states_)
        kts = ";".join(f"{k:.4f}" for k in times)
        cid = clip_rect(s, xx, base - fs * .8, cw, fs)
        digits = "".join(s.text(xx + cw / 2, base + d * fs, str(d), "monoB", fs, color, anchor="middle", attrs='data-own-space="1"') for d in range(10))
        cols.append(f'<g clip-path="url(#{cid})"><g><animateTransform attributeName="transform" type="translate" values="{vals}" keyTimes="{kts}" '
                    f'calcMode="discrete" dur="{T}s" repeatCount="indefinite"/>{digits}</g></g>')
    return "".join(cols)


def overtap_sheet(s, x, y, w, h, compact=False):
    """A ranked duel, round after round: ten seconds, two thumbs, the higher count takes the points."""
    t = s.t
    T, PLAY = 12, 10
    if compact:
        sheet(s, x, y, w, h, rx=12)
        lx, rx_, cy, R, dot = x + 60, x + w - 60, y + 86, 27, 5.5
        tfs, tyy, cfs, cyy = 26, y + 44, 17, y + 146
    else:
        sheet(s, x, y, w, h, "ONLINE DUEL", "RANKED 1v1", "10-SECOND ROUNDS · HIGHEST TAP COUNT WINS")
        lx, rx_, cy, R, dot = x + 84, x + w - 84, y + 170, 42, 7.5
        tfs, tyy, cfs, cyy = 40, y + 96, 24, y + 244
    mid = x + w / 2
    # the clock: 10 … 0, then it rests while the result shows
    cid = clip_rect(s, mid - tfs, tyy - tfs * .8, tfs * 2, tfs * 1.0)
    vals = ";".join(f"0 {n(-i * tfs)}" for i in range(11))
    kts = ";".join(f"{i / T:.4f}" for i in range(11))
    digits = "".join(s.text(mid, tyy + i * tfs, str(10 - i), "serif", tfs, "ink", anchor="middle", attrs='data-own-space="1"') for i in range(11))
    s.add(f'<g clip-path="url(#{cid})"><g><animateTransform attributeName="transform" type="translate" values="{vals}" keyTimes="{kts}" '
          f'calcMode="discrete" dur="{T}s" repeatCount="indefinite"/>{digits}</g></g>')
    s.add(s.label(mid, tyy + (13 if not compact else 10), "SEC", "ink3", 8.5 if not compact else 7.5, 1.6, anchor="middle"))
    # two thumbs
    players = ((lx, t["gold"], 0, "P1 · YOU" if not compact else "P1", 68, 11), (rx_, t["ink2"], .35, "P2", 61, 23))
    for cx_, col, beg, name, total, seed in players:
        for i in range(3):
            s.add(f'<circle cx="{n(cx_)}" cy="{n(cy)}" r="6" fill="none" stroke="{col}">'
                  f'<animate attributeName="r" values="6;{R}" dur="1.8s" begin="{beg + i * .6:.2f}s" repeatCount="indefinite" calcMode="spline" keyTimes="0;1" keySplines=".2 .6 .4 1"/>'
                  f'<animate attributeName="opacity" values=".9;0" dur="1.8s" begin="{beg + i * .6:.2f}s" repeatCount="indefinite"/></circle>')
        s.add(f'<circle cx="{n(cx_)}" cy="{n(cy)}" r="{dot}" fill="{col}">'
              f'<animate attributeName="r" values="{dot};{n2(dot * .7)};{dot}" dur=".6s" begin="{beg}s" repeatCount="indefinite"/></circle>')
        s.add(s.label(cx_, cy - R - (10 if not compact else 7), name, "gold" if col == t["gold"] else "ink3", 9 if not compact else 8, 1.4, anchor="middle", font="monoM"))
        s.add(_odometer(s, cx_, cyy, cfs, _taps(total, seed, PLAY), T, t["ink"]))
        if not compact:
            s.add(s.label(cx_, cyy + 15, "TAPS", "ink3", 8, 1.5, anchor="middle"))
    # the rope between them: the marker drifts with the lead and ends on the winner's side
    x0, x1 = lx + (R * .62), rx_ - (R * .62)
    sw_ = (x1 - x0) * .2
    s.add(f'<path d="M{n(x0)} {n(cy)}H{n(x1)}" stroke="{t["line2"]}" stroke-width="2" stroke-linecap="round"/>'
          f'<path d="M{n(mid)} {n(cy - 9)}v18" stroke="{t["line3"]}" stroke-dasharray="2 3"/>')
    s.add(f'<g><animateTransform attributeName="transform" type="translate" '
          f'values="0 0;{n(sw_ * .4)} 0;{n(-sw_ * .5)} 0;{n(sw_ * .2)} 0;{n(-sw_)} 0;{n(-sw_)} 0;0 0" '
          f'keyTimes="0;.17;.4;.6;.83;.97;1" calcMode="spline" keySplines="{EASE};{EASE};{EASE};{EASE};{HOLD};{SNAP}" dur="{T}s" repeatCount="indefinite"/>'
          f'<rect x="{n(mid - 5)}" y="{n(cy - 5)}" width="10" height="10" rx="2" fill="{t["gold"]}" transform="rotate(45 {n(mid)} {n(cy)})"/></g>')
    # the result: what the ladder gives and takes
    res = [(PLAY / T, 1)]
    if compact:
        s.add(f'<g opacity="0">{show(res, T)}' + s.text(lx, cyy + 14, "+25", "monoB", 9.5, "gold", anchor="middle")
              + s.text(rx_, cyy + 14, "−15", "monoB", 9.5, "ink3", anchor="middle") + "</g>")
    else:
        g = [f'<g opacity="0">{show(res, T)}']
        for cx_, lab, win in ((lx, "+25 RANK", True), (rx_, "−15 RANK", False)):
            pw = tw(lab, "monoB", 9, 1.2) - 1.2 + 18
            g.append(f'<rect x="{n(cx_ - pw / 2 + .5)}" y="{n(cyy + 26.5)}" width="{n(pw - 1)}" height="19" rx="9.5" '
                     f'fill="{t["gold"] if win else "none"}" stroke="{t["gold"] if win else t["line3"]}"/>'
                     + s.text(cx_, cyy + 39.4, lab, "monoB", 9, (t["bg"] if t["dark"] else t["bg3"]) if win else "ink3", anchor="middle", ls=1.2))
        g.append("</g>")
        s.add("".join(g))
        # the five modes; this one is the ranked duel
        modes = ["DUEL", "PARTY", "BILL SPLIT", "RANKED", "ROYALE"]
        ws = [tw(m, "mono", 8.6, 1.1) - 1.1 + 16 for m in modes]
        mx_ = mid - (sum(ws) + 5 * (len(ws) - 1)) / 2
        my_ = y + h - 50
        for m, mw in zip(modes, ws):
            on = m == "RANKED"
            s.add(f'<rect x="{n(mx_ + .5)}" y="{n(my_ - 9.5)}" width="{n(mw - 1)}" height="19" rx="9.5" fill="{t["gold"] if on else "none"}" '
                  f'fill-opacity="{.14 if on else 1}" stroke="{t["gold"] if on else t["line2"]}"/>'
                  + s.text(mx_ + 8, my_ + 3.1, m, "mono", 8.6, "gold" if on else "ink3", ls=1.1))
            mx_ += mw + 5
    s.add("</g>")
