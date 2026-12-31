"""Draws how the products work: small isometric scenes in which red is the part that AI does.

They hold no data and change only by hand. Run after a change: python scenes.py
"""
import json

from draw import ADV, OUT, THEMES, Sheet
from iso import C, TOP, Space, path, shade, write

LOGOS = json.loads((OUT / "logos.json").read_text(encoding="utf-8"))
# simple signs in a square of 24
SIGNS = {
    "phone": "M4.2 2.5h4.3l2.2 5.6-2.9 2c1.2 2.5 3.1 4.5 5.7 5.7l2-2.9 5.6 2.2v4.3c0 1-.8 1.7-1.7 1.6"
             "C10.6 20.6 3.2 13.2 2.6 4.3c-.1-1 .7-1.8 1.6-1.8z",
    "clock": "M12 1.8a10.2 10.2 0 1 1 0 20.4 10.2 10.2 0 0 1 0-20.4zm0 3a7.2 7.2 0 1 0 0 14.4 7.2 7.2 0 0 0 0-14.4z"
             "M10.7 7h2.6v3.9h4v2.6h-6.6z",
    "calendar": "M3 4h4V2h2.5v2h5V2H17v2h4v17H3zM5.5 9.5v9h13v-9zM12.5 12.5h4v4h-4z",
    "person": "M12 3a4.6 4.6 0 1 1 0 9.2A4.6 4.6 0 0 1 12 3zM3 21.5c0-4.9 4-7.5 9-7.5s9 2.6 9 7.5z",
    "card": "M2 4.5h20v15H2zM2 8h20v3.5H2zM5 14.5h6v2H5z",
}
# surface, front left side, front right side
RED, PALE = ("#d92d1a", "#a82214", "#7d180d"), ("#eef1f4", "#bac3cc", "#8f99a4")
DARK, WHITE = ("#363e48", "#262c34", "#1a1f25"), ("#ffffff", "#c9d1d9", "#a3adb8")
GOLD, CARTON = ("#f0bd4a", "#c48f2a", "#a27320"), ("#d9a86f", "#b98549", "#96683a")
CYAN, GRAY = ("#35c6e6", "#1f93ad", "#166f83"), ("#6e7a87", "#515b66", "#3d454e")
INK, SOFT = "#1f2328", "#59636e"
CHANNELS = (("Telegram", "Telegram"), ("WhatsApp", "WhatsApp"), ("Instagram", "Instagram"), ("Phone call", "phone"))
TOOLS = (("Free slots", "clock"), ("Booking", "calendar"), ("Lead in CRM", "person"), ("Payment link", "card"))
STEPS = ("reads the conversation", "searches the knowledge", "works through its tools")
# what comes out, and the numbers of the messages that end this way
ENDS = (("Answers", ("in the client's", "language"), (0, 1, 3)), ("Asks for approval", ("before spending", "or posting"), ()),
        ("Hands over", ("to a person", "when needed"), (2,)))
TURN, WHOLE = 4.6, 18.4  # seconds for one message and for all four


def sides(color):
    return "#" + color, shade(color, .74), shade(color, .56)


def sign(name, size, fill, matrix):
    """A logo or a simple sign with its middle at the given place of a surface."""
    a, b, c, d, e, f = matrix
    k, e, f = size / 24, e - (a + c) * size / 2, f - (b + d) * size / 2
    return (f'<path fill="{fill}" fill-rule="evenodd" transform="matrix({a * k:.4f} {b * k:.4f} {c * k:.4f} {d * k:.4f} {e:.1f} {f:.1f})" '
            f'd="{SIGNS.get(name) or LOGOS[name][1]}"/>')


def frames(name, whole, *points):
    """Keyframes from (second, css) pairs."""
    return f"@keyframes {name}{{" + "".join(f"{t / whole * 100:.2f}%{{{css}}}" for t, css in points) + "}"


def cable(space, points, r=12):
    """A cable on the ground that turns with round corners."""
    d = "M{:.1f} {:.1f}".format(*space.at(*points[0]))
    for before, corner, after in zip(points, points[1:], points[2:]):
        ends = []
        for other in (before, after):
            long = abs(other[0] - corner[0]) + abs(other[1] - corner[1])
            k = min(r, long / 2) / long if long else 0
            ends.append(space.at(corner[0] + (other[0] - corner[0]) * k, corner[1] + (other[1] - corner[1]) * k))
        d += "L{:.1f} {:.1f}Q{:.1f} {:.1f} {:.1f} {:.1f}".format(*ends[0], *space.at(*corner), *ends[1])
    return d + "L{:.1f} {:.1f}".format(*space.at(*points[-1]))


