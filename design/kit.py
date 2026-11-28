"""
webGrandpa · profile plates — the kit
=====================================
Everything build.py and scenes.py draw with: themes, fonts, the fluid SVG document
and a handful of shared glyphs.

How a plate works
-----------------
A plate is an SVG *without* a viewBox: `width="100%" height="<px>"`. In an <img> that makes
the picture exactly as wide as GitHub's column and always <px> tall, with text at its true
size. Inside sit two fixed artboards — a wide one and a narrow one — and a media query picks
one by the width the picture is actually drawn at (a media query inside an SVG image looks at
the image, not the page). So the same file is a desktop layout in a 846px column and a phone
layout in a 320px one, with no JavaScript and nothing for GitHub to strip.

Fonts are subset per file and embedded as base64 WOFF2: every plate renders the same
everywhere and makes no network requests.

Motion is SMIL (<animate>, <animateTransform>, <animateMotion>), never CSS @keyframes: a CSS
animation inside an SVG image makes Chrome repaint the whole image on every frame — one plate
animated that way kept a core busy by itself. Two more things measured rather than guessed:
  · Safari/WebKit does not animate `gradientTransform` — move a gradient by animating x1/x2.
  · Turning a dashed circle with animateTransform is nearly free; sliding its pattern with
    `stroke-dashoffset` re-strokes it every frame and costs several times more.
"""
import base64
import io
import os
from collections import defaultdict
from xml.sax.saxutils import escape

from fontTools import subset as fts
from fontTools.ttLib import TTFont

HERE = os.path.dirname(os.path.abspath(__file__))
FONT_DIR = os.path.join(HERE, "fonts")

# ─────────────────────────────── palette ───────────────────────────────
# One warm black, one gold, one paper. Every project's picture is drawn with these tokens and tints
# of them — never with the project's own brand colours — so no plate falls out of the page.
# (Only the seascape adds anything: the low sun's own golds, in scenes.SEA.)
THEMES = {
    "dark": dict(
        bg="#0d0d0c", bg2="#141311", bg3="#1b1916", sunk="#090908",
        line="#26231e", line2="#3a352d", line3="#544c40",
        gold="#C9A878", hi="#F1DDB6", lo="#8a7350", deep="#5c4b31",
        ink="#F3EDE3", ink2="#BDB4A6", ink3="#8F877A", ink4="#5f594f",
        page="#0d1117", blend="screen", glow=.16, dark=True),
    "light": dict(
        bg="#F6F1E8", bg2="#FBF8F2", bg3="#FFFFFF", sunk="#EEE7DA",
        line="#E2D9C9", line2="#CBBEA8", line3="#AE9F86",
        gold="#8E6B38", hi="#B8873F", lo="#B49B76", deep="#D9C9AC",
        ink="#161411", ink2="#4C463D", ink3="#786F62", ink4="#A39A8C",
        page="#ffffff", blend="multiply", glow=.18, dark=False),
}
EASE = ".45 0 .55 1"
SNAP = ".7 0 .2 1"
OUT = ".16 1 .3 1"
HOLD = "0 0 1 1"

WIDE, NARROW = 846, 320          # full-width plates: GitHub's profile column, and a phone
THIRD_W, THIRD_N = 270, 100      # … and at 32%


# ──────────────────────────────── fonts ────────────────────────────────
class Font:
    def __init__(self, key, file, fallback):
        self.key, self.fallback = key, fallback
        self.path = os.path.join(FONT_DIR, file)
        tt = TTFont(self.path)
        self.cmap = tt.getBestCmap()
        self.hmtx = tt["hmtx"]
        self.upem = tt["head"].unitsPerEm
        os2 = tt["OS/2"]
        self.cap = getattr(os2, "sCapHeight", 0) / self.upem or .7
        self.xh = getattr(os2, "sxHeight", 0) / self.upem or .5
        self.family = f"wg-{key}"
        self._cache = {}

    def width(self, s, size, ls=0.0):
        adv = 0
        for ch in s:
            g = self.cmap.get(ord(ch))
            adv += self.hmtx[g][0] if g else self.upem * 0.5
        return adv / self.upem * size + ls * len(s)

    def b64(self, chars):
        key = "".join(sorted(chars))
        if key not in self._cache:
            opts = fts.Options()
            opts.flavor = "woff2"
            font = fts.load_font(self.path, opts)
            sub = fts.Subsetter(opts)
            sub.populate(text=key)
            sub.subset(font)
            buf = io.BytesIO()
            fts.save_font(font, buf, opts)
            self._cache[key] = base64.b64encode(buf.getvalue()).decode("ascii")
        return self._cache[key]


