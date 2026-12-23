#!/usr/bin/env python3
"""Draws the profile pictures in assets/ (dark and light). Run: python3 build.py"""
import datetime, json, math, os, random, re, urllib.request
from html import escape
from pathlib import Path

OUT = Path(__file__).parent / "assets"
W = 846
USER = "s4yush"
FONT = "ui-monospace,SFMono-Regular,'SF Mono',Menlo,Consolas,'Liberation Mono',monospace"

THEMES = {
    "dark": dict(bg="#0f0506", line="#3b1214", cell="#1d0a0b", card="#1a0809", ink="#ffe9e7", dim="#c08a86",
                 red="#ff3b30", ramp=["#2a0c0d", "#4d1113", "#7d171a", "#b32222", "#e8342c", "#ff8177"], black="#ffffff"),
    "light": dict(bg="#fff8f7", line="#f3c9c5", cell="#fdebe9", card="#ffffff", ink="#2b0a0a", dim="#8a4a46",
                  red="#d81f1a", ramp=["#fbd9d5", "#f6b3ac", "#ee8379", "#e0483f", "#b81a18", "#6f0d10"], black="#1a1a1a"),
}

LETTERS = {
    "S": ["01111", "10000", "10000", "01110", "00001", "00001", "11110"],
    "U": ["10001", "10001", "10001", "10001", "10001", "10001", "01110"],
    "Y": ["10001", "10001", "01010", "00100", "00100", "00100", "00100"],
    "A": ["01110", "10001", "10001", "11111", "10001", "10001", "10001"],
    "H": ["10001", "10001", "10001", "11111", "10001", "10001", "10001"],
}

# Newest first. The codes are real commits, except the first and last rows.
LOG = [
    ("now", "learning DSA and building my logic", "2026"),
    ("efaf00c", "started CodeSphere, a coding practice site", "Dec 2026"),
    ("61b195c", "built a macOS desktop that runs in the browser", "Oct 2026"),
    ("1styear", "init: B.Tech CSE, first year", "2026"),
]

STACK = [
    ("c", "C", "#7a8fd6"), ("python", "Python", "#4b8bbe"), ("javascript", "JavaScript", "#f7df1e"),
    ("typescript", "TypeScript", "#3178c6"), ("react", "React", "#39c5e8"), ("go", "Go", "#00add8"),
    ("postgresql", "PostgreSQL", "#5a86c4"), ("git", "Git", "#f05032"),
]

CSS = """text{font-family:%s}
.in{animation:in .5s ease-out both}@keyframes in{from{opacity:0}}
.tw{animation:tw 4s ease-in-out infinite}@keyframes tw{50%%{opacity:.55}}
.hit{animation:hit 6s ease-in-out infinite both}@keyframes hit{0%%,14%%,100%%{opacity:0}5%%{opacity:1}}
.wave{animation:wave 9s linear infinite both}@keyframes wave{0%%,8%%,100%%{opacity:0}3%%{opacity:.75}}
.up{transform-box:fill-box;transform-origin:50%% 100%%;animation:up 12s ease-out infinite both}@keyframes up{0%%{transform:scaleY(0)}7%%,100%%{transform:none}}
.grow{transform-box:fill-box;transform-origin:0 50%%;animation:grow 12s ease-out infinite both}@keyframes grow{0%%{transform:scaleX(0)}8%%,100%%{transform:none}}
.cur{animation:cur 1.1s steps(1) infinite}@keyframes cur{50%%{opacity:0}}
@media(prefers-reduced-motion:reduce){*{animation:none!important}.hit,.wave{opacity:0}}""" % FONT


def rect(x, y, w, h, fill, r=2, cls="", delay=None, extra=""):
    c = f' class="{cls}"' if cls else ""
    d = f' style="animation-delay:{delay:.2f}s"' if delay is not None else ""
    return f'<rect x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" rx="{r}" fill="{fill}"{c}{d}{extra}/>'


def text(x, y, s, fill, size=16, weight=400, anchor="start", cls="", delay=None):
    c = f' class="{cls}"' if cls else ""
    d = f' style="animation-delay:{delay:.2f}s"' if delay is not None else ""
    return (f'<text x="{x:g}" y="{y:g}" fill="{fill}" font-size="{size}" font-weight="{weight}" '
            f'text-anchor="{anchor}"{c}{d}>{escape(s)}</text>')


