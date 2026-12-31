"""The sheet that all pictures of the page are drawn on, and the header with the name."""
import json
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
# the keys look the same in both themes, and so do the words on them
for colors in THEMES.values():
    colors.update(red="#d92d1a", redside="#8f1c10", on="#ffffff", name="#1f2328", stars="#59636e")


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

    def box(self, x, y, w, h, color, radius=4):
        self.items.append(f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="{radius}" '
                          f'fill="{self.c[color]}"/>')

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
    letters = {i: f'<path id="l{i}" transform="translate({i * step:.1f} {base:.1f}) scale({size / 100:.4f})" d="{GLYPHS["b"][ch]}"/>'
               for i, ch in enumerate("WS_ZR") if ch != "_"}
    thick = size * .055
    # the letters come up one after another like keys, then the code goes on in them
    rise = '<g class="rise" style="animation-delay:{:.2f}s">'
    bar = size * .095
    left = 2 * step + step * .05
    for i in range(5):
        p.items.append(rise.format(.1 + i * .13))
        if i in letters:
            solid = "".join(f'<use href="#l{i}" y="{thick * k / 24:.2f}"/>' for k in range(24, 0, -1))
            p.items.append(f'<g fill="{p.c["side"]}">{solid}</g><use href="#l{i}" fill="{p.c["face"]}"/></g>')
        else:
            p.items.append(f'<rect x="{left:.1f}" y="{base - bar / 2:.1f}" width="{step * .9:.1f}" height="{bar / 2 + thick:.1f}" '
                           f'fill="#8f1c10"/><rect class="bar" x="{left:.1f}" y="{base - bar:.1f}" width="{step * .9:.1f}" '
                           f'height="{bar:.1f}" fill="{p.c["red"]}"/></g>')
    p.items.append(f'<g clip-path="url(#name)"><g class="lit"><g class="code">{text}</g></g></g>')
    base += thick
    css = f"""text{{font:700 {small}px ui-monospace,"Cascadia Mono",Consolas,Menlo,"DejaVu Sans Mono",monospace;white-space:pre;fill:{p.c["code"]}}}
.own{{fill:{p.c["own"]}}}
@media(prefers-reduced-motion:no-preference){{.code{{animation:run {len(lines) * .8:.0f}s steps({len(lines)}) infinite}}
.bar{{animation:press 4.8s 1.5s steps(1) infinite}}.lit{{animation:lit .7s 1.05s linear both}}
.rise{{animation:rise .5s cubic-bezier(.2,.9,.3,1.18) both}}}}
@keyframes rise{{from{{transform:translateY({size * .16:.0f}px);opacity:0}}}}@keyframes lit{{0%,20%,45%{{opacity:0}}10%,35%{{opacity:.7}}}}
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
    shapes = "".join(letters.values())
    p.items.insert(0, f'<defs>{shapes}</defs><clipPath id="name">{"".join(f'<use href="#l{i}"/>' for i in letters)}</clipPath>')
    p.save(f"header{'-phone' if phone else ''}-{theme}.svg", height, "WS_ZR", css)


def everything(total, projects, waiting, code):
    for theme in THEMES:
        for phone in (False, True):
            header(theme, phone, total, str(projects), str(waiting), code)
