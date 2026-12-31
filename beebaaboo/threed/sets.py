"""One 3D set per rhyme: the place, the characters, what they do on each line, and a camera shot per scene.

A shot is (lens_mm, eye_start, target_start, eye_end, target_end); the camera glides from start to end.
Each builder returns {scene_id: [shot, ...], "intro": [shot], "end": [shot]}; repeated scenes take the next shot.
"""

import math

from . import kit  # imports bpy first, which makes mathutils importable
from mathutils import Vector  # noqa: E402
from .kit import Adult, Animal, Child, Land, Star, key, smooth, window


def V(*a):
    return Vector(a)


def _gem(ctx, loc, t_in, t_out):
    m = kit.mat("gem", (0.45, 0.75, 1.0), 0.05, emit=(0.3, 0.6, 1.0), strength=1.5, coat=1.0, metal=0.3)
    import bmesh

    bm = bmesh.new()
    top = [bm.verts.new((0.28 * math.cos(a), 0.28 * math.sin(a), 0.22)) for a in [i * math.pi / 4 for i in range(8)]]
    gir = [bm.verts.new((0.5 * math.cos(a), 0.5 * math.sin(a), 0.0)) for a in [i * math.pi / 4 + math.pi / 8 for i in range(8)]]
    apex = bm.verts.new((0, 0, -0.65))
    bm.faces.new(top)
    for i in range(8):
        j = (i + 1) % 8
        bm.faces.new((top[i], gir[i], top[j]))
        bm.faces.new((gir[i], gir[j], top[j]))
        bm.faces.new((gir[j], gir[i], apex))
    bm.normal_update()
    gem = kit.mesh_obj("gem", bm, m, smooth_shade=False)
    gem.visible_shadow = False
    sm = kit.emissive("sparkle", (0.8, 0.9, 1.0), 4.0)
    sparks = [kit.puffy_star(f"spark{i}", sm, depth=0.3, back=0.2, n=60, rings=5) for i in range(6)]
    for sp in sparks:
        sp.visible_shadow = False

    @ctx.on
    def _anim(f, t):
        g = window(t, t_in + 0.3, t_out - 0.3, 0.5)
        key(gem, f, scale=(max(g * 0.8, 0.001),) * 3)
        key(gem, f, rotation_euler=(math.radians(12), math.radians(-8), t * 1.6))
        key(gem, f, location=loc + V(0, 0, 0.12 * math.sin(t * 2.4)))
        for i, sp in enumerate(sparks):
            a = t * 1.3 + i * math.pi / 3
            key(sp, f, location=loc + V(0.8 * math.cos(a), -0.2, 0.8 * math.sin(a)))
            key(sp, f, scale=(max(g * (0.12 + 0.06 * math.sin(t * 7 + i)), 0.001),) * 3)


def _appear(ctx, obj, t_in, base_scale=1.0, t_out=None):
    @ctx.on
    def _anim(f, t):
        g = smooth((t - t_in) / 0.35)
        if t_out is not None:
            g *= 1 - smooth((t - t_out) / 0.35)
        bounce = 1 + 0.15 * math.sin(math.pi * min(1, max(0, (t - t_in) / 0.5))) if t > t_in else 1
        key(obj, f, scale=(max(g * base_scale * bounce, 0.001),) * 3)


# ------------------------------------------------------------------ twinkle


def twinkle(ctx, M, variant=None):
    kit.night_look()
    land = Land()
    seat = V(-0.75, 2.2, land.z(-0.75, 2.2) - 0.05)
    kit.flowers(land, ctx, avoid=((-0.75, 2.2, 0.7),))
    kit.house("cottage", (3.4, 5.6, land.z(3.4, 5.6) - 0.1), lit=True)
    kit.clouds(ctx, ((-4.5, 16, 7.5, 1.3), (4.0, 18, 9.0, 1.6), (-1.0, 22, 11, 1.4), (7, 20, 5.5, 1.2)))
    kit.tiny_stars(rnd=ctx.rnd)
    star_pos = V(0.0, 6.0, 4.3)
    Star("star", star_pos, ctx, M)
    girl = Child("girl", seat, ctx, M, pose="sit", rot_z=math.radians(8), blink_off=1.7)
    girl.wave_win = [(ctx.line(1) - 0.3, ctx.line(2) - 0.2, 1), (ctx.line(5) - 0.3, ctx.dur + 1, 1)]
    _gem(ctx, V(1.45, 5.6, 4.95), ctx.line(3), ctx.line(4))
    head = seat + V(0, 0, 1.45)
    s = star_pos
    return {
        "intro": [(28, (0.3, -6.5, 1.6), (0.0, 4.0, 3.0), (0.2, -5.0, 1.9), (0.0, 4.0, 3.1))],
        "sky": [
            (40, (0.8, 1.7, 3.6), s + V(0, 0, -0.45), (0.5, 2.2, 3.75), s + V(0, 0, -0.4)),
            (44, (-0.8, 2.0, 3.5), s + V(0, 0, -0.45), (-0.3, 2.4, 3.6), s + V(0, 0, -0.42)),
        ],
        "child": [(30, head + V(0.25, -3.3, -0.45), head + V(0.1, 0, 0.35), head + V(0.05, -2.9, -0.4), head + V(0.05, 0, 0.35))],
        "world": [(26, (0.6, -6.5, 0.9), (0.0, 4.0, 2.6), (0.4, -8.0, 6.0), (0.0, 4.0, 2.2))],
        "diamond": [(30, (0.2, 1.1, 3.9), (0.7, 6.0, 4.25), (0.4, 1.6, 4.0), (0.72, 6.0, 4.3))],
        "window": [(27, (-0.8, -4.6, 1.5), (1.0, 4.0, 2.5), (-0.2, -5.4, 1.8), (0.9, 4.0, 2.6))],
    }


# ------------------------------------------------------------------ baa baa black sheep


def baa_baa(ctx, M, variant=None):
    kit.day_look()
    land = Land(center=(0, 3, -19.5), radius=20)
    kit.clouds(ctx, ((-5, 18, 8, 1.4), (3.5, 20, 9.5, 1.7), (9, 22, 7, 1.3)), color=(1, 1, 1), glow=(0.9, 0.95, 1), strength=0.15)
    kit.barn("barn", (-3.4, 6.5, land.z(-3.4, 6.5) - 0.05), size=1.0, rot_z=math.radians(18))
    kit.tree("tree1", (4.6, 7.5, land.z(4.6, 7.5)), 1.3)
    kit.tree("tree2", (-6.5, 9.0, land.z(-6.5, 9)), 1.5)
    kit.flowers(land, ctx, n=60, area_xy=(-5, 6, -1, 7), avoid=((0, 2.2, 1.0), (2.2, 2.6, 0.6)), glow=0.2)
    sheep = Animal("sheep", (0, 2.2, land.z(0, 2.2)), ctx, M, kind="sheep", wool=(0.035, 0.03, 0.04), rot_z=math.radians(-12))
    # three bags appear beside the sheep on "three bags full"
    for i, x in enumerate((1.0, 1.55, 2.1)):
        b = kit.sack(f"bag{i}", (x, 2.3 + 0.15 * i, land.z(x, 2.3)))
        _appear(ctx, b, ctx.line(1) + 0.2 + 0.35 * i)
    # the master and the dame at the gate
    kit.fence("gate", (2.6, 5.4), (6.4, 5.4), 7, land)
    farmer = Adult("master", (3.4, 4.6, land.z(3.4, 4.6)), ctx, M, outfit=(0.25, 0.4, 0.8), hat="straw", rot_z=math.radians(-12))
    dame = Adult("dame", (5.0, 4.8, land.z(5.0, 4.8)), ctx, M, outfit=(0.85, 0.35, 0.5), hat=None, hair="buns", dress=True,
                 apron=(0.97, 0.97, 0.95), rot_z=math.radians(-20), blink_off=2.2)
    for who, t_in in ((farmer, ctx.line(2)), (dame, ctx.line(2) + 0.9)):
        b = kit.sack(f"{who.root.name}_sack", (0, -0.5, 0.35), parent=who.root, scale=0.8)
        _appear(ctx, b, t_in, 1.0)
        who.hold_win = [(t_in - 0.2, ctx.dur + 1)]
    # the little boy who lives down the lane
    kit.path("lane", (-2.2, 0.2), (-6.4, 5.6), land, width=0.8)
    kit.house("home", (-6.8, 6.4, land.z(-6.8, 6.4) - 0.1), wall=(0.98, 0.9, 0.75), roof=(0.25, 0.45, 0.8), rot_z=math.radians(25))
    start, end = V(-5.6, 4.7, 0), V(-2.9, 1.2, 0)
    boy = Child("boy", (start.x, start.y, land.z(start.x, start.y)), ctx, M, outfit=(0.85, 0.15, 0.15), dots=None, hair="short",
                rot_z=math.radians(10), blink_off=0.6)
    boy.walk_path(ctx.line(3) + 0.1, ctx.line(4) - 0.3, start, end, land)
    b = kit.sack("boy_sack", (0, -0.45, 0.62), parent=boy.root, scale=0.6)
    _appear(ctx, b, ctx.line(3))
    boy.hold_win = [(ctx.line(3) - 0.1, ctx.dur + 1)]
    boy.wave_win = [(ctx.line(5) + 0.4, ctx.dur + 1, 0)]
    dame.wave_win = [(ctx.line(5), ctx.dur + 1, 1)]
    farmer.wave_win = [(ctx.line(5) + 0.3, ctx.dur + 1, 0)]
    sz = land.z(0, 2.2)
    return {
        "intro": [(26, (0.5, -6.5, 1.8 + sz), (0, 4.0, 1.2 + sz), (0.3, -5.2, 1.6 + sz), (0, 4.0, 1.3 + sz))],
        "sheep": [
            (34, (0.6, -2.4, 1.0 + sz), (0, 2.2, 1.0 + sz), (0.3, -1.8, 1.05 + sz), (0, 2.2, 1.0 + sz)),
            (38, (-0.9, -2.0, 1.2 + sz), (0, 2.2, 1.05 + sz), (-0.5, -1.6, 1.15 + sz), (0, 2.2, 1.05 + sz)),
        ],
        "bags": [
            (30, (1.6, -3.0, 1.2 + sz), (1.0, 2.4, 0.8 + sz), (1.2, -2.6, 1.1 + sz), (1.0, 2.4, 0.8 + sz)),
            (30, (0.3, -3.0, 1.4 + sz), (1.0, 2.4, 0.9 + sz), (0.8, -2.7, 1.2 + sz), (1.0, 2.4, 0.8 + sz)),
        ],
        "master": [(30, (3.6, -1.5, 2.0 + sz), (4.2, 4.7, 1.6 + sz), (4.4, -1.2, 1.9 + sz), (4.2, 4.7, 1.6 + sz))],
        "lane": [(28, (-2.4, -2.6, 1.7 + sz), (-5.0, 4.2, 1.0 + sz), (-2.0, -2.4, 1.6 + sz), (-3.3, 1.8, 1.0 + sz))],
        "end": [(24, (0.5, -7.0, 2.2 + sz), (0.0, 4.0, 1.2 + sz), (0.4, -7.6, 2.4 + sz), (0.0, 4.0, 1.3 + sz))],
    }


# ------------------------------------------------------------------ mary had a little lamb


def mary_lamb(ctx, M, variant=None):
    kit.day_look()
    land = Land(center=(0, 3, -19.5), radius=20)
    kit.clouds(ctx, ((-5, 18, 8, 1.4), (4, 20, 9.5, 1.7), (9, 24, 7, 1.3)), color=(1, 1, 1), glow=(0.9, 0.95, 1), strength=0.15)
    kit.path("path", (-0.6, 1.0), (3.9, 9.6), land, width=0.9)
    kit.house("school", (4.4, 10.2, land.z(4.4, 10.2) - 0.1), wall=(0.85, 0.2, 0.18), roof=(0.35, 0.3, 0.35), size=1.25,
              rot_z=math.radians(-20), bell=True)
    for i, (x, y, s) in enumerate(((-3.5, 7, 1.3), (-5.5, 11, 1.6), (6.8, 6.5, 1.2), (8, 12, 1.6), (-1.0, 12, 1.4))):
        kit.tree(f"tree{i}", (x, y, land.z(x, y)), s)
    kit.flowers(land, ctx, n=70, area_xy=(-5, 6, -1, 8), avoid=((-0.4, 2.2, 0.9), (2.2, 6.0, 1.2)), glow=0.2)
    mary = Child("mary", (-0.55, 2.2, land.z(-0.55, 2.2)), ctx, M, outfit=(1.0, 0.82, 0.2), dots=(1.0, 1.0, 1.0), hair="pigtails",
                 dress=True, hair_col=(0.35, 0.18, 0.08), rot_z=math.radians(10), blink_off=0.4)
    lamb = Animal("lamb", (0.55, 2.1, land.z(0.55, 2.1)), ctx, M, kind="sheep", wool=(0.97, 0.97, 1.0), scale=0.7,
                  rot_z=math.radians(-25))
    p0, p1 = V(-0.55, 2.2, 0), V(3.6, 9.0, 0)
    mary.walk_path(ctx.line(4), ctx.line(7) + 1.2, p0, p1, land)
    lamb.walk_path(ctx.line(4) + 0.7, ctx.line(7) + 1.8, V(0.55, 2.1, 0), p1 + V(-0.6, -1.1, 0), land)
    mary.hold_win = [(ctx.line(0) + 0.2, ctx.line(2) - 0.3)]  # a hug
    mary.wave_win = [(ctx.line(7) + 1.0, ctx.dur + 1, 1)]
    # snowflake sparkles on "white as snow"
    flake_m = kit.emissive("flake", (1, 1, 1), 3.0)
    flakes = [kit.sphere(f"flake{i}", (0, 0, 0), 0.04, flake_m, seg=8, rings=4) for i in range(40)]
    seeds = [(ctx.rnd.uniform(-1.4, 2.2), ctx.rnd.uniform(1.0, 3.0), ctx.rnd.uniform(0, 3), ctx.rnd.uniform(0.4, 0.8)) for _ in flakes]
    sz = land.z(0, 2.2)

    @ctx.on
    def _snow(f, t):
        g = window(t, ctx.line(2), ctx.line(4) - 0.2, 0.5)
        for fl, (x, y, ph, sp) in zip(flakes, seeds):
            z = sz + 2.6 - ((t * sp + ph) % 2.6)
            key(fl, f, location=(x + 0.1 * math.sin(t * 2 + ph), y, z))
            key(fl, f, scale=(max(0.0001, 0.04 * g * (0.8 + 0.4 * math.sin(t * 6 + ph))),) * 3)

    return {
        "intro": [(26, (0.4, -6.0, 1.7 + sz), (0.3, 4.0, 1.0 + sz), (0.2, -5.0, 1.6 + sz), (0.3, 4.0, 1.1 + sz))],
        "meadow": [(30, (0.1, -3.4, 1.3 + sz), (0, 2.2, 0.95 + sz), (0.0, -2.8, 1.25 + sz), (0, 2.2, 0.95 + sz))],
        "snow": [(32, (0.5, -2.0, 1.1 + sz), (0.1, 2.15, 0.85 + sz), (0.3, -1.6, 1.05 + sz), (0.15, 2.15, 0.8 + sz))],
        "path": [(28, (-1.2, -2.8, 1.6 + sz), (0.6, 4.0, 1.0 + sz), (-0.6, -1.0, 1.9 + sz), (2.0, 6.5, 1.1 + sz))],
        "school": [(30, (0.6, 1.5, 2.0 + sz), (3.4, 8.8, 1.4 + sz), (1.2, 2.6, 2.1 + sz), (3.6, 9.3, 1.5 + sz))],
        "end": [(28, (1.6, 3.4, 1.8 + sz), (3.4, 8.8, 1.3 + sz), (1.8, 3.8, 1.9 + sz), (3.5, 9.0, 1.4 + sz))],
    }


# ------------------------------------------------------------------ row row row your boat


def row_boat(ctx, M, variant=None):
    kit.day_look(warm=True)
    kit.water("river", (0, 12, -0.05), (9, 40), ctx)
    bank = kit.mat("grass", (0.12, 0.48, 0.14), 0.9, sheen=0.5)
    for sx in (-1, 1):
        kit.sphere(f"bank{sx}", (sx * 12.5, 12, -6.5), (8.0, 30.0, 7.0), bank, seg=64, rings=32)
    for i, (x, y, s) in enumerate(((-5.2, 4, 1.2), (5.4, 6, 1.4), (-5.8, 11, 1.6), (6.0, 14, 1.5), (-5.0, 19, 1.4), (5.6, 22, 1.6))):
        kit.tree(f"willow{i}", (x, y, 0.3), s, leaves=(0.35, 0.62, 0.25))
    kit.clouds(ctx, ((-4, 22, 7, 1.5), (4, 24, 9, 1.8), (0, 28, 5.5, 1.4)), color=(1.0, 0.85, 0.9), glow=(1.0, 0.6, 0.7), strength=0.35)
    boat_root, oars = kit.boat("boat", (0, 2.5, 0.0), ctx)
    boy = Child("boy", (-0.42, 0.25, 0.32), ctx, M, outfit=(0.95, 0.55, 0.15), dots=None, hair="short", pose="sit", blink_off=0.3)
    boy.root.parent = boat_root
    boy.root.scale = (0.85,) * 3
    bear = Animal("bear", (0.45, 0.15, 0.3), ctx, M, kind="bear", scale=0.72, blink_off=1.4)
    bear.root.parent = boat_root
    boy.hold_win = [(-1, ctx.dur + 1)]
    for i, (x, y) in enumerate(((-2.2, 4.5), (-2.9, 5.3), (2.6, 7.0))):
        d = Animal(f"duck{i}", (x, y, -0.1), ctx, M, kind="duck", scale=0.45, sings=False, blink_off=0.3 * i, rot_z=math.radians(-160))
        d.walk_path(0, ctx.dur, V(x, y, -0.1), V(x, y + 3.0, -0.1))
    for i, c in enumerate(((1, 0.5, 0.8), (0.6, 0.7, 1.0), (1.0, 0.85, 0.3))):
        kit.butterfly(f"fly{i}", (1.6 * (i - 1), 2.5 + 0.6 * i, 1.6 + 0.2 * i), c, ctx, phase=i * 2.0)

    @ctx.on
    def _row(f, t):
        key(boat_root, f, location=(0.1 * math.sin(t * 0.7), 2.5 + 0.35 * t, 0.04 * math.sin(t * 2.1)))
        key(boat_root, f, rotation_euler=(math.radians(2 * math.sin(t * 1.7)), math.radians(3 * math.sin(t * 1.3)), 0))
        ph = t * 2 * math.pi / (2 * ctx.beat)
        for lock, sx in oars:
            key(lock, f, rotation_euler=(math.radians(25 * math.sin(ph)), math.radians(-sx * (8 + 12 * math.cos(ph))), 0))

    def follow(lens, off0, tgt0, off1, tgt1, t0, t1):
        y0, y1 = 2.5 + 0.35 * t0, 2.5 + 0.35 * t1
        return (lens, V(*off0) + V(0, y0, 0), V(*tgt0) + V(0, y0, 0), V(*off1) + V(0, y1, 0), V(*tgt1) + V(0, y1, 0))

    L = ctx.line
    return {
        "intro": [follow(28, (0.5, -5.5, 2.2), (0, 2.5, 0.8), (0.3, -4.5, 2.0), (0, 2.5, 0.8), 0, L(0))],
        "boat": [
            follow(32, (0.8, -3.4, 1.2), (0, 0.4, 0.9), (0.4, -2.9, 1.1), (0, 0.4, 0.9), L(0), L(1)),
            follow(32, (-0.9, -3.2, 1.3), (0, 0.4, 0.9), (-0.5, -2.8, 1.15), (0, 0.4, 0.9), L(4), L(5)),
        ],
        "stream": [
            follow(26, (3.5, -3.0, 3.0), (0, 2.0, 0.4), (4.0, -1.0, 3.2), (0, 2.0, 0.4), L(1), L(2)),
            follow(26, (-3.5, -3.0, 3.0), (0, 2.0, 0.4), (-4.0, -1.0, 3.2), (0, 2.0, 0.4), L(5), L(6)),
        ],
        "merry": [
            follow(32, (0.3, -3.3, 1.4), (0, 0.3, 1.0), (0.0, -3.0, 1.35), (0, 0.3, 1.0), L(2), L(3)),
            follow(32, (-0.4, -3.3, 1.5), (0, 0.3, 1.0), (0.1, -3.0, 1.4), (0, 0.3, 1.0), L(6), L(7)),
        ],
        "dream": [
            follow(24, (0.0, -6.0, 1.0), (0, 8.0, 2.4), (0.0, -6.5, 1.4), (0, 8.0, 3.0), L(3), L(4)),
            follow(24, (0.0, -6.0, 1.0), (0, 8.0, 2.4), (0.0, -7.0, 1.6), (0, 8.0, 3.0), L(7), ctx.dur),
        ],
    }


# ------------------------------------------------------------------ hot cross buns


def _buns(name, loc, ctx, M, n=6, faces=True, scale=1.0, parent=None):
    root = kit.empty(name, loc, parent=parent)
    tray = kit.mat("tray", (0.75, 0.75, 0.78), 0.3, metal=0.8)
    kit.box(f"{name}_tray", (0, 0, 0.02), (1.3 * scale, 0.9 * scale, 0.04), tray, parent=root, bevel=0.02)
    bun_m = kit.mat("bun", (0.85, 0.5, 0.2), 0.45, coat=0.5, sss=0.1)
    icing = kit.mat("icing", (0.98, 0.95, 0.88), 0.4)
    k = 0
    cols, rows = (3, 2) if n == 6 else (2, 1)
    buns = []
    for r in range(rows):
        for c in range(cols):
            x = (c - (cols - 1) / 2) * 0.4 * scale
            y = (r - (rows - 1) / 2) * 0.38 * scale
            b = kit.sphere(f"{name}_b{k}", (x, y, 0.1 * scale), 1.0, bun_m, parent=root, radius=0.17 * scale, seg=24, rings=12)
            b.scale = (1, 1, 0.75)
            for rz in (0, 90):
                kit.box(f"{name}_c{k}{rz}", (0, 0, 0.158 * scale), (0.26 * scale, 0.045 * scale, 0.05 * scale), icing, parent=b,
                        rot=(0, 0, math.radians(rz)), bevel=0.01)
            if faces and r == 0:
                fc = kit.Face(b, kit.sphere_front(0.17 * scale), M, 0.055 * scale, 0.0, (0.022 * scale, 0.03 * scale), -0.06 * scale,
                              0.035 * scale, cheek=(0.09 * scale, -0.035 * scale), cheek_size=0.025 * scale, smile=0.015 * scale,
                              line=0.006 * scale, name=f"{name}_f{k}")
                buns.append((b, fc, k))
            k += 1

    @ctx.on
    def _anim(f, t):
        for b, fc, k2 in buns:
            fc.animate(f, t, ctx.sing(t) * 0.6, 0.7 * k2)
            key(b, f, location=(b.location.x, b.location.y, 0.1 * scale + 0.03 * ctx.pulse(t + 0.15 * k2) * scale))

    return root


def hot_cross_buns(ctx, M, variant=None):
    kit.day_look(warm=True)
    land = Land(center=(0, 3, -29.5), radius=30, grass=(0.25, 0.55, 0.2))
    kit.clouds(ctx, ((-5, 20, 8, 1.4), (4, 22, 9.5, 1.7)), color=(1, 1, 1), glow=(1, 0.9, 0.9), strength=0.2)
    gz = land.z(0, 3)
    for i, (x, y, w, r) in enumerate(((-4.5, 8, (0.98, 0.88, 0.7), (0.8, 0.3, 0.2)), (-1.2, 9.5, (0.9, 0.95, 1.0), (0.3, 0.5, 0.8)),
                                      (2.6, 9, (1.0, 0.9, 0.85), (0.85, 0.45, 0.2)), (6, 8, (0.95, 0.98, 0.85), (0.3, 0.6, 0.35)))):
        kit.house(f"shop{i}", (x, y, land.z(x, y) - 0.1), wall=w, roof=r, size=1.3)
    # the bakery stall
    wood = kit.mat("counter", (0.7, 0.45, 0.25), 0.6, coat=0.2)
    kit.box("counter", (0, 3.0, gz + 0.5), (2.6, 0.9, 1.0), wood, bevel=0.04)
    kit.box("countertop", (0, 3.0, gz + 1.02), (2.8, 1.0, 0.06), kit.mat("countertop", (0.95, 0.92, 0.85), 0.4), bevel=0.02)
    for sx in (-1, 1):
        kit.cylinder(f"pole{sx}", (1.3 * sx, 3.5, gz + 2.1), 0.05, 4.2, wood, seg=12)
    kit.box("awning", (0, 3.25, gz + 4.15), (3.0, 1.6, 0.08), kit.striped("awning", (1.0, 0.3, 0.35), (1.0, 0.97, 0.92), 8.0),
            rot=(math.radians(-15), 0, 0))
    _buns("tray1", (-0.55, 2.8, gz + 1.06), ctx, M)
    baker = Adult("baker", (0.55, 3.9, gz), ctx, M, outfit=(0.97, 0.97, 0.97), hat="chef", apron=(0.98, 0.98, 1.0), hair="short",
                  hair_col=(0.2, 0.12, 0.08))
    held = _buns("tray2", (0, -0.55, 0.95), ctx, M, n=2, scale=0.8, parent=baker.root)
    _appear(ctx, held, ctx.line(1) - 0.3)
    baker.hold_win = [(ctx.line(1) - 0.4, ctx.dur + 1)]
    baker.wave_win = []
    # the children at a little table
    kit.cylinder("table", (3.6, 1.6, gz + 0.55), 0.7, 0.06, kit.mat("tablecloth", (0.98, 0.9, 0.95), 0.6), seg=32)
    kit.cylinder("tleg", (3.6, 1.6, gz + 0.27), 0.08, 0.55, wood, seg=12)
    girl = Child("girl", (3.0, 1.9, gz), ctx, M, outfit=(0.95, 0.45, 0.65), dots=(1, 1, 1), hair="buns", dress=True, scale=0.9,
                 rot_z=math.radians(25), blink_off=0.9)
    boy = Child("boy", (4.2, 1.9, gz), ctx, M, outfit=(0.3, 0.7, 0.4), dots=None, hair="short", scale=0.9, rot_z=math.radians(-25),
                blink_off=0.2)
    _buns("plate", (3.6, 1.6, gz + 0.6), ctx, M, n=2, scale=0.7)
    girl.hold_win = [(ctx.line(2) + 0.2, ctx.line(2) + 1.6)]
    boy.hold_win = [(ctx.line(2) + 1.8, ctx.line(3) - 0.2)]
    girl.wave_win = [(ctx.line(3) + 1.5, ctx.dur + 1, 1)]
    boy.wave_win = [(ctx.line(3) + 1.7, ctx.dur + 1, 0)]
    return {
        "intro": [(26, (0.6, -5.5, 2.2 + gz), (0.6, 4.0, 1.4 + gz), (0.4, -4.6, 2.0 + gz), (0.6, 4.0, 1.4 + gz))],
        "buns": [(34, (-0.4, 0.9, 1.9 + gz), (-0.55, 2.8, 1.05 + gz), (-0.5, 1.3, 1.75 + gz), (-0.55, 2.8, 1.05 + gz))],
        "baker": [
            (28, (0.4, -1.6, 2.4 + gz), (0.45, 3.8, 2.2 + gz), (0.6, -1.0, 2.4 + gz), (0.5, 3.8, 2.2 + gz)),
            (26, (-0.6, -1.9, 2.5 + gz), (0.35, 3.8, 2.1 + gz), (-0.2, -1.3, 2.45 + gz), (0.4, 3.8, 2.15 + gz)),
        ],
        "children": [(30, (3.6, -1.6, 1.6 + gz), (3.6, 1.8, 1.0 + gz), (3.6, -1.1, 1.5 + gz), (3.6, 1.8, 1.0 + gz))],
        "end": [(26, (1.2, -5.5, 2.4 + gz), (1.5, 3.0, 1.3 + gz), (1.2, -6.0, 2.5 + gz), (1.5, 3.0, 1.3 + gz))],
    }


# ------------------------------------------------------------------ london bridge


def london_bridge(ctx, M, variant=None):
    kit.day_look()
    kit.water("river", (0, 14, -0.05), (5.0, 40), ctx)
    bank = kit.mat("grass", (0.12, 0.48, 0.14), 0.9, sheen=0.5)
    for sx in (-1, 1):
        kit.sphere(f"bank{sx}", (sx * 10.5, 14, -9.4), (8.0, 30.0, 9.7), bank, seg=64, rings=32)
    kit.clouds(ctx, ((-5, 22, 8, 1.5), (4, 24, 9.5, 1.8)), color=(1, 1, 1), glow=(0.9, 0.95, 1), strength=0.15)
    for i, (x, y, w, r) in enumerate(((-5.5, 12, (0.95, 0.88, 0.75), (0.3, 0.35, 0.6)), (-7.5, 15, (0.9, 0.8, 0.7), (0.7, 0.25, 0.2)),
                                      (5.8, 12.5, (0.98, 0.95, 0.88), (0.25, 0.5, 0.3)), (7.8, 16, (0.92, 0.85, 0.8), (0.75, 0.3, 0.3)))):
        kit.house(f"city{i}", (x, y, 0.25), wall=w, roof=r, size=1.4)
    stone = kit.mat("stone", (0.82, 0.75, 0.62), 0.8)
    dark = kit.mat("archdark", (0.1, 0.1, 0.15), 0.9)
    by = 6.0
    kit.box("deck", (0, by, 1.45), (7.6, 1.2, 0.5), stone, bevel=0.03)
    for i, x in enumerate((-2.4, 0.0, 2.4)):
        kit.box(f"pier{i}", (x, by, 0.6), (0.55, 1.1, 1.4), stone, bevel=0.03)
    for i, x in enumerate((-1.2, 1.2)):
        kit.cylinder(f"arch{i}", (x, by - 0.61, 0.35), 0.85, 0.02, dark, rot=(math.radians(90), 0, 0), seg=32)
    for sx in (-1, 1):
        kit.box(f"tower{sx}", (2.4 * sx, by, 2.6), (0.8, 1.05, 2.2), stone, bevel=0.03)
        kit.cylinder(f"spire{sx}", (2.4 * sx, by, 4.1), 0.62, 0.9, kit.mat("spire", (0.3, 0.45, 0.75), 0.4), seg=4, r2=0.0,
                     smooth_shade=False, rot=(0, 0, math.radians(45)))
        kit.box(f"towerwin{sx}", (2.4 * sx, by - 0.53, 2.8), (0.28, 0.02, 0.5), dark)
        kit.box(f"towerwin2{sx}", (2.4 * sx, by - 0.53, 2.1), (0.28, 0.02, 0.3), dark)
    bricks = []
    for i in range(10):
        x = -1.9 + i * 0.42
        b = kit.box(f"brick{i}", (x, by - 0.45, 1.82), (0.36, 0.22, 0.2), kit.mat("brick", (0.8, 0.36, 0.25), 0.7), bevel=0.02)
        bricks.append((b, x, ctx.rnd.uniform(0, 1)))
    bars = []
    for i in range(3):
        bar = kit.cylinder(f"bar{i}", (-1.2 + 1.2 * i, by - 0.3, 1.75), 0.07, 1.6,
                           kit.mat("iron", (0.55, 0.58, 0.65), 0.3, metal=0.9), rot=(0, math.radians(90), 0), seg=16)
        bars.append(bar)
    fall_a, fall_b = ctx.line(0), ctx.line(2)
    build_a, build_b = ctx.line(4), ctx.line(7)

    @ctx.on
    def _bricks(f, t):
        for k, (b, x, r) in enumerate(bricks):
            wob = math.radians(10 * math.sin(t * 9 + k)) * window(t, fall_a, build_a, 0.3)
            fall = smooth((t - (fall_b - 1.2 + r * 2.0)) / 0.7) if k % 2 == 0 else 0.0
            back = smooth((t - (build_a + 0.5 + k * 0.35)) / 0.5)
            p = fall * (1 - back)
            key(b, f, location=(x, by - 0.45 - 0.6 * p, 1.82 - 1.95 * p))
            key(b, f, rotation_euler=(p * 1.2, wob + p * 0.6, 0))
        for i, bar in enumerate(bars):
            g = smooth((t - (build_a + 1.0 + 1.6 * i)) / 0.5)
            key(bar, f, scale=(max(g, 0.001),) * 3)
            key(bar, f, location=(-1.2 + 1.2 * i, by - 0.65, 1.75 + 0.8 * (1 - g)))

    lady = Adult("lady", (-3.9, 4.0, 0.3), ctx, M, outfit=(1.0, 0.55, 0.7), hat="lady", hair="buns", dress=True, hair_col=(0.5, 0.3, 0.15),
                 rot_z=math.radians(15), blink_off=0.8)
    lady.wave_win = [(ctx.line(3) - 0.2, ctx.line(4) - 0.3, 1), (ctx.line(7) - 0.2, ctx.dur + 1, 1)]
    k1 = Child("kid1", (3.6, 4.2, 0.3), ctx, M, outfit=(0.2, 0.55, 0.95), dots=None, hair="short", hat="hardhat", rot_z=math.radians(-20),
               blink_off=0.3)
    k2 = Child("kid2", (4.5, 4.6, 0.3), ctx, M, outfit=(0.95, 0.4, 0.3), dots=None, hair="buns", hat="hardhat", rot_z=math.radians(-25),
               blink_off=1.2)
    for k in (k1, k2):
        k.hold_win = [(build_a, build_b)]
        k.wave_win = [(build_b + 0.5, ctx.dur + 1, 0)]
    for i, (x, y) in enumerate(((-0.8, 3.0), (0.7, 3.5), (1.6, 2.6))):
        d = Animal(f"duck{i}", (x, y, -0.1), ctx, M, kind="duck", scale=0.45, sings=False, blink_off=0.4 * i, rot_z=math.radians(170))
        d.walk_path(0, ctx.dur, V(x, y, -0.1), V(x + 0.6 * (1 if i % 2 else -1), y + 1.2, -0.1))
    return {
        "intro": [(24, (0.4, -5.5, 2.0), (0, by, 2.2), (0.2, -4.6, 2.0), (0, by, 2.3))],
        "bridge": [
            (28, (-1.2, -2.2, 2.0), (0, by, 2.0), (-0.6, -1.6, 2.1), (0, by, 2.1)),
            (28, (1.4, -2.0, 2.4), (0, by, 2.0), (0.8, -1.4, 2.3), (0, by, 2.1)),
        ],
        "falling": [(32, (0.3, 1.4, 1.9), (0, by, 1.6), (0.0, 2.0, 2.0), (0, by, 1.6))],
        "lady": [
            (28, (-2.9, -0.6, 2.5), (-3.9, 4.0, 2.0), (-3.3, -0.1, 2.5), (-3.9, 4.0, 2.0)),
            (28, (-2.5, -0.6, 2.6), (-3.9, 4.0, 2.0), (-3.2, -0.2, 2.5), (-3.9, 4.0, 2.0)),
        ],
        "build": [(26, (1.3, -1.4, 2.2), (2.8, 5.0, 1.6), (0.9, -0.8, 2.3), (2.4, 5.0, 1.7))],
        "end": [(22, (0.0, -6.0, 2.4), (0, by, 2.0), (0.0, -6.6, 2.6), (0, by, 2.1))],
    }


