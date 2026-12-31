"""Draws the board of the latest accepted pull requests, the towers of languages and the contact keys."""
import json
import random

from draw import ADV, GLYPHS, OUT, THEMES, Sheet
from stairs import C, S, on, shade, write

FLAP, SEAM, FRAME, PALE = "#23282f", "#0d1117", "#14181d", "#f0f3f6"


def board(theme, phone, latest, short):
    """A split-flap board as in an old station: three pages of six projects, the letters flip from page to page.

    latest: (project, language, stars), the newest first.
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
    p.items.append(f'<rect width="{width}" height="{height + 6:.1f}" rx="8" fill="#05070a"/>'
                   f'<rect width="{width}" height="{height:.1f}" rx="8" fill="{FRAME}"/>')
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
        p.text(title, left + 1, top - (7 if phone else 11), 9.5 if phone else 13, "board", "r")
        for r in range(rows):
            y = top + r * (high + 4)
            words = []
            for n in range(pages):
                name, language, stars = latest[n * rows + r]
                value = {"Accepted my code last": name, "Language": language or "", "Stars": short(stars)}[title][:count]
                words.append(value.rjust(count) if title == "Stars" else value.ljust(count))
            for i in range(count):
                x = left + i * pitch
                flaps.append(f"M{x:.1f} {y:.1f}h{pitch - 1.5:.1f}v{high:.1f}h-{pitch - 1.5:.1f}z")
                seams.append(f"M{x:.1f} {y + high / 2:.1f}h{pitch - 1.5:.1f}")
                delay = i * .035 + r * .11 + c * .2
                for n, word in enumerate(words):
                    letter(word[i], x, y, f"p{n}", delay, "#ff6a55" if title == "Stars" else PALE)
                if pages > 1 and any(word[i] != " " for word in words):
                    for k in range(2):
                        letter(dice.choice("ABCDEFGHKLMNOPRSTUVWXYZ0123456789"), x, y, f"f{k}", delay, PALE)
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
    p.save(f"board{'-phone' if phone else ''}-{theme}.svg", height + 6, "The latest open-source projects that accepted my code", css)


def towers(theme, phone, languages):
    """languages: (name, colour, projects), most projects first. One brick is one project."""
    width, across = (340, 6) if phone else (800, 12)
    shown = languages[:12]
    across = min(across, len(shown))
    step = width / across
    half = min(step, width / 12 if not phone else step) * .36  # half of the width of a brick
    brick = 8 if phone else 11
    p = Sheet(width, theme)
    y, order = 0, 0
    for at in range(0, len(shown), across):
        row = shown[at:at + across]
        base = y + max(n for _, _, n in row) * brick + half * 2 * S / C + (24 if phone else 32)
        for i, (name, color, count) in enumerate(row):
            x = (i + .5) * step
            deep = half * S / C
            top = "#" + color
            for k in range(count):
                z = base - k * brick
                p.items.append(
                    f'<g class="brick" style="animation-delay:{order * .05 + k * .045:.2f}s">'
                    f'<path fill="#{color}" d="M{x - half:.1f} {z - deep - brick:.1f}l{half:.1f} {-deep:.1f}l{half:.1f} {deep:.1f}l{-half:.1f} {deep:.1f}z"/>'
                    f'<path fill="{shade(color, .78)}" d="M{x - half:.1f} {z - deep - brick:.1f}l{half:.1f} {deep:.1f}v{brick - 1.2}l{-half:.1f} {-deep:.1f}z"/>'
                    f'<path fill="{shade(color, .58)}" d="M{x + half:.1f} {z - deep - brick:.1f}l{-half:.1f} {deep:.1f}v{brick - 1.2}l{half:.1f} {-deep:.1f}z"/></g>')
            roof = base - count * brick - deep * 2
            p.text(str(count), x, roof - (6 if phone else 9), 12 if phone else 17, weight="b", anchor="middle")
            p.text(name, x, base + (15 if phone else 20), min(12.5, (step - 4) / (len(name) * ADV)), "soft", anchor="middle")
            order += 1
        y = base + (32 if phone else 30)
    css = ("@media(prefers-reduced-motion:no-preference){.brick{animation:fall .4s cubic-bezier(.3,.7,.3,1) both}}"
           "@keyframes fall{from{transform:translateY(-60px);opacity:0}}")
    p.save(f"languages{'-phone' if phone else ''}-{theme}.svg", y, "Languages of the projects that accepted my code", css)


def keys():
    """Three keys that lead to the contacts; they look the same in both themes."""
    telegram = json.loads((OUT / "logos.json").read_text(encoding="utf-8"))["Telegram"][1]
    for file, name, note, color in (("telegram", "Telegram", "@ws_zr", "229ED9"),
                                    ("ws-office", "WS Office", "app.atlasmarket.uz", "D92D1A"),
                                    ("atlas", "Atlas Market", "atlasmarket.uz", "17563F")):
        p = Sheet(260, "light")
        p.items.append(f'<rect width="260" height="78" rx="9" fill="{shade(color, .62)}"/>'
                       f'<rect width="260" height="68" rx="9" fill="#{color}"/>')
        left = 20
        if file == "telegram":
            p.items.append(f'<path fill="#fff" transform="translate(18 18) scale(1.33)" d="{telegram}"/>')
            left = 64
        p.items.append(write(p, name, 20, "b", on(color), (1, 0, 0, 1, left, 32)))
        p.items.append(write(p, note, 13, "r", on(color), (1, 0, 0, 1, left, 52)))
        p.save(f"key-{file}.svg", 78, f"{name}: {note}")


def everything(latest, languages, short):
    for theme in THEMES:
        THEMES[theme]["board"] = "#9198a1"
        for phone in (False, True):
            board(theme, phone, latest, short)
            towers(theme, phone, languages)
