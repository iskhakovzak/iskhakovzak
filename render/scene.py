"""Draws a scene of plan.py on the wall of keys.

blender -b --factory-startup -P render/scene.py -- <scene> <scale> <samples> <first frame> <last frame>
"""
import math
import sys
from pathlib import Path

import bmesh
import bpy
from mathutils import Matrix

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from plan import FPS, SCENES  # noqa: E402
from studio import (Wave, area, arithmetic, bloom, body, camera, keycap, linear, outline, plastic, press, put, sheet, shoot,  # noqa: E402
                    start)

NAME, SCALE, SAMPLES, FIRST, LAST = (kind(v) for kind, v in zip((str, float, int, int, int), sys.argv[sys.argv.index("--") + 1:]))
OUT = HERE / "out"
S = SCENES[NAME]
LONG, HITS, CELLS = S["long"], S.get("hits", []), S.get("cells", {})
HUE, LIGHT = S.get("hue", (1, .10, .04)), S.get("light", "#ff2c14")  # of the wave
C0, C1, R0, R1 = S["field"]
LARGE = S["wides"] + S.get("caps", [])
RED = next(key for key in S["wides"] if key.get("red"))
wave = Wave(RED["x"] + RED["w"] / 2, RED["y"], RED["w"] / 2 - 1, S["waves"], S.get("speed", 21.0), S.get("reach", 60.0), LONG, S.get("power", 1.0))


def up(x, y, z=0):
    return Matrix.Translation((x, y, z))


def turned(degrees, axis="Z"):
    return Matrix.Rotation(math.radians(degrees), 4, axis)


def small_keys():
    """One material for all small keys. The object colour says how brightly a key shines and how faded its paint is."""
    m = plastic("wall", rough=.38)
    n, l, do, b = m.node_tree.nodes, m.node_tree.links, arithmetic(m), body(m)
    box = (C0 - .5, -R1 + .5, C1 - C0, R1 - R0)
    paint, mark = sheet(m, OUT / f"{NAME}-wall.png", *box), sheet(m, OUT / f"{NAME}-glow.png", *box, "Non-Color")
    own = n.new("ShaderNodeSeparateColor")
    l.new(n.new("ShaderNodeObjectInfo").outputs["Color"], own.inputs[0])
    shine, faded = own.outputs[1], own.outputs[2]
    color = n.new("ShaderNodeMixRGB")
    l.new(faded, color.inputs[0])
    l.new(paint, color.inputs[1])
    color.inputs[2].default_value = linear("#1e2228")
    l.new(color.outputs[0], b.inputs["Base Color"])
    light = do("MULTIPLY", do("MULTIPLY", wave.shine(m, .15), mark), 5.5)
    parts, mixed = n.new("ShaderNodeSeparateColor"), n.new("ShaderNodeCombineColor")
    l.new(paint, parts.inputs[0])
    for slot, part in enumerate(HUE):
        l.new(do("ADD", do("MULTIPLY", light, part), do("MULTIPLY", parts.outputs[slot], shine)), mixed.inputs[slot])
    l.new(mixed.outputs[0], b.inputs["Emission Color"])
    b.inputs["Emission Strength"].default_value = 1

    cap = keycap("cap", steps=5, rounds=5)
    cap.materials.append(m)
    keys = {}
    for r in range(R0, R1):
        for c in range(C0, C1):
            if any(k["x"] - .5 < c < k["x"] + k["w"] + .5 and abs(-r - k["y"]) < k["d"] / 2 + .45 for k in LARGE):
                continue
            cell = CELLS.get((c, r), {})
            o = keys[c, r] = put(f"key {c} {r}", cap, (c, -r, cell.get("up", 0)))
            o.color = (0, cell.get("shine", 0), 0, 1)
    return m, keys


def ground():
    """The plate under the keys; the wave shines from it through the gaps."""
    m = plastic("plate", "#07090b", rough=.5)
    body(m).inputs["Emission Color"].default_value = (HUE[0], HUE[1] * .6, HUE[2] * (.5 if HUE[0] == 1 else 1), 1)
    m.node_tree.links.new(arithmetic(m)("MULTIPLY", wave.shine(m, .11), 8.5), body(m).inputs["Emission Strength"])
    put("plate", keycap("plate", 240, 240, .02, r=1, taper=0, bevel=.005, dish=0), (10, 0, -.1), m)
    return m


def large_key(key):
    """A key with words or a sign on it."""
    x, y, w, d = key["x"] + key["w"] / 2, key["y"], key["w"], key["d"]
    if key.get("round"):
        return round_button(x, y, w)
    m = plastic(key["id"], "#ffffff", rough=.5, grain=16)
    color, b = sheet(m, OUT / f"{NAME}-{key['id']}.png", key["x"], y - d / 2, w, d), body(m)
    m.node_tree.links.new(color, b.inputs["Base Color"])
    b.inputs["Specular IOR Level"].default_value = .3
    glow = .25 if key.get("red") else key.get("glow", 0)
    if glow:
        m.node_tree.links.new(color, b.inputs["Emission Color"])
        b.inputs["Emission Strength"].default_value = glow
    return put(key["id"], keycap(key["id"], w, d, key.get("high", 1.15), r=.34, taper=.24, bevel=.18, dish=.06, steps=10, rounds=8),
               (x, y, .1 + key.get("up", 0)), m)


