"""Gemeinsame Bausteine für die gerenderten Grafiken. 1 Blender-Einheit = 10 Spieleinheiten.
Blick entlang +Y, x zeigt zum Gegner, z ist oben."""
import bpy, bmesh, math, random, os
from mathutils import Vector, Matrix, noise

PX = 25  # Bildpunkte je Blender-Einheit (2,5 je Spieleinheit)

def reset(samples=48):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s = bpy.context.scene
    s.render.engine = "CYCLES"
    s.cycles.device = "CPU"
    s.cycles.samples = samples
    s.cycles.use_adaptive_sampling = True
    s.cycles.adaptive_threshold = 0.03
    s.cycles.use_denoising = True
    s.cycles.max_bounces = 5
    s.render.film_transparent = True
    s.render.image_settings.file_format = "PNG"
    s.render.image_settings.color_mode = "RGBA"
    s.view_settings.view_transform = "AgX"
    s.view_settings.look = "AgX - Medium High Contrast"
    return s

def link(o):
    bpy.context.scene.collection.objects.link(o); return o

def lights(key=4.2, key_dir=(0.75, -0.75, -0.0), sky=0.75, warm=(1.0, 0.86, 0.68), cool=(0.50, 0.60, 0.74)):
    """Warmes Hauptlicht von der Bildmitte (+x), kühles Himmelslicht. So passt die Spiegelung zur Gegenseite."""
    w = bpy.data.worlds.new("w"); bpy.context.scene.world = w; w.use_nodes = True
    n = w.node_tree.nodes; l = w.node_tree.links
    bg = n.get("Background") or n.new("ShaderNodeBackground")
    out = n.get("World Output") or n.new("ShaderNodeOutputWorld")
    l.new(bg.outputs[0], out.inputs[0])
    tc = n.new("ShaderNodeTexCoord"); sep = n.new("ShaderNodeSeparateXYZ"); r = n.new("ShaderNodeValToRGB")
    l.new(tc.outputs["Generated"], sep.inputs[0]); l.new(sep.outputs[2], r.inputs[0])
    r.color_ramp.elements[0].color = (0.10, 0.10, 0.10, 1); r.color_ramp.elements[0].position = 0.0
    r.color_ramp.elements[1].color = (*cool, 1); r.color_ramp.elements[1].position = 0.6
    l.new(r.outputs[0], bg.inputs[0]); bg.inputs[1].default_value = sky
    d = bpy.data.lights.new("key", "SUN"); d.energy = key; d.angle = 0.06; d.color = warm
    o = link(bpy.data.objects.new("key", d))
    o.rotation_euler = Vector((-0.80, 0.62, -0.62)).to_track_quat("-Z", "Y").to_euler()

def camera(x0, x1, z0, z1, px=PX, tilt=7.0):
    s = bpy.context.scene
    c = bpy.data.cameras.new("c"); c.type = "ORTHO"; c.clip_end = 2000
    w, h = x1 - x0, z1 - z0
    c.ortho_scale = max(w, h)
    o = link(bpy.data.objects.new("c", c))
    t = math.radians(tilt)
    mid = Vector(((x0 + x1) / 2, 0, 0))
    up = Vector((0, math.sin(t), math.cos(t))); fwd = Vector((0, math.cos(t), -math.sin(t)))
    o.location = mid + up * ((z0 + z1) / 2) - fwd * 400
    o.rotation_euler = fwd.to_track_quat("-Z", "Y").to_euler()
    s.camera = o
    s.render.resolution_x = round(w * px); s.render.resolution_y = round(h * px); s.render.resolution_percentage = 100

def render(path):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    bpy.context.scene.render.filepath = path
    bpy.ops.render.render(write_still=True)
    print("OK", path, flush=True)

