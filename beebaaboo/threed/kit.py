"""Toy-style 3D building blocks for Bee Baa Boo, all made from simple shapes in code (Blender bpy, Cycles CPU).

Everything faces -Y (towards the camera side). Z is up. One unit is roughly one toddler head.
"""

import math
import random

import bpy  # noqa: I001 - bmesh needs bpy imported first
import bmesh
from mathutils import Vector

# ---------------------------------------------------------------- scene + timing


class Ctx:
    """Song timing, shared by every animated thing."""

    def __init__(self, fps, beat, intro, dur, spans, line_t):
        self.fps, self.beat, self.intro, self.dur = fps, beat, intro, dur
        self.spans, self.line_t = spans, line_t
        self.nfr = int(dur * fps) + 1
        self.anims = []
        self.rnd = random.Random(7)

    def t(self, f):
        return (f - 1) / self.fps

    def sing(self, t):
        for st, du in self.spans:
            if st - 0.03 <= t <= st + du + 0.05:
                a = min(1, (t - st + 0.03) / 0.07) * min(1, (st + du + 0.05 - t) / 0.09)
                return max(0.0, a) * (0.75 + 0.25 * math.sin(t * 23))
        return 0.0

    def pulse(self, t):
        if t < self.intro:
            return 0.0
        return math.exp(-6 * (((t - self.intro) / self.beat) % 1))

    def sway(self, t, beats=2, phase=0.0):
        return math.sin(t * math.pi / (beats * self.beat / 2) / 2 * 2 + phase)

    def line(self, i):
        i = max(0, min(i, len(self.line_t) - 1))
        return self.line_t[i]

    def on(self, fn):
        self.anims.append(fn)
        return fn


def smooth(x):
    x = max(0.0, min(1.0, x))
    return x * x * (3 - 2 * x)


def window(t, t_in, t_out, fade=0.5):
    """1 between t_in and t_out, easing in and out."""
    return smooth((t - t_in) / fade + 1) * (1 - smooth((t - t_out) / fade))


def blink(t, offset):
    ph = (t + offset) % 3.4
    return 0.12 if ph < 0.13 else 1.0


def key(obj, frame, **props):
    for k, v in props.items():
        setattr(obj, k, v)
        obj.keyframe_insert(k, frame=frame)


def setup(res_h, samples, fps, threads, out, wide=False):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.fps = fps
    sc.render.engine = "CYCLES"
    cy = sc.cycles
    cy.device = "CPU"
    cy.samples = samples
    cy.use_adaptive_sampling = True
    cy.adaptive_threshold = 0.05
    cy.use_denoising = True
    cy.denoiser = "OPENIMAGEDENOISE"
    cy.denoising_prefilter = "FAST"
    cy.denoising_quality = "FAST"
    cy.max_bounces, cy.diffuse_bounces, cy.glossy_bounces = 4, 2, 2
    cy.transmission_bounces, cy.transparent_max_bounces, cy.volume_bounces = 2, 8, 0
    cy.caustics_reflective = cy.caustics_refractive = False
    cy.sample_clamp_indirect = 5
    cy.use_light_tree = False
    sc.render.use_persistent_data = True
    if threads:
        sc.render.threads_mode = "FIXED"
        sc.render.threads = threads
    sc.render.resolution_y = res_h
    sc.render.resolution_x = res_h * 16 // 9 if wide else res_h * 9 // 16
    sc.render.resolution_percentage = 100
    sc.render.image_settings.file_format = "PNG"
    sc.render.image_settings.color_mode = "RGB"
    sc.render.filepath = out + "f"
    sc.view_settings.view_transform = "AgX"
    sc.view_settings.look = "AgX - Medium High Contrast"
    sc.view_settings.exposure = 0.1
    return sc


# ---------------------------------------------------------------- materials

_MATS = {}


def _nodes(m):
    try:
        m.use_nodes = True
    except Exception:  # noqa: BLE001 - always on in newer Blender
        pass
    return m.node_tree


def mat(name, color, rough=0.5, emit=None, strength=0.0, coat=0.0, sss=0.0, metal=0.0, sheen=0.0):
    if name in _MATS:
        return _MATS[name]
    m = bpy.data.materials.new(name)
    b = _nodes(m).nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*color, 1)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    b.inputs["Coat Weight"].default_value = coat
    b.inputs["Subsurface Weight"].default_value = sss
    b.inputs["Sheen Weight"].default_value = sheen
    if emit:
        b.inputs["Emission Color"].default_value = (*emit, 1)
        b.inputs["Emission Strength"].default_value = strength
    try:
        m.cycles.emission_sampling = "NONE"
    except Exception:  # noqa: BLE001
        pass
    _MATS[name] = m
    return m


def dotted(name, base, dot, scale=9.0, size=0.18, rough=0.75):
    """Fabric or fur with round dots (pyjama stars, cow spots)."""
    if name in _MATS:
        return _MATS[name]
    m = mat(name, base, rough, sheen=0.5)
    nt = m.node_tree
    vor = nt.nodes.new("ShaderNodeTexVoronoi")
    vor.inputs["Scale"].default_value = scale
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.interpolation = "CONSTANT"
    ramp.color_ramp.elements[0].color = (*dot, 1)
    ramp.color_ramp.elements[1].position = size
    ramp.color_ramp.elements[1].color = (*base, 1)
    nt.links.new(vor.outputs["Distance"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], nt.nodes["Principled BSDF"].inputs["Base Color"])
    return m


def striped(name, a, b, count=6.0, axis="X"):
    if name in _MATS:
        return _MATS[name]
    m = mat(name, a, 0.6)
    nt = m.node_tree
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    mul = nt.nodes.new("ShaderNodeMath")
    mul.operation = "MULTIPLY"
    mul.inputs[1].default_value = count
    fr = nt.nodes.new("ShaderNodeMath")
    fr.operation = "FRACT"
    gt = nt.nodes.new("ShaderNodeMath")
    gt.operation = "GREATER_THAN"
    gt.inputs[1].default_value = 0.5
    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    mix.inputs[6].default_value = (*a, 1)
    mix.inputs[7].default_value = (*b, 1)
    nt.links.new(tc.outputs["Generated"], sep.inputs[0])
    nt.links.new(sep.outputs[axis], mul.inputs[0])
    nt.links.new(mul.outputs[0], fr.inputs[0])
    nt.links.new(fr.outputs[0], gt.inputs[0])
    nt.links.new(gt.outputs[0], mix.inputs[0])
    nt.links.new(mix.outputs[2], nt.nodes["Principled BSDF"].inputs["Base Color"])
    return m


def emissive(name, color, strength):
    if name in _MATS:
        return _MATS[name]
    m = bpy.data.materials.new(name)
    nt = _nodes(m)
    for nd in list(nt.nodes):
        if nd.type != "OUTPUT_MATERIAL":
            nt.nodes.remove(nd)
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = (*color, 1)
    em.inputs["Strength"].default_value = strength
    nt.links.new(em.outputs[0], nt.nodes["Material Output"].inputs["Surface"])
    try:
        m.cycles.emission_sampling = "NONE"
    except Exception:  # noqa: BLE001
        pass
    _MATS[name] = m
    return m


def common():
    return {
        "eye": mat("eye", (0.02, 0.015, 0.03), 0.12, coat=1.0),
        "shine": emissive("shine", (1, 1, 1), 6.0),
        "mouth": mat("mouth", (0.22, 0.02, 0.05), 0.4),
        "line": mat("line", (0.25, 0.08, 0.05), 0.5),
        "cheek": mat("cheek", (1.0, 0.35, 0.4), 0.6, emit=(1.0, 0.3, 0.35), strength=0.3),
        "white": mat("white", (0.95, 0.95, 0.95), 0.6),
    }


# ---------------------------------------------------------------- shapes


def link(obj):
    bpy.context.scene.collection.objects.link(obj)
    return obj