def page(w, h, t, body, title):
    frame = rect(.5, .5, w - 1, h - 1, t["bg"], 12, extra=f' stroke="{t["line"]}"')
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img">'
            f'<title>{escape(title)}</title><style>{CSS}</style>{frame}{"".join(body)}</svg>')


def coder(n=36):
    """A hooded coder behind a laptop: brightness 0-5 per square, None for empty."""
    rnd = random.Random(7)
    inside = lambda x, y, cx, cy, rx, ry: ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2
    mid, grid = (n - 1) / 2, {}
    for y in range(n):
        for x in range(n):
            hood, body = inside(x, y, mid, 14, 11.5, 13.5), inside(x, y, mid, 37, 17.5, 14)
            face = inside(x, y, mid, 16, 7.4, 8.6)
            v = None
            if body < 1:
                v = 1.7 + (mid - x) / 14 + (1.2 if body > .84 else 0)
            if hood < 1:
                v = 2.3 + (mid - x) / 9 + (1.3 if hood > .8 else 0) - (.9 if face < 1.35 else 0)
            if face < 1:
                v = .3 + max(0, (y - 17) / 6)
            if v is not None:
                v += rnd.uniform(-.45, .45)
            if 13 <= y <= 16 and (12 <= x <= 16 or 19 <= x <= 23):          # glasses
                v = 5 if y in (13, 16) or x in (12, 16, 19, 23) else 3.4
            if y == 14 and x in (17, 18):
                v = 5
            if 25 <= y <= 34 and 6 <= x <= 29:                                # laptop lid
                v = 4 if y == 25 or x in (6, 29) else 1
            if y == 35 and 3 <= x <= 32:
                v = 5
            grid[x, y] = v
    for gy, row in enumerate(["00100001000100", "01000010000010", "10000010000001", "01000100000010", "00100100000100"]):
        for gx, on in enumerate(row):
            if on == "1":
                grid[11 + gx, 28 + gy] = 5
    return {k: max(0, min(5, round(v))) for k, v in grid.items() if v is not None}


def hero(t):
    H, b = 300, []
    b.append(f'<defs><pattern id="g" width="15" height="15" patternUnits="userSpaceOnUse" x="284" y="52">'
             f'{rect(0, 0, 13, 13, t["cell"])}</pattern></defs>')
    b.append(rect(284, 52, 538, 133, "url(#g)", 0))
    b.append(rect(24, 24, 238, 252, t["card"], 8, extra=f' stroke="{t["line"]}"'))
    rnd = random.Random(3)
    for (x, y), v in coder().items():
        # Built from the bottom up, like blocks landing.
        b.append(rect(29 + x * 6.35, 36 + y * 6.35, 5.4, 5.4, t["ramp"][v], 1, "in", (35 - y) * .035 + rnd.random() * .35))
    col = 0
    for ch in "SUYASH":
        for ry, row in enumerate(LETTERS[ch]):
            for rx, on in enumerate(row):
                if on == "1":
                    x, y = 284 + (col + rx) * 15, 67 + ry * 15
                    shade = rnd.choice([t["ramp"][4]] * 4 + [t["ramp"][3], t["ramp"][5]])
                    b.append(f'<g class="in" style="animation-delay:{.4 + (col + rx) * .06 + ry * .02:.2f}s">'
                             + rect(x, y, 13, 13, shade, 2, "tw" if rnd.random() < .4 else "", rnd.random() * 4) + "</g>")
        col += 6
    b.append(text(284, 222, "Into DSA and logic building", t["ink"], 19, 700, cls="in", delay=2.2))
    b.append(text(284, 246, "First-year B.Tech CSE student", t["ink"], 19, 700, cls="in", delay=2.4))
    b.append(rect(624, 231, 10, 18, t["red"], 1, "cur"))
    b.append(rect(284, 262, 11, 11, t["red"]))
    b.append(text(303, 273, "Suyash Singh", t["dim"], 15, cls="in", delay=2.7))
    return page(W, H, t, b, "Suyash Singh, first-year B.Tech CSE student into DSA and logic building")


