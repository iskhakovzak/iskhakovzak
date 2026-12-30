"""Draws the pictures of the profile page. update.py calls it with fresh numbers."""
import json
import re
from pathlib import Path

OUT = Path(__file__).with_name("assets")
GLYPHS = json.loads((OUT / "glyphs.json").read_text(encoding="utf-8"))
ADV = 1200 / 2048  # width of every letter at size 1
THEMES = {
    "light": dict(ink="#1f2328", soft="#59636e", line="#afb8c1", pen="#d92d1a"),
    "dark": dict(ink="#e6edf3", soft="#9198a1", line="#59636e", pen="#f4503d"),
}
# the filled blocks look the same in both themes
for colors in THEMES.values():
    colors.update(red="#d92d1a", on="#ffffff", tile="#e8ecf0", name="#1f2328", stars="#59636e")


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

    def save(self, name, height, title, css=""):
        defs = "".join(f'<path id="{k}" d="{d}"/>' for k, d in sorted(self.used.items()))
        (OUT / name).write_text(
            f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {self.w} {height:.0f}" role="img">'
            f'<title>{title}</title>{css and f"<style>{css}</style>"}<defs>{defs}</defs>{"".join(self.items)}</svg>\n',
            encoding="utf-8", newline="\n")


def header(theme, phone, stars, projects):
    width = 340 if phone else 800
    p = Sheet(width, theme)
    size = width / 5 / ADV
    step, base = width / 5, size * .725
    for i, ch in enumerate("WS_ZR"):
        if ch != "_":
            p.text(ch, i * step, base, size, weight="b")
    bar = size * .095
    left = 2 * step + step * .05
    p.items.append(f'<rect class="bar" x="{left:.1f}" y="{base - bar:.1f}" width="{step * .9:.1f}" height="{bar:.1f}" '
                   f'fill="{p.c["red"]}"/>')
    css = f"""@media (prefers-reduced-motion:no-preference){{
.bar{{transform-origin:{left:.0f}px 0;animation:grow .7s cubic-bezier(.2,.7,.1,1) .5s both,blink 1s steps(1) 1.4s 2}}}}
@keyframes grow{{from{{transform:scaleX(0)}}to{{transform:none}}}}
@keyframes blink{{0%,100%{{opacity:1}}50%{{opacity:0}}}}"""
    facts = ((stars, "stars on projects", "with my code"), (projects, "projects accepted", "my pull requests"))
    if phone:
        p.text("Senior Software Engineer", 2, base + 34, 16.5, weight="b")
        p.text("AI Expert", 2, base + 56, 16.5, "pen", weight="b")
        y = base + 104
        for x, (value, *words) in zip((2, 172), facts):
            p.text(value, x, y, 30, weight="b")
            for j, word in enumerate(words):
                p.text(word, x, y + 19 + 15 * j, 11.5, "soft")
        height = y + 42
    else:
        y = base + 62
        p.text("Senior Software Engineer", 5, y - 10, 21, weight="b")
        p.text("AI Expert", 5, y + 18, 21, "pen", weight="b")
        for x, (value, *words) in zip((400, 612), facts):
            p.text(value, x, y + 18, 42, weight="b")
            for j, word in enumerate(words):
                p.text(word, x + 1, y + 42 + 18 * j, 13, "soft")
        height = y + 70
    p.save(f"header{'-phone' if phone else ''}-{theme}.svg", height, "WS_ZR", css)


CHANNELS = ["Telegram", "WhatsApp", "Instagram", "Phone call"]
TOOLS = ["Free slots", "Booking", "Lead in CRM", "Payment link"]
STEPS = ["reads the conversation", "searches company knowledge", "works through its tools"]
ENDS = [("Answers", "in the client's language"), ("Asks for approval", "before spending or posting"),
        ("Hands over", "to a person when needed")]


def curve(p, x1, y1, x2, y2, upright=False):
    if upright:
        m = (y1 + y2) / 2
        p.line(f"M{x1:.1f} {y1:.1f}C{x1:.1f} {m:.1f} {x2:.1f} {m:.1f} {x2:.1f} {y2:.1f}")
    else:
        m = (x1 + x2) / 2
        p.line(f"M{x1:.1f} {y1:.1f}C{m:.1f} {y1:.1f} {m:.1f} {y2:.1f} {x2:.1f} {y2:.1f}")


def agent(theme, phone):
    if phone:
        p = Sheet(340, theme)
        for i, name in enumerate(CHANNELS):
            x = 41 + i * 86
            p.text(name, x, 16, 11.5, anchor="middle")
            curve(p, x, 25, 170, 62, True)
        p.box(0, 62, 340, 112, "red")
        p.text("AI employee", 18, 93, 19, "on", "b")
        for i, step in enumerate(STEPS):
            p.text(step, 18, 117 + i * 19, 13, "on")
        for i, name in enumerate(TOOLS):
            x = 41 + i * 86
            curve(p, 170, 174, x, 206, True)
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
                    curve(p, r, mid, 640, y)
                else:
                    p.text(name, 148, y + 5, 15, anchor="end")
                    curve(p, 160, y, l, mid)
        p.box(l, top, r - l, tall, "red")
        p.text("AI employee", l + 28, top + 48, 26, "on", "b")
        for i, step in enumerate(STEPS):
            p.text(step, l + 28, top + 82 + i * 25, 15, "on")
        for i, (what, how) in enumerate(ENDS):
            x = 400 + (i - 1) * 270
            curve(p, 400, top + tall, x, 212, True)
            p.text(what, x, 238, 17, weight="b", anchor="middle")
            p.text(how, x, 261, 13.5, "soft", anchor="middle")
        height = 280
    p.save(f"agent{'-phone' if phone else ''}-{theme}.svg", height, "How an AI employee of WS Office works")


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
    shown, rest = projects[:most], len(projects[most:])
    p = Sheet(w, theme)
    for (name, stars, ai), (x, y, bw, bh) in zip(shown, squares([s for _, s, _ in shown], 0, 0, w + gap, h + gap)):
        bw, bh = bw - gap, bh - gap
        p.box(x, y, bw, bh, "red" if ai else "tile", 3)
        pad = min(14, bw * .08)
        large = (17 if phone else 26) if bw * bh > w * h * .1 else (11.5 if phone else 15)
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


def everything(projects, short):
    total = short(sum(s for _, s, _ in projects))
    for theme in THEMES:
        for phone in (False, True):
            header(theme, phone, total, str(len(projects)))
            agent(theme, phone)
            treemap(theme, phone, projects, short)