def mesh_obj(name, bm, material=None, smooth_shade=True):
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    for p in me.polygons:
        p.use_smooth = smooth_shade
    o = link(bpy.data.objects.new(name, me))
    if material:
        o.data.materials.append(material)
    return o


def place(o, loc, scale=None, parent=None, rot=None):
    if parent:
        o.parent = parent
    o.location = loc
    if scale is not None:
        o.scale = scale if isinstance(scale, (tuple, list)) else (scale,) * 3
    if rot is not None:
        o.rotation_euler = rot
    return o


def sphere(name, loc, scale, material, parent=None, seg=32, rings=16, radius=1.0, rot=None):
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=rings, radius=radius)
    return place(mesh_obj(name, bm, material), loc, scale, parent, rot)


def box(name, loc, scale, material, parent=None, rot=None, bevel=0.0):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    if bevel:
        bmesh.ops.bevel(bm, geom=list(bm.edges) + list(bm.verts), offset=bevel, segments=3, affect="EDGES")
    o = mesh_obj(name, bm, material, smooth_shade=bool(bevel))
    return place(o, loc, scale, parent, rot)


def cylinder(name, loc, radius, depth, material, parent=None, rot=None, seg=24, r2=None, smooth_shade=True):
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=seg, radius1=radius, radius2=radius if r2 is None else r2, depth=depth)
    o = mesh_obj(name, bm, material, smooth_shade)
    if smooth_shade:
        o.data.shade_auto_smooth() if hasattr(o.data, "shade_auto_smooth") else None
    return place(o, loc, None, parent, rot)


def torus(name, loc, major, minor, material, parent=None, rot=None, scale=None):
    bm = bmesh.new()
    segs, rings = 32, 12
    verts = []
    for i in range(segs):
        a = 2 * math.pi * i / segs
        row = []
        for j in range(rings):
            b = 2 * math.pi * j / rings
            r = major + minor * math.cos(b)
            row.append(bm.verts.new((r * math.cos(a), r * math.sin(a), minor * math.sin(b))))
        verts.append(row)
    for i in range(segs):
        for j in range(rings):
            bm.faces.new((verts[i][j], verts[(i + 1) % segs][j], verts[(i + 1) % segs][(j + 1) % rings], verts[i][(j + 1) % rings]))
    bm.normal_update()
    return place(mesh_obj(name, bm, material), loc, scale, parent, rot)


def empty(name, loc, parent=None, rot=None):
    e = link(bpy.data.objects.new(name, None))
    return place(e, loc, None, parent, rot)


def arc(name, pts, depth, material, parent):
    cu = bpy.data.curves.new(name, "CURVE")
    cu.dimensions = "3D"
    cu.bevel_depth = depth
    cu.bevel_resolution = 4
    cu.use_fill_caps = True
    sp = cu.splines.new("POLY")
    sp.points.add(len(pts) - 1)
    for p, xyz in zip(sp.points, pts):
        p.co = (*xyz, 1)
    o = link(bpy.data.objects.new(name, cu))
    o.data.materials.append(material)
    o.parent = parent
    return o


def star_r(th, r_out=1.0, r_in=0.55, p=1.6):
    f = ((math.cos(5 * th) + 1) / 2) ** p
    return r_in + (r_out - r_in) * f


def puffy_star(name, material, depth=0.42, back=0.3, n=200, rings=14):
    """An inflated, rounded five-point star facing -Y."""
    bm = bmesh.new()
    ths = [2 * math.pi * i / n for i in range(n)]
    outline = [(star_r(t) * math.sin(t), star_r(t) * math.cos(t)) for t in ths]
    ring0 = None
    for side, d in ((-1, depth), (1, back)):
        layers = []
        for k in range(rings):
            s = math.cos(k / rings * math.pi / 2)
            if k == 0:
                if side == 1:
                    layers.append(ring0)
                    continue
                layers.append([bm.verts.new((x, 0.0, z)) for x, z in outline])
                ring0 = layers[0]
                continue
            y = side * d * math.sqrt(max(0.0, 1 - s * s))
            layers.append([bm.verts.new((x * s, y, z * s)) for x, z in outline])
        tip = bm.verts.new((0, side * d, 0))
        for k in range(rings - 1):
            a, b = layers[k], layers[k + 1]
            for i in range(n):
                j = (i + 1) % n
                bm.faces.new((a[i], a[j], b[j], b[i]) if side == 1 else (a[i], b[i], b[j], a[j]))
        last = layers[-1]
        for i in range(n):
            j = (i + 1) % n
            bm.faces.new((last[i], last[j], tip) if side == 1 else (last[j], last[i], tip))
    bm.normal_update()
    return mesh_obj(name, bm, material)


def star_front(x, z, depth=0.42):
    rho = math.hypot(x, z)
    s = min(rho / star_r(math.atan2(x, z)), 0.999)
    return -depth * math.sqrt(1 - s * s)


def sphere_front(r):
    return lambda x, z: -math.sqrt(max(0.0, r * r - x * x - z * z))


# ---------------------------------------------------------------- faces


class Face:
    """Eyes, cheeks, a smile and an open singing mouth on a rounded front surface."""

    def __init__(self, parent, front, M, eye_dx, eye_z, eye_size, mouth_z, mouth_w, cheek=(0.3, -0.12), cheek_size=0.075,
                 smile=0.05, line=0.012, name="face", cheeks=True, nose=None):
        self.lids = []
        ex, ez = eye_size
        for sx in (-1, 1):
            x = eye_dx * sx
            lid = empty(f"{name}_lid{sx}", (x, front(x, eye_z) - 0.004, eye_z), parent=parent)
            sphere(f"{name}_eye{sx}", (0, 0, 0), (ex, ex * 0.55, ez), M["eye"], parent=lid, seg=24, rings=12)
            sphere(f"{name}_sh{sx}", (ex * 0.33, -ex * 0.45, ez * 0.38), ex * 0.34, M["shine"], parent=lid, seg=10, rings=5)
            sphere(f"{name}_sh2{sx}", (-ex * 0.27, -ex * 0.4, -ez * 0.33), ex * 0.17, M["shine"], parent=lid, seg=8, rings=4)
            self.lids.append(lid)
            if cheeks:
                cx, cz = cheek[0] * sx, cheek[1]
                sphere(f"{name}_ck{sx}", (cx, front(cx, cz) - 0.004, cz), (cheek_size, cheek_size * 0.27, cheek_size * 0.66),
                       M["cheek"], parent=parent, seg=16, rings=8)
        if nose:
            sphere(f"{name}_nose", (0, front(0, nose[1]) - 0.01, nose[1]), nose[0], nose[2], parent=parent, seg=16, rings=8)
        pts = []
        for i in range(11):
            u = -1 + i / 5
            x, z = u * mouth_w, mouth_z + smile * (u * u - 1)
            pts.append((x, front(x, z) - line * 0.6, z))
        arc(f"{name}_smile", pts, line, M["line"], parent)
        self.mz = mouth_z - smile * 0.9
        self.mw = mouth_w * 0.75
        self.my = front(0, self.mz) - 0.006
        self.mouth = sphere(f"{name}_mouth", (0, self.my, self.mz), (self.mw, 0.02, 0.01), M["mouth"], parent=parent, seg=20, rings=10)
        self.size = mouth_w

    def animate(self, f, t, s, blink_off=0.0, open_amt=1.0):
        s *= open_amt
        key(self.mouth, f, scale=(self.mw - 0.2 * self.mw * s, 0.02, 0.01 + 0.7 * self.size * s))
        key(self.mouth, f, location=(0, self.my, self.mz - 0.4 * self.size * s))
        b = blink(t, blink_off)
        for lid in self.lids:
            key(lid, f, scale=(1, 1, b))


# ---------------------------------------------------------------- world + light


