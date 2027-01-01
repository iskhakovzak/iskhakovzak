"""Draws the header: a wall of keys with the code of my accepted pull requests on them. The raised ones spell the name.

blender -b --factory-startup -P render/header.py -- <hero | hero-phone> <scale> <samples> <first frame> <last frame>
"""
import math
import random
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from letters import cells  # noqa: E402
from plan import FIELD, FPS, HEADERS, header_keys  # noqa: E402
from studio import Wave, area, arithmetic, bloom, body, camera, keycap, plastic, press, put, sheet, shoot, start  # noqa: E402

NAME, SCALE, SAMPLES, FIRST, LAST = (kind(v) for kind, v in zip((str, float, int, int, int), sys.argv[sys.argv.index("--") + 1:]))
OUT = HERE / "out"
PHONE = NAME.endswith("-phone")
C0, C1, R0, R1 = FIELD
LONG = HEADERS[NAME]["long"]
name, width = cells()
WIDE = header_keys(width, PHONE)  # the keys with words: x, width, y, depth
ax, aw, ay, ad = WIDE["ai"]
wave = Wave(ax + aw / 2 - .5, ay, 0, [.55], 27.0, 75.0, LONG)
scene = start(*(int(v * SCALE) for v in HEADERS[NAME]["size"]), SAMPLES)

# the small keys: one material for all of them, and each says through its object colour how it shines
wall = plastic("wall", rough=.38)
n, l, do = wall.node_tree.nodes, wall.node_tree.links, arithmetic(wall)
box = (C0 - .5, -R1 + .5, C1 - C0, R1 - R0)
mark = sheet(wall, OUT / "hero-glow.png", *box, "Non-Color")
l.new(sheet(wall, OUT / "hero-wall.png", *box), body(wall).inputs["Base Color"])
own = n.new("ShaderNodeSeparateColor")
l.new(n.new("ShaderNodeObjectInfo").outputs["Color"], own.inputs[0])
red = do("MULTIPLY", do("MULTIPLY", wave.shine(wall, .15), mark), 5.5)
white = do("MULTIPLY", do("MULTIPLY", own.outputs[0], mark), 2.0)
steady = do("MULTIPLY", own.outputs[1], .16)
mixed = n.new("ShaderNodeCombineColor")
for slot, (part, rest) in enumerate(((1, 1), (.10, .05), (.04, .02))):
    l.new(do("ADD", do("ADD", do("MULTIPLY", red, part), white), do("MULTIPLY", steady, rest)), mixed.inputs[slot])
l.new(mixed.outputs[0], body(wall).inputs["Emission Color"])
body(wall).inputs["Emission Strength"].default_value = 1

plate = plastic("plate", "#07090b", rough=.5)
body(plate).inputs["Emission Color"].default_value = (1, .06, .02, 1)
plate.node_tree.links.new(arithmetic(plate)("MULTIPLY", wave.shine(plate, .11), 8.5), body(plate).inputs["Emission Strength"])
put("plate", keycap("plate", 240, 240, .02, r=1, taper=0, bevel=.005, dish=0), (25, 0, -.1), plate)

cap = keycap("cap", steps=5, rounds=5)
cap.materials.append(wall)
keys = {}
for r in range(R0, R1):
    for c in range(C0, C1):
        if any(x - 1.05 < c < x + w + .05 and abs(-r - y) < d / 2 + .5 for x, w, y, d in WIDE.values()):
            continue
        o = put(f"key {c} {r}", cap, (c, -r, .5 if (c, r) in name else 0))
        o.color = (0, 1 if name.get((c, r)) == "_" else 0, 0, 1)
        keys[c, r] = o

