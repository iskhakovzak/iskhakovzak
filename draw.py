"""Draws the pictures of the profile page. update.py calls it with fresh numbers."""
import json
import re
from html import escape
from itertools import groupby
from pathlib import Path

OUT = Path(__file__).with_name("assets")
GLYPHS = json.loads((OUT / "glyphs.json").read_text(encoding="utf-8"))
ADV = 1200 / 2048  # width of every letter at size 1
THEMES = {
    "light": dict(ink="#1f2328", soft="#59636e", line="#afb8c1", pen="#d92d1a",
                  face="#1f2328", side="#8c959f", code="#ffffff7a", own="#ff8a78"),
    "dark": dict(ink="#e6edf3", soft="#9198a1", line="#59636e", pen="#f4503d",
                 face="#e6edf3", side="#6e7781", code="#0d1117b0", own="#d92d1a"),
}
# the filled blocks look the same in both themes
for colors in THEMES.values():
    colors.update(red="#d92d1a", redside="#8f1c10", on="#ffffff", tile="#e8ecf0", tileside="#b4bdc6",
                  name="#1f2328", stars="#59636e")


class Sheet:
    def __init__(self, width, theme):
        self.w, self.c, self.items, self.used = width, THEMES[theme], [], {}

    def text(self, string, x, y, size, color="ink", weight="r", anchor="start"):
        """Write a line whose baseline starts, is centred or ends at x."""
        x -= {"start": 0, "middle": .5, "end": 1}[anchor] * len(string) * ADV * size
        uses = []
        for i, ch in enumerate(string):
            if ch != " ":
                key = f"{weight}{ord(ch)}"
                self.used[key] = GLYPHS[weight][ch]
                uses.append(f'<use href="#{key}" x="{i * ADV * 100:.1f}"/>')
        self.items.append(f'<g fill="{self.c[color]}" transform="translate({x:.1f} {y:.1f}) scale({size / 100:g})">'
                          f'{"".join(uses)}</g>')

    def line(self, d, width=1.5, color="line"):
        self.items.append(f'<path fill="none" stroke="{self.c[color]}" stroke-width="{width}" '
                          f'stroke-linecap="round" stroke-linejoin="round" d="{d}"/>')

    def box(self, x, y, w, h, color, radius=4):
        self.items.append(f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="{radius}" '
                          f'fill="{self.c[color]}"/>')

    def key(self, x, y, w, h, color, lip, radius=4):
        """A raised block: its lower edge is in the shade."""
        self.box(x, y, w, h, color + "side", radius)
        self.box(x, y, w, h - lip, color, radius)

    def save(self, name, height, title, css=""):
        defs = "".join(f'<path id="{k}" d="{d}"/>' for k, d in sorted(self.used.items()))
        (OUT / name).write_text(
            f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {self.w} {height:.0f}" role="img">'
            f'<title>{title}</title>{css and f"<style>{css}</style>"}<defs>{defs}</defs>{"".join(self.items)}</svg>\n',
            encoding="utf-8", newline="\n")


def lines_of_code(code, across):
    """The code of all pull requests as lines of one length; the name of the project stands before its code."""
    stream = [(ch, own) for key, text in code.items() if text
              for part, own in ((f"{key.split('/')[1]}  ", True), (text + "  ", False)) for ch in part]
    lines = []
    for at in range(0, len(stream) - across + 1, across):
        line = ""
        for own, group in groupby(stream[at:at + across], key=lambda pair: pair[1]):
            part = escape("".join(ch for ch, _ in group))
            line += f'<tspan class="own">{part}</tspan>' if own else part
        lines.append(line)
    return lines