def sky(top, mid, horizon, ambient, strength=0.9):
    sc = bpy.context.scene
    w = bpy.data.worlds.new("sky")
    sc.world = w
    wn = _nodes(w)
    for nd in list(wn.nodes):
        if nd.type != "OUTPUT_WORLD":
            wn.nodes.remove(nd)
    tc = wn.nodes.new("ShaderNodeTexCoord")
    sep = wn.nodes.new("ShaderNodeSeparateXYZ")
    mr = wn.nodes.new("ShaderNodeMapRange")
    mr.inputs["From Min"].default_value = -0.05
    mr.inputs["From Max"].default_value = 0.75
    rp = wn.nodes.new("ShaderNodeValToRGB")
    els = rp.color_ramp.elements
    els[0].color = (*horizon, 1)
    els[1].position = 1.0
    els[1].color = (*top, 1)
    els.new(0.3).color = (*mid, 1)
    bg_cam = wn.nodes.new("ShaderNodeBackground")
    bg_light = wn.nodes.new("ShaderNodeBackground")
    bg_light.inputs["Color"].default_value = (*ambient, 1)
    bg_light.inputs["Strength"].default_value = strength
    lp = wn.nodes.new("ShaderNodeLightPath")
    mix = wn.nodes.new("ShaderNodeMixShader")
    wn.links.new(tc.outputs["Generated"], sep.inputs[0])
    wn.links.new(sep.outputs["Z"], mr.inputs["Value"])
    wn.links.new(mr.outputs["Result"], rp.inputs["Fac"])
    wn.links.new(rp.outputs["Color"], bg_cam.inputs["Color"])
    wn.links.new(lp.outputs["Is Camera Ray"], mix.inputs[0])
    wn.links.new(bg_light.outputs[0], mix.inputs[1])
    wn.links.new(bg_cam.outputs[0], mix.inputs[2])
    wn.links.new(mix.outputs[0], wn.nodes["World Output"].inputs["Surface"])


def area(name, loc, rot, energy, size, col):
    ld = bpy.data.lights.new(name, "AREA")
    ld.energy, ld.size, ld.color = energy, size, col
    return place(link(bpy.data.objects.new(name, ld)), loc, None, None, rot)


def sun(name, rot, strength, col, angle=8):
    ld = bpy.data.lights.new(name, "SUN")
    ld.energy, ld.color = strength, col
    ld.angle = math.radians(angle)
    return place(link(bpy.data.objects.new(name, ld)), (0, 0, 10), None, None, rot)


def point(name, loc, energy, col, size=0.3, parent=None):
    ld = bpy.data.lights.new(name, "POINT")
    ld.energy, ld.color, ld.shadow_soft_size = energy, col, size
    return place(link(bpy.data.objects.new(name, ld)), loc, None, parent)


def night_look():
    sky((0.03, 0.03, 0.16), (0.3, 0.13, 0.5), (0.75, 0.38, 0.62), (0.13, 0.1, 0.3))
    area("key", (-4, -3, 6), (math.radians(50), 0, math.radians(-50)), 450, 5, (0.85, 0.85, 1.0))
    area("fill", (5, -4, 3), (math.radians(70), 0, math.radians(50)), 160, 6, (1.0, 0.75, 0.9))
    area("rim", (0, 12, 6), (math.radians(-60), 0, 0), 600, 8, (0.55, 0.5, 1.0))


def day_look(warm=False):
    bpy.context.scene.view_settings.exposure = -0.35
    if warm:  # golden afternoon
        sky((0.08, 0.25, 0.85), (0.55, 0.45, 0.85), (1.0, 0.6, 0.45), (0.55, 0.6, 0.8), 0.8)
        sun("sun", (math.radians(55), 0, math.radians(-35)), 3.4, (1.0, 0.8, 0.58))
    else:
        sky((0.05, 0.25, 0.9), (0.2, 0.5, 1.0), (0.65, 0.85, 1.0), (0.6, 0.72, 0.95), 0.9)
        sun("sun", (math.radians(50), 0, math.radians(-40)), 3.8, (1.0, 0.93, 0.82))
    area("fill", (5, -6, 4), (math.radians(65), 0, math.radians(40)), 250, 8, (1.0, 0.9, 0.95))


# ---------------------------------------------------------------- landscape props


class Land:
    def __init__(self, center=(0, 3.0, -8.5), radius=9.0, grass=(0.08, 0.5, 0.1), far=(0.05, 0.36, 0.17), night=False):
        self.c, self.r = Vector(center), radius
        g = mat("grass", grass, 0.9, sheen=0.5)
        g2 = mat("grass2", far, 0.9)
        sphere("hill", self.c, 1.0, g, seg=96, rings=48, radius=radius)
        sphere("hill_l", (-9, 15, -11), 1.0, g2, seg=64, rings=32, radius=13)
        sphere("hill_r", (10, 17, -12.5), 1.0, g2, seg=64, rings=32, radius=14.5)

    def z(self, x, y):
        return self.c.z + math.sqrt(max(0.0, self.r**2 - (x - self.c.x) ** 2 - (y - self.c.y) ** 2))


def path(name, start, end, land, width=0.8, color=(0.9, 0.75, 0.5)):
    """A winding dirt path of overlapping flat blobs that follow the ground."""
    m = mat("lane", color, 0.9)
    a, b = Vector((*start, 0)), Vector((*end, 0))
    n = max(4, int((b - a).length / 0.45))
    d = (b - a).normalized()
    side = Vector((-d.y, d.x, 0))
    for i in range(n + 1):
        p = a.lerp(b, i / n) + side * 0.35 * math.sin(i / n * math.pi * 2)
        sphere(f"{name}{i}", (p.x, p.y, land.z(p.x, p.y) - 0.035), (width * 0.55, width * 0.45, 0.05), m, seg=20, rings=6)


def flowers(land, ctx, n=46, area_xy=(-4.5, 4.5, -0.5, 6), avoid=(), glow=0.6):
    cols = [(1, 0.5, 0.7), (1, 0.9, 0.4), (0.7, 0.6, 1.0), (1, 1, 1)]
    ms = [mat(f"flower{i}", c, 0.5, emit=c, strength=glow) for i, c in enumerate(cols)]
    for i in range(n):
        x, y = ctx.rnd.uniform(area_xy[0], area_xy[1]), ctx.rnd.uniform(area_xy[2], area_xy[3])
        if any(abs(x - ax) < r and abs(y - ay) < r for ax, ay, r in avoid):
            continue
        sphere(f"flower{i}", (x, y, land.z(x, y) + 0.03), 0.06, ctx.rnd.choice(ms), seg=12, rings=6)


def clouds(ctx, spots, color=(0.85, 0.8, 1.0), glow=(0.55, 0.45, 0.85), strength=0.25, drift=0.08):
    m = mat(f"cloud{color}", color, 1.0, emit=glow, strength=strength)
    out = []
    for i, (x, y, z, s) in enumerate(spots):
        root = empty(f"cloud{i}", (x, y, z))
        for j, (dx, dz, r) in enumerate(((0, 0, 1), (0.9, -0.15, 0.75), (-0.9, -0.2, 0.7), (0.4, 0.45, 0.7), (-0.4, 0.35, 0.6))):
            sphere(f"puff{i}_{j}", (dx * s, 0, dz * s), (r * s, r * s * 0.8, r * s * 0.85), m, parent=root, seg=20, rings=10)
        out.append(root)

    @ctx.on
    def _drift(f, t):
        for root, (x, y, z, _) in zip(out, spots):
            key(root, f, location=(x + drift * t, y, z))

    return out


def tiny_stars(n=70, rnd=None):
    rnd = rnd or random.Random(3)
    m = emissive("tiny", (1.0, 0.92, 0.6), 4.0)
    src = puffy_star("tiny_src", m, depth=0.3, back=0.2, n=60, rings=5)
    src.hide_render = True
    for i in range(n):
        o = link(bpy.data.objects.new(f"tiny{i}", src.data))
        th = rnd.uniform(-1.2, 1.2)
        rad = rnd.uniform(26, 34)
        o.location = (rad * math.sin(th), 6 + rad * math.cos(th), rnd.uniform(3, 24))
        o.rotation_euler = (0, rnd.uniform(-0.6, 0.6), 0)
        o.scale = (rnd.uniform(0.18, 0.4),) * 3
        o.visible_shadow = False
    return src


