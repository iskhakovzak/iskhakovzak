"""The kit that every rendered picture is made with: keys, plastic, lights, the camera and the wave. Runs inside Blender.

One unit is the width of a small key. The wall lies on the ground, x runs to the right and y to the top of the picture.
"""
import math

import bmesh
import bpy
from mathutils import Vector


def start(width, height, samples):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s = bpy.context.scene
    s.render.engine = "CYCLES"
    cards = bpy.context.preferences.addons["cycles"].preferences
    cards.compute_device_type = "OPTIX"
    cards.get_devices()
    for card in cards.devices:
        card.use = card.type == "OPTIX"
    s.cycles.device = "GPU"
    s.cycles.samples = samples
    s.cycles.use_adaptive_sampling = True
    s.cycles.adaptive_threshold = .012
    s.cycles.use_denoising = True
    s.cycles.denoiser = "OPENIMAGEDENOISE"
    s.cycles.denoising_use_gpu = True
    s.cycles.max_bounces = 8
    s.cycles.sample_clamp_indirect = 6
    s.cycles.caustics_reflective = s.cycles.caustics_refractive = False
    s.cycles.seed = 7  # the same noise in every frame, so what stands still also looks still
    s.render.use_persistent_data = True
    s.render.resolution_x, s.render.resolution_y = width, height
    s.view_settings.view_transform = "Khronos PBR Neutral"
    s.render.image_settings.file_format = "PNG"
    s.render.image_settings.color_mode = "RGB"
    s.world = bpy.data.worlds.new("world")
    s.world.use_nodes = True
    sky = s.world.node_tree.nodes["Background"]
    sky.inputs[0].default_value = (.5, .6, .75, 1)
    sky.inputs[1].default_value = .05
    return s