# ---------------------------------------------------------------- Material
class M:
    """Kleine Hilfe zum Verdrahten von Shaderknoten."""
    def __init__(s, name):
        s.m = bpy.data.materials.new(name); s.m.use_nodes = True
        s.n = s.m.node_tree.nodes; s.l = s.m.node_tree.links
        s.p = next(x for x in s.n if x.type == "BSDF_PRINCIPLED")
    def new(s, t, **k):
        x = s.n.new(t)
        for a, b in k.items(): setattr(x, a, b)
        return x
    def noise(s, scale, detail=6, rough=0.6, vec=None, dist=0.0):
        x = s.new("ShaderNodeTexNoise"); x.inputs["Scale"].default_value = scale; x.inputs["Detail"].default_value = detail
        x.inputs["Roughness"].default_value = rough; x.inputs["Distortion"].default_value = dist
        if vec: s.l.new(vec, x.inputs["Vector"])
        return x.outputs[0]
    def ramp(s, src, stops):
        r = s.new("ShaderNodeValToRGB"); e = r.color_ramp.elements
        while len(e) < len(stops): e.new(0.5)
        for k, (p, c) in zip(e, stops):
            k.position = p; k.color = (*c, 1) if isinstance(c, tuple) else (c, c, c, 1)
        s.l.new(src, r.inputs[0]); return r.outputs[0]
    def mix(s, a, b, f, mode="MIX"):
        x = s.new("ShaderNodeMix", data_type="RGBA", blend_type=mode)
        for v, i in ((f, 0), (a, 6), (b, 7)):
            if isinstance(v, (int, float)): x.inputs[i].default_value = v
            elif isinstance(v, tuple): x.inputs[i].default_value = (*v, 1)
            else: s.l.new(v, x.inputs[i])
        return x.outputs[2]
    def math(s, op, a, b=0.0):
        x = s.new("ShaderNodeMath", operation=op)
        for i, v in enumerate((a, b)):
            if isinstance(v, (int, float)): x.inputs[i].default_value = v
            else: s.l.new(v, x.inputs[i])
        return x.outputs[0]
    def coord(s, kind="Object", scale=None):
        t = s.new("ShaderNodeTexCoord").outputs[kind]
        if not scale: return t
        m = s.new("ShaderNodeMapping"); m.inputs["Scale"].default_value = scale; s.l.new(t, m.inputs[0]); return m.outputs[0]
    def bump(s, h, strength, dist, prev=None):
        b = s.new("ShaderNodeBump"); b.inputs["Strength"].default_value = strength; b.inputs["Distance"].default_value = dist
        s.l.new(h, b.inputs["Height"])
        if prev: s.l.new(prev, b.inputs["Normal"])
        return b.outputs[0]
    def up(s):
        x = s.new("ShaderNodeSeparateXYZ"); s.l.new(s.new("ShaderNodeNewGeometry").outputs["Normal"], x.inputs[0]); return x.outputs[2]
    def island(s): return s.new("ShaderNodeNewGeometry").outputs["Random Per Island"]
    def ao(s, d=0.8):
        a = s.new("ShaderNodeAmbientOcclusion"); a.inputs["Distance"].default_value = d; a.samples = 4; return a.outputs["AO"]
    def done(s, col, rough=0.85, normal=None, metal=0.0):
        if isinstance(col, tuple): s.p.inputs["Base Color"].default_value = (*col, 1)
        else: s.l.new(col, s.p.inputs["Base Color"])
        if isinstance(rough, (int, float)): s.p.inputs["Roughness"].default_value = rough
        else: s.l.new(rough, s.p.inputs["Roughness"])
        s.p.inputs["Metallic"].default_value = metal
        if normal: s.l.new(normal, s.p.inputs["Normal"])
        return s.m

