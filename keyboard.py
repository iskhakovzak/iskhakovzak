"""Draws the open-source projects as a keyboard, a key for each project that accepted my code.

The surface of a key is its GitHub stars, its height is the number of accepted pull requests, AI projects are red.
The keys go down in the order in which the pull requests were accepted.
A project with a free sign in signs.json (from Simple Icons) carries it. The signs belong to their projects.
"""
import json
import re
from itertools import combinations

from draw import ADV, OUT, THEMES, Sheet, called
from iso import LEFT, TOP, Space, path, write

RED, PALE = ("#d92d1a", "#a82214", "#7d180d"), ("#eef1f4", "#bac3cc", "#8f99a4")  # surface, left side, right side
CASE = ("#1a1f26", "#0a0d11", "#050709")
INK, SOFT = "#1f2328", "#59636e"
SIZES = (28, 22, 17, 14, 11.5, 9.5, 8, 7, 6)  # letters come in these sizes only
LEAST = 6500  # stars; smaller projects get a key of this size, or it could not be seen
BEAT = .24  # seconds between two keystrokes
SIGNS = json.loads((OUT / "signs.json").read_text(encoding="utf-8"))  # drawn on a field of 24 by 24
PARTED = {"hyperframes": "hyper\u00adframes"}  # long words that may be divided, and where


def squares(values, heights, x, y, w, h):
    """Squarified treemap: a rectangle for each value, largest first; in every strip the highest key stands at the back."""
    if not values:
        return []
    k = w * h / sum(values)
    short = min(w, h)

    def worst(row):
        s = sum(row) * k
        return max(max(short ** 2 * v * k / s ** 2, s ** 2 / (short ** 2 * v * k)) for v in row)

    n = 1
    while n < len(values) and worst(values[:n + 1]) <= worst(values[:n]):
        n += 1
    thick = sum(values[:n]) * k / short
    out, at = {}, 0
    for i in sorted(range(n), key=lambda i: -heights[i]):
        long = values[i] * k / thick
        out[i] = (x, y + at, thick, long) if w >= h else (x + at, y, long, thick)
        at += long
    rest = (x + thick, y, w - thick, h) if w >= h else (x, y + thick, w, h - thick)
    return [out[i] for i in range(n)] + squares(values[n:], heights[n:], *rest)


def places(projects, *room):
    return squares([max(stars, LEAST) for _, stars, _, _ in projects], [len(times) for *_, times in projects], *room)


def fit(name, wide, high, most=3):
    """The name in one or more lines, and the largest size at which it fits with the stars under it."""
    name = PARTED.get(name, name)
    cuts = [m.start() for m in re.finditer(r"(?<=[a-z])(?=[A-Z])|(?<=[-_./\u00ad])(?=.)", name)]
    best = ([name], 0)
    for n in range(min(len(cuts), most - 1) + 1):
        least = best[1] * 1.2  # one more line has to be worth it
        for chosen in combinations(cuts, n):
            edges = (0, *chosen, len(name))
            lines = [re.sub("\u00ad$", "-", name[a:b]).replace("\u00ad", "") for a, b in zip(edges, edges[1:])]
            if n and min(map(len, lines)) < 3:
                continue
            room = min(wide / (max(map(len, lines)) * ADV), high / (len(lines) * 1.12 + .95))
            size = next((s for s in SIZES if s <= room), 0)
            if size > max(best[1], least - .01):
                best = (lines, size)
    return best


def alone(w, h):
    """Size of the first letter on a key that is too small for the name."""
    return next((s for s in SIZES if s <= min(w, h) * .5), SIZES[-1])


def beside(lines, size, left, base, right, bottom):
    """The largest sign that fits into the lower right corner next to the name and the stars: (x, y, size) or nothing."""
    rows = [(line, size, base + i * size * 1.12) for i, line in enumerate(lines)]
    small = max(6, size * .76)
    rows.append(("999k", small, rows[-1][2] + small * 1.36))
    for large in range(44, 11, -1):
        x, y = right - large, bottom - large
        if all(y > down + tall * .24 or x > left + len(words) * ADV * tall + 3 for words, tall, down in rows) and x > left and y > base - size:
            return x, y, large
    return None


def sign(full, x, y, size, color, matrix):
    """The sign of a project with its upper left corner at x, y of a surface."""
    a, b, c, d, e, f = matrix
    k = size / 24
    return (f'<path fill="{color}" transform="matrix({a * k:.4f} {b * k:.4f} {c * k:.4f} {d * k:.4f} '
            f'{a * x + c * y + e:.1f} {b * x + d * y + f:.1f})" d="{SIGNS[full]}"/>')