def house(name, loc, wall=(0.95, 0.85, 0.68), roof=(0.8, 0.18, 0.2), lit=False, size=1.0, rot_z=0.0, bell=False):
    root = empty(name, loc, rot=(0, 0, rot_z))
    s = size
    box(f"{name}_wall", (0, 0, 0.55 * s), (1.5 * s, 1.2 * s, 1.1 * s), mat(f"wall{wall}", wall, 0.8), parent=root)
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=4, radius1=1.25, radius2=0.0, depth=0.9)
    r = mesh_obj(f"{name}_roof", bm, mat(f"roof{roof}", roof, 0.5, coat=0.3), smooth_shade=False)
    place(r, (0, 0, 1.55 * s), (s, 0.85 * s, s), root, (0, 0, math.radians(45)))
    wm = mat("window_lit", (1.0, 0.8, 0.4), 0.5, emit=(1.0, 0.7, 0.3), strength=6) if lit else mat("window_day", (0.6, 0.85, 1.0), 0.1, coat=1)
    box(f"{name}_win", (-0.35 * s, -0.61 * s, 0.65 * s), (0.42 * s, 0.04, 0.42 * s), wm, parent=root)
    door = mat("door", (0.45, 0.25, 0.12), 0.6)
    for sx, sz in ((0.05, 0.44), (0.44, 0.05)):
        box(f"{name}_fr{sx}", (-0.35 * s, -0.64 * s, 0.65 * s), (sx * s, 0.03, sz * s), door, parent=root)
    box(f"{name}_door", (0.35 * s, -0.61 * s, 0.4 * s), (0.38 * s, 0.04, 0.68 * s), door, parent=root)
    box(f"{name}_chim", (0.45 * s, 0.1 * s, 1.75 * s), (0.22 * s, 0.22 * s, 0.5 * s), mat(f"roof{roof}", roof, 0.5), parent=root)
    if bell:
        box(f"{name}_tower", (0, 0, 2.15 * s), (0.4 * s, 0.4 * s, 0.5 * s), mat(f"wall{wall}", wall, 0.8), parent=root)
        cylinder(f"{name}_spire", (0, 0, 2.65 * s), 0.34 * s, 0.6 * s, mat(f"roof{roof}", roof, 0.5), parent=root, seg=4, r2=0.0,
                 smooth_shade=False, rot=(0, 0, math.radians(45)))
        sphere(f"{name}_bell", (0, -0.21 * s, 2.15 * s), (0.11 * s, 0.05 * s, 0.13 * s), mat("gold", (1.0, 0.75, 0.25), 0.3, metal=0.8),
               parent=root)
    if lit:
        point(f"{name}_light", (-0.35 * s, -1.0 * s, 0.65 * s), 25, (1.0, 0.7, 0.35), parent=root)
    return root


def barn(name, loc, size=1.0, rot_z=0.0):
    root = empty(name, loc, rot=(0, 0, rot_z))
    s = size
    red = mat("barn_red", (0.78, 0.12, 0.1), 0.6)
    trim = mat("barn_trim", (0.97, 0.95, 0.9), 0.6)
    box(f"{name}_body", (0, 0, 1.0 * s), (2.6 * s, 2.0 * s, 2.0 * s), red, parent=root)
    bm = bmesh.new()  # gable roof as a prism
    w, d, h = 1.5 * s, 1.15 * s, 1.1 * s
    v = [bm.verts.new(p) for p in ((-w, -d, 0), (w, -d, 0), (0, -d, h), (-w, d, 0), (w, d, 0), (0, d, h))]
    for fc in ((0, 1, 2), (5, 4, 3), (0, 3, 4, 1), (1, 4, 5, 2), (2, 5, 3, 0)):
        bm.faces.new([v[i] for i in fc])
    bm.normal_update()
    roof = mesh_obj(f"{name}_roof", bm, mat("barn_roof", (0.35, 0.22, 0.2), 0.7), smooth_shade=False)
    place(roof, (0, 0, 2.0 * s), None, root)
    box(f"{name}_door", (0, -1.01 * s, 0.75 * s), (1.2 * s, 0.04, 1.5 * s), red, parent=root)
    for i, (dx, dz, sx, sz, rz) in enumerate(
        ((0, 1.5, 1.3, 0.08, 0), (0, 0.0, 1.3, 0.08, 0), (-0.62, 0.75, 0.08, 1.58, 0), (0.62, 0.75, 0.08, 1.58, 0))
    ):
        box(f"{name}_t{i}", (dx * s, -1.04 * s, (dz + 0.0) * s + (0.0 if i else 0)), (sx * s, 0.03, sz * s), trim, parent=root)
    for i, ang in enumerate((math.atan2(1.5, 1.2), -math.atan2(1.5, 1.2))):
        box(f"{name}_x{i}", (0, -1.05 * s, 0.75 * s), (0.07 * s, 0.03, 1.85 * s), trim, parent=root, rot=(0, ang, 0))
    box(f"{name}_loft", (0, -1.01 * s, 2.35 * s), (0.6 * s, 0.04, 0.5 * s), trim, parent=root)
    return root


def tree(name, loc, size=1.0, leaves=(0.18, 0.55, 0.2), rnd=None):
    rnd = rnd or random.Random(hash(name) & 0xFFFF)
    root = empty(name, loc)
    cylinder(f"{name}_trunk", (0, 0, 0.6 * size), 0.14 * size, 1.2 * size, mat("trunk", (0.42, 0.26, 0.14), 0.8), parent=root,
             r2=0.1 * size)
    lm = mat(f"leaves{leaves}", leaves, 0.8, sheen=0.4)
    for j, (dx, dz, r) in enumerate(((0, 1.55, 0.75), (0.45, 1.3, 0.5), (-0.45, 1.35, 0.5), (0.1, 2.0, 0.5))):
        sphere(f"{name}_l{j}", (dx * size, rnd.uniform(-0.1, 0.1), dz * size), r * size, lm, parent=root, seg=24, rings=12)
    return root


def fence(name, start, end, n, land=None):
    wood = mat("fence", (0.93, 0.88, 0.8), 0.7)
    a, b = Vector(start), Vector(end)
    root = empty(name, (0, 0, 0))
    for i in range(n):
        p = a.lerp(b, i / (n - 1))
        z = land.z(p.x, p.y) if land else p.z
        box(f"{name}_p{i}", (p.x, p.y, z + 0.35), (0.1, 0.1, 0.75), wood, parent=root, bevel=0.02)
    d = b - a
    ang = math.atan2(d.y, d.x)
    mid = (a + b) / 2
    zm = land.z(mid.x, mid.y) if land else mid.z
    for h in (0.25, 0.55):
        box(f"{name}_r{h}", (mid.x, mid.y, zm + h), (d.length, 0.06, 0.08), wood, parent=root, rot=(0, 0, ang))
    return root


def sack(name, loc, parent=None, color=(0.86, 0.74, 0.55), scale=1.0):
    root = empty(name, loc, parent=parent)
    m = mat(f"sack{color}", color, 0.95, sheen=0.4)
    sphere(f"{name}_b", (0, 0, 0.32 * scale), (0.3 * scale, 0.27 * scale, 0.34 * scale), m, parent=root, seg=24, rings=12)
    sphere(f"{name}_n", (0, 0, 0.68 * scale), (0.1 * scale, 0.1 * scale, 0.08 * scale), m, parent=root, seg=16, rings=8)
    torus(f"{name}_tie", (0, 0, 0.62 * scale), 0.1 * scale, 0.025 * scale, mat("rope", (0.55, 0.35, 0.2), 0.8), parent=root)
    wool = mat("wool_puff", (0.95, 0.95, 0.97), 1.0, sheen=1.0)
    for j, (dx, dz) in enumerate(((0, 0.78), (0.07, 0.74), (-0.07, 0.75))):
        sphere(f"{name}_w{j}", (dx * scale, 0, dz * scale), 0.07 * scale, wool, parent=root, seg=12, rings=6)
    return root