def laid(p, d, *runs, thick=3.5):
    """The cable d and the messages that run along it: (class, delay)."""
    out = f'<path d="{d}" fill="none" stroke="{p.c["line"]}" stroke-width="{thick}" stroke-linecap="round"/>'
    for name, delay in runs:
        out += (f'<path class="run {name}" style="animation-delay:{delay:g}s" pathLength="100" d="{d}" fill="none" '
                f'stroke="{p.c["pen"]}" stroke-width="{thick * 1.45:.1f}" stroke-linecap="round"/>')
    return out


def key(space, x, y, w, d, h, colors, mark="", inset=3.5, r=6, edge=""):
    around, top = space.cap(x, y, w, d, h, colors, inset=inset, r=r)
    return f'{around}<path fill="{colors[0]}"{edge} d="{top}"/>{mark}'


def moved(drawing, name, *delays):
    """The drawing in a group for every time it moves."""
    for delay in delays:
        drawing = f'<g class="{name}" style="animation-delay:{delay:g}s">{drawing}</g>'
    return drawing


def play(seconds):
    """The animations by the name of their class: {class: seconds of one round}."""
    return ("@media(prefers-reduced-motion:no-preference){"
            + "".join(f".{name}{{animation:{name} {time:g}s linear infinite}}" for name, time in seconds.items()) + "}")


def office_motion(down):
    """The timetable of the AI employee; down: how far the big key goes."""
    still, hidden = "transform:none", "stroke-dashoffset:13;opacity:0"
    css = (".run{stroke-dasharray:12 200;stroke-dashoffset:13;opacity:0}.lamp,.lit{opacity:0}"
           + play({**dict.fromkeys(("hit", "in", "use", "tool", "done", "end", "lit"), WHOLE),
                   **dict.fromkeys(("ask", "lift", "brain", "l0", "l1", "l2"), TURN)}))
    for name, start, depth in (("hit", 0, 6), ("tool", 2.75, 6), ("end", 3.62, 6), ("brain", .88, down)):
        time = TURN if name == "brain" else WHOLE
        css += frames(name, time, (0, still), (start, still), (start + .08, f"transform:translateY({depth}px)"),
                      (start + .18, f"transform:translateY({depth}px)"), (start + .36, still), (time, still))
    css += frames("lit", WHOLE, (0, "opacity:0"), (3.66, "opacity:0"), (3.7, "opacity:1"), (4.9, "opacity:1"), (5.3, "opacity:0"),
                  (WHOLE, "opacity:0"))
    for name, a, b in (("in", .16, .9), ("use", 2.3, 2.8), ("done", 3.15, 3.68)):
        css += frames(name, WHOLE, (0, hidden), (a, hidden), (a + .01, "stroke-dashoffset:13;opacity:1"), (b, "stroke-dashoffset:-90;opacity:1"),
                      (b + .06, "stroke-dashoffset:-101;opacity:0"), (WHOLE, "stroke-dashoffset:-101;opacity:0"))
    css += (frames("ask", TURN, (0, hidden), (1.4, hidden), (1.41, "stroke-dashoffset:13;opacity:1"), (1.75, "stroke-dashoffset:-90;opacity:1"),
                   (1.95, "stroke-dashoffset:-90;opacity:1"), (2.28, "stroke-dashoffset:13;opacity:1"), (2.3, hidden), (TURN, hidden))
            + frames("lift", TURN, (0, still), (1.7, still), (1.82, "transform:translateY(-9px)"), (1.95, "transform:translateY(-9px)"),
                     (2.1, still), (TURN, still)))
    for i, (a, b) in enumerate(((.95, 1.4), (1.4, 2.28), (2.28, 3.15))):
        css += frames(f"l{i}", TURN, (0, "opacity:0"), (a, "opacity:0"), (a + .02, "opacity:1"), (b, "opacity:1"), (b + .12, "opacity:0"),
                      (TURN, "opacity:0"))
    return css