# ------------------------------------------------------------------ old macdonald


def old_macdonald(ctx, M, variant="cow"):
    kit.day_look()
    land = Land(center=(0, 3, -24.5), radius=25)
    kit.clouds(ctx, ((-5, 20, 8, 1.4), (4, 22, 9.5, 1.7), (9.5, 24, 7, 1.3)), color=(1, 1, 1), glow=(0.9, 0.95, 1), strength=0.15)
    kit.barn("barn", (-2.6, 7.0, land.z(-2.6, 7.0) - 0.05), size=1.2, rot_z=math.radians(12))
    kit.fence("fence1", (0.8, 5.6), (6.0, 5.2), 8, land)
    kit.fence("fence2", (-6.5, 4.8), (-4.2, 5.6), 4, land)
    for i, (x, y, s) in enumerate(((4.8, 9, 1.4), (-6.8, 9.5, 1.6), (7.6, 6.5, 1.2))):
        kit.tree(f"tree{i}", (x, y, land.z(x, y)), s)
    kit.flowers(land, ctx, n=50, area_xy=(-5, 6, -1, 5), avoid=((-0.9, 2.5, 0.8), (1.0, 2.4, 1.2)), glow=0.2)
    gz = land.z(0, 2.5)
    farmer = Adult("farmer", (-0.95, 2.5, land.z(-0.95, 2.5)), ctx, M, outfit=(0.25, 0.42, 0.85), hat="straw", beard=True, hair="short",
                   hair_col=(0.9, 0.9, 0.9), rot_z=math.radians(12))
    farmer.wave_win = [(ctx.line(0) - 0.2, ctx.line(1) + 1.0, 1), (ctx.line(6) - 0.2, ctx.dur + 1, 1)]
    scale = {"cow": 0.85, "pig": 0.95, "duck": 0.95, "sheep": 0.9, "horse": 0.75}[variant]
    kind = variant
    wool = (0.97, 0.97, 1.0)
    animal = Animal(variant, (1.05, 2.4, land.z(1.05, 2.4)), ctx, M, kind=kind, wool=wool, scale=scale, rot_z=math.radians(-30))
    animal.sound_win = [(ctx.line(4), ctx.line(6))]
    notes = []
    cols = ((1, 0.5, 0.7), (0.5, 0.7, 1.0), (1.0, 0.8, 0.2), (0.6, 0.9, 0.5), (0.8, 0.6, 1.0))
    for i in range(6):
        notes.append((kit.music_note(f"note{i}", (0, 0, 0), cols[i % len(cols)]), ctx.rnd.uniform(0, 3), ctx.rnd.uniform(-0.9, 0.9)))
    head_h = {"cow": 1.45, "pig": 0.95, "duck": 1.1, "sheep": 1.1, "horse": 1.9}[variant] * scale
    snd_a, snd_b = ctx.line(4), ctx.line(6)

    @ctx.on
    def _notes(f, t):
        g = window(t, snd_a, snd_b - 0.2, 0.4)
        for n, ph, dx in notes:
            u = (t * 0.6 + ph) % 1.8
            key(n, f, location=(1.05 + dx + 0.15 * math.sin(t * 3 + ph), 2.2, gz + head_h + 0.2 + u))
            key(n, f, scale=(max(0.001, g * min(1, u * 3) * (1 - smooth((u - 1.4) / 0.4)) * 0.9),) * 3)
            key(n, f, rotation_euler=(0, math.radians(15 * math.sin(t * 2 + ph)), 0))

    hz = gz + head_h
    return {
        "intro": [(26, (0.2, -6.5, 2.4 + gz), (0, 4.5, 1.6 + gz), (0.1, -5.4, 2.2 + gz), (0, 4.5, 1.6 + gz))],
        "farm": [
            (28, (-0.2, -2.6, 2.2 + gz), (-1.2, 4.0, 1.8 + gz), (-0.6, -2.0, 2.1 + gz), (-1.4, 4.0, 1.8 + gz)),
            (28, (-1.8, -2.4, 2.2 + gz), (-1.0, 4.0, 1.8 + gz), (-1.2, -2.0, 2.1 + gz), (-1.0, 4.0, 1.8 + gz)),
        ],
        "animal": [(28, (0.6, -3.8, hz + 0.3), (0.1, 2.5, hz - 0.5), (0.3, -3.3, hz + 0.3), (0.1, 2.5, hz - 0.5))],
        "sound": [(34, (1.3, -1.5, hz + 0.2), (1.05, 2.4, hz + 0.1), (1.0, -1.1, hz + 0.25), (1.05, 2.4, hz + 0.15))],
        "end": [(26, (0.0, -6.5, 2.4 + gz), (0, 4.5, 1.6 + gz), (0.2, -7.0, 2.6 + gz), (0, 4.5, 1.7 + gz))],
    }


# ------------------------------------------------------------------ itsy bitsy spider


class Spider:
    """A round purple spider with big eyes and eight wiggly legs, facing the camera (-y)."""

    def __init__(self, name, loc, ctx, M, size=0.32):
        self.ctx = ctx
        self.root = kit.empty(name, loc)
        self.root.scale = (size,) * 3
        body_m = kit.mat("spider", (0.45, 0.22, 0.75), 0.45, coat=0.4, sheen=0.6)
        self.body = kit.sphere(f"{name}_body", (0, 0, 0), (1.0, 0.85, 0.95), body_m, parent=self.root, seg=40, rings=20)
        kit.sphere(f"{name}_tuft", (0, -0.05, 0.95), (0.18, 0.18, 0.22), body_m, parent=self.root, seg=16, rings=8)
        self.face = kit.Face(self.body, kit.sphere_front(1.0), M, 0.34, 0.18, (0.2, 0.27), -0.3, 0.22, cheek=(0.55, -0.2),
                             cheek_size=0.14, smile=0.07, line=0.03, name=f"{name}_f")
        leg_m = kit.mat("spider_leg", (0.32, 0.15, 0.55), 0.5)
        self.legs = []
        for sx in (-1, 1):
            for k, z in enumerate((0.35, 0.1, -0.15, -0.4)):
                e = kit.empty(f"{name}_leg{sx}{k}", (0.78 * sx, 0.05, z), parent=self.root)
                kit.arc(f"{name}_l{sx}{k}", [(0, 0, 0), (0.45 * sx, 0, 0.3), (0.85 * sx, 0, -0.05), (1.0 * sx, 0, -0.35)],
                        0.075, leg_m, e)
                self.legs.append((e, sx, k))
        self.path = []  # (t0, t1, start, end, spin) moves; holds still between them
        self.climbing = []
        ctx.on(self._anim)

    def _where(self, t):
        pos, spin = None, 0.0
        for t0, t1, a, b, sp in self.path:
            if t < t0:
                break
            p = smooth((t - t0) / max(t1 - t0, 1e-3)) if sp == 0 else min(1.0, (t - t0) / max(t1 - t0, 1e-3))
            pos = V(*a).lerp(V(*b), p)
            spin = sp * p if t < t1 else 0.0
        return pos, spin

    def _anim(self, f, t):
        c = self.ctx
        pos, spin = self._where(t)
        if pos is None:
            pos = self.root.location.copy()
        climb = any(t0 <= t <= t1 for t0, t1 in self.climbing)
        bob = 0.04 * math.sin(t * 14) if climb else 0.03 * c.pulse(t)
        key(self.root, f, location=pos + V(0, 0, bob))
        key(self.root, f, rotation_euler=(0, spin, math.radians(8) * c.sway(t)))
        for e, sx, k in self.legs:
            ph = (k + (sx > 0)) % 2 * math.pi
            amp = 0.45 if climb else 0.12
            speed = 14 if climb else 4
            key(e, f, rotation_euler=(0, sx * amp * math.sin(t * speed + ph), 0))
        self.face.animate(f, t, c.sing(t))


def itsy_bitsy(ctx, M, variant=None):
    kit.day_look()
    land = Land(center=(0, 3, -29.5), radius=30, grass=(0.25, 0.6, 0.22))
    gz = land.z(0, 2.5)
    kit.flowers(land, ctx, n=40, area_xy=(-3.5, 3.5, 0.5, 2.6), avoid=((0.9, 2.1, 1.0),))
    kit.clouds(ctx, ((-5, 20, 9, 1.4), (5, 22, 10.5, 1.6)), color=(1, 1, 1), glow=(0.9, 0.9, 1.0), strength=0.2)
    kit.tree("tree_l", (-3.6, 4.5, land.z(-3.6, 4.5) - 0.1), size=1.2, rnd=ctx.rnd)
    kit.tree("tree_r", (4.2, 5.5, land.z(4.2, 5.5) - 0.1), size=1.0, rnd=ctx.rnd)
    # the cottage wall, its gutter and the water spout
    wall = kit.mat("cottage_wall", (0.98, 0.88, 0.72), 0.85)
    kit.box("wall", (0, 3.4, gz + 2.0), (6.0, 0.6, 4.6), wall, bevel=0.05)
    kit.box("eave", (0, 3.15, gz + 4.35), (6.6, 1.2, 0.25), kit.mat("eave", (0.85, 0.3, 0.25), 0.5, coat=0.3), bevel=0.05)
    glass = kit.mat("cottage_glass", (0.6, 0.85, 1.0), 0.1, coat=1)
    frame = kit.mat("cottage_frame", (1, 1, 1), 0.5)
    kit.box("win_frame", (-1.6, 3.08, gz + 2.4), (1.3, 0.06, 1.2), frame)
    kit.box("win", (-1.6, 3.05, gz + 2.4), (1.1, 0.06, 1.0), glass)
    kit.box("win_box", (-1.6, 2.9, gz + 1.72), (1.4, 0.3, 0.25), kit.mat("win_box", (0.55, 0.35, 0.2), 0.7))
    for i in range(5):
        kit.sphere(f"win_fl{i}", (-2.15 + i * 0.28, 2.85, gz + 1.95), 0.11, kit.mat(f"winfl{i}", ((1, 0.5, 0.7), (1, 0.85, 0.3))[i % 2],
                   0.5, emit=((1, 0.5, 0.7), (1, 0.85, 0.3))[i % 2], strength=0.4), seg=12, rings=6)
    kit.box("door", (-0.4 + 2.6, 3.06, gz + 0.95), (0.9, 0.06, 1.9), kit.mat("cottage_door", (0.3, 0.55, 0.75), 0.6), bevel=0.03)
    metal = kit.mat("spout", (0.55, 0.75, 0.85), 0.25, metal=0.6, coat=0.5)
    px, py = 0.9, 2.95
    kit.cylinder("pipe", (px, py, gz + 2.25), 0.13, 4.0, metal, seg=24)
    kit.box("gutter", (0, 2.95, gz + 4.2), (6.4, 0.3, 0.18), metal, bevel=0.04)
    kit.cylinder("pipe_foot", (px, py - 0.25, gz + 0.3), 0.15, 0.55, metal, seg=24, rot=(math.radians(90), 0, 0))
    puddle = kit.cylinder("puddle", (px, 2.0, gz + 0.02), 0.9, 0.02, kit.mat("puddle", (0.35, 0.65, 0.95), 0.05, coat=1.0), seg=40)
    # rain clouds, rain and the sun
    grey = kit.clouds(ctx, ((-0.5, 4.5, gz + 6.0, 1.1), (2.2, 5.0, gz + 6.4, 1.3)), color=(0.55, 0.58, 0.68),
                      glow=(0.3, 0.32, 0.4), strength=0.1, drift=0.0)
    drop_m = kit.mat("drop", (0.55, 0.8, 1.0), 0.05, emit=(0.4, 0.7, 1.0), strength=0.6, coat=1.0)
    drops = []
    for i in range(48):
        x, y = ctx.rnd.uniform(-2.6, 3.8), ctx.rnd.uniform(1.0, 2.8)
        d = kit.sphere(f"drop{i}", (x, y, gz + 3), (0.03, 0.03, 0.1), drop_m, seg=10, rings=6)
        d.visible_shadow = False
        drops.append((d, x, y, ctx.rnd.uniform(0, 5.5)))
    sun_m = kit.mat("sunball", (1.0, 0.78, 0.2), 0.3, emit=(1.0, 0.7, 0.15), strength=1.2, coat=0.5)
    sun_pos = V(2.3, 5.5, gz + 6.4)
    sun = kit.empty("sunroot", sun_pos)
    ball = kit.sphere("sun_ball", (0, 0, 0), 1.0, sun_m, parent=sun, seg=40, rings=20)
    ball.visible_shadow = False
    sun_face = kit.Face(ball, kit.sphere_front(1.0), M, 0.3, 0.15, (0.1, 0.15), -0.22, 0.25, cheek=(0.5, -0.15), cheek_size=0.12,
                        smile=0.08, line=0.03, name="sun_f")
    rays = kit.empty("sun_rays", (0, 0.1, 0), parent=sun)
    for i in range(12):
        a = i * math.pi / 6
        r = kit.cylinder(f"ray{i}", (1.45 * math.cos(a), 0, 1.45 * math.sin(a)), 0.16, 0.6, sun_m, parent=rays, seg=12, r2=0.0,
                         rot=(0, -a + math.pi / 2, 0))
        r.visible_shadow = False
    spider = Spider("spider", (px, py - 0.4, gz + 0.35), ctx, M)
    sy = py - 0.42
    L0, L1, L2, L3 = (ctx.line(i) for i in range(4))
    bottom, top = (px, sy, gz + 0.5), (px, sy, gz + 3.5)
    ground = (px - 0.1, 2.0, gz + 0.32)
    spider.path = [
        (0.0, 0.01, bottom, bottom, 0),
        (L0, L1 - 0.3, bottom, top, 0),
        (L1 + 2.2, L1 + 2.9, top, (px, sy - 0.15, gz + 0.45), 0),  # washed down the spout
        (L1 + 2.9, L1 + 3.4, (px, sy - 0.15, gz + 0.45), ground, 2 * math.pi),  # tumbles out onto the grass
        (L3 - 0.4, L3 + 0.3, ground, bottom, 0),
        (L3 + 0.3, ctx.dur - 1.6, bottom, top, 0),
    ]
    spider.climbing = [(L0, L1 - 0.3), (L3 + 0.3, ctx.dur - 1.6)]
    rain_in, rain_out = L1 - 0.4, L2 + 0.4

    @ctx.on
    def _weather(f, t):
        wet = window(t, rain_in, rain_out, 0.6)
        for k, root in enumerate(grey):
            key(root, f, scale=(max(wet, 0.001),) * 3)
        for d, x, y, ph in drops:
            z = gz + 5.5 - ((t * 7 + ph) % 5.5)
            key(d, f, location=(x, y, z))
            key(d, f, scale=(0.03 * wet + 0.0005, 0.03 * wet + 0.0005, 0.1 * wet + 0.0005))
        pud = smooth((t - (L1 + 1.0)) / 1.5) * (1 - smooth((t - (L2 + 1.0)) / 3.0))
        key(puddle, f, scale=(max(pud, 0.001), max(pud, 0.001), 1))
        shine = smooth((t - (L2 - 0.4)) / 0.8)
        rise = (1 - shine) * -2.5
        key(sun, f, location=sun_pos + V(0, 0, rise + 0.08 * math.sin(t * 2)))
        key(sun, f, scale=(max(shine * 1.0, 0.001),) * 3)
        key(rays, f, rotation_euler=(0, t * 0.5, 0))
        sun_face.animate(f, t, ctx.sing(t) if L2 <= t < L3 else 0.0)

    return {
        "intro": [(26, (0.6, -5.5, gz + 2.2), (0.6, 3.0, gz + 1.8), (0.7, -4.6, gz + 1.9), (0.8, 3.0, gz + 1.5))],
        "spout": [
            (32, (px, -1.6, gz + 1.0), (px, py, gz + 0.9), (px, -1.6, gz + 3.2), (px, py, gz + 3.3)),
            (30, (px - 1.2, -1.7, gz + 1.0), (px, py, gz + 0.9), (px - 0.6, -1.6, gz + 3.3), (px, py, gz + 3.4)),
        ],
        "rain": [(26, (0.5, -3.6, gz + 2.5), (px, py, gz + 2.2), (0.6, -3.2, gz + 2.0), (px, py, gz + 1.5))],
        "sun": [(24, (0.4, -3.8, gz + 1.7), (1.4, 3.5, gz + 3.5), (0.6, -3.5, gz + 1.9), (1.5, 3.5, gz + 3.6))],
        "end": [(26, (px, -4.0, gz + 3.8), (px, py, gz + 3.2), (px, -4.6, gz + 3.9), (px, py, gz + 3.0))],
    }


# ------------------------------------------------------------------ are you sleeping, brother john


def _zzz(name, loc, ctx, t_in, t_out):
    """Little floating z's over a sleeper."""
    m = kit.emissive("zzz", (0.3, 0.45, 0.95), 1.6)
    out = []
    for i in range(3):
        cu = kit.bpy.data.curves.new(f"{name}{i}", "FONT")
        cu.body, cu.extrude, cu.align_x, cu.size = "z", 0.03, "CENTER", 0.55
        o = kit.link(kit.bpy.data.objects.new(f"{name}{i}", cu))
        o.data.materials.append(m)
        o.rotation_euler = (math.radians(90), 0, 0)
        o.visible_shadow = False
        out.append(o)

    @ctx.on
    def _anim(f, t):
        vis = window(t, t_in, t_out, 0.4)
        for i, o in enumerate(out):
            p = ((t * 0.45) + i / 3) % 1
            key(o, f, location=loc + V(0.25 * p + 0.08 * math.sin(t * 2 + i), 0, 0.9 * p))
            key(o, f, scale=(max(vis * (0.6 + 0.6 * p) * math.sin(math.pi * p), 0.001),) * 3)


def are_you_sleeping(ctx, M, variant=None):
    kit.day_look(warm=True)
    land = Land(center=(0, 14, -26), radius=26, grass=(0.3, 0.6, 0.25))
    kit.clouds(ctx, ((-3, 18, 6, 1.4), (5, 20, 7, 1.5)), color=(1, 1, 1), glow=(1, 0.85, 0.85), strength=0.25)
    # the bedroom: floor, a back wall with a window, a side wall and a rug
    wood = kit.mat("floor", (0.72, 0.5, 0.32), 0.55, coat=0.2)
    kit.box("floor", (0, -1.5, -0.05), (18, 9.5, 0.1), wood)
    wall = kit.mat("bedroom_wall", (0.72, 0.82, 0.98), 0.85)
    wx0, wx1, wz0, wz1 = 0.6, 2.4, 1.2, 3.2  # the window opening
    wh = 8.0
    kit.box("wall_l", ((-9 + wx0) / 2, 3.2, wh / 2), (wx0 + 9, 0.4, wh), wall)
    kit.box("wall_r", ((wx1 + 9) / 2, 3.2, wh / 2), (9 - wx1, 0.4, wh), wall)
    kit.box("wall_b", ((wx0 + wx1) / 2, 3.2, wz0 / 2), (wx1 - wx0, 0.4, wz0), wall)
    kit.box("wall_t", ((wx0 + wx1) / 2, 3.2, (wz1 + wh) / 2), (wx1 - wx0, 0.4, wh - wz1), wall)
    frame = kit.mat("win_white", (1, 1, 1), 0.5)
    for nm, loc, sc in (("fr_b", (1.5, 2.95, wz0), (2.0, 0.15, 0.12)), ("fr_t", (1.5, 2.95, wz1), (2.0, 0.15, 0.12)),
                        ("fr_l", (wx0, 2.95, 2.2), (0.12, 0.15, 2.1)), ("fr_r", (wx1, 2.95, 2.2), (0.12, 0.15, 2.1)),
                        ("fr_m", (1.5, 2.95, 2.2), (0.06, 0.1, 2.0))):
        kit.box(nm, loc, sc, frame)
    curtain = kit.striped("curtain", (1.0, 0.75, 0.4), (1.0, 0.95, 0.85), 10.0, axis="Z")
    for sx, x in ((-1, wx0 - 0.25), (1, wx1 + 0.25)):
        kit.sphere(f"curtain{sx}", (x, 2.85, 2.3), (0.3, 0.12, 1.25), curtain, seg=24, rings=12)
    kit.cylinder("rug", (-0.3, 0.3, 0.005), 1.6, 0.02, kit.dotted("rug", (0.95, 0.5, 0.55), (1, 0.9, 0.6), scale=6.0), seg=48)
    for i, (x, z) in enumerate(((-3.0, 2.8), (-2.2, 3.4), (3.4, 3.0))):
        kit.puffy_star(f"wallstar{i}", kit.mat("wallstar", (1.0, 0.85, 0.3), 0.4, emit=(1, 0.8, 0.3), strength=0.6),
                       depth=0.1, back=0.05, n=60, rings=5).location = (x, 2.98, z)
        kit.bpy.data.objects[f"wallstar{i}"].scale = (0.22,) * 3
    kit.area("room", (-0.5, -3.0, 4.2), (math.radians(40), 0, 0), 700, 5, (1.0, 0.9, 0.8))
    kit.point("lamp", (-3.0, 1.6, 1.6), 60, (1.0, 0.75, 0.45), size=0.4)
    # the bed
    bedwood = kit.mat("bed", (0.95, 0.65, 0.4), 0.5, coat=0.3)
    bx, by = -1.6, 1.7
    kit.box("bed_base", (bx, by, 0.25), (2.6, 1.3, 0.4), bedwood, bevel=0.05)
    kit.box("headboard", (bx - 1.3, by, 0.8), (0.15, 1.35, 1.5), bedwood, bevel=0.05)
    kit.box("footboard", (bx + 1.3, by, 0.55), (0.15, 1.35, 0.9), bedwood, bevel=0.05)
    kit.box("mattress", (bx, by, 0.55), (2.5, 1.2, 0.25), kit.mat("sheet", (0.97, 0.97, 1.0), 0.8), bevel=0.06)
    kit.sphere("pillow", (bx - 0.95, by + 0.1, 0.8), (0.32, 0.5, 0.16), kit.mat("pillow", (1, 1, 1), 0.8, sheen=0.6))
    kit.box("blanket", (bx + 0.35, by - 0.02, 0.72), (1.75, 1.3, 0.14), kit.striped("blanket", (0.35, 0.6, 0.95), (0.95, 0.95, 1.0), 9.0),
            bevel=0.06)
    john = Child("john", (bx - 0.6, by + 0.05, 0.6), ctx, M, outfit=(0.45, 0.7, 0.95), dots=(1, 1, 1), hair="short", pose="sit",
                 scale=0.85, sings=False, blink_off=0.4)
    cap = kit.striped("nightcap", (0.35, 0.6, 0.95), (1, 1, 1), 8.0, axis="Z")
    kit.cylinder("cap", (0.05, 0.1, 0.55), 0.42, 0.55, cap, parent=john.head, seg=32, r2=0.08, rot=(math.radians(15), math.radians(-25), 0))
    kit.sphere("cap_pom", (0.2, 0.2, 0.85), 0.11, kit.mat("pom", (1, 1, 1), 0.9, sheen=1.0), parent=john.head)
    sister = Child("sister", (0.35, 1.2, 0), ctx, M, outfit=(1.0, 0.5, 0.65), dots=(1, 1, 1), hair="pigtails", dress=True,
                   rot_z=math.radians(-35), scale=0.95, blink_off=1.3)
    L = [ctx.line(i) for i in range(8)]
    wake = L[5] - 0.2
    sister.wave_win = [(L[1] - 0.2, L[2] - 0.3, 0), (L[4] - 0.2, L[5], 0), (ctx.dur - 2.5, ctx.dur + 1, 1)]
    john.wave_win = [(wake + 0.4, wake + 2.4, 0), (wake + 0.4, wake + 2.4, 1), (ctx.dur - 2.5, ctx.dur + 1, 0)]
    _zzz("zzz", V(bx - 0.4, by - 0.3, 2.05), ctx, 0.0, wake)

    def _sleepy(f, t):
        asleep = 1 - smooth((t - wake) / 0.6)
        key(john.root, f, rotation_euler=(-0.35 * asleep, 0, 0))  # leaning back on the pillow
        key(john.neck, f, rotation_euler=(0.1, 0.35 * asleep + (1 - asleep) * 0.05 * math.sin(t * 1.4),
                                          math.radians(6) * math.sin(t * 0.7)))
        for lid in john.face.lids:
            if asleep > 0.5:
                key(lid, f, scale=(1, 1, 0.08))
        if asleep < 0.5 and t < wake + 1.2:  # a big yawn as he wakes
            y = math.sin(math.pi * min(1, (t - wake) / 1.2))
            key(john.face.mouth, f, scale=(john.face.mw * 0.9, 0.02, 0.01 + 0.9 * john.face.size * y))

    john.extra = _sleepy
    # outside: the bell tower and the morning sun
    tx, ty = 1.5, 7.5
    tz = land.z(tx, ty) - 0.2
    stone = kit.mat("tower", (0.96, 0.9, 0.8), 0.85)
    kit.box("tower", (tx, ty, tz + 1.6), (1.4, 1.4, 3.2), stone)
    for sx in (-1, 1):
        kit.box(f"tower_post{sx}", (tx + 0.6 * sx, ty, tz + 3.75), (0.2, 1.4, 1.1), stone)
    kit.box("tower_cap", (tx, ty, tz + 4.35), (1.6, 1.6, 0.15), stone)
    kit.cylinder("tower_roof", (tx, ty, tz + 4.95), 1.15, 1.1, kit.mat("tower_roof", (0.85, 0.3, 0.28), 0.5, coat=0.3), seg=4,
                 r2=0.0, smooth_shade=False, rot=(0, 0, math.radians(45)))
    pivot = kit.empty("bell_pivot", (tx, ty - 0.1, tz + 4.2))
    gold = kit.mat("bellgold", (1.0, 0.75, 0.25), 0.25, metal=0.9, coat=0.5)
    kit.cylinder("bell", (0, 0, -0.45), 0.42, 0.75, gold, parent=pivot, seg=32, r2=0.18)
    kit.torus("bell_lip", (0, 0, -0.82), 0.42, 0.06, gold, parent=pivot)
    kit.sphere("clapper", (0, 0, -0.85), 0.09, kit.mat("clapper", (0.5, 0.35, 0.2), 0.4, metal=0.6), parent=pivot)
    kit.house("cottage1", (-3.5, 9.5, land.z(-3.5, 9.5) - 0.1), wall=(1.0, 0.9, 0.75), roof=(0.3, 0.5, 0.8), size=1.2)
    kit.tree("tree1", (4.5, 9, land.z(4.5, 9) - 0.1), size=1.3, rnd=ctx.rnd)
    sun_m = kit.mat("morning_sun", (1.0, 0.8, 0.35), 0.3, emit=(1.0, 0.7, 0.3), strength=3.0)
    sunball = kit.sphere("morning_sun", (3.6, 16, 2.0), 1.1, sun_m, seg=32, rings=16)
    sunball.visible_shadow = False
    notes = [kit.music_note(f"bnote{i}", (tx, ty - 0.4, tz + 4.0), c) for i, c in
             enumerate(((1, 0.5, 0.6), (0.5, 0.7, 1.0), (1, 0.85, 0.3), (0.6, 0.9, 0.5)))]
    ringing = [(L[2] - 0.2, L[4]), (L[6] - 0.2, L[7] + 4.5)]

    @ctx.on
    def _bells(f, t):
        r = max(window(t, a, b, 0.4) for a, b in ringing)
        key(pivot, f, rotation_euler=(math.radians(28) * r * math.sin(t * math.pi / ctx.beat), 0, 0))
        up = smooth((t - L[4]) / 6.0)
        key(sunball, f, location=(3.6, 16, 1.0 + 4.5 * up))
        for i, n in enumerate(notes):
            p = ((t * 0.5) + i / 4) % 1
            a = i * math.pi / 2 + 0.6
            key(n, f, location=(tx + 1.4 * p * math.cos(a), ty - 0.6, tz + 4.0 + 1.2 * p * math.sin(a) + 0.5 * p))
            key(n, f, scale=(max(r * math.sin(math.pi * p) * 1.3, 0.001),) * 3)

    head = V(bx - 0.6, by, 1.85)
    bell = V(tx, ty, tz + 3.8)
    return {
        "intro": [(26, (-0.3, -6.0, 2.4), (-0.3, 2.0, 1.4), (-0.5, -5.0, 2.2), (-0.5, 2.0, 1.3))],
        "bed": [(28, head + V(1.0, -3.6, 0.0), head + V(0, 0, -0.35), head + V(0.7, -3.1, 0.0), head + V(0, 0, -0.3))],
        "sister": [
            (27, (0.2, -3.0, 1.7), (-0.6, 1.4, 1.2), (-0.1, -2.6, 1.6), (-0.6, 1.4, 1.2)),
            (28, (1.6, -2.6, 1.8), (-0.5, 1.5, 1.2), (1.2, -2.3, 1.7), (-0.5, 1.5, 1.2)),
        ],
        "bells": [
            (30, (tx, 0.2, 2.0), bell, (tx, 1.0, 2.05), bell),
            (34, (tx - 0.3, 0.8, 2.1), bell, (tx + 0.2, 1.4, 2.1), bell),
        ],
        "awake": [
            (30, head + V(0.8, -3.0, 0.0), head + V(0, 0, -0.2), head + V(0.5, -2.6, 0.0), head + V(0, 0, -0.15)),
            (26, (0.0, -4.0, 2.0), (-0.7, 1.5, 1.2), (0.2, -4.6, 2.1), (-0.7, 1.5, 1.2)),
        ],
        "end": [(26, (0.0, -5.0, 2.2), (-0.4, 2.0, 1.3), (0.0, -5.8, 2.4), (-0.4, 2.0, 1.3))],
    }


# ------------------------------------------------------------------ rain rain go away


def rain_rain(ctx, M, variant=None):
    kit.day_look()
    land = Land(center=(0, 3, -29.5), radius=30, grass=(0.25, 0.6, 0.22))
    gz = land.z(0, 2)
    L = [ctx.line(i) for i in range(8)]
    sunny = L[4] - 0.3
    kit.flowers(land, ctx, n=40, area_xy=(-4, 4, 0.5, 5), avoid=((0.0, 1.6, 1.3),))
    kit.clouds(ctx, ((-5, 20, 9, 1.4), (5, 22, 10.5, 1.6)), color=(1, 1, 1), glow=(0.9, 0.9, 1.0), strength=0.2)
    for i, (x, y, w, r) in enumerate(((-3.6, 5.5, (1.0, 0.9, 0.75), (0.85, 0.3, 0.25)), (3.4, 6.5, (0.92, 0.95, 1.0), (0.3, 0.5, 0.85)))):
        kit.house(f"home{i}", (x, y, land.z(x, y) - 0.1), wall=w, roof=r, size=1.4)
    kit.tree("tree", (5.5, 4.5, land.z(5.5, 4.5) - 0.1), size=1.2, rnd=ctx.rnd)
    kit.fence("fence", (-5, 3.6), (5, 3.6), 14, land)
    puddle = kit.cylinder("puddle", (0.0, 1.6, gz + 0.02), 1.1, 0.02, kit.mat("puddle2", (0.35, 0.65, 0.95), 0.05, coat=1.0), seg=48)
    # rain clouds and rain, until the sun comes out
    grey = kit.clouds(ctx, ((-1.6, 5.5, gz + 5.6, 1.3), (1.6, 6.0, gz + 6.0, 1.5)), color=(0.55, 0.58, 0.68),
                      glow=(0.3, 0.32, 0.4), strength=0.1, drift=0.0)
    drop_m = kit.mat("drop", (0.55, 0.8, 1.0), 0.05, emit=(0.4, 0.7, 1.0), strength=0.6, coat=1.0)
    drops = []
    for i in range(60):
        x, y = ctx.rnd.uniform(-3.2, 3.2), ctx.rnd.uniform(0.2, 3.4)
        d = kit.sphere(f"rdrop{i}", (x, y, gz + 3), (0.03, 0.03, 0.1), drop_m, seg=10, rings=6)
        d.visible_shadow = False
        drops.append((d, x, y, ctx.rnd.uniform(0, 5.5)))
    # the rainbow and the sun
    bows = []
    for i, c in enumerate(((1, 0.3, 0.3), (1, 0.6, 0.2), (1, 0.9, 0.3), (0.4, 0.85, 0.4), (0.35, 0.6, 1.0), (0.65, 0.45, 0.95))):
        rad = 4.6 - i * 0.3
        pts = [(rad * math.cos(a), 0, rad * math.sin(a)) for a in [math.pi * k / 40 for k in range(41)]]
        root = kit.empty(f"bow{i}", (0.3, 9.0, gz - 0.4))
        kit.arc(f"bowarc{i}", pts, 0.16, kit.mat(f"bow{i}", c, 0.4, emit=c, strength=1.0), root).visible_shadow = False
        bows.append(root)
    sun_m = kit.mat("rr_sun", (1.0, 0.8, 0.25), 0.3, emit=(1.0, 0.72, 0.2), strength=1.4)
    sun = kit.empty("rr_sun", (2.8, 8.0, gz + 6.0))
    sb = kit.sphere("rr_sunball", (0, 0, 0), 0.9, sun_m, parent=sun, seg=40, rings=20)
    sb.visible_shadow = False
    sun_face = kit.Face(sb, kit.sphere_front(1.0), M, 0.3, 0.15, (0.1, 0.15), -0.22, 0.25, cheek=(0.5, -0.15), cheek_size=0.12,
                        smile=0.08, line=0.03, name="rr_sun_f")
    # the girl with her umbrella, and two ducklings
    girl = Child("rr_girl", (-0.5, 1.2, gz), ctx, M, outfit=(1.0, 0.82, 0.2), dots=None, hair="pigtails", dress=True,
                 rot_z=math.radians(10), blink_off=0.6)
    brolly = kit.empty("brolly", (0.3, 0.05, 2.65), parent=girl.root, rot=(0, math.radians(-12), 0))
    red = kit.mat("brolly", (0.95, 0.2, 0.25), 0.4, coat=0.5)
    kit.cylinder("brolly_top", (0, 0, 0.2), 1.05, 0.45, red, parent=brolly, seg=8, r2=0.06, smooth_shade=False)
    kit.sphere("brolly_tip", (0, 0, 0.47), 0.06, red, parent=brolly, seg=12, rings=6)
    kit.cylinder("brolly_stick", (0, 0, -0.6), 0.03, 1.6, kit.mat("brolly_stick", (0.3, 0.2, 0.15), 0.5), parent=brolly, seg=8)
    kit.torus("brolly_hook", (0.09, 0, -1.4), 0.09, 0.03, kit.mat("brolly_stick", (0.3, 0.2, 0.15), 0.5), parent=brolly,
              rot=(math.radians(90), 0, 0))
    girl.wave_win = [(L[6] - 0.2, L[7], 0), (ctx.dur - 2.0, ctx.dur + 1, 0)]
    ducks = [Animal(f"duckling{i}", (x, 1.7 + 0.2 * i, gz + 0.02), ctx, M, kind="duck", scale=0.45, rot_z=math.radians(r),
                    blink_off=0.3 + i) for i, (x, r) in enumerate(((0.5, -20), (1.15, 15)))]
    jumps = [(L[2], L[3]), (L[6], L[7])]

    def _girl(f, t):
        hop = 0.0
        for a, b in jumps:
            if a <= t < b:
                hop = 0.28 * abs(math.sin((t - a) * math.pi / ctx.beat))
        key(girl.root, f, location=girl.base + V(0, 0, hop))
        up = 1 - smooth((t - sunny) / 0.8)
        key(brolly, f, scale=(max(up, 0.001),) * 3)
        # the umbrella arm stays up while it rains
        sh = girl.arms[1]
        if up > 0.01:
            key(sh, f, rotation_euler=(math.radians(-10), -math.radians(150) * up, 0))

    girl.extra = _girl

    @ctx.on
    def _weather(f, t):
        wet = 1 - smooth((t - sunny) / 1.0)
        for root in grey:
            key(root, f, scale=(max(wet, 0.001),) * 3)
        for d, x, y, ph in drops:
            z = gz + 5.5 - ((t * 7 + ph) % 5.5)
            key(d, f, location=(x, y, z))
            key(d, f, scale=(0.03 * wet + 0.0005, 0.03 * wet + 0.0005, 0.1 * wet + 0.0005))
        bow = smooth((t - sunny - 0.5) / 1.5)
        for root in bows:
            key(root, f, scale=(max(bow, 0.001),) * 3)
        shine = smooth((t - sunny) / 1.0)
        key(sun, f, scale=(max(shine, 0.001),) * 3)
        key(sun, f, location=(2.8, 8.0, gz + 6.0 - 2.0 * (1 - shine) + 0.08 * math.sin(t * 2)))
        sun_face.animate(f, t, ctx.sing(t) if t >= sunny else 0.0)
        pud = 0.6 + 0.4 * smooth((t - L[1]) / 2.0)
        key(puddle, f, scale=(pud, pud, 1))

    head = V(-0.5, 1.2, gz + 1.5)
    return {
        "intro": [(26, (0.0, -6.0, gz + 2.4), (0.0, 3.0, gz + 2.2), (0.0, -5.0, gz + 2.1), (0.0, 3.0, gz + 2.0))],
        "rain": [
            (24, (0.2, -5.2, gz + 2.0), (0.0, 4.0, gz + 3.0), (0.3, -4.6, gz + 1.9), (0.0, 4.0, gz + 2.8)),
            (26, (-0.6, -4.8, gz + 1.6), (0.0, 2.5, gz + 1.6), (-0.3, -4.2, gz + 1.6), (0.0, 2.5, gz + 1.5)),
        ],
        "girl": [
            (28, head + V(0.6, -4.2, 0.4), head + V(0.2, 0, 0.5), head + V(0.4, -3.8, 0.3), head + V(0.2, 0, 0.45)),
            (28, head + V(-0.8, -4.0, 0.2), head + V(0.2, 0, -0.1), head + V(-0.5, -3.6, 0.2), head + V(0.2, 0, -0.1)),
        ],
        "play": [(26, (0.3, -3.8, gz + 1.4), (0.2, 1.6, gz + 1.0), (0.4, -3.4, gz + 1.3), (0.2, 1.6, gz + 1.0))],
        "sun": [
            (24, (0.0, -4.6, gz + 1.6), (0.6, 5.0, gz + 3.4), (0.2, -4.2, gz + 1.7), (0.6, 5.0, gz + 3.5)),
            (24, (0.4, -5.2, gz + 1.8), (0.5, 5.0, gz + 3.0), (0.2, -5.8, gz + 2.0), (0.5, 5.0, gz + 2.9)),
        ],
        "end": [(24, (0.4, -5.2, gz + 1.8), (0.5, 5.0, gz + 3.0), (0.2, -5.8, gz + 2.0), (0.5, 5.0, gz + 2.9))],
    }


