"""Belagerungsgerät und Knöpfe in Einzelteilen. Aufruf: python geraet.py <katapult|balliste|knopf|geschosse> <zielordner>"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *
what, out = sys.argv[1], sys.argv[2]
def start(sky=.85, key=4.0): reset(56); lights(key, sky=sky)
def mats():
    return dict(w=wood("holz", (0.19, 0.118, 0.062), (0.05, 0.03, 0.018)), w2=wood("holzhell", (0.27, 0.175, 0.095), (0.08, 0.05, 0.028)), i=plain("eisen", (0.13, 0.13, 0.135), .5, .9, .5, 9), r=plain("seil", (0.30, 0.235, 0.14), .9, 0, .8, 16), b=plain("messing", (0.36, 0.23, 0.07), .4, 1., .4, 9), s=stone("stein", (0.34, 0.32, 0.29), (0.10, 0.095, 0.09), bricks=False, moss=0), l=plain("leder", (0.10, 0.055, 0.028), .6, 0, .5, 12), st=plain("stahl", (0.40, 0.41, 0.43), .3, 1., .3, 10))
def ring(c, r, w, h, mat, n=64, sect=16):
    """Reif in der xz-Ebene."""
    v, f = [], []
    for i in range(n):
        a = i * math.tau / n
        for j in range(sect): b = j * math.tau / sect; q = r + w * math.cos(b); v.append((c[0] + q * math.cos(a), c[1] + h * math.sin(b), c[2] + q * math.sin(a)))
    for i in range(n):
        for j in range(sect): f.append((i * sect + j, i * sect + (j + 1) % sect, ((i + 1) % n) * sect + (j + 1) % sect, ((i + 1) % n) * sect + j))
    return mesh("reif", v, f, mat, True)
def disc(c, r, d, mat, n=64, dent=0.0):
    v, f = [], []; prof = [(r, d / 2), (r, -d / 2 + .06 * r), (r * .95, -d / 2)] + [(r * (.95 - .95 * k / 14), -d / 2) for k in range(1, 15)]
    for q, y in prof:
        for i in range(n):
            a = i * math.tau / n; x, z = q * math.cos(a), q * math.sin(a); v.append((c[0] + x, c[1] + y - dent * noise.noise(Vector((x * 1.4, 3, z * 1.4))), c[2] + z))
    for k in range(len(prof) - 1):
        for i in range(n): f.append((k * n + i, k * n + (i + 1) % n, (k + 1) * n + (i + 1) % n, (k + 1) * n + i))
    return mesh("scheibe", v, f, mat, True)
def bolt(a, b, m, th=.09, head=.26, fl=True):
    a, b = Vector(a), Vector(b); d = (b - a).normalized(); k = Kit("schaft", m["w2"], .01); k.beam(a, b, th); k.build(); n = d.cross(Vector((0, 1, 0))).normalized()
    p = [b - d * head * .3 + n * th, b - d * head * .3 - n * th, b + d * head * .1 + n * th * 1.5, b + d * head * .1 - n * th * 1.5, b + d * head * 2.0]; y = Vector((0, th * .9, 0)); mesh("spitze", [q - y * (1 if i < 4 else 0) for i, q in enumerate(p)] + [q + y * (1 if i < 4 else 0) for i, q in enumerate(p)], [(0, 1, 3, 2), (5, 7, 8, 6), (2, 3, 4), (7, 9, 8) if False else (8, 7, 9), (0, 2, 7, 5), (1, 6, 8, 3), (2, 4, 7), (3, 8, 4)], m["st"])
    if fl:
        fe = plain("feder", (0.42, 0.39, 0.33), .85, 0, .6, 14); R = d.to_track_quat("X", "Z").to_matrix(); g = Kit("federn", fe, 0)
        for s in (-1, 0, 1): g.box(a + d * .42, (.72, .02, .34), R @ Matrix.Rotation(s * 1.0, 3, "X"), .02)
        g.build()

if what == "katapult":
    # Gestell (Ursprung: Bodenmitte; vorn = +x). Drehpunkt des Arms bei (0.2, 1.55)
    start(); m = mats(); k = Kit("rahmen", m["w"], .045)
    for y in (-1.15, 1.15):
        k.box((0, y, .95), (6.2, .34, .46)); k.beam((-.9, y, 1.1), (.5, y, 3.75), .32); k.beam((2.3, y, 1.1), (.75, y, 3.75), .32); k.box((.62, y, 3.8), (.95, .4, .42))
        k.beam((-2.7, y, 1.05), (-1.0, y, 1.9), .2)
    for x in (-2.8, -1.3, 1.6, 2.85): k.box((x, 0, .95), (.34, 2.6, .34))
    k.box((.62, 0, 3.78), (.62, 2.5, .6)); k.build()
    p = Kit("polster", m["l"], .12); p.box((.36, 0, 3.72), (.42, 1.6, .85)); p.build()
    e = Kit("beschlag", m["i"], .02)
    for y in (-1.15, 1.15):
        for x in (-2.8, -1.3, 1.6, 2.85): e.box((x, y - .02, .95), (.42, .42, .16))
        e.box((.62, y, 3.8), (.24, .46, .5)); e.box((.2, y - .19, 1.55), (.75, .1, .75))
    for x in (-3.0, 2.95): e.box((x, -1.33, .95), (.12, .06, .5))
    e.build()
    for y in (-1.38, 1.38): ring((.2, y, 1.55), .30, .10, .12, m["r"]); ring((.2, y - .1, 1.55), .30, .05, .06, m["b"])
    r = Kit("buendel", m["r"], .03)
    for i in range(7): a = i * math.tau / 7; r.beam((.2 + .17 * math.cos(a), -1.3, 1.55 + .17 * math.sin(a)), (.2 + .17 * math.cos(a), 1.3, 1.55 + .17 * math.sin(a)), .15)
    r.build(); disc((-2.55, 0, 1.45), .32, 2.0, m["w2"]); ring((-2.55, -1.05, 1.45), .30, .05, .05, m["i"])
    w = Kit("winde", m["w2"], .02)
    for a in range(4): t = a * math.pi / 2 + .5; w.beam((-2.55, -1.45, 1.45), (-2.55 + .72 * math.cos(t), -1.45, 1.45 + .72 * math.sin(t)), .1)
    w.build()
    camera(-5, 5, -.5, 5.5, 60, 10); render(f"{out}/katapult_gestell.png")
    start(); m = mats(); ring((0, 0, 0), .80, .13, .17, m["w"]); ring((0, 0, 0), .93, .045, .19, m["i"]); disc((0, -.02, 0), .24, .5, m["w2"]); ring((0, -.25, 0), .20, .045, .05, m["i"]); k = Kit("speichen", m["w2"], .03)
    for i in range(8): a = i * math.tau / 8; k.beam((.18 * math.cos(a), 0, .18 * math.sin(a)), (.78 * math.cos(a), 0, .78 * math.sin(a)), .13)
    k.build(); camera(-1.1, 1.1, -1.1, 1.1, 60, 10); render(f"{out}/katapult_rad.png")
    for full in (1, 0):   # Arm zeigt nach -x, Drehpunkt im Ursprung
        start(); m = mats(); k = Kit("arm", m["w2"], .04); k.beam((.35, 0, 0), (-4.0, 0, 0), .34, .3); k.build(); e = Kit("ringe", m["r"], .02)
        for x in (-.9, -1.1, -2.2, -2.36, -3.3): e.box((x, 0, 0), (.12, .4, .43))
        e.build(); bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=28, v_segments=14, radius=.62); bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.z > .12], context="VERTS"); me = bpy.data.meshes.new("s"); bm.to_mesh(me); me.materials.append(m["i"]); o = link(bpy.data.objects.new("schale", me)); o.location = (-4.25, 0, .42); o.modifiers.new("d", "SOLIDIFY").thickness = .08
        if full: v, f = [], []; boulder(v, f, (-4.25, 0, .72), .52, random.Random(2), .95, 4, .25); mesh("last", v, f, m["s"])
        camera(-5.2, .8, -.8, 1.6, 60, 6); render(f"{out}/katapult_arm_{full}.png")

if what == "balliste":
    start(); m = mats(); k = Kit("fuss", m["w"], .04)
    for a in (-.75, .25, 2.2, 3.2, 4.3): k.beam((0, 0, 1.7), (1.35 * math.cos(a), .9 * math.sin(a), 0), .24)
    k.beam((0, 0, 1.0), (0, 0, 2.2), .42); k.build(); e = Kit("e", m["i"], .02); e.box((0, 0, 1.75), (.55, .55, .16)); e.box((0, 0, 2.2), (.6, .5, .3)); e.build(); camera(-2, 2, -.4, 3, 60, 8); render(f"{out}/balliste_fuss.png")
    for drawn in (0, 1):  # Schaft entlang +x, Drehpunkt im Ursprung, leicht zum Betrachter gedreht
        start(); m = mats(); R = Matrix.Rotation(-.42, 4, "Z"); k = Kit("schaft", m["w2"], .04); k.box((-.2, 0, 0), (5.2, .42, .4)); k.box((1.7, 0, .05), (.5, 1.7, .75)); k.build(); h = Kit("bogen", m["w"], .03); e = Kit("e", m["i"], .02); s_ = Kit("sehne", m["r"], 0); tipx = .55 if drawn else 1.15; n = 9
        for s in (-1, 1):
            pts = [Vector((1.75 + (tipx - 1.75) * (i / n) ** 1.7, s * (.6 + 2.15 * i / n), .1)) for i in range(n + 1)]
            for i in range(n): h.beam(pts[i], pts[i + 1] + (pts[i + 1] - pts[i]) * .1, .26 * (1 - .5 * i / n), .34 * (1 - .45 * i / n))
            e.box((1.7, s * .72, .05), (.62, .16, .86)); s_.beam(pts[-1], (-1.75 if drawn else 1.0, 0, .26), .055)
        h.build(); s_.build(); e.box((-2.3, 0, .05), (.3, .55, .5)); e.box((2.25, 0, 0), (.25, .5, .46)); e.box((-1.8 if drawn else .9, 0, .28), (.3, .3, .22)); e.build(); disc((-2.2, -.4, .05), .3, .18, m["w"])
        if drawn: bolt((-1.65, 0, .34), (2.7, 0, .34), m, .12, .24)
        for o in list(bpy.context.scene.objects):
            if o.type == "MESH": o.matrix_world = R @ o.matrix_world
        camera(-3.6, 4.0, -1.7, 1.9, 60, 14); render(f"{out}/balliste_{drawn}.png")

if what == "geschosse":
    start(); m = mats(); bolt((-1.7, 0, 0), (1.3, 0, 0), m, .10, .24); camera(-2.1, 2.1, -.6, .6, 40, 0); render(f"{out}/bolzen.png")
    start(); m = mats(); bolt((-1.1, 0, 0), (.95, 0, 0), m, .055, .14); camera(-1.4, 1.4, -.4, .4, 40, 0); render(f"{out}/pfeil.png")
    start(); m = mats(); v, f = [], []; boulder(v, f, (0, 0, 0), .8, random.Random(2), .95, 4, .25); mesh("s", v, f, m["s"]); camera(-1, 1, -1, 1, 50, 0); render(f"{out}/stein.png")

if what == "knopf":
    P = 128
    for name, col in (("bereit", (0.50, 0.33, 0.09)), ("laden", (0.17, 0.175, 0.185))):
        start(.8, 4.4); mt = plain("m", col, .34, 1., .55, 5); ring((0, 0, 0), .86, .115, .16, mt); ring((0, -.03, 0), .715, .028, .06, mt)
        for i in range(8): 
            a = (i + .5) * math.tau / 8; bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=14, v_segments=8, radius=.052); me = bpy.data.meshes.new("n"); bm.to_mesh(me); me.materials.append(mt); me.polygons.foreach_set("use_smooth", [True] * len(me.polygons)); link(bpy.data.objects.new("n", me)).location = (.86 * math.cos(a), -.16, .86 * math.sin(a))
        camera(-1, 1, -1, 1, P, 0); render(f"{out}/ring_{name}.png")
    start(.8, 3.4); s = stone("s", (0.115, 0.112, 0.11), (0.035, 0.034, 0.034), bricks=False, moss=0); disc((0, 0, 0), .82, .2, s, 96, .05); camera(-1, 1, -1, 1, P, 0); render(f"{out}/knopfstein.png")
    def obj(f, n, box=1.0): start(1.1, 4.8); f(mats()); camera(-box, box, -box, box, P / box, 0); render(f"{out}/bild_{n}.png")
    obj(lambda m: bolt((-1.15, 0, -.72), (.80, 0, .50), m, .13, .26), "bolzen", 1.45)
    obj(lambda m: [bolt((-1.05 + .05 * abs(i), i * .1, -.9 + .02 * i), (.75 + .22 * -i, i * .1, .45 + .34 * i), m, .085, .2) for i in (-1, 0, 1)], "faecher", 1.45)
    def pot(m):
        prof = [(.0, -.72), (.42, -.70), (.70, -.35), (.74, .0), (.55, .36), (.34, .48), (.40, .62), (.30, .62), (.26, .46)]; v, f = [], []
        for r, z in prof:
            for i in range(40): a = i * math.tau / 40; v.append((r * math.cos(a), r * math.sin(a), z))
        for k in range(len(prof) - 1):
            for i in range(40): f.append((k * 40 + i, k * 40 + (i + 1) % 40, (k + 1) * 40 + (i + 1) % 40, (k + 1) * 40 + i))
        o = mesh("topf", v, f, plain("ton", (0.24, 0.10, 0.05), .7, 0, .5, 7), True); o.modifiers.new("s", "SUBSURF").render_levels = 2; g = glow("g", (1., .22, .02), 1.6); 
        for i in range(0):
            a = random.Random(i).uniform(-.5, .5); b = []; c = []; boulder(b, c, (a * .5, -.05, .60 + .05 * i), .17 - .012 * i, random.Random(i), 1.5, 2, 0); mesh("flamme", b, c, g if i % 2 else glow("h", (1., .45, .05), 2.2), True)
        for z in (-.2, .1): ring_ = [(.76 * math.cos(i * math.tau / 24), .76 * math.sin(i * math.tau / 24), z) for i in range(24)]; k = Kit("seil", m["r"], .01); [k.beam(ring_[i], ring_[(i + 1) % 24], .07) for i in range(24)]; k.build()
    obj(pot, "glutampel", 1.2)
    def mill(m): disc((0, 0, 0), .95, .5, m["s"], 64, .12); ring((0, -.26, 0), .24, .08, .08, m["i"]); k = Kit("r", plain("rille", (.03, .03, .03), 1.), 0); [k.beam((.32 * math.cos(i * math.tau / 10), -.27, .32 * math.sin(i * math.tau / 10)), (.84 * math.cos(i * math.tau / 10 + .28), -.27, .84 * math.sin(i * math.tau / 10 + .28)), .05) for i in range(10)]; k.build()
    obj(mill, "muehlstein", 1.25)