def music_note(name, loc, color, parent=None):
    root = empty(name, loc, parent=parent)
    m = mat(f"note{color}", color, 0.3, emit=color, strength=0.6, coat=0.6)
    sphere(f"{name}_h", (0, 0, 0), (0.13, 0.08, 0.1), m, parent=root, rot=(0, math.radians(-20), 0), seg=16, rings=8)
    cylinder(f"{name}_s", (0.11, 0, 0.28), 0.02, 0.55, m, parent=root, seg=8)
    box(f"{name}_f", (0.18, 0, 0.5), (0.16, 0.03, 0.06), m, parent=root, rot=(0, math.radians(25), 0))
    return root


def butterfly(name, loc, color, ctx, path_r=0.6, speed=1.2, phase=0.0):
    root = empty(name, loc)
    m = mat(f"wing{color}", color, 0.4, emit=color, strength=0.4)
    wings = []
    for sx in (-1, 1):
        hinge = empty(f"{name}_h{sx}", (0, 0, 0), parent=root)
        sphere(f"{name}_w{sx}", (0.12 * sx, 0, 0), (0.12, 0.02, 0.09), m, parent=hinge, seg=12, rings=6)
        wings.append((hinge, sx))
    sphere(f"{name}_body", (0, 0, 0), (0.025, 0.025, 0.08), mat("bug", (0.1, 0.08, 0.1), 0.5), parent=root, seg=8, rings=4)
    base = Vector(loc)

    @ctx.on
    def _fly(f, t):
        a = t * speed + phase
        key(root, f, location=base + Vector((path_r * math.cos(a), 0.3 * path_r * math.sin(a), 0.2 * math.sin(a * 2.3))))
        flap = math.radians(55 * math.sin(t * 18 + phase))
        for hinge, sx in wings:
            key(hinge, f, rotation_euler=(0, flap * sx, 0))

    return root


# ---------------------------------------------------------------- characters


class Child:
    """A toddler-sized toy child. pose: 'sit' or 'stand'. hair: 'buns', 'pigtails' or 'short'."""

    def __init__(self, name, loc, ctx, M, outfit=(0.25, 0.48, 0.95), dots=(1.0, 0.85, 0.25), hair="buns", dress=False,
                 skin=(0.88, 0.58, 0.4), hair_col=(0.06, 0.03, 0.02), pose="stand", rot_z=0.0, hat=None, scale=1.0, blink_off=0.0,
                 sings=True, look_up=0.1):
        self.ctx, self.pose, self.blink_off, self.sings = ctx, pose, blink_off, sings
        self.root = empty(name, loc, rot=(0, 0, rot_z))
        self.root.scale = (scale,) * 3
        self.base = Vector(loc)
        self.look_up = look_up
        cloth = dotted(f"cloth{outfit}{dots}", outfit, dots) if dots else mat(f"cloth{outfit}", outfit, 0.75, sheen=0.6)
        skin_m = mat(f"skin{skin}", skin, 0.5, sss=0.15)
        hair_m = mat(f"hair{hair_col}", hair_col, 0.35, coat=0.4, sheen=0.4)
        hip = 0.0 if pose == "sit" else 0.42
        self.hip = hip
        self.body = sphere(f"{name}_body", (0, 0, hip + 0.5), (0.42, 0.36, 0.5), cloth, parent=self.root)
        if dress:
            sphere(f"{name}_skirt", (0, 0, hip + 0.28), (0.52, 0.46, 0.34), cloth, parent=self.root)
        self.legs = []
        for sx in (-1, 1):
            if pose == "sit":
                sphere(f"{name}_leg{sx}", (0.18 * sx, -0.32, 0.14), (0.15, 0.36, 0.14), cloth if not dress else skin_m, parent=self.root)
                sphere(f"{name}_foot{sx}", (0.18 * sx, -0.66, 0.15), (0.14, 0.12, 0.13), M["white"], parent=self.root)
            else:
                hipj = empty(f"{name}_hip{sx}", (0.17 * sx, 0, hip + 0.18), parent=self.root)
                sphere(f"{name}_leg{sx}", (0, 0, -0.2), (0.14, 0.14, 0.26), cloth if not dress else skin_m, parent=hipj)
                sphere(f"{name}_foot{sx}", (0, -0.07, -0.44), (0.14, 0.18, 0.1), M["white"], parent=hipj)
                self.legs.append((hipj, sx))
        self.neck = empty(f"{name}_neck", (0, 0, hip + 0.95), parent=self.root)
        self.head = sphere(f"{name}_head", (0, 0, 0.5), 1.0, skin_m, parent=self.neck, seg=48, rings=24, radius=0.5)
        h = self.head
        sphere(f"{name}_hair", (0, 0.08, 0.11), 1.0, hair_m, parent=h, radius=0.53, seg=40, rings=20)
        if hair in ("buns", "pigtails"):
            sphere(f"{name}_fringe", (0, -0.33, 0.3), (0.38, 0.15, 0.12), hair_m, parent=h)
            for sx in (-1, 1):
                if hair == "buns":
                    sphere(f"{name}_bun{sx}", (0.5 * sx, 0.08, 0.2), 0.19, hair_m, parent=h, seg=24, rings=12)
                else:
                    sphere(f"{name}_tail{sx}", (0.55 * sx, 0.1, -0.05), (0.13, 0.13, 0.26), hair_m, parent=h, seg=24, rings=12,
                           rot=(0, math.radians(-25 * sx), 0))
                sphere(f"{name}_bow{sx}", (0.42 * sx, -0.08, 0.32), (0.09, 0.05, 0.07), mat("ribbon", (1.0, 0.3, 0.55), 0.4), parent=h,
                       seg=16, rings=8)
        else:  # short hair with a side quiff
            sphere(f"{name}_quiff", (0.08, -0.3, 0.34), (0.32, 0.16, 0.12), hair_m, parent=h, rot=(0, math.radians(-12), 0))
            for sx in (-1, 1):
                sphere(f"{name}_ear{sx}", (0.49 * sx, 0.02, -0.02), (0.07, 0.05, 0.1), skin_m, parent=h, seg=16, rings=8)
        if hat == "hardhat":
            yel = mat("hardhat", (1.0, 0.78, 0.1), 0.3, coat=0.8)
            sphere(f"{name}_hat", (0, 0.04, 0.22), (0.56, 0.58, 0.45), yel, parent=h, seg=32, rings=16)
            cylinder(f"{name}_brim", (0, -0.05, 0.25), 0.6, 0.04, yel, parent=h, seg=32, rot=(math.radians(-8), 0, 0))
        self.face = Face(h, sphere_front(0.5), M, 0.17, 0.02, (0.075, 0.105), -0.18, 0.1, name=f"{name}_f",
                         nose=(0.04, -0.07, skin_m))
        self.arms = []
        for sx in (-1, 1):
            sh = empty(f"{name}_sh{sx}", (0.36 * sx, 0, hip + 0.78), parent=self.root)
            sphere(f"{name}_arm{sx}", (0, 0, -0.26), (0.1, 0.1, 0.27), cloth, parent=sh, seg=20, rings=10)
            sphere(f"{name}_hand{sx}", (0, 0, -0.55), 0.1, skin_m, parent=sh, seg=16, rings=8)
            self.arms.append(sh)
        self.wave_win = []  # (t_in, t_out, arm index)
        self.hold_win = []  # (t_in, t_out): both arms forward, carrying
        self.walk = None  # (t_in, t_out, start, end)
        self.rot0 = rot_z
        self.extra = None
        ctx.on(self._anim)

    def walk_path(self, t_in, t_out, start, end, land=None):
        self.walk = (t_in, t_out, Vector(start), Vector(end), land)

    def _anim(self, f, t):
        c = self.ctx
        pos = self.base.copy()
        stepping = 0.0
        if self.walk:
            t_in, t_out, a, b, land = self.walk
            p = smooth((t - t_in) / max(0.1, t_out - t_in))
            pos = a.lerp(b, p)
            if land:
                pos.z = land.z(pos.x, pos.y)
            stepping = 1.0 if t_in < t < t_out else 0.0
            d = b - a
            head = math.atan2(d.x, -d.y)
            dr = (head - self.rot0 + math.pi) % (2 * math.pi) - math.pi
            key(self.root, f, rotation_euler=(0, 0, self.rot0 + dr * window(t, t_in, t_out, 0.35)))
        hop = abs(math.sin(t * math.pi / c.beat)) * 0.06 * stepping
        key(self.root, f, location=pos + Vector((0, 0, hop)))
        pulse = c.pulse(t)
        key(self.neck, f, rotation_euler=(self.look_up + 0.06 * math.sin(t * 1.3) + 0.05 * pulse,
                                          math.radians(5 * math.sin(t * math.pi / (2 * c.beat))), math.radians(8 * math.sin(t * 0.7))))
        key(self.body, f, scale=(0.42, 0.36, 0.5 * (1 + 0.015 * math.sin(t * 2.2) + 0.02 * pulse)))
        s = c.sing(t) if self.sings else 0.0
        self.face.animate(f, t, s, self.blink_off)
        wave = [0.0, 0.0]
        for t_in, t_out, i in self.wave_win:
            wave[i] = max(wave[i], window(t, t_in, t_out, 0.4))
        hold = max([window(t, a, b, 0.3) for a, b in self.hold_win] + [0.0])
        wv = math.sin(t * 2 * math.pi / c.beat * 0.5)
        for i, sh in enumerate(self.arms):
            sx = -1 if i == 0 else 1
            w = wave[i]
            swing = math.sin(t * math.pi / c.beat) * 0.5 * stepping
            rx = -0.3 + 0.08 * math.sin(t * 2 + i) + swing * sx - 1.1 * hold
            rx = rx * (1 - w) + math.radians(-15) * w
            ry = -sx * (math.radians(18) * (1 - hold) + w * math.radians(85 + 25 * wv))
            key(sh, f, rotation_euler=(rx, ry, 0))
        for hipj, sx in self.legs:
            key(hipj, f, rotation_euler=(math.sin(t * math.pi / c.beat) * 0.45 * stepping * sx, 0, 0))
        if self.extra:
            self.extra(f, t)


