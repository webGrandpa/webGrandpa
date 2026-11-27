#!/usr/bin/env python3
"""
webGrandpa · profile plates — signal
====================================
Refreshes design/data/signal.json: one year of contribution counts, the numbers behind the
"Signal" plate. Run it, then `python3 design/build.py signal`.

    python3 design/fetch_signal.py            # as the workflow does, once a day

It reads the public contribution calendar — the same one the profile page shows, so the plate
and the profile always agree. If that page cannot be read and GITHUB_TOKEN is set, it asks the
GraphQL API instead, and accepts that answer only if it matches the calendar already on file
(a token that cannot see everything the profile shows would otherwise shrink the numbers).
Nothing is written unless a full, plausible year came back.
"""
import datetime
import json
import os
import re
import sys
import time
import urllib.request

LOGIN = os.environ.get("SIGNAL_LOGIN", "webGrandpa")
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "data", "signal.json")
UA = {"User-Agent": f"{LOGIN}-profile-plates"}


def from_graphql(token):
    query = ("query($login:String!){user(login:$login){contributionsCollection{contributionCalendar{"
             "totalContributions weeks{contributionDays{date contributionCount}}}}}}")
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": query, "variables": {"login": LOGIN}}).encode(),
        headers={**UA, "Authorization": f"bearer {token}", "Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=30) as r:
        body = json.load(r)
    if body.get("errors"):
        raise RuntimeError(body["errors"][0].get("message", "GraphQL error"))
    cal = body["data"]["user"]["contributionsCollection"]["contributionCalendar"]
    days = [[d["date"], d["contributionCount"]] for w in cal["weeks"] for d in w["contributionDays"]]
    return cal["totalContributions"], days


def from_html(tries=3, pause=8):
    req = urllib.request.Request(f"https://github.com/users/{LOGIN}/contributions",
                                 headers={**UA, "X-Requested-With": "XMLHttpRequest"})
    for attempt in range(tries):
        try:
            with urllib.request.urlopen(req, timeout=30) as r:
                page = r.read().decode("utf-8", "replace")
            break
        except OSError:                   # a busy moment on github.com is not worth a failed run
            if attempt == tries - 1:
                raise
            time.sleep(pause * (attempt + 1))
    cells = {m.group(2): m.group(1) for m in
             re.finditer(r'<td[^>]*?data-date="(\d{4}-\d\d-\d\d)"[^>]*?id="([^"]+)"', page)}
    counts = {}
    for m in re.finditer(r'<tool-tip[^>]*?for="([^"]+)"[^>]*>\s*(No|\d+) contributions?', page):
        if m.group(1) in cells:
            counts[cells[m.group(1)]] = 0 if m.group(2) == "No" else int(m.group(2))
    days = sorted([d, n] for d, n in counts.items())
    return sum(n for _, n in days), days


def agrees(old_days, new_days):
    """Do two readings describe the same calendar? Compares the days they share, leaving out the
    newest two (today is still filling in, and yesterday depends on the time zone)."""
    old = {d: n for d, n in old_days}
    shared = [(d, n) for d, n in sorted(new_days)[:-2] if d in old]
    if len(shared) < 60:
        return True                                   # too little overlap to judge
    return sum(old[d] == n for d, n in shared) >= .9 * len(shared)


def main():
    token = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")
    try:
        with open(OUT, encoding="utf-8") as fh:
            stored = json.load(fh)
    except (OSError, ValueError):
        stored = {}
    total = days = source = None
    for name, fetch in (("calendar page", from_html), ("graphql", (lambda: from_graphql(token)) if token else None)):
        if not fetch:
            continue
        try:
            total, days = fetch()
            days.sort()
            if len(days) < 360:
                raise RuntimeError(f"only {len(days)} days")
            if name != "calendar page" and stored.get("days") and not agrees(stored["days"], days):
                raise RuntimeError("does not match the calendar on file")      # the page is the truth; a stand-in must agree with it
            print(f"{name}: {len(days)} days, {total} contributions")
            source = name
            break
        except Exception as e:            # try the next source; never write a half-read year
            print(f"{name} failed: {e}", file=sys.stderr)
            total = days = None
    if not days:
        sys.exit("no contribution data — signal.json left as it was")
    if stored.get("days") == days:
        print("no change since the last run")
        return
    data = {"login": LOGIN, "fetched": datetime.date.today().isoformat(), "source": source, "total": total, "days": days}
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w", encoding="utf-8") as fh:
        json.dump(data, fh, separators=(",", ":"))
    print(f"wrote {os.path.relpath(OUT)}")


if __name__ == "__main__":
    main()