wides = {}
for key, (x, w, y, d) in WIDE.items():
    m = plastic(key, "#ffffff", rough=.34, grain=16)
    color = sheet(m, OUT / f"{NAME}-{key}.png", x - .45, y - d / 2, w - .1, d)
    m.node_tree.links.new(color, body(m).inputs["Base Color"])
    if key == "ai":
        m.node_tree.links.new(color, body(m).inputs["Emission Color"])
        body(m).inputs["Emission Strength"].default_value = .25
    wides[key] = put(key, keycap(key, w - .1, d, 1.15, r=.34, taper=.24, bevel=.18, dish=.06, steps=10, rounds=8), (x + w / 2 - .5, y, .1), m)

bar = [c for (c, r), letter in name.items() if letter == "_"]
middle = (min(bar) + max(bar)) / 2
POWER = 1700 * aw * ad / 62
under_bar = area("under the bar", (middle, -9.5, .02), (middle, -9.5, 5), max(bar) - min(bar) + 1.8, 800, "#ff2c14", 2.9)
under_ai = area("under the red key", (wave.x, ay, .02), (wave.x, ay, 5), aw + .9, POWER, "#ff2c14", ad + .9)
area("window", (-14, 26, 30), (18, -6, 0), 46, 21000, "#e6eeff", 10)
area("top", (4, -16, 46), (22, -8, 0), 26, 12500, "#ffffff", 20)
area("side", (88, 10, 20), (36, -6, 0), 8, 17000, "#cfe0ff", 40)
rise, distance, look, lens = (math.radians(60), 72.5, -11.4, 48.5) if PHONE else (math.radians(57), 70, -7.2, 44)
cx = (width - 1) / 2
camera((cx, look - distance * math.cos(rise), distance * math.sin(rise)), (cx, look, 0), lens, (cx, -7, 1), .045)
bloom(scene, .9, .35)

# someone types on the wall: (moment, column, row) of every key that is hit
rnd = random.Random(11)
typed = []
for row, column, at in ((-4, 2, 2.35), (4, 11, 2.6), (12, 6, 2.5), (-7, 26, 2.9), (19, 20, 3.0), (2, 31, 3.15), (-2, 36, 3.5), (18, 4, 3.7),
                        (11, 22, 3.6), (7, 20, 3.9), (-5, 8, 4.1)):
    for i in range(rnd.randint(9, 15)):
        typed.append((at, column + i, row))
        at += rnd.choice((.07, .08, .09, .1, .14))


def typing(time):
    """{key: (how deep it is, how bright its letter is)}"""
    hits = {}
    for at, c, r in typed:
        since = (time - at) % LONG
        deep = press(since if since < 3 else since - LONG)
        light = math.exp(-max(since - .05, 0) / .32) * min(since / .05, 1) if since < 2 else 0
        if deep or light > .01:
            before = hits.get((c, r), (0, 0))
            hits[c, r] = max(deep, before[0], key=abs), max(light, before[1])
    return hits


def pose(time):
    for m in (wall, plate):
        m.node_tree.nodes["time"].outputs[0].default_value = time
    hits = typing(time)
    blink = press(time - 3.2) + press(time - 3.62)  # the cursor is hit twice
    for (c, r), o in keys.items():
        letter = name.get((c, r))
        deep, light = hits.get((c, r), (0, 0))
        o.location.z = ((.5 if letter else 0) - wave.push(time, c, -r, .25, 80) * (.4 if letter else .3) - deep * .3
                        - (blink * .36 if letter == "_" else 0))
        o.color[0] = light
    hit = press(time - .48)
    for key, o in wides.items():
        x, w, y, _ = WIDE[key]
        o.location.z = .1 - (hit * .62 if key == "ai" else press(time - .55 - wave.far(x + w / 2 - .5, y) * .6 / wave.speed) * .2)
    under_bar.data.energy = 800 * (1 + 1.6 * max(blink, 0))
    under_ai.data.energy = POWER * (1 + 2.2 * max(hit, 0))


for frame in range(FIRST, LAST + 1):
    pose(frame / FPS % LONG)
    shoot(OUT / NAME / f"{frame:03d}.png")