class Adult(Child):
    """A grown-up: taller body, optional hat (straw, chef, lady), beard and apron."""

    def __init__(self, name, loc, ctx, M, outfit=(0.25, 0.4, 0.8), hat="straw", beard=False, apron=None, hair="short",
                 hair_col=(0.3, 0.18, 0.1), skin=(0.9, 0.62, 0.45), dress=False, rot_z=0.0, blink_off=0.5, sings=True):
        super().__init__(name, loc, ctx, M, outfit=outfit, dots=None, hair=hair, dress=dress, skin=skin, hair_col=hair_col,
                         pose="stand", rot_z=rot_z, scale=1.35, blink_off=blink_off, sings=sings, look_up=0.02)
        h = self.head
        if beard:
            wm = mat("beard", (0.96, 0.96, 0.96), 0.9, sheen=1.0)
            sphere(f"{name}_beard", (0, -0.18, -0.3), (0.4, 0.3, 0.3), wm, parent=h)
            sphere(f"{name}_mous", (0, -0.47, -0.13), (0.16, 0.06, 0.05), wm, parent=h)
        if apron:
            sphere(f"{name}_apron", (0, -0.12, self.hip + 0.45), (0.36, 0.3, 0.42), mat(f"apron{apron}", apron, 0.8), parent=self.root)
        if hat == "straw":
            st = mat("straw", (0.93, 0.78, 0.4), 0.8)
            cylinder(f"{name}_brim", (0, 0.02, 0.42), 0.78, 0.04, st, parent=h, seg=32)
            sphere(f"{name}_crown", (0, 0.04, 0.5), (0.44, 0.44, 0.3), st, parent=h)
            torus(f"{name}_band", (0, 0.04, 0.5), 0.43, 0.035, mat("band", (0.8, 0.2, 0.2), 0.5), parent=h)
        elif hat == "chef":
            wh = mat("chef", (0.98, 0.98, 0.98), 0.8)
            cylinder(f"{name}_band", (0, 0.03, 0.46), 0.42, 0.22, wh, parent=h, seg=32)
            for j, (dx, dz) in enumerate(((0, 0.8), (0.25, 0.72), (-0.25, 0.72), (0, 0.98))):
                sphere(f"{name}_puff{j}", (dx, 0.03, dz), 0.3, wh, parent=h, seg=24, rings=12)
        elif hat == "lady":
            pk = mat("ladyhat", (1.0, 0.55, 0.7), 0.6)
            cylinder(f"{name}_brim", (0, 0.04, 0.4), 0.85, 0.035, pk, parent=h, seg=32, rot=(math.radians(-6), 0, 0))
            sphere(f"{name}_crown", (0, 0.06, 0.48), (0.45, 0.45, 0.28), pk, parent=h)
            sphere(f"{name}_flower", (0.35, -0.2, 0.55), 0.1, mat("hatflower", (1, 0.9, 0.3), 0.5), parent=h, seg=16, rings=8)


class Star:
    def __init__(self, name, loc, ctx, M, size=1.0, light=300):
        self.ctx = ctx
        self.root = empty(name, loc)
        self.base = Vector(loc)
        self.root.scale = (size,) * 3
        m = mat("star", (1.0, 0.72, 0.12), 0.32, emit=(1.0, 0.62, 0.1), strength=0.45, coat=0.6)
        self.body = puffy_star(f"{name}_body", m)
        self.body.parent = self.root
        self.body.visible_shadow = False
        if light:
            point(f"{name}_light", (0, -0.1, 0), light, (1.0, 0.75, 0.35), size=1.0, parent=self.root)
        self.face = Face(self.body, star_front, M, 0.27, 0.12, (0.1, 0.15), -0.1, 0.15, cheek=(0.47, -0.1), cheek_size=0.1,
                         smile=0.07, line=0.018, name=f"{name}_f")
        ctx.on(self._anim)

    def _anim(self, f, t):
        c = self.ctx
        key(self.root, f, location=self.base + Vector((0, 0, 0.1 * math.sin(t * math.pi / (2 * c.beat)))))
        key(self.root, f, rotation_euler=(0, math.radians(7 * math.sin(t * math.pi / (2 * c.beat) + 0.6)), math.radians(6 * math.sin(t * 0.9))))
        sq = 0.05 * c.pulse(t)
        key(self.body, f, scale=(1 + sq * 0.6, 1, 1 - sq))
        self.face.animate(f, t, c.sing(t))