FONTS = {k: Font(k, f, fb) for k, (f, fb) in {
    "serif": ("instrument-serif-latin-400-normal.woff2", "Georgia, 'Times New Roman', serif"),
    "serifI": ("instrument-serif-latin-400-italic.woff2", "Georgia, 'Times New Roman', serif"),
    "sans": ("inter-latin-400-normal.woff2", "Helvetica, Arial, sans-serif"),
    "sansM": ("inter-latin-500-normal.woff2", "Helvetica, Arial, sans-serif"),
    "sansB": ("inter-latin-600-normal.woff2", "Helvetica, Arial, sans-serif"),
    "mono": ("jetbrains-mono-latin-400-normal.woff2", "Menlo, Consolas, monospace"),
    "monoM": ("jetbrains-mono-latin-500-normal.woff2", "Menlo, Consolas, monospace"),
    "monoB": ("jetbrains-mono-latin-700-normal.woff2", "Menlo, Consolas, monospace"),
    "geo": ("noto-serif-georgian-georgian-400-normal.woff2", "serif"),
    "fira": ("firago-700.woff2", "Helvetica, Arial, sans-serif"),
    "firaH": ("firago-900.woff2", "Helvetica, Arial, sans-serif"),
}.items()}


def tw(s, font, size, ls=0.0):
    return FONTS[font].width(s, size, ls)


def wrap(text, font, size, maxw, ls=0.0):
    lines, cur = [], ""
    for word in text.split(" "):
        trial = f"{cur} {word}".strip()
        if cur and tw(trial, font, size, ls) > maxw:
            lines.append(cur)
            cur = word
        else:
            cur = trial
    lines.append(cur)
    return lines


def balance(text, font, size, maxw, ls=0.0):
    """wrap(), then narrow the measure until the last line stops being an orphan."""
    lines = wrap(text, font, size, maxw, ls)
    if len(lines) < 2:
        return lines
    w = maxw
    best = lines
    while w > maxw * .62:
        w -= 6
        trial = wrap(text, font, size, w, ls)
        if len(trial) > len(lines):
            break
        best = trial
    return best


def n(v):
    s = f"{v:.1f}"
    if s.endswith(".0"):
        s = s[:-2]
    return "0" if s == "-0" else s


def n2(v):
    s = f"{v:.2f}".rstrip("0").rstrip(".")
    return "0" if s in ("-0", "") else s


def smooth(pts, closed=False):
    """Catmull-Rom through pts → cubic Bézier path."""
    N = len(pts)
    d = [f"M{n(pts[0][0])} {n(pts[0][1])}"]
    for i in range(N if closed else N - 1):
        p0 = pts[(i - 1) % N] if (closed or i > 0) else pts[0]
        p1, p2 = pts[i], pts[(i + 1) % N]
        p3 = pts[(i + 2) % N] if (closed or i + 2 < N) else pts[-1]
        c1 = (p1[0] + (p2[0] - p0[0]) / 6, p1[1] + (p2[1] - p0[1]) / 6)
        c2 = (p2[0] - (p3[0] - p1[0]) / 6, p2[1] - (p3[1] - p1[1]) / 6)
        d.append(f"C{n(c1[0])} {n(c1[1])} {n(c2[0])} {n(c2[1])} {n(p2[0])} {n(p2[1])}")
    if closed:
        d.append("Z")
    return "".join(d)


def mix(a, b, t):
    """Blend two #rrggbb colours."""
    a, b = a.lstrip("#"), b.lstrip("#")
    ca = [int(a[i:i + 2], 16) for i in (0, 2, 4)]
    cb = [int(b[i:i + 2], 16) for i in (0, 2, 4)]
    return "#" + "".join(f"{round(x + (y - x) * t):02x}" for x, y in zip(ca, cb))