def round_button(x, y, w):
    """A steel ring with a deep black gap, and the button in it."""
    for name, more, tall, z, color, steel in (("ring", 3.4, 1.15, .02, "#8d969f", True), ("gap", .75, .05, 1.16, "#030405", False)):
        shape = dict(taper=.22, bevel=.26) if steel else dict(taper=0, bevel=.01)
        put(name, keycap(name, w + more, w + more, tall, r=(w + more) / 2, dish=0, steps=32, rounds=8, **shape), (x, y, z),
            plastic(name, color, rough=.3 if steel else .9, metal=float(steel)))
    return put("button", keycap("button", w, w, 2.9, r=w / 2, taper=.12, bevel=.85, dish=-.16, steps=32, rounds=14), (x, y, .1),
               plastic("button", "#e0301c", rough=.16, coat=.6, glow=.16))


loose = []  # what lies on the wall and jumps when the key under it or the wave hits it


def lay(objects, place, x, y, on=None, hop=0.0, swing=0.0):
    for o, inner in objects:
        o.matrix_world = place @ inner
    bpy.context.view_layer.update()
    loose.append(dict(objects=[(o, o.matrix_world.copy()) for o, _ in objects], x=x, y=y, on=on, hop=hop, swing=swing))


def slab(p):
    """A screen: a thin plate with a picture that shines, in a dark frame. With shine=0 it is paper."""
    w, h, thick, edge, shine = p["w"], p["h"], p.get("thick", .42), p.get("edge", .17), p.get("shine", .92)
    frame = put("frame", keycap("frame", w + 2 * edge, h + 2 * edge, thick, r=p["r"] + edge, taper=0, bevel=min(.1, thick * .4), dish=0,
                                steps=16, rounds=6), material=plastic("frame", "#14171b", rough=.28))
    bm = bmesh.new()
    face = bm.faces.new([bm.verts.new((x, y, 0)) for x, y in outline(w, h, p["r"], 16)])
    uv = bm.loops.layers.uv.new("UV")
    for loop in face.loops:
        loop[uv].uv = loop.vert.co.x / w + .5, loop.vert.co.y / h + .5
    mesh = bpy.data.meshes.new("screen")
    bm.to_mesh(mesh)
    bm.free()
    m = plastic("screen", "#000000", rough=.22 if shine else .5)
    image = m.node_tree.nodes.new("ShaderNodeTexImage")
    image.image = bpy.data.images.load(str(OUT / f"{NAME}-{p['id']}.png"))
    image.extension = "EXTEND"
    m.node_tree.links.new(image.outputs["Color"], body(m).inputs["Emission Color" if shine else "Base Color"])
    body(m).inputs["Emission Strength"].default_value = shine
    body(m).inputs["Specular IOR Level"].default_value = .12
    lay([(frame, Matrix()), (put("screen", mesh, material=m), up(0, 0, thick + .004))],
        up(p["x"], p["y"], p["z"]) @ turned(p.get("turn", 0)) @ turned(p.get("tilt", 0), "X"), p["x"], p["y"],
        p.get("on"), *((.55, 0) if p.get("on") else (.32, .5)))


def parcel(p):
    w, d, h = p["w"], p["d"], p["h"]
    box = put("box", keycap("box", w, d, h, r=.05, taper=0, bevel=.04, dish=0, steps=4, rounds=3), material=plastic("box", "#b98a5a", rough=.75, grain=6))
    tape = put("tape", keycap("tape", w * .17, d + .03, h + .03, r=.05, taper=0, bevel=.04, dish=0, steps=4, rounds=3),
               material=plastic("tape", "#1f5a41", rough=.35))
    lay([(box, Matrix()), (tape, Matrix())], up(p["x"], p["y"], p.get("z", 0) + .55) @ turned(p["turn"]), p["x"], p["y"], p.get("on"), 1.0, 4)


def dumbbell(p):
    steel, wine = plastic("steel", "#c9ced6", rough=.22, metal=1), plastic("wine", "#7a1c31", rough=.32, coat=.5)
    parts = [(put("handle", keycap("handle", .62, .62, 3.4, r=.31, taper=0, bevel=.05, dish=0, steps=12), material=steel), up(0, 0, -1.7))]
    for z in (-2.45, 1.15):
        parts.append((put("weight", keycap("weight", 2.5, 2.5, 1.3, r=1.25, taper=0, bevel=.26, dish=.12, steps=20, rounds=8), material=wine), up(0, 0, z)))
        end = put("end", keycap("end", 1.0, 1.0, .16, r=.5, taper=0, bevel=.05, dish=0, steps=16, rounds=4), material=steel)
        parts.append((end, up(0, 0, z + 1.2) if z > 0 else up(0, 0, z + .1) @ turned(180, "X")))
    lay(parts, up(p["x"], p["y"], 1.75) @ turned(p["turn"]) @ turned(90, "Y"), p["x"], p["y"], None, .9, -6)