class Animal:
    """Four-legged (or two-legged duck) farm animals and sheep, from rounded shapes. kind: sheep, cow, pig, horse, duck, bear."""

    def __init__(self, name, loc, ctx, M, kind="sheep", wool=(0.95, 0.95, 0.97), rot_z=0.0, scale=1.0, blink_off=1.1, sings=True):
        self.ctx, self.kind, self.blink_off, self.sings = ctx, kind, blink_off, sings
        self.root = empty(name, loc, rot=(0, 0, rot_z))
        self.root.scale = (scale,) * 3
        self.base = Vector(loc)
        self.walk = None
        self.rot0 = rot_z
        self.sound_win = []  # extra mouth opening (moo here, moo there)
        self.legs = []
        dark = mat("hoof", (0.12, 0.08, 0.07), 0.6)
        if kind == "sheep":
            wm = mat(f"wool{wool}", wool, 1.0, sheen=1.0)
            face_c = (0.12, 0.1, 0.1) if wool[0] < 0.3 else (0.25, 0.2, 0.2)
            skin = mat(f"sheepface{face_c}", face_c, 0.55)
            self.body = empty(f"{name}_body", (0, 0, 0.75), parent=self.root)
            for j, (dx, dy, dz, r) in enumerate(
                ((0, 0, 0, 0.55), (0.35, 0.15, 0.1, 0.4), (-0.35, 0.15, 0.1, 0.4), (0.3, -0.25, 0.05, 0.38), (-0.3, -0.25, 0.05, 0.38),
                 (0, 0.35, 0.15, 0.42), (0, -0.1, 0.35, 0.42), (0.25, 0.3, -0.2, 0.36), (-0.25, 0.3, -0.2, 0.36))
            ):
                sphere(f"{name}_w{j}", (dx, dy, dz), r, wm, parent=self.body, seg=20, rings=10)
            leg_col, hz, head_r = skin, 0.78, 0.34
            self.neck = empty(f"{name}_neck", (0, -0.5, 1.05), parent=self.root)
            self.head = sphere(f"{name}_head", (0, -0.1, 0.05), (1.0, 1.0, 1.15), skin, parent=self.neck, radius=head_r, seg=32, rings=16)
            for j, (dx, dz) in enumerate(((0, 0.37), (0.13, 0.33), (-0.13, 0.33))):
                sphere(f"{name}_tuft{j}", (dx, 0.0, dz), 0.13, wm, parent=self.head, seg=16, rings=8)
            for sx in (-1, 1):
                sphere(f"{name}_ear{sx}", (0.36 * sx, 0.05, 0.12), (0.16, 0.05, 0.07), skin, parent=self.head, seg=16, rings=8,
                       rot=(0, math.radians(20 * sx), 0))
            front = sphere_front(head_r)
            ew = 0.12
            fm = M if wool[0] > 0.3 else dict(M, line=mat("line_light", (0.95, 0.7, 0.7), 0.5))
            self.face = Face(self.head, front, fm, ew, 0.06, (0.06, 0.08), -0.14, 0.07, cheek=(0.2, -0.06), cheek_size=0.055,
                             smile=0.035, line=0.011, name=f"{name}_f")
            leg_len, leg_r, spread = 0.5, 0.09, (0.25, 0.28)
        else:
            col = {
                "cow": (0.97, 0.95, 0.9), "pig": (1.0, 0.62, 0.68), "horse": (0.6, 0.36, 0.2), "duck": (1.0, 0.85, 0.2),
                "bear": (0.62, 0.4, 0.22),
            }[kind]
            if kind == "cow":
                bm = dotted("cowspots", col, (0.35, 0.2, 0.12), scale=3.0, size=0.22)
            else:
                bm = mat(f"fur{kind}", col, 0.6, sheen=0.5 if kind in ("bear", "horse") else 0.1, sss=0.1 if kind == "pig" else 0)
            body_s = {"cow": (0.62, 0.95, 0.6), "pig": (0.6, 0.75, 0.55), "horse": (0.5, 0.95, 0.55), "duck": (0.5, 0.55, 0.48),
                      "bear": (0.5, 0.42, 0.55)}[kind]
            bz = {"cow": 0.95, "pig": 0.62, "horse": 1.1, "duck": 0.55, "bear": 0.55}[kind]
            self.body = sphere(f"{name}_body", (0, 0.1 if kind not in ("duck", "bear") else 0, bz), body_s, bm, parent=self.root)
            head_r = {"cow": 0.42, "pig": 0.42, "horse": 0.36, "duck": 0.33, "bear": 0.38}[kind]
            hy = {"cow": -0.85, "pig": -0.6, "horse": -0.9, "duck": -0.15, "bear": 0.0}[kind]
            hz = {"cow": 1.35, "pig": 0.85, "horse": 1.75, "duck": 1.05, "bear": 1.25}[kind]
            self.neck = empty(f"{name}_neck", (0, hy, hz), parent=self.root)
            hm = bm if kind != "cow" else mat("cowhead", col, 0.6)
            self.head = sphere(f"{name}_head", (0, 0, 0), (1.0, 1.0, 1.1 if kind != "horse" else 1.25), hm, parent=self.neck,
                               radius=head_r, seg=32, rings=16)
            front = sphere_front(head_r)
            mouth_z, eye_z, eye_dx = -0.17, 0.08, 0.14
            if kind == "cow":
                mz = mat("muzzle", (1.0, 0.7, 0.72), 0.5)
                sphere(f"{name}_muz", (0, -0.3, -0.15), (0.3, 0.18, 0.2), mz, parent=self.head)
                for sx in (-1, 1):
                    sphere(f"{name}_nos{sx}", (0.09 * sx, -0.47, -0.12), (0.035, 0.02, 0.025), M["mouth"], parent=self.head, seg=8, rings=4)
                    cylinder(f"{name}_horn{sx}", (0.25 * sx, 0, 0.38), 0.05, 0.22, mat("horn", (0.98, 0.92, 0.75), 0.4), parent=self.head,
                             r2=0.02, rot=(0, math.radians(30 * sx), 0), seg=12)
                    sphere(f"{name}_ear{sx}", (0.45 * sx, 0, 0.12), (0.18, 0.05, 0.09), hm, parent=self.head, seg=16, rings=8)
                mouth_z, eye_z = -0.32, 0.12
                front = lambda x, z: sphere_front(0.42)(x, z) - (0.13 if z < -0.12 else 0)  # noqa: E731
            elif kind == "pig":
                sn = mat("snout", (1.0, 0.5, 0.58), 0.5)
                cylinder(f"{name}_snout", (0, -0.43, -0.08), 0.17, 0.16, sn, parent=self.head, rot=(math.radians(90), 0, 0), seg=24)
                for sx in (-1, 1):
                    sphere(f"{name}_nos{sx}", (0.06 * sx, -0.515, -0.08), (0.035, 0.015, 0.05), M["mouth"], parent=self.head, seg=8, rings=4)
                    cylinder(f"{name}_ear{sx}", (0.27 * sx, -0.05, 0.38), 0.12, 0.05, bm, parent=self.head, seg=3, r2=0.0,
                             rot=(math.radians(-20), math.radians(25 * sx), 0), smooth_shade=False)
                mouth_z, eye_z = -0.29, 0.13
                tail = torus(f"{name}_tail", (0, 0.85, 0.75), 0.07, 0.025, bm, parent=self.root, rot=(0, math.radians(90), 0))
                tail.name = f"{name}_tail"
            elif kind == "horse":
                mz = mat("horsemuz", (0.9, 0.7, 0.55), 0.5)
                sphere(f"{name}_muz", (0, -0.3, -0.18), (0.24, 0.2, 0.2), mz, parent=self.head)
                mane = mat("mane", (0.25, 0.12, 0.06), 0.5, sheen=0.6)
                for j in range(5):
                    sphere(f"{name}_mane{j}", (0, 0.15 + 0.06 * j, 0.42 - 0.2 * j), 0.13, mane, parent=self.head, seg=16, rings=8)
                for j in range(3):
                    sphere(f"{name}_mn{j}", (0, 0.55 - 0.05 * j, 1.35 - 0.2 * j), 0.13, mane, parent=self.root, seg=16, rings=8)
                for sx in (-1, 1):
                    cylinder(f"{name}_ear{sx}", (0.18 * sx, 0.05, 0.42), 0.07, 0.2, bm, parent=self.head, r2=0.01, seg=12,
                             rot=(0, math.radians(15 * sx), 0))
                cylinder(f"{name}_neckm", (0, -0.55, 1.45), 0.2, 0.7, bm, parent=self.root, rot=(math.radians(-40), 0, 0))
                sphere(f"{name}_tail", (0, 1.05, 1.0), (0.1, 0.1, 0.35), mane, parent=self.root, rot=(math.radians(30), 0, 0))
                mouth_z, eye_z, eye_dx = -0.33, 0.14, 0.13
                front = lambda x, z: sphere_front(0.36)(x, z) - (0.08 if z < -0.15 else 0)  # noqa: E731
            elif kind == "duck":
                beak = mat("beak", (1.0, 0.5, 0.1), 0.4)
                sphere(f"{name}_beak", (0, -0.33, -0.08), (0.17, 0.13, 0.06), beak, parent=self.head)
                sphere(f"{name}_beak2", (0, -0.3, -0.15), (0.14, 0.11, 0.04), beak, parent=self.head)
                for sx in (-1, 1):
                    sphere(f"{name}_wing{sx}", (0.45 * sx, 0.05, 0.6), (0.12, 0.35, 0.22), bm, parent=self.root,
                           rot=(math.radians(-15), 0, math.radians(10 * sx)))
                sphere(f"{name}_tail", (0, 0.5, 0.75), (0.15, 0.18, 0.1), bm, parent=self.root, rot=(math.radians(-30), 0, 0))
                mouth_z, eye_z = -0.12, 0.1
            elif kind == "bear":
                sphere(f"{name}_muz", (0, -0.3, -0.1), (0.18, 0.13, 0.13), mat("bearmuz", (0.85, 0.68, 0.5), 0.6), parent=self.head)
                sphere(f"{name}_nose", (0, -0.43, -0.05), (0.06, 0.04, 0.04), M["eye"], parent=self.head, seg=12, rings=6)
                for sx in (-1, 1):
                    sphere(f"{name}_ear{sx}", (0.3 * sx, 0.05, 0.3), (0.12, 0.06, 0.12), bm, parent=self.head, seg=16, rings=8)
                mouth_z, eye_z = -0.22, 0.1
                front = lambda x, z: sphere_front(0.38)(x, z) - (0.09 if z < -0.05 and abs(x) < 0.17 else 0)  # noqa: E731
            self.face = Face(self.head, front, M, eye_dx * head_r / 0.42 * 1.05, eye_z, (0.06, 0.085), mouth_z, 0.08,
                             cheek=(0.24 * head_r / 0.42 * 1.1, mouth_z + 0.07), cheek_size=0.06, smile=0.03, line=0.011,
                             name=f"{name}_f")
            leg_col = bm if kind != "duck" else mat("beak", (1.0, 0.5, 0.1), 0.4)
            leg_len = {"cow": 0.62, "pig": 0.38, "horse": 0.75, "duck": 0.3, "bear": 0.25}[kind]
            leg_r = {"cow": 0.12, "pig": 0.11, "horse": 0.1, "duck": 0.05, "bear": 0.14}[kind]
            spread = {"cow": (0.3, 0.45), "pig": (0.28, 0.35), "horse": (0.25, 0.48), "duck": (0.15, 0.0), "bear": (0.25, 0.0)}[kind]
        two = kind in ("duck", "bear")
        for i, (sx, sy) in enumerate(((-1, -1), (1, -1)) if two else ((-1, -1), (1, -1), (-1, 1), (1, 1))):
            top = (spread[0] * sx, spread[1] * sy + (0.1 if not two and kind != "sheep" else 0), leg_len + 0.02)
            hipj = empty(f"{name}_hip{i}", top, parent=self.root)
            cylinder(f"{name}_leg{i}", (0, 0, -leg_len / 2), leg_r, leg_len, leg_col, parent=hipj, seg=16)
            if kind == "duck":
                sphere(f"{name}_foot{i}", (0, -0.1, -leg_len), (0.1, 0.16, 0.03), leg_col, parent=hipj, seg=12, rings=6)
            elif kind == "bear":
                sphere(f"{name}_foot{i}", (0, -0.12, -leg_len), (0.15, 0.2, 0.1), leg_col, parent=hipj, seg=12, rings=6)
            else:
                cylinder(f"{name}_hoof{i}", (0, 0, -leg_len + 0.04), leg_r * 1.05, 0.08, dark, parent=hipj, seg=16)
            self.legs.append((hipj, 1 if i in (0, 3) else -1))
        self.wiggle = []
        ctx.on(self._anim)

    def walk_path(self, t_in, t_out, start, end, land=None):
        self.walk = (t_in, t_out, Vector(start), Vector(end), land)

    def _anim(self, f, t):
        c = self.ctx
        pos = self.base.copy()
        stepping = 0.0
        if self.walk:
            t_in, t_out, a, b, land = self.walk
            p = smooth((t - t_in) / max(0.1, t_out - t_in))
            pos = a.lerp(b, p)
            if land:
                pos.z = land.z(pos.x, pos.y)
            stepping = 1.0 if t_in < t < t_out else 0.0
            d = b - a
            head = math.atan2(d.x, -d.y)
            dr = (head - self.rot0 + math.pi) % (2 * math.pi) - math.pi
            key(self.root, f, rotation_euler=(0, 0, self.rot0 + dr * window(t, t_in, t_out, 0.35)))
        pulse = c.pulse(t)
        hop = abs(math.sin(t * math.pi / c.beat)) * 0.05 * stepping + 0.03 * pulse
        key(self.root, f, location=pos + Vector((0, 0, hop)))
        key(self.neck, f, rotation_euler=(0.08 * pulse + 0.05 * math.sin(t * 1.4), math.radians(8 * math.sin(t * math.pi / (2 * c.beat))),
                                          math.radians(10 * math.sin(t * 0.8))))
        s = c.sing(t) if self.sings else 0.0
        for a, b in self.sound_win:
            if a <= t <= b:
                s = max(s, c.sing(t) * 1.2)
        self.face.animate(f, t, min(s, 1.2), self.blink_off)
        for hipj, sx in self.legs:
            key(hipj, f, rotation_euler=(math.sin(t * 2 * math.pi / c.beat) * 0.4 * stepping * sx, 0, 0))