def queue(boxes):
    """The boxes from the back to the front."""
    left, out = list(boxes), []
    while left:
        for box in left:
            x, y = box[0] + .01, box[1] + .01
            if not any(b is not box and (b[0] + b[2] <= x and b[1] < box[1] + box[3] or b[1] + b[3] <= y and b[0] < box[0] + box[2])
                       for b in left):
                out.append(box)
                left.remove(box)
                break
    return out


def typing(strokes, depth):
    """The keystrokes: a key goes down and up; the whole piece starts again after a pause."""
    whole = strokes * BEAT + 3
    down, up, end = (v / whole * 100 for v in (.05, .13, .26))
    fade = 1.6 / whole * 100
    return (f".shade{{opacity:0}}@media(prefers-reduced-motion:no-preference){{"
            f".key{{animation:key {whole:.1f}s linear infinite}}.shade{{animation:shade {whole:.1f}s linear infinite}}}}"
            f"@keyframes key{{0%,{end:.2f}%,100%{{transform:none}}{down:.2f}%,{up:.2f}%{{transform:translateY({depth}px)}}}}"
            f"@keyframes shade{{0%,{fade:.2f}%,100%{{opacity:0}}{down:.2f}%,{up:.2f}%{{opacity:.24}}}}")


def pressed(drawing, times):
    """Every stroke of a key is a group of its own around it."""
    for t in times:
        drawing = f'<g class="key" style="animation-delay:{t * BEAT:.2f}s">{drawing}</g>'
    return drawing


def shades(top, times):
    """The key gets darker when it is hit and slowly clears up again."""
    return "".join(f'<path class="shade" style="animation-delay:{t * BEAT:.2f}s" d="{top}"/>' for t in times)


def mark(p, x, y, size, projects):
    """What a red key means; the line ends at x."""
    words = f"{sum(ai for _, _, ai, _ in projects)} AI projects"
    p.text(words, x, y, size, "soft", anchor="end")
    p.box(x - len(words) * ADV * size - size * 1.7, y - size * .82, size, size, "red", 2)


def solid(theme, projects, short):
    """projects: (owner/name, stars, is it an AI project, numbers of its keystrokes), most stars first."""
    p = Sheet(800, theme)
    wide, deep, rim, gap, low, step = 559, 325, 15, 4, 13, 2.8
    board = Space((deep + rim) * .75 ** .5 + 4, 40)
    p.items.append(board.slab(-rim, -rim, wide + 2 * rim, deep + 2 * rim, 24, 22, CASE, edge=' stroke="#3d444d" stroke-width="1"'))
    keys = {(x, y, w - gap, d - gap): project
            for (x, y, w, d), project in zip(places(projects, 0, 0, wide + gap, deep + gap), projects)}
    clips = []
    for n, box in enumerate(queue(keys)):
        (x, y, w, d), (full, stars, ai, times) = box, keys[box]
        name = called(full)
        h = low + step * (len(times) - 1)
        inset = min(3.2, w * .12, d * .12)
        sides, top = board.cap(x, y, w, d, h, RED if ai else PALE, inset=inset, r=min(6, w * .18, d * .18))
        drawing = sides + f'<path fill="url(#{"red" if ai else "pale"})" d="{top}"/>' + shades(top, times)
        pad = 7 if min(w, d) > 62 else 4 if min(w, d) > 52 else 2.5
        lines, size = fit(name, w - 2 * inset - pad * 1.4, d - 2 * inset - pad * 1.6)
        color = "#ffffff" if ai else INK
        if size:
            base = y + inset + pad + size * .74
            for i, line in enumerate(lines):
                drawing += write(p, line, size, "b", color, (*TOP, *board.at(x + inset + pad, base + i * size * 1.12, h)))
            small = max(6, size * .76)
            drawing += write(p, short(stars), small, "r", color if ai else SOFT,
                             (*TOP, *board.at(x + inset + pad, base + (len(lines) - 1) * size * 1.12 + small * 1.36, h)))
            spot = full in SIGNS and beside(lines, size, x + inset + pad, base, x + w - inset - pad, y + d - inset - pad)
            if spot:
                drawing += sign(full, 0, 0, spot[2], color, (*TOP, *board.at(*spot[:2], h)))
        elif full in SIGNS:
            size = min(w, d) * .6
            drawing += sign(full, 0, 0, size, color, (*TOP, *board.at(x + (w - size) / 2, y + (d - size) / 2, h)))
        else:
            size = alone(w, d)
            drawing += write(p, name[0].upper(), size, "b", color, (*TOP, *board.at(x + w / 2, y + d / 2 + size * .36, h)), True)
        if len(times) > 2:
            count = min(18, (h - 9) * .72)
            drawing += write(p, str(len(times)), count, "b", color,
                             (*LEFT, *board.at(x + inset + 3, y + d - inset * .5, h - 3 - count * .74)))
        # a key sinks into the case: what is below its foot stays hidden
        foot = [board.at(*q) for q in ((x, y + d), (x + w, y + d), (x + w, y))]
        above = [(px, py - h - 60) for px, py in (foot[2], board.at(x, y), foot[0])]
        clips.append(f'<clipPath id="k{n}"><path d="{path(foot + above)}"/></clipPath>')
        p.items.append(f'<g clip-path="url(#k{n})">{pressed(drawing, times)}</g>')
    light = "".join(f'<linearGradient id="{name}" x2="0" y2="1"><stop stop-color="{a}"/>'
                    f'<stop offset="1" stop-color="{b}"/></linearGradient>'
                    for name, a, b in (("pale", "#fbfcfd", "#e3e8ed"), ("red", "#e2351f", "#cf2817")))
    p.items.insert(0, f"<defs>{light}{''.join(clips)}</defs>")
    for i, line in enumerate(("size: GitHub stars", "height: accepted pull requests")):
        p.text(line, 796, 24 + 21 * i, 13.5, "soft", anchor="end")
    mark(p, 796, 66, 13.5, projects)
    height = board.at(wide + rim, deep + rim)[1] + 22 + 8
    strokes = sum(len(times) for *_, times in projects)
    p.save(f"projects-{theme}.svg", height, "The open-source projects with my code as the keys of a keyboard", typing(strokes, 6))