def employee(theme):
    """The AI employee of WS Office: a message comes in over a cable, the big key works, an answer goes out."""
    p = Sheet(800, theme)
    space = Space(374, 128)
    wide, deep = 210, 150
    ground, channels, tools, ends = [], [], [], []

    def flat(x, y, z=0):
        return *TOP, *space.at(x, y, z)

    for i, (name, icon) in enumerate(CHANNELS):
        y, into, bend = i * 58 - 35, 45 + i * 20, (-30, -58, -58, -30)[i]
        ground.append(laid(p, cable(space, [(-104, y + 23), (bend, y + 23), (bend, into), (4, into)]), ("in", i * TURN)))
        colors = sides(LOGOS[icon][0]) if icon in LOGOS else PALE
        mark = sign(icon, 25, "#ffffff" if icon in LOGOS else INK, flat(-127, y + 23, 13))
        channels.append(moved(key(space, -150, y, 46, 46, 13, colors, mark), "hit", i * TURN))
        ground.append(write(p, name, 13.5, "r", p.c["ink"], flat(-168 - len(name) * ADV * 13.5, y + 28)))
    # the knowledge: a pile of papers behind the employee, the upper sheet is lifted
    ground.append(laid(p, cable(space, [(105, 4), (105, -78)]), ("ask", 0)))
    papers = ""
    for k in range(5):
        x, y, z = 68 + (0, 3, -2, 2, 0)[k], -140 + (0, -2, 2, 0, 1)[k], k * 6
        sheet = space.block(x, y, z, 74, 62, 5, (PALE, ("#dfe5ea", "#b0b9c3", "#858f9a"))[k % 2])
        if k == 4:
            sheet = moved(sheet + "".join(space.block(x + 10, y + at, z + 5, long, 4, 0, ("#8f99a4",) * 3)
                                          for at, long in ((12, 52), (24, 44), (36, 50))), "lift", 0)
        papers += sheet
    ground.append(write(p, "Company knowledge", 13.5, "r", p.c["ink"], flat(160, -108)))
    for i, (name, icon) in enumerate(TOOLS):
        y, out, bend = i * 58 - 35, 45 + i * 20, wide + (30, 58, 58, 30)[i]
        ground.append(laid(p, cable(space, [(wide - 4, out), (bend, out), (bend, y + 23), (wide + 98, y + 23)]), ("use", i * TURN)))
        mark = sign(icon, 25, INK, flat(wide + 121, y + 23, 13))
        tools.append(moved(key(space, wide + 98, y, 46, 46, 13, PALE, mark), "tool", i * TURN))
        ground.append(write(p, name, 13.5, "r", p.c["ink"], flat(wide + 158, y + 28)))
    for i, (name, notes, turns) in enumerate(ENDS):
        x, y, w = -112 + i * 152, 246, 140
        middle, out = x + w / 2, (70, 105, 140)[i]
        way = [(out, deep - 4), (out, y + 4)] if i == 1 else [(out, deep - 4), (out, 198), (middle, 198), (middle, y + 4)]
        ground.append(laid(p, cable(space, way), *(("done", t * TURN) for t in turns)))
        lit = "".join(moved(f'<path fill="{RED[0]}" d="{space.cap(x, y, w, 40, 13, RED, inset=3.5, r=6)[1]}"/>'
                            + write(p, name, 12, "b", "#ffffff", flat(middle, y + 24.5, 13), True), "lit", t * TURN) for t in turns)
        ends.append(moved(key(space, x, y, w, 40, 13, PALE, write(p, name, 12, "b", INK, flat(middle, y + 24.5, 13), True) + lit),
                          "end", *(t * TURN for t in turns)))
        ground += [write(p, note, 11.5, "r", p.c["soft"], flat(middle, y + 58 + 15 * j), True) for j, note in enumerate(notes)]
    face = write(p, "AI employee", 24, "b", "#ffffff", flat(20, 42, 28))
    for i, step in enumerate(STEPS):
        y = 70 + i * 23
        lx, ly = space.at(26, y - 4, 28)
        face += (f'<ellipse cx="{lx:.1f}" cy="{ly:.1f}" rx="4.9" ry="2.8" fill="#8f1c10"/>'
                 f'<ellipse class="lamp l{i}" cx="{lx:.1f}" cy="{ly:.1f}" rx="4.9" ry="2.8" fill="#ffffff"/>'
                 + write(p, step, 11.8, "r", "#ffffff", flat(38, y, 28)))
    # from the back to the front
    p.items = [*ground, *channels, papers, moved(key(space, 0, 0, wide, deep, 28, RED, face, 6, 14), "brain", 0), *tools, *ends]
    p.save(f"agent-{theme}.svg", space.at(463, 171)[1] + 7, "How an AI employee of WS Office works", office_motion(9))


