#!/usr/bin/env python3
"""
webGrandpa · profile plates — preview
=====================================
Writes preview.html next to README.md: the README in a GitHub-sized column, with switches for
theme and for the column width (desktop, a narrow window, a phone). Open it in a browser
before pushing — the plates lay themselves out from the width they are given, so what you see
at 308px is what a phone gets.

    python3 design/preview.py && open preview.html
"""
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, ".."))

PAGE = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>webGrandpa README preview</title>
<style>
  /* The plates sit on GitHub's own page colours, so these are those: light first, dark as an override.
     Layout: a sticky bar of two switches, then the README in a column of the chosen width. */
  :root { --page:#ffffff; --box:#d0d7de; --ink:#1f2328; --mute:#59636e; --bar:#f6f8fa; --on:#8E6B38; --onink:#ffffff; color-scheme: light; }
  :root[data-preview="dark"] { --page:#0d1117; --box:#30363d; --ink:#e6edf3; --mute:#8b949e; --bar:#161b22; --on:#C9A878; --onink:#0d0d0c; color-scheme: dark; }
  * { box-sizing: border-box; }
  html, body { margin: 0; background: var(--page); color: var(--ink);
    font: 14px/1.5 -apple-system, BlinkMacSystemFont, "Segoe UI", "Noto Sans", Helvetica, Arial, sans-serif; }
  header { position: sticky; top: 0; z-index: 2; display: flex; flex-wrap: wrap; gap: 8px 16px; align-items: center;
    padding: 10px 16px; background: var(--bar); border-bottom: 1px solid var(--box); }
  header strong { font-weight: 600; }
  header span { color: var(--mute); font-size: 12px; margin-right: auto; font-variant-numeric: tabular-nums; }
  .seg { display: inline-flex; border: 1px solid var(--box); border-radius: 6px; overflow: hidden; }
  .seg button { all: unset; cursor: pointer; padding: 5px 12px; font-size: 12px; color: var(--mute); }
  .seg button + button { border-left: 1px solid var(--box); }
  .seg button[aria-pressed="true"] { background: var(--on); color: var(--onink); font-weight: 600; }
  .seg button:focus-visible { outline: 2px solid var(--on); outline-offset: -2px; }
  main { padding: 24px 16px 64px; }
  .box { width: calc(var(--w) + 50px); max-width: 100%; margin: 0 auto; border: 1px solid var(--box); border-radius: 6px; padding: 24px; }
  .crumb { font: 12px ui-monospace, SFMono-Regular, Menlo, monospace; color: var(--mute); margin-bottom: 16px; }
  .md p { margin: 0 0 16px; }
  .md img { max-width: 100%; vertical-align: middle; border: 0; }
  .md a { color: inherit; }
  @media (max-width: 480px) { main { padding: 16px 8px 48px; } .box { padding: 16px; } }
</style>
</head>
<body style="--w:846px">
<header>
  <strong>README preview</strong>
  <span id="note"></span>
  <div class="seg" role="group" aria-label="Theme">
    <button type="button" data-theme="dark" aria-pressed="false">Dark</button><button type="button" data-theme="light" aria-pressed="false">Light</button>
  </div>
  <div class="seg" role="group" aria-label="Column width">
    <button type="button" data-w="846" aria-pressed="true">Desktop 846</button><button type="button" data-w="700" aria-pressed="false">Window 700</button><button type="button" data-w="308" aria-pressed="false">Phone 308</button>
  </div>
</header>
<main><div class="box"><div class="crumb">webGrandpa / README.md</div><article class="md">
__README__
</article></div></main>
<script>
  const root = document.documentElement, body = document.body, note = document.getElementById('note');
  const press = (b) => b.parentNode.querySelectorAll('button').forEach(x => x.setAttribute('aria-pressed', x === b));
  function apply() {
    const th = root.dataset.preview;
    document.querySelectorAll('img[data-dark]').forEach(i => { const s = i.dataset[th]; if (i.getAttribute('src') !== s) i.setAttribute('src', s); });
    note.textContent = 'column ' + Math.round(document.querySelector('.md').getBoundingClientRect().width) + 'px';
  }
  function theme(th) { root.dataset.preview = th; press(document.querySelector('button[data-theme="' + th + '"]')); apply(); }
  document.querySelectorAll('button[data-theme]').forEach(b => b.addEventListener('click', () => theme(b.dataset.theme)));
  document.querySelectorAll('button[data-w]').forEach(b => b.addEventListener('click', () => {
    body.style.setProperty('--w', b.dataset.w + 'px'); press(b); apply(); }));
  addEventListener('resize', apply);
  // start in the viewer's own theme: the host may set data-theme on the root, otherwise the system decides
  theme(root.dataset.theme || (matchMedia('(prefers-color-scheme: light)').matches ? 'light' : 'dark'));
</script>
</body>
</html>
"""


def readme_html():
    with open(os.path.join(ROOT, "README.md"), encoding="utf-8") as fh:
        text = fh.read()
    text = re.sub(r"<!--.*?-->", "", text, flags=re.S)
    # one <img> per plate, carrying both themes, so the switch above can flip them
    pat = re.compile(r'<picture>\s*<source media="\(prefers-color-scheme: dark\)" srcset="([^"]+)">\s*<img src="([^"]+)"([^>]*)>\s*</picture>')
    return pat.sub(lambda m: f'<img src="{m.group(1)}" data-dark="{m.group(1)}" data-light="{m.group(2)}"{m.group(3)}>', text).strip()


def main():
    out = os.path.join(ROOT, "preview.html")
    with open(out, "w", encoding="utf-8") as fh:
        fh.write(PAGE.replace("__README__", readme_html()))
    print(f"wrote {os.path.relpath(out)}")


if __name__ == "__main__":
    main()
