"""Belagerungsgerät und Knöpfe in Einzelteilen. Aufruf: python geraet.py <balliste|knopf|geschosse> <zielordner>"""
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

if what == "geschosse2":   # Speer, Bombe und Felsbrocken zur Knopfleiste
    start(); m = mats(); k = Kit("schaft", m["w"], .02); k.beam((-1.9, 0, 0), (1.05, 0, 0), .17); k.build(); st = plain("stahl", (0.34, 0.35, 0.37), .32, .95, .4, 9)
    sec = [(1.0, .07, .07), (1.12, .10, .08), (1.25, .26, .05), (1.45, .30, .045), (1.75, .20, .04), (2.15, .01, .01)]; v, f = [], []
    for x, h, d in sec:
        for i in range(16): a = i * math.tau / 16; v.append((x, d * math.sin(a), h * math.cos(a)))
    for j in range(len(sec) - 1):
        for i in range(16): f.append((j * 16 + i, j * 16 + (i + 1) % 16, (j + 1) * 16 + (i + 1) % 16, (j + 1) * 16 + i))
    mesh("klinge", v, f, st, True); k = Kit("fang", st, .02); k.box((.96, 0, 0), (.10, .16, .52)); k.box((.72, 0, 0), (.14, .22, .22)); k.box((-1.0, 0, 0), (.08, .20, .20)); k.build()
    fe = plain("feder", (0.42, 0.39, 0.33), .85, 0, .6, 14); g = Kit("federn", fe, 0)
    for s in (-1, 0, 1): g.box((-1.5, 0, 0), (.80, .025, .56), Matrix.Rotation(s * 1.0, 3, "X"), .02)
    g.build(); camera(-2.2, 2.4, -.7, .7, 40, 0); render(f"{out}/speer.png")
    start(); ei = plain("gusseisen", (0.055, 0.055, 0.06), .42, .85, .7, 7); m = mats(); v, f = [], []
    prof = [(.72 * math.sin(a), -.72 * math.cos(a)) for a in (i * math.pi / 22 for i in range(20))] + [(.24, .70), (.24, .86), (.19, .88), (.17, .84)]
    for r, z in prof:
        for i in range(48): a = i * math.tau / 48; v.append((r * math.cos(a), r * math.sin(a), z))
    for j in range(len(prof) - 1):
        for i in range(48): f.append((j * 48 + i, j * 48 + (i + 1) % 48, (j + 1) * 48 + (i + 1) % 48, (j + 1) * 48 + i))
    mesh("bombe", v, f, ei, True); ring((0, 0, 0), .735, .03, .05, m["i"]); k = Kit("lunte", plain("hanf", (.30, .22, .12), .9), .01); P = [Vector((0, 0, .84)), Vector((.02, -.02, .98)), Vector((.10, -.03, 1.10)), Vector((.22, -.03, 1.16)), Vector((.34, -.02, 1.15))]
    for a, b in zip(P, P[1:]): k.beam(a, b + (b - a) * .1, .075)
    k.build(); camera(-1.25, 1.25, -1.1, 1.4, 60, 0); render(f"{out}/bombe.png")
    start(); m = mats(); v, f = [], []; boulder(v, f, (0, 0, 0), .9, random.Random(5), .85, 4, .5); mesh("fels", v, f, m["s"]); camera(-1.15, 1.15, -1.15, 1.15, 60, 0); render(f"{out}/felsbrocken.png")