# ------------------------------------------------------------------ the abc song


def _letter(name, ch, loc, size, material, parent=None):
    cu = kit.bpy.data.curves.new(name, "FONT")
    cu.body, cu.extrude, cu.align_x, cu.align_y, cu.size = ch, 0.04, "CENTER", "CENTER", size
    o = kit.link(kit.bpy.data.objects.new(name, cu))
    o.data.materials.append(material)
    o.parent = parent
    o.location = loc
    o.rotation_euler = (math.radians(90), 0, 0)
    return o


def abc_song(ctx, M, variant=None):
    kit.day_look()
    land = Land(center=(0, 3, -29.5), radius=30, grass=(0.28, 0.62, 0.25))
    gz = land.z(0, 2.5)
    kit.clouds(ctx, ((-5, 20, 9, 1.4), (5, 22, 10.5, 1.6)), color=(1, 1, 1), glow=(0.9, 0.9, 1.0), strength=0.2)
    kit.tree("abc_tree_l", (-5.2, 5.5, land.z(-5.2, 5.5) - 0.1), size=1.3, rnd=ctx.rnd)
    kit.tree("abc_tree_r", (5.4, 6.0, land.z(5.4, 6.0) - 0.1), size=1.2, rnd=ctx.rnd)
    kit.flowers(land, ctx, n=40, area_xy=(-4.5, 4.5, -0.5, 1.6))
    cols = [(1.0, 0.4, 0.45), (1.0, 0.65, 0.25), (1.0, 0.85, 0.3), (0.45, 0.8, 0.4), (0.35, 0.65, 1.0), (0.65, 0.45, 0.95)]
    mats = [kit.mat(f"block{i}", c, 0.45, coat=0.5) for i, c in enumerate(cols)]
    ink = kit.mat("block_letter", (1, 1, 1), 0.4, emit=(1, 1, 1), strength=0.3)
    rows = ["ABCDEFG", "HIJKLMNOP", "QRSTUV", "WXYZ"]
    size, gap = 0.62, 0.08
    blocks = {}
    shelf = kit.mat("abc_shelf", (0.98, 0.95, 0.9), 0.6, coat=0.3)

    def row_y(r):
        return 2.4 + r * 0.75

    def row_z(r):  # bottom of the blocks; each row sits a step higher, like bleachers
        return gz + 0.6 + r * 0.72

    for r, letters in enumerate(rows):
        y, zb = row_y(r), row_z(r)
        w = len(letters) * (size + gap)
        kit.box(f"abc_step{r}", (0, y, (zb + gz - 0.3) / 2), (6.8, 0.75, zb - gz + 0.3), shelf, bevel=0.03)
        for k, ch in enumerate(letters):
            x = -w / 2 + (k + 0.5) * (size + gap)
            pos = V(x, y, zb + size / 2)
            root = kit.empty(f"blk_{ch}", pos)
            kit.box(f"blkbox_{ch}", (0, 0, 0), (size, size, size), mats[(r * 2 + k) % len(mats)], parent=root, bevel=0.06)
            _letter(f"blkch_{ch}", ch, (0, -size / 2 - 0.02, 0), 0.45, ink, parent=root)
            blocks[ch] = (root, pos)
    # which sung note each block answers to: the letters lines, then "A B Cs" near the end
    order = list("ABCDEFG") + list("HIJKLMNOP") + list("QRSTUV") + ["W", None, None, "X", "Y", None, "Z"]
    times = {}
    for idx, ch in enumerate(order):
        if ch and idx < len(ctx.spans):
            times.setdefault(ch, []).append(ctx.spans[idx][0])
    base = len(order)
    for off, ch in ((4, "A"), (5, "B"), (6, "C")):  # Now I know my A B Cs
        if base + off < len(ctx.spans):
            times.setdefault(ch, []).append(ctx.spans[base + off][0])
    end = ctx.line(5) + 3 * ctx.beat

    @ctx.on
    def _blocks(f, t):
        for ch, (root, pos) in blocks.items():
            hop = 0.0
            for st in times.get(ch, []):
                p = (t - st) / (0.9 * ctx.beat)
                if 0 <= p <= 1:
                    hop = max(hop, math.sin(math.pi * p))
            wave = 0.06 * math.sin(t * 6 + pos.x * 2) if t > end else 0.0
            key(root, f, location=pos + V(0, 0, 0.35 * hop + max(wave, 0)))
            key(root, f, scale=(1 + 0.18 * hop,) * 3)
            key(root, f, rotation_euler=(0, 0, math.radians(10) * hop * (1 if ord(ch) % 2 else -1)))

    girl = Child("abc_girl", (-1.0, -0.4, land.z(-1.0, -0.4)), ctx, M, outfit=(0.95, 0.45, 0.6), dots=(1, 1, 1), hair="buns",
                 dress=True, scale=0.95, rot_z=math.radians(12), blink_off=0.7)
    girl.wave_win = [(ctx.line(4) - 0.2, ctx.dur + 1, 1)]
    Animal("abc_bear", (1.1, -0.3, land.z(1.1, -0.3) + 0.02), ctx, M, kind="bear", scale=0.75, rot_z=math.radians(-15), blink_off=1.4)

    def row_shot(r, lens=30):
        letters = rows[r]
        y, z = row_y(r), row_z(r) + size / 2
        w = len(letters) * (size + gap)
        x0, x1 = -w / 2 + 0.5, w / 2 - 0.5
        if w < 3:
            x0, x1 = -0.2, 0.2
        return (lens, (x0, y - 2.2, z + 0.55), (x0, y, z), (x1, y - 2.2, z + 0.55), (x1, y, z))

    return {
        "intro": [(24, (0.0, -5.5, gz + 2.4), (0.0, 3.0, gz + 1.5), (0.0, -4.8, gz + 2.2), (0.0, 3.0, gz + 1.4))],
        "row1": [row_shot(0)],
        "row2": [row_shot(1)],
        "row3": [row_shot(2)],
        "row4": [row_shot(3, 32)],
        "sing": [(24, (0.0, -5.4, gz + 2.0), (0.0, 2.6, gz + 1.4), (0.2, -6.0, gz + 2.3), (0.0, 2.6, gz + 1.5))],
        "end": [(24, (0.2, -6.0, gz + 2.3), (0.0, 2.6, gz + 1.5), (0.0, -6.6, gz + 2.6), (0.0, 2.6, gz + 1.6))],
    }


# ------------------------------------------------------------------ count to ten with ducks


def counting_ducks(ctx, M, variant=None):
    kit.day_look()
    land = Land(center=(0, 3, -29.5), radius=30, grass=(0.3, 0.62, 0.25))
    gz = land.z(0, 2.3)
    kit.clouds(ctx, ((-5, 20, 9, 1.4), (5, 22, 10.5, 1.6)), color=(1, 1, 1), glow=(0.9, 0.9, 1.0), strength=0.2)
    kit.cylinder("pond", (0.2, 5.6, land.z(0.2, 5.6) + 0.02), 2.0, 0.04, kit.mat("pond", (0.3, 0.6, 0.95), 0.05, coat=1.0), seg=48)
    for i, (x, y) in enumerate(((-1.2, 5.2), (1.3, 6.0), (2.2, 5.3))):
        kit.cylinder(f"lily{i}", (x, y, land.z(x, y) + 0.06), 0.28, 0.02, kit.mat("lily", (0.3, 0.7, 0.3), 0.5), seg=20)
    kit.tree("cd_tree_l", (-4.0, 6.5, land.z(-4.0, 6.5) - 0.1), size=1.3, rnd=ctx.rnd)
    kit.tree("cd_tree_r", (4.2, 7.0, land.z(4.2, 7.0) - 0.1), size=1.1, rnd=ctx.rnd)
    kit.flowers(land, ctx, n=36, area_xy=(-4.0, 4.0, 0.2, 3.6), avoid=tuple((-3.6 + 0.8 * k, 2.0, 0.35) for k in range(10)))
    num_cols = [(1.0, 0.35, 0.4), (1.0, 0.6, 0.2), (1.0, 0.85, 0.25), (0.4, 0.8, 0.4), (0.3, 0.65, 1.0)]
    nmats = [kit.mat(f"num{i}", c, 0.4, emit=c, strength=0.8) for i, c in enumerate(num_cols)]
    ducks = []
    for k in range(10):
        x, y = -3.6 + 0.8 * k, 2.0
        pos = V(x, y, land.z(x, y) + 0.02)
        d = Animal(f"cduck{k}", tuple(pos), ctx, M, kind="duck", scale=0.42, rot_z=math.radians(ctx.rnd.uniform(-15, 15)),
                   blink_off=0.3 * k)
        n = _letter(f"cnum{k}", str(k + 1), tuple(pos + V(0, -0.1, 1.05)), 0.5, nmats[k % 5])
        ducks.append((d, n, pos))
    first = [0, 1, 2, 3, 4, 5, 6, 8, 9, 10]
    again = [i + 14 for i in first]
    t_in = [ctx.spans[i][0] for i in first]
    t_hop = [ctx.spans[i][0] for i in again]

    @ctx.on
    def _count(f, t):
        for k, (d, n, pos) in enumerate(ducks):
            pop = smooth((t - t_in[k] + 0.1) / 0.3)
            bounce = 1 + 0.25 * math.sin(math.pi * min(1, max(0, (t - t_in[k]) / 0.5))) if t > t_in[k] else 1
            hop = 0.0
            for st in (t_in[k], t_hop[k]):
                p = (t - st) / (0.8 * ctx.beat)
                if 0 <= p <= 1:
                    hop = max(hop, math.sin(math.pi * p))
            key(d.root, f, scale=(max(0.42 * pop * bounce, 0.001),) * 3)
            key(d.root, f, location=pos + V(0, 0, 0.3 * hop))
            key(n, f, scale=(max(pop * (1 + 0.3 * hop), 0.001),) * 3)
            key(n, f, location=pos + V(0, -0.1, 1.05 + 0.3 * hop + 0.04 * math.sin(t * 3 + k)))

    boy = Child("cd_boy", (-4.6, 1.4, land.z(-4.6, 1.4)), ctx, M, outfit=(0.3, 0.6, 0.95), dots=(1, 1, 1), hair="short",
                scale=0.9, rot_z=math.radians(-20), blink_off=0.5)
    boy.wave_win = [(ctx.line(2) - 0.2, ctx.line(3), 1), (ctx.line(4) + 1.4, ctx.dur + 1, 1), (ctx.line(4) + 1.4, ctx.dur + 1, 0)]
    z = land.z(0, 2.0)

    def pan(x0, x1, lens=30, back=2.8, up=0.9):
        return (lens, (x0, 2.0 - back, z + up), (x0, 2.0, z + 0.5), (x1, 2.0 - back, z + up), (x1, 2.0, z + 0.5))

    return {
        "intro": [(26, (-4.2, -2.6, z + 1.6), (-4.4, 1.6, z + 1.1), (-4.0, -2.2, z + 1.5), (-4.2, 1.6, z + 1.0))],
        "one": [pan(-3.4, 1.0), pan(-3.6, 1.2, 28, 3.2, 1.2)],
        "ten": [pan(1.6, 3.4), pan(1.4, 3.6, 28, 3.2, 1.2)],
        "boy": [(28, (-3.2, -2.4, z + 1.6), (-4.3, 1.5, z + 1.1), (-3.0, -2.0, z + 1.5), (-4.2, 1.5, z + 1.1))],
        "end": [(20, (0.0, -4.4, z + 1.5), (0.0, 2.0, z + 0.8), (0.0, -5.0, z + 1.7), (0.0, 2.0, z + 0.9))],
    }


# ------------------------------------------------------------------ the colours song


def colours_song(ctx, M, variant=None):
    kit.day_look()
    land = Land(center=(0, 3, -29.5), radius=30, grass=(0.3, 0.62, 0.25))
    gz = land.z(0, 1.0)
    kit.clouds(ctx, ((-5, 20, 9, 1.4), (5, 22, 10.5, 1.6)), color=(1, 1, 1), glow=(0.9, 0.9, 1.0), strength=0.2)
    kit.tree("col_tree_l", (-3.6, 5.0, land.z(-3.6, 5.0) - 0.1), size=1.3, rnd=ctx.rnd)
    kit.tree("col_tree_r", (3.8, 5.5, land.z(3.8, 5.5) - 0.1), size=1.2, rnd=ctx.rnd)
    kit.house("col_house", (0.2, 7.5, land.z(0.2, 7.5) - 0.1), wall=(1.0, 0.92, 0.8), roof=(0.4, 0.6, 0.9), size=1.4)
    kit.flowers(land, ctx, n=40, area_xy=(-3.5, 3.5, -0.5, 3.5), avoid=((0, 1.0, 0.6),))
    colours = [("red", (1.0, 0.15, 0.15)), ("yellow", (1.0, 0.85, 0.1)), ("green", (0.2, 0.75, 0.25)), ("blue", (0.15, 0.4, 1.0)),
               ("purple", (0.6, 0.25, 0.9)), ("orange", (1.0, 0.5, 0.1)), ("pink", (1.0, 0.55, 0.75)), ("white", (0.97, 0.97, 0.97)),
               ("brown", (0.5, 0.3, 0.15))]
    word_note = [0, 2, 4, 6, 7, 10, 20, 21, 23]
    slots = [(-1.5, 3.7), (-0.5, 3.9), (0.5, 3.9), (1.5, 3.7), (-1.0, 4.9), (1.0, 4.9), (-1.6, 2.6), (0.0, 2.75), (1.6, 2.6)]
    dark_ink = kit.mat("ink_dark", (0.12, 0.08, 0.2), 0.5)
    light_ink = kit.mat("ink_light", (1, 1, 1), 0.4, emit=(1, 1, 1), strength=0.4)
    string_m = kit.mat("string", (0.95, 0.95, 0.95), 0.6)
    hand = V(0.15, 0.75, gz + 1.0)
    balloons = []
    for k, (name, c) in enumerate(colours):
        root = kit.empty(f"bal_{name}", tuple(hand))
        m = kit.mat(f"balloon_{name}", c, 0.2, coat=1.0)
        kit.sphere(f"balb_{name}", (0, 0, 0), (0.42, 0.4, 0.5), m, parent=root, seg=32, rings=16)
        kit.cylinder(f"balk_{name}", (0, 0, -0.52), 0.06, 0.08, m, parent=root, seg=12, r2=0.02)
        kit.arc(f"bals_{name}", [(0, 0, -0.55), (0.06, 0, -0.85), (-0.05, 0, -1.15), (0.03, 0, -1.4)], 0.008, string_m, root)
        ink = dark_ink if name in ("yellow", "white", "pink") else light_ink
        size = 0.2 if len(name) <= 4 else 0.16
        _letter(f"ball_{name}", name, (0, -0.42, 0.02), size, ink, parent=root)
        x, zr = slots[k]
        balloons.append((root, V(x, 2.0, gz + zr), k))
    t_word = [ctx.spans[i][0] for i in word_note]
    t_again = [ctx.spans[i + 24][0] for i in word_note]

    @ctx.on
    def _float(f, t):
        for root, slot, k in balloons:
            p = smooth((t - t_word[k] + 0.15) / 1.4)
            pos = hand.lerp(slot, p) + V(0.12 * math.sin(t * 1.3 + k), 0, 0.1 * math.sin(t * 1.7 + k * 0.7))
            pulse = 0.0
            for st in (t_word[k], t_again[k]):
                q = (t - st) / (0.9 * ctx.beat)
                if 0 <= q <= 1:
                    pulse = max(pulse, math.sin(math.pi * q))
            grow = smooth((t - t_word[k] + 0.2) / 0.25)
            key(root, f, location=pos)
            key(root, f, scale=(max(grow * (1 + 0.2 * pulse), 0.001),) * 3)
            key(root, f, rotation_euler=(0, math.radians(6) * math.sin(t * 1.1 + k), 0))

    girl = Child("col_girl", (0, 1.0, land.z(0, 1.0)), ctx, M, outfit=(0.95, 0.5, 0.7), dots=(1, 1, 1), hair="pigtails", dress=True,
                 scale=0.95, blink_off=0.8)
    girl.wave_win = [(ctx.line(2) - 0.2, ctx.line(3) - 0.2, 1), (ctx.line(6) - 0.2, ctx.line(7) - 0.2, 0), (ctx.dur - 2.4, ctx.dur + 1, 1)]
    top = V(0, 2.0, gz + 3.8)
    return {
        "intro": [(24, (0.0, -5.0, gz + 1.8), (0.0, 2.0, gz + 1.4), (0.0, -4.4, gz + 1.7), (0.0, 2.0, gz + 1.5))],
        "warm": [
            (28, top + V(0, -4.6, -0.8), top + V(0, 0, -0.2), top + V(0, -4.2, -0.6), top + V(0, 0, 0.0)),
            (26, top + V(-0.8, -4.6, -1.0), top + V(0, 0, -0.1), top + V(0.6, -4.4, -0.8), top + V(0, 0, 0.0)),
        ],
        "more": [(28, top + V(0, -4.4, -0.3), top + V(0, 0, 0.6), top + V(0, -4.0, -0.1), top + V(0, 0, 0.8))],
        "rainbow": [(22, (0.0, -5.6, gz + 2.0), (0.0, 2.0, gz + 2.6), (0.0, -6.2, gz + 2.2), (0.0, 2.0, gz + 2.7))],
        "last": [(26, (0.0, -4.8, gz + 1.8), (0.0, 2.0, gz + 2.3), (0.0, -4.4, gz + 1.9), (0.0, 2.0, gz + 2.5))],
        "end": [(22, (0.0, -6.2, gz + 2.2), (0.0, 2.0, gz + 2.7), (0.0, -6.8, gz + 2.4), (0.0, 2.0, gz + 2.8))],
    }


# ------------------------------------------------------------------ animal sounds on the farm


def animal_sounds(ctx, M, variant=None):
    kit.day_look()
    land = Land(center=(0, 3, -24.5), radius=25)
    kit.clouds(ctx, ((-5, 20, 8, 1.4), (4, 22, 9.5, 1.7)), color=(1, 1, 1), glow=(0.9, 0.95, 1), strength=0.15)
    kit.barn("as_barn", (0.3, 7.6, land.z(0.3, 7.6) - 0.05), size=1.3)
    kit.fence("as_fence_l", (-5.5, 5.4), (-1.8, 5.8), 5, land)
    kit.fence("as_fence_r", (2.4, 5.8), (5.8, 5.4), 5, land)
    for i, (x, y, sz) in enumerate(((4.6, 8.5, 1.4), (-5.0, 8.8, 1.5))):
        kit.tree(f"as_tree{i}", (x, y, land.z(x, y)), sz)
    kit.flowers(land, ctx, n=40, area_xy=(-4, 4, -0.5, 1.2), glow=0.2)
    cast = {  # kind: (x, y, scale, head height)
        "cow": (-0.95, 3.2, 0.8, 1.45), "horse": (0.0, 4.1, 0.7, 1.9), "bear": (0.95, 3.2, 0.85, 1.25),
        "pig": (-1.9, 2.0, 0.85, 0.95), "sheep": (0.0, 1.9, 0.8, 1.1), "duck": (1.9, 2.0, 0.9, 1.1),
    }
    sounds = {"cow": [2, 37], "pig": [7, 40], "sheep": [10, 29], "duck": [13, 34], "horse": [16, 43], "bear": [19, 46]}
    sing_all = [22, 49]
    animals = {}
    for kind, (x, y, sc, hh) in cast.items():
        pos = V(x, y, land.z(x, y))
        a = Animal(f"as_{kind}", tuple(pos), ctx, M, kind=kind, wool=(0.97, 0.97, 1.0), scale=sc,
                   rot_z=math.radians(-12 * x), blink_off=ctx.rnd.uniform(0, 2), sings=False)
        wins = []
        for i in sounds[kind] + sing_all:
            n = 3 if i not in sing_all else 5
            st = ctx.spans[i][0]
            en = ctx.spans[min(i + n - 1, len(ctx.spans) - 1)]
            wins.append((st - 0.05, en[0] + en[1] + 0.05))
        a.sound_win = wins
        animals[kind] = (a, pos, sc, hh, wins)

    @ctx.on
    def _hop(f, t):
        for kind, (a, pos, sc, hh, wins) in animals.items():
            hop = 0.0
            for st, en in wins[:2]:
                if st <= t <= en:
                    hop = 0.18 * abs(math.sin((t - st) * math.pi / (0.5 * ctx.beat)))
            key(a.root, f, location=pos + V(0, 0, hop + 0.03 * ctx.pulse(t)))

    def close(kind, lens=30, dx=0.3):
        a, pos, sc, hh, _ = animals[kind]
        h = hh * sc
        return (lens, pos + V(dx, -3.0, h + 0.15), pos + V(0, 0, h - 0.15), pos + V(dx * 0.4, -2.6, h + 0.1), pos + V(0, 0, h - 0.1))

    gz = land.z(0, 2.6)
    return {
        "intro": [(24, (0.0, -4.4, gz + 2.6), (0.0, 3.0, gz + 1.0), (0.0, -3.8, gz + 2.5), (0.0, 3.0, gz + 0.9))],
        "cow": [close("cow")],
        "pig": [close("pig", 30, -0.3)],
        "sheep": [close("sheep")],
        "duck": [close("duck", 32, -0.3)],
        "all": [
            (22, (0.0, -3.8, gz + 2.5), (0.0, 2.8, gz + 0.9), (0.0, -3.4, gz + 2.4), (0.0, 2.8, gz + 0.9)),
            (22, (-0.9, -3.6, gz + 2.5), (0.0, 2.8, gz + 0.9), (0.9, -3.6, gz + 2.5), (0.0, 2.8, gz + 0.9)),
        ],
        "sing": [(22, (0.0, -4.0, gz + 2.6), (0.0, 2.8, gz + 1.0), (0.0, -4.6, gz + 2.8), (0.0, 2.8, gz + 1.0))],
        "end": [(22, (0.0, -4.6, gz + 2.8), (0.0, 2.8, gz + 1.0), (0.0, -5.2, gz + 3.0), (0.0, 2.8, gz + 1.1))],
    }


# ------------------------------------------------------------------ the shapes song