def low(x, y, w, h, colors, lip, r=5):
    """A key seen from the front: its lower edge is in the shade."""
    return (f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="{r}" fill="{colors[1]}"/>'
            f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h - lip:.1f}" rx="{r}" fill="{colors[0]}"/>')


def employee_phone(theme):
    p = Sheet(340, theme)
    wide, step = 79, 87
    lines, tops = [], []

    def curve(x1, y1, x2, y2):
        m = (y1 + y2) / 2
        return f"M{x1:.1f} {y1:.1f}C{x1:.1f} {m:.1f} {x2:.1f} {m:.1f} {x2:.1f} {y2:.1f}"

    for i, (name, icon) in enumerate(CHANNELS):
        x = i * step
        colors = sides(LOGOS[icon][0]) if icon in LOGOS else PALE
        mark = sign(icon, 24, "#ffffff" if icon in LOGOS else INK, (1, 0, 0, 1, x + wide / 2, 20))
        tops.append(moved(low(x, 0, wide, 46, colors, 6) + mark, "hit", i * TURN))
        p.text(name, x + wide / 2, 62, 11, anchor="middle")
        lines.append(laid(p, curve(x + wide / 2, 71, 170 + (i - 1.5) * 24, 104), ("in", i * TURN), thick=2.6))
    face = write(p, "AI employee", 21, "b", "#ffffff", (1, 0, 0, 1, 18, 133))
    for i, words in enumerate(STEPS):
        y = 159 + i * 21
        face += (f'<circle cx="23" cy="{y - 4.5}" r="4" fill="#8f1c10"/><circle class="lamp l{i}" cx="23" cy="{y - 4.5}" r="4" fill="#fff"/>'
                 + write(p, words, 13.2, "r", "#ffffff", (1, 0, 0, 1, 36, y)))
    tops.append(moved(low(0, 102, 340, 128, RED, 9, 8) + face, "brain", 0))
    for i, (name, icon) in enumerate(TOOLS):
        x = i * step
        lines.append(laid(p, curve(170 + (i - 1.5) * 24, 228, x + wide / 2, 260), ("use", i * TURN), thick=2.6))
        tops.append(moved(low(x, 258, wide, 46, PALE, 6) + sign(icon, 23, INK, (1, 0, 0, 1, x + wide / 2, 278)), "tool", i * TURN))
        for j, word in enumerate(name.split(" ", 1)):
            p.text(word, x + wide / 2, 320 + j * 13, 11, anchor="middle")
    for i, (name, notes, turns) in enumerate(ENDS):
        y = 352 + i * 50
        lit = "".join(moved(f'<rect y="{y}" width="150" height="38" rx="5" fill="{RED[0]}"/>'
                            + write(p, name, 12.5, "b", "#ffffff", (1, 0, 0, 1, 75, y + 23.5), True), "lit", t * TURN) for t in turns)
        tops.append(moved(low(0, y, 150, 43, PALE, 5) + write(p, name, 12.5, "b", INK, (1, 0, 0, 1, 75, y + 23.5), True) + lit,
                          "end", *(t * TURN for t in turns)))
        for j, note in enumerate(notes):
            p.text(note, 163, y + 17 + j * 15, 12, "soft")
    p.items = lines + p.items + tops
    p.save(f"agent-phone-{theme}.svg", 498, "How an AI employee of WS Office works", office_motion(5))


def plate(d, color, side, h):
    """A flat thing of any shape that has a thickness."""
    below = "".join(f'<path transform="translate(0 {i})" d="{d}"/>' for i in range(h, 0, -1))
    return f'<g fill="{side}">{below}</g><path fill="{color}" d="{d}"/>'