def flat(theme, projects, short):
    """The same keyboard from above, for phones."""
    wide, high, rim, gap, lip = 320, 470, 10, 3, 4
    p = Sheet(340, theme)
    p.items.append(f'<rect width="340" height="{high + 2 * rim + 8}" rx="12" fill="{CASE[2]}"/>'
                   f'<rect x=".5" y=".5" width="339" height="{high + 2 * rim - 1}" rx="12" fill="{CASE[0]}" stroke="#3d444d"/>')
    for (x, y, w, h), (full, stars, ai, times) in zip(places(projects, rim, rim, wide + gap, high + gap), projects):
        w, h, name = w - gap, h - gap - lip, called(full)
        r = min(4, w * .2, h * .2)
        p.items.append(f'<rect x="{x:.1f}" y="{y + lip:.1f}" width="{w:.1f}" height="{h:.1f}" rx="{r:.1f}" '
                       f'fill="{"#8f1c10" if ai else "#a9b2bc"}"/>')
        top = (f"M{x + r:.1f} {y:.1f}h{w - 2 * r:.1f}q{r:.1f} 0 {r:.1f} {r:.1f}v{h - 2 * r:.1f}q0 {r:.1f} {-r:.1f} {r:.1f}"
               f"h{2 * r - w:.1f}q{-r:.1f} 0 {-r:.1f} {-r:.1f}v{2 * r - h:.1f}q0 {-r:.1f} {r:.1f} {-r:.1f}z")
        drawing = f'<path fill="{"#d92d1a" if ai else "#eef1f4"}" d="{top}"/>' + shades(top, times)
        pad = 7 if min(w, h) > 50 else 4 if min(w, h) > 34 else 2.5
        lines, size = fit(name, w - pad * 1.4, h - pad * 1.6)
        color, first = "on" if ai else "name", len(p.items)
        if size:
            for i, line in enumerate(lines):
                p.text(line, x + pad, y + pad + size * (.74 + 1.12 * i), size, color, "b")
            small = max(6, size * .76)
            p.text(short(stars), x + pad, y + pad + size * (.74 + 1.12 * (len(lines) - 1)) + small * 1.36, small,
                   color if ai else "stars")
            spot = full in SIGNS and beside(lines, size, x + pad, y + pad + size * .74, x + w - pad, y + h - pad)
            if spot:
                p.items.append(sign(full, *spot, p.c[color], (1, 0, 0, 1, 0, 0)))
        elif full in SIGNS:
            size = min(w, h) * .6
            p.items.append(sign(full, x + (w - size) / 2, y + (h - size) / 2, size, p.c[color], (1, 0, 0, 1, 0, 0)))
        else:
            size = alone(w, h)
            p.text(name[0].upper(), x + w / 2, y + h / 2 + size * .36, size, color, "b", "middle")
        drawing += "".join(p.items[first:])
        del p.items[first:]
        p.items.append(pressed(drawing, times))
    y = high + 2 * rim + 28
    p.text("size: GitHub stars", 1, y, 11.5, "soft")
    mark(p, 339, y, 11.5, projects)
    strokes = sum(len(times) for *_, times in projects)
    p.save(f"projects-phone-{theme}.svg", y + 8, "The open-source projects with my code as the keys of a keyboard", typing(strokes, 3))


def everything(projects, short):
    for theme in THEMES:
        solid(theme, projects, short)
        flat(theme, projects, short)
