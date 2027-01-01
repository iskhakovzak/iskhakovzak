"""Draws what is printed in the pictures: the letters of the wall, the words and signs on the large keys, the screens."""
import json
import random
from pathlib import Path
from tempfile import TemporaryDirectory

from PIL import Image, ImageDraw, ImageFont
from playwright.sync_api import sync_playwright

from letters import cells
from plan import FIELD, HERE, HEADERS, RED, SCENES, WHITE, WORDS, cut, header_keys

OUT = HERE / "out"
CELL = 52  # pixels of a small key
FONT = "C:/Windows/Fonts/CascadiaMono.ttf"  # SIL Open Font License; part of Windows 11
CODE = "".join(text + "  " for text in json.loads((HERE.parent / "assets/code.json").read_text(encoding="utf-8")).values() if text)


def font(size):
    f = ImageFont.truetype(FONT, int(size))
    f.set_variation_by_name("Bold")
    return f


def wall(name, field, seed, begin, paint):
    """The letters of the small keys, and the same letters in white on black for their light. paint: {(column, row): (key, letter)}"""
    c0, c1, r0, r1 = field
    size = (c1 - c0) * CELL, (r1 - r0) * CELL
    colors, light = Image.new("RGB", size), Image.new("L", size)
    draw, shine = ImageDraw.Draw(colors), ImageDraw.Draw(light)
    dice, letters, at = random.Random(seed), font(CELL * .56), begin
    for r in range(r0, r1):
        for c in range(c0, c1):
            x, y, v = (c - c0) * CELL, (r - r0) * CELL, dice.randint(-4, 5)
            paper, ink = paint.get((c, r), ((30 + v, 34 + v, 40 + v), "#8a949f"))
            draw.rectangle((x, y, x + CELL, y + CELL), fill=paper)
            for target, fill in ((draw, ink), (shine, 255)):
                target.text((x + CELL / 2, y + CELL / 2), CODE[at % len(CODE)], font=letters, fill=fill, anchor="mm")
            at += 1
    colors.save(OUT / f"{name}-wall.png")
    light.save(OUT / f"{name}-glow.png")


def header(name):
    letters, width = cells()
    wall("hero", FIELD, 5, 0, {cell: (RED, "#ffffff") if letter == "_" else (WHITE, "#1f2328") for cell, letter in letters.items()})
    phone = name.endswith("-phone")
    for key, (_, w, _, d) in header_keys(width, phone).items():
        words, paper, ink = WORDS[key]
        face = Image.new("RGB", (int((w - .1) * 64), int(d * 64)), paper)
        ImageDraw.Draw(face).text((face.width / 2, face.height * .49), words, font=font(64 * (2.75 if phone else 1.98)), fill=ink, anchor="mm")
        face.save(OUT / f"{name}-{key}.png")


def html(jobs):
    """{file: (HTML, width, height, background, pixels of a unit)} -> pictures, drawn by Chrome"""
    with TemporaryDirectory() as folder, sync_playwright() as p:
        browser = p.chromium.launch(channel="chrome")
        page, sheet = browser.new_page(), Path(folder) / "face.html"
        for file, (inside, w, h, paper, unit) in jobs.items():
            page.set_viewport_size(dict(width=round(w * unit), height=round(h * unit)))
            sheet.write_text(f'<!doctype html><meta charset=utf-8><style>*{{margin:0}}html,body{{height:100%;background:{paper}}}'
                             f'body{{font:400 {unit}px "Cascadia Mono";overflow:hidden}}</style>{inside}', encoding="utf-8")
            page.goto(sheet.as_uri())
            page.evaluate("Promise.all([document.fonts.ready,...[...document.images].map(i=>i.decode())])")
            page.screenshot(path=OUT / file)
        browser.close()


def everything(names):
    jobs = {}
    for name in names:
        if name in HEADERS:
            header(name)
            continue
        s = SCENES[name]
        wall(name, s["field"], s["seed"], s["seed"] * 997, {cell: key["paint"] for cell, key in s.get("cells", {}).items()})
        for part in s["wides"] + s.get("caps", []):
            if "face" in part:
                jobs[f"{name}-{part['id']}.png"] = part["face"], part["w"], part["d"], part["paper"], 44
        if s.get("fruits"):
            jobs[f"{name}-cut.png"] = cut(), 10, 10, "#5d9410", 110
        for part in s.get("slabs", []):
            jobs[f"{name}-{part['id']}.png"] = part["face"], part["w"], part["h"], part.get("paper", "#000"), 110 if part["w"] < 12 else 84
    html(jobs)