def coins(space, x, y, z, r, count):
    """A pile of coins."""
    rx, ry, h = r * 1.2247, r * .7071, 5
    out = ""
    for i in range(count):
        cx, cy = space.at(x, y, z + i * h)
        out += (f'<path fill="{GOLD[1]}" d="M{cx - rx:.1f} {cy - h:.1f}v{h}a{rx:.1f} {ry:.1f} 0 0 0 {rx:.1f} {ry:.1f}v-{h}z"/>'
                f'<path fill="{GOLD[2]}" d="M{cx + rx:.1f} {cy - h:.1f}v{h}a{rx:.1f} {ry:.1f} 0 0 1 {-rx:.1f} {ry:.1f}v-{h}z"/>'
                f'<ellipse cx="{cx:.1f}" cy="{cy - h:.1f}" rx="{rx:.1f}" ry="{ry:.1f}" fill="{GOLD[0]}" stroke="{GOLD[1]}" stroke-width=".8"/>')
    return out


def turnover(theme, phone):
    """WS_CRM: one message goes through the whole sale. The first key is red, there Claude reads the message."""
    k, wide = (.66, 340) if phone else (1, 800)
    p = Sheet(wide, theme)
    size, high, beat, whole = 88, 16, .95, 7.6
    # the middles of the keys: a row, or on a phone three and then two back
    spots = [(79, 0), (237, 0), (395, 0), (300, 184), (142, 184)] if phone else [(80 + 160 * i, 0) for i in range(5)]
    names = ("Message", "Deal", "Invoice", "Payment", "Shipment")
    cables, keys = [], []
    for i, (cx, down) in enumerate(spots):
        space = Space(cx, 42 + down)
        z, back = high, phone and i > 2

        def on_top(points, up=0):
            return path([space.at(*q, z + up) for q in points])

        if i < 4:
            dx, dy = spots[i + 1][0] - cx, spots[i + 1][1] - down
            nx, ny = dx / 2 / C + dy, dy - dx / 2 / C  # where the next key stands, on the ground of this one
            if dy:
                way = [(size - 4, 44), (nx + 44, 44), (nx + 44, ny + 4)]
            elif back:
                way = [(44, size - 4), (44, ny + 44), (nx + size - 4, ny + 44)]
            else:
                way = [(size - 4, 44), (nx + 44, 44), (nx + 44, ny + size - 4)]
            cables.append(laid(p, cable(space, way), ("go", i * beat)))
        if i == 0:
            tail = [space.at(*q, z + 7) for q in ((26, 62), (26, 75), (41, 62))]
            shape = space.outline(19, 24, 53, 39, z + 7, 9) + path(tail)
            thing = plate(shape, WHITE[0], "#c9d1d9", 6) + "".join(
                f'<ellipse cx="{x:.1f}" cy="{y:.1f}" rx="4.7" ry="2.7" fill="{RED[0]}"/>'
                for x, y in (space.at(32.5 + 13 * n, 43.5, z + 7) for n in range(3)))
        elif i == 1:
            thing = "".join(f'<path fill="#20262d" d="{on_top([(x, 12), (x + 19, 12), (x + 19, 76), (x, 76)])}"/>' for x in (12, 34.5, 57))
            thing += space.block(14, 15, z, 15, 16, 4, WHITE) + space.block(14, 36, z, 15, 16, 4, WHITE) + space.block(59, 15, z, 15, 16, 4, WHITE)
            keys.append(None)
        elif i == 2:
            sheet = [(21, 17), (69, 17), (69, 75), (21, 75)]
            thing = plate(on_top(sheet, 6), WHITE[0], "#c9d1d9", 4) + "".join(
                f'<path fill="{color}" d="{on_top([(x, y), (x + w, y), (x + w, y + t), (x, y + t)], 6)}"/>'
                for x, y, w, t, color in ((27, 23, 20, 5, INK), (27, 35, 36, 2.5, "#8c959f"), (27, 42, 36, 2.5, "#8c959f"),
                                          (27, 49, 24, 2.5, "#8c959f"), (45, 62, 18, 6, INK)))
        elif i == 3:
            thing = coins(space, 30, 30, z, 13, 4) + coins(space, 62, 32, z, 13, 2) + coins(space, 42, 62, z, 13, 3)
        else:
            thing = (space.block(20, 20, z, 48, 48, 32, CARTON)
                     + f'<path fill="#f1dcb9" d="{on_top([(39, 20), (49, 20), (49, 68), (39, 68)], 32)}"/>'
                     + path_of(space, [(39, 68, z + 32), (49, 68, z + 32), (49, 68, z + 22), (39, 68, z + 22)], "#d8bf94")
                     + path_of(space, [(68, 60, z + 14), (68, 44, z + 14), (68, 44, z + 5), (68, 60, z + 5)], "#f1dcb9"))
        shadow = {0: [(19, 24), (72, 24), (72, 63), (19, 63)], 2: [(21, 17), (69, 17), (69, 75), (21, 75)]}.get(i)
        under = f'<path fill="#000" opacity=".22" d="{on_top(shadow)}"/>' if shadow else ""
        if i == 1:  # the board stays, its middle card moves
            keys.pop()
            thing += moved(space.block(36.5, 15, z, 15, 16, 4, WHITE), "jump", i * beat)
        else:
            thing = under + moved(thing, "jump", i * beat)
        colors = DARK if i else RED
        edge = ' stroke="#4b535d" stroke-width=".8"' if i else ""
        keys.append(moved(key(space, 0, 0, size, size, high, colors, thing, 4, 9, edge), "press", i * beat))
    group = "".join(cables) + "".join(keys)
    p.items = [f'<g transform="scale({k})">{group}</g>' if phone else group]
    for name, (cx, down) in zip(names, spots):
        p.text(name, cx * k, (42 + down + 88) * k + (18 if phone else 33), 12.5 if phone else 15, "ink", "b", "middle")
    still = "transform:none"
    css = (".run{stroke-dasharray:14 200;stroke-dashoffset:15;opacity:0}" + play(dict.fromkeys(("press", "jump", "go"), whole))
           + frames("press", whole, (0, still), (.08, "transform:translateY(7px)"), (.18, "transform:translateY(7px)"), (.4, still), (whole, still))
           + frames("jump", whole, (0, still), (.16, still), (.34, "transform:translateY(-8px)"), (.55, still), (whole, still))
           + frames("go", whole, (0, "stroke-dashoffset:15;opacity:0"), (.3, "stroke-dashoffset:15;opacity:0"), (.31, "stroke-dashoffset:15;opacity:1"),
                    (.92, "stroke-dashoffset:-88;opacity:1"), (1, "stroke-dashoffset:-101;opacity:0"), (whole, "stroke-dashoffset:-101;opacity:0")))
    height = (42 + spots[-1][1] + 88) * k + (24 if phone else 40)
    p.save(f"crm{'-phone' if phone else ''}-{theme}.svg", height, "One flow in WS_CRM: " + ", ".join(names).lower(), css)


