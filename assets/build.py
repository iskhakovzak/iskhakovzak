"""Draws the header and the proof strips of the profile README as SVG.

Letters become outlines, so the pictures look the same on every device.
Needs `pip install uharfbuzz` and the fonts named in FONTS (they ship with Windows 11).
Run: python assets/build.py
"""
from pathlib import Path

import uharfbuzz as hb

OUT = Path(__file__).parent
FONT_DIR = Path("C:/Windows/Fonts")
FONTS = {"mono": "CascadiaMono.ttf", "thai": "LeelawUI.ttf", "pen": "segoeprb.ttf"}
THEMES = {
    "light": dict(ink="#1f2328", soft="#59636e", line="#d1d9e0", pen="#d92d1a"),
    "dark": dict(ink="#e6edf3", soft="#9198a1", line="#3d444d", pen="#ff6b57"),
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


# One pen mark per case. x, y: start of the baseline; s: letter size; a: letter width.

def captions(p, x, y, s, a):
    p.text("Dr", x, y, s)
    p.text("Smith moved to the U.S", x + 5 * a, y, s)
    l, r = x + 2.5 * a, x + 4.75 * a
    p.stroke(f"M{x + 2.2 * a:.1f} {y - 1:.1f}l.6 .4", s * .2)
    p.stroke(f"M{l:.1f} {y - s * .62:.1f}Q{(l + r) / 2:.1f} {y - s * 1.08:.1f} {r:.1f} {y - s * .6:.1f}")
    p.stroke(f"M{l + 1:.1f} {y + s * .22:.1f}Q{(l + r) / 2:.1f} {y + s * .62:.1f} {r:.1f} {y + s * .2:.1f}")
    p.stroke(f"M{x + 27.2 * a:.1f} {y - 1:.1f}l.6 .4", s * .2)


def path_letter(p, x, y, s, a):
    p.text("C:\\", x, y, s)
    p.text("ew\\tasks", x + 4.4 * a, y, s)
    m = x + 3.7 * a
    p.stroke(f"M{m - s * .3:.1f} {y + s * .42:.1f}L{m:.1f} {y + s * .02:.1f}L{m + s * .32:.1f} {y + s * .44:.1f}")
    p.text("n", m - s * .34, y - s * .12, s * 1.05, "pen", "pen")


def line_break(p, x, y, s, a):
    p.text("Tone: formal", x, y, s)
    m = x + 12 * a + 3
    p.text("Length: short", m + 3, y, s)
    p.stroke(f"M{m + 1:.1f} {y - s * 1.02:.1f}Q{m - 1:.1f} {y - s * .4:.1f} {m:.1f} {y + s * .42:.1f}"
             f"L{m - 4.6 * a:.1f} {y + s * .46:.1f}")
    e = m - 4.6 * a
    p.stroke(f"M{e + s * .3:.1f} {y + s * .24:.1f}L{e:.1f} {y + s * .46:.1f}L{e + s * .32:.1f} {y + s * .7:.1f}")


def merge_parent(p, x, y, s, a):
    r = s * .72
    top, low = y - s * .95, y + s * .62
    mid = (top + low) / 2
    x1, x2 = x + r + 2, x + r + 2 + s * 3.6
    p.stroke(f"M{x1 + r:.1f} {top + 2:.1f}L{x2 - r:.1f} {mid - 3:.1f}", 2, "ink")
    p.stroke(f"M{x1 + r + 1:.1f} {low - 1:.1f}Q{(x1 + x2) / 2:.1f} {low + 1:.1f} {x2 - r + 1:.1f} {mid + 6:.1f}", 3)
    for cx, cy, name in ((x1, top, "C3"), (x1, low, "C2"), (x2, mid, "C4'")):
        p.items.append(f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r:.1f}" fill="none" stroke="{p.c["ink"]}" stroke-width="2"/>')
        t = s * .56
        p.text(name, cx - len(name) * ADV * t / 2, cy + t * .35, t, weight=600)
    p.text("commit --amend", x2 + r + a, mid + s * .3, s * .92)


def strike(p, x, y, s, a):
    end = p.text("?q=", x, y, s)
    end = p.text("คนแซ่ลี้", end, y, s * 1.12, name="thai") + 1.6 * a
    p.text("invalid", end, y, s)
    l, r = end - 3, end + 2.05 * a
    p.stroke(f"M{l:.1f} {y - s * .2:.1f}Q{(l + r) / 2:.1f} {y - s * .34:.1f} {r:.1f} {y - s * .36:.1f}"
             f"C{r + s * .5:.1f} {y - s * .5:.1f} {r + s * .5:.1f} {y - s * 1.25:.1f} {r + s * .12:.1f} {y - s * 1.12:.1f}"
             f"C{r - s * .2:.1f} {y - s:.1f} {r + s * .1:.1f} {y - s * .75:.1f} {r + s * .75:.1f} {y - s * 1.2:.1f}")


def raise_dots(p, x, y, s, a):
    p.text("1 + 2 + … + n", x, y, s)
    m = x + 8.5 * a
    p.stroke(f"M{m - a * .85:.1f} {y - s * .08:.1f}C{m - a * .8:.1f} {y - s * .34:.1f} {m + a * .9:.1f} {y - s * .36:.1f} "
             f"{m + a * .9:.1f} {y - s * .04:.1f}C{m + a * .85:.1f} {y + s * .26:.1f} {m - a * .95:.1f} {y + s * .24:.1f} "
             f"{m - a * .8:.1f} {y - s * .12:.1f}")
    p.stroke(f"M{m:.1f} {y - s * .42:.1f}Q{m + 1.5:.1f} {y - s * .8:.1f} {m:.1f} {y - s * 1.2:.1f}")
    p.stroke(f"M{m - s * .22:.1f} {y - s * .94:.1f}L{m:.1f} {y - s * 1.22:.1f}L{m + s * .24:.1f} {y - s * .92:.1f}")


STRIPS = [
    ("moneyprinterturbo", "MoneyPrinterTurbo", "#2088", captions,
     "Captions broke after “Dr.” and “U.S.”, in the middle of a sentence."),
    ("learngitbranching", "learnGitBranching", "#1568", merge_parent,
     "Amending a merge commit dropped its second parent."),
    ("prompt-optimizer", "prompt-optimizer", "#428", line_break,
     "Editing a value in the table glued its lines together."),
    ("symfony", "Symfony", "#71018", strike,
     "URLs with Thai, Hindi or Arabic marks in the query were refused."),
    ("claude-mem", "claude-mem", "#8521", path_letter,
     "A lost letter made an agent’s prompt pass for the owner’s."),
    ("docx", "docx", "#4130", raise_dots,
     "The dots sat on the baseline, not in the middle of the line."),
]


def strips():
    for theme in THEMES:
        for slug, name, number, draw, words in STRIPS:
            p = Sheet(800, theme)
            p.stroke("M0 .5H800", 1, "line")
            p.text(name, 0, 60, 16, weight=700)
            p.text(number, 0, 84, 14, "soft")
            tall = 18 if draw is merge_parent else 0
            draw(p, 215, 62 + tall / 2, 26, 26 * ADV)
            end = p.paragraph(words, 215, 110 + tall, 14, 585, 21)
            p.save(f"{slug}-{theme}.svg", end + 28, f"{name} {number}")

            p = Sheet(340, theme)
            p.stroke("M0 .5H340", 1, "line")
            end = p.text(name, 0, 30, 14, weight=700)
            p.text(number, end + 9, 30, 13, "soft")
            draw(p, 0, 78 + tall / 2, 20, 20 * ADV)
            end = p.paragraph(words, 0, 114 + tall * 1.5, 12.5, 338, 19)
            p.save(f"{slug}-phone-{theme}.svg", end + 24, f"{name} {number}")


def header():
    size, base, left = 282, 226, 0
    step = size * ADV
    for theme, c in THEMES.items():
        letters = {ch: outline(ch, left + i * step, base, size, weight=700)[0] for i, ch in enumerate("WSZR")}
        a, b, m = left + 2 * step, left + 4 * step, left + 3 * step
        loop = (f"M{a + 2:.0f} 150C{a - 4:.0f} 60 {a + 30:.0f} 10 {a + step * .52:.0f} 11"
                f"C{m - 14:.0f} 13 {m - 2:.0f} 70 {m:.0f} 128C{m + 3:.0f} 196 {m + 22:.0f} 247 {m + step * .5:.0f} 248"
                f"C{b - 24:.0f} 249 {b + 6:.0f} 200 {b + 1:.0f} 112")
        x = b + 34
        mark = outline("tr", x + 10, 142, 58, "pen")[0]
        ring = f"M{x + 74:.0f} 86C{x + 40:.0f} 70 {x - 6:.0f} 88 {x - 2:.0f} 124C{x + 2:.0f} 164 {x + 84:.0f} 166 {x + 90:.0f} 126C{x + 94:.0f} 96 {x + 62:.0f} 78 {x + 34:.0f} 84"
        tick = f"M{x + 6:.0f} 128Q{x + 22:.0f} 138 {x + 32:.0f} 160Q{x + 50:.0f} 104 {x + 92:.0f} 70"
        css = f"""
.pen{{fill:none;stroke:{c['pen']};stroke-width:7;stroke-linecap:round;stroke-linejoin:round}}
.gone{{opacity:0}}
@media (prefers-reduced-motion:no-preference){{
.z{{animation:z .8s cubic-bezier(.6,0,.2,1) 3s both}}
.r{{animation:r .8s cubic-bezier(.6,0,.2,1) 3s both}}
.loop{{stroke-dasharray:1;animation:draw 1s cubic-bezier(.5,0,.3,1) 1s both,hide .4s linear 3.7s forwards}}
.ring{{stroke-dasharray:1;animation:draw .5s ease-out 2.3s both,hide .3s linear 3.7s forwards}}
.tr{{animation:show .2s linear 2.05s both,hide .3s linear 3.7s forwards}}
.tick{{stroke-dasharray:1;animation:draw .35s ease-out 4.2s both}}
}}
@keyframes z{{0%{{transform:translate({step:.1f}px,0)}}50%{{transform:translate({step / 2:.1f}px,14px)}}100%{{transform:none}}}}
@keyframes r{{0%{{transform:translate(-{step:.1f}px,0)}}50%{{transform:translate(-{step / 2:.1f}px,-14px)}}100%{{transform:none}}}}
@keyframes draw{{0%{{stroke-dashoffset:1;opacity:0}}1%{{opacity:1}}100%{{stroke-dashoffset:0;opacity:1}}}}
@keyframes show{{from{{opacity:0}}to{{opacity:1}}}}
@keyframes hide{{from{{opacity:1}}to{{opacity:0}}}}
"""
        body = "".join(f'<path class="{ch.lower()}" fill="{c["ink"]}" d="{d}"/>' for ch, d in letters.items())
        (OUT / f"header-{theme}.svg").write_text(
            f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 800 262" role="img"><title>WSZR</title>'
            f'<style>{css}</style>{body}'
            f'<path class="pen gone loop" pathLength="1" d="{loop}"/>'
            f'<path class="gone tr" fill="{c["pen"]}" d="{mark}"/>'
            f'<path class="pen gone ring" style="stroke-width:5" pathLength="1" d="{ring}"/>'
            f'<path class="pen tick" pathLength="1" d="{tick}"/></svg>\n', encoding="utf-8", newline="\n")


if __name__ == "__main__":
    strips()
    header()