def header(theme, phone, stars, projects, waiting, code):
    """The name; its letters are windows, and the accepted code runs behind them.

    It moves line by line: a smooth run would redraw thousands of letters 60 times a second.
    """
    width = 340 if phone else 800
    p = Sheet(width, theme)
    size = width / 5 / ADV
    step, base = width / 5, size * .725
    # the code: small letters of the system, stretched to one width everywhere
    small, high = (4.6, 5.4) if phone else (7.4, 8.6)
    lines = lines_of_code(code, round(width / small / ADV))
    rows = int(base / high) + 2
    tall = len(lines) * high
    again = lines + lines[:rows]
    text = "".join(f'<text y="{(i + 1) * high:.1f}" textLength="{width}">{line}</text>' for i, line in enumerate(again))
    letters = "".join(f'<path transform="translate({i * step:.1f} {base:.1f}) scale({size / 100:.4f})" d="{GLYPHS["b"][ch]}"/>'
                      for i, ch in enumerate("WS_ZR") if ch != "_")
    thick = size * .055
    solid = "".join(f'<use href="#face" y="{thick * k / 24:.2f}"/>' for k in range(24, 0, -1))
    p.items.append(f'<g fill="{p.c["side"]}">{solid}</g><use href="#face" fill="{p.c["face"]}"/>'
                   f'<g clip-path="url(#name)"><g class="code">{text}</g></g>')
    bar = size * .095
    left = 2 * step + step * .05
    p.items.append(f'<rect x="{left:.1f}" y="{base - bar / 2:.1f}" width="{step * .9:.1f}" height="{bar / 2 + thick:.1f}" '
                   f'fill="#8f1c10"/><rect class="bar" x="{left:.1f}" y="{base - bar:.1f}" width="{step * .9:.1f}" '
                   f'height="{bar:.1f}" fill="{p.c["red"]}"/>')
    base += thick
    css = f"""text{{font:700 {small}px ui-monospace,"Cascadia Mono",Consolas,Menlo,"DejaVu Sans Mono",monospace;white-space:pre;fill:{p.c["code"]}}}
.own{{fill:{p.c["own"]}}}
@media(prefers-reduced-motion:no-preference){{.code{{animation:run {len(lines) * .8:.0f}s steps({len(lines)}) infinite}}
.bar{{animation:press 4.8s steps(1) infinite}}}}
@keyframes run{{to{{transform:translateY(-{tall:.1f}px)}}}}
@keyframes press{{0%,9%,18%,100%{{transform:none}}4%,13%{{transform:translateY({thick * .8:.1f}px)}}}}"""
    count = len(code)
    facts = ((stars, "stars on projects", "with my code"), (projects, "projects accepted", "my pull requests"),
             (waiting, "pull requests", "in review now"))
    about = ("9 years in software, 5 in AI", "ChatGPT beta tester since 2022")
    if phone:
        for i, line in enumerate(("The letters are made of code from", f"my {count} accepted pull requests.")):
            p.text(line, 1, base + 23 + i * 16, 11.5, "soft")
        base += 52
        p.text("Senior Software Engineer", 1, base + 34, 16.5, weight="b")
        p.text("AI Expert", 1, base + 56, 16.5, "pen", weight="b")
        for i, line in enumerate(about):
            p.text(line, 1, base + 78 + i * 16, 11.5, "soft")
        y = base + 144
        for x, (value, *words) in zip((1, 118, 236), facts):
            p.text(value, x, y, 28, weight="b")
            for j, word in enumerate(words):
                p.text(word, x, y + 19 + 14 * j, 10.5, "soft")
        height = y + 42
    else:
        p.text(f"The letters are made of code from my {count} accepted pull requests.", 4, base + 31, 13, "soft")
        # one grid: the numbers stand under the left edges of _ Z R, as tall as the two lines of the title
        y = base + 116
        p.text("Senior Software Engineer", 4, y - 25, 21, weight="b")
        p.text("AI Expert", 4, y, 21, "pen", weight="b")
        for i, line in enumerate(about):
            p.text(line, 4, y + 25 + 18 * i, 13, "soft")
        for x, (value, *words) in zip((327, 497, 657), facts):
            p.text(value, x - 3, y, 56, weight="b")
            for j, word in enumerate(words):
                p.text(word, x, y + 25 + 18 * j, 13, "soft")
        height = y + 54
    p.items.insert(0, f'<defs><g id="face">{letters}</g></defs><clipPath id="name">{letters}</clipPath>')
    p.save(f"header{'-phone' if phone else ''}-{theme}.svg", height, "WS_ZR", css)


CHANNELS = ["Telegram", "WhatsApp", "Instagram", "Phone call"]
TOOLS = ["Free slots", "Booking", "Lead in CRM", "Payment link"]
STEPS = ["reads the conversation", "searches company knowledge", "works through its tools"]
ENDS = [("Answers", "in the client's language"), ("Asks for approval", "before spending or posting"),
        ("Hands over", "to a person when needed")]


def curve(p, x1, y1, x2, y2, upright=False, start=0):
    """A connection; the message that runs along it sets off after so many seconds."""
    m = (y1 + y2) / 2 if upright else (x1 + x2) / 2
    d = f"M{x1:.1f} {y1:.1f}C" + (f"{x1:.1f} {m:.1f} {x2:.1f} {m:.1f}" if upright else f"{m:.1f} {y1:.1f} {m:.1f} {y2:.1f}")
    d += f" {x2:.1f} {y2:.1f}"
    p.line(d)
    p.items.append(f'<path class="run" style="animation-delay:{start:.2f}s" pathLength="100" d="{d}" fill="none" '
                   f'stroke="{p.c["pen"]}" stroke-width="4" stroke-linecap="round"/>')


# four messages, one from each channel, in eight seconds
RUN = """.run{stroke-dasharray:14 200;stroke-dashoffset:15;opacity:0}
@media(prefers-reduced-motion:no-preference){.run{animation:run 8s linear infinite}}
@keyframes run{0%{stroke-dashoffset:15;opacity:1}12%{stroke-dashoffset:-88;opacity:1}13%,100%{stroke-dashoffset:-101;opacity:0}}"""


