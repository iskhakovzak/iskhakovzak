"""Draws the header, the numbers and the product diagrams of the profile README as SVG.

Letters become outlines, so the pictures look the same on every device.
Needs `pip install uharfbuzz` and the fonts named in FONTS (they ship with Windows 11).
Run: python assets/build.py
"""
from pathlib import Path

import uharfbuzz as hb

OUT = Path(__file__).parent
FONT_DIR = Path("C:/Windows/Fonts")
FONTS = {"mono": "CascadiaMono.ttf"}
THEMES = {
    "light": dict(ink="#1f2328", soft="#59636e", line="#afb8c1", pen="#d92d1a", on="#ffffff"),
    "dark": dict(ink="#e6edf3", soft="#9198a1", line="#59636e", pen="#ff6b57", on="#0d1117"),
}
_faces = {}


def face(name):
    if name not in _faces:
        _faces[name] = hb.Face(hb.Blob.from_file_path(str(FONT_DIR / FONTS[name])))
    return _faces[name]


def outline(string, x, y, size, name="mono", weight=400):
    """Return (path data, end x) for a string whose baseline starts at x, y."""
    font = hb.Font(face(name))
    if name == "mono":
        font.set_variations({"wght": weight})
    buf = hb.Buffer()
    buf.add_str(string)
    buf.guess_segment_properties()
    hb.shape(font, buf, {"liga": False, "calt": False})
    k = size / face(name).upem
    d = []
    pen = [x, y]

    def pt(px, py):
        return f"{pen[0] + px * k:.1f} {pen[1] - py * k:.1f}"

    funcs = hb.DrawFuncs()
    funcs.set_move_to_func(lambda a, b, _: d.append(f"M{pt(a, b)}"))
    funcs.set_line_to_func(lambda a, b, _: d.append(f"L{pt(a, b)}"))
    funcs.set_quadratic_to_func(lambda a, b, c, e, _: d.append(f"Q{pt(a, b)} {pt(c, e)}"))
    funcs.set_cubic_to_func(lambda a, b, c, e, f, g, _: d.append(f"C{pt(a, b)} {pt(c, e)} {pt(f, g)}"))
    funcs.set_close_path_func(lambda _: d.append("Z"))
    for info, pos in zip(buf.glyph_infos, buf.glyph_positions):
        origin = tuple(pen)
        pen[0] += pos.x_offset * k
        pen[1] -= pos.y_offset * k
        font.draw_glyph(info.codepoint, funcs, None)
        pen[0], pen[1] = origin[0] + pos.x_advance * k, origin[1]
    return "".join(d), pen[0]


ADV = outline("M", 0, 0, 1)[1]  # every letter of the mono font is this wide at size 1


class Sheet:
    def __init__(self, width, theme):
        self.w, self.c, self.items = width, THEMES[theme], []

    def text(self, string, x, y, size, color="ink", name="mono", weight=400):
        d, end = outline(string, x, y, size, name, weight)
        self.items.append(f'<path fill="{self.c[color]}" d="{d}"/>')
        return end

    def stroke(self, d, width=2.6, color="pen"):
        self.items.append(
            f'<path fill="none" stroke="{self.c[color]}" stroke-width="{width}" '
            f'stroke-linecap="round" stroke-linejoin="round" d="{d}"/>')

    def paragraph(self, string, x, y, size, width, leading):
        line = ""
        for word in string.split() + [None]:
            if word is None or len(f"{line} {word}".strip()) * ADV * size > width:
                self.text(line, x, y, size, "soft")
                y += leading
                line = word or ""
            else:
                line = f"{line} {word}".strip()
        return y - leading

    def save(self, name, height, title):
        (OUT / name).write_text(
            f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {self.w} {height:.0f}" '
            f'role="img"><title>{title}</title>{"".join(self.items)}</svg>\n', encoding="utf-8", newline="\n")


PRODUCTS = [
    ("ws-office", "WS Office", "AI employees",
     ["Telegram", "WhatsApp", "Instagram", "Phone calls"], ["Deals", "Bookings", "Payments", "Reports"],
     "AI employees that answer clients, qualify leads and book them, in one inbox for every messenger. "
     "Voice, company knowledge and an MCP server on one database."),
    ("atlas", "Atlas Market", "Import by link",
     ["Amazon", "eBay", "Nike", "230+ stores"], ["Local price", "Checkout", "Customs", "Delivery"],
     "A marketplace that brings 230+ foreign stores to Uzbekistan. Paste a link, see the price in soums, "
     "get the parcel in Tashkent."),
    ("ws-lexx", "WS_LEXX", "AI trade review",
     ["Trades", "Market data", "Playbook"], ["Journal", "Analytics", "Curator"],
     "The operating platform of a prop trading desk: journal, analytics, live sessions "
     "and an AI that reviews trades in market context."),
    ("ws-crm", "WS_CRM", "One deal",
     ["Messengers", "Calls", "Email"], ["Invoice", "Payment", "Shipping"],
     "A CRM for companies that sell, ship and manufacture. Request, invoice, payment "
     "and shipping run as one flow."),
]


