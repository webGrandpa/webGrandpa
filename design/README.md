# Profile plates

Everything on the profile page is an SVG drawn by the scripts in this folder. Nothing in
`../assets` or `../README.md` is edited by hand.

```bash
python3 -m venv .venv && source .venv/bin/activate     # once; Python 3.11 or newer
pip install -r design/requirements.txt                 # fonttools + brotli, pinned
python3 design/build.py          # all plates (dark + light) and README.md
python3 design/build.py hero     # only the plates whose name starts with "hero"
python3 design/preview.py        # writes ../preview.html — theme and width switches
```

Lines in the build output that start with `!` are warnings: text that does not fit its
column, a tag that fell off a row, a glyph a font lacks. A clean build prints none.

## Files

| File | What it holds |
| --- | --- |
| `build.py` | The plates and, at the bottom, **DATA**: every sentence, project, link and number |
| `kit.py` | Themes, fonts, the fluid SVG document, shared glyphs |
| `scenes.py` | The pictures: the seascape, and one panel per project (a full-size and a phone-size drawing) |
| `fetch_signal.py` | Reads a year of contribution counts into `data/signal.json` |
| `requirements.txt` | The two build dependencies, pinned (the workflow installs from it) |
| `preview.py` | A local page that shows the README the way GitHub lays it out |
| `fonts/` | Instrument Serif, Inter, JetBrains Mono, Noto Serif Georgian, FiraGO — all SIL OFL |

## How a plate works

A plate has no `viewBox`: `width="100%"`, a fixed height in pixels. In an `<img>` that makes
it exactly as wide as GitHub's column, with type at its true size. Inside are two artboards,
a wide one and a narrow one, and a media query that picks between them by the width the image
is drawn at. So one file is the desktop layout in the 846px profile column and the phone
layout at ~308px — and anything in between scales the wide artboard down.

| Placed at | Wide artboard | Narrow artboard | Switches below |
| --- | --- | --- | --- |
| `width="100%"` | 846 | 320 | 601px |
| `width="32%"` (buttons) | 270 | 100 | 203px |

Each plate is written twice in `build.py`, under `# ── wide` and `# ── narrow`. Both
artboards share the plate's height, so the narrow layout decides how tall a plate has to be.

## Rules the plates follow

- **Motion is SMIL only** (`<animate>`, `<animateTransform>`, `<animateMotion>`). A CSS
  `@keyframes` animation inside an SVG image makes Chrome repaint the whole image every frame.
- **Never animate `gradientTransform`** — Safari ignores it. Move a gradient by animating its
  `x1`/`x2` (the name shimmer in the hero does).
- **Turn dashed rings, don't slide them.** Rotating a dashed circle is nearly free; animating
  `stroke-dashoffset` re-strokes it on every frame.
- **The sky keeps clear of words.** Every `text()` records its box on the artboard, and the
  seascape draws its stars last, outside those boxes — so a star never sits on a letter and
  reads as punctuation. Something that is not text can claim room with `s.note(x0, y0, x1, y1)`.
- **Fonts are embedded**, subset to the glyphs each plate uses. A plate makes no network
  requests and looks the same on every machine.

## Changing things

- **Copy, numbers, links** — the DATA section at the bottom of `build.py`.
- **A new project** — every project is the same full-width plate. Copy one of the project
  blocks (`FIXMOB` is a plain one), give it a `visual` — a panel function in `scenes.py` that
  draws for `compact=False` (372×368) and `compact=True` (280×172); `sheet()` there gives it the
  shared frame — and a `detail` (`facts([...])`: three or four lines under the tagline). Then add
  it to `FEATURES`, which sets the order on the page and flips the picture side with `flip=True`.
- **Colours** — `THEMES` in `kit.py`, and only there. Scenes draw with those tokens (gold, ink,
  hairlines and tints of them); a project's own brand colours stay off the page on purpose.

## Signal

`assets/signal-*.svg` is drawn from `data/signal.json`. The workflow in
`.github/workflows/signal.yml` runs once a day: `fetch_signal.py` reads the contribution
calendar, `build.py signal` redraws the plate, and the two are committed only if the numbers
changed (a build is byte-for-byte repeatable, so an unchanged calendar means no commit).

The calendar is read from the public page the profile itself shows, so the plate and the
profile cannot disagree. If that page is unreachable the script asks the GraphQL API with the
workflow's token, and takes the answer only when it matches the calendar already on file;
otherwise it leaves everything as it was and the run fails, so you hear about it.
To refresh by hand:

```bash
python3 design/fetch_signal.py && python3 design/build.py signal
```