# ───────────────────────────── svg document ────────────────────────────
class Doc:
    """One SVG file: a fluid frame plus one artboard per layout."""

    def __init__(self, name, h, theme, title, desc="", wide=WIDE, narrow=NARROW, bp=None,
                 plate=True, rx=20, glow=None, fill=None, stroke=None, stroke_op=1):
        self.name, self.h, self.theme = name, h, theme
        self.t = THEMES[theme]
        self.title, self.desc = title, desc or title
        self.defs, self.css = [], []
        self.under, self.over = [], []          # fluid layers (percent units), below / above the artboards
        self.chars = defaultdict(set)
        self._id = 0
        self.plate, self.rx, self.glow, self.fill = plate, rx, glow, fill
        self.stroke, self.stroke_op = stroke, stroke_op
        self.bp = bp or round((wide + narrow) / 2 + 18)
        self.d = Art(self, "vd", wide, h)
        self.m = Art(self, "vm", narrow, h) if narrow else None

    @property
    def arts(self):
        return [a for a in (self.d, self.m) if a]

    def uid(self, p="i"):
        self._id += 1
        return f"{p}{self._id}"

    def render(self):
        t = self.t
        faces = "".join(
            "@font-face{font-family:'%s';src:url(data:font/woff2;base64,%s) format('woff2')}"
            % (FONTS[k].family, FONTS[k].b64(ch)) for k, ch in sorted(self.chars.items()) if ch)
        css = faces
        if self.m:
            css += f".vm{{display:none}}@media (max-width:{self.bp - 1}px){{.vd{{display:none}}.vm{{display:inline}}}}"
        css += "".join(self.css)
        out = [
            f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="100%" height="{self.h}" '
            f'role="img" aria-labelledby="title desc">',
            f'<title id="title">{escape(self.title)}</title><desc id="desc">{escape(self.desc)}</desc>',
            f"<style>{css}</style>",
        ]
        body = []
        if self.plate:
            clip = self.uid("pc")
            self.defs.append(f'<clipPath id="{clip}"><rect width="100%" height="100%" rx="{self.rx}"/></clipPath>')
            body.append(f'<g clip-path="url(#{clip})">')
            body.append(f'<rect width="100%" height="100%" fill="{self.fill or t["bg"]}"/>')
            if self.glow:
                cx, cy, r, k = self.glow[:4]               # fractions of the plate, strength, [colour]
                col = self.glow[4] if len(self.glow) > 4 else t["gold"]
                gid = self.uid("gl")
                self.defs.append(
                    f'<radialGradient id="{gid}" cx="{cx}" cy="{cy}" r="{r}">'
                    f'<stop offset="0" stop-color="{col}" stop-opacity="{t["glow"] * k:.3f}"/>'
                    f'<stop offset="1" stop-color="{col}" stop-opacity="0"/></radialGradient>')
                body.append(f'<rect width="100%" height="100%" fill="url(#{gid})"/>')
        body += self.under
        for a in self.arts:
            body.append(f'<svg class="{a.cls}" width="100%" height="100%" viewBox="0 0 {a.w} {a.h}" '
                        f'preserveAspectRatio="xMidYMid meet" overflow="visible">')
            body += [p() if callable(p) else p for p in a.body]        # deferred parts know the finished artboard
            body.append("</svg>")
        body += self.over
        if self.plate:
            body.append(f'<rect width="100%" height="100%" rx="{self.rx}" fill="none" stroke="{self.stroke or t["line"]}" '
                        f'stroke-opacity="{self.stroke_op}" stroke-width="2"/>')
            body.append("</g>")
        out.append(f"<defs>{''.join(d() if callable(d) else d for d in self.defs)}</defs>")
        out += body
        out.append("</svg>")
        return "\n".join(out)


