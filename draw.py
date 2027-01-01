"""The sheet that the flat pictures of the page are drawn on, and the dark keys: the strip of numbers and the folds."""
import json
from pathlib import Path

OUT = Path(__file__).with_name("assets")
GLYPHS = json.loads((OUT / "glyphs.json").read_text(encoding="utf-8"))
ADV = 1200 / 2048  # width of every letter at size 1
THEMES = {
    "light": dict(ink="#1f2328", soft="#59636e", line="#afb8c1", pen="#d92d1a"),
    "dark": dict(ink="#e6edf3", soft="#9198a1", line="#59636e", pen="#f4503d"),
}
# the keys look the same in both themes, and so do the words on them
for colors in THEMES.values():
    colors.update(red="#d92d1a", on="#ffffff", name="#1f2328", stars="#59636e")


def called(full):
    """The name of a project, with its owner where the name alone says too little."""
    return full if full.startswith("TheAlgorithms/") else full.split("/")[1]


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


def cap(x, y, w, h, lip, red, inside, delay):
    """A key seen from above: its base stays, the cap with the words goes down now and then."""
    top, side, edge = ("#d92d1a", "#8f1c10", "#f2604e") if red else ("#262c34", "#12161b", "#3d444d")
    return (f'<rect x="{x:.1f}" y="{y + lip:.1f}" width="{w:.1f}" height="{h - lip:.1f}" rx="10" fill="{side}"/>'
            f'<g class="cap" style="animation-delay:{delay:.2f}s"><rect x="{x + .5:.1f}" y="{y + .5:.1f}" width="{w - 1:.1f}" '
            f'height="{h - lip - 1:.1f}" rx="9.5" fill="{top}" stroke="{edge}"/>{inside}</g>')


def pushed(lip):
    """How a dark key moves."""
    return ("@media(prefers-reduced-motion:no-preference){.cap{animation:push 7s infinite}}"
            f"@keyframes push{{0%,4%,100%{{transform:none}}1.3%{{transform:translateY({lip - 2}px)}}}}")


def fold(name, words):
    """A wide key that unfolds a part of the page. Returns the HTML for the line that is always visible."""
    for phone in (False, True):
        width, high, lip, pad, size = (340, 47, 7, 14, 13.5) if phone else (800, 54, 8, 20, 17)
        p, y = Sheet(width, "dark"), (high - lip) / 2
        p.text(words, pad, y + size * .34, size, "on", "b")
        arrow = (f'<path fill="none" stroke="#aab4bf" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" '
                 f'd="M{width - pad - 13} {y - 3:.1f}l6.500 6.5 6.5-6.5"/>')
        p.items = [cap(0, 0, width, high, lip, False, p.items[0] + arrow, 3)]
        p.save(f"{name}{'-phone' if phone else ''}.svg", high, words, pushed(lip))
    return (f'<summary><picture><source media="(max-width: 900px)" srcset="assets/{name}-phone.svg" width="93%">'
            f'<img src="assets/{name}.svg" width="97%" align="middle" alt="{words}"></picture></summary>')


def numbers(accepted, stars, projects, waiting):
    """What I have behind me and the live numbers, a key for each; the same in both themes. The CV goes without what is in review."""
    facts = (("9", "years in", "software"), ("5", "years in AI, ChatGPT beta", "tester since 2022"), (f"{accepted:,}", "pull requests", "accepted"),
             (stars, "stars on those", f"{projects:,} projects"), (f"{waiting:,}", "more in review", "right now"))
    strip("numbers", facts, (128, 222, 132, 150, 136), False)
    strip("numbers-phone", facts, (104, 228, 108, 108, 108), True)
    strip("cv/numbers", facts[:-1], (160, 252, 176, 188), False)


def strip(file, facts, wide, phone):
    """Dark keys in a row, the second one red: a number and the words under it on each."""
    width, gap, lip, pad, big, small, high = (340, 8, 7, 9, 29, 10.6, 80) if phone else (800, 8, 9, 14, 38, 12.5, 98)
    p = Sheet(width, "dark")
    p.c.update(value="#f0f3f6", note="#aab4bf", pale="#ffe3de")
    x = y = 0
    for i, ((value, *words), w) in enumerate(zip(facts, wide)):
        red, before = i == 1, len(p.items)
        p.text(value, x + pad, y + big * 1.1, big, "on" if red else "value", "b")
        for j, word in enumerate(words):
            p.text(word, x + pad, y + big * 1.1 + small * (1.6 + 1.3 * j), small, "pale" if red else "note")
        inside = "".join(p.items[before:])
        p.items[before:] = [cap(x, y, w, high, lip, red, inside, 1 + i * .12)]
        x += w + gap
        if x > width and i < len(facts) - 1:
            x, y = 0, y + high + gap
    p.save(f"{file}.svg", y + high,
           "; ".join(" ".join(fact) for fact in facts), pushed(lip))