def head(t, name, cmd):
    return [rect(24, 25, 12, 12, t["red"]), text(46, 37, name, t["ink"], 18, 700),
            text(46 + len(name) * 10.9 + 14, 37, cmd, t["dim"], 15)]


def about(t):
    b, y0, step = head(t, "about", "git log --graph"), 78, 38
    b.append(rect(40, y0 - 5, 2, step * (len(LOG) - 1), t["red"], 0))
    for i, (sha, msg, when) in enumerate(LOG):
        y = y0 + i * step
        b.append(rect(34, y - 12, 14, 14, t["bg"] if i == 0 else t["red"], 3, extra=f' stroke="{t["red"]}" stroke-width="2"'))
        b.append(rect(28, y - 18, 26, 26, "none", 6, "hit", i * .45, f' stroke="{t["red"]}" stroke-width="2"'))
        b.append(text(70, y, sha, t["red"], 16, 700 if i == 0 else 400))
        b.append(text(152, y, msg, t["ink"], 16, 600))
        b.append(text(W - 24, y, when, t["dim"], 14, anchor="end"))
    return page(W, y0 + step * (len(LOG) - 1) + 30, t, b, "About: " + "; ".join(m for _, m, _ in LOG))


def stack(t):
    b = head(t, "stack", f"ls ~/stack | wc -l  {len(STACK)}")
    gap, cols = 10, 8
    cw, ch = (W - 48 - gap * (cols - 1)) / cols, 96
    for i, (icon, label, color) in enumerate(STACK):
        x, y = 24 + i % cols * (cw + gap), 58 + i // cols * (ch + gap)
        path = re.search(r'<path d="([^"]+)"', (OUT / "icons" / f"{icon}.svg").read_text()).group(1)
        b.append(rect(x, y, cw, ch, t["card"], 8, extra=f' stroke="{t["line"]}"'))
        b.append(rect(x, y, cw, ch, "none", 8, "hit", (i % cols + i // cols) * .3, f' stroke="{t["red"]}" stroke-width="2"'))
        b.append(f'<path transform="translate({x + cw / 2 - 17:g} {y + 17:g}) scale(1.417)" fill="{color or t["black"]}" d="{path}"/>')
        b.append(text(x + cw / 2, y + 78, label, t["ink"], 13.5, 600, "middle"))
    return page(W, 58 + ch + 24, t, b, "Stack: " + ", ".join(s[1] for s in STACK))


def get(url):
    req = urllib.request.Request(url, headers={"User-Agent": "profile-readme"})
    if url.startswith("https://api.github.com/") and os.environ.get("GITHUB_TOKEN"):
        req.add_header("Authorization", "Bearer " + os.environ["GITHUB_TOKEN"])
    return urllib.request.urlopen(req, timeout=30).read().decode()


def github():
    """Contribution days of the last year and the public profile numbers."""
    html = get(f"https://github.com/users/{USER}/contributions")
    tips = dict(re.findall(r'<tool-tip[^>]*\bfor="([^"]+)"[^>]*>\s*([^<]*)', html))
    days = []
    for cell in re.findall(r"<td[^>]*data-date[^>]*>", html):
        at = dict(re.findall(r'([\w-]+)="([^"]*)"', cell))
        n = re.match(r"[\d,]+", tips.get(at["id"], ""))
        days.append((datetime.date.fromisoformat(at["data-date"]), int(at["data-level"]), int(n[0].replace(",", "")) if n else 0))
    if len(days) < 300:
        raise SystemExit("GitHub's contribution page has changed, keeping the old pictures")
    days.sort()
    best = run = 0
    for _, _, n in days:
        run = run + 1 if n else 0
        best = max(best, run)
    user = json.loads(get(f"https://api.github.com/users/{USER}"))
    repos = json.loads(get(f"https://api.github.com/users/{USER}/repos?per_page=100"))
    return days, [
        ("Contributions", sum(d[2] for d in days), (1, 100, 500)), ("Best day", max(d[2] for d in days), (1, 10, 25)),
        ("Active days", sum(1 for d in days if d[2]), (1, 30, 120)), ("Best streak", best, (1, 7, 30)),
        ("Repositories", user["public_repos"], (1, 10, 30)), ("Stars", sum(r["stargazers_count"] for r in repos), (1, 16, 100)),
        ("Followers", user["followers"], (1, 20, 100)),
    ]


def code():
    """Bytes per language and commits per hour (India time) over my own public repos."""
    langs, hours = {}, [0] * 24
    ist = datetime.timezone(datetime.timedelta(hours=5, minutes=30))
    for r in json.loads(get(f"https://api.github.com/users/{USER}/repos?per_page=100")):
        if r["fork"] or not r["size"]:
            continue
        for k, v in json.loads(get(r["languages_url"])).items():
            langs[k] = langs.get(k, 0) + v
        for c in json.loads(get(f"https://api.github.com/repos/{r['full_name']}/commits?per_page=100")):
            if (c["author"] or {}).get("login") != USER:
                continue
            when = datetime.datetime.fromisoformat(c["commit"]["author"]["date"].replace("Z", "+00:00"))
            hours[when.astimezone(ist).hour] += 1
    return langs, hours


def city(t, days, ox, oy, dx=17.5, dy=8.75, weeks=16):
    """The last weeks as buildings: one block per day, taller means more contributions."""
    end = days[-1][0]
    start = end - datetime.timedelta(days=(end.weekday() + 1) % 7 + 7 * (weeks - 1))
    recent = [d for d in days if d[0] >= start]
    top, b, label = max(max(d[2] for d in recent), 1), [], None
    shape = lambda pts, fill: f'<path d="M{" ".join(f"{x:.1f},{y:.1f}" for x, y in pts)}z" fill="{fill}"/>'
    r = t["ramp"]
    order = sorted(recent, key=lambda d: sum(divmod((d[0] - start).days, 7)))
    for d, level, n in order:
        w, k = divmod((d - start).days, 7)
        x, y, a, c = ox + (w - k) * dx, oy + (w + k) * dy, dx - 1.5, dy - .75
        h = 12 + 88 * n / top if n else 3
        roof = [(x, y - c - h), (x + a, y - h), (x, y + c - h), (x - a, y - h)]
        left = [(x - a, y - h), (x, y + c - h), (x, y + c), (x - a, y)]
        right = [(x + a, y - h), (x, y + c - h), (x, y + c), (x + a, y)]
        if n:
            tones = (r[5], r[4], r[2]) if t is THEMES["dark"] else (r[2], r[3], r[4])
        else:
            tones = (r[0], t["cell"], t["cell"]) if t is THEMES["dark"] else (t["cell"], r[0], r[0])
        faces = shape(left, tones[1]) + shape(right, tones[2]) + shape(roof, tones[0])
        if n:                                               # floor tile, seen while the block grows
            b.append(shape([(x, y - c), (x + a, y), (x, y + c), (x - a, y)], r[0] if t is THEMES["dark"] else t["cell"]))
        b.append(f'<g class="up" style="animation-delay:{(w + k) * .07:.2f}s">{faces}</g>' if n else faces)
        if n == top:
            label = (x, y - h - c - 9, f"{n} on {d.strftime('%b')} {d.day}")
    if label:
        b.append(text(*label, t["ink"], 14, 700, "middle"))
    return b


def metrics(t, days, langs, hours):
    b = head(t, "metrics", "from my public repos")
    b.append(text(24, 76, "Last 16 weeks, one block per day", t["ink"], 15, 600))
    b += city(t, days, 147, 172)
    x, w = 482, W - 24 - 482
    b.append(text(x, 76, "Code by language", t["ink"], 15, 600))
    total, rows = sum(langs.values()), sorted(langs.items(), key=lambda kv: -kv[1])
    rows = rows[:4] + ([("Other", sum(v for _, v in rows[4:]))] if len(rows) > 4 else [])
    for i, (name, v) in enumerate(rows):
        y, share = 92 + i * 25, v / total
        b.append(text(x, y + 12, name, t["dim"], 14))
        b.append(rect(x + 100, y + 1, w - 150, 13, t["cell"], 3))
        b.append(rect(x + 100, y + 1, max(3, (w - 150) * share), 13, t["ramp"][4 if t is THEMES["dark"] else 3], 3, "grow", i * .15))
        b.append(text(W - 24, y + 12, f"{share:.0%}" if share >= .01 else "<1%", t["ink"], 14, 600, "end"))
    peak, base, step = max(max(hours), 1), 338, w / 24
    b.append(text(x, 250, f"Latest {sum(hours)} commits by hour, India time", t["ink"], 15, 600))
    b.append(rect(x, base + 1, w, 1, t["line"], 0))
    for h, n in enumerate(hours):
        size = 52 * n / peak
        if n:
            b.append(rect(x + h * step + 1, base - size, step - 2, size, t["ramp"][4 if t is THEMES["dark"] else 3], 3, "up", h * .05))
        if n == peak and hours.index(n) == h:
            b.append(text(x + (h + .5) * step, base - size - 6, str(n), t["ink"], 13, 700, "middle"))
    for h, s in ((0, "12am"), (6, "6am"), (12, "12pm"), (18, "6pm")):
        b.append(text(x + h * step + 1, base + 19, s, t["dim"], 13))
    return page(W, 380, t, b, f"Metrics: {', '.join(f'{k} {v / total:.0%}' for k, v in rows)}")


def contributions(t, days):
    total, active = sum(d[2] for d in days), sum(1 for d in days if d[2])
    b = head(t, "contributions", f"{total} in the last year, {active} active days")
    start, month = days[0][0], None
    start -= datetime.timedelta(days=(start.weekday() + 1) % 7)          # weeks start on Sunday
    pitch = (W - 48) / ((days[-1][0] - start).days // 7 + 1)
    for d, level, n in days:
        week, dow = divmod((d - start).days, 7)
        x, y = 24 + week * pitch, 82 + dow * pitch
        if dow == 0 and d.month != month:
            if d.day <= 7:
                b.append(text(x, 72, d.strftime("%b"), t["dim"], 13))
            month = d.month
        if level:
            b.append(rect(x, y, pitch - 2.5, pitch - 2.5, t["ramp"][level + 1], 2.5, "tw", week * .11 + dow * .2))
        else:
            b.append(rect(x, y, pitch - 2.5, pitch - 2.5, t["cell"], 2.5))
            b.append(rect(x, y, pitch - 2.5, pitch - 2.5, t["ramp"][2], 2.5, "wave", round(week * .07 + dow * .03, 2)))
    return page(W, round(82 + 7 * pitch + 22), t, b, f"{total} contributions in the last year")


CUP = ["..#######..", "###+#####-#", "#.#+#####-#", "#.#+#####-#", ".##+#####-.", "...#####-..", "....###-...",
       ".....#.....", ".....#.....", "...#####...", "..#######.."]


def trophies(t, stats):
    b = head(t, "trophies", "bronze, silver and gold, from my GitHub numbers")
    won = [(n, v, sum(v >= x for x in lv)) for n, v, lv in stats if v >= lv[0]]
    gap = 10
    cw = (W - 48 - gap * (len(won) - 1)) / len(won)
    dark = t is THEMES["dark"]
    metal = {1: ("#e07b4c", "#ffb48f", "#9c4526"), 2: ("#c3c9d4", "#ffffff", "#7f8794"), 3: ("#f5b921", "#ffe38a", "#a87408")}
    if not dark:
        metal = {1: ("#c9622f", "#ee9b70", "#8a3b18"), 2: ("#949cab", "#c5cbd6", "#626a78"), 3: ("#dc9a06", "#f9cb4f", "#946203")}
    for i, (name, value, level) in enumerate(won):
        x = 24 + i * (cw + gap)
        b.append(rect(x, 58, cw, 150, t["card"], 8, extra=f' stroke="{t["line"]}"'))
        b.append(rect(x, 58, cw, 150, "none", 8, "hit", i * .4, f' stroke="{metal[level][0]}" stroke-width="2"'))
        for r, row in enumerate(CUP):
            for c, ch in enumerate(row):
                if ch != ".":
                    b.append(rect(x + cw / 2 - 33 + c * 6, 73 + r * 6, 5, 5, metal[level]["#+-".index(ch)], 1,
                                  "tw" if ch == "+" else "", i * .4 if ch == "+" else None))
        b.append(text(x + cw / 2, 170, f"{value:,}", t["ink"], 23, 700, "middle"))
        b.append(text(x + cw / 2, 193, name, t["dim"], 13, 600, "middle"))
    return page(W, 232, t, b, "Trophies: " + ", ".join(f"{n} {v}" for n, v, _ in won))


def project(t, name, lines, tags, art, shift=0):
    b = [f'<clipPath id="c"><path d="M1 13a12 12 0 0 1 12-12h390a12 12 0 0 1 12 12v139H1z"/></clipPath>',
         f'<g clip-path="url(#c)">{rect(0, 0, 416, 152, t["card"], 0)}{"".join(art(t))}</g>', rect(1, 152, 414, 1, t["line"], 0)]
    b += [rect(22, 177, 12, 12, t["red"]), text(44, 190, name, t["ink"], 20, 700)]
    b += [text(22, 220 + i * 23, s, t["ink"], 15) for i, s in enumerate(lines)]
    b.append(text(22, 276, tags, t["red"], 14, 600))
    svg = page(416, 298, t, b, f"{name}: {' '.join(lines)}")
    return svg.replace('viewBox="0 0 416 298" width="416"', f'viewBox="{shift} 0 423 298" width="423"')


def art_code(t):
    """An editor whose lines are written in squares, with a passed-tests column."""
    b = []
    code = ["4444.55555.22", "..333.4444", "....555.33333.4", "....2222.444", "..333.55", "4444"]
    for r, line in enumerate(code):
        for c, v in enumerate(line):
            if v != ".":
                b.append(rect(28 + c * 15, 28 + r * 17, 12, 12, t["ramp"][int(v)], 2, "tw", (r * 12 + c) * .07))
    tick = ["0000001", "0000011", "1000110", "1101100", "0111000", "0010000"]
    for y, row in enumerate(tick):
        for x, on in enumerate(row):
            b.append(rect(288 + x * 15, 28 + y * 17, 12, 12, t["ramp"][4] if on == "1" else t["cell"], 2))
    return b


def art_mac(t):
    """A small desktop: menu bar, two windows and a dock."""
    r, b = t["ramp"], []
    for y in range(9):
        for x in range(25):
            wave = math.sin(x / 4 + y / 2.4) + math.cos(x / 7 - y / 3)
            b.append(rect(8 + x * 16.1, 6 + y * 16.1, 14, 14, r[max(0, min(2, round(wave + .6)))], 2, "tw", (x + y) * .16))
    b.append(rect(0, 0, 416, 14, t["bg"], 0))
    for x, y, w, h in ((52, 30, 170, 78), (190, 44, 172, 70)):
        b.append(rect(x, y, w, h, t["bg"], 7, extra=f' stroke="{r[4]}" stroke-width="1.5"'))
        b += [rect(x + 9 + i * 12, y + 8, 8, 8, r[5 - i], 4) for i in range(3)]
        b += [rect(x + 10, y + 28 + i * 13, w * f, 6, r[3 - i], 3) for i, f in enumerate((.72, .5, .62))]
    b.append(rect(112, 122, 192, 25, t["bg"], 8, extra=f' stroke="{t["line"]}"'))
    b += [rect(119 + i * 26, 126, 17, 17, r[[4, 3, 5, 4, 2, 5, 3][i]], 5) for i in range(7)]
    return b


DAYS, STATS = github()
LANGS, HOURS = code()
for name, t in THEMES.items():
    pics = {
        "hero": hero(t), "about": about(t), "stack": stack(t),
        "contributions": contributions(t, DAYS), "trophies": trophies(t, STATS),
        "metrics": metrics(t, DAYS, LANGS, HOURS),
        "codesphere": project(t, "CodeSphere", ["LeetCode-style practice in 7 languages,", "with a roadmap and timed mock tests"],
                              "Go · React · PostgreSQL · Docker", art_code),
        "macos": project(t, "macOS Portfolio", ["A macOS desktop in your browser, with", "a dock, windows and working apps"],
                         "React · TypeScript · Vite · Zustand", art_mac, -7),
    }
    for key, svg in pics.items():
        (OUT / f"{key}-{name}.svg").write_text(svg)
        print(f"{key}-{name}.svg", len(svg) // 1024, "KB")
