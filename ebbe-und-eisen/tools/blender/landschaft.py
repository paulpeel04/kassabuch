"""Landschaftsteile. Aufruf: python landschaft.py <fels|bruecke|berge> <zielordner> [bildpunkte] [abtastungen]"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *
what, out = sys.argv[1], sys.argv[2]
px = float(sys.argv[3]) if len(sys.argv) > 3 else PX
reset(int(sys.argv[4]) if len(sys.argv) > 4 else 48); rng = random.Random(11)

def rock_mat(name, light, dark, grass=1.0):
    m = M(name); o = m.coord(); st = m.coord("Object", (0.5, 0.5, 2.4))
    n1, n2, n3 = m.noise(0.22, 8, 0.7, o), m.noise(1.2, 10, 0.75, st), m.noise(6, 8, 0.75, o)
    v = m.new("ShaderNodeTexVoronoi", feature="DISTANCE_TO_EDGE"); v.inputs["Scale"].default_value = 0.55; m.l.new(st, v.inputs["Vector"])
    crack = m.ramp(v.outputs["Distance"], [(0.0, 0.0), (0.07, 1.0)])
    c = m.mix(dark, light, m.ramp(n2, [(0.3, 0.0), (0.7, 1.0)])); c = m.mix(c, m.mix(c, (0.55, 0.6, 0.66), 1.0, "MULTIPLY"), m.ramp(n1, [(0.4, 0.0), (0.6, 1.0)]))
    c = m.mix(m.mix(c, (0.3, 0.3, 0.3), 1.0, "MULTIPLY"), c, crack)
    z = m.new("ShaderNodeSeparateXYZ"); m.l.new(m.new("ShaderNodeNewGeometry").outputs["Position"], z.inputs[0])
    wet = m.ramp(m.math("ADD", m.math("MULTIPLY", z.outputs[2], 0.1), 1.0), [(0.0, 1.0), (0.42, 0.0)])
    c = m.mix(c, m.mix(c, (0.32, 0.36, 0.34), 1.0, "MULTIPLY"), wet)
    g = m.math("MULTIPLY", m.ramp(m.up(), [(0.62, 0.0), (0.9, 1.0)]), m.ramp(m.math("ADD", m.math("MULTIPLY", n1, .6), m.math("MULTIPLY", n3, .4)), [(0.36, 0.0), (0.52, 1.0)]))
    c = m.mix(c, m.mix((0.045, 0.06, 0.018), (0.125, 0.12, 0.052), n3), m.math("MULTIPLY", g, grass))
    c = m.mix((0.012, 0.012, 0.012), c, m.ramp(m.ao(1.8), [(0.1, 0.0), (0.75, 1.0)]))
    r = m.mix(0.95, 0.35, wet) if False else 0.88
    return m.done(c, r, m.bump(n3, .6, .12, m.bump(n2, .9, .4, m.bump(crack, .5, .25))))

def ridged(p, oct=6, lac=2.1, gain=.52):
    a, s, w = 1.0, 0.0, 1.0
    for _ in range(oct):
        n = 1 - abs(noise.noise(p)) * 1.6; n = max(0, n) ** 2 * w; w = min(1, max(0, n * 1.6)); s += n * a; p = p * lac + Vector((3.1, 1.7, 9.2)); a *= gain
    return s

if what == "fels":
    # Kliff links der Brücke: Oberkante z=0, Vorderkante läuft bei x=25 nach hinten um. Ursprung = Welt-x 0.
    lights(); mat = rock_mat("fels", (0.27, 0.26, 0.24), (0.085, 0.082, 0.078), .85)
    path = [(x * .5, -4.6) for x in range(-104, 45)] + [(22.5 + 2.7 * math.sin(a * .1), -1.9 - 2.7 * math.cos(a * .1)) for a in range(1, 16)] + [(25.2, -1.9 + i * .5) for i in range(30)]
    prof = [(d, 0.0) for d in (14, 10, 7, 5, 3.6, 2.6, 1.8, 1.2, .7, .3)] + [(-(i * .055) ** 1.0 * 1.0, -i * .42) for i in range(62)]
    v, f = [], []; n = len(prof)
    for i, (x, y) in enumerate(path):
        a, b = path[max(0, i - 1)], path[min(len(path) - 1, i + 1)]; t = Vector((b[0] - a[0], b[1] - a[1], 0)).normalized(); nr = Vector((t.y, -t.x, 0))
        for d, z in prof:
            p = Vector((x, y, z)) - nr * d; q = Vector((p.x, p.y, p.z))
            face = min(1, max(0, -z / 1.2)); 
            blocky = noise.noise(Vector((q.x * .16, q.y * .16, q.z * .34))) * 2.2 + noise.noise(Vector((q.x * .5, q.y * .5, q.z * 1.1)) + Vector((9, 2, 4))) * 1.0 + (ridged(q * .23, 4) - .9) * 1.3 + noise.noise(q * 2.2) * .25
            p += nr * blocky * face * .85 + nr * face * .4; p.z += (noise.noise(q * .35) * .35 + noise.noise(q * 1.4) * .16) * (1 - face) - max(0, .3 - face) * 0 + noise.noise(q * .9) * .35 * face
            v.append(p)
    for i in range(len(path) - 1):
        for j in range(n - 1): a = i * n + j; f.append((a, a + 1, a + n + 1, a + n))
    o = mesh("kliff", v, f, mat, True)
    s = o.modifiers.new("s", "SUBSURF"); s.levels = s.render_levels = 0
    # Kantige Blöcke brechen die Wand auf
    bv, bf = [], []
    for _ in range(620):
        z = -rng.uniform(.6, 25); x = rng.uniform(-53, 24.6); r = rng.uniform(.8, 3.3) * (1 if z < -3 else .55)
        boulder(bv, bf, (x, -4.7 + z * .055 + rng.uniform(-.5, .7) * r * .5, z), r, rng, rng.uniform(.55, .95), 3, .86)
    for _ in range(90):
        z = -rng.uniform(1, 25); r = rng.uniform(.8, 2.4); boulder(bv, bf, (25.0 - r * .35, rng.uniform(-4, 1), z), r, rng, .8, 3, .86)
    for _ in range(150):
        r = .25 + 1.3 * rng.random() ** 3; x = rng.uniform(-52, 23); boulder(bv, bf, (x, rng.uniform(-4.6, -2.4), rng.uniform(-.35, .1) * r), r, rng, .65, 3, .5)
    mesh("brocken", bv, bf, mat)
    # Grasbüschel an der Kante
    gm = M("gras"); gi = gm.island(); gm = gm.done(gm.mix((0.05, 0.065, 0.018), (0.19, 0.17, 0.08), gi), 0.8)
    gv, gf = [], []
    for _ in range(1500):
        cx, cy = rng.uniform(-52, 24.4), rng.uniform(-5.0, -1.0)
        if noise.noise(Vector((cx * .3, cy, 3))) < -.12: continue
        for _ in range(rng.randint(4, 9)):
            x, y, h, l = cx + rng.gauss(0, .14), cy + rng.gauss(0, .14), rng.uniform(.3, .95), rng.gauss(0, .3); b = len(gv)
            gv += [(x - .035, y, -.25), (x + .035, y, -.25), (x + l * .5 + .02, y, h * .6), (x + l * .5 - .02, y, h * .6), (x + l, y - .05, h)]; gf += [(b, b + 1, b + 2, b + 3), (b + 3, b + 2, b + 4)]
    mesh("gras", gv, gf, gm)
    camera(-52, 30, -24, 2, px); render(f"{out}/fels.png")

if what == "bruecke":
    # Steindamm mit flachen Bögen und Eisbrechern; Oberkante folgt genau dem Spielboden (Durchhang 2,6).
    lights(); W, SAG = 78.0, 2.6; top = lambda x: -SAG * math.sin(math.pi * min(1, max(0, x / W)))
    ST = stone("bruecke", (0.36, 0.345, 0.31), (0.12, 0.115, 0.105), 1.5, .62, .75, .2); SB = stone("kanten", (0.40, 0.38, 0.335), (0.14, 0.135, 0.12), bricks=False, moss=.8, soot=.15)
    BACK = 13.8   # Hinterkante der Fahrbahn: so tief, dass alle Reihen der Truppen (unit_view.gd) sichtbar auf dem Pflaster stehen
    piers = [13.6, 30.6, 47.4, 64.4]; edges = [-1.0] + piers + [W + 1.0]; pw = 3.4; dx, dz = .4, .4
    def arch(x):
        for a, b in zip(edges, edges[1:]):
            l, r = a + (pw / 2 if a > 0 else 1.6), b - (pw / 2 if b < W else 1.6)
            if l < x < r: 
                c, hw = (l + r) / 2, (r - l) / 2; return top(c) - 2.1 - 6.0 * (1 - math.sqrt(max(0, 1 - ((x - c) / hw) ** 2)))
        return -99
    v, f, uv = [], [], []
    def quad(p, u): b = len(v); v.extend(p); f.append((b, b + 1, b + 2, b + 3)); uv.append(u)
    nx = int((W + 4) / dx)
    J = lambda x, y, z: noise.noise(Vector((x * .7, y, z * .9))) * .16 + noise.noise(Vector((x * 2.3, y, z * 2.6))) * .09
    for i in range(nx):
        x0, x1 = -2 + i * dx, -2 + (i + 1) * dx; t0, t1 = top(x0) - .12, top(x1) - .12; a0, a1 = arch(x0 + 1e-4), arch(x1 - 1e-4); b0, b1 = max(a0, -24), max(a1, -24)
        n = max(1, int((t0 - b0) / dz))
        for j in range(n):
            q0, q1 = j / n, (j + 1) / n; P = lambda x, t, b, q: (x, -2.7 + J(x, 0, b + (t - b) * q), b + (t - b) * q)
            pp = [P(x0, t0, b0, q0), P(x1, t1, b1, q0), P(x1, t1, b1, q1), P(x0, t0, b0, q1)]; quad(pp, [(p[0], p[2]) for p in pp])
        quad([(x0, -2.7, t0), (x1, -2.7, t1), (x1, BACK, t1), (x0, BACK, t0)], [(x0, 0), (x1, 0), (x1, BACK + 2.7), (x0, BACK + 2.7)])
        if b0 > -23: quad([(x0, BACK, b0), (x1, BACK, b1), (x1, -2.7, b1), (x0, -2.7, b0)], [(x0, 0), (x1, 0), (x1, BACK + 2.7), (x0, BACK + 2.7)])
    mesh("damm", v, f, ST, False, uv)
    k = Kit("steine", SB, .06)
    # Bogensteine
    for a, b in zip(edges, edges[1:]):
        l, r = a + (pw / 2 if a > 0 else 1.6), b - (pw / 2 if b < W else 1.6); c, hw = (l + r) / 2, (r - l) / 2; pts = []
        for i in range(27): 
            an = math.pi * (1 - (i + .0) / 26); x = c + hw * math.cos(an); pts.append(Vector((x, 0, top(c) - 2.1 - 6.0 * (1 - math.sin(an)))))
        for i in range(26):
            d = pts[i + 1] - pts[i]; nr = Vector((-d.z, 0, d.x)).normalized(); m = (pts[i] + pts[i + 1]) / 2 + nr * .5
            k.box((m.x, -2.75, m.z), (1.05 if i % 2 else 1.25, .5, d.length * .95), Matrix((nr, Vector((0, 1, 0)), d.normalized())).transposed(), .04, rng)
    # Randsteine und Pflaster; einige fehlen
    x = -1.8
    while x < W + 1.8:
        w = rng.uniform(.9, 1.7)
        if rng.random() > .05: k.box((x + w / 2, -2.75, top(x + w / 2) - .12), (w * .96, .75, .42 + rng.uniform(-.05, .08)), Matrix.Rotation(-math.atan2(top(x + w) - top(x), w), 3, "Y"), .05, rng)
        x += w
    for i in range(4600):
        x, y = rng.uniform(-1.8, W + 1.8), rng.uniform(-2.3, BACK - .1); k.box((x, y, top(x) - .08), (rng.uniform(.5, .9), rng.uniform(.4, .7), .2), Matrix.Rotation(rng.uniform(-.2, .2), 3, "Z"), .05, rng)
    # hintere, niedrige Brüstung mit Lücken
    x = -1.5
    while x < W + 1.5:
        w = rng.uniform(.9, 1.6); h = 1
        if noise.noise(Vector((x * .13, 0, 5))) > -.18:
            for j in range(2 if noise.noise(Vector((x * .3, 4, 5))) > -.1 else 1): k.box((x + w / 2, BACK - .1, top(x) + .2 + j * .5), (w * .95, .6, .48), jit=.05, rng=rng)
        x += w
    # Pfeiler mit keilförmigem Vorkopf
    for p in piers:
        z = -24.0
        while z < top(p) - 2.4:
            w = pw * (1 + max(0, -z - 6) * .012)
            for s in (-1, 1):
                k.box((p + s * w * .27, -3.35, z + .3), (w * .56, 1.5, .58), Matrix.Rotation(s * .62, 3, "Z"), .05, rng)
            z += .6
        for j in range(4): k.box((p, -3.2 + j * .22, top(p) - 2.35 + j * .36), (pw * (.92 - j * .17), 1.5 - j * .3, .4), jit=.05, rng=rng)
    k.build()
    v, f = [], []
    for p in piers + [0.4, W - .4]:
        for _ in range(26): r = rng.uniform(.3, 1.15); boulder(v, f, (p + rng.gauss(0, 2.0), rng.uniform(-5.4, -3.4), -11.2 + rng.uniform(-.6, .5)), r, rng, .7, 2, .5)
    mesh("blockwurf", v, f, rock_mat("nass", (0.2, 0.195, 0.18), (0.05, 0.05, 0.048), .2))
    camera(-2, 80, -20, 3, px); render(f"{out}/bruecke.png")

if what == "berge":
    # Ferne Gebirgskette in zwei Tiefen, mit Schnee und Dunst.
    lights(5.0, sky=.9)
    for layer, (yy, amp, sc, seed) in enumerate(((0, 13, .055, 4.0), (90, 24, .036, 17.0))):
        nx, ny = 460, 110; v, f = [], []
        for j in range(ny):
            for i in range(nx):
                x = -30 + i * 220 / nx; y = yy + j * .7; q = Vector((x * sc + seed, y * sc, seed))
                env = math.sin(math.pi * min(1, j / (ny * .62) * .5 + .0)) ; e2 = .55 + .75 * noise.noise(Vector((x * .021 + seed, 0, 3)))
                h = ridged(q, 8, 2.05, .5) * amp * .62 * env * max(.2, e2) - 1.5
                v.append((x, y, h))
        for j in range(ny - 1):
            for i in range(nx - 1): a = j * nx + i; f.append((a, a + 1, a + nx + 1, a + nx))
        m = M("berg"); o = m.coord(); n = m.noise(.6, 10, .75, o); z = m.new("ShaderNodeSeparateXYZ"); m.l.new(m.new("ShaderNodeNewGeometry").outputs["Position"], z.inputs[0])
        c = m.mix((0.045, 0.05, 0.055), (0.20, 0.195, 0.19), m.ramp(n, [(.3, 0.), (.7, 1.)]))
        forest = m.ramp(m.math("ADD", m.math("MULTIPLY", z.outputs[2], .1), m.math("MULTIPLY", n, .5)), [(.32, 1.), (.62, 0.)]); c = m.mix(c, (0.022, 0.034, 0.022), forest)
        lim = 5.6 if layer == 0 else 5.0
        snow = m.math("MULTIPLY", m.ramp(m.math("ADD", m.math("MULTIPLY", z.outputs[2], 1 / (lim * 2)), m.math("MULTIPLY", n, .55)), [(.66, 0.), (.86, 1.)]), m.ramp(m.up(), [(.45, 0.), (.68, 1.)])); c = m.mix(c, (0.72, 0.76, 0.82), snow)
        haze = m.ramp(m.math("MULTIPLY", z.outputs[2], .06), [(0., .80 if layer else .62), (1., .42 if layer else .16)]); em = m.new("ShaderNodeEmission"); em.inputs[0].default_value = (0.235, 0.275, 0.32, 1); em.inputs[1].default_value = 1.0
        mat = m.done(c, .95, m.bump(n, .6, .5)); mx = m.new("ShaderNodeMixShader"); outn = next(x for x in m.n if x.type == "OUTPUT_MATERIAL")
        m.l.new(haze, mx.inputs[0]); m.l.new(m.p.outputs[0], mx.inputs[1]); m.l.new(em.outputs[0], mx.inputs[2]); m.l.new(mx.outputs[0], outn.inputs[0]); mesh("berg", v, f, mat, True)
    camera(-10, 170, -2, 34, px, 3.0); render(f"{out}/berge.png")