def linear(color):
    parts = [int(color.lstrip("#")[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(v / 12.92 if v <= .04045 else ((v + .055) / 1.055) ** 2.4 for v in parts) + (1,)


def outline(w, d, r, steps):
    """Points of a rectangle with round corners."""
    r = max(min(r, w / 2 - 1e-4, d / 2 - 1e-4), 1e-4)
    out = []
    for cx, cy, begin in ((w / 2 - r, d / 2 - r, 0), (r - w / 2, d / 2 - r, 90), (r - w / 2, r - d / 2, 180), (w / 2 - r, r - d / 2, 270)):
        for i in range(steps + 1):
            a = math.radians(begin + 90 * i / steps)
            out.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    return out


def keycap(name, w=.92, d=.92, h=.55, r=.12, taper=.1, bevel=.07, dish=.03, steps=6, rounds=5):
    """A keycap: walls that lean in, a round edge and a slightly hollow top (a dome if dish is below 0)."""
    rings = [(0, 0), (taper * .5, (h - bevel) * .5)]
    for i in range(rounds + 1):
        a = math.pi / 2 * i / rounds
        rings.append((taper + bevel * (1 - math.cos(a)), h - bevel + bevel * math.sin(a)))
    edge = taper + bevel
    inner = min(w, d) / 2 - edge
    for k in (.25, .5, .75, .97):
        rings.append((edge + inner * k, h - dish * (1 - (1 - k) ** 2)))
    bm = bmesh.new()
    loops = []
    for inset, z in rings:
        corner = r + inset * .2 if inset < edge else max(r + edge * .2 - (inset - edge), .002)
        loops.append([bm.verts.new((x, y, z)) for x, y in outline(w - 2 * inset, d - 2 * inset, corner, steps)])
    for a, b in zip(loops, loops[1:]):
        for i in range(len(a)):
            j = (i + 1) % len(a)
            bm.faces.new((a[i], a[j], b[j], b[i]))
    bm.faces.new(loops[-1])
    mesh = bpy.data.meshes.new(name)
    bm.normal_update()
    bm.to_mesh(mesh)
    bm.free()
    mesh.polygons.foreach_set("use_smooth", [True] * len(mesh.polygons))
    return mesh


def put(name, mesh, at=(0, 0, 0), material=None):
    o = bpy.data.objects.new(name, mesh)
    o.location = at
    if material and not mesh.materials:
        mesh.materials.append(material)
    bpy.context.collection.objects.link(o)
    return o


def area(name, at, to, size, power, color="#ffffff", size_y=None, spread=180):
    """A lamp: a shining rectangle."""
    light = bpy.data.lights.new(name, "AREA")
    light.energy, light.color, light.size = power, linear(color)[:3], size
    if size_y:
        light.shape, light.size_y = "RECTANGLE", size_y
    light.spread = math.radians(spread)
    o = put(name, light, at)
    o.rotation_euler = (Vector(to) - Vector(at)).to_track_quat("-Z", "Y").to_euler()
    return o


def camera(at, to, lens, focus, fstop):
    c = bpy.data.cameras.new("camera")
    c.lens, c.clip_end = lens, 2000
    o = put("camera", c, at)
    look = Vector(to) - Vector(at)
    o.rotation_euler = look.to_track_quat("-Z", "Y").to_euler()
    bpy.context.scene.camera = o
    # what is as far away as this point is sharp
    c.dof.use_dof = True
    c.dof.focus_distance = (Vector(focus) - Vector(at)).dot(look.normalized())
    c.dof.aperture_fstop = fstop
    return c


def plastic(name, color=None, rough=.42, glow=0.0, grain=.0, coat=0.0, metal=0.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    n, l = m.node_tree.nodes, m.node_tree.links
    b = body(m)
    if color:
        b.inputs["Base Color"].default_value = linear(color)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    b.inputs["Coat Weight"].default_value = coat
    b.inputs["Coat Roughness"].default_value = .08
    if glow:
        b.inputs["Emission Color"].default_value = linear(color)
        b.inputs["Emission Strength"].default_value = glow
    if grain:
        noise, bump, place = n.new("ShaderNodeTexNoise"), n.new("ShaderNodeBump"), n.new("ShaderNodeTexCoord")
        noise.inputs["Scale"].default_value = grain
        noise.inputs["Detail"].default_value = 2
        bump.inputs["Strength"].default_value = .12
        bump.inputs["Distance"].default_value = .02
        l.new(place.outputs["Object"], noise.inputs["Vector"])
        l.new(noise.outputs["Fac"], bump.inputs["Height"])
        l.new(bump.outputs["Normal"], b.inputs["Normal"])
    return m


def body(material):
    return material.node_tree.nodes["Principled BSDF"]


def sheet(material, path, x, y, w, h, space="sRGB"):
    """A picture laid over the scene from above; gives its colour for the material."""
    n, l = material.node_tree.nodes, material.node_tree.links
    do = arithmetic(material)
    place, spot = n.new("ShaderNodeSeparateXYZ"), n.new("ShaderNodeCombineXYZ")
    l.new(n.new("ShaderNodeNewGeometry").outputs["Position"], place.inputs[0])
    for slot, origin, size in ((0, x, w), (1, y, h)):
        l.new(do("DIVIDE", do("SUBTRACT", place.outputs[slot], origin), size), spot.inputs[slot])
    image = n.new("ShaderNodeTexImage")
    image.image = bpy.data.images.load(str(path), check_existing=True)
    image.image.colorspace_settings.name = space
    image.extension = "EXTEND"
    image.interpolation = "Cubic"
    l.new(spot.outputs[0], image.inputs["Vector"])
    return image.outputs["Color"]


def arithmetic(material):
    """do("ADD", a, b) for the nodes of this material; a and b are numbers or sockets."""
    n, l = material.node_tree.nodes, material.node_tree.links

    def do(operation, *values):
        node = n.new("ShaderNodeMath")
        node.operation = operation
        for slot, value in enumerate(values):
            if isinstance(value, (int, float)):
                node.inputs[slot].default_value = value
            else:
                l.new(value, node.inputs[slot])
        return node.outputs[0]
    return do


def press(x):
    """How deep a key is, x seconds after it was hit: down fast, up with a small bounce."""
    return math.exp(-((x - .07) / .065) ** 2) - .22 * math.exp(-((x - .24) / .075) ** 2) if -.15 < x < .75 else 0


class Wave:
    """Light that runs over the wall from the edge of the red key and pushes every key it passes."""

    def __init__(self, x, y, half, begins, speed, reach, long, power=1.0):
        self.x, self.y, self.half, self.begins = x, y, half, begins
        self.speed, self.reach, self.long, self.power = speed, reach, long, power

    def far(self, x, y):
        return math.hypot(max(abs(x - self.x) - self.half, 0), y - self.y)

    def since(self, time, moment):
        """Seconds from the moment to now, in the round of the loop that is nearer."""
        x = (time - moment) % self.long
        return x - self.long if x > self.long - .2 else x

    def push(self, time, x, y, least=0.0, fade=None):
        far = self.far(x, y)
        return sum(press(self.since(time, at + far / self.speed)) for at in self.begins) * max(1 - far / (fade or self.reach), least)

    def shine(self, material, wide):
        """The brightness of the wave here and now; the node "time" of the material is the clock."""
        n, l, do = material.node_tree.nodes, material.node_tree.links, arithmetic(material)
        clock, place = n.new("ShaderNodeValue"), n.new("ShaderNodeSeparateXYZ")
        clock.name = "time"
        l.new(n.new("ShaderNodeNewGeometry").outputs["Position"], place.inputs[0])
        dx = do("MAXIMUM", do("SUBTRACT", do("ABSOLUTE", do("SUBTRACT", place.outputs["X"], self.x)), self.half), 0)
        dy = do("SUBTRACT", place.outputs["Y"], self.y)
        far = do("SQRT", do("ADD", do("MULTIPLY", dx, dx), do("MULTIPLY", dy, dy)))
        total = 0
        for begin in self.begins:
            for lap in (0, self.long):
                if lap and begin + min(self.reach, 45) / self.speed < self.long:
                    continue  # it is over before the loop ends
                late = do("DIVIDE", do("SUBTRACT", do("SUBTRACT", clock.outputs[0], begin + .09 - lap), do("DIVIDE", far, self.speed)), wide)
                total = do("ADD", total, do("EXPONENT", do("MULTIPLY", do("MULTIPLY", late, late), -1.0)))
        return do("MULTIPLY", do("MULTIPLY", total, self.power), do("MAXIMUM", do("SUBTRACT", 1.0, do("DIVIDE", far, self.reach)), 0))


def bloom(scene, threshold, strength):
    """Light around what shines."""
    scene.use_nodes = True
    t = scene.node_tree
    glare = t.nodes.new("CompositorNodeGlare")
    glare.glare_type = "BLOOM"
    for name, value in (("Threshold", threshold), ("Strength", strength), ("Size", .45)):
        glare.inputs[name].default_value = value
    t.links.new(t.nodes["Render Layers"].outputs["Image"], glare.inputs["Image"])
    t.links.new(glare.outputs[0], t.nodes["Composite"].inputs["Image"])


def shoot(path):
    bpy.context.scene.render.filepath = str(path)
    bpy.ops.render.render(write_still=True)