def light_and_camera():
    middle, look, k = S["middle"], S["look"], S.get("lamps", S["wide"]) / 57
    dy = look + 7.2 * k  # the lamps move with the picture, so that all of them are lit alike
    area("window", (middle - 38 * k, 32 * k + dy, 32 * k), (middle - 6 * k, -6 * k + dy, 0), 46 * k, 21000 * k * k, "#e6eeff", 10 * k)
    area("top", (middle - 20 * k, -12 * k + dy, 46 * k), (middle - 2 * k, -8 * k + dy, 0), 26 * k, 15500 * k * k, "#ffffff", 20 * k)
    area("side", (middle + 64 * k, 14 * k + dy, 22 * k), (middle + 12 * k, -4 * k + dy, 0), 8 * k, 17000 * k * k, "#cfe0ff", 40 * k)
    rise, distance = math.radians(S.get("rise", 57)), S["wide"] * S["lens"] / 36
    eye = camera((middle, look - distance * math.cos(rise), distance * math.sin(rise)), (middle, look, 0), S["lens"], (middle, look - 1, 1),
                 S.get("fstop", .16) * (S["lens"] / 50) ** 2)
    if S["size"][1] > S["size"][0] * 1.2:
        eye.sensor_fit = "HORIZONTAL"


def under(name, x, y, w, d, power):
    """A red lamp under a key."""
    lamp = area(name, (x, y, .02), (x, y, 5), w, power, LIGHT, d).data
    return lamp, power


scene = start(*(int(v * SCALE) for v in S["size"]), SAMPLES)
wall, keys = small_keys()
plate = ground()
large = {key["id"]: large_key(key) for key in LARGE}
k = .72 if RED.get("round") else 1
lamps = [under("under the red key", wave.x, wave.y, (RED["w"] + .9) * k, (RED["d"] + .9) * k, 1700 * RED["w"] * RED["d"] / 62)]
lamps += [under(f"under row {i}", x + w / 2, y, w, d, 1500 * w * d / 62) for i, (x, y, w, d) in enumerate(S.get("under", []))]
for p in S.get("slabs", []):
    slab(p)
for p in S.get("boxes", []):
    parcel(p)
for p in S.get("bells", []):
    dumbbell(p)
light_and_camera()
bloom(scene, 1.0, .3)


def grown(time, day, order):
    """The candles of the chart fall one after another and are typed again, key by key: 1 is up."""
    if time < 1:
        return 1 - min(max((time - .35 - day * .06) / .14, 0), 1)
    x = time - 1.0 - day * .29 - order * .03
    return 0 if x < 0 else min(1 - math.exp(-x / .05) * math.cos(x * 26), 1.25)


def pose_keys(time):
    for (c, r), o in keys.items():
        cell = CELLS.get((c, r), {})
        high, full = cell.get("up", 0), 1
        if cell:
            full = grown(time, cell["day"], cell["order"])
            o.color = (0, cell["shine"] * min(full, 1), 1 - min(full, 1), 1)
        o.location.z = high * full - wave.push(time, c, -r) * (.4 if high else .3)
    hit = sum(press(wave.since(time, at - .07)) for at in S["waves"])
    for key in LARGE:
        o, rest = large[key["id"]], .1 + key.get("up", 0)
        if key is RED:
            o.location.z = rest - hit * (1.25 if key.get("round") else .62)
            continue
        since = [wave.since(time, at) for id, at in HITS if id == key["id"]]
        o.location.z = rest - wave.push(time, key["x"] + key["w"] / 2, key["y"]) * .22 - sum(map(press, since)) * .5
        if key.get("glow"):
            flash = sum(math.exp(-max(x - .05, 0) / .35) for x in since if x > 0)
            body(o.data.materials[0]).inputs["Emission Strength"].default_value = key["glow"] * (1 + 1.6 * flash)
    for lamp, power in lamps:
        lamp.energy = power * (1 + 2.2 * max(hit, 0))


def pose_loose(time):
    for thing in loose:
        x, y, on = thing["x"], thing["y"], thing["on"]
        z = angle = 0
        for at in [at for id, at in HITS if id == on] if on else [at + wave.far(x, y) / wave.speed for at in S["waves"]]:
            since = wave.since(time, at)
            if on:
                z -= press(since) * .5
            u = (since - .12) / (.5 if thing["hop"] > .5 else .8)
            if 0 < u < 1:
                z += thing["hop"] * 4 * u * (1 - u)
                angle += thing["swing"] * math.sin(math.pi * 2 * u) * (1 - u)
        for o, home in thing["objects"]:
            o.matrix_world = up(x, y, z) @ turned(angle) @ up(-x, -y) @ home


for frame in range(FIRST, LAST + 1):
    now = frame / FPS % LONG
    for m in (wall, plate):
        m.node_tree.nodes["time"].outputs[0].default_value = now
    pose_keys(now)
    pose_loose(now)
    shoot(OUT / NAME / f"{frame:03d}.png")