def diagram(p, core, left, right, x0, x1, b0, b1, x2, y, size, gap):
    """Inputs end at x1, the box spans b0..b1, outputs start at x2; y is the middle."""
    a = size * ADV
    for names, side in ((left, 0), (right, 1)):
        for i, name in enumerate(names):
            cy = y + (i - (len(names) - 1) / 2) * gap
            p.text(name, x2 if side else x1 - len(name) * a, cy + size * .35, size)
            s, e = (b1, x2 - 8) if side else (x1 + 8, b0)
            m, (sy, ey) = (s + e) / 2, ((y, cy) if side else (cy, y))
            p.stroke(f"M{s:.1f} {sy:.1f}C{m:.1f} {sy:.1f} {m:.1f} {ey:.1f} {e:.1f} {ey:.1f}", 1.5, "line")
    h = size * 3.2
    p.items.append(f'<rect x="{b0}" y="{y - h / 2:.1f}" width="{b1 - b0}" height="{h:.1f}" rx="3" fill="{p.c["pen"]}"/>')
    p.text(core, (b0 + b1 - len(core) * a) / 2, y + size * .35, size, "on", weight=700)


def products():
    for theme in THEMES:
        for slug, name, core, left, right, words in PRODUCTS:
            p = Sheet(800, theme)
            p.text(name, 0, 42, 24, weight=700)
            p.paragraph(words, 0, 72, 14, 335, 21)
            diagram(p, core, left, right, 380, 490, 528, 662, 700, 90, 13, 34)
            p.save(f"{slug}-{theme}.svg", 184, name)

            p = Sheet(340, theme)
            p.text(name, 0, 28, 19, weight=700)
            diagram(p, core, left, right, 0, 78, 109, 221, 252, 102, 10.5, 27)
            end = p.paragraph(words, 0, 184, 12.5, 338, 19)
            p.save(f"{slug}-phone-{theme}.svg", end + 26, name)


def numbers():
    """The big figures. update.py fills in the digits, so the file carries their outlines."""
    for theme, c in THEMES.items():
        for phone in (False, True):
            size, label, width = (40, 10.5, 340) if phone else (92, 15, 800)
            top, step = size * .92, width / 3
            defs = "".join(f'<path id="g{ch}" d="{outline(ch, 0, 0, size, weight=700)[0]}"/>' for ch in "0123456789kM.")
            p = Sheet(width, theme)
            for i, lines in enumerate((("stars on projects", "with my code"), ("projects merged", "my pull requests"),
                                       ("years of work", "with AI"))):
                for j, line in enumerate(lines):
                    p.text(line, i * step, top + label * (1.9 + 1.4 * j), label, "soft")
            slots = "".join(f'<g fill="{c["pen" if i == 0 else "ink"]}" transform="translate({i * step:.1f} {top:.1f})">'
                            f'<!-- {key} --><!-- /{key} --></g>' for i, key in enumerate(("stars", "projects", "years")))
            p.items += [f"<defs>{defs}</defs>", slots]
            p.save(f"numbers{'-phone' if phone else ''}-{theme}.svg", top + label * 4.2, "Numbers")


def header():
    size, base = 272, 198
    step = size * ADV
    for theme, c in THEMES.items():
        letters = "".join(f'<path fill="{c["ink"]}" d="{outline(ch, i * step, base, size, weight=700)[0]}"/>'
                          for i, ch in enumerate("WS_ZR") if ch != "_")
        p = Sheet(800, theme)
        p.text("Senior Software Engineer", 4, 256, 28, weight=600)
        end = 796 - 9 * ADV * 28
        p.text("AI Expert", end, 256, 28, "pen", weight=700)
        css = """@media (prefers-reduced-motion:no-preference){
.bar{transform-origin:%.0fpx 0;animation:grow .7s cubic-bezier(.2,.7,.1,1) .5s both,blink 1s steps(1) 1.4s 2}
}
@keyframes grow{from{transform:scaleX(0)}to{transform:none}}
@keyframes blink{0%%,100%%{opacity:1}50%%{opacity:0}}""" % (2 * step + 8)
        (OUT / f"header-{theme}.svg").write_text(
            f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 800 272" role="img"><title>WS_ZR</title>'
            f'<style>{css}</style>{letters}<rect class="bar" x="{2 * step + 8:.1f}" y="{base - 26}" '
            f'width="{step - 16:.1f}" height="26" fill="{c["pen"]}"/>{"".join(p.items)}</svg>\n',
            encoding="utf-8", newline="\n")


if __name__ == "__main__":
    header()
    numbers()
    products()