class Art:
    """A fixed artboard inside a Doc. Draw on it in plain pixels."""

    def __init__(self, doc, cls, w, h):
        self.doc, self.cls, self.w, self.h = doc, cls, w, h
        self.t, self.theme, self.name = doc.t, doc.theme, doc.name
        self.body = []
        self.narrow = cls == "vm"
        self.check = True          # warn about text that leaves the artboard; scenes drawing in their own space turn it off
        self.boxes = []            # where the words are: (x0, y0, x1, y1); the seascape keeps its stars out of them
        self.quiet = 0             # >0 while drawing text that should not claim space (rows hidden behind a clip…)

    def uid(self, p="i"):
        return self.doc.uid(p)

    def c(self, key):
        return self.t.get(key, key)

    def add(self, *parts):
        """Append markup. A part may be a callable returning markup: it is resolved when the file is written."""
        self.body.extend(parts)

    def note(self, x0, y0, x1, y1):
        """Claim a rectangle of the artboard for something that scenery should stay clear of."""
        if not self.quiet:
            self.boxes.append((x0, y0, x1, y1))

    def _note_text(self, x, y, w, size, anchor):
        x0 = x - (w if anchor == "end" else w / 2 if anchor == "middle" else 0)
        self.note(x0, y - size * .78, x0 + w, y + size * .24)

    def d(self, *parts):
        self.doc.defs.extend(parts)

    def _use(self, font, s):
        F = FONTS[font]
        for ch in s:
            if ch != " " and ord(ch) not in F.cmap:
                print(f"  ! {self.name}: {font} lacks {ch!r}")
            self.doc.chars[font].add(ch)
        return F

    def text(self, x, y, s, font="sans", size=16, fill="ink", anchor=None, ls=0, opacity=None, attrs=""):
        F = self._use(font, s)
        w = F.width(s, size, ls)
        self._note_text(x, y, w, size, anchor)
        if not attrs and self.check:
            x0 = x - (w if anchor == "end" else w / 2 if anchor == "middle" else 0)
            if x0 < -1 or x0 + w > self.w + 1:
                print(f"  ! {self.name}/{self.cls}: text leaves the artboard ({x0:.0f}…{x0 + w:.0f} of {self.w}) — {s[:36]!r}")
        a = [f'x="{n(x)}" y="{n(y)}" font-family="{F.family}, {F.fallback}" font-size="{n(size)}" fill="{self.c(fill)}"']
        if anchor:
            a.append(f'text-anchor="{anchor}"')
        if ls:
            a.append(f'letter-spacing="{ls}"')
        if opacity is not None:
            a.append(f'opacity="{opacity}"')
        if attrs:
            a.append(attrs)
        return f'<text {" ".join(a)}>{escape(s)}</text>'

    def rich(self, x, y, parts, font="mono", size=15, ls=0, anchor=None, attrs=""):
        """parts: [(text, colour[, font])] rendered as tspans on one baseline."""
        F = FONTS[font]
        spans, width = [], 0
        for part in parts:
            s, col = part[0], part[1]
            f2 = part[2] if len(part) > 2 else font
            G = self._use(f2, s)
            width += G.width(s, size, ls)
            fam = "" if f2 == font else f' font-family="{G.family}, {G.fallback}"'
            spans.append(f'<tspan fill="{self.c(col)}"{fam}>{escape(s)}</tspan>')
        self._note_text(x, y, width, size, anchor)
        a = f'x="{n(x)}" y="{n(y)}" font-family="{F.family}, {F.fallback}" font-size="{n(size)}"'
        if ls:
            a += f' letter-spacing="{ls}"'
        if anchor:
            a += f' text-anchor="{anchor}"'
        if attrs:
            a += " " + attrs
        return f'<text {a} xml:space="preserve">{"".join(spans)}</text>'

    def para(self, x, y, text, font="sans", size=15, fill="ink2", width=300, lh=None, maxlines=None,
             anchor=None, bal=False):
        """Wrapped paragraph. Returns the y of the line after the last one.
        bal=True evens the lines out; bal="auto" does so only when the last line would be an orphan."""
        lh = lh or round(size * 1.5)
        lines = (balance if bal is True else wrap)(text, font, size, width)
        if bal == "auto" and len(lines) > 1 and tw(lines[-1], font, size) < .3 * width:
            lines = balance(text, font, size, width)
        if maxlines and len(lines) > maxlines:
            print(f"  ! {self.name}: paragraph needs {len(lines)} lines, {maxlines} allowed — {text[:40]!r}")
            lines = lines[:maxlines]
        for i, L in enumerate(lines):
            self.add(self.text(x, y + i * lh, L, font, size, fill, anchor=anchor))
        return y + len(lines) * lh

    def label(self, x, y, s, fill="ink3", size=10.5, ls=1.6, anchor=None, font="mono", opacity=None):
        return self.text(x, y, s, font, size, fill, anchor=anchor, ls=ls, opacity=opacity)


# ─────────────────────────────── glyphs ────────────────────────────────
def arrow_ne(x, y, size, color, sw=1.5):
    return (f'<path d="M{n(x)} {n(y + size)}L{n(x + size)} {n(y)}M{n(x + size * .3)} {n(y)}H{n(x + size)}V{n(y + size * .7)}" '
            f'stroke="{color}" stroke-width="{sw}" fill="none" stroke-linecap="round" stroke-linejoin="round"/>')


def arrow_e(x, y, size, color, sw=1.4):
    h = size * .32
    return (f'<path d="M{n(x)} {n(y)}H{n(x + size)}M{n(x + size - h)} {n(y - h)}L{n(x + size)} {n(y)}L{n(x + size - h)} {n(y + h)}" '
            f'stroke="{color}" stroke-width="{sw}" fill="none" stroke-linecap="round" stroke-linejoin="round"/>')


def check(x, y, s, color, sw=1.6):
    return (f'<path d="M{n(x)} {n(y)}l{n(s * .36)} {n(s * .36)}l{n(s * .64)} {n(-s * .8)}" stroke="{color}" '
            f'stroke-width="{sw}" fill="none" stroke-linecap="round" stroke-linejoin="round"/>')