def agent(theme, phone):
    if phone:
        p = Sheet(340, theme)
        for i, name in enumerate(CHANNELS):
            x = 41 + i * 86
            p.text(name, x, 16, 11.5, anchor="middle")
            curve(p, x, 25, 170, 62, True, i * 2)
        p.key(0, 62, 340, 118, "red", 6)
        p.text("AI employee", 18, 93, 19, "on", "b")
        for i, step in enumerate(STEPS):
            p.text(step, 18, 117 + i * 19, 13, "on")
        for i, name in enumerate(TOOLS):
            x = 41 + i * 86
            curve(p, 170, 180, x, 206, True, 1.6 + i * .15)
            for j, word in enumerate(name.split(" ", 1)):
                p.text(word, x, 222 + j * 14, 11.5, anchor="middle")
        for i, (what, how) in enumerate(ENDS):
            y = 276 + i * 46
            p.box(0, y - 13, 3, 34, "pen", 0)
            p.text(what, 14, y, 14, weight="b")
            p.text(how, 14, y + 18, 12, "soft")
        height = 398
    else:
        p = Sheet(800, theme)
        top, tall, l, r = 6, 164, 236, 564
        mid = top + tall / 2
        for names, side in ((CHANNELS, 0), (TOOLS, 1)):
            for i, name in enumerate(names):
                y = mid + (i - 1.5) * 42
                if side:
                    p.text(name, 652, y + 5, 15)
                    curve(p, r, mid, 640, y, start=1.1 + i * .15)
                else:
                    p.text(name, 148, y + 5, 15, anchor="end")
                    curve(p, 160, y, l, mid, start=i * 2)
        p.key(l, top, r - l, tall + 7, "red", 7)
        p.text("AI employee", l + 28, top + 48, 26, "on", "b")
        for i, step in enumerate(STEPS):
            p.text(step, l + 28, top + 82 + i * 25, 15, "on")
        for i, (what, how) in enumerate(ENDS):
            x = 400 + (i - 1) * 270
            curve(p, 400, top + tall + 7, x, 212, True, 2.2 + i * .15)
            p.text(what, x, 238, 17, weight="b", anchor="middle")
            p.text(how, x, 261, 13.5, "soft", anchor="middle")
        height = 280
    p.save(f"agent{'-phone' if phone else ''}-{theme}.svg", height, "How an AI employee of WS Office works", RUN)


def squares(values, x, y, w, h):
    """Squarified treemap: a rectangle for each value, largest first."""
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
    out, at = [], 0
    for v in values[:n]:
        long = v * k / thick
        out.append((x, y + at, thick, long) if w >= h else (x + at, y, long, thick))
        at += long
    rest = (x + thick, y, w - thick, h) if w >= h else (x, y + thick, w, h - thick)
    return out + squares(values[n:], *rest)


def treemap(theme, phone, projects, short):
    """projects: (name, stars, is it an AI project), largest first."""
    w, h, gap = (340, 520, 3) if phone else (800, 400, 4)
    most = 18 if phone else 30
    lip = 4 if phone else 6
    shown, rest = projects[:most], len(projects[most:])
    p = Sheet(w, theme)
    for (name, stars, ai), (x, y, bw, bh) in zip(shown, squares([s for _, s, _ in shown], 0, 0, w + gap, h + gap)):
        bw, bh = bw - gap, bh - gap
        p.key(x, y, bw, bh, "red" if ai else "tile", lip, 3)
        bh -= lip
        pad = min(14, bw * .08)
        large = (17 if phone else 26) if bw * bh > w * h * .085 else (11.5 if phone else 15)
        lines = [name]
        size = min((bw - 2 * pad) / (len(name) * ADV), bh * .4, large)
        breaks = [m.start() for m in re.finditer(r"(?<=[a-z])(?=[A-Z])|(?<=-)", name)]
        if size < large * .8 and breaks and bh > large * 5:
            at = min(breaks, key=lambda n: abs(n - len(name) / 2))
            lines = [name[:at], name[at:]]
            size = min((bw - 2 * pad) / (max(map(len, lines)) * ADV), large)
        if size < 6.5:
            continue
        color = "on" if ai else "name"
        for i, part in enumerate(lines):
            p.text(part, x + pad, y + pad + size * (.8 + 1.15 * i), size, color, "b")
        y += size * 1.15 * (len(lines) - 1)
        bh -= size * 1.15 * (len(lines) - 1)
        small = max(size * .8, 8)
        if bh > pad * 2 + size + small * 1.3:
            p.text(short(stars), x + pad, y + pad + size * .8 + small * 1.5, small, color if ai else "stars")
    y = h + (24 if phone else 28)
    size = 11.5 if phone else 14
    p.box(0, y - size * .8, size * .9, size * .9, "red", 2)
    p.text("AI projects", size * 1.6, y, size, "soft")
    p.text("area = GitHub stars", w, y, size, "soft", anchor="end")
    if rest:
        y += size * 1.7
        p.text(f"+{rest} more in the list below", 0, y, size, "soft")
    p.save(f"projects{'-phone' if phone else ''}-{theme}.svg", y + 10, "Open-source projects with my code")


def everything(projects, waiting, short, code):
    total = short(sum(s for _, s, _ in projects))
    for theme in THEMES:
        for phone in (False, True):
            header(theme, phone, total, str(len(projects)), str(waiting), code)
            agent(theme, phone)
            treemap(theme, phone, projects, short)
