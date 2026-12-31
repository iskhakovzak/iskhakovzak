"""Draws the board of the latest accepted pull requests, the towers of languages and the contact key."""
import json
import random

from draw import ADV, GLYPHS, OUT, THEMES, Sheet
from iso import C, S, TOP, shade, write

FLAP, SEAM, FRAME, PALE, DIM, CORAL = "#23282f", "#0d1117", "#14181d", "#f0f3f6", "#9198a1", "#ff6a55"


def board(theme, phone, latest, short):
    """A split-flap board as in an old station: three pages of six projects, the letters flip from page to page.

    latest: (project, language, stars, is it an AI project), the newest first. The names of AI projects are red.
    """
    columns = ((20, "Accepted my code last"), (6, "Stars")) if phone else ((21, "Accepted my code last"), (13, "Language"), (6, "Stars"))
    width = 340 if phone else 800
    pad, gap = (8, 4) if phone else (20, 16)
    cells = sum(n for n, _ in columns)
    pitch = (width - 2 * pad - gap * (len(columns) - 1)) / cells
    high, size = pitch * 1.75, pitch * 1.22
    rows, pages, page = 6, 3, 8  # a page stays for so many seconds
    pages = max(1, min(pages, len(latest) // rows))
    p = Sheet(width, theme)
    top = pad + (16 if phone else 24)
    height = top + rows * (high + 4) + pad - 4
    p.items.append(f'<rect width="{width}" height="{height + 7:.1f}" rx="10" fill="#05070a"/>'
                   f'<rect width="{width}" height="{height:.1f}" rx="10" fill="{FRAME}"/>')
    dice = random.Random(len(latest))  # the same picture for the same data
    flaps, seams, letters = [], [], {}

    def letter(ch, x, y, kind, delay, color):
        if ch != " ":
            key = f"b{ord(ch)}"
            p.used[key] = GLYPHS["b"][ch]
            letters.setdefault((kind, round(delay, 2), color), []).append(
                f'<use href="#{key}" transform="translate({x + (pitch - 1.5 - size * ADV) / 2:.1f} {y + high * .71:.1f}) '
                f'scale({size / 100:.3f})"/>')

    left = pad
    for c, (count, title) in enumerate(columns):
        end = title == "Stars"
        p.text(title, left + (count * pitch - 2 if end else 1), top - (7 if phone else 11), 9.5 if phone else 13, "board",
               anchor="end" if end else "start")
        for r in range(rows):
            y = top + r * (high + 4)
            words, inks = [], []
            for n in range(pages):
                name, language, stars, ai = latest[n * rows + r]
                value, ink = {"Accepted my code last": (name, CORAL if ai else PALE), "Language": (language or "", DIM),
                              "Stars": (short(stars), PALE)}[title]
                words.append(value[:count].rjust(count) if end else value[:count].ljust(count))
                inks.append(ink)
            for i in range(count):
                x = left + i * pitch
                flaps.append(f"M{x:.1f} {y:.1f}h{pitch - 1.5:.1f}v{high:.1f}h-{pitch - 1.5:.1f}z")
                seams.append(f"M{x:.1f} {y + high / 2:.1f}h{pitch - 1.5:.1f}")
                delay = i * .035 + r * .11 + c * .2
                for n, word in enumerate(words):
                    letter(word[i], x, y, f"p{n}", delay, inks[n])
                if pages > 1 and any(word[i] != " " for word in words):
                    for k in range(2):
                        letter(dice.choice("ABCDEFGHKLMNOPRSTUVWXYZ0123456789"), x, y, f"f{k}", delay, DIM)
        left += count * pitch + gap
    p.items.append(f'<path fill="{FLAP}" d="{"".join(flaps)}"/>')
    for (kind, delay, color), uses in letters.items():
        p.items.append(f'<g class="{kind}" fill="{color}" style="animation-delay:{delay}s">{"".join(uses)}</g>')
    p.items.append(f'<path stroke="{SEAM}" stroke-width="{.6 if phone else 1}" d="{"".join(seams)}"/>')
    css = "".join(f".p{n}{{opacity:0}}" for n in range(1, pages)) + ".f0,.f1{opacity:0}"
    if pages > 1:
        whole = page * pages
        flip = .09 / whole * 100
        frames = ""
        for n in range(pages):
            start, end = 100 / pages * n + (2 * flip if n else 0), 100 / pages * (n + 1)
            frames += (f"@keyframes p{n}{{0%{{opacity:{int(n == 0)}}}{start:.3f}%{{opacity:1}}{end:.3f}%{{opacity:0}}"
                       f"100%{{opacity:{int(n == 0)}}}}}")
        for k in range(2):
            frames += f"@keyframes f{k}{{0%{{opacity:0}}" + "".join(
                f"{at + flip * k:.3f}%{{opacity:1}}{at + flip * (k + 1):.3f}%{{opacity:0}}"
                for at in (100 / pages * n for n in range(1, pages))) + "100%{opacity:0}}"
        names = [f"p{n}" for n in range(pages)] + ["f0", "f1"]
        css += ("@media(prefers-reduced-motion:no-preference){" + "".join(
            f".{n}{{animation:{n} {whole}s steps(1) infinite both}}" for n in names) + "}" + frames)
    p.save(f"board{'-phone' if phone else ''}-{theme}.svg", height + 7, "The latest open-source projects that accepted my code", css)


def towers(theme, phone, languages):
    """languages: (name, colour, projects), most projects first. One brick is one project."""
    width, across, brick, size = (340, 6, 8, 10.5) if phone else (800, 12, 11, 13)
    shown = languages[:12]
    across = min(across, len(shown))
    half = 23.8 if across > 6 else 20.5  # half of the width of a brick
    # the last towers end at the right edge, and so do their names if they are longer
    ends = [len(name) * ADV * size * C - size * .7 for name, _, _ in shown[across - 1::across]]
    step = (width - 13 - max(2 * half, *ends)) / max(1, across - 1)
    p = Sheet(width, theme)
    y, order, deep = 0, 0, half * S / C
    for at in range(0, len(shown), across):
        row = shown[at:at + across]
        base = y + max(n for _, _, n in row) * brick + deep * 2 + (24 if phone else 32)
        for i, (name, color, count) in enumerate(row):
            x = i * step + half + 9
            for k in range(count):
                z = base - k * brick
                left, right, top = f"M{x - half:.1f} {z - deep - brick:.1f}", f"M{x + half:.1f} {z - deep - brick:.1f}", brick - 1.2
                p.items.append(
                    f'<g class="brick" style="animation-delay:{order * .05 + k * .045:.2f}s">'
                    f'<path fill="#{color}" d="{left}l{half:.1f} {-deep:.1f}l{half:.1f} {deep:.1f}l{-half:.1f} {deep:.1f}z"/>'
                    f'<path fill="{shade(color, .78)}" d="{left}l{half:.1f} {deep:.1f}v{top}l{-half:.1f} {-deep:.1f}z"/>'
                    f'<path fill="{shade(color, .58)}" d="{right}l{-half:.1f} {deep:.1f}v{top}l{half:.1f} {-deep:.1f}z"/></g>')
            roof = base - count * brick - deep * 2
            p.text(str(count), x, roof - (6 if phone else 9), 12 if phone else 17, weight="b", anchor="middle")
            # the number appears when the last brick has landed
            p.items[-1] = f'<g class="sum" style="animation-delay:{order * .05 + count * .045 + .2:.2f}s">{p.items[-1]}</g>'
            # the name lies on the ground along the front of the tower
            p.items.append(write(p, name, size, "r", p.c["soft"], (*TOP, x - half - size * .8 * C + 3, base - deep + size * .8 * S + 5)))
            order += 1
        y = base + max(len(name) for name, _, _ in row) * ADV * size * S - deep + size + 6
    p.text("a brick: one project", width - 4, 24 if not phone else 16, 11.5 if phone else 13.5, "soft", anchor="end")
    css = ("@media(prefers-reduced-motion:no-preference){.brick{animation:fall .4s cubic-bezier(.3,.7,.3,1) both}.sum{animation:sum .3s both}}"
           "@keyframes fall{from{transform:translateY(-60px);opacity:0}}@keyframes sum{from{opacity:0}}")
    p.save(f"languages{'-phone' if phone else ''}-{theme}.svg", y, "Languages of the projects that accepted my code", css)


def contact():
    """One wide key that opens a chat; it looks the same in both themes. Run by hand: python widgets.py"""
    telegram = json.loads((OUT / "logos.json").read_text(encoding="utf-8"))["Telegram"][1]
    for phone in (False, True):
        width, high, lip, icon, size = (340, 72, 7, 34, 18) if phone else (800, 104, 9, 52, 26)
        p = Sheet(width, "light")
        middle, left = (high - lip) / 2, 18 if phone else 32
        first, apart, down, r = (18, 11, 15, 3.6) if phone else (27, 16, 22, 5)
        dots = "".join(f'<circle class="d{i}" cx="{first + i * apart}" cy="{down}" r="{r}" fill="#229ed9"/>' for i in range(3))
        w, h = (58, 30) if phone else (86, 44)
        bubble = (f'<g transform="translate({width - w - (16 if phone else 32)} {middle - h / 2 - 2:.1f})">'
                  f'<path fill="#fff" d="M12 0h{w - 24}a12 12 0 0 1 12 12v{h - 24}a12 12 0 0 1-12 12h-{w - 24}l-14 8 2-14v-{h - 18}a12 12 0 0 1 12-12z"/>{dots}</g>')
        p.items.append(f'<rect width="{width}" height="{high}" rx="10" fill="#15658c"/>'
                       f'<rect width="{width}" height="{high - lip}" rx="10" fill="#229ed9"/>'
                       f'<path fill="#fff" transform="translate({left} {middle - icon / 2}) scale({icon / 24:.3f})" d="{telegram}"/>{bubble}')
        x = left + icon + (14 if phone else 26)
        for words, tall, weight, color, down in (("Write to me" if phone else "Write to me on Telegram", size, "b", "#ffffff", -2),
                                                  ("@ws_zr", size * .8, "r", "#e3f4fc", size)):
            p.items.append(write(p, words, tall, weight, color, (1, 0, 0, 1, x, middle + down)))
        css = ("@media(prefers-reduced-motion:no-preference){" + "".join(f".d{i}{{animation:dot 1.5s {i * .18:.2f}s infinite}}" for i in range(3))
               + "}@keyframes dot{0%,45%,100%{transform:none;opacity:.45}20%{transform:translateY(-5px);opacity:1}}")
        p.save(f"contact{'-phone' if phone else ''}.svg", high, "Write to me on Telegram: @ws_zr", css)


def everything(latest, languages, short):
    for theme in THEMES:
        THEMES[theme]["board"] = DIM
        for phone in (False, True):
            board(theme, phone, latest, short)
            towers(theme, phone, languages)


if __name__ == "__main__":
    contact()