def led(s, x, y, r=3.2, period=2.4, color=None):
    g = color or s.c("gold")
    s.note(x - r * 3.6, y - r * 3.6, x + r * 3.6, y + r * 3.6)
    return (f'<circle cx="{n(x)}" cy="{n(y)}" r="{r}" fill="{g}"/>'
            f'<circle cx="{n(x)}" cy="{n(y)}" r="{r}" fill="none" stroke="{g}">'
            f'<animate attributeName="r" values="{r};{r * 3.6}" dur="{period}s" repeatCount="indefinite"/>'
            f'<animate attributeName="opacity" values=".8;0" dur="{period}s" repeatCount="indefinite"/></circle>')


def rule_sweep(s, x0, x1, y, dur=7, seg=64, begin=0):
    """A short gold segment gliding along a hairline."""
    g = s.c("gold")
    return (f'<rect x="{n(x0)}" y="{n(y - .75)}" width="{seg}" height="1.5" fill="{g}" opacity="0">'
            f'<animate attributeName="x" values="{n(x0)};{n(x1 - seg)};{n(x1 - seg)}" keyTimes="0;.6;1" dur="{dur}s" begin="{begin}s" repeatCount="indefinite" calcMode="spline" keySplines="{EASE};{HOLD}"/>'
            f'<animate attributeName="opacity" values="0;1;1;0;0" keyTimes="0;.08;.52;.6;1" dur="{dur}s" begin="{begin}s" repeatCount="indefinite"/></rect>')


def pill(s, x, cy, label, size=10, ls=1.2, h=22, padx=10, fill=None, stroke=None, ink="ink2", font="mono"):
    """Outlined tag. Returns its width."""
    w = tw(label, font, size, ls) - ls + padx * 2
    s.add(f'<rect x="{n(x + .5)}" y="{n(cy - h / 2 + .5)}" width="{n(w - 1)}" height="{h - 1}" rx="{(h - 1) / 2}" '
          f'fill="{fill or "none"}" stroke="{stroke or s.t["line2"]}"/>')
    s.add(s.text(x + padx, cy + size * .36, label, font, size, ink, ls=ls))
    return w


def pills(s, x, cy, labels, maxx, gap=6, **kw):
    """A row of tags that stops before maxx. Returns the x after the last one drawn."""
    size, ls, padx, font = kw.get("size", 10), kw.get("ls", 1.2), kw.get("padx", 10), kw.get("font", "mono")
    for lab in labels:
        w = tw(lab, font, size, ls) - ls + padx * 2
        if x + w > maxx:
            print(f"  ! {s.name}: tag {lab!r} does not fit")
            break
        pill(s, x, cy, lab, **kw)
        x += w + gap
    return x


def hmask(s, stops, vertical=False):
    """Luminance mask over the artboard: stops = [(offset, 0..1), …]."""
    m, g = s.uid("m"), s.uid("mg")
    st = "".join(f'<stop offset="{o}" stop-color="#fff" stop-opacity="{a}"/>' for o, a in stops)
    x2, y2 = (0, 1) if vertical else (1, 0)
    s.d(f'<linearGradient id="{g}" x1="0" y1="0" x2="{x2}" y2="{y2}">{st}</linearGradient>'
        f'<mask id="{m}" maskUnits="userSpaceOnUse" x="-400" y="-50" width="{s.w + 800}" height="{s.h + 100}">'
        f'<rect x="-400" y="-50" width="{s.w + 800}" height="{s.h + 100}" fill="url(#{g})"/></mask>')
    return m


def tile(s, x, y, w, h, rx=14, fill=None, stroke=None):
    """A raised inner tile."""
    t = s.t
    return (f'<rect x="{n(x + .5)}" y="{n(y + .5)}" width="{n(w - 1)}" height="{n(h - 1)}" rx="{rx}" '
            f'fill="{fill or t["bg2"]}" stroke="{stroke or t["line"]}"/>')


def clip_rect(s, x, y, w, h, rx=0):
    cid = s.uid("c")
    s.d(f'<clipPath id="{cid}"><rect x="{n(x)}" y="{n(y)}" width="{n(w)}" height="{n(h)}" rx="{rx}"/></clipPath>')
    return cid


def corner_marks(s, inset=14, L=5):
    """Print registration marks in the artboard's corners."""
    x0, y0, x1, y1 = inset, inset, s.w - inset, s.h - inset
    for x, y in ((x0, y0), (x1, y0), (x0, y1), (x1, y1)):
        s.note(x - L, y - L, x + L, y + L)
    return ('<path d="' + "".join(f"M{x - L} {y}H{x + L}M{x} {y - L}V{y + L}" for x, y in
                                  ((x0, y0), (x1, y0), (x0, y1), (x1, y1))) +
            f'" stroke="{s.t["gold"]}" stroke-opacity=".7"/>')