def stone(name, light=(0.40, 0.385, 0.35), dark=(0.17, 0.165, 0.155), bw=1.15, bh=0.52, moss=0.5, soot=0.0, bricks=True):
    m = M(name); obj = m.coord()
    n1 = m.noise(0.35, 5, 0.6, obj); n2 = m.noise(2.2, 8, 0.7, obj); n3 = m.noise(9.0, 6, 0.75, obj)
    streak = m.noise(1.0, 5, 0.6, m.coord("Object", (1.6, 1.6, 0.14)))
    if bricks:
        b = m.new("ShaderNodeTexBrick"); uv = m.coord("UV")
        w = m.new("ShaderNodeVectorMath", operation="ADD")
        nn = m.new("ShaderNodeTexNoise"); nn.inputs["Scale"].default_value = 0.9; m.l.new(uv, nn.inputs["Vector"])
        sc = m.new("ShaderNodeVectorMath", operation="SCALE"); sc.inputs["Scale"].default_value = 0.22; m.l.new(nn.outputs["Color"], sc.inputs[0])
        m.l.new(uv, w.inputs[0]); m.l.new(sc.outputs[0], w.inputs[1]); m.l.new(w.outputs[0], b.inputs["Vector"])
        b.inputs["Scale"].default_value = 1.0; b.inputs["Brick Width"].default_value = bw; b.inputs["Row Height"].default_value = bh
        b.inputs["Mortar Size"].default_value = 0.035; b.inputs["Mortar Smooth"].default_value = 0.6; b.inputs["Bias"].default_value = 0.0
        b.offset = 0.47; b.squash = 0.72; b.squash_frequency = 3
        b.inputs["Color1"].default_value = (0, 0, 0, 1); b.inputs["Color2"].default_value = (1, 1, 1, 1); b.inputs["Mortar"].default_value = (0.5, 0.5, 0.5, 1)
        tone, mortar = b.outputs["Color"], b.outputs["Fac"]
    else:
        tone, mortar = m.island(), None
    col = m.mix(dark, light, m.ramp(n2, [(0.25, 0.0), (0.72, 1.0)]))
    col = m.mix(col, m.mix(col, (1.35, 1.27, 1.12), 1.0, "MULTIPLY"), tone)
    col = m.mix(col, m.mix(col, (0.62, 0.64, 0.68), 1.0, "MULTIPLY"), m.ramp(n1, [(0.42, 0.0), (0.66, 1.0)]))
    col = m.mix(col, (0.06, 0.06, 0.055), m.ramp(streak, [(0.5, 0.0), (0.78, 0.62)]))
    if mortar: col = m.mix(col, (0.055, 0.05, 0.045), m.math("MULTIPLY", mortar, 0.75))
    if moss > 0:
        z = m.new("ShaderNodeSeparateXYZ"); g = m.new("ShaderNodeNewGeometry"); m.l.new(g.outputs["Position"], z.inputs[0])
        low = m.ramp(m.math("MULTIPLY", z.outputs[2], 0.1), [(0.0, 1.0), (0.75, 0.0)])
        mask = m.math("MULTIPLY", m.ramp(m.noise(0.9, 8, 0.75, obj), [(0.47, 0.0), (0.62, 1.0)]), m.math("ADD", m.math("MULTIPLY", low, 0.8), m.math("MULTIPLY", m.ramp(m.up(), [(0.3, 0.0), (0.8, 1.0)]), 0.7)))
        col = m.mix(col, m.mix((0.055, 0.075, 0.022), (0.15, 0.155, 0.05), n3), m.math("MULTIPLY", mask, moss))
    col = m.mix((0.03, 0.028, 0.026), col, m.ramp(m.ao(1.3), [(0.12, 0.0), (0.72, 1.0)]))
    if soot > 0: col = m.mix(col, (0.012, 0.011, 0.01), m.math("MULTIPLY", m.ramp(m.noise(0.16, 4, 0.6, obj), [(0.47, 0.0), (0.62, 1.0)]), soot))
    nr = m.bump(n3, 0.55, 0.07); nr = m.bump(n2, 0.6, 0.16, nr)
    if mortar:
        nr = m.bump(m.math("SUBTRACT", 1.0, mortar), 0.9, 0.11, nr); nr = m.bump(tone, 0.55, 0.1, nr)
    return m.done(col, 0.9, nr)

def wood(name, a=(0.21, 0.135, 0.075), b=(0.065, 0.04, 0.024), burnt=False):
    m = M(name); o = m.coord()
    n = m.noise(3.0, 8, 0.7, o); fib = m.noise(1.6, 6, 0.7, m.coord("Generated", (3, 3, 26)))
    if burnt: a, b = (0.03, 0.026, 0.023), (0.006, 0.005, 0.005)
    c = m.mix(b, a, m.ramp(fib, [(0.3, 0.0), (0.7, 1.0)]))
    c = m.mix(c, m.mix(c, (0.5, 0.52, 0.55), 1.0, "MULTIPLY"), m.island())
    c = m.mix((0.012, 0.009, 0.007), c, m.ramp(m.ao(0.5), [(0.1, 0.0), (0.7, 1.0)]))
    return m.done(c, 0.8, m.bump(n, 0.5, 0.05, m.bump(fib, 0.6, 0.05)))