def boat(name, loc, ctx):
    root = empty(name, loc)
    wood = mat("boat_wood", (0.75, 0.42, 0.2), 0.6, coat=0.3)
    inner = mat("boat_in", (0.55, 0.3, 0.14), 0.7)
    stripe = mat("boat_stripe", (0.95, 0.95, 0.95), 0.5)
    sphere(f"{name}_hull", (0, 0, 0.1), (1.15, 1.45, 0.42), wood, parent=root, seg=48, rings=24)
    sphere(f"{name}_in", (0, 0, 0.33), (1.02, 1.32, 0.28), inner, parent=root, seg=48, rings=24)
    torus(f"{name}_rim", (0, 0, 0.45), 1.0, 0.06, stripe, parent=root, scale=(1.09, 1.39, 1.0))
    box(f"{name}_seat", (0, 0.25, 0.42), (1.9, 0.35, 0.08), wood, parent=root, bevel=0.02)
    oars = []
    for sx in (-1, 1):
        lock = empty(f"{name}_lock{sx}", (1.05 * sx, 0.0, 0.5), parent=root)
        cylinder(f"{name}_oar{sx}", (0.55 * sx, 0, 0), 0.03, 1.2, wood, parent=lock, rot=(0, math.radians(90), 0), seg=10)
        sphere(f"{name}_blade{sx}", (1.15 * sx, 0, 0), (0.2, 0.03, 0.1), wood, parent=lock, seg=16, rings=8)
        oars.append((lock, sx))
    return root, oars


def water(name, loc, size, ctx, color=(0.15, 0.55, 0.85)):
    m = mat("water", color, 0.08, coat=1.0)
    nt = m.node_tree
    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 3.0
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.25
    nt.links.new(noise.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], nt.nodes["Principled BSDF"].inputs["Normal"])
    return box(name, loc, (size[0], size[1], 0.1), m)