def shapes_song(ctx, M, variant=None):
    kit.day_look()
    land = Land(center=(0, 3, -29.5), radius=30, grass=(0.3, 0.62, 0.25))
    gz = land.z(0, 1.0)
    kit.clouds(ctx, ((-5, 20, 9, 1.4), (5, 22, 10.5, 1.6)), color=(1, 1, 1), glow=(0.9, 0.9, 1.0), strength=0.2)
    kit.tree("sh_tree_l", (-3.4, 5.5, land.z(-3.4, 5.5) - 0.1), size=1.3, rnd=ctx.rnd)
    kit.tree("sh_tree_r", (3.6, 6.0, land.z(3.6, 6.0) - 0.1), size=1.2, rnd=ctx.rnd)
    kit.flowers(land, ctx, n=40, area_xy=(-3.5, 3.5, -0.5, 3.5), avoid=((0, 0.6, 0.6),))
    up = (math.radians(90), 0, 0)  # faces the camera
    y = 2.4

    def shape(name, color, loc):
        root = kit.empty(f"shp_{name}", loc)
        return root, kit.mat(f"shape_{name}", color, 0.35, coat=0.6)

    circle, cm = shape("circle", (1.0, 0.25, 0.3), (-0.95, y, gz + 3.6))
    kit.cylinder("shp_circle_d", (0, 0, 0), 0.5, 0.22, cm, parent=circle, seg=48, rot=up)
    square, sm = shape("square", (0.25, 0.5, 1.0), (0.95, y, gz + 3.6))
    kit.box("shp_square_b", (0, 0, 0), (0.92, 0.22, 0.92), sm, parent=square, bevel=0.05)
    tri, tm = shape("triangle", (0.3, 0.8, 0.35), (0.0, y, gz + 4.7))
    import bmesh

    bm = bmesh.new()
    pts = [(0.62 * math.sin(a), 0.62 * math.cos(a)) for a in (0, 2 * math.pi / 3, 4 * math.pi / 3)]  # point up
    front = [bm.verts.new((x, -0.11, z)) for x, z in pts]
    back = [bm.verts.new((x, 0.11, z)) for x, z in pts]
    bm.faces.new(front[::-1])
    bm.faces.new(back)
    for i in range(3):
        j = (i + 1) % 3
        bm.faces.new((front[i], front[j], back[j], back[i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    tri_o = kit.mesh_obj("shp_tri_p", bm, tm, smooth_shade=False)
    tri_o.parent = tri
    star, stm = shape("star", (1.0, 0.8, 0.15), (-0.95, y, gz + 2.5))
    sb = kit.puffy_star("shp_star_b", stm, depth=0.3, back=0.2, n=80, rings=6)
    sb.parent, sb.scale = star, (0.55, 0.55, 0.55)
    heart, hm = shape("heart", (1.0, 0.45, 0.7), (0.95, y, gz + 2.5))
    for sx in (-1, 1):
        kit.sphere(f"shp_heart_l{sx}", (0.21 * sx, 0, 0.12), (0.29, 0.13, 0.29), hm, parent=heart, seg=32, rings=16)
    tip = kit.cylinder("shp_heart_v", (0, 0, -0.18), 0.48, 0.5, hm, parent=heart, seg=32, r2=0.0, rot=(math.radians(180), 0, 0))
    tip.scale = (1.0, 0.27, 1.0)
    faces = {}
    for nm, root, front in (("circle", circle, -0.12), ("square", square, -0.12), ("triangle", tri, -0.12)):
        faces[nm] = kit.Face(root, lambda x, z, d=front: d, M, 0.15, 0.08, (0.07, 0.1), -0.1, 0.1, cheek=(0.27, -0.05),
                             cheek_size=0.06, smile=0.04, line=0.015, name=f"shp_{nm}_f")
    S = ctx.spans
    named = {"circle": [S[0][0], S[18][0]], "square": [S[2][0], S[21][0]], "triangle": [S[4][0], S[28][0]],
             "star": [S[7][0]], "heart": [S[9][0]]}
    own = {"circle": (ctx.line(2), ctx.line(3)), "square": (ctx.line(3), ctx.line(4)), "triangle": (ctx.line(4), ctx.line(5))}
    dance = ctx.line(5)
    shapes = {"circle": circle, "square": square, "triangle": tri, "star": star, "heart": heart}
    base = {k: v.location.copy() for k, v in shapes.items()}

    @ctx.on
    def _shapes(f, t):
        for k, root in shapes.items():
            first = named[k][0]
            pop = smooth((t - first + 0.1) / 0.3)
            p = 0.0
            for st in named[k]:
                q = (t - st) / (0.9 * ctx.beat)
                if 0 <= q <= 1:
                    p = max(p, math.sin(math.pi * q))
            spin, hop, sway = 0.0, 0.0, 0.0
            if k in own and own[k][0] <= t < own[k][1]:
                a = (t - own[k][0]) / (own[k][1] - own[k][0])
                if k == "circle":
                    spin = -2 * math.pi * 2 * a
                elif k == "square":
                    sway = math.radians(12) * math.sin(t * math.pi / ctx.beat)
                else:
                    hop = 0.35 * abs(math.sin(t * math.pi / ctx.beat))
            if t >= dance:
                hop += 0.15 * abs(math.sin((t + hash(k) % 7) * math.pi / ctx.beat))
                sway += math.radians(8) * math.sin(t * 3 + len(k))
            key(root, f, location=base[k] + V(0, 0, 0.08 * math.sin(t * 1.5 + len(k)) + hop))
            key(root, f, scale=(max(pop * (1 + 0.2 * p), 0.001),) * 3)
            key(root, f, rotation_euler=(0, spin + sway, 0))
        for k, fc in faces.items():
            fc.animate(f, t, ctx.sing(t) if (k in own and own[k][0] <= t < own[k][1]) or t >= dance else 0.0)

    girl = Child("sh_girl", (0, 1.5, land.z(0, 1.5)), ctx, M, outfit=(0.6, 0.45, 0.95), dots=(1, 1, 1), hair="buns", dress=True,
                 scale=0.95, blink_off=0.6, look_up=0.25)
    girl.wave_win = [(ctx.line(1) - 0.2, ctx.line(2), 1), (dance - 0.2, ctx.dur + 1, 0), (dance - 0.2, ctx.dur + 1, 1)]

    def close(root, lens=30):
        p = base[[k for k, v in shapes.items() if v is root][0]]
        return (lens, p + V(0.2, -3.0, -0.2), p, p + V(-0.1, -2.6, -0.1), p)

    mid = V(0, y, gz + 3.2)
    return {
        "intro": [(24, (0.0, -5.0, gz + 2.0), (0.0, y, gz + 2.6), (0.0, -4.4, gz + 2.1), (0.0, y, gz + 2.8))],
        "shapes": [(26, mid + V(0, -4.8, -0.6), mid, mid + V(0, -4.3, -0.4), mid)],
        "circle": [close(circle)],
        "square": [close(square)],
        "triangle": [close(tri)],
        "all": [(22, (0.0, -5.2, gz + 2.0), (0.0, y, gz + 2.7), (0.0, -5.8, gz + 2.2), (0.0, y, gz + 2.8))],
        "end": [(22, (0.0, -5.8, gz + 2.2), (0.0, y, gz + 2.8), (0.0, -6.4, gz + 2.4), (0.0, y, gz + 2.9))],
    }


# ------------------------------------------------------------------ this old man


class Puppy:
    """A little brown puppy with floppy ears and a wagging tail, facing the camera (-y)."""

    def __init__(self, name, loc, ctx, M, scale=0.6, rot_z=0.0):
        self.ctx = ctx
        self.root = kit.empty(name, loc, rot=(0, 0, rot_z))
        self.root.scale = (scale,) * 3
        self.base = V(*loc)
        fur = kit.mat("puppy", (0.7, 0.45, 0.25), 0.8, sheen=0.8)
        dark = kit.mat("puppy_dark", (0.35, 0.2, 0.12), 0.8, sheen=0.6)
        light = kit.mat("puppy_light", (0.95, 0.85, 0.7), 0.8)
        kit.sphere(f"{name}_body", (0, 0.25, 0.55), (0.42, 0.6, 0.4), fur, parent=self.root)
        kit.sphere(f"{name}_chest", (0, -0.15, 0.55), (0.3, 0.2, 0.3), light, parent=self.root)
        for sx in (-1, 1):
            for sy in (-0.1, 0.6):
                kit.sphere(f"{name}_leg{sx}{sy}", (0.22 * sx, sy, 0.18), (0.11, 0.11, 0.2), fur, parent=self.root, seg=16, rings=8)
        self.head = kit.sphere(f"{name}_head", (0, -0.3, 1.05), 0.38, fur, parent=self.root)
        kit.sphere(f"{name}_snout", (0, -0.62, 0.95), (0.18, 0.14, 0.13), light, parent=self.root)
        kit.sphere(f"{name}_nose", (0, -0.76, 1.0), (0.07, 0.05, 0.05), M["eye"], parent=self.root, seg=12, rings=6)
        self.ears = []
        for sx in (-1, 1):
            e = kit.empty(f"{name}_earj{sx}", (0.3 * sx, -0.25, 1.3), parent=self.root)
            kit.sphere(f"{name}_ear{sx}", (0.06 * sx, 0, -0.2), (0.11, 0.06, 0.25), dark, parent=e, seg=16, rings=8)
            self.ears.append((e, sx))
        self.tail = kit.empty(f"{name}_tailj", (0, 0.82, 0.75), parent=self.root)
        kit.sphere(f"{name}_tail", (0, 0.05, 0.18), (0.06, 0.06, 0.22), fur, parent=self.tail, rot=(math.radians(-20), 0, 0))
        self.face = kit.Face(self.head, kit.sphere_front(1.0), M, 0.36, 0.15, (0.15, 0.2), -0.45, 0.16, cheek=(0.55, -0.15),
                             cheek_size=0.12, smile=0.05, line=0.03, name=f"{name}_f", cheeks=True)
        self.happy = []
        ctx.on(self._anim)

    def _anim(self, f, t):
        c = self.ctx
        happy = max([window(t, a, b, 0.3) for a, b in self.happy] + [0.0])
        wag = (0.5 + 0.9 * happy) * math.sin(t * (8 + 8 * happy))
        key(self.tail, f, rotation_euler=(0, wag, 0))
        for e, sx in self.ears:
            key(e, f, rotation_euler=(0, sx * (0.15 + 0.2 * happy * abs(math.sin(t * 6))), 0))
        hop = 0.15 * happy * abs(math.sin(t * math.pi / c.beat)) + 0.02 * c.pulse(t)
        key(self.root, f, location=self.base + V(0, 0, hop))
        self.face.animate(f, t, 0.6 * happy * abs(math.sin(t * 9)), 0.8)


def this_old_man(ctx, M, variant=None):
    kit.day_look(warm=True)
    land = Land(center=(0, 3, -29.5), radius=30, grass=(0.3, 0.6, 0.24))
    gz = land.z(0, 1.5)
    kit.clouds(ctx, ((-5, 20, 9, 1.4), (5, 22, 10.5, 1.6)), color=(1, 1, 1), glow=(1, 0.9, 0.9), strength=0.2)
    home = V(2.8, 5.2, land.z(2.8, 5.2) - 0.1)
    kit.house("tom_home", tuple(home), wall=(1.0, 0.9, 0.75), roof=(0.85, 0.35, 0.25), size=1.5, rot_z=math.radians(-20))
    kit.tree("tom_tree", (-3.4, 5.6, land.z(-3.4, 5.6) - 0.1), size=1.4, rnd=ctx.rnd)
    kit.fence("tom_fence", (-4.5, 4.0), (1.2, 4.4), 8, land)
    kit.path("tom_path", (-0.4, 1.2), (2.4, 4.4), land, width=0.7)
    kit.flowers(land, ctx, n=40, area_xy=(-4, 4, -0.5, 3.8), avoid=((-0.4, 1.4, 0.7), (1.2, 2.6, 0.8)))
    start = V(-0.4, 1.4, land.z(-0.4, 1.4))
    door = V(2.3, 4.3, land.z(2.3, 4.3))
    man = Adult("tom_man", tuple(start), ctx, M, outfit=(0.85, 0.35, 0.3), hat="straw", beard=True, hair="short",
                hair_col=(0.92, 0.92, 0.92), rot_z=math.radians(10))
    pup = Puppy("tom_pup", (1.1, 1.6, land.z(1.1, 1.6) + 0.01), ctx, M, scale=0.55, rot_z=math.radians(-25))
    bone_m = kit.mat("bone", (0.98, 0.95, 0.88), 0.6)
    bone = kit.empty("tom_bone", (0, -0.75, 0.88), parent=pup.root)
    kit.cylinder("tom_bone_s", (0, 0, 0), 0.05, 0.42, bone_m, parent=bone, seg=12, rot=(0, math.radians(90), 0))
    for sx in (-1, 1):
        for sz in (-1, 1):
            kit.sphere(f"tom_bone_k{sx}{sz}", (0.22 * sx, 0, 0.05 * sz), 0.07, bone_m, parent=bone, seg=12, rings=6)
    nm = kit.mat("tom_num", (1.0, 0.75, 0.2), 0.4, emit=(1.0, 0.65, 0.15), strength=1.0)
    nums = [_letter(f"tom_num{i}", ch, (0.7, 1.2, gz + 2.5), 1.1, nm) for i, ch in enumerate("12")]
    notes = [kit.music_note(f"tom_note{i}", (0, 0, 0), c) for i, c in enumerate(((1, 0.5, 0.6), (0.5, 0.7, 1.0), (1, 0.85, 0.3)))]
    S = ctx.spans
    L = [ctx.line(i) for i in range(8)]
    roll = [(L[3], L[4] - 0.2), (L[7], ctx.dur - 0.4)]
    back = (L[4] - 0.1, L[4] + 2.0)
    man.wave_win = [(L[0] - 0.2, L[1], 1), (L[4] - 0.2, L[5], 1)]
    man.hold_win = [(L[1], L[2]), (L[5], L[6])]  # tapping knick-knack
    pup.happy = [(S[20][0] - 0.2, L[3] + 1.0), (S[52][0] - 0.2, L[7] + 1.0)]
    num_win = [(S[5][0] - 0.1, L[2]), (S[37][0] - 0.1, L[6])]
    bone_t = [S[24][0], S[56][0]]

    def _walk(f, t):
        pos, spin = start, 0.0
        for a, b in roll:
            if a <= t:
                p = smooth((t - a) / (b - a))
                pos = start.lerp(door, p)
                spin = 2 * math.pi * 2 * p if t < b else 0.0
        if back[0] <= t < back[1]:
            pos = door.lerp(start, smooth((t - back[0]) / (back[1] - back[0])))
        elif roll[0][1] <= t < back[0]:
            pos = door
        pos = V(pos.x, pos.y, land.z(pos.x, pos.y))
        key(man.root, f, location=pos + V(0, 0, 0.6 * abs(math.sin(spin / 2)) if spin else 0))
        key(man.root, f, rotation_euler=(spin, 0, math.radians(10)))

    man.extra = _walk

    @ctx.on
    def _props(f, t):
        for k, (n, (a, b)) in enumerate(zip(nums, num_win)):
            g = window(t, a, b, 0.3)
            key(n, f, scale=(max(g * (1 + 0.1 * math.sin(t * 5)), 0.001),) * 3)
        have = 1.0 if any(bt - 0.1 <= t < bt + (L[4] - L[3]) * 1.5 for bt in bone_t) else 0.0
        key(bone, f, scale=(max(have, 0.001),) * 3)
        tapping = max(window(t, L[1], L[2], 0.3), window(t, L[5], L[6], 0.3))
        for i, n in enumerate(notes):
            p = ((t * 0.7) + i / 3) % 1
            key(n, f, location=start + V(0.3 * math.sin(i * 2.1 + p * 3), -0.6, 1.4 + 1.2 * p))
            key(n, f, scale=(max(tapping * math.sin(math.pi * p), 0.001),) * 3)

    head = start + V(0, 0, 2.1)
    dogp = V(1.1, 1.6, land.z(1.1, 1.6))
    return {
        "intro": [(24, (0.6, -4.8, gz + 2.0), (0.8, 3.0, gz + 1.6), (0.5, -4.2, gz + 1.9), (0.8, 3.0, gz + 1.5))],
        "man": [
            (26, head + V(0.2, -4.2, 0.2), head + V(0, 0, 0.5), head + V(0.1, -3.7, 0.1), head + V(0, 0, 0.5)),
            (26, head + V(-0.6, -4.0, 0.3), head + V(0, 0, 0.5), head + V(-0.3, -3.6, 0.2), head + V(0, 0, 0.5)),
        ],
        "knick": [(28, head + V(0.4, -3.8, -0.1), head + V(0, 0, -0.2), head + V(0.2, -3.4, -0.1), head + V(0, 0, -0.2))],
        "dog": [(30, dogp + V(-0.3, -2.4, 0.9), dogp + V(0, 0, 0.5), dogp + V(-0.1, -2.0, 0.8), dogp + V(0, 0, 0.5))],
        "home": [(22, (0.4, -4.6, gz + 2.2), (1.0, 3.2, gz + 1.4), (0.8, -4.2, gz + 2.1), (1.4, 3.6, gz + 1.4))],
        "end": [(22, (0.8, -4.2, gz + 2.1), (1.4, 3.6, gz + 1.4), (0.6, -4.8, gz + 2.3), (1.4, 3.6, gz + 1.5))],
    }


def farmer_dell(ctx, M, variant=None):
    """The farmer, then his wife, then their little girl join in; everyone dances round on each hi-ho line."""
    kit.day_look(warm=True)
    land = Land(center=(0, 3, -29.5), radius=30, grass=(0.32, 0.62, 0.24))
    gz = land.z(0, 1.5)
    kit.clouds(ctx, ((-5, 21, 9.5, 1.5), (4.5, 22, 10.5, 1.7)), color=(1, 1, 1), glow=(1, 0.92, 0.85), strength=0.2)
    kit.barn("dell_barn", (-3.6, 7.2, land.z(-3.6, 7.2) - 0.1), size=1.3, rot_z=math.radians(18))
    kit.house("dell_home", (3.6, 6.4, land.z(3.6, 6.4) - 0.1), wall=(1.0, 0.92, 0.78), roof=(0.3, 0.55, 0.85), size=1.4,
              rot_z=math.radians(-22))
    kit.tree("dell_tree1", (-5.6, 4.6, land.z(-5.6, 4.6) - 0.1), size=1.5, rnd=ctx.rnd)
    kit.tree("dell_tree2", (6.0, 8.6, land.z(6.0, 8.6) - 0.1), size=1.3, rnd=ctx.rnd)
    kit.fence("dell_fence", (-5.2, 5.2), (-1.2, 5.6), 7, land)
    kit.flowers(land, ctx, n=44, area_xy=(-4.5, 4.5, -0.8, 4.6), avoid=((0, 1.8, 2.0), (2.6, 4.4, 0.9), (-2.6, 4.6, 0.9)))
    S = ctx.spans
    L = [ctx.line(i) for i in range(12)]
    ring_c = V(0, 1.8, 0)
    dances = [(L[2] - 0.1, L[3] - 0.05), (L[6] - 0.1, L[7] - 0.05), (L[10] - 0.1, L[11] - 0.05)]
    farmer = Adult("dell_farmer", (0, 1.4, gz), ctx, M, outfit=(0.25, 0.45, 0.85), hat="straw", hair="short",
                   hair_col=(0.45, 0.26, 0.12), blink_off=0.3)
    wife = Adult("dell_wife", (2.4, 4.3, gz), ctx, M, outfit=(0.95, 0.45, 0.6), hat="lady", hair="buns", dress=True,
                 hair_col=(0.55, 0.3, 0.12), apron=(1, 1, 1), blink_off=0.9)
    girl = Child("dell_girl", (-2.4, 4.5, gz), ctx, M, outfit=(1.0, 0.8, 0.25), dots=(1, 1, 1), hair="pigtails", dress=True,
                 blink_off=1.6)
    # where each one stands between dances, by stage: farmer alone, with his wife, then all three
    rows = {
        "farmer": [V(0, 1.4, 0), V(-0.7, 1.4, 0), V(-1.0, 1.4, 0)],
        "wife": [V(2.4, 4.3, 0), V(0.7, 1.4, 0), V(1.0, 1.4, 0)],
        "girl": [V(-2.4, 4.5, 0), V(-2.4, 4.5, 0), V(0, 1.25, 0)],
    }
    joins = {"wife": (L[4] - 0.4, L[4] + 2.2), "girl": (L[8] - 0.4, L[8] + 2.2)}
    angles = {"farmer": math.pi * 1.5, "wife": math.pi * 1.5 + 2.1, "girl": math.pi * 1.5 - 2.1}

    def stage(t):
        return 0 if t < L[4] - 0.4 else (1 if t < L[8] - 0.4 else 2)

    def mover(who, ch):
        def _f(f, t):
            st = stage(t)
            pos = rows[who][st]
            turn = 0.0
            if who in joins:
                a, b = joins[who]
                prev = rows[who][max(st - 1, 0)]
                if a <= t < b:
                    p = smooth((t - a) / (b - a))
                    pos = prev.lerp(rows[who][st], p)
                    d = rows[who][st] - prev
                    turn = math.atan2(d.x, -d.y) * window(t, a, b, 0.4)
            members = ["farmer"] + (["wife"] if st >= 1 else []) + (["girl"] if st >= 2 else [])
            hop = 0.0
            for k, (a, b) in enumerate(dances):
                if who in members and a - 0.3 <= t < b + 0.3:
                    w = window(t, a, b, 0.45)
                    ang = angles[who] + 2 * math.pi * smooth((t - a) / (b - a))
                    ring = ring_c + V(1.15 * math.cos(ang), 1.15 * math.sin(ang), 0)
                    pos = pos.lerp(ring, w)
                    turn = 0.45 * math.sin(ang - math.pi * 1.5) * w
                    hop = 0.18 * abs(math.sin(t * math.pi / ctx.beat)) * w
            key(ch.root, f, location=V(pos.x, pos.y, land.z(pos.x, pos.y) + hop))
            key(ch.root, f, rotation_euler=(0, 0, turn))
        return _f

    for who, ch in (("farmer", farmer), ("wife", wife), ("girl", girl)):
        ch.extra = mover(who, ch)
        ch.wave_win = [(a, b, 0) for a, b in dances] + [(a, b, 1) for a, b in dances]
    farmer.wave_win += [(L[4] - 0.6, L[4] + 1.6, 1), (L[8] - 0.6, L[8] + 1.6, 0)]  # beckons them in
    wife.wave_win += [(L[8] - 0.6, L[8] + 1.6, 1)]
    hm = kit.mat("dell_heart", (1.0, 0.35, 0.5), 0.4, emit=(1.0, 0.3, 0.45), strength=0.8)
    hearts = []
    for i in range(3):
        h = kit.empty(f"dell_heart{i}", (0, 0, 0))
        for sx in (-1, 1):
            kit.sphere(f"dell_heart{i}_{sx}", (0.1 * sx, 0, 0.06), 0.13, hm, parent=h, seg=16, rings=8)
        kit.cylinder(f"dell_heart{i}_tip", (0, 0, -0.1), 0.2, 0.26, hm, parent=h, seg=16, r2=0.0, rot=(math.pi, 0, 0))
        hearts.append(h)
    notes = [kit.music_note(f"dell_note{i}", (0, 0, 0), c) for i, c in enumerate(((1, 0.5, 0.6), (0.5, 0.7, 1.0), (1, 0.85, 0.3), (0.6, 0.9, 0.5)))]
    heart_win = [(L[5] - 0.2, L[6] - 0.2), (L[9] - 0.2, L[10] - 0.2)]

    @ctx.on
    def _props(f, t):
        dancing = max([window(t, a, b, 0.4) for a, b in dances])
        for i, n in enumerate(notes):
            p = ((t * 0.55) + i / 4) % 1
            ang = i * math.pi / 2 + t * 0.6
            key(n, f, location=ring_c + V(2.0 * math.cos(ang), 2.0 * math.sin(ang) * 0.5, gz + 1.2 + 1.6 * p))
            key(n, f, scale=(max(dancing * math.sin(math.pi * p), 0.001),) * 3)
        hw = max([window(t, a, b, 0.4) for a, b in heart_win])
        for i, h in enumerate(hearts):
            p = ((t * 0.5) + i / 3) % 1
            key(h, f, location=V(-0.3 + 0.6 * i - 0.3 + 0.15 * math.sin(t * 2 + i), 1.2, gz + 3.0 + 0.9 * p))
            key(h, f, scale=(max(hw * math.sin(math.pi * p) * 1.1, 0.001),) * 3)

    fh = V(0, 1.4, gz + 2.3)
    pair = V(0, 1.4, gz + 1.9)
    trio = V(0, 1.4, gz + 1.6)
    ring = V(0, 1.8, gz + 1.5)
    return {
        "intro": [(24, (0.5, -5.4, gz + 2.6), (0, 4.0, gz + 1.6), (0.2, -4.8, gz + 2.4), (0, 3.6, gz + 1.6))],
        "farmer": [
            (26, fh + V(0.4, -4.2, 0.1), fh + V(0, 0, -0.1), fh + V(0.1, -3.7, 0.0), fh + V(0, 0, -0.1)),
            (26, fh + V(-0.6, -4.0, 0.2), fh + V(0, 0, -0.1), fh + V(-0.3, -3.6, 0.1), fh + V(0, 0, -0.1)),
        ],
        "wife": [
            (24, pair + V(1.2, -4.6, 0.4), pair + V(0.8, 0.8, 0), pair + V(0.6, -4.4, 0.3), pair + V(0.4, 0.4, 0)),
            (24, pair + V(-0.4, -4.6, 0.3), pair, pair + V(0.2, -4.3, 0.2), pair),
        ],
        "child": [
            (24, trio + V(-1.0, -5.0, 0.6), trio + V(-0.8, 1.2, 0), trio + V(-0.4, -4.8, 0.5), trio + V(-0.2, 0.4, 0)),
            (24, trio + V(0.4, -5.0, 0.5), trio, trio + V(0.1, -4.6, 0.4), trio),
        ],
        "dance": [
            (24, ring + V(0, -6.0, 1.7), ring + V(0, 0, 0.4), ring + V(0.9, -5.6, 1.6), ring + V(0, 0, 0.4)),
            (24, ring + V(-1.0, -6.0, 1.6), ring + V(0, 0, 0.4), ring + V(0.2, -5.6, 1.6), ring + V(0, 0, 0.4)),
            (24, ring + V(1.0, -6.2, 1.8), ring + V(0, 0, 0.4), ring + V(-0.6, -5.8, 1.7), ring + V(0, 0, 0.4)),
        ],
        "end": [(24, trio + V(0.3, -5.2, 0.8), trio + V(0, 1.0, 0), trio + V(0.1, -6.6, 1.4), trio + V(0, 2.2, 0.2))],
    }


def weather_song(ctx, M, variant=None):
    """Sunshine, then rain, then snow: each verse changes the sky over the same little garden."""
    kit.day_look()
    land = Land(center=(0, 3, -29.5), radius=30, grass=(0.28, 0.6, 0.24))
    gz = land.z(0, 1.6)
    L = [ctx.line(i) for i in range(12)]
    to_rain, to_snow = L[4] - 0.3, L[8] - 0.3
    kit.clouds(ctx, ((-5, 20, 9, 1.4), (5, 22, 10.5, 1.6)), color=(1, 1, 1), glow=(0.95, 0.95, 1.0), strength=0.2)
    kit.house("wx_home", (-3.4, 6.2, land.z(-3.4, 6.2) - 0.1), wall=(1.0, 0.9, 0.75), roof=(0.85, 0.3, 0.3), size=1.4,
              rot_z=math.radians(15))
    kit.tree("wx_tree", (3.8, 5.6, land.z(3.8, 5.6) - 0.1), size=1.3, rnd=ctx.rnd)
    kit.fence("wx_fence", (-5, 4.2), (5, 4.6), 14, land)
    kit.flowers(land, ctx, n=36, area_xy=(-4, 4, -0.5, 3.8), avoid=((0, 1.6, 1.6), (2.4, 2.6, 0.9)))
    girl = Child("wx_girl", (-0.65, 1.3, gz), ctx, M, outfit=(1.0, 0.45, 0.55), dots=(1, 1, 1), hair="buns", dress=True,
                 rot_z=math.radians(12), blink_off=0.5)
    boy = Child("wx_boy", (0.65, 1.3, gz), ctx, M, outfit=(0.3, 0.6, 0.95), dots=(1, 0.85, 0.3), hair="short",
                hair_col=(0.25, 0.14, 0.07), rot_z=math.radians(-12), blink_off=1.3)
    # sunny: a big smiling sun
    sun_m = kit.mat("wx_sun", (1.0, 0.8, 0.25), 0.3, emit=(1.0, 0.72, 0.2), strength=1.4)
    sun = kit.empty("wx_sun", (2.3, 7.5, gz + 6.6))
    sb = kit.sphere("wx_sunball", (0, 0, 0), 0.9, sun_m, parent=sun, seg=40, rings=20)
    sb.visible_shadow = False
    rays = []
    for i in range(10):
        a = 2 * math.pi * i / 10
        r = kit.cylinder(f"wx_ray{i}", (1.25 * math.cos(a), 0.1, 1.25 * math.sin(a)), 0.13, 0.4, sun_m, parent=sun, seg=10,
                         r2=0.0, rot=(0, math.pi / 2 - a, 0))
        r.visible_shadow = False
        rays.append(r)
    sun_face = kit.Face(sb, kit.sphere_front(1.0), M, 0.3, 0.15, (0.1, 0.15), -0.22, 0.25, cheek=(0.5, -0.15), cheek_size=0.12,
                        smile=0.08, line=0.03, name="wx_sun_f")
    # rainy: grey clouds, drops and a red umbrella over both children
    grey = kit.clouds(ctx, ((-1.5, 5.0, gz + 5.4, 1.3), (1.6, 5.6, gz + 5.8, 1.5)), color=(0.55, 0.58, 0.68),
                      glow=(0.3, 0.32, 0.4), strength=0.1, drift=0.0)
    drop_m = kit.mat("wx_drop", (0.55, 0.8, 1.0), 0.05, emit=(0.4, 0.7, 1.0), strength=0.6, coat=1.0)
    snow_m = kit.mat("wx_snow", (1, 1, 1), 0.6, emit=(0.9, 0.95, 1.0), strength=0.5)
    fall = []
    for i in range(70):
        x, y = ctx.rnd.uniform(-3.2, 3.2), ctx.rnd.uniform(-0.4, 3.6)
        d = kit.sphere(f"wx_drop{i}", (x, y, gz + 3), (0.03, 0.03, 0.1), drop_m, seg=10, rings=6)
        f = kit.sphere(f"wx_flake{i}", (x, y, gz + 3), 0.06, snow_m, seg=10, rings=6)
        d.visible_shadow = f.visible_shadow = False
        fall.append((d, f, x, y, ctx.rnd.uniform(0, 5.5)))
    brolly = kit.empty("wx_brolly", (0, 1.25, gz + 2.75))
    red = kit.mat("wx_brolly", (0.95, 0.2, 0.25), 0.4, coat=0.5)
    kit.cylinder("wx_brolly_top", (0, 0, 0.2), 1.45, 0.55, red, parent=brolly, seg=8, r2=0.06, smooth_shade=False)
    kit.sphere("wx_brolly_tip", (0, 0, 0.5), 0.07, red, parent=brolly, seg=12, rings=6)
    kit.cylinder("wx_brolly_stick", (0, 0, -0.75), 0.035, 1.9, kit.mat("wx_stick", (0.3, 0.2, 0.15), 0.5), parent=brolly, seg=8)
    # snowy: a white blanket on the grass and a smiling snowman
    blanket = kit.sphere("wx_blanket", (0, 3, -29.5 + 0.02), 30.0, kit.mat("wx_blanket", (0.96, 0.97, 1.0), 0.7, sss=0.2),
                         seg=96, rings=48)
    snowman = kit.empty("wx_snowman", (2.4, 2.6, land.z(2.4, 2.6)), rot=(0, 0, math.radians(-20)))
    wm = kit.mat("wx_snowman", (0.97, 0.98, 1.0), 0.6, sss=0.25)
    kit.sphere("wx_sm_low", (0, 0, 0.5), 0.55, wm, parent=snowman)
    kit.sphere("wx_sm_mid", (0, 0, 1.25), 0.4, wm, parent=snowman)
    smh = kit.sphere("wx_sm_head", (0, 0, 1.85), 0.3, wm, parent=snowman, seg=32, rings=16)
    kit.Face(smh, kit.sphere_front(0.3), M, 0.1, 0.05, (0.04, 0.05), -0.09, 0.08, name="wx_sm_f")
    kit.cylinder("wx_sm_nose", (0, -0.36, 1.85), 0.045, 0.22, kit.mat("wx_carrot", (1.0, 0.5, 0.1), 0.5), parent=snowman,
                 seg=12, r2=0.0, rot=(math.radians(90), 0, 0))
    scarf = kit.mat("wx_scarf", (0.9, 0.2, 0.25), 0.7, sheen=0.6)
    kit.torus("wx_sm_scarf", (0, 0, 1.58), 0.27, 0.07, scarf, parent=snowman)
    hat = kit.mat("wx_sm_hat", (0.15, 0.15, 0.2), 0.5)
    kit.cylinder("wx_sm_brim", (0, 0, 2.1), 0.32, 0.04, hat, parent=snowman, seg=24)
    kit.cylinder("wx_sm_top", (0, 0, 2.28), 0.2, 0.34, hat, parent=snowman, seg=24)
    for i, z in enumerate((1.4, 1.2, 1.0)):
        kit.sphere(f"wx_sm_btn{i}", (0, -0.4 + 0.05 * (1.4 - z), z), 0.045, hat, parent=snowman, seg=12, rings=6)
    caps = []
    for ch, cl in ((girl, (0.55, 0.35, 0.9)), (boy, (0.2, 0.7, 0.45))):
        cap = kit.empty(f"{ch.root.name}_wcap", (0, 0.05, 0.3), parent=ch.head)
        cm = kit.mat(f"wx_cap{cl}", cl, 0.8, sheen=0.8)
        kit.sphere(f"{ch.root.name}_wcap_s", (0, 0, 0), (0.56, 0.58, 0.42), cm, parent=cap)
        kit.sphere(f"{ch.root.name}_wcap_p", (0, 0, 0.45), 0.14, kit.mat("wx_pom", (1, 1, 1), 0.9, sheen=1.0), parent=cap,
                   seg=16, rings=8)
        caps.append(cap)
    # the weather word, big and bright, on the lines that name it
    words = []
    for k, (w, c, x) in enumerate((("SUNNY", (1.0, 0.7, 0.15), -0.15), ("RAINY", (0.15, 0.4, 1.0), 0.0),
                                   ("SNOWY", (0.45, 0.75, 1.0), 0.6))):
        words.append(_letter(f"wx_word{k}", w, (x, 0.4, gz + 2.95), 0.6,
                             kit.mat(f"wx_word{k}", c, 0.4, emit=c, strength=1.0)))
    word_win = [(L[3] - 0.1, L[4] - 0.5), (L[7] - 0.1, L[8] - 0.5), (L[11] - 0.1, ctx.dur - 0.5)]
    for ch in (girl, boy):
        ch.wave_win = [(L[2] - 0.2, L[3] + 0.5, 0), (L[2] - 0.2, L[3] + 0.5, 1), (L[10] - 0.2, L[11] + 0.5, 0),
                       (L[10] - 0.2, L[11] + 0.5, 1)]
    jumps = [(L[3], L[4] - 0.4), (L[7], L[8] - 0.4), (L[11], ctx.dur - 1.0)]

    def hopper(ch):
        def _f(f, t):
            hop = 0.0
            for a, b in jumps:
                if a <= t < b:
                    hop = 0.22 * abs(math.sin((t - a) * math.pi / ctx.beat))
            key(ch.root, f, location=ch.base + V(0, 0, hop))
        return _f

    girl.extra, boy.extra = hopper(girl), hopper(boy)

    @ctx.on
    def _weather(f, t):
        sunny = 1 - smooth((t - to_rain) / 0.8)
        wet = smooth((t - to_rain) / 0.8) * (1 - smooth((t - to_snow) / 0.8))
        cold = smooth((t - to_snow) / 0.8)
        key(sun, f, scale=(max(sunny, 0.001),) * 3)
        key(sun, f, location=(2.3, 7.5, gz + 6.6 + 0.1 * math.sin(t * 2)))
        key(sun, f, rotation_euler=(0, 0.15 * math.sin(t * 1.5), 0))
        sun_face.animate(f, t, ctx.sing(t) if sunny > 0.5 else 0.0)
        for root in grey:
            key(root, f, scale=(max(wet, 0.001),) * 3)
        for d, fl, x, y, ph in fall:
            z = gz + 5.5 - ((t * 7 + ph) % 5.5)
            key(d, f, location=(x, y, z))
            key(d, f, scale=(0.03 * wet + 0.0005, 0.03 * wet + 0.0005, 0.1 * wet + 0.0005))
            zs = gz + 5.5 - ((t * 1.1 + ph) % 5.5)
            key(fl, f, location=(x + 0.25 * math.sin(t * 1.3 + ph * 3), y, zs))
            key(fl, f, scale=(max(0.06 * cold, 0.0005),) * 3)
        key(brolly, f, scale=(max(wet, 0.001),) * 3)
        key(blanket, f, location=(0, 3, -29.5 - 0.3 + 0.42 * cold))
        sm = smooth((t - L[10] + 0.5) / 1.0)
        key(snowman, f, scale=(max(sm, 0.001),) * 3)
        for cap in caps:
            key(cap, f, scale=(max(cold, 0.001),) * 3)
        for w, (a, b) in zip(words, word_win):
            g = window(t, a, b, 0.3)
            key(w, f, scale=(max(g * (1 + 0.08 * math.sin(t * 5)), 0.001),) * 3)

    kids = V(0, 1.3, gz + 1.5)
    sky_sun = V(2.0, 7.5, gz + 5.4)
    return {
        "intro": [(24, (0.2, -5.6, gz + 2.2), (0, 3.0, gz + 2.2), (0.0, -4.8, gz + 2.0), (0, 3.0, gz + 2.0))],
        "ask": [
            (26, kids + V(0.6, -4.4, 0.3), kids + V(0, 0, 0.1), kids + V(0.2, -4.0, 0.2), kids + V(0, 0, 0.1)),
            (26, kids + V(-0.8, -4.4, 0.0), kids + V(0, 0, 0.2), kids + V(-0.3, -4.0, 0.1), kids + V(0, 0, 0.2)),
            (26, kids + V(0.2, -4.6, -0.2), kids + V(0, 0, 0.4), kids + V(0.4, -4.1, -0.1), kids + V(0, 0, 0.4)),
        ],
        "sun": [(24, kids + V(-0.2, -4.8, 0.0), sky_sun, kids + V(0.0, -5.2, 0.2), kids + V(0.3, 2.0, 1.2))],
        "rain": [(24, kids + V(0.3, -4.8, 0.4), kids + V(0, 0.8, 1.0), kids + V(0.1, -4.3, 0.3), kids + V(0, 0.5, 0.7))],
        "snow": [(24, kids + V(-0.4, -5.0, 0.3), kids + V(0.9, 0.8, 0.4), kids + V(0.1, -5.4, 0.5), kids + V(0.9, 0.8, 0.6))],
        "end": [(24, kids + V(0.2, -5.4, 0.5), kids + V(0.6, 1.0, 0.5), kids + V(0.2, -6.4, 0.9), kids + V(0.6, 2.0, 0.8))],
    }


def _wheel(name, loc, r, parent, tyre, hub):
    hubj = kit.empty(name, loc, parent=parent)
    kit.cylinder(f"{name}_t", (0, 0, 0), r, 0.22, tyre, parent=hubj, seg=24, rot=(0, math.radians(90), 0))
    kit.cylinder(f"{name}_h", (0.12 if loc[0] > 0 else -0.12, 0, 0), r * 0.45, 0.04, hub, parent=hubj, seg=16,
                 rot=(0, math.radians(90), 0))
    return hubj


def _car(name, loc, rot_z, M):
    """A little red toy car; it faces local -y, with eyes on the windscreen and a smile on the bumper."""
    root = kit.empty(name, loc, rot=(0, 0, rot_z))
    body = kit.empty(f"{name}_body", (0, 0, 0), parent=root)
    red = kit.mat("car_red", (0.92, 0.15, 0.15), 0.35, coat=0.8)
    glass = kit.mat("car_glass", (0.75, 0.9, 1.0), 0.1, coat=1.0)
    kit.box(f"{name}_low", (0, 0, 0.58), (1.15, 1.9, 0.6), red, parent=body, bevel=0.18)
    kit.box(f"{name}_cab", (0, 0.2, 1.12), (1.0, 1.05, 0.6), red, parent=body, bevel=0.22)
    kit.box(f"{name}_ws", (0, -0.33, 1.1), (0.8, 0.02, 0.42), glass, parent=body)
    for sx in (-1, 1):
        kit.box(f"{name}_win{sx}", (0.505 * sx, 0.2, 1.14), (0.02, 0.8, 0.38), glass, parent=body)
        kit.sphere(f"{name}_lamp{sx}", (0.38 * sx, -0.96, 0.66), (0.12, 0.04, 0.1),
                   kit.mat("car_lamp", (1, 0.95, 0.6), 0.2, emit=(1, 0.9, 0.5), strength=1.5), parent=body, seg=16, rings=8)
    face = kit.Face(body, lambda x, z: -0.35 if z > 0.85 else -0.96, M, 0.2, 1.12, (0.11, 0.15), 0.45, 0.2,
                    cheek=(0.42, 0.62), cheek_size=0.08, smile=0.05, line=0.025, name=f"{name}_f")
    tyre, hub = kit.mat("tyre", (0.1, 0.1, 0.12), 0.7), kit.mat("hub", (0.95, 0.95, 0.95), 0.3, metal=0.5)
    wheels = [_wheel(f"{name}_w{sx}{sy}", (0.58 * sx, 0.62 * sy, 0.32), 0.32, root, tyre, hub) for sx in (-1, 1) for sy in (-1, 1)]
    return root, body, face, wheels


def _bus(name, loc, rot_z, M):
    """A big yellow bus, facing local -y."""
    root = kit.empty(name, loc, rot=(0, 0, rot_z))
    body = kit.empty(f"{name}_body", (0, 0, 0), parent=root)
    yel = kit.mat("bus_yel", (1.0, 0.75, 0.1), 0.35, coat=0.7)
    glass = kit.mat("bus_glass", (0.6, 0.8, 1.0), 0.1, coat=1.0)
    blk = kit.mat("bus_black", (0.12, 0.12, 0.15), 0.5)
    kit.box(f"{name}_main", (0, 0, 1.1), (1.35, 3.6, 1.6), yel, parent=body, bevel=0.2)
    kit.box(f"{name}_ws", (0, -1.81, 1.45), (1.05, 0.02, 0.6), glass, parent=body)
    kit.box(f"{name}_stripe", (0, 0, 0.72), (1.37, 3.5, 0.08), blk, parent=body)
    for sx in (-1, 1):
        for k in range(4):
            kit.box(f"{name}_win{sx}{k}", (0.68 * sx, -1.1 + 0.75 * k, 1.5), (0.02, 0.55, 0.45), glass, parent=body)
        kit.sphere(f"{name}_lamp{sx}", (0.45 * sx, -1.82, 0.62), (0.13, 0.04, 0.11),
                   kit.mat("car_lamp", (1, 0.95, 0.6), 0.2, emit=(1, 0.9, 0.5), strength=1.5), parent=body, seg=16, rings=8)
    face = kit.Face(body, lambda x, z: -1.83, M, 0.25, 1.5, (0.13, 0.18), 0.95, 0.24, cheek=(0.5, 1.1), cheek_size=0.09,
                    smile=0.05, line=0.03, name=f"{name}_f")
    tyre, hub = kit.mat("tyre", (0.1, 0.1, 0.12), 0.7), kit.mat("hub", (0.95, 0.95, 0.95), 0.3, metal=0.5)
    wheels = [_wheel(f"{name}_w{sx}{sy}", (0.66 * sx, 1.15 * sy, 0.36), 0.36, root, tyre, hub) for sx in (-1, 1) for sy in (-1, 1)]
    return root, body, face, wheels


def vehicles_song(ctx, M, variant=None):
    """A little red car, then a big yellow bus, drive down a sunny road past two waving children."""
    kit.day_look(warm=True)
    land = Land(center=(0, 3, -29.5), radius=30, grass=(0.3, 0.62, 0.25))
    gz = land.z(0, 1.6)
    L = [ctx.line(i) for i in range(12)]
    S = ctx.spans
    kit.clouds(ctx, ((-5, 20, 9, 1.4), (5, 22, 10.5, 1.6)), color=(1, 1, 1), glow=(1, 0.95, 0.9), strength=0.2)
    p0, d = V(0, 2.2, 0), V(-0.5, -0.866, 0)  # the road comes down towards us, so the vehicles show their faces
    nrm = V(-d.y, d.x, 0)
    face_rot = math.atan2(d.x, -d.y)  # turns local -y onto the road direction
    kit.path("road", tuple(p0 - d * 14)[:2], tuple(p0 + d * 7)[:2], land, width=2.3, color=(0.42, 0.43, 0.47))
    dash = kit.mat("road_dash", (1, 1, 1), 0.5)
    for k in range(-12, 7):
        c = p0 + d * (k * 1.0 + 0.3)
        kit.box(f"dash{k}", (c.x, c.y, land.z(c.x, c.y) + 0.015), (0.08, 0.5, 0.02), dash, rot=(0, 0, face_rot))
    for i, (k, side, w, r) in enumerate(((-5.0, -1, (1.0, 0.9, 0.75), (0.85, 0.3, 0.3)), (-1.8, -1, (0.92, 0.95, 1.0), (0.3, 0.5, 0.85)),
                                         (-4.2, 1, (1.0, 0.95, 0.7), (0.4, 0.7, 0.35)))):
        c = p0 + d * k + nrm * 3.4 * side
        kit.house(f"town{i}", (c.x, c.y, land.z(c.x, c.y) - 0.1), wall=w, roof=r, size=1.3, rot_z=face_rot - math.pi / 2)
    for i, (k, side) in enumerate(((-3.2, -1), (0.4, -1), (-4.8, 1))):
        c = p0 + d * k + nrm * 2.3 * side
        kit.tree(f"rtree{i}", (c.x, c.y, land.z(c.x, c.y) - 0.1), size=0.9, rnd=ctx.rnd)
    kit.flowers(land, ctx, n=30, area_xy=(1.0, 4.0, -0.8, 2.0), avoid=((2.3, 2.6, 1.0),))
    girl = Child("vh_girl", (2.75, 2.85, land.z(2.75, 2.85)), ctx, M, outfit=(0.6, 0.4, 0.95), dots=(1, 1, 1), hair="pigtails",
                 dress=True, rot_z=math.radians(-30), blink_off=0.4)
    boy = Child("vh_boy", (1.95, 2.45, land.z(1.95, 2.45)), ctx, M, outfit=(0.2, 0.7, 0.5), dots=(1, 0.9, 0.3), hair="short",
                hair_col=(0.2, 0.12, 0.06), rot_z=math.radians(-25), blink_off=1.2)
    car, car_body, car_face, car_wheels = _car("vh_car", (0, 0, 0), face_rot, M)
    bus, bus_body, bus_face, bus_wheels = _bus("vh_bus", (0, 0, 0), face_rot, M)
    # where each one is along the road (in metres from p0) over time
    car_k = [(0.0, -11.0), (L[2] - 1.2, -11.0), (L[2] + 2.4, 0.4), (L[6] - 0.6, 0.4), (L[6] + 2.0, 2.6)]
    bus_k = [(0.0, -14.0), (L[6] - 0.6, -14.0), (L[6] + 2.8, -1.6)]

    def along(keys, t):
        if t <= keys[0][0]:
            return keys[0][1], 0.0
        for (ta, ka), (tb, kb) in zip(keys, keys[1:]):
            if ta <= t < tb:
                return ka + (kb - ka) * smooth((t - ta) / (tb - ta)), (1.0 if kb != ka else 0.0)
        return keys[-1][1], 0.0

    def notes_of(line):
        return [st for st, du in S if ctx.line(line) - 0.01 <= st < (ctx.line(line + 1) if line + 1 < 12 else ctx.dur)]

    honks = {"car": notes_of(4) + notes_of(5), "bus": notes_of(8) + notes_of(9)}
    beep_words = {"car": [S_t for i, S_t in enumerate(honks["car"])], "bus": honks["bus"]}
    ink = {"car": (0.95, 0.2, 0.2), "bus": (1.0, 0.6, 0.05)}
    labels = {
        "car": _letter("vh_lbl_car", "CAR", (0, 0, 0), 0.6, kit.mat("vh_lbl_car", ink["car"], 0.4, emit=ink["car"], strength=0.9)),
        "bus": _letter("vh_lbl_bus", "BUS", (0, 0, 0), 0.6, kit.mat("vh_lbl_bus", ink["bus"], 0.4, emit=ink["bus"], strength=0.9)),
        "beep": _letter("vh_lbl_beep", "BEEP!", (0, 0, 0), 0.5, kit.mat("vh_lbl_beep", (0.2, 0.5, 1.0), 0.4, emit=(0.2, 0.5, 1.0), strength=1.0)),
        "honk": _letter("vh_lbl_honk", "HONK!", (0, 0, 0), 0.5, kit.mat("vh_lbl_honk", (0.55, 0.3, 0.9), 0.4, emit=(0.55, 0.3, 0.9), strength=1.0)),
    }
    lbl_win = {"car": (L[2] + 1.0, L[4] - 0.2), "bus": (L[6] + 1.6, L[8] - 0.2), "beep": (L[4] - 0.1, L[6] - 0.3),
               "honk": (L[8] - 0.1, L[10] - 0.3)}
    for ch in (girl, boy):
        ch.wave_win = [(L[2] + 1.0, L[3] + 1.0, 1), (L[6] + 1.6, L[7] + 1.2, 1), (L[10] - 0.2, ctx.dur, 0), (L[10] - 0.2, ctx.dur, 1)]

    @ctx.on
    def _drive(f, t):
        for who, root, body, face, wheels, keys, r in (("car", car, car_body, car_face, car_wheels, car_k, 0.32),
                                                       ("bus", bus, bus_body, bus_face, bus_wheels, bus_k, 0.36)):
            k, moving = along(keys, t)
            pos = p0 + d * k
            key(root, f, location=V(pos.x, pos.y, land.z(pos.x, pos.y)))
            for w in wheels:
                key(w, f, rotation_euler=(-k / r, 0, 0))
            bump = max([window(t, st - 0.02, st + 0.25, 0.1) for st in honks[who]] + [0.0])
            sway = 0.03 * math.sin(t * 9) * moving
            key(body, f, location=(0, 0, 0.12 * bump + 0.04 * abs(math.sin(t * math.pi / ctx.beat))))
            key(body, f, scale=(1 + 0.05 * bump, 1 - 0.04 * bump, 1 + 0.06 * bump))
            key(body, f, rotation_euler=(sway, 0, 0))
            face.animate(f, t, bump * 1.0 + 0.3 * ctx.sing(t) * (1 - moving))
        cpos, bpos = p0 + d * along(car_k, t)[0], p0 + d * along(bus_k, t)[0]
        spots = {"car": cpos + V(0, 0, 2.2), "bus": bpos + V(0, 0, 3.0), "beep": cpos + V(0, 0, 2.2), "honk": bpos + V(0, 0, 3.0)}
        for nm, o in labels.items():
            a, b = lbl_win[nm]
            g = window(t, a, b, 0.3)
            if nm in ("beep", "honk"):
                src = honks["car" if nm == "beep" else "bus"]
                g *= 0.75 + 0.35 * max([window(t, st - 0.02, st + 0.3, 0.12) for st in src] + [0.0])
            sp = spots[nm]
            key(o, f, location=V(sp.x, sp.y - 0.4, land.z(sp.x, sp.y) + sp.z))
            key(o, f, scale=(max(g, 0.001),) * 3)

    kids = V(2.35, 2.65, gz + 1.0)
    cs = p0 + d * 0.4
    bs = p0 + d * -1.6
    cz, bz = land.z(cs.x, cs.y), land.z(bs.x, bs.y)
    return {
        "intro": [(24, (0.3, -5.6, gz + 2.6), (0.0, 2.6, gz + 1.2), (0.5, -5.0, gz + 2.4), (0.2, 2.2, gz + 1.2))],
        "road": [
            (26, kids + V(-0.8, -3.9, 0.9), kids + V(0, 0, 0.3), kids + V(-0.5, -3.5, 0.8), kids + V(0, 0, 0.3)),
            (24, (0.4, -5.2, gz + 2.0), (0.4, 1.8, gz + 1.2), (0.2, -4.6, gz + 1.9), (0.2, 1.6, gz + 1.2)),
        ],
        "car": [(26, (cs.x + 0.6, cs.y - 4.6, cz + 1.7), (cs.x, cs.y, cz + 0.8), (cs.x + 0.3, cs.y - 4.1, cz + 1.5),
                 (cs.x, cs.y, cz + 0.8))],
        "car-sound": [(24, (cs.x + 1.3, cs.y - 5.2, cz + 1.6), (cs.x + 1.2, cs.y + 0.4, cz + 1.0), (cs.x + 1.1, cs.y - 4.8, cz + 1.5),
                       (cs.x + 1.2, cs.y + 0.4, cz + 1.0))],
        "bus": [(24, (bs.x + 0.2, bs.y - 6.6, bz + 2.4), (bs.x - 0.2, bs.y - 0.4, bz + 1.3), (bs.x, bs.y - 6.0, bz + 2.2), (bs.x - 0.2, bs.y - 0.4, bz + 1.3))],
        "bus-sound": [(24, (bs.x + 0.9, bs.y - 6.4, bz + 1.8), (bs.x + 0.2, bs.y - 1.0, bz + 1.2), (bs.x + 0.6, bs.y - 6.0, bz + 1.7),
                       (bs.x + 0.2, bs.y - 1.0, bz + 1.2))],
        "end": [(24, (0.3, -5.8, gz + 2.4), (0.2, 2.0, gz + 1.3), (0.3, -6.8, gz + 2.8), (0.2, 2.4, gz + 1.4))],
    }


def body_parts(ctx, M, variant=None):
    """Two children do each action as it is sung, and the body part's name pops up above them."""
    from ..rhymes import by_id, parse
    kit.day_look(warm=True)
    land = Land(center=(0, 3, -29.5), radius=30, grass=(0.3, 0.62, 0.25))
    gz = land.z(0, 1.3)
    kit.clouds(ctx, ((-5, 20, 9, 1.4), (5, 22, 10.5, 1.6)), color=(1, 1, 1), glow=(1, 0.95, 0.9), strength=0.2)
    kit.house("bp_home", (-3.2, 6.0, land.z(-3.2, 6.0) - 0.1), wall=(1.0, 0.92, 0.8), roof=(0.4, 0.6, 0.9), size=1.4,
              rot_z=math.radians(15))
    kit.tree("bp_tree1", (3.4, 5.4, land.z(3.4, 5.4) - 0.1), size=1.3, rnd=ctx.rnd)
    kit.tree("bp_tree2", (-5.4, 3.6, land.z(-5.4, 3.6) - 0.1), size=1.1, rnd=ctx.rnd)
    kit.fence("bp_fence", (-5, 4.2), (5, 4.4), 14, land)
    kit.flowers(land, ctx, n=40, area_xy=(-4, 4, -0.5, 3.8), avoid=((0, 1.3, 1.6),))
    for i, (x, c) in enumerate(((-1.2, (1, 0.4, 0.4)), (1.3, (0.4, 0.7, 1.0)))):  # a couple of play balls
        kit.sphere(f"bp_ball{i}", (x, 2.6, land.z(x, 2.6) + 0.22), 0.22, kit.mat(f"bp_ball{i}", c, 0.3, coat=0.7))
    girl = Child("bp_girl", (-0.62, 1.3, land.z(-0.62, 1.3)), ctx, M, outfit=(1.0, 0.55, 0.3), dots=(1, 1, 1), hair="pigtails",
                 dress=True, rot_z=math.radians(8), blink_off=0.4)
    boy = Child("bp_boy", (0.62, 1.3, land.z(0.62, 1.3)), ctx, M, outfit=(0.35, 0.5, 1.0), dots=(1, 0.85, 0.3), hair="short",
                hair_col=(0.22, 0.13, 0.07), rot_z=math.radians(-8), blink_off=1.1)
    # which action each sung word sets off
    acts = {"head": "head", "nose": "nose", "toes": "toes", "hands": "clap", "feet": "stamp", "knees": "knees", "arms": "wave",
            "air": "wave", "hoo": "hooray"}
    notes, _ = parse(by_id("body-parts-song"))
    segs = []
    for n, (st, du) in zip([n for n in notes if n["pitch"] != "R"], ctx.spans):
        w = n["text"].strip(",.!?-").lower()
        if w in acts and (not segs or segs[-1][1] != acts[w]):
            segs.append((st - 0.12, acts[w]))
    words = {"head": "HEAD", "nose": "NOSE", "toes": "TOES", "clap": "HANDS", "stamp": "FEET", "knees": "KNEES", "wave": "ARMS",
             "hooray": "HOORAY!"}
    cols = {"head": (1, 0.45, 0.3), "nose": (1, 0.35, 0.55), "toes": (0.5, 0.4, 1.0), "clap": (1, 0.65, 0.1), "stamp": (0.3, 0.7, 0.4),
            "knees": (0.2, 0.6, 1.0), "wave": (0.9, 0.35, 0.9), "hooray": (1, 0.75, 0.1)}
    labels = {k: _letter(f"bp_lbl_{k}", w, (0, 0.9, gz + 2.95), 0.62, kit.mat(f"bp_lbl_{k}", cols[k], 0.4, emit=cols[k], strength=0.45))
              for k, w in words.items()}
    fade = 0.22

    def pose_at(t):
        """(current action, its start, previous action) at time t."""
        cur, start, prev = None, -10.0, None
        for st, a in segs:
            if st <= t:
                prev, cur, start = cur, a, st
        if cur and t > ctx.dur - 1.2:
            cur = cur if cur == "hooray" else None
        return cur, start, prev

    def arms_for(a, t, sx):
        beat = ctx.beat
        if a == "head":
            return -0.35, -sx * 2.6
        if a == "nose":
            return (-1.75, 0.6) if sx > 0 else (-0.3, 0.31)
        if a == "toes":
            return -0.95, -sx * 0.08
        if a == "clap":
            return -1.45, -sx * (0.03 + 0.32 * (0.5 + 0.5 * math.cos(2 * math.pi * t / beat)))
        if a == "knees":
            return -0.65, -sx * 0.05
        if a == "wave":
            return -0.2, -sx * (2.25 + 0.35 * math.sin(2 * math.pi * t / (2 * beat)))
        if a == "hooray":
            return -0.2, -sx * 2.7
        return -0.3 + 0.35 * math.sin(math.pi * t / beat) * sx * (1 if a == "stamp" else 0), -sx * 0.31

    lean_of = {"toes": 0.7, "knees": 0.4}

    def mover(ch, phase):
        def _f(f, t):
            cur, start, prev = pose_at(t)
            w = smooth((t - start) / fade)
            for i, sh in enumerate(ch.arms):
                sx = -1 if i == 0 else 1
                a1 = arms_for(cur, t + phase, sx)
                a0 = arms_for(prev, t + phase, sx)
                key(sh, f, rotation_euler=(a0[0] + (a1[0] - a0[0]) * w, a0[1] + (a1[1] - a0[1]) * w, 0))
            lean = lean_of.get(prev, 0.0) * (1 - w) + lean_of.get(cur, 0.0) * w
            stamping = 1.0 if cur == "stamp" else 0.0
            for hipj, sx in ch.legs:
                key(hipj, f, rotation_euler=(0.5 * math.sin(math.pi * t / ctx.beat) * sx * stamping * w, 0, 0))
            hop = 0.0
            if cur == "stamp":
                hop = 0.05 * abs(math.sin(math.pi * t / ctx.beat)) * w
            elif cur == "hooray":
                hop = 0.35 * abs(math.sin(math.pi * (t - start) / ctx.beat)) * w
            elif cur == "wave":
                hop = 0.08 * abs(math.sin(math.pi * t / ctx.beat)) * w
            key(ch.root, f, location=ch.base + V(0, 0, hop))
            key(ch.root, f, rotation_euler=(-lean, 0, ch.rot0))
            key(ch.neck, f, rotation_euler=(0.12 * lean + ch.look_up, 0, 0))
        return _f

    girl.extra, boy.extra = mover(girl, 0.0), mover(boy, 0.05)

    @ctx.on
    def _labels(f, t):
        cur, start, _ = pose_at(t)
        for k, o in labels.items():
            g = window(t, start, start + 10, 0.25) if k == cur else 0.0
            nxt = [st for st, a in segs if st > start]
            if k == cur and nxt:
                g *= 1 - smooth((t - (nxt[0] - 0.2)) / 0.2)
            pop = 1 + 0.15 * max(0.0, 1 - (t - start) / 0.3) if k == cur else 1
            key(o, f, scale=(max(g * pop, 0.001),) * 3)

    kids = V(0, 1.3, gz + 1.0)
    return {
        "intro": [(24, (0.3, -5.4, gz + 2.2), (0, 3.0, gz + 1.6), (0.1, -4.6, gz + 2.0), (0, 2.6, gz + 1.4))],
        "touch": [
            (26, kids + V(0.3, -4.4, 0.6), kids + V(0, 0, 0.6), kids + V(0.1, -4.0, 0.5), kids + V(0, 0, 0.6)),
            (26, kids + V(-0.5, -4.3, 0.5), kids + V(0, 0, 0.6), kids + V(-0.2, -3.9, 0.5), kids + V(0, 0, 0.6)),
        ],
        "nose": [(28, kids + V(0.6, -3.9, 0.7), kids + V(0, 0, 0.9), kids + V(0.4, -3.6, 0.7), kids + V(0, 0, 0.9))],
        "toes": [(24, kids + V(0.2, -4.4, 0.9), kids + V(0, 0, 0.2), kids + V(0.0, -4.2, 1.0), kids + V(0, 0, 0.2))],
        "clap": [
            (26, kids + V(-0.3, -4.3, 0.5), kids + V(0, 0, 0.5), kids + V(0.1, -4.0, 0.5), kids + V(0, 0, 0.5)),
            (26, kids + V(0.5, -4.3, 0.6), kids + V(0, 0, 0.5), kids + V(0.2, -3.9, 0.5), kids + V(0, 0, 0.5)),
        ],
        "stamp": [(24, kids + V(0.3, -4.2, 0.2), kids + V(0, 0, 0.2), kids + V(-0.1, -4.0, 0.2), kids + V(0, 0, 0.2))],
        "knees": [(24, kids + V(-0.2, -4.3, 0.8), kids + V(0, 0, 0.3), kids + V(0.1, -4.1, 0.8), kids + V(0, 0, 0.3))],
        "wave": [
            (24, kids + V(0.2, -4.8, 0.6), kids + V(0, 0, 0.9), kids + V(0.0, -4.4, 0.6), kids + V(0, 0, 0.9)),
            (24, kids + V(-0.4, -4.8, 0.4), kids + V(0, 0, 0.9), kids + V(-0.1, -4.4, 0.5), kids + V(0, 0, 0.9)),
        ],
        "air": [(24, kids + V(0.5, -4.6, 0.0), kids + V(0, 0, 1.2), kids + V(0.2, -4.2, 0.0), kids + V(0, 0, 1.2))],
        "hooray": [(24, kids + V(0.0, -4.6, 0.6), kids + V(0, 0, 0.8), kids + V(0.0, -5.6, 1.0), kids + V(0, 0.4, 0.9))],
        "end": [(24, kids + V(0.0, -5.4, 0.9), kids + V(0, 0.6, 0.8), kids + V(0.0, -6.4, 1.3), kids + V(0, 1.2, 1.0))],
    }


def days_train(ctx, M, variant=None):
    """A toy train with a carriage for each day; each carriage bounces as its day is sung."""
    from ..rhymes import by_id, parse
    kit.day_look(warm=True)
    land = Land(center=(0, 3, -79.5), radius=80, grass=(0.3, 0.62, 0.25))
    ty = 2.0
    kit.clouds(ctx, ((-6, 22, 9, 1.5), (0, 24, 10.5, 1.6), (6, 22, 9.5, 1.4)), color=(1, 1, 1), glow=(1, 0.95, 0.9), strength=0.2)
    for i, (x, w, r) in enumerate(((-5.0, (1.0, 0.9, 0.75), (0.85, 0.3, 0.3)), (1.5, (0.92, 0.95, 1.0), (0.3, 0.5, 0.85)),
                                   (7.5, (1.0, 0.95, 0.7), (0.4, 0.7, 0.35)))):
        kit.house(f"dt_home{i}", (x, 6.8, land.z(x, 6.8) - 0.1), wall=w, roof=r, size=1.3)
    for i, x in enumerate((-8.5, -1.8, 4.5, 10.5)):
        kit.tree(f"dt_tree{i}", (x, 5.2, land.z(x, 5.2) - 0.1), size=1.1, rnd=ctx.rnd)
    kit.flowers(land, ctx, n=50, area_xy=(-9, 10, -0.6, 0.9))
    rail = kit.mat("dt_rail", (0.55, 0.55, 0.6), 0.3, metal=0.7)
    wood = kit.mat("dt_sleeper", (0.5, 0.32, 0.18), 0.8)
    for sy in (-0.42, 0.42):
        kit.box(f"dt_rail{sy}", (0.5, ty + sy, land.z(0.5, ty) + 0.06), (22, 0.08, 0.08), rail)
    for k in range(-21, 23):
        x = k * 0.5
        kit.box(f"dt_sl{k}", (x, ty, land.z(x, ty) + 0.02), (0.18, 1.2, 0.05), wood)
    tyre, hub = kit.mat("dt_wheel", (0.15, 0.15, 0.18), 0.5), kit.mat("dt_hub", (0.95, 0.85, 0.2), 0.3, metal=0.4)
    wheels = []

    def wheel(name, loc, r, parent):
        j = kit.empty(name, loc, parent=parent)
        kit.cylinder(f"{name}_t", (0, 0, 0), r, 0.12, tyre, parent=j, seg=20, rot=(math.radians(90), 0, 0))
        kit.cylinder(f"{name}_h", (0, -0.07 if loc[1] < 0 else 0.07, 0), r * 0.5, 0.03, hub, parent=j, seg=12,
                     rot=(math.radians(90), 0, 0))
        wheels.append((j, r))

    # the engine, facing -x, with a face on its smokebox
    ex = -6.7
    eng = kit.empty("dt_engine", (ex, ty, land.z(ex, ty) + 0.12))
    ebody = kit.empty("dt_ebody", (0, 0, 0), parent=eng)
    red, blk = kit.mat("dt_red", (0.9, 0.15, 0.15), 0.35, coat=0.8), kit.mat("dt_black", (0.15, 0.15, 0.18), 0.4)
    kit.box("dt_base", (0, 0, 0.42), (2.5, 1.0, 0.22), blk, parent=ebody, bevel=0.04)
    kit.cylinder("dt_boiler", (-0.35, 0, 0.95), 0.45, 1.6, kit.mat("dt_green", (0.15, 0.6, 0.35), 0.35, coat=0.7), parent=ebody,
                 seg=32, rot=(0, math.radians(90), 0))
    kit.cylinder("dt_chimney", (-0.75, 0, 1.55), 0.15, 0.55, blk, parent=ebody, seg=16, r2=0.22)
    kit.box("dt_cab", (0.8, 0, 1.12), (0.9, 1.0, 1.1), red, parent=ebody, bevel=0.05)
    kit.box("dt_roof", (0.8, 0, 1.72), (1.1, 1.15, 0.1), blk, parent=ebody, bevel=0.03)
    kit.box("dt_win", (0.8, -0.505, 1.35), (0.5, 0.02, 0.4), kit.mat("dt_glass", (0.7, 0.88, 1.0), 0.1, coat=1.0), parent=ebody)
    snout = kit.empty("dt_snout", (-1.18, 0, 0.95), parent=ebody, rot=(0, 0, math.radians(-90)))
    sb = kit.sphere("dt_smokebox", (0, 0, 0), (0.46, 0.18, 0.46), kit.mat("dt_face", (0.85, 0.85, 0.88), 0.3, metal=0.3),
                    parent=snout, seg=32, rings=16)
    eface = kit.Face(snout, lambda x, z: -0.18 * math.sqrt(max(0.0, 1 - (x / 0.46) ** 2 - (z / 0.46) ** 2)) - 0.005, M, 0.15, 0.1,
                     (0.07, 0.1), -0.13, 0.13, cheek=(0.28, -0.08), cheek_size=0.06, smile=0.04, line=0.02, name="dt_ef")
    for sx in (-0.75, 0.0, 0.75):
        for sy in (-0.5, 0.5):
            wheel(f"dt_ew{sx}{sy}", (sx, sy, 0.3), 0.3, eng)
    girl = Child("dt_girl", (0, 0, 0), ctx, M, outfit=(1.0, 0.75, 0.2), dots=(1, 1, 1), hair="buns", pose="sit", scale=0.55,
                 rot_z=math.radians(-35), blink_off=0.5)
    girl.root.parent = eng
    girl.base = V(-0.25, -0.05, 1.3)
    smoke_m = kit.mat("dt_smoke", (1, 1, 1), 0.9, emit=(0.95, 0.95, 1.0), strength=0.3)
    puffs = [kit.sphere(f"dt_puff{i}", (0, 0, 0), 0.25, smoke_m, seg=16, rings=8) for i in range(5)]
    # the carriages, Sunday to Saturday from left to right
    days = ["SUNDAY", "MONDAY", "TUESDAY", "WEDNESDAY", "THURSDAY", "FRIDAY", "SATURDAY"]
    cols = [(1.0, 0.35, 0.35), (1.0, 0.6, 0.2), (1.0, 0.85, 0.25), (0.4, 0.8, 0.4), (0.3, 0.65, 1.0), (0.55, 0.45, 0.95), (1.0, 0.5, 0.75)]
    cars, labels, xs = [], [], []
    ink = kit.mat("dt_ink", (1, 1, 1), 0.4, emit=(1, 1, 1), strength=0.6)
    for k, (dname, c) in enumerate(zip(days, cols)):
        x = -4.55 + 1.95 * k
        xs.append(x)
        root = kit.empty(f"dt_car{k}", (x, ty, land.z(x, ty) + 0.12))
        body = kit.empty(f"dt_carb{k}", (0, 0, 0), parent=root)
        cm = kit.mat(f"dt_car{k}", c, 0.35, coat=0.7)
        kit.box(f"dt_carbase{k}", (0, 0, 0.42), (1.75, 0.95, 0.2), blk, parent=body, bevel=0.04)
        kit.box(f"dt_carbox{k}", (0, 0, 0.82), (1.65, 0.95, 0.62), cm, parent=body, bevel=0.08)
        lab = _letter(f"dt_lab{k}", dname, (0, -0.49, 0.82), 0.24 if len(dname) < 9 else 0.2, ink, parent=body)
        kit.sphere(f"dt_cargo{k}", (0, 0, 1.3), 0.3, kit.mat(f"dt_cargo{k}", tuple(min(1, v * 0.8 + 0.2) for v in c[::-1]), 0.3,
                                                            coat=0.6), parent=body, seg=20, rings=10)
        kit.box(f"dt_link{k}", (-0.95, 0, 0.42), (0.3, 0.12, 0.08), blk, parent=body)
        for sx in (-0.55, 0.55):
            for sy in (-0.5, 0.5):
                wheel(f"dt_cw{k}{sx}{sy}", (sx, sy, 0.27), 0.26, root)
        cars.append((root, body))
        labels.append(lab)
    notes, _ = parse(by_id("days-of-the-week"))
    hits = {k: [] for k in range(7)}
    stems = ["sun", "mon", "tues", "wednes", "thurs", "fri", "sat"]
    for n, (st, du) in zip([n for n in notes if n["pitch"] != "R"], ctx.spans):
        w = n["text"].strip(",.!?-").lower()
        if w in stems:
            hits[stems.index(w)].append(st)
    L = [ctx.line(i) for i in range(8)]
    cheer = [(L[3] + 1.4, L[4] - 0.1), (L[7] + 1.4, ctx.dur)]
    girl.wave_win = [(L[0] - 0.3, L[1], 1), (L[4] - 0.3, L[5], 1)] + [(a, b, 0) for a, b in cheer] + [(a, b, 1) for a, b in cheer]

    @ctx.on
    def _train(f, t):
        roll = t * 1.2
        for j, r in wheels:
            key(j, f, rotation_euler=(0, roll / r, 0))
        key(ebody, f, location=(0, 0, 0.03 * abs(math.sin(t * math.pi / ctx.beat))))
        eface.animate(f, t, 0.5 * ctx.sing(t), 0.3)
        for i, p in enumerate(puffs):
            ph = ((t * 0.6) + i / 5) % 1
            key(p, f, location=(ex - 0.75 - 0.8 * ph, ty + 0.1 * math.sin(i * 2.3), land.z(ex, ty) + 1.95 + 1.6 * ph))
            key(p, f, scale=(max(0.25 * (0.5 + 1.5 * ph) * (1 - ph) * 1.6, 0.001),) * 3)
        for k, (root, body) in enumerate(cars):
            b = max([window(t, st - 0.05, st + 0.45, 0.15) for st in hits[k]] + [0.0])
            key(body, f, location=(0, 0, 0.35 * b + 0.02 * abs(math.sin(t * math.pi / ctx.beat + k))))
            key(body, f, rotation_euler=(0, 0.08 * b * math.sin(t * 12), 0))
            key(labels[k], f, scale=(1 + 0.35 * b,) * 3)

    gz = land.z(0, ty)

    def at(x, dx=0.0, dist=4.6, up=1.2, tz=0.7):
        return (x + dx, ty - dist, gz + up), (x, ty, gz + tz)

    def glide(x0, x1, dist=4.6, lens=26):
        e0, t0 = at(x0, dist=dist)
        e1, t1 = at(x1, dist=dist)
        return (lens, e0, t0, e1, t1)

    eng_eye = (ex - 3.4, ty - 3.4, gz + 1.5)
    return {
        "intro": [(24, (ex - 2.6, ty - 5.4, gz + 2.0), (ex + 1.2, ty, gz + 0.9), eng_eye, (ex + 0.2, ty, gz + 0.9))],
        "week": [
            (26, eng_eye, (ex + 0.1, ty, gz + 1.0), (ex - 2.8, ty - 3.0, gz + 1.4), (ex - 0.1, ty, gz + 1.1)),
            (26, (ex - 3.6, ty - 2.6, gz + 1.4), (ex + 0.2, ty, gz + 1.0), (ex - 3.0, ty - 2.4, gz + 1.4), (ex, ty, gz + 1.1)),
        ],
        "sing": [(24, (ex + 2.0, ty - 6.0, gz + 2.0), (ex + 3.6, ty, gz + 0.8), (xs[0], ty - 6.4, gz + 2.0), (xs[1], ty, gz + 0.8))],
        "days": [glide(xs[0] - 0.4, xs[4] + 0.2), glide(xs[0] - 0.2, xs[4] + 0.4, dist=4.9, lens=28)],
        "hooray": [(26, (xs[5], ty - 4.6, gz + 1.2), (xs[5], ty, gz + 0.7), (xs[6] - 0.6, ty - 6.2, gz + 1.8), (xs[6] - 0.6, ty, gz + 0.8))],
        "end": [(24, (xs[6] - 1.0, ty - 6.2, gz + 1.8), (xs[6] - 1.0, ty, gz + 0.8), (xs[3], ty - 9.0, gz + 2.6), (xs[3], ty, gz + 0.9))],
    }


def fruits_song(ctx, M, variant=None):
    """A picnic: a smiling apple, then a banana, then grapes pop up and bounce; the children cheer yum yum yum."""
    kit.day_look(warm=True)
    land = Land(center=(0, 3, -29.5), radius=30, grass=(0.32, 0.64, 0.25))
    gz = land.z(0, 1.4)
    kit.clouds(ctx, ((-5, 20, 9, 1.4), (5, 22, 10.5, 1.6)), color=(1, 1, 1), glow=(1, 0.95, 0.9), strength=0.2)
    kit.tree("fr_tree", (-2.8, 4.6, land.z(-2.8, 4.6) - 0.1), size=1.6, rnd=ctx.rnd)
    kit.tree("fr_tree2", (4.2, 6.4, land.z(4.2, 6.4) - 0.1), size=1.2, rnd=ctx.rnd)
    kit.house("fr_home", (2.6, 7.4, land.z(2.6, 7.4) - 0.1), wall=(1.0, 0.92, 0.8), roof=(0.85, 0.35, 0.3), size=1.3,
              rot_z=math.radians(-15))
    kit.flowers(land, ctx, n=40, area_xy=(-4.5, 4.5, -0.6, 4.2), avoid=((0, 1.6, 2.0),))
    blanket = kit.box("fr_blanket", (0, 1.6, land.z(0, 1.6) + 0.01), (3.6, 2.4, 0.02),
                      kit.striped("fr_check", (1.0, 0.35, 0.35), (1, 1, 1), count=8.0))
    blanket.rotation_euler = (0, 0, math.radians(4))
    basket = kit.empty("fr_basket", (1.3, 2.4, land.z(1.3, 2.4) + 0.02))
    wick = kit.mat("fr_wicker", (0.8, 0.55, 0.3), 0.8)
    kit.box("fr_bask_b", (0, 0, 0.22), (0.7, 0.45, 0.42), wick, parent=basket, bevel=0.06)
    kit.torus("fr_bask_h", (0, 0, 0.45), 0.3, 0.035, wick, parent=basket, rot=(math.radians(90), 0, 0))
    girl = Child("fr_girl", (-0.75, 2.2, land.z(-0.75, 2.2) + 0.02), ctx, M, outfit=(0.95, 0.5, 0.7), dots=(1, 1, 1), hair="buns",
                 dress=True, pose="sit", rot_z=math.radians(12), blink_off=0.4)
    boy = Child("fr_boy", (0.45, 2.3, land.z(0.45, 2.3) + 0.02), ctx, M, outfit=(0.3, 0.7, 0.55), dots=(1, 0.9, 0.3), hair="short",
                hair_col=(0.2, 0.12, 0.06), pose="sit", rot_z=math.radians(-12), blink_off=1.3)
    L = [ctx.line(i) for i in range(12)]
    S = ctx.spans

    # the apple
    apple = kit.empty("fr_apple", (0, 0, 0))
    ab = kit.sphere("fr_apple_b", (0, 0, 0.5), (0.55, 0.52, 0.5), kit.mat("fr_apple", (0.9, 0.12, 0.12), 0.25, coat=0.9),
                    parent=apple, seg=40, rings=20)
    kit.cylinder("fr_apple_stem", (0, 0, 1.05), 0.03, 0.18, kit.mat("fr_stem", (0.4, 0.25, 0.1), 0.6), parent=apple, seg=8)
    kit.sphere("fr_apple_leaf", (0.12, 0, 1.08), (0.14, 0.04, 0.07), kit.mat("fr_leaf", (0.25, 0.65, 0.2), 0.5), parent=apple,
               seg=12, rings=6, rot=(0, math.radians(-25), 0))
    af = kit.Face(ab, kit.sphere_front(1.0), M, 0.3, 0.12, (0.13, 0.18), -0.28, 0.26, cheek=(0.5, -0.12), cheek_size=0.13,
                  smile=0.08, line=0.035, name="fr_apple_f")
    # the banana: a curved row of spheres, face on the middle one
    banana = kit.empty("fr_banana", (0, 0, 0))
    yel = kit.mat("fr_banana", (1.0, 0.85, 0.2), 0.4, coat=0.4)
    mid = None
    for i in range(11):
        u = (i - 5) / 5
        r = 0.24 * (1 - 0.55 * u * u) + (0.06 if i == 5 else 0.0)
        sp = kit.sphere(f"fr_ban{i}", (0.75 * u, 0, 0.5 + 0.38 * u * u), r, yel, parent=banana, seg=20, rings=10)
        if i == 5:
            mid = sp
    for sx in (-1, 1):
        kit.sphere(f"fr_ban_tip{sx}", (0.76 * sx, 0, 0.9), 0.05, kit.mat("fr_tip", (0.35, 0.25, 0.1), 0.6), parent=banana, seg=8,
                   rings=4)
    bf = kit.Face(mid, kit.sphere_front(1.0), M, 0.33, 0.12, (0.17, 0.24), -0.34, 0.3, cheek=(0.62, -0.15), cheek_size=0.16,
                  smile=0.1, line=0.05, name="fr_ban_f")
    # the grapes: a bunch of purple balls, face on the biggest
    grapes = kit.empty("fr_grapes", (0, 0, 0))
    pur = kit.mat("fr_grape", (0.5, 0.2, 0.65), 0.25, coat=0.9)
    big = None
    rows = [(3, 0.95), (4, 0.7), (3, 0.45), (2, 0.22)]
    for ri, (n, z) in enumerate(rows):
        for j in range(n):
            x = (j - (n - 1) / 2) * 0.27
            g = kit.sphere(f"fr_gr{ri}{j}", (x, -0.02 * (ri % 2), z + 0.1), 0.16, pur, parent=grapes, seg=16, rings=8)
    big = kit.sphere("fr_gr_face", (0, -0.16, 0.66), 0.27, pur, parent=grapes, seg=24, rings=12)
    kit.cylinder("fr_gr_stem", (0, 0, 1.2), 0.03, 0.2, kit.mat("fr_stem", (0.4, 0.25, 0.1), 0.6), parent=grapes, seg=8)
    kit.sphere("fr_gr_leaf", (0.15, 0, 1.25), (0.16, 0.04, 0.09), kit.mat("fr_leaf", (0.25, 0.65, 0.2), 0.5), parent=grapes,
               seg=12, rings=6)
    gf = kit.Face(big, kit.sphere_front(1.0), M, 0.33, 0.12, (0.17, 0.24), -0.34, 0.3, cheek=(0.62, -0.15), cheek_size=0.16,
                  smile=0.1, line=0.05, name="fr_gr_f")

    fruits = [(apple, af, 0, (-1.45, 1.1)), (banana, bf, 4, (1.5, 1.1)), (grapes, gf, 8, (0.0, 0.95))]
    centre = V(0.0, 0.95, 0)
    words = [("APPLE", (0.95, 0.2, 0.2)), ("BANANA", (1.0, 0.75, 0.1)), ("GRAPES", (0.55, 0.25, 0.75))]
    labels = [_letter(f"fr_lbl{k}", w, (0, 0.6, gz + 2.35), 0.5, kit.mat(f"fr_lbl{k}", c, 0.4, emit=c, strength=0.6))
              for k, (w, c) in enumerate(words)]
    yums = []
    for k in (3, 7, 11):
        yums += [st for st, du in S if ctx.line(k) + 0.9 <= st < (ctx.line(k + 1) if k + 1 < 12 else ctx.dur)]
    for ch in (girl, boy):
        ch.wave_win = [(L[k] - 0.1, L[k] + 3.6, 0) for k in (3, 7, 11)] + [(L[k] - 0.1, L[k] + 3.6, 1) for k in (3, 7, 11)]

    @ctx.on
    def _fruit(f, t):
        for k, (root, face, li, side) in enumerate(fruits):
            t_in = L[li] - 0.5
            t_side = L[li + 4] - 0.6 if li + 4 < 12 else 1e9
            pop = smooth((t - t_in) / 0.5)
            go = smooth((t - t_side) / 0.8)
            pos = centre.lerp(V(side[0], side[1], 0), go)
            bounce = 0.12 * abs(math.sin(math.pi * t / ctx.beat + k))
            chomp = max([window(t, st - 0.02, st + 0.25, 0.1) for st in yums] + [0.0])
            key(root, f, location=V(pos.x, pos.y, land.z(pos.x, pos.y) + 0.02 + bounce * pop))
            sq = 1 + 0.12 * chomp
            sc = max(pop * (1.25 - 0.35 * go), 0.001)
            key(root, f, scale=(sc * sq, sc * sq, sc / sq))
            key(root, f, rotation_euler=(0, 0.12 * math.sin(t * 2.2 + k), math.radians(10 * math.sin(t * 1.3 + k))))
            singing = 1.0 if (L[li] <= t < (L[li + 4] if li + 4 < 12 else ctx.dur)) else 0.3
            face.animate(f, t, ctx.sing(t) * singing, 0.3 + k)
            lab = labels[k]
            g = window(t, L[li] - 0.2, (L[li + 3] if li + 3 < 12 else ctx.dur) - 0.2, 0.3)
            key(lab, f, scale=(max(g * (1 + 0.06 * math.sin(t * 5)), 0.001),) * 3)

    c0 = V(0, 0.95, gz + 0.8)
    kids = V(-0.15, 2.25, gz + 0.8)
    return {
        "intro": [(24, (0.3, -4.8, gz + 2.4), (0, 2.6, gz + 0.9), (0.1, -4.2, gz + 2.2), (0, 2.2, gz + 0.8))],
        "apple": [
            (26, c0 + V(0.4, -3.8, 0.9), c0 + V(0, 0.8, 0.3), c0 + V(0.2, -3.4, 0.8), c0 + V(0, 0.8, 0.3)),
            (26, c0 + V(-0.6, -3.6, 0.8), c0 + V(0, 0.8, 0.3), c0 + V(-0.3, -3.3, 0.7), c0 + V(0, 0.8, 0.3)),
        ],
        "apple-close": [(30, c0 + V(0.3, -2.8, 0.4), c0, c0 + V(0.1, -2.5, 0.35), c0)],
        "banana": [
            (26, c0 + V(-0.4, -3.8, 0.9), c0 + V(0, 0.8, 0.3), c0 + V(-0.2, -3.4, 0.8), c0 + V(0, 0.8, 0.3)),
            (26, c0 + V(0.6, -3.6, 0.8), c0 + V(0, 0.8, 0.3), c0 + V(0.3, -3.3, 0.7), c0 + V(0, 0.8, 0.3)),
        ],
        "banana-close": [(30, c0 + V(-0.3, -2.8, 0.4), c0, c0 + V(-0.1, -2.5, 0.35), c0)],
        "grapes": [
            (26, c0 + V(0.3, -3.8, 0.9), c0 + V(0, 0.8, 0.3), c0 + V(0.1, -3.4, 0.8), c0 + V(0, 0.8, 0.3)),
            (26, c0 + V(-0.5, -3.6, 0.8), c0 + V(0, 0.8, 0.3), c0 + V(-0.2, -3.3, 0.7), c0 + V(0, 0.8, 0.3)),
        ],
        "grapes-close": [(30, c0 + V(0.2, -2.8, 0.45), c0, c0 + V(0.0, -2.5, 0.4), c0)],
        "yum": [
            (24, kids + V(0.3, -4.6, 1.0), kids + V(0.1, -0.4, 0.1), kids + V(0.1, -4.2, 0.9), kids + V(0.1, -0.4, 0.1)),
            (24, kids + V(-0.4, -4.6, 1.0), kids + V(0.1, -0.4, 0.1), kids + V(-0.2, -4.2, 0.9), kids + V(0.1, -0.4, 0.1)),
            (24, kids + V(0.2, -4.8, 1.2), kids + V(0.1, -0.5, 0.2), kids + V(0.1, -5.6, 1.5), kids + V(0.1, -0.2, 0.3)),
        ],
        "end": [(24, kids + V(0.1, -5.6, 1.5), kids + V(0.1, -0.2, 0.3), kids + V(0.1, -6.4, 1.8), kids + V(0.1, 0.3, 0.4))],
    }


def wash_hands(ctx, M, variant=None):
    """Two children at a bathroom sink: soap and bubbles, then running water, then a towel and high fives."""
    kit.day_look(warm=True)
    tile = kit.striped("wh_tile", (0.45, 0.72, 0.95), (0.75, 0.88, 1.0), 14.0, axis="X")
    kit.box("wh_floor", (0, 0.5, -0.05), (12, 9, 0.1), kit.striped("wh_floor", (0.9, 0.82, 0.7), (0.75, 0.62, 0.5), 18.0))
    kit.box("wh_wall", (0, 3.3, 3.5), (12, 0.3, 7.0), tile)
    kit.box("wh_wall_l", (-4.2, 0.8, 3.5), (0.3, 5.5, 7.0), kit.mat("wh_side", (0.6, 0.8, 0.95), 0.8))
    kit.box("wh_mirror_f", (0, 3.12, 2.75), (1.9, 0.06, 1.25), kit.mat("wh_mframe", (1.0, 0.85, 0.45), 0.4, coat=0.5), bevel=0.05)
    kit.box("wh_mirror", (0, 3.08, 2.75), (1.7, 0.04, 1.05), kit.mat("wh_glass", (0.62, 0.78, 0.92), 0.1, coat=1.0))
    kit.area("wh_room", (0.0, -2.8, 4.6), (math.radians(38), 0, 0), 380, 5, (1.0, 0.95, 0.88))
    kit.point("wh_fill", (2.4, 1.0, 2.6), 30, (1.0, 0.85, 0.7), size=0.5)
    white = kit.mat("wh_porcelain", (0.97, 0.97, 0.99), 0.25, coat=0.6)
    chrome = kit.mat("wh_chrome", (0.85, 0.87, 0.9), 0.15, metal=0.9)
    kit.box("wh_counter", (0, 1.2, 0.37), (2.9, 0.8, 0.74), kit.mat("wh_cab", (0.55, 0.78, 0.65), 0.5), bevel=0.05)
    kit.box("wh_top", (0, 1.2, 0.77), (3.0, 0.85, 0.08), white, bevel=0.03)
    kit.sphere("wh_basin", (0, 1.25, 0.8), (0.62, 0.32, 0.06), kit.mat("wh_bowl", (0.82, 0.9, 1.0), 0.2, coat=0.8), seg=32, rings=8)
    kit.cylinder("wh_tap", (0, 0.92, 0.98), 0.05, 0.36, chrome, seg=16)
    kit.cylinder("wh_spout", (0, 1.04, 1.15), 0.045, 0.28, chrome, seg=16, rot=(math.radians(90), 0, 0))
    kit.sphere("wh_knob", (0, 0.92, 1.2), 0.08, chrome, seg=16, rings=8)
    soap = kit.box("wh_soap", (0.95, 1.05, 0.86), (0.28, 0.16, 0.1), kit.mat("wh_soap", (1.0, 0.6, 0.75), 0.3), bevel=0.04)
    Animal("wh_duck", (-1.1, 1.1, 0.8), ctx, M, kind="duck", scale=0.32, rot_z=math.radians(25), blink_off=0.7, sings=False)
    rail_y = 2.6
    kit.cylinder("wh_rail", (-4.0, rail_y, 1.75), 0.03, 1.0, chrome, seg=12, rot=(math.radians(90), 0, 0))
    towel = kit.empty("wh_towel", (-3.95, rail_y, 1.45))
    kit.box("wh_towel_b", (0, 0, 0), (0.06, 0.75, 0.6), kit.mat("wh_towel", (1.0, 0.55, 0.7), 0.95, sheen=1.0), parent=towel,
            bevel=0.03)
    girl = Child("wh_girl", (-0.55, 1.95, 0.3), ctx, M, outfit=(0.95, 0.55, 0.3), dots=(1, 1, 1), hair="pigtails", dress=True,
                 rot_z=math.radians(6), blink_off=0.4)
    boy = Child("wh_boy", (0.55, 1.95, 0.3), ctx, M, outfit=(0.35, 0.55, 1.0), dots=(1, 0.9, 0.3), hair="short",
                hair_col=(0.2, 0.12, 0.06), rot_z=math.radians(-6), blink_off=1.2)
    for i, x in enumerate((-0.55, 0.55)):
        kit.box(f"wh_stool{i}", (x, 1.95, 0.15), (0.75, 0.6, 0.3), kit.mat("wh_stool", (1.0, 0.8, 0.3), 0.5), bevel=0.05)
    L = [ctx.line(i) for i in range(12)]
    bubble_m = kit.mat("wh_bubble", (0.9, 0.95, 1.0), 0.05, coat=1.0, emit=(0.75, 0.85, 1.0), strength=0.35)
    bubbles = []
    for i in range(30):
        b = kit.sphere(f"wh_bub{i}", (0, 0, 0), 0.08, bubble_m, seg=16, rings=8)
        b.visible_shadow = False
        bubbles.append((b, ctx.rnd.uniform(-1.0, 1.0), ctx.rnd.uniform(0, 1), ctx.rnd.uniform(0.05, 0.12)))
    water_m = kit.mat("wh_water", (0.5, 0.78, 1.0), 0.05, coat=1.0, emit=(0.4, 0.7, 1.0), strength=0.5)
    stream = kit.cylinder("wh_stream", (0, 1.18, 0.96), 0.035, 0.36, water_m, seg=12)
    drops = [kit.sphere(f"wh_drop{i}", (0, 0, 0), 0.04, water_m, seg=10, rings=6) for i in range(14)]
    words = [("WASH", (1.0, 0.45, 0.6), 0), ("RINSE", (0.25, 0.55, 1.0), 4), ("DRY", (1.0, 0.6, 0.15), 8)]
    labels = [(_letter(f"wh_lbl{k}", w, (0, 1.5, 3.05), 0.55, kit.mat(f"wh_lbl{k}", c, 0.4, emit=c, strength=0.5)), li)
              for k, (w, c, li) in enumerate(words)]

    def act(t):
        if t < L[0] - 0.2:
            return "idle"
        if t < L[2]:
            return "soap"
        if t < L[4] - 0.2:
            return "rub"
        if t < L[6]:
            return "rinse"
        if t < L[7]:
            return "splash"
        if t < L[8] - 0.2:
            return "rinse"
        if t < L[10]:
            return "dry"
        if t < L[11]:
            return "five"
        return "hooray"

    def arms(a, t, sx, inner):
        b = ctx.beat
        if a == "soap":
            return -1.2 + 0.08 * math.sin(t * 6), -sx * (0.06 + 0.05 * math.sin(t * 6))
        if a == "rub":
            return -1.2 + 0.1 * math.sin(t * 14 + sx), -sx * (0.04 + 0.06 * math.sin(t * 14))
        if a == "rinse":
            return -1.0 + 0.05 * math.sin(t * 4), -sx * 0.1
        if a == "splash":
            return -1.25 + 0.35 * math.sin(2 * math.pi * t / (b / 2) + sx), -sx * 0.15
        if a == "dry":
            return -1.15 + 0.12 * abs(math.sin(math.pi * t / (b / 2))), -sx * 0.05
        if a == "five":
            if inner:
                return -0.25, -sx * (2.2 + 0.25 * abs(math.sin(math.pi * t / b)))
            return -0.3, -sx * 0.3
        if a == "hooray":
            return -0.2, -sx * 2.7
        return -0.3, -sx * 0.31

    def mover(ch, inner_i, phase):
        last = {"a": "idle", "t": 0.0}

        def _f(f, t):
            a = act(t)
            if a != last["a"]:
                last["p"], last["a"], last["t"] = last["a"], a, t
            prev = last.get("p", "idle")
            w = smooth((t - last["t"]) / 0.25)
            for i, sh in enumerate(ch.arms):
                sx = -1 if i == 0 else 1
                a1 = arms(a, t + phase, sx, i == inner_i)
                a0 = arms(prev, t + phase, sx, i == inner_i)
                key(sh, f, rotation_euler=(a0[0] + (a1[0] - a0[0]) * w, a0[1] + (a1[1] - a0[1]) * w, 0))
            turn = (math.radians(28) * (1 if inner_i == 1 else -1)) if a == "five" else 0.0
            hop = 0.3 * abs(math.sin(math.pi * t / ctx.beat)) if a == "hooray" else 0.0
            key(ch.root, f, location=ch.base + V(0, 0, hop))
            key(ch.root, f, rotation_euler=(0, 0, ch.rot0 + turn * smooth((t - L[10] + 0.3) / 0.4)))
        return _f

    girl.extra, boy.extra = mover(girl, 1, 0.0), mover(boy, 0, 0.07)

    @ctx.on
    def _sink(f, t):
        foam = window(t, L[0] + 1.0, L[4] - 0.4, 0.5)
        for b, x, ph, r in bubbles:
            p = ((t * 0.35) + ph) % 1
            key(b, f, location=(x * 0.9 + 0.15 * math.sin(t * 1.5 + ph * 7), 1.35 - 0.3 * p, 1.05 + 2.2 * p))
            key(b, f, scale=(max(r * foam * math.sin(math.pi * p) * 1.6, 0.0005),) * 3)
        running = window(t, L[4] - 0.3, L[8] - 0.4, 0.2)
        key(stream, f, scale=(max(running, 0.001), max(running, 0.001), max(running, 0.001)))
        splash = window(t, L[6] - 0.1, L[7] + 0.4, 0.2)
        for i, d in enumerate(drops):
            p = ((t * 1.6) + i / len(drops)) % 1
            ang = i * 2.4
            key(d, f, location=(0.55 * p * math.cos(ang), 1.25 + 0.3 * p * math.sin(ang), 0.85 + 0.9 * p - 1.1 * p * p))
            key(d, f, scale=(max(0.08 * splash * (1 - p), 0.0005),) * 3)
        key(soap, f, location=(0.95, 1.05, 0.86 + 0.05 * window(t, L[0], L[2], 0.3) * abs(math.sin(t * 6))))
        hold = window(t, L[8] - 0.5, L[10] - 0.1, 0.4)
        pos = V(-3.95, rail_y, 1.45).lerp(V(0, 1.55, 1.25), hold)
        key(towel, f, location=pos + V(0.05 * math.sin(t * 8) * hold, 0, 0.04 * math.sin(t * 9) * hold))
        key(towel, f, rotation_euler=(0, 0, math.radians(90) * hold))
        for lab, li in labels:
            g = window(t, L[li] - 0.2, L[li + 2] - 0.2, 0.3)
            key(lab, f, scale=(max(g * (1 + 0.06 * math.sin(t * 5)), 0.001),) * 3)

    kids = V(0, 1.9, 1.5)
    return {
        "intro": [(24, (0.4, -3.6, 2.4), (0, 2.2, 1.5), (0.1, -3.0, 2.2), (0, 2.0, 1.5))],
        "wash": [
            (26, kids + V(0.3, -4.2, 0.6), kids + V(0, 0, 0.1), kids + V(0.1, -3.8, 0.5), kids + V(0, 0, 0.1)),
            (26, kids + V(-0.5, -4.1, 0.5), kids + V(0, 0, 0.1), kids + V(-0.2, -3.7, 0.5), kids + V(0, 0, 0.1)),
        ],
        "bubbles": [(26, kids + V(0.2, -3.8, 0.4), kids + V(0, -0.3, 0.3), kids + V(0.0, -4.4, 0.6), kids + V(0, -0.3, 0.5))],
        "rinse": [
            (28, kids + V(0.5, -3.6, 0.7), kids + V(0, -0.6, -0.2), kids + V(0.2, -3.3, 0.6), kids + V(0, -0.6, -0.2)),
            (26, kids + V(-0.4, -4.0, 0.5), kids + V(0, -0.2, 0.0), kids + V(-0.1, -3.7, 0.5), kids + V(0, -0.2, 0.0)),
        ],
        "splash": [(26, kids + V(0.0, -3.9, 0.8), kids + V(0, -0.5, -0.1), kids + V(0.2, -3.5, 0.7), kids + V(0, -0.5, -0.1))],
        "dry": [
            (26, kids + V(-0.6, -4.0, 0.5), kids + V(-0.3, 0, 0.1), kids + V(-0.2, -3.8, 0.5), kids + V(0, 0, 0.1)),
            (26, kids + V(0.4, -4.1, 0.5), kids + V(0, 0, 0.1), kids + V(0.1, -3.8, 0.5), kids + V(0, 0, 0.1)),
        ],
        "five": [(26, kids + V(0.0, -4.0, 0.6), kids + V(0, 0, 0.4), kids + V(0.0, -4.6, 0.8), kids + V(0, 0, 0.4))],
        "end": [(24, kids + V(0.0, -4.6, 0.8), kids + V(0, 0, 0.4), kids + V(0.0, -5.0, 1.0), kids + V(0, 0, 0.5))],
    }


def _fish(name, loc, M, body_col, fin_col, scale=1.0):
    """A round little fish facing local -y (towards us), tail behind."""
    root = kit.empty(name, loc)
    root.scale = (scale,) * 3
    bm = kit.mat(f"{name}_b", body_col, 0.3, coat=0.8)
    fm = kit.mat(f"{name}_f", fin_col, 0.4)
    body = kit.sphere(f"{name}_body", (0, 0, 0), (0.55, 0.6, 0.5), bm, parent=root, seg=32, rings=16)
    tail = kit.empty(f"{name}_tailj", (0, 0.55, 0), parent=root)
    kit.cylinder(f"{name}_tail", (0, 0.25, 0), 0.38, 0.12, fm, parent=tail, seg=3, r2=0.38, rot=(0, math.radians(90), 0))
    for sx in (-1, 1):
        kit.sphere(f"{name}_fin{sx}", (0.5 * sx, 0.05, -0.1), (0.06, 0.2, 0.14), fm, parent=root, seg=12, rings=6,
                   rot=(0, math.radians(-30 * sx), 0))
    kit.sphere(f"{name}_top", (0, 0.1, 0.48), (0.05, 0.26, 0.16), fm, parent=root, seg=12, rings=6)
    stripe = kit.mat(f"{name}_s", (1, 1, 1), 0.4)
    kit.torus(f"{name}_band", (0, 0.18, 0), 0.5, 0.05, stripe, parent=root, rot=(math.radians(90), 0, 0), scale=(1.05, 1.0, 0.95))
    face = kit.Face(body, kit.sphere_front(1.0), M, 0.32, 0.15, (0.15, 0.22), -0.32, 0.26, cheek=(0.58, -0.12), cheek_size=0.14,
                    smile=0.08, line=0.04, name=f"{name}_fc")
    return root, tail, face


def _crab(name, loc, M):
    root = kit.empty(name, loc)
    red = kit.mat(f"{name}_r", (0.92, 0.25, 0.2), 0.35, coat=0.6)
    body = kit.sphere(f"{name}_body", (0, 0, 0.45), (0.7, 0.5, 0.36), red, parent=root, seg=32, rings=16)
    eyes = []
    for sx in (-1, 1):
        st = kit.empty(f"{name}_stalk{sx}", (0.22 * sx, -0.25, 0.7), parent=root)
        kit.cylinder(f"{name}_st{sx}", (0, 0, 0.15), 0.04, 0.3, red, parent=st, seg=10)
        kit.sphere(f"{name}_eyeball{sx}", (0, -0.02, 0.33), 0.12, M["white"], parent=st, seg=16, rings=8)
        kit.sphere(f"{name}_pupil{sx}", (0, -0.12, 0.35), 0.06, M["eye"], parent=st, seg=12, rings=6)
        eyes.append(st)
        for k in range(3):
            kit.cylinder(f"{name}_leg{sx}{k}", (0.68 * sx, -0.15 + 0.2 * k, 0.25), 0.04, 0.5, red, parent=root, seg=8,
                         rot=(0, math.radians(55 * sx), 0))
    claws = []
    for sx in (-1, 1):
        arm = kit.empty(f"{name}_arm{sx}", (0.6 * sx, -0.3, 0.55), parent=root)
        kit.cylinder(f"{name}_armc{sx}", (0.15 * sx, -0.1, 0.12), 0.06, 0.4, red, parent=arm, seg=10,
                     rot=(math.radians(-30), math.radians(40 * sx), 0))
        top = kit.empty(f"{name}_ctop{sx}", (0.32 * sx, -0.25, 0.32), parent=arm)
        kit.sphere(f"{name}_cl1{sx}", (0, -0.12, 0.06), (0.16, 0.24, 0.09), red, parent=top, seg=16, rings=8)
        bot = kit.empty(f"{name}_cbot{sx}", (0.32 * sx, -0.25, 0.32), parent=arm)
        kit.sphere(f"{name}_cl2{sx}", (0, -0.12, -0.06), (0.14, 0.22, 0.08), red, parent=bot, seg=16, rings=8)
        claws.append((arm, top, bot, sx))
    smile = kit.Face(body, lambda x, z: -0.5 * math.sqrt(max(0.0, 1 - (x / 0.7) ** 2 - ((z) / 0.36) ** 2)) - 0.004, M, 0.0, 0.0,
                     (0.001, 0.001), -0.05, 0.2, cheek=(0.4, -0.02), cheek_size=0.08, smile=0.06, line=0.03, name=f"{name}_fc")
    return root, claws, smile


def _whale(name, loc, M):
    root = kit.empty(name, loc)
    blue = kit.mat(f"{name}_b", (0.25, 0.5, 0.9), 0.35, coat=0.6)
    belly = kit.mat(f"{name}_w", (0.85, 0.92, 1.0), 0.4)
    body = kit.sphere(f"{name}_body", (0, 0, 0), (1.2, 1.5, 1.0), blue, parent=root, seg=40, rings=20)
    kit.sphere(f"{name}_belly", (0, -0.25, -0.35), (0.95, 1.2, 0.7), belly, parent=root, seg=32, rings=16)
    tail = kit.empty(f"{name}_tailj", (0, 1.45, 0.1), parent=root)
    kit.cylinder(f"{name}_stock", (0, 0.3, 0.1), 0.3, 0.7, blue, parent=tail, seg=16, r2=0.15, rot=(math.radians(-70), 0, 0))
    for sx in (-1, 1):
        kit.sphere(f"{name}_fluke{sx}", (0.4 * sx, 0.6, 0.45), (0.5, 0.22, 0.08), blue, parent=tail, seg=16, rings=8,
                   rot=(0, math.radians(-20 * sx), 0))
        kit.sphere(f"{name}_flip{sx}", (1.1 * sx, -0.3, -0.4), (0.15, 0.4, 0.12), blue, parent=root, seg=16, rings=8,
                   rot=(0, math.radians(30 * sx), 0))
    face = kit.Face(body, kit.sphere_front(1.0), M, 0.35, 0.2, (0.1, 0.14), -0.2, 0.32, cheek=(0.55, -0.05), cheek_size=0.12,
                    smile=0.08, line=0.03, name=f"{name}_fc")
    return root, tail, face


def ocean_song(ctx, M, variant=None):
    """Under the sea: a fish, then a crab, then a whale; everyone dances on each hi-ho."""
    kit.bpy.context.scene.view_settings.exposure = -0.3
    kit.sky((0.0, 0.18, 0.45), (0.05, 0.4, 0.7), (0.2, 0.7, 0.85), (0.35, 0.6, 0.8), 0.9)
    kit.sun("sun", (math.radians(20), 0, math.radians(-20)), 3.2, (0.85, 0.95, 1.0))
    kit.area("fill", (4, -6, 5), (math.radians(60), 0, math.radians(35)), 220, 8, (0.7, 0.9, 1.0))
    land = Land(center=(0, 3, -29.5), radius=30, grass=(0.88, 0.7, 0.42), far=(0.75, 0.58, 0.36))
    gz = land.z(0, 1.6)
    L = [ctx.line(i) for i in range(12)]
    S = ctx.spans
    weeds = []
    wm = kit.mat("oc_weed", (0.2, 0.65, 0.35), 0.5)
    for i, (x, y, h) in enumerate(((-2.6, 3.2, 2.2), (-3.4, 4.6, 2.8), (2.8, 3.6, 2.4), (3.6, 5.2, 3.0), (-1.4, 5.6, 1.8),
                                   (1.6, 6.0, 2.0), (-4.4, 2.2, 1.6), (4.6, 2.6, 1.7))):
        root = kit.empty(f"oc_weed{i}", (x, y, land.z(x, y) - 0.05))
        segs = []
        for k in range(5):
            j = kit.empty(f"oc_wj{i}{k}", (0, 0, 0 if k == 0 else h / 5), parent=segs[-1] if segs else root)
            kit.sphere(f"oc_ws{i}{k}", (0, 0, h / 10), (0.12, 0.06, h / 9), wm, parent=j, seg=12, rings=6)
            segs.append(j)
        weeds.append((segs, i))
    corals = (((-1.8, 2.6), (1.0, 0.45, 0.6)), ((2.1, 2.3), (1.0, 0.6, 0.3)), ((-3.0, 1.2), (0.7, 0.45, 1.0)), ((3.0, 1.0), (1.0, 0.8, 0.3)))
    for i, ((x, y), c) in enumerate(corals):
        cm = kit.mat(f"oc_coral{i}", c, 0.4)
        for k in range(5):
            a = k * 1.3
            kit.sphere(f"oc_cor{i}{k}", (x + 0.25 * math.cos(a), y + 0.2 * math.sin(a), land.z(x, y) + 0.15 + 0.12 * k), 0.22 - 0.02 * k,
                       cm, seg=16, rings=8)
    for i, (x, y) in enumerate(((-1.0, 1.0), (1.4, 0.8), (0.3, 3.4))):
        kit.sphere(f"oc_shell{i}", (x, y, land.z(x, y) + 0.05), (0.14, 0.12, 0.07), kit.mat("oc_shell", (1.0, 0.85, 0.8), 0.4), seg=16, rings=8)
    bub_m = kit.mat("oc_bub", (0.85, 0.95, 1.0), 0.05, coat=1.0, emit=(0.7, 0.9, 1.0), strength=0.35)
    bubbles = []
    for i in range(36):
        b = kit.sphere(f"oc_bub{i}", (0, 0, 0), 0.07, bub_m, seg=12, rings=6)
        b.visible_shadow = False
        bubbles.append((b, ctx.rnd.uniform(-3.5, 3.5), ctx.rnd.uniform(0.5, 5.0), ctx.rnd.uniform(0, 1), ctx.rnd.uniform(0.04, 0.1)))
    fish, ftail, fface = _fish("oc_fish", (0, 1.4, gz + 1.4), M, (1.0, 0.42, 0.04), (1.0, 0.75, 0.15))
    small = [_fish(f"oc_mini{i}", (0, 0, 0), M, c, (1, 1, 1), scale=0.35) for i, c in
             enumerate(((0.3, 0.7, 1.0), (1.0, 0.85, 0.2), (0.9, 0.4, 0.8)))]
    crab, claws, cface = _crab("oc_crab", (0, 1.2, land.z(0, 1.2)), M)
    whale, wtail, wface = _whale("oc_whale", (0, 4.0, gz + 2.2), M)
    words = [("FISH", (1.0, 0.55, 0.1)), ("CRAB", (0.95, 0.25, 0.2)), ("WHALE", (0.3, 0.55, 1.0))]
    labels = [_letter(f"oc_lbl{k}", w, (0.9 if k == 2 else 0.0, 0.6, gz + 2.8), 0.5, kit.mat(f"oc_lbl{k}", c, 0.4, emit=c, strength=0.6))
              for k, (w, c) in enumerate(words)]
    verse = [(L[0] - 0.4, L[4] - 0.3), (L[4] - 0.4, L[8] - 0.3), (L[8] - 0.4, ctx.dur)]
    dances = [(L[2] - 0.1, L[3]), (L[6] - 0.1, L[7]), (L[10] - 0.1, L[11])]
    beats = {k: [st for st, du in S if verse[k][0] < st < verse[k][1] and du < 0.8 * ctx.beat + 0.3] for k in range(3)}

    @ctx.on
    def _sea(f, t):
        for segs, i in weeds:
            for k, j in enumerate(segs):
                key(j, f, rotation_euler=(0.12 * math.sin(t * 1.4 + i + k * 0.6), 0.1 * math.sin(t * 1.1 + i * 2 + k * 0.5), 0))
        for b, x, y, ph, r in bubbles:
            p = ((t * 0.25) + ph) % 1
            key(b, f, location=(x + 0.2 * math.sin(t * 2 + ph * 9), y, land.z(x, y) + 4.5 * p))
            key(b, f, scale=(max(r * math.sin(math.pi * p) * 1.4, 0.0005),) * 3)
        dance = max([window(t, a, b, 0.4) for a, b in dances])
        hit = lambda k: max([window(t, st - 0.02, st + 0.22, 0.08) for st in beats[k]] + [0.0])
        # the fish swims a figure of eight, its tail wagging
        fin = smooth((t - verse[0][0]) / 0.8)
        fx, fz = 0.9 * math.sin(t * 1.2), 0.3 * math.sin(t * 2.4)
        off = V(1.5, 0, 0) * smooth((t - verse[1][0]) / 1.0)
        off = off.lerp(V(-1.1, 0.6, 1.0), smooth((t - verse[2][0]) / 1.0))
        key(fish, f, location=V(fx * (1 - 0.6 * (t < verse[1][0])), 1.4 + 0.4 * math.sin(t * 0.6), gz + 1.35 + fz) + off)
        key(fish, f, rotation_euler=(0, 0.2 * math.sin(t * 1.2), 0.35 * math.cos(t * 1.2)))
        key(fish, f, scale=(max(fin * (0.85 if t > verse[1][0] else 1.0), 0.001),) * 3)
        key(ftail, f, rotation_euler=(0, 0, 0.5 * math.sin(t * (14 if hit(0) > 0.1 else 7))))
        fface.animate(f, t, ctx.sing(t) if verse[0][0] <= t < verse[1][0] else 0.3 * ctx.sing(t), 0.3)
        # the crab scuttles side to side, snapping
        cin = smooth((t - verse[1][0]) / 0.8)
        side = 0.7 * math.sin(math.pi * t / ctx.beat / 2)
        cx = (-1.4 if t >= verse[2][0] else 0.0) + side * 0.6
        key(crab, f, location=(cx, 1.0, land.z(cx, 1.0) + 0.05 * abs(math.sin(math.pi * t / ctx.beat))))
        key(crab, f, scale=(max(cin, 0.001),) * 3)
        snap = hit(1) if verse[1][0] <= t < verse[2][0] else dance * abs(math.sin(t * 8))
        for arm, top, bot, sx in claws:
            key(arm, f, rotation_euler=(-0.3 - 0.4 * dance, 0, 0.3 * sx * math.sin(t * 3)))
            key(top, f, rotation_euler=(-0.5 * snap, 0, 0))
            key(bot, f, rotation_euler=(0.4 * snap, 0, 0))
        cface.animate(f, t, ctx.sing(t) if verse[1][0] <= t < verse[2][0] else 0.3 * ctx.sing(t), 0.7)
        # the whale glides in and splashes its tail
        win = smooth((t - verse[2][0]) / 1.2)
        key(whale, f, location=(1.1 * (1 - win) * 3 + 0.9, 4.2 - 0.6 * win, gz + 2.3 + 0.25 * math.sin(t * 1.1)))
        key(whale, f, rotation_euler=(0.05 * math.sin(t), 0, -0.25 + 0.1 * math.sin(t * 0.8)))
        key(whale, f, scale=(max(win, 0.001),) * 3)
        key(wtail, f, rotation_euler=(0.35 * math.sin(t * 2.5) + 0.5 * hit(2), 0, 0))
        wface.animate(f, t, ctx.sing(t) if t >= verse[2][0] else 0.0, 1.3)
        for i, (r, tl, fc) in enumerate(small):
            ang = t * 0.8 + i * 2.1
            key(r, f, location=(2.6 * math.cos(ang), 3.0 + 1.2 * math.sin(ang), gz + 2.0 + 0.4 * math.sin(t * 1.5 + i)))
            key(r, f, rotation_euler=(0, 0, ang + math.pi))
            key(tl, f, rotation_euler=(0, 0, 0.5 * math.sin(t * 9 + i)))
            fc.animate(f, t, 0.0, i)
        for k, lab in enumerate(labels):
            g = window(t, L[4 * k] - 0.2, L[4 * k + 2] - 0.2, 0.3)
            key(lab, f, scale=(max(g * (1 + 0.06 * math.sin(t * 5)), 0.001),) * 3)

    fp = V(0, 1.4, gz + 1.4)
    cp = V(0, 1.0, land.z(0, 1.0) + 0.5)
    wp = V(0.9, 3.6, gz + 2.3)
    allp = V(0, 2.0, gz + 1.4)
    return {
        "intro": [(24, (0.3, -4.8, gz + 2.2), (0, 3.0, gz + 1.8), (0.1, -4.2, gz + 2.0), (0, 2.6, gz + 1.6))],
        "fish": [
            (26, fp + V(0.4, -3.8, 0.3), fp + V(0, 0, 0.2), fp + V(0.1, -3.3, 0.2), fp + V(0, 0, 0.2)),
            (26, fp + V(-0.6, -3.6, 0.0), fp + V(0, 0, 0.3), fp + V(-0.3, -3.2, 0.1), fp + V(0, 0, 0.3)),
        ],
        "crab": [
            (26, cp + V(0.3, -3.2, 0.9), cp + V(0, 0, 0.3), cp + V(0.1, -2.8, 0.7), cp + V(0, 0, 0.3)),
            (26, cp + V(-0.5, -3.0, 0.6), cp + V(0, 0, 0.3), cp + V(-0.2, -2.7, 0.5), cp + V(0, 0, 0.3)),
        ],
        "whale": [
            (24, wp + V(-0.3, -5.6, 0.0), wp + V(0, 0, 0.0), wp + V(-0.1, -5.0, 0.0), wp + V(0, 0, 0.0)),
            (24, wp + V(-0.8, -5.4, 0.4), wp + V(-0.4, 0, -0.2), wp + V(-0.5, -5.0, 0.3), wp + V(-0.4, 0, -0.2)),
        ],
        "sea": [
            (24, allp + V(0.0, -5.0, 0.6), allp + V(0, 0, 0.2), allp + V(0.4, -4.6, 0.6), allp + V(0, 0, 0.2)),
            (24, allp + V(-0.6, -5.2, 0.4), allp + V(0, 0, 0.3), allp + V(-0.2, -4.8, 0.4), allp + V(0, 0, 0.3)),
            (24, allp + V(0.5, -5.6, 0.8), allp + V(0, 0.4, 0.4), allp + V(0.2, -5.2, 0.7), allp + V(0, 0.4, 0.4)),
        ],
        "end": [(24, allp + V(0.0, -5.8, 0.8), allp + V(0, 0.6, 0.5), allp + V(0.0, -6.8, 1.2), allp + V(0, 1.0, 0.6))],
    }


def brush_teeth(ctx, M, variant=None):
    """A big smiling tooth gets brushed by a toothbrush friend while a little boy brushes his own teeth."""
    kit.day_look(warm=True)
    tile = kit.striped("bt_tile", (1.0, 0.7, 0.78), (1.0, 0.86, 0.9), 14.0, axis="X")
    kit.box("bt_floor", (0, 0.5, -0.05), (12, 9, 0.1), kit.striped("bt_floor", (0.95, 0.9, 0.82), (0.82, 0.72, 0.62), 18.0))
    kit.box("bt_wall", (0, 3.3, 3.5), (12, 0.3, 7.0), tile)
    kit.area("bt_room", (0.0, -2.8, 4.6), (math.radians(38), 0, 0), 300, 5, (1.0, 0.95, 0.9))
    kit.point("bt_fill", (-2.4, 1.0, 2.6), 30, (1.0, 0.85, 0.75), size=0.5)
    # a sun and a moon on the wall for morning and evening
    sunm = kit.mat("bt_sun", (1.0, 0.8, 0.2), 0.4, emit=(1.0, 0.75, 0.2), strength=0.6)
    moonm = kit.mat("bt_moon", (0.75, 0.8, 1.0), 0.4, emit=(0.6, 0.7, 1.0), strength=0.6)
    sun_o = kit.sphere("bt_wsun", (-2.2, 3.12, 3.4), (0.42, 0.05, 0.42), sunm, seg=24, rings=12)
    moon_o = kit.sphere("bt_wmoon", (2.2, 3.12, 3.4), (0.38, 0.05, 0.38), moonm, seg=24, rings=12)
    shelf = kit.mat("bt_shelf", (0.95, 0.95, 0.98), 0.3, coat=0.5)
    kit.box("bt_shelf", (0, 2.95, 1.15), (5.0, 0.6, 0.1), shelf, bevel=0.02)
    kit.cylinder("bt_cup", (-1.6, 2.95, 1.42), 0.18, 0.45, kit.mat("bt_cup", (0.4, 0.75, 1.0), 0.3, coat=0.6), seg=24)
    tube = kit.empty("bt_tube", (1.6, 2.9, 1.3))
    kit.cylinder("bt_tube_b", (0, 0, 0), 0.14, 0.6, kit.striped("bt_tube", (1, 1, 1), (0.2, 0.6, 1.0), 4.0, axis="Z"), parent=tube,
                 seg=20, rot=(0, math.radians(90), 0), r2=0.1)
    kit.cylinder("bt_cap", (-0.35, 0, 0), 0.07, 0.1, kit.mat("bt_capm", (1.0, 0.3, 0.3), 0.4), parent=tube, seg=12,
                 rot=(0, math.radians(90), 0))
    # the tooth: a crown with two bumps and two roots, face on the crown
    tooth = kit.empty("bt_tooth", (0.55, 1.6, 0))
    enamel = kit.mat("bt_enamel", (0.98, 0.98, 1.0), 0.15, coat=1.0)
    crown = kit.sphere("bt_crown", (0, 0, 1.4), (0.75, 0.6, 0.62), enamel, parent=tooth, seg=40, rings=20)
    for sx in (-1, 1):
        kit.sphere(f"bt_bump{sx}", (0.34 * sx, 0.02, 1.85), 0.38, enamel, parent=tooth, seg=24, rings=12)
        kit.cylinder(f"bt_root{sx}", (0.32 * sx, 0, 0.62), 0.28, 0.95, enamel, parent=tooth, seg=20, r2=0.12,
                     rot=(math.pi, 0, 0))
    tface = kit.Face(crown, kit.sphere_front(1.0), M, 0.32, 0.12, (0.15, 0.22), -0.32, 0.3, cheek=(0.6, -0.15), cheek_size=0.15,
                     smile=0.1, line=0.045, name="bt_tf")
    # the toothbrush friend
    brush = kit.empty("bt_brush", (0, 0, 0))
    blue = kit.mat("bt_handle", (0.25, 0.55, 1.0), 0.3, coat=0.7)
    handle = kit.cylinder("bt_handle", (0, 0, 0), 0.16, 1.5, blue, parent=brush, seg=24, rot=(0, math.radians(90), 0))
    kit.box("bt_head", (0.85, 0, 0), (0.42, 0.2, 0.24), blue, parent=brush, bevel=0.05)
    bristle = kit.mat("bt_bristle", (1, 1, 1), 0.6)
    for k in range(4):
        kit.box(f"bt_br{k}", (0.7 + 0.1 * k, 0, 0.2), (0.07, 0.17, 0.2), bristle, parent=brush)
    hface = kit.empty("bt_hface", (-0.25, 0, 0), parent=brush)
    bface = kit.Face(hface, lambda x, z: -math.sqrt(max(0.0, 0.0256 - z * z)) - 0.002, M, 0.09, 0.05, (0.045, 0.065), -0.06, 0.07,
                     cheek=(0.15, -0.03), cheek_size=0.04, smile=0.025, line=0.016, name="bt_bf")
    boy = Child("bt_boy", (-1.5, 1.3, 0), ctx, M, outfit=(0.35, 0.7, 0.55), dots=(1, 0.9, 0.3), hair="short",
                hair_col=(0.2, 0.12, 0.06), rot_z=math.radians(18), blink_off=1.0)
    mini = kit.empty("bt_mini", (0, -0.05, -0.62), parent=boy.arms[1], rot=(0, 0, math.radians(90)))
    kit.cylinder("bt_mini_h", (0, 0, 0), 0.04, 0.5, kit.mat("bt_mini", (1.0, 0.45, 0.6), 0.3), parent=mini, seg=10,
                 rot=(math.radians(90), 0, 0))
    kit.box("bt_mini_b", (0, -0.27, 0.04), (0.06, 0.1, 0.08), bristle, parent=mini)
    foam_m = kit.mat("bt_foam", (1, 1, 1), 0.3, emit=(0.95, 0.97, 1.0), strength=0.3)
    foam = []
    for i in range(24):
        b = kit.sphere(f"bt_foam{i}", (0, 0, 0), 0.08, foam_m, seg=12, rings=6)
        b.visible_shadow = False
        foam.append((b, ctx.rnd.uniform(0, 1), ctx.rnd.uniform(-0.6, 0.6), ctx.rnd.uniform(0.05, 0.11)))
    spark_m = kit.mat("bt_spark", (1, 1, 0.8), 0.2, emit=(1, 0.95, 0.6), strength=3.0)
    sparks = [kit.puffy_star(f"bt_spark{i}", spark_m, depth=0.06, back=0.03, n=40, rings=3) for i in range(5)]
    L = [ctx.line(i) for i in range(8)]
    S = ctx.spans

    def mode(t):
        if t < L[1] - 0.2 or L[4] - 0.2 <= t < L[5] - 0.2:
            return "wave"
        if L[1] - 0.2 <= t < L[2]:
            return "updown"
        if L[5] - 0.2 <= t < L[6]:
            return "topbottom"
        if L[6] <= t < L[7]:
            return "frontback"
        if L[3] <= t < L[4] - 0.2 or t >= L[7]:
            return "rest"
        return "round"

    front = V(0.55, 1.6 - 0.75, 1.4)
    boy.wave_win = [(L[3] - 0.1, L[4] - 0.3, 0), (L[7] - 0.1, ctx.dur, 0)]
    brushing = [(L[1] - 0.3, L[3] - 0.1), (L[5] - 0.3, L[7] - 0.1)]

    def _boy(f, t):
        w = max([window(t, a, b, 0.3) for a, b in brushing])
        sh = boy.arms[1]
        if w > 0.001:
            key(sh, f, rotation_euler=(-0.3 + (-1.75 + 0.3) * w, -0.31 + (0.62 + 0.31 + 0.12 * math.sin(t * 16)) * w, 0))
        key(mini, f, scale=(1.0,) * 3)

    boy.extra = _boy

    @ctx.on
    def _scene(f, t):
        m = mode(t)
        b = ctx.beat
        if m == "updown":
            off = V(-0.25, 0, 0.35 * math.sin(2 * math.pi * t / b))
        elif m == "round":
            a = 2 * math.pi * t / (2 * b)
            off = V(0.35 * math.cos(a) - 0.1, 0, 0.3 * math.sin(a))
        elif m == "topbottom":
            off = V(-0.1, 0, 0.55 if (int(t / b) % 2 == 0) else -0.35)
        elif m == "frontback":
            off = V(-0.2 + 0.5 * math.sin(2 * math.pi * t / b), 0, 0.1)
        elif m == "wave":
            off = V(1.35, -0.2, 1.2 + 0.15 * math.sin(t * 2))
        else:
            off = V(1.4, -0.25, 1.15 + 0.08 * math.sin(t * 2))
        cur = front + V(-0.95, -0.05, 0) + off
        key(brush, f, location=cur + V(0.04 * math.sin(t * 30) if m not in ("wave", "rest") else 0, 0, 0))
        idle = m in ("wave", "rest")
        tilt = math.radians(20 + 10 * math.sin(t * 3)) if idle else math.radians(8 * math.sin(t * 6))
        key(brush, f, rotation_euler=(0, tilt, math.pi + math.radians(10) if idle else math.radians(-10)))
        bface.animate(f, t, ctx.sing(t) * 0.8, 0.4)
        happy = 1.0 if m in ("rest", "wave") else 0.6
        tface.animate(f, t, ctx.sing(t) * happy, 1.1)
        key(tooth, f, location=(0.55, 1.6, 0.05 * abs(math.sin(math.pi * t / b))))
        key(tooth, f, rotation_euler=(0, 0.05 * math.sin(t * 2.2), 0.06 * math.sin(t * 1.3)))
        scrub = 0.0 if m in ("wave", "rest") else 1.0
        for bb, ph, dx, r in foam:
            p = ((t * 0.7) + ph) % 1
            key(bb, f, location=front + V(dx * 0.9, -0.05, -0.1 + 1.4 * p))
            key(bb, f, scale=(max(r * scrub * math.sin(math.pi * p) * 1.5, 0.0005),) * 3)
        shine = max(window(t, L[3] + 0.3, L[4] - 0.3, 0.3), window(t, L[7] + 0.3, ctx.dur, 0.3))
        for i, sp in enumerate(sparks):
            a = i * 2 * math.pi / 5 + t * 0.8
            key(sp, f, location=(0.55 + 1.05 * math.cos(a), 1.2, 1.5 + 0.9 * math.sin(a)))
            key(sp, f, rotation_euler=(math.radians(90), t * 2 + i, 0))
            key(sp, f, scale=(max(0.16 * shine * (1 + 0.3 * math.sin(t * 8 + i)), 0.001),) * 3)
        morning = window(t, L[2] - 0.1, L[3], 0.3)
        key(sun_o, f, scale=(0.42 * (1 + 0.35 * morning * (t < (L[2] + L[3]) / 2)), 0.05, 0.42 * (1 + 0.35 * morning * (t < (L[2] + L[3]) / 2))))
        key(moon_o, f, scale=(0.38 * (1 + 0.35 * morning * (t >= (L[2] + L[3]) / 2)), 0.05,
                              0.38 * (1 + 0.35 * morning * (t >= (L[2] + L[3]) / 2))))
        key(tube, f, scale=(1.0, 1 - 0.15 * window(t, L[0], L[1], 0.3) * abs(math.sin(t * 5)), 1.0))

    both = V(-0.4, 1.4, 1.6)
    tp = V(0.3, 1.4, 1.5)
    return {
        "intro": [(24, (0.2, -3.8, 2.4), (0, 2.4, 1.6), (0.0, -3.2, 2.2), (0, 2.2, 1.5))],
        "brush": [
            (26, both + V(0.3, -4.2, 0.5), both, both + V(0.1, -3.8, 0.4), both),
            (26, both + V(-0.4, -4.1, 0.4), both, both + V(-0.1, -3.7, 0.4), both),
        ],
        "updown": [
            (28, tp + V(0.2, -3.4, 0.2), tp, tp + V(0.0, -3.0, 0.1), tp),
            (28, tp + V(-0.4, -3.3, 0.4), tp + V(0, 0, 0.1), tp + V(-0.2, -3.0, 0.3), tp + V(0, 0, 0.1)),
        ],
        "morning": [(24, both + V(0.0, -4.6, 1.0), both + V(0, 1.0, 0.9), both + V(0.2, -4.2, 0.8), both + V(0, 1.0, 0.7))],
        "front": [(28, tp + V(0.5, -3.4, 0.3), tp, tp + V(0.2, -3.0, 0.2), tp)],
        "smile": [
            (26, both + V(0.0, -4.0, 0.4), both + V(0, 0, 0.1), both + V(0.0, -4.6, 0.6), both + V(0, 0, 0.2)),
            (26, both + V(0.3, -4.2, 0.5), both + V(0, 0, 0.1), both + V(0.1, -4.8, 0.7), both + V(0, 0, 0.2)),
        ],
        "end": [(24, both + V(0.0, -4.8, 0.7), both + V(0, 0, 0.2), both + V(0.0, -5.4, 0.9), both + V(0, 0, 0.3))],
    }


def zoo_song(ctx, M, variant=None):
    """A sunny zoo: a lion roars on his rock, then a monkey goes ooh ooh in a tree; two children cheer."""
    kit.day_look(warm=True)
    land = Land(center=(0, 3, -29.5), radius=30, grass=(0.35, 0.62, 0.25))
    gz = land.z(0, 1.6)
    L = [ctx.line(i) for i in range(12)]
    S = ctx.spans
    kit.clouds(ctx, ((-5, 20, 9, 1.4), (5, 22, 10.5, 1.6)), color=(1, 1, 1), glow=(1, 0.95, 0.9), strength=0.2)
    kit.fence("zoo_fence", (-5, 4.6), (5, 5.0), 14, land)
    kit.path("zoo_path", (-3.5, -0.6), (3.5, 0.2), land, width=1.0, color=(0.9, 0.78, 0.55))
    # the zoo sign
    sign = kit.empty("zoo_sign", (-3.6, 3.6, land.z(-3.6, 3.6)))
    wood = kit.mat("zoo_wood", (0.6, 0.4, 0.22), 0.7)
    for sx in (-1, 1):
        kit.cylinder(f"zoo_post{sx}", (0.75 * sx, 0, 0.9), 0.07, 1.8, wood, parent=sign, seg=10)
    kit.box("zoo_board", (0, 0, 1.6), (1.9, 0.12, 0.7), kit.mat("zoo_board", (0.98, 0.85, 0.3), 0.5), parent=sign, bevel=0.04)
    _letter("zoo_word", "ZOO", (0, -0.07, 1.6), 0.5, kit.mat("zoo_word", (0.8, 0.25, 0.15), 0.5), parent=sign)
    # the lion's rock
    rock_m = kit.mat("zoo_rock", (0.6, 0.58, 0.55), 0.8)
    rx, ry = 1.35, 2.3
    rz = land.z(rx, ry)
    kit.sphere("zoo_rock1", (rx, ry, rz - 0.1), (1.1, 0.9, 0.55), rock_m, seg=24, rings=12)
    kit.sphere("zoo_rock2", (rx + 0.7, ry + 0.4, rz - 0.1), (0.6, 0.5, 0.4), rock_m, seg=20, rings=10)
    top = rz + 0.42
    # the lion
    lion = kit.empty("zoo_lion", (rx, ry - 0.1, top))
    gold = kit.mat("zoo_lion", (0.95, 0.68, 0.28), 0.5, sheen=0.4)
    mane_m = kit.mat("zoo_mane", (0.75, 0.38, 0.12), 0.8, sheen=0.8)
    kit.sphere("zoo_lbody", (0, 0.15, 0.55), (0.5, 0.7, 0.48), gold, parent=lion, seg=32, rings=16)
    for sx in (-1, 1):
        for sy in (-1, 1):
            kit.sphere(f"zoo_lleg{sx}{sy}", (0.28 * sx, 0.15 + 0.4 * sy, 0.18), (0.14, 0.16, 0.2), gold, parent=lion, seg=16, rings=8)
    lneck = kit.empty("zoo_lneck", (0, -0.45, 0.85), parent=lion)
    lhead = kit.sphere("zoo_lhead", (0, -0.12, 0.25), 0.42, gold, parent=lneck, seg=40, rings=20)
    for k in range(16):
        a = 2 * math.pi * k / 16
        kit.sphere(f"zoo_mane{k}", (0.5 * math.cos(a), 0.0, 0.25 + 0.5 * math.sin(a)), 0.2, mane_m, parent=lneck, seg=16, rings=8)
    kit.sphere("zoo_mane_back", (0, 0.12, 0.25), 0.5, mane_m, parent=lneck, seg=24, rings=12)
    for sx in (-1, 1):
        kit.sphere(f"zoo_lear{sx}", (0.3 * sx, -0.1, 0.62), 0.11, gold, parent=lneck, seg=12, rings=6)
    kit.sphere("zoo_lsnout", (0, -0.5, 0.15), (0.2, 0.12, 0.13), kit.mat("zoo_snout", (1.0, 0.88, 0.7), 0.5), parent=lneck,
               seg=16, rings=8)
    kit.sphere("zoo_lnose", (0, -0.6, 0.22), (0.07, 0.04, 0.05), kit.mat("zoo_nose", (0.35, 0.18, 0.12), 0.4), parent=lneck,
               seg=12, rings=6)
    lface = kit.Face(lhead, kit.sphere_front(1.0), M, 0.33, 0.25, (0.13, 0.18), -0.45, 0.25, cheek=(0.55, -0.1), cheek_size=0.13,
                     smile=0.06, line=0.035, name="zoo_lf")
    ltail = kit.empty("zoo_ltailj", (0, 0.8, 0.6), parent=lion)
    kit.cylinder("zoo_ltail", (0, 0.3, 0.15), 0.04, 0.7, gold, parent=ltail, seg=8, rot=(math.radians(-60), 0, 0))
    kit.sphere("zoo_ltuft", (0, 0.6, 0.35), 0.1, mane_m, parent=ltail, seg=12, rings=6)
    # the monkey's tree, with a branch
    tx, ty = -2.0, 3.2
    tz = land.z(tx, ty)
    bark = kit.mat("zoo_bark", (0.5, 0.32, 0.18), 0.8)
    leaf = kit.mat("zoo_leaf", (0.22, 0.58, 0.22), 0.6)
    kit.cylinder("zoo_trunk", (tx, ty, tz + 1.4), 0.25, 2.8, bark, seg=16, r2=0.18)
    kit.cylinder("zoo_branch", (tx + 0.8, ty, tz + 2.35), 0.09, 1.7, bark, seg=12, rot=(0, math.radians(90), 0))
    for k, (dx, dy, dz, r) in enumerate(((0, 0, 3.3, 1.0), (0.8, 0.2, 3.0, 0.8), (-0.7, 0.1, 3.0, 0.8), (0.2, 0.5, 3.8, 0.7))):
        kit.sphere(f"zoo_leaves{k}", (tx + dx, ty + 0.3 + dy, tz + dz), r, leaf, seg=24, rings=12)
    pivot = kit.empty("zoo_pivot", (tx + 1.3, ty - 0.05, tz + 2.35))
    monkey = kit.empty("zoo_monkey", (0, 0, 0), parent=pivot)
    fur = kit.mat("zoo_fur", (0.5, 0.3, 0.16), 0.7, sheen=0.6)
    skin = kit.mat("zoo_mskin", (0.96, 0.8, 0.62), 0.5)
    kit.sphere("zoo_mbody", (0, 0, -0.85), (0.3, 0.26, 0.38), fur, parent=monkey, seg=24, rings=12)
    kit.sphere("zoo_mbelly", (0, -0.12, -0.9), (0.2, 0.17, 0.27), skin, parent=monkey, seg=20, rings=10)
    mneck = kit.empty("zoo_mneck", (0, 0, -0.45), parent=monkey)
    mhead = kit.sphere("zoo_mhead", (0, 0, 0.0), 0.32, fur, parent=mneck, seg=32, rings=16)
    kit.sphere("zoo_mmask", (0, -0.16, -0.04), (0.24, 0.2, 0.22), skin, parent=mneck, seg=24, rings=12)
    for sx in (-1, 1):
        kit.sphere(f"zoo_mear{sx}", (0.33 * sx, 0.02, 0.05), (0.06, 0.12, 0.12), skin, parent=mneck, seg=12, rings=6)
    mface = kit.Face(mhead, lambda x, z: -math.sqrt(max(0.0, 1 - x * x - z * z)) - 0.12, M, 0.3, 0.15, (0.13, 0.18), -0.4, 0.22,
                     cheek=(0.5, -0.2), cheek_size=0.1, smile=0.06, line=0.035, name="zoo_mf")
    marms = []
    for sx in (-1, 1):
        sh = kit.empty(f"zoo_msh{sx}", (0.24 * sx, 0, -0.65), parent=monkey)
        kit.cylinder(f"zoo_marm{sx}", (0, 0, 0.3), 0.06, 0.6, fur, parent=sh, seg=10)
        kit.sphere(f"zoo_mhand{sx}", (0, 0, 0.62), 0.08, skin, parent=sh, seg=12, rings=6)
        marms.append((sh, sx))
        kit.cylinder(f"zoo_mleg{sx}", (0.14 * sx, 0, -1.3), 0.07, 0.45, fur, parent=monkey, seg=10)
    mtail = kit.empty("zoo_mtailj", (0, 0.25, -1.1), parent=monkey)
    kit.arc("zoo_mtail", [(0, 0.3 * math.sin(a), -0.2 + 0.3 * math.cos(a) - 0.3) for a in [math.pi * k / 10 for k in range(11)]],
            0.05, fur, mtail)
    banana_m = kit.mat("zoo_banana", (1.0, 0.85, 0.2), 0.4)
    girl = Child("zoo_girl", (-2.35, 0.95, land.z(-2.35, 0.95)), ctx, M, outfit=(1.0, 0.45, 0.5), dots=(1, 1, 1), hair="buns", dress=True,
                 rot_z=math.radians(20), blink_off=0.5)
    boy = Child("zoo_boy", (-1.5, 0.7, land.z(-1.5, 0.7)), ctx, M, outfit=(0.3, 0.55, 0.95), dots=(1, 0.9, 0.3), hair="short",
                hair_col=(0.2, 0.12, 0.06), rot_z=math.radians(15), blink_off=1.3)
    words = [("LION", (0.95, 0.6, 0.15)), ("MONKEY", (0.6, 0.35, 0.15))]
    labels = [_letter(f"zoo_lbl{k}", w, (rx - 0.2, ry - 1.3, top + 2.1) if k == 0 else (tx + 1.2, ty - 1.2, tz + 3.0), 0.5,
                      kit.mat(f"zoo_lbl{k}", c, 0.4, emit=c, strength=0.6)) for k, (w, c) in enumerate(words)]

    def notes_of(line):
        return [st for st, du in S if ctx.line(line) - 0.01 <= st < (ctx.line(line + 1) if line + 1 < 12 else ctx.dur)]

    roars = notes_of(4) + notes_of(5)
    oohs = notes_of(8) + notes_of(9)
    lbl_win = [(L[2] - 0.2, L[4] - 0.2), (L[6] - 0.2, L[8] - 0.2)]
    for ch in (girl, boy):
        ch.wave_win = [(L[0] - 0.2, L[2] - 0.3, 1), (L[10] - 0.2, ctx.dur, 0), (L[10] - 0.2, ctx.dur, 1),
                       (L[4] - 0.2, L[6] - 0.3, 0), (L[8] - 0.2, L[10] - 0.3, 1)]

    @ctx.on
    def _zoo(f, t):
        roar = max([window(t, st - 0.03, st + 0.3, 0.1) for st in roars] + [0.0])
        key(lneck, f, rotation_euler=(-0.35 * roar + 0.05 * math.sin(t * 1.5), 0, 0.12 * math.sin(t * 0.9)))
        key(lneck, f, scale=(1 + 0.08 * roar,) * 3)
        lion_on = L[2] - 0.2 <= t < L[6] - 0.2 or t >= L[10] - 0.2
        lface.animate(f, t, max(roar, ctx.sing(t) * (1.0 if lion_on else 0.2)), 0.6)
        key(ltail, f, rotation_euler=(0.2 * math.sin(t * 2), 0, 0.5 * math.sin(t * 1.6)))
        key(lion, f, location=(rx, ry - 0.1, top + 0.04 * abs(math.sin(math.pi * t / ctx.beat))))
        ooh = max([window(t, st - 0.03, st + 0.3, 0.1) for st in oohs] + [0.0])
        swing = 0.35 * math.sin(t * 2.2) * (1 - window(t, L[8] - 0.3, L[10], 0.4))
        key(pivot, f, rotation_euler=(swing, 0.1 * math.sin(t * 1.3), 0))
        key(monkey, f, location=(0, 0, 0.12 * ooh))
        for sh, sx in marms:
            if sx < 0:  # holds the branch
                key(sh, f, rotation_euler=(0, 0, 0))
            else:
                key(sh, f, rotation_euler=(-0.4 - 1.2 * ooh, -0.6 * ooh, 0.3 * math.sin(t * 4)))
        monkey_on = L[6] - 0.2 <= t < L[10] - 0.2 or t >= L[10] - 0.2
        mface.animate(f, t, max(ooh, ctx.sing(t) * (1.0 if monkey_on else 0.2)), 1.2)
        key(mneck, f, rotation_euler=(0.1 * math.sin(t * 2), 0, 0.25 * math.sin(t * 1.4) + 0.3 * ooh * math.sin(t * 9)))
        key(mtail, f, rotation_euler=(0, 0.3 * math.sin(t * 1.8), 0))
        for lab, (a, b) in zip(labels, lbl_win):
            g = window(t, a, b, 0.3)
            key(lab, f, scale=(max(g * (1 + 0.06 * math.sin(t * 5)), 0.001),) * 3)

    kids = V(-1.9, 0.8, gz + 1.0)
    lp = V(rx, ry - 0.6, top + 1.0)
    mp = V(tx + 1.3, ty - 0.1, tz + 1.6)
    return {
        "intro": [(24, (-0.5, -5.8, gz + 2.4), (-0.5, 2.6, gz + 1.4), (-0.6, -5.2, gz + 2.2), (-0.5, 2.2, gz + 1.4))],
        "zoo": [
            (26, kids + V(0.6, -3.9, 0.8), kids + V(0, 0, 0.3), kids + V(0.3, -3.5, 0.7), kids + V(0, 0, 0.3)),
            (24, (-0.4, -5.8, gz + 2.0), (-0.4, 2.2, gz + 1.4), (-0.2, -5.2, gz + 1.9), (-0.2, 2.0, gz + 1.4)),
        ],
        "lion": [(26, lp + V(0.5, -4.0, 0.4), lp + V(0, 0, -0.1), lp + V(0.2, -3.5, 0.3), lp + V(0, 0, -0.1))],
        "lion-sound": [(26, lp + V(-0.6, -3.6, 0.2), lp + V(0, 0, 0.1), lp + V(-0.3, -3.2, 0.2), lp + V(0, 0, 0.1))],
        "monkey": [(26, mp + V(0.8, -4.2, 0.2), mp + V(0, 0, 0.1), mp + V(0.5, -3.7, 0.1), mp + V(0, 0, 0.1))],
        "monkey-sound": [(26, mp + V(0.9, -3.6, 0.3), mp + V(0, 0, 0.2), mp + V(0.7, -3.2, 0.2), mp + V(0, 0, 0.2))],
        "end": [(24, (-0.5, -6.0, gz + 2.4), (-0.5, 2.4, gz + 1.5), (-0.5, -7.0, gz + 2.8), (-0.5, 2.8, gz + 1.6))],
    }


def goodnight_song(ctx, M, variant=None):
    """A night-time bedroom: a sleepy moon in the window, a girl and her teddy yawn, cuddle and fall asleep."""
    kit.night_look()
    kit.bpy.context.scene.view_settings.exposure = -0.2
    kit.tiny_stars(80, ctx.rnd)
    wood = kit.mat("gn_floor", (0.55, 0.38, 0.25), 0.55, coat=0.2)
    kit.box("gn_floor", (0, -1.5, -0.05), (18, 9.5, 0.1), wood)
    wall = kit.mat("gn_wall", (0.35, 0.38, 0.68), 0.85)
    wx0, wx1, wz0, wz1 = -0.2, 2.4, 1.3, 3.5
    wh = 8.0
    kit.box("gn_wall_l", ((-9 + wx0) / 2, 3.2, wh / 2), (wx0 + 9, 0.4, wh), wall)
    kit.box("gn_wall_r", ((wx1 + 9) / 2, 3.2, wh / 2), (9 - wx1, 0.4, wh), wall)
    kit.box("gn_wall_b", ((wx0 + wx1) / 2, 3.2, wz0 / 2), (wx1 - wx0, 0.4, wz0), wall)
    kit.box("gn_wall_t", ((wx0 + wx1) / 2, 3.2, (wz1 + wh) / 2), (wx1 - wx0, 0.4, wh - wz1), wall)
    frame = kit.mat("gn_frame", (1, 1, 1), 0.5)
    mx = (wx0 + wx1) / 2
    for nm, loc, sc in (("b", (mx, 2.95, wz0), (2.7, 0.15, 0.12)), ("t", (mx, 2.95, wz1), (2.7, 0.15, 0.12)),
                        ("l", (wx0, 2.95, 2.4), (0.12, 0.15, 2.3)), ("r", (wx1, 2.95, 2.4), (0.12, 0.15, 2.3))):
        kit.box(f"gn_fr_{nm}", loc, sc, frame)
    curtain = kit.striped("gn_curtain", (0.55, 0.45, 0.9), (0.75, 0.7, 1.0), 10.0, axis="Z")
    for sx, x in ((-1, wx0 - 0.25), (1, wx1 + 0.25)):
        kit.sphere(f"gn_curtain{sx}", (x, 2.85, 2.5), (0.3, 0.12, 1.35), curtain, seg=24, rings=12)
    # the moon outside, with a sleepy face
    moon = kit.empty("gn_moon", (mx + 0.3, 6.0, 3.3))
    mm = kit.mat("gn_moon", (1.0, 0.92, 0.55), 0.4, emit=(1.0, 0.88, 0.45), strength=1.2)
    mb = kit.sphere("gn_moonball", (0, 0, 0), 0.65, mm, parent=moon, seg=40, rings=20)
    mb.visible_shadow = False
    mface = kit.Face(mb, kit.sphere_front(1.0), M, 0.3, 0.12, (0.12, 0.17), -0.3, 0.25, cheek=(0.52, -0.12), cheek_size=0.13,
                     smile=0.08, line=0.04, name="gn_mf")
    stars = []
    sm = kit.mat("gn_star", (1.0, 0.9, 0.5), 0.3, emit=(1.0, 0.85, 0.4), strength=2.0)
    for i, (x, z) in enumerate(((mx - 0.9, 3.0), (mx + 1.0, 2.0), (mx - 0.4, 1.8), (mx + 0.9, 3.25), (mx - 1.0, 2.3))):
        st = kit.puffy_star(f"gn_star{i}", sm, depth=0.08, back=0.04, n=50, rings=3)
        st.location = (x, 5.6, z)
        st.rotation_euler = (math.radians(90), 0, 0)
        stars.append(st)
    # the bed, the girl and her teddy
    bedwood = kit.mat("gn_bed", (0.85, 0.6, 0.4), 0.5, coat=0.3)
    bx, by = -1.4, 1.7
    kit.box("gn_bed_base", (bx, by, 0.25), (2.6, 1.3, 0.4), bedwood, bevel=0.05)
    kit.box("gn_head", (bx - 1.3, by, 0.8), (0.15, 1.35, 1.5), bedwood, bevel=0.05)
    kit.box("gn_foot", (bx + 1.3, by, 0.55), (0.15, 1.35, 0.9), bedwood, bevel=0.05)
    kit.box("gn_mattress", (bx, by, 0.55), (2.5, 1.2, 0.25), kit.mat("gn_sheet", (0.97, 0.97, 1.0), 0.8), bevel=0.06)
    kit.sphere("gn_pillow", (bx - 0.95, by + 0.1, 0.8), (0.32, 0.5, 0.16), kit.mat("gn_pillow", (1, 1, 1), 0.8, sheen=0.6))
    blanket = kit.box("gn_blanket", (bx + 0.35, by - 0.02, 0.72), (1.75, 1.3, 0.14),
                      kit.dotted("gn_blanket", (0.95, 0.6, 0.75), (1, 0.95, 0.7), scale=8.0), bevel=0.06)
    girl = Child("gn_girl", (bx - 0.6, by + 0.05, 0.6), ctx, M, outfit=(0.75, 0.6, 1.0), dots=(1, 1, 1), hair="buns", pose="sit",
                 scale=0.85, blink_off=0.4)
    teddy = Animal("gn_teddy", (bx - 0.05, by - 0.3, 0.72), ctx, M, kind="bear", scale=0.4, rot_z=math.radians(-20), blink_off=1.0,
                   sings=False)
    lamp = kit.empty("gn_lamp", (1.55, 1.9, 0))
    kit.box("gn_table", (0, 0, 0.35), (0.7, 0.6, 0.7), bedwood, parent=lamp, bevel=0.04)
    kit.cylinder("gn_lamp_s", (0, 0, 0.9), 0.05, 0.4, frame, parent=lamp, seg=12)
    shade_m = kit.mat("gn_shade", (1.0, 0.8, 0.5), 0.5, emit=(1.0, 0.72, 0.4), strength=1.0)
    kit.cylinder("gn_shade", (0, 0, 1.2), 0.3, 0.3, shade_m, parent=lamp, seg=24, r2=0.18)
    glow = kit.point("gn_glow", (1.55, 1.7, 1.25), 40, (1.0, 0.75, 0.45), size=0.3)
    kit.cylinder("gn_rug", (0.2, 0.4, 0.005), 1.4, 0.02, kit.dotted("gn_rug", (0.5, 0.75, 0.95), (1, 1, 1), scale=6.0), seg=48)
    L = [ctx.line(i) for i in range(12)]
    asleep = L[11] - 0.4
    _zzz("gn_z", V(bx - 0.4, by - 0.2, 1.9), ctx, asleep + 0.3, ctx.dur + 1)
    yawns = [(L[4] - 0.1, L[5] - 0.3), (L[7] - 0.1, L[8] - 0.3)]
    girl.wave_win = [(a, b, 0) for a, b in yawns] + [(a, b, 1) for a, b in yawns] + [(L[0] - 0.2, L[1], 1)]
    girl.hold_win = [(L[5] - 0.2, L[7] - 0.2)]  # cuddling teddy

    def _girl(f, t):
        lie = smooth((t - asleep) / 1.5)
        key(girl.root, f, rotation_euler=(0, -0.75 * lie, 0))
        key(girl.root, f, location=girl.base + V(0.3 * lie, 0, 0.02 * lie))
        if t > asleep:
            for lid in girl.face.lids:
                key(lid, f, scale=(1, 1, 1 - 0.88 * lie))
        y = max([window(t, a, b, 0.3) for a, b in yawns])
        if y > 0.01:
            girl.face.animate(f, t, 0.0, 0.4)
            key(girl.face.mouth, f, scale=(girl.face.mw * 0.8, 0.02, 0.01 + 0.5 * girl.face.size * y))

    girl.extra = _girl

    @ctx.on
    def _night(f, t):
        key(moon, f, location=(mx + 0.3, 6.0, 3.3 + 0.08 * math.sin(t * 0.9)))
        sleepy = smooth((t - L[8]) / 2.0)
        mface.animate(f, t, ctx.sing(t) * (1 - 0.7 * sleepy), 1.4)
        if sleepy > 0:
            for lid in mface.lids:
                key(lid, f, scale=(1, 1, 1 - 0.8 * sleepy))
        come = smooth((t - L[1] + 0.3) / 1.5)
        for i, st in enumerate(stars):
            tw = 0.75 + 0.25 * math.sin(t * 3 + i * 1.7)
            key(st, f, scale=(max(0.13 * come * tw, 0.001),) * 3)
        dim = 1 - 0.6 * smooth((t - L[8]) / 3.0)
        glow.data.energy = 40 * dim
        glow.data.keyframe_insert("energy", frame=f)
        key(teddy.root, f, rotation_euler=(0, -0.9 * smooth((t - asleep) / 1.5), math.radians(-20)))

    win = V(mx, 3.0, 2.4)
    gp = V(bx - 0.5, by, 1.5)
    return {
        "intro": [(24, (0.0, -4.6, 2.2), (0.0, 2.6, 1.8), (0.0, -4.0, 2.1), (0.0, 2.4, 1.7))],
        "moon": [
            (26, win + V(-0.6, -5.0, -0.3), win + V(0.2, 2.0, 0.6), win + V(-0.4, -4.4, -0.2), win + V(0.2, 2.0, 0.6)),
            (26, win + V(0.2, -4.6, -0.4), win + V(0.2, 2.0, 0.5), win + V(0.0, -4.2, -0.3), win + V(0.2, 2.0, 0.5)),
        ],
        "stars": [(24, win + V(-0.2, -5.2, -0.4), win + V(0, 1.6, 0.2), win + V(0.2, -4.8, -0.3), win + V(0, 1.6, 0.2))],
        "bed": [(26, gp + V(0.8, -3.8, 0.5), gp + V(0.3, 0, -0.3), gp + V(0.5, -3.4, 0.4), gp + V(0.3, 0, -0.3))],
        "yawn": [
            (28, gp + V(0.4, -3.2, 0.3), gp + V(0.1, 0, 0.0), gp + V(0.2, -2.9, 0.25), gp + V(0.1, 0, 0.0)),
            (28, gp + V(-0.2, -3.2, 0.4), gp + V(0.1, 0, 0.0), gp + V(0.0, -2.9, 0.3), gp + V(0.1, 0, 0.0)),
        ],
        "teddy": [(26, gp + V(0.9, -3.6, 0.6), gp + V(0.35, 0, -0.3), gp + V(0.6, -3.2, 0.5), gp + V(0.35, 0, -0.3))],
        "hush": [(24, (0.6, -4.6, 2.0), (0.0, 1.8, 1.2), (0.4, -4.0, 1.9), (-0.2, 1.8, 1.2))],
        "dream": [(24, gp + V(1.6, -4.4, 1.2), gp + V(1.2, 1.0, 0.5), gp + V(1.2, -4.0, 1.1), gp + V(0.8, 0.6, 0.3))],
        "sleep": [(26, gp + V(0.6, -3.6, 0.8), gp + V(0.3, 0, -0.2), gp + V(0.4, -3.2, 0.7), gp + V(0.3, 0, -0.2))],
        "end": [(24, gp + V(0.6, -3.6, 0.8), gp + V(0.3, 0, -0.2), gp + V(1.2, -5.0, 1.4), gp + V(1.0, 1.0, 0.3))],
    }


def garden_bugs(ctx, M, variant=None):
    """A giant smiling flower: a ladybug climbs it and the wind blows her off; a bee buzzes round it and the rain washes him away."""
    kit.day_look()
    land = Land(center=(0, 3, -29.5), radius=30, grass=(0.28, 0.62, 0.24))
    gz = land.z(0, 2.0)
    kit.clouds(ctx, ((-5, 20, 9, 1.4), (5, 22, 10.5, 1.6)), color=(1, 1, 1), glow=(0.9, 0.9, 1.0), strength=0.2)
    kit.tree("gb_tree1", (-3.8, 5.0, land.z(-3.8, 5.0) - 0.1), size=1.3, rnd=ctx.rnd)
    kit.tree("gb_tree2", (4.0, 5.8, land.z(4.0, 5.8) - 0.1), size=1.1, rnd=ctx.rnd)
    kit.fence("gb_fence", (-5, 4.2), (5, 4.5), 14, land)
    kit.flowers(land, ctx, n=60, area_xy=(-4.5, 4.5, -0.5, 4.0), avoid=((0.2, 2.0, 0.8),))
    L = [ctx.line(i) for i in range(8)]
    S = ctx.spans
    # the giant flower
    fx, fy = 0.2, 2.0
    fz = land.z(fx, fy)
    green = kit.mat("gb_stem", (0.25, 0.6, 0.25), 0.5)
    stem_h = 2.5
    kit.cylinder("gb_stem", (fx, fy, fz + stem_h / 2), 0.09, stem_h, green, seg=16)
    for sx, z in ((-1, 0.8), (1, 1.4)):
        kit.sphere(f"gb_leaf{sx}", (fx + 0.38 * sx, fy, fz + z), (0.4, 0.1, 0.16), green, seg=16, rings=8,
                   rot=(0, math.radians(-25 * sx), 0))
    head = kit.empty("gb_head", (fx, fy, fz + stem_h + 0.2))
    centre = kit.sphere("gb_centre", (0, 0, 0), (0.45, 0.25, 0.45), kit.mat("gb_centre", (1.0, 0.8, 0.2), 0.4, coat=0.4), parent=head,
                        seg=32, rings=16)
    pet = kit.mat("gb_petal", (1.0, 0.45, 0.65), 0.45, sss=0.2)
    for k in range(10):
        a = 2 * math.pi * k / 10
        kit.sphere(f"gb_petal{k}", (0.72 * math.cos(a), 0.05, 0.72 * math.sin(a)), (0.3, 0.08, 0.2), pet, parent=head, seg=16, rings=8,
                   rot=(0, -a, 0))
    hface = kit.Face(centre, lambda x, z: -math.sqrt(max(0.0, 1 - x * x - z * z)), M, 0.33, 0.15, (0.13, 0.18), -0.32, 0.27,
                     cheek=(0.6, -0.15), cheek_size=0.13, smile=0.08, line=0.04, name="gb_hf")
    # the ladybug
    bug = kit.empty("gb_bug", (0, 0, 0))
    red = kit.mat("gb_red", (0.92, 0.12, 0.1), 0.25, coat=0.9)
    blk = kit.mat("gb_black", (0.08, 0.08, 0.1), 0.4)
    kit.sphere("gb_shell", (0, 0.05, 0), (0.3, 0.26, 0.34), red, parent=bug, seg=32, rings=16)
    for k, (x, z) in enumerate(((-0.13, 0.1), (0.13, 0.1), (-0.15, -0.12), (0.15, -0.12), (0, -0.25))):
        kit.sphere(f"gb_dot{k}", (x, -0.18, z), (0.06, 0.03, 0.06), blk, parent=bug, seg=12, rings=6)
    bhead = kit.sphere("gb_bhead", (0, -0.05, 0.36), 0.17, blk, parent=bug, seg=24, rings=12)
    bface = kit.Face(bhead, kit.sphere_front(1.0), M, 0.35, 0.1, (0.2, 0.28), -0.35, 0.3, cheek=(0.62, -0.18), cheek_size=0.18,
                     smile=0.1, line=0.06, name="gb_bf")
    for sx in (-1, 1):
        kit.cylinder(f"gb_ant{sx}", (0.07 * sx, -0.05, 0.6), 0.012, 0.22, blk, parent=bug, seg=6, rot=(0, math.radians(20 * sx), 0))
        kit.sphere(f"gb_antk{sx}", (0.11 * sx, -0.05, 0.71), 0.03, blk, parent=bug, seg=8, rings=4)
    # the bumble bee
    bee = kit.empty("gb_bee", (0, 0, 0))
    yel = kit.mat("gb_bee", (1.0, 0.8, 0.15), 0.5, sheen=0.8)
    bbody = kit.sphere("gb_beebody", (0, 0, 0), (0.28, 0.25, 0.25), yel, parent=bee, seg=32, rings=16)
    for k, x in enumerate((-0.1, 0.1)):
        kit.torus(f"gb_stripe{k}", (x, 0, 0), 0.24, 0.04, blk, parent=bee, rot=(0, math.radians(90), 0), scale=(1, 1.0, 1.0))
    beeface = kit.Face(bbody, kit.sphere_front(1.0), M, 0.33, 0.12, (0.15, 0.2), -0.3, 0.25, cheek=(0.6, -0.15), cheek_size=0.15,
                       smile=0.08, line=0.05, name="gb_beef")
    wing_m = kit.mat("gb_wing", (0.9, 0.95, 1.0), 0.1, coat=1.0, emit=(0.8, 0.9, 1.0), strength=0.3)
    wings = []
    for sx in (-1, 1):
        w = kit.empty(f"gb_wingj{sx}", (0.05 * sx, 0.05, 0.2), parent=bee)
        kit.sphere(f"gb_wing{sx}", (0.18 * sx, 0.05, 0.12), (0.2, 0.06, 0.12), wing_m, parent=w, seg=16, rings=8)
        wings.append((w, sx))
    # sun, rain cloud and wind leaves
    sun = kit.empty("gb_sun", (2.3, 6.0, gz + 5.8))
    sun_m = kit.mat("gb_sun", (1.0, 0.8, 0.25), 0.3, emit=(1.0, 0.72, 0.2), strength=1.4)
    sb = kit.sphere("gb_sunball", (0, 0, 0), 0.85, sun_m, parent=sun, seg=40, rings=20)
    sb.visible_shadow = False
    sface = kit.Face(sb, kit.sphere_front(1.0), M, 0.3, 0.15, (0.1, 0.15), -0.22, 0.25, cheek=(0.5, -0.15), cheek_size=0.12,
                     smile=0.08, line=0.03, name="gb_sf")
    grey = kit.clouds(ctx, ((-0.6, 4.0, gz + 4.8, 1.1), (1.4, 4.4, gz + 5.1, 1.3)), color=(0.55, 0.58, 0.68),
                      glow=(0.3, 0.32, 0.4), strength=0.1, drift=0.0)
    drop_m = kit.mat("gb_drop", (0.55, 0.8, 1.0), 0.05, emit=(0.4, 0.7, 1.0), strength=0.6, coat=1.0)
    drops = []
    for i in range(50):
        x, y = ctx.rnd.uniform(-2.4, 3.0), ctx.rnd.uniform(1.0, 3.5)
        d = kit.sphere(f"gb_drop{i}", (x, y, gz + 3), (0.03, 0.03, 0.1), drop_m, seg=10, rings=6)
        d.visible_shadow = False
        drops.append((d, x, y, ctx.rnd.uniform(0, 5.0)))
    leaves = []
    for i in range(14):
        lf = kit.sphere(f"gb_wleaf{i}", (0, 0, 0), (0.12, 0.03, 0.07), green, seg=10, rings=5)
        leaves.append((lf, ctx.rnd.uniform(0, 1), ctx.rnd.uniform(-0.6, 0.6)))
    words = [("LADYBUG", (0.95, 0.15, 0.1)), ("BEE", (1.0, 0.7, 0.05))]
    labels = [_letter(f"gb_lbl{k}", w, (fx, fy - 1.2, fz + (0.55 if k == 0 else 3.55)), 0.3 if k == 0 else 0.42, kit.mat(f"gb_lbl{k}", c, 0.4, emit=c, strength=0.6))
              for k, (w, c) in enumerate(words)]
    climb = [(L[0], L[1] - 0.2), (L[3], L[4] - 0.6)]
    blown = (L[1] + 1.0, L[3] - 0.2)
    washed = (L[5] + 1.0, L[7] - 0.2)
    stem_front = V(fx, fy - 0.13, fz)

    @ctx.on
    def _garden(f, t):
        b = ctx.beat
        # ladybug
        z = 0.3
        for a, e in climb:
            if a <= t:
                z = 0.3 + (stem_h - 0.4) * smooth((t - a) / (e - a))
        pos = stem_front + V(0, -0.15, z)
        away = window(t, blown[0], blown[1], 0.8)
        pos = pos.lerp(V(-1.3, 0.9, gz + 2.9), away)
        out = t >= L[4] - 0.5
        if out:
            pos = V(-1.1, 1.3, land.z(-1.1, 1.3) + 0.25)
        key(bug, f, location=pos)
        key(bug, f, rotation_euler=(0, 6 * away * math.sin(t * 2), 0))
        key(bug, f, scale=(1.0,) * 3)
        bug_on = t < L[4]
        bface.animate(f, t, ctx.sing(t) * (1.0 if bug_on else 0.25), 0.4)
        # bee orbits the flower head, gets washed down, then flies again
        on = smooth((t - L[4] + 1.0) / 1.0)
        ang = t * 2.0
        orbit = V(fx + 1.0 * math.cos(ang), fy - 0.4 + 0.35 * math.sin(ang), fz + stem_h + 0.3 + 0.25 * math.sin(t * 3))
        wet = window(t, washed[0], washed[1], 0.6)
        p2 = orbit.lerp(V(fx + 0.9, fy - 0.6, land.z(fx + 0.9, fy - 0.6) + 0.3), wet)
        start = V(-3.0, 1.0, gz + 3.5)
        key(bee, f, location=start.lerp(p2, on))
        key(bee, f, rotation_euler=(0, 0.2 * math.sin(t * 4), 0.4 * math.sin(ang) * (1 - wet)))
        key(bee, f, scale=(max(on, 0.001),) * 3)
        for w, sx in wings:
            key(w, f, rotation_euler=(0, sx * 0.7 * math.sin(t * 40) * (1 - 0.8 * wet), 0))
        beeface.animate(f, t, ctx.sing(t) * (1.0 if t >= L[4] else 0.0), 1.2)
        # the flower
        key(head, f, rotation_euler=(0.08 * math.sin(t * 1.3), 0.1 * math.sin(t * 1.1), 0.05 * math.sin(t * 0.9)))
        hface.animate(f, t, ctx.sing(t) * 0.5, 0.8)
        # sun on the sunny lines
        shine = max(window(t, L[2] - 0.4, L[4] - 0.4, 0.5), window(t, L[6] - 0.4, ctx.dur, 0.5), window(t, 0, L[1], 0.5))
        key(sun, f, scale=(max(shine, 0.001),) * 3)
        sface.animate(f, t, ctx.sing(t) * shine, 0.2)
        rain = window(t, L[5] - 0.3, L[6] - 0.3, 0.4)
        for root in grey:
            key(root, f, scale=(max(rain, 0.001),) * 3)
        for d, x, y, ph in drops:
            zz = gz + 4.8 - ((t * 7 + ph) % 4.8)
            key(d, f, location=(x, y, zz))
            key(d, f, scale=(0.03 * rain + 0.0005, 0.03 * rain + 0.0005, 0.1 * rain + 0.0005))
        wind = window(t, L[1] - 0.2, L[2] - 0.2, 0.4)
        for lf, ph, dz in leaves:
            p = ((t * 0.9) + ph) % 1
            key(lf, f, location=(3.0 - 6.0 * p, 1.2 + dz, gz + 1.0 + 2.0 * p + 0.3 * math.sin(t * 5 + ph * 9)))
            key(lf, f, rotation_euler=(t * 5 + ph, t * 3, 0))
            key(lf, f, scale=(max(0.12 * wind, 0.0005), max(0.03 * wind, 0.0005), max(0.07 * wind, 0.0005)))
        for k, lab in enumerate(labels):
            g = window(t, L[4 * k] - 0.2, L[4 * k + 1] - 0.2, 0.3)
            key(lab, f, scale=(max(g * (1 + 0.06 * math.sin(t * 5)), 0.001),) * 3)

    top = V(fx, fy, fz + stem_h)
    mid = V(fx, fy, fz + 1.4)
    return {
        "intro": [(24, (0.4, -4.8, gz + 2.0), (0.2, 3.0, gz + 2.2), (0.2, -4.2, gz + 2.0), (0.2, 2.6, gz + 2.0))],
        "ladybug": [
            (26, mid + V(0.4, -3.6, -0.6), mid + V(0, 0, -0.6), mid + V(0.2, -3.4, 1.0), mid + V(0, 0, 1.0)),
            (24, mid + V(-0.3, -4.2, -0.6), mid + V(0, 0, -0.4), mid + V(-0.1, -4.0, 0.9), mid + V(0, 0, 0.9)),
        ],
        "wind": [(24, top + V(-0.4, -4.6, -0.3), top + V(-0.8, 0, -0.2), top + V(-1.0, -4.4, -0.1), top + V(-1.6, 0, 0.1))],
        "sun": [
            (24, top + V(0.3, -4.6, -0.6), top + V(0.8, 2.0, 1.0), top + V(0.1, -4.2, -0.6), top + V(0.3, 0.0, -0.2)),
        ],
        "bee": [
            (26, top + V(0.2, -4.4, 0.0), top + V(0, 0, 0.1), top + V(0.0, -4.0, 0.0), top + V(0, 0, 0.1)),
            (24, top + V(-0.4, -4.8, -0.2), top + V(0, 0, -0.3), top + V(-0.1, -4.4, -0.2), top + V(0, 0, -0.3)),
        ],
        "rain": [(24, top + V(0.5, -4.6, -0.2), top + V(0.3, 0, -0.6), top + V(0.3, -4.2, -0.4), top + V(0.4, 0, -1.2))],
        "end": [(24, top + V(0.2, -4.8, -0.4), top + V(0, 0, -0.4), top + V(0.2, -5.6, -0.2), top + V(0, 0.6, -0.4))],
    }


def opposites_song(ctx, M, variant=None):
    """Two children and a pair of opposites popping up on each line."""
    kit.day_look(warm=True)
    land = Land(center=(0, 3, -29.5), radius=30, grass=(0.3, 0.62, 0.26))
    gz = land.z(0, 1.4)
    kit.clouds(ctx, ((-5, 20, 9, 1.4), (5, 22, 10.5, 1.6)), color=(1, 1, 1), glow=(1, 0.95, 0.9), strength=0.2)
    kit.tree("op_tree1", (-3.8, 5.0, land.z(-3.8, 5.0) - 0.1), size=1.3, rnd=ctx.rnd)
    kit.tree("op_tree2", (3.9, 5.4, land.z(3.9, 5.4) - 0.1), size=1.2, rnd=ctx.rnd)
    kit.house("op_home", (0.6, 7.2, land.z(0.6, 7.2) - 0.1), wall=(1.0, 0.92, 0.8), roof=(0.4, 0.6, 0.9), size=1.3)
    kit.fence("op_fence", (-5, 4.4), (5, 4.6), 14, land)
    kit.flowers(land, ctx, n=40, area_xy=(-4.5, 4.5, -0.5, 4.0), avoid=((0, 1.3, 1.8),))
    L = [ctx.line(i) for i in range(6)]
    S = ctx.spans
    girl = Child("op_girl", (-1.35, 1.6, land.z(-1.35, 1.6)), ctx, M, outfit=(0.95, 0.45, 0.6), dots=(1, 1, 1), hair="pigtails",
                 dress=True, rot_z=math.radians(15), blink_off=0.4)
    boy = Child("op_boy", (1.35, 1.6, land.z(1.35, 1.6)), ctx, M, outfit=(0.3, 0.6, 0.95), dots=(1, 0.9, 0.3), hair="short",
                hair_col=(0.2, 0.12, 0.06), rot_z=math.radians(-15), blink_off=1.2)
    stage = V(0, 1.2, gz)

    def pop(name):
        return kit.empty(name, tuple(stage))

    # line 0: a big ball and a small ball
    g0 = pop("op_g0")
    kit.sphere("op_bigball", (-0.45, 0, 0.55), 0.55, kit.mat("op_red", (0.95, 0.2, 0.2), 0.3, coat=0.7), parent=g0)
    kit.sphere("op_smallball", (0.55, 0, 0.18), 0.18, kit.mat("op_blue", (0.25, 0.5, 1.0), 0.3, coat=0.7), parent=g0)
    # line 1: a happy face and a silly frowning face
    g1 = pop("op_g1")
    fm = kit.mat("op_faceball", (1.0, 0.85, 0.25), 0.4, coat=0.4)
    hb = kit.sphere("op_happy", (-0.5, 0, 0.9), 0.42, fm, parent=g1, seg=32, rings=16)
    sb = kit.sphere("op_sad", (0.5, 0, 0.9), 0.42, fm, parent=g1, seg=32, rings=16)
    happy = kit.Face(hb, kit.sphere_front(1.0), M, 0.32, 0.15, (0.13, 0.19), -0.32, 0.3, cheek=(0.6, -0.15), cheek_size=0.15,
                     smile=0.1, line=0.05, name="op_hf")
    sad = kit.Face(sb, kit.sphere_front(1.0), M, 0.32, 0.15, (0.13, 0.19), -0.42, 0.26, cheek=(0.6, -0.15), cheek_size=0.15,
                   smile=-0.1, line=0.05, name="op_sf")
    # line 2: a fast puppy and a slow snail
    pup = Puppy("op_pup", tuple(stage), ctx, M, scale=0.5, rot_z=math.radians(-90))
    snail = kit.empty("op_snail", tuple(stage))
    kit.sphere("op_snail_body", (0, 0, 0.1), (0.4, 0.14, 0.1), kit.mat("op_snail", (0.6, 0.85, 0.5), 0.5), parent=snail, seg=20, rings=10)
    shell = kit.torus("op_shell", (0.08, 0, 0.32), 0.18, 0.1, kit.mat("op_shellm", (0.85, 0.5, 0.3), 0.4, coat=0.5), parent=snail,
                      rot=(math.radians(90), 0, 0))
    kit.sphere("op_shell_c", (0.08, 0, 0.32), (0.2, 0.18, 0.2), kit.mat("op_shellm", (0.85, 0.5, 0.3), 0.4, coat=0.5), parent=snail,
               seg=20, rings=10)
    snh = kit.sphere("op_snail_head", (-0.35, -0.02, 0.22), 0.11, kit.mat("op_snail", (0.6, 0.85, 0.5), 0.5), parent=snail,
                     seg=16, rings=8)
    kit.Face(snh, kit.sphere_front(1.0), M, 0.35, 0.1, (0.18, 0.25), -0.35, 0.3, cheek=(0.62, -0.15), cheek_size=0.18, smile=0.1,
             line=0.07, name="op_snf")
    # line 3: a traffic light
    g3 = pop("op_g3")
    pole = kit.mat("op_pole", (0.25, 0.25, 0.3), 0.4, metal=0.5)
    kit.cylinder("op_pole", (0, 0.1, 0.8), 0.05, 1.6, pole, parent=g3, seg=12)
    kit.box("op_lights", (0, 0, 1.75), (0.42, 0.3, 1.0), kit.mat("op_box", (0.15, 0.15, 0.18), 0.5), parent=g3, bevel=0.06)
    red_on = kit.mat("op_red_on", (1.0, 0.15, 0.1), 0.2, emit=(1.0, 0.1, 0.05), strength=3.0)
    grn_on = kit.mat("op_grn_on", (0.2, 1.0, 0.3), 0.2, emit=(0.1, 1.0, 0.25), strength=3.0)
    dim = kit.mat("op_dim", (0.25, 0.25, 0.25), 0.4)
    red_l = kit.sphere("op_red_l", (0, -0.16, 2.0), 0.12, red_on, parent=g3, seg=16, rings=8)
    red_d = kit.sphere("op_red_d", (0, -0.155, 2.0), 0.119, dim, parent=g3, seg=16, rings=8)
    kit.sphere("op_amb_l", (0, -0.16, 1.75), 0.12, dim, parent=g3, seg=16, rings=8)
    grn_l = kit.sphere("op_grn_l", (0, -0.16, 1.5), 0.12, grn_on, parent=g3, seg=16, rings=8)
    grn_d = kit.sphere("op_grn_d", (0, -0.155, 1.5), 0.119, dim, parent=g3, seg=16, rings=8)
    # line 4: a hot sun and a cold ice cube
    g4 = pop("op_g4")
    hs = kit.sphere("op_hot", (-0.55, 0, 0.95), 0.42, kit.mat("op_hot", (1.0, 0.65, 0.15), 0.3, emit=(1.0, 0.55, 0.1), strength=0.8),
                    parent=g4, seg=32, rings=16)
    kit.Face(hs, kit.sphere_front(1.0), M, 0.32, 0.15, (0.13, 0.19), -0.32, 0.3, cheek=(0.6, -0.15), cheek_size=0.15,
             smile=0.1, line=0.05, name="op_hotf")
    ice = kit.box("op_ice", (0.55, 0, 0.45), (0.7, 0.7, 0.7), kit.mat("op_ice", (0.7, 0.9, 1.0), 0.05, coat=1.0, sss=0.3),
                  parent=g4, bevel=0.1)
    kit.Face(ice, lambda x, z: -0.5, M, 0.15, 0.1, (0.06, 0.09), -0.15, 0.13, cheek=(0.28, -0.07), cheek_size=0.07,
             smile=0.05, line=0.025, name="op_icef")
    groups = [g0, g1, None, g3, g4]
    words = ["BIG & SMALL", "HAPPY & SAD", "FAST & SLOW", "STOP & GO", "HOT & COLD", "OPPOSITES!"]
    cols = [(0.95, 0.25, 0.25), (1.0, 0.7, 0.1), (0.5, 0.35, 0.2), (0.15, 0.7, 0.3), (0.3, 0.6, 1.0), (0.85, 0.35, 0.85)]
    labels = [_letter(f"op_lbl{k}", w, (0, 0.5, gz + 2.7), 0.36, kit.mat(f"op_lbl{k}", c, 0.4, emit=c, strength=0.6))
              for k, (w, c) in enumerate(zip(words, cols))]
    for ch in (girl, boy):
        ch.wave_win = [(L[5] - 0.2, ctx.dur, 0), (L[5] - 0.2, ctx.dur, 1)]

    def win(k):
        return window(t_now[0], L[k] - 0.25, (L[k + 1] if k + 1 < 6 else ctx.dur) - 0.25, 0.25)

    t_now = [0.0]
    halves = lambda k: (L[k] + ((L[k + 1] if k + 1 < 6 else ctx.dur) - L[k]) / 2)

    def kid(ch):
        def _f(f, t):
            # up and down (line 0, second half), high and low (line 2, second half)
            up = window(t, halves(0) - 0.1, halves(0) + 0.9, 0.2) + window(t, halves(2) - 0.1, halves(2) + 0.9, 0.2)
            down = window(t, halves(0) + 0.9, L[1] - 0.2, 0.2) + window(t, halves(2) + 0.9, L[3] - 0.2, 0.2)
            key(ch.root, f, location=ch.base + V(0, 0, 0.45 * up - 0.25 * down))
            key(ch.root, f, scale=(1.0, 1.0, 1.0 - 0.25 * down))
            if up > 0.01:
                for i, sh in enumerate(ch.arms):
                    sx = -1 if i == 0 else 1
                    key(sh, f, rotation_euler=(-0.2, -sx * (0.31 + 2.3 * up), 0))
        return _f

    girl.extra, boy.extra = kid(girl), kid(boy)

    @ctx.on
    def _props(f, t):
        t_now[0] = t
        for k, g in enumerate(groups):
            if g is None:
                continue
            w = win(k)
            key(g, f, scale=(max(w, 0.001),) * 3)
            key(g, f, location=stage + V(0, 0, 0.05 * abs(math.sin(math.pi * t / ctx.beat))))
        w0 = win(0)
        happy.animate(f, t, ctx.sing(t), 0.2)
        sad.animate(f, t, 0.0, 0.9)
        # puppy dashes back and forth; snail creeps
        w2 = win(2)
        px = -1.6 + 3.2 * ((t * 0.9) % 1.0)
        key(pup.root, f, location=stage + V(px, -0.5, 0.1 * abs(math.sin(t * 14))))
        key(pup.root, f, scale=(max(0.5 * w2, 0.001),) * 3)
        key(snail, f, location=stage + V(0.6 - 0.25 * (t - L[2]) / 4.0, 0.3, 0))
        key(snail, f, scale=(max(1.4 * w2, 0.001),) * 3)
        go = smooth((t - (L[3] + 2.0)) / 0.3)
        key(red_l, f, scale=(max(0.12 * (1 - go), 0.0005),) * 3)
        key(red_d, f, scale=(max(0.119 * go, 0.0005),) * 3)
        key(grn_l, f, scale=(max(0.12 * go, 0.0005),) * 3)
        key(grn_d, f, scale=(max(0.119 * (1 - go), 0.0005),) * 3)
        for k, lab in enumerate(labels):
            g = win(k)
            key(lab, f, scale=(max(g * (1 + 0.06 * math.sin(t * 5)), 0.001),) * 3)

    c = V(0, 1.3, gz + 1.1)
    return {
        "intro": [(24, (0.0, -5.0, gz + 2.2), (0, 2.6, gz + 1.4), (0.0, -4.4, gz + 2.0), (0, 2.2, gz + 1.3))],
        "big": [(24, c + V(0.3, -4.6, 0.6), c + V(0, 0, 0.1), c + V(0.1, -4.3, 0.6), c + V(0, 0, 0.1))],
        "happy": [(26, c + V(-0.3, -4.0, 0.5), c + V(0, 0, 0.2), c + V(-0.1, -3.7, 0.4), c + V(0, 0, 0.2))],
        "fast": [(24, c + V(0.2, -4.6, 0.7), c + V(0, 0, 0.0), c + V(0.0, -4.3, 0.6), c + V(0, 0, 0.0))],
        "stop": [(26, c + V(0.4, -4.0, 0.6), c + V(0, 0, 0.5), c + V(0.2, -3.7, 0.6), c + V(0, 0, 0.5))],
        "hot": [(26, c + V(-0.3, -4.2, 0.5), c + V(0, 0, 0.1), c + V(-0.1, -3.9, 0.5), c + V(0, 0, 0.1))],
        "all": [(24, c + V(0.0, -4.8, 0.7), c + V(0, 0, 0.2), c + V(0.0, -5.6, 1.0), c + V(0, 0.4, 0.3))],
        "end": [(24, c + V(0.0, -5.6, 1.0), c + V(0, 0.4, 0.3), c + V(0.0, -6.4, 1.3), c + V(0, 0.8, 0.4))],
    }


SETS = {
    "opposites-song": (opposites_song, None),
    "garden-bugs-song": (garden_bugs, None),
    "goodnight-song": (goodnight_song, None),
    "zoo-song": (zoo_song, None),
    "brush-teeth-song": (brush_teeth, None),
    "ocean-song": (ocean_song, None),
    "wash-hands-song": (wash_hands, None),
    "fruits-song": (fruits_song, None),
    "days-of-the-week": (days_train, None),
    "body-parts-song": (body_parts, None),
    "vehicles-song": (vehicles_song, None),
    "weather-song": (weather_song, None),
    "farmer-in-the-dell": (farmer_dell, None),
    "twinkle": (twinkle, None),
    "baa-baa": (baa_baa, None),
    "mary-lamb": (mary_lamb, None),
    "row-boat": (row_boat, None),
    "hot-cross-buns": (hot_cross_buns, None),
    "london-bridge": (london_bridge, None),
    "itsy-bitsy-spider": (itsy_bitsy, None),
    "are-you-sleeping": (are_you_sleeping, None),
    "rain-rain-go-away": (rain_rain, None),
    "abc-song": (abc_song, None),
    "counting-ducks": (counting_ducks, None),
    "colours-song": (colours_song, None),
    "animal-sounds": (animal_sounds, None),
    "shapes-song": (shapes_song, None),
    "this-old-man": (this_old_man, None),
}
for _a in ("cow", "pig", "duck", "sheep", "horse"):
    SETS[f"old-macdonald-{_a}"] = (old_macdonald, _a)