def tiles(name, a, b):
    m = M(name); i = m.island(); o = m.coord()
    c = m.mix(a, b, i); c = m.mix(c, (0.035, 0.032, 0.03), m.ramp(m.noise(1.1, 7, 0.7, o), [(0.45, 0.0), (0.75, 0.75)]))
    c = m.mix(c, (0.10, 0.115, 0.04), m.ramp(m.noise(0.7, 6, 0.75, o), [(0.55, 0.0), (0.68, 0.6)]))
    return m.done(c, 0.62, m.bump(m.noise(6, 5, 0.7, o), 0.5, 0.05))

def plain(name, col, rough=0.6, metal=0.0, grain=0.4, scale=8.0):
    m = M(name); n = m.noise(scale, 6, 0.7, m.coord())
    c = m.mix(tuple(x * 0.45 for x in col), col, m.ramp(n, [(0.25, 0.0), (0.65, 1.0)]))
    c = m.mix(tuple(x * 0.15 for x in col), c, m.ramp(m.ao(0.35), [(0.05, 0.0), (0.7, 1.0)]))
    return m.done(c, m.ramp(n, [(0.2, min(1, rough + 0.2)), (0.8, rough)]), m.bump(n, grain, 0.03), metal)

def glow(name, col, power):
    m = M(name); m.p.inputs["Emission Color"].default_value = (*col, 1); m.p.inputs["Emission Strength"].default_value = power
    return m.done((0, 0, 0), 1.0)

# ---------------------------------------------------------------- Formen
def mesh(name, v, f, mat, smooth=False, uv=None):
    me = bpy.data.meshes.new(name); me.from_pydata(v, [], f); me.materials.append(mat)
    if uv:
        l = me.uv_layers.new(name="UV")
        for p in me.polygons:
            for k, li in zip(uv[p.index], p.loop_indices): l.data[li].uv = k
    if smooth: me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
    me.update(); return link(bpy.data.objects.new(name, me))

class Kit:
    """Sammelt viele kleine Quader in einem Netz."""
    def __init__(s, name, mat, bevel=0.03): s.v, s.f, s.name, s.mat, s.bevel = [], [], name, mat, bevel
    def box(s, c, size, rot=None, jit=0.0, rng=random):
        b = len(s.v); r = rot or Matrix.Identity(3); c = Vector(c)
        for x in (-.5, .5):
            for y in (-.5, .5):
                for z in (-.5, .5):
                    s.v.append(c + r @ Vector((x * size[0] + rng.uniform(-jit, jit), y * size[1] + rng.uniform(-jit, jit), z * size[2] + rng.uniform(-jit, jit))))
        s.f += [tuple(b + i for i in q) for q in ((0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3))]
    def beam(s, a, b, w, h=None):
        a, b = Vector(a), Vector(b); d = b - a
        s.box((a + b) / 2, (w, h or w, d.length), d.to_track_quat("Z", "Y").to_matrix(), 0.02)
    def build(s):
        if not s.v: return None
        o = mesh(s.name, s.v, s.f, s.mat)
        if s.bevel: 
            m = o.modifiers.new("b", "BEVEL"); m.width = s.bevel; m.segments = 2
        return o

