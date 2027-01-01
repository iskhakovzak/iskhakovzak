"""Saves the letters of Cascadia Mono (SIL Open Font License) as outlines in glyphs.json.

draw.py puts the pictures together from them, so they look the same on every device and need no font.
Only needed again for new characters: pip install uharfbuzz, then python assets/glyphs.py on Windows 11.
"""
import json
from pathlib import Path

import uharfbuzz as hb

FACE = hb.Face(hb.Blob.from_file_path("C:/Windows/Fonts/CascadiaMono.ttf"))
K = 100 / FACE.upem  # outlines are saved at size 100


def outline(char, weight):
    font = hb.Font(FACE)
    font.set_variations({"wght": weight})
    d = []

    def add(letter):
        return lambda *v: d.append(letter + " ".join(f"{(-n if i % 2 else n) * K:.1f}" for i, n in enumerate(v[:-1])))

    funcs = hb.DrawFuncs()
    funcs.set_move_to_func(add("M"))
    funcs.set_line_to_func(add("L"))
    funcs.set_quadratic_to_func(add("Q"))
    funcs.set_cubic_to_func(add("C"))
    funcs.set_close_path_func(lambda _: d.append("Z"))
    font.draw_glyph(font.get_nominal_glyph(ord(char)), funcs, None)
    return "".join(d)


chars = [chr(n) for n in range(33, 127)] + list("“”’…")
Path(__file__).with_name("glyphs.json").write_text(json.dumps(
    {name: {c: outline(c, weight) for c in chars} for name, weight in (("r", 400), ("b", 700))},
    separators=(",", ":")) + "\n", encoding="utf-8", newline="\n")