def path_of(space, points, fill):
    return space.face(points, fill)


# open, close, lowest and highest price of each candle of the example
CANDLES = ((26, 34, 20, 41), (34, 29, 23, 39), (29, 39, 24, 45), (39, 33, 27, 44), (33, 23, 17, 38), (23, 16, 9, 29), (16, 24, 10, 30),
           (24, 37, 18, 43), (37, 50, 32, 55), (50, 44, 38, 56), (44, 58, 39, 64), (58, 71, 53, 77), (71, 64, 57, 76))
SCALE = 1.62  # length of one unit of price
CHECKS = ("the market that day", "your own statistics", "your playbook", "risk and emotions")


def trade(theme, phone):
    """WS_LEXX: Claude goes over a finished trade and gives it a grade."""
    p = Sheet(340 if phone else 800, theme)
    step, deep, whole, sweep = 26, 156, 8, 3.4
    long = len(CANDLES) * step + 20
    k = .755 if phone else .96
    space = Space(deep * C + 1, 8)
    edge = ' stroke="#3d444d" stroke-width="1"'

    def price(v):
        return deep - 24 - v * SCALE

    board = space.slab(0, 0, long, deep, 16, 14, ("#1a1f26", "#0a0d11", "#050709"), edge=edge)
    board += "".join(space.face([(10, price(v)), (long - 10, price(v)), (long - 10, price(v) + .9), (10, price(v) + .9)], "#2d343d")
                     for v in (10, 30, 50, 70))
    start, end = 7, 11  # the candles of the entry and of the exit
    x1, x2 = 10 + start * step + 13, 10 + end * step + 13
    board += space.face([(x1, price(70)), (x2, price(70)), (x2, price(27)), (x1, price(27))], CYAN[0], ' opacity=".2"')
    for x, v, word in ((x1, 27, "entry"), (x2, 70, "exit")):
        board += (space.face([(x - .6, price(v)), (x + .6, price(v)), (x + .6, deep - 20), (x - .6, deep - 20)], "#9198a1")
                  + write(p, word, 11.5, "r", "#e6edf3", (*TOP, *space.at(x, deep - 8)), True))
    board += write(p, "example", 11.5, "r", "#9198a1", (*TOP, *space.at(14, 14)))
    for i, (a, b, lowest, highest) in enumerate(CANDLES):
        x, colors = 10 + i * step, CYAN if b > a else GRAY
        board += (space.block(x + 11.5, price(highest), 0, 3, price(lowest) - price(highest), 2, colors)
                  + space.block(x + 5, price(max(a, b)), 0, 16, abs(a - b) * SCALE, 6, colors))
    dx, dy = (long - 10) * C, (long - 10) / 2
    ends, high = (-2, deep + 2), 38
    scan = (space.face([(5, ends[0], 0), (5, ends[1], 0), (5, ends[1], high), (5, ends[0], high)], "#f4503d", ' opacity=".34"')
            + space.face([(3, ends[0], 0), (7, ends[0], 0), (7, ends[1], 0), (3, ends[1], 0)], "#ff6a55")
            + space.face([(5, ends[0], high), (5, ends[1], high), (5, ends[1], high - 1.5), (5, ends[0], high - 1.5)], "#ff8a78"))
    board += f'<g class="scan" style="transform:translate({dx * .62:.1f}px,{dy * .62:.1f}px)">{scan}</g>'
    p.items.append(f'<g transform="translate(0 {24 if phone else 28}) scale({k})">{board}</g>')
    tall = (space.at(long, deep)[1] + 16) * k + (24 if phone else 28)
    left, y, size, pitch = (4, tall + 30, 14, 25) if phone else (476, 58, 16, 30)
    for i, words in enumerate(CHECKS):
        cy = y + i * pitch
        p.items.append(f'<circle cx="{left + 6}" cy="{cy - size * .32:.1f}" r="5.5" fill="{p.c["line"]}"/>'
                       f'<circle class="on o{i}" cx="{left + 6}" cy="{cy - size * .32:.1f}" r="5.5" fill="{p.c["pen"]}"/>')
        p.text(words, left + 24, cy, size)
    y += len(CHECKS) * pitch + (4 if phone else 10)
    side = 62 if phone else 74
    p.items.append(f'<g class="grade">{low(left, y, side, side + 8, RED, 8, 7)}'
                   + write(p, "B", side * .72, "b", "#ffffff", (1, 0, 0, 1, left + side / 2, y + side * .755), True) + "</g>")
    for i, words in enumerate(("a grade from A to F", "strengths and mistakes", "what to do next time")):
        p.text(words, left + side + 18, y + side * .28 + i * (size + 7), size, "soft" if i else "ink", "r" if i else "b")
    still, away = "transform:none", f"transform:translate({dx:.1f}px,{dy:.1f}px)"
    css = ("@media(prefers-reduced-motion:no-preference){" + f".scan{{animation:scan {whole}s infinite}}.grade{{animation:grade {whole}s infinite}}"
           + "".join(f".o{i}{{animation:o{i} {whole}s linear infinite}}" for i in range(4)) + "}"
           + frames("scan", whole, (0, still + ";opacity:0"), (.25, still + ";opacity:1;animation-timing-function:cubic-bezier(.45,.05,.55,.95)"),
                    (sweep, away + ";opacity:1"), (sweep + .3, away + ";opacity:0"), (whole, away + ";opacity:0"))
           + frames("grade", whole, (0, "transform:translateY(8px);opacity:0"),
                    (sweep + .35, "transform:translateY(-26px);opacity:0;animation-timing-function:cubic-bezier(.5,0,.8,.6)"),
                    (sweep + .6, "transform:translateY(5px);opacity:1"), (sweep + .8, still + ";opacity:1"), (whole - .4, still + ";opacity:1"),
                    (whole, still + ";opacity:0"))
           + "".join(frames(f"o{i}", whole, (0, "opacity:0"), (.8 * i + .7, "opacity:0"), (.8 * i + .75, "opacity:1"), (whole - .4, "opacity:1"),
                            (whole, "opacity:0")) for i in range(4)))
    height = y + side + 14 if phone else max(tall, y + side + 10) + 2
    p.save(f"lexx{'-phone' if phone else ''}-{theme}.svg", height, "How Claude reviews a trade in WS_LEXX", css)


def everything():
    for theme in THEMES:
        employee(theme)
        employee_phone(theme)
        for phone in (False, True):
            turnover(theme, phone)
            trade(theme, phone)


if __name__ == "__main__":
    everything()