def outline(kind, r, n=96):
    """Grundriss als dichte Punktliste, gegen den Uhrzeigersinn."""
    if kind == "rund": return [(r * math.cos(i * math.tau / n), r * math.sin(i * math.tau / n)) for i in range(n)]
    if isinstance(kind, tuple): cs = [(kind[0], -kind[1]), (kind[0], kind[1]), (-kind[0], kind[1]), (-kind[0], -kind[1])]
    else: cs = [(r * math.cos((i + .5) * math.tau / kind), r * math.sin((i + .5) * math.tau / kind)) for i in range(kind)]
    per = max(2, n // len(cs)); out = []
    for i, a in enumerate(cs):
        b = cs[(i + 1) % len(cs)]
        out += [(a[0] + (b[0] - a[0]) * k / per, a[1] + (b[1] - a[1]) * k / per) for k in range(per)]
    return out

def inset(pts, d):
    r = sum(math.hypot(*p) for p in pts) / len(pts)
    mx, my = max(p[0] for p in pts), max(p[1] for p in pts)
    return [(p[0] * (1 - d / mx), p[1] * (1 - d / my)) for p in pts]

def tube(name, at, pts, z0, z1, wall, mat, batter=0.0, rough=0.09, seed=0, dz=0.52, gone=None, core=None):
    """Hohler Mauerkörper mit echter Wandstärke; UV = (Umfang, Höhe) für das Mauerwerk.
    gone(p) lässt einzelne Steine weg, die Bruchkante zeigt dann das Mauerinnere (core)."""
    n = len(pts); inn = inset(pts, wall); k = max(2, round((z1 - z0) / dz)); zs = [z0 + (z1 - z0) * i / k for i in range(k + 1)]
    arc = [0.0]
    for i in range(n): arc.append(arc[-1] + math.dist(pts[i], pts[(i + 1) % n]))
    v = []
    for ring, front in ((pts, True), (inn, False)):
        for z in zs:
            s = 1 + batter * max(0.0, (z1 - z) / (z1 - z0)) ** 2.2 if front else 1
            for x, y in ring:
                q = Vector((x + at[0] + seed * 13.1, y + at[1], z)); l = math.hypot(x, y) or 1
                d = (noise.noise(q * 0.5) * 1.3 + noise.noise(q * 1.7) * 0.7) * rough
                e = noise.noise(q * 5.1) * 0.13 if gone else 0
                v.append((x * s + x / l * d + e, y * s + y / l * d, z + e * 0.6))
    m = len(zs); idx = lambda r, j, i: r * m * n + j * n + i % n
    here = [[not (gone and gone(Vector((at[0] + pts[(i + (j % 2) * 2) % n][0] * .92, at[1] + pts[(i + (j % 2) * 2) % n][1] * .92, (zs[j] + zs[j + 1]) / 2)))) for i in range(n)] for j in range(m - 1)]
    f, uv, mi = [], [], []
    def add(q, u, k=0): f.append(q); uv.append(u); mi.append(k)
    for j in range(m - 1):
        for i in range(n):
            if not here[j][i]: continue
            u = ((arc[i], zs[j]), (arc[i + 1], zs[j]), (arc[i + 1], zs[j + 1]), (arc[i], zs[j + 1]))
            add((idx(0, j, i), idx(0, j, i + 1), idx(0, j + 1, i + 1), idx(0, j + 1, i)), u)
            add((idx(1, j, i + 1), idx(1, j, i), idx(1, j + 1, i), idx(1, j + 1, i + 1)), (u[1], u[0], u[3], u[2]))
            if not here[j][i - 1]: add((idx(0, j, i), idx(0, j + 1, i), idx(1, j + 1, i), idx(1, j, i)), u, 1)
            if not here[j][(i + 1) % n]: add((idx(0, j, i + 1), idx(1, j, i + 1), idx(1, j + 1, i + 1), idx(0, j + 1, i + 1)), u, 1)
            if j == m - 2 or not here[j + 1][i]: add((idx(0, j + 1, i), idx(0, j + 1, i + 1), idx(1, j + 1, i + 1), idx(1, j + 1, i)), u, 1)
            if j == 0 or not here[j - 1][i]: add((idx(0, j, i + 1), idx(0, j, i), idx(1, j, i), idx(1, j, i + 1)), u, 1)
    o = mesh(name, v, f, mat, False, uv); o.data.materials.append(core or mat)
    o.data.polygons.foreach_set("material_index", mi); o.location = (*at, 0); return o

def boulder(kit_v, kit_f, c, r, rng, flat=0.8, sub=2, cubic=0.5):
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=1.0)
    q = Vector((rng.uniform(-99, 99), rng.uniform(-99, 99), rng.uniform(-99, 99)))
    rot = Matrix.Rotation(rng.uniform(0, 6.3), 3, Vector((rng.uniform(-1, 1), rng.uniform(-1, 1), rng.uniform(-1, 1))).normalized())
    b = len(kit_v)
    for x in bm.verts:
        p = x.co.copy(); mx = max(abs(p.x), abs(p.y), abs(p.z)); p = p.lerp(p / mx * 0.85, cubic)
        p *= 1 + 0.34 * noise.noise(p * 1.1 + q) + 0.14 * noise.noise(p * 3 + q)
        p = rot @ Vector((p.x, p.y * 0.9, p.z * flat)); kit_v.append(Vector(c) + p * r)
    for x in bm.faces: kit_f.append(tuple(b + y.index for y in x.verts))
    bm.free()
