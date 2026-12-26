"""Zwei eigene Burgentwürfe, je drei Bauzustände: 0 unversehrt, 1 beschädigt, 2 schwer zerstört.
Aufruf: python burg.py <blau|rot> <zustand> <zielordner> [bildpunkte] [abtastungen]"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *
who, state, out = sys.argv[1], int(sys.argv[2]), sys.argv[3]
px = float(sys.argv[4]) if len(sys.argv) > 4 else PX
reset(int(sys.argv[5]) if len(sys.argv) > 5 else 48); lights(); rng = random.Random(7)
BLUE = who == "blau"
soot = [0, 0.55, 0.9][state]
ST = stone("mauer", soot=soot, light=(0.42, 0.40, 0.36) if BLUE else (0.36, 0.345, 0.33))
SB = stone("quader", bricks=False, soot=soot * 0.7, moss=0.45, light=(0.44, 0.42, 0.375) if BLUE else (0.38, 0.36, 0.34))
RB = stone("schutt", bricks=False, moss=0.12, soot=soot * 0.4, light=(0.40, 0.375, 0.33), dark=(0.13, 0.12, 0.11))
WD = wood("eiche"); WB = wood("verkohlt", burnt=True); IR = plain("eisen", (0.085, 0.085, 0.09), 0.5, 0.85)
TL = tiles("dach", (0.055, 0.085, 0.13), (0.13, 0.17, 0.215)) if BLUE else tiles("dach", (0.20, 0.055, 0.03), (0.36, 0.13, 0.065))
DK = plain("dunkel", (0.012, 0.011, 0.01), 1.0)
GL = glow("licht", (1.0, 0.42, 0.10), 1.5)
q0 = Vector((3.7, 1.9, 8.8))
def nz(p, s=0.5): return noise.noise(Vector(p) * s + q0) + 0.5 * noise.noise(Vector(p) * s * 2.3 + q0)

# Schadenszonen (Ellipsoide): (ab Zustand, Mitte, Halbachsen). Alles darin fehlt: Mauer, Zinnen, Ziegel, Balken.
# Einstürze: (ab Zustand, x von, x bis, y von, y bis, Höhe bei x von, Höhe bei x bis). Alles darüber fehlt.
if BLUE:
    ZONES = [(1, (-7.6, -1.5, 18.4), (2.7, 4.0, 3.4)), (1, (4.3, -2, 8.0), (2.3, 3, 2.3)), (1, (1.4, 2, 13.6), (1.9, 5, 2.2)), (1, (11.2, -3, 16.0), (2.2, 3, 3.0)),
             (2, (-13.2, -3, 8.6), (1.5, 4, 2.1)), (2, (12.0, -3, 9.6), (1.9, 3.4, 2.7)), (2, (6.6, -4, 14.6), (1.5, 3, 3.2))]
    FALLS = [(2, -16, -11, 2.0, 7.0, 23.5, 17.0), (2, -17.6, -5, -4, 9, 18.6, 9.6), (2, 2.3, 4.6, -3.2, 1.2, 7.5, 1.0), (2, 0.1, 2.3, -3.2, 1.2, 9.5, 7.5), (2, 4.6, 5.9, -3.2, 1.2, 1.0, 6.5), (2, -1.0, 8, 1.6, 9, 13.8, 10.5)]
else:
    ZONES = [(1, (-4.2, -2.0, 17.0), (2.7, 5, 3.6)), (1, (-18.2, 0, 24.4), (1.9, 4, 3.0)), (1, (2.4, -2, 8.0), (2.4, 3, 2.2)), (1, (6.2, -3, 16.0), (1.8, 3, 2.8)),
             (2, (-10.4, -3, 7.6), (1.5, 4, 2.0)), (2, (11.8, -3, 9.4), (1.7, 3.4, 2.6)), (2, (10.6, -4, 15.6), (1.5, 3, 2.6))]
    FALLS = [(2, -19.6, -14, -2.2, 4, 12.8, 7.0), (2, -15.2, -1.8, -3.6, 9.8, 17.4, 9.6), (2, -.9, 3.4, -3.2, 1.2, 6.6, 1.0), (2, 3.4, 5.0, -3.2, 1.2, 1.0, 6.4)]
def gone(p, grow=0.0):
    for s, x0, x1, y0, y1, a, b in FALLS:
        if state >= s and x0 < p[0] < x1 and y0 < p[1] < y1 and p[2] > a + (b - a) * (p[0] - x0) / (x1 - x0) + nz(p, .55) * 1.7 - grow * 1.6: return True
    for s, c, r in ZONES:
        if state >= s:
            d = math.sqrt(sum(((p[i] - c[i]) / max(.3, r[i] + grow)) ** 2 for i in range(3)))
            if d + nz(p) * 0.42 < 1.0: return True
    return False
GONE = gone if state else None

def tower(name, at, kind, r, h, wall=0.95, batter=0.10, slits=(), par=0.55, merlon=1.0, floors=True, z0=-1.5, top=True, seed=0):
    pts = outline(kind, r); body = tube(name, at, pts, z0, h, wall, ST, batter, seed=seed, gone=GONE, core=RB)
    R = max(p[0] for p in pts); D = max(p[1] for p in pts); k = Kit("scharten", DK, 0); sl = Kit("schartensteine", SB, .04)
    for x, z, cross in slits:
        grow = 1 + batter * ((h - z) / (h - z0)) ** 2.2
        y = at[1] - (math.sqrt(r * r - x * x) if kind == "rund" else D * (1 if isinstance(kind, tuple) else 1.0)) * grow
        if gone((at[0] + x, y, z)): continue
        k.box((at[0] + x, y + .1, z), (0.24, .5, 1.9))
        if cross: k.box((at[0] + x, y + .1, z + .15), (.95, .5, .24))
        sl.box((at[0] + x, y + .02, z - 1.12), (.8, .5, .24), jit=.02, rng=rng); sl.box((at[0] + x, y + .02, z + 1.12), (.7, .46, .26), jit=.02, rng=rng)
    k.build(); sl.build()
    # Holzdecken im Inneren, sichtbar sobald die Wand fällt
    if floors:
        k = Kit("decken", WB if state == 2 else WD); z = 3.6
        while z < h - 0.4:
            for i in range(int(2 * R / 0.6)):
                x = -R + 0.3 + i * 0.6
                w = (D - wall) * (math.sqrt(max(0, 1 - (x / (R - wall + 0.2)) ** 2)) if kind == "rund" or isinstance(kind, int) else (1 if abs(x) < R - wall else 0))
                if w > 0.3 and not gone((at[0] + x, at[1] - w, z), -0.8): k.box((at[0] + x, at[1] + 0.2, z), (0.5, 2 * w, 0.26), jit=0.03, rng=rng)
            z += 3.9
        k.build()
    # Rückwand im Dunkeln, damit der Himmel nicht durchscheint
    if top: crown(at, pts, h, par, merlon)
    return pts

def crown(at, pts, h, over, mer, depth=0.62):
    """Auskragende Brüstung: Konsolen, Kranz, Zinnen mit Abdecksteinen."""
    k = Kit("zinnen", SB, 0.06); n = len(pts); per = sum(math.dist(pts[i], pts[(i + 1) % n]) for i in range(n))
    R, D = max(p[0] for p in pts), max(p[1] for p in pts)
    def at_s(s):
        s %= per
        for i in range(n):
            a, b = pts[i], pts[(i + 1) % n]; d = math.dist(a, b)
            if s <= d:
                t = Vector((b[0] - a[0], b[1] - a[1], 0)).normalized(); nrm = Vector((t.y, -t.x, 0))
                return Vector((a[0] + (b[0] - a[0]) * s / d, a[1] + (b[1] - a[1]) * s / d, 0)), t, nrm
            s -= d
        return at_s(0)
    def put(s, off, z, size):
        p, t, nr = at_s(s); c = p + nr * off + Vector((*at, z))
        if not gone(c): k.box(c, size, Matrix((t, nr, Vector((0, 0, 1)))).transposed(), 0.035, rng)
    m = int(per / 0.95)
    for i in range(m):
        s = (i + .5) * per / m
        put(s, over * 0.35, h - 1.05, (0.36, over * 0.9 + 0.2, 0.34)); put(s, over * 0.55, h - 0.66, (0.4, over * 1.3 + 0.2, 0.42))
    m = int(per / 0.8)
    for i in range(m):
        for j in range(2): put((i + .5 * j) * per / m, over - 0.1, h - 0.2 + j * 0.46, (per / m + 0.07, depth, 0.48))
    m = max(6, round(per / 1.95))
    for i in range(m):
        s = (i + .5) * per / m; w = per / m * 0.58
        for j in range(2): put(s, over - 0.1, h + 0.72 + j * 0.48 * mer, (w, depth, 0.5 * mer))
        put(s, over - 0.1, h + 0.72 + 0.92 * mer, (w + 0.16, depth + 0.2, 0.2))
    k.build()
    if not state or True:
        f = Kit("wehrgang", WD); 
        for i in range(int(2 * R / 0.55)):
            x = -R + 0.4 + i * 0.55; w = D * (math.sqrt(max(0, 1 - (x / R) ** 2)) if len(pts) == 96 and abs(pts[12][0] - pts[12][1]) < 0.01 and False else 0.8)
            if not gone((at[0] + x, at[1], h)) and abs(x) < R - 0.3: f.box((at[0] + x, at[1], h - 0.35), (0.5, 2 * w * (math.sqrt(max(0.04, 1 - (x / R) ** 2)) if R == D and len(set(round(math.hypot(*p), 2) for p in pts)) == 1 else 1), 0.2), rng=rng, jit=0.03)
        f.build()

def roof(at, r, z0, z1, n=0, over=0.5, tile=0.46, rows=0.36, square=None):
    """Kegel- oder Zeltdach aus einzelnen Schindeln über einem Dachstuhl."""
    k = Kit("ziegel", TL, 0.012); w = Kit("sparren", WB if state == 2 else WD); L = math.hypot(r + over, z1 - z0); m = int(L / rows); sl = math.atan2(z1 - z0, r + over)
    for j in range(m):
        q = j / m; rr = (r + over) * (1 - q); z = z0 + (z1 - z0) * q; cnt = max(6, int(math.tau * rr / tile))
        for i in range(cnt):
            a = (i + 0.5 * (j % 2)) * math.tau / cnt + 0.01
            fac = 1.0
            if n:
                sec = math.tau / n; fac = math.cos(sec / 2) / math.cos((a % sec) - sec / 2)
            p = Vector((at[0] + rr * fac * math.cos(a), at[1] + rr * fac * math.sin(a), z))
            if gone(p) or (state and noise.noise(p * 0.8) > (0.42 if state == 1 else 0.1)): continue
            nr = Vector((math.cos(a) * math.sin(sl), math.sin(a) * math.sin(sl), math.cos(sl))); t = Vector((-math.sin(a), math.cos(a), 0)); u = nr.cross(t)
            mat = Matrix((t, u, nr)).transposed() @ Matrix.Rotation(rng.uniform(-0.05, 0.05), 3, "Z") @ Matrix.Rotation(0.09 + rng.uniform(-0.03, 0.03), 3, "X")
            k.box(p + nr * 0.05, (tile * 0.96 * (rr / max(rr, 0.35)), rows * 1.75, 0.07), mat, 0.012, rng)
    top = Vector((*at, z1))
    for i in range(16):
        a = i * math.tau / 16; b = Vector((at[0] + r * math.cos(a), at[1] + r * math.sin(a), z0 - 0.05))
        e = b.lerp(top, 0.96)
        for s in range(5):
            p, q2 = b.lerp(e, s / 5), b.lerp(e, (s + 1) / 5)
            if not gone(p.lerp(q2, .5), -1.1 if state == 1 else -0.2): w.beam(p - Vector((0, 0, .15)), q2 - Vector((0, 0, .15)), 0.17)
    k.build(); w.build()
    if not state and True:
        s = Kit("spitze", IR, 0.03); s.beam(top - Vector((0, 0, .3)), top + Vector((0, 0, 1.3)), 0.12); s.build()

def gable(x0, x1, y0, y1, z0, z1, over=0.5):
    """Satteldach, First entlang x."""
    k = Kit("satteldach", TL, 0.012); w = Kit("stuhl", WB if state == 2 else WD); ym = (y0 + y1) / 2; H = z1 - z0; W = (y1 - y0) / 2 + over; L = math.hypot(H, W); sl = math.atan2(H, W)
    for side in (-1, 1):
        for j in range(int(L / 0.36)):
            q = j * 0.36 / L
            for i in range(int((x1 - x0 + 2 * over) / 0.46)):
                p = Vector((x0 - over + (i + .5 * (j % 2) + .3) * 0.46, ym + side * W * (1 - q), z0 + H * q))
                if gone(p) or (state and noise.noise(p * 0.8) > (0.42 if state == 1 else 0.05)): continue
                k.box(p, (0.44, 0.62, 0.07), Matrix.Rotation(-side * sl + side * 0.09, 3, "X") @ Matrix.Rotation(rng.uniform(-.05, .05), 3, "Z"), 0.012, rng)
        n = int((x1 - x0) / 1.1)
        for i in range(n + 1):
            x = x0 + (x1 - x0) * i / n; a, b = Vector((x, ym + side * W, z0 - .1)), Vector((x, ym, z1 - .1))
            for s in range(4):
                p, q2 = a.lerp(b, s / 4), a.lerp(b, (s + 1) / 4)
                if not gone(p.lerp(q2, .5), -1.2 if state == 1 else -0.4): w.beam(p, q2, 0.17)
    for i in range(int((x1 - x0) / 0.8) + 1):
        p = Vector((x0 + i * 0.8, ym, z1 + 0.02))
        if not gone(p): k.box(p, (0.85, 0.42, 0.16), jit=0.02, rng=rng)
    k.build(); w.build()

def arch_pts(x, w, h):
    n = 18; return None, [(x + w / 2 * math.cos(math.pi - i * math.pi / n), h - w / 2 + w * 0.62 * math.sin(i * math.pi / n)) for i in range(n + 1)]

def curtain(x0, x1, y, h, gate, gw, gh):
    cx, hw = (x0 + x1) / 2, (x1 - x0) / 2; pts = outline((hw, 1.25), 0, 128)
    _, arc = arch_pts(gate, gw, gh)
    def open_(p): return (abs(p[0] - gate) < gw / 2 + .1 and p[2] < gh - gw / 2 + gw * .62 * math.sqrt(max(0, 1 - ((p[0] - gate) / (gw / 2 + .1)) ** 2))) or gone(p)
    pts = outline((hw, 1.25), 0, 256)
    tube("wehrmauer", (cx, y), pts, -1.5, h, 1.05, ST, 0.0, seed=3, gone=open_, core=RB)
    k = Kit("bogensteine", SB, 0.05)
    for i in range(len(arc) - 1):
        a, b = arc[i], arc[i + 1]; m = Vector(((a[0] + b[0]) / 2, y - 1.3, (a[1] + b[1]) / 2)); d = Vector((b[0] - a[0], 0, b[1] - a[1])); nr = Vector((-d.z, 0, d.x)).normalized()
        if not gone(m): k.box(m + nr * 0.36, (0.78, 0.5, d.length * 0.94), Matrix((nr, Vector((0, 1, 0)), d.normalized())).transposed(), 0.02, rng)
    for s in (-1, 1):
        for j in range(int((gh - gw / 2) / 0.62) + 2): k.box((gate + s * (gw / 2 + 0.34 + 0.09 * (j % 2)), y - 1.3, -0.4 + j * 0.62), (0.72 + 0.2 * (j % 2), 0.5, 0.58), jit=0.02, rng=rng)
    k.build(); crown((cx, y), pts, h, 0.35, 0.9)
    g = Kit("fallgitter", IR, 0.025)
    if state < 2:
        for i in range(int(gw / 0.42) + 1): g.beam((gate - gw / 2 + i * 0.42, y - 0.35, 0.0), (gate - gw / 2 + i * 0.42, y - 0.35, gh + 0.3), 0.1)
        for j in range(int(gh / 0.55) + 1): g.beam((gate - gw / 2, y - 0.3, 0.4 + j * 0.55), (gate + gw / 2, y - 0.3, 0.4 + j * 0.55), 0.09)
    else:
        for i in range(5): g.beam((gate - gw / 2 + i * 0.5, y - 0.9 - i * .1, 0.0), (gate - gw / 2 + i * 0.62 + .3, y - 0.2, gh * (0.5 + 0.09 * (i * 3 % 5))), 0.1)
    g.build()
    if state == 2: return
    d = Kit("schwarz", DK, 0); d.box((gate, y + 1.5, gh / 2), (gw + 1.5, 0.2, gh + 1.5)); d.build()

def buttress(x, y, w, h):
    k = Kit("strebe", SB, 0.05); n = int(h / 0.55)
    for j in range(n):
        q = j / n; d = 1.5 * (1 - q * 0.75)
        c = (x, y - d / 2, 0.1 + j * 0.55)
        if not gone(c): 
            for i in range(2): k.box((x + (i - .5) * w / 2 + 0.08 * (j % 2), y - d / 2, 0.1 + j * 0.55), (w / 2 * 0.98, d, 0.53), jit=0.03, rng=rng)
    k.build()

def window(x, y, z, w=0.62, h=1.5, lit=True):
    if gone((x, y, z)): return
    k = Kit("laibung", SB, 0.04)
    for s in (-1, 1):
        for j in range(3): k.box((x + s * (w / 2 + .14), y - 0.12, z - h / 2 + .25 + j * h / 3), (0.28 + .08 * (j % 2), 0.4, h / 3 * .95), jit=0.015, rng=rng)
    k.box((x, y - 0.18, z - h / 2 - .1), (w + .7, 0.55, 0.2)); 
    for i in range(5):
        a = math.pi * (i + .5) / 5; k.box((x + (w / 2 + .14) * math.cos(a), y - .12, z + h / 2 - .1 + (w / 2 + .14) * math.sin(a)), (0.28, 0.4, 0.34), Matrix.Rotation(-a, 3, "Y"), rng=rng)
    k.build()
    g = Kit("scheibe", GL if lit and state < 2 else DK, 0); g.box((x, y + 0.02, z + .05), (w, 0.12, h + w * .5)); g.build()
    b = Kit("sprossen", IR, 0); b.beam((x, y - .1, z - h / 2), (x, y - .1, z + h / 2 + w * .45), 0.06)
    for j in range(3): b.beam((x - w / 2, y - .1, z - h / 2 + .35 + j * .45), (x + w / 2, y - .1, z - h / 2 + .35 + j * .45), 0.05)
    b.build()

def hoarding(x0, x1, y, z, h=1.9, d=1.5):
    """Hölzerner Wehrgang auf Streben, mit eigenem Schindeldach."""
    k = Kit("hurde", WD, 0.02); n = int((x1 - x0) / 0.5)
    for i in range(n):
        x = x0 + (i + .5) * (x1 - x0) / n; hh = h * rng.uniform(0.96, 1.04)
        if gone((x, y - d, z + 1)): continue
        if i % 4 != 2: k.box((x, y - d, z + hh / 2), ((x1 - x0) / n * 0.95, 0.12, hh), jit=0.02, rng=rng)
        else:
            k.box((x, y - d, z + 0.35), ((x1 - x0) / n * .95, .12, .7), jit=.02, rng=rng); k.box((x, y - d, z + h - .2), ((x1 - x0) / n * .95, .12, .4), jit=.02, rng=rng)
        if i % 3 == 0: k.beam((x, y - 0.1, z - 1.5), (x, y - d + .1, z), 0.2); k.beam((x, y + .2, z - .05), (x, y - d - .25, z - .05), 0.22)
        k.beam((x, y - d - .5, z + h - .1), (x, y + .4, z + h + 1.0), 0.1)
    k.build(); t = Kit("hurdendach", TL, 0.012); sl = math.atan2(1.2, d + 0.9)
    for j in range(6):
        for i in range(int((x1 - x0 + .6) / 0.44)):
            p = Vector((x0 - .3 + (i + .5 * (j % 2) + .3) * .44, y - d - .55 + j * 0.36, z + h - .05 + j * 0.36 * math.tan(sl)))
            if not gone(p) and not (state and noise.noise(p) > .3): t.box(p, (.43, .62, .07), Matrix.Rotation(sl - .09, 3, "X"), .012, rng)
    t.build()

def rubble(piles):
    v, f = [], []; w = Kit("balken", WB if state else WD, 0.03)
    for x, y, r, h, n in piles:
        for _ in range(n):
            a, q = rng.uniform(0, 6.28), rng.random() ** 0.6; p = (x + r * q * math.cos(a), y + r * .55 * q * math.sin(a)); z = h * (1 - q) ** 1.1 * rng.uniform(0.5, 1.0)
            boulder(v, f, (*p, z), rng.uniform(0.18, 0.62) * (1.15 - q * .5), rng, 0.75, 2, 0.8)
        for _ in range(max(1, n // 22)):
            a = rng.uniform(0, 3.14); L = rng.uniform(1.2, 2.8); c = Vector((x + rng.uniform(-r, r) * .6, y - r * .3, h * .5 + .3))
            d = Vector((math.cos(a), rng.uniform(-.4, .4), rng.uniform(0.1, 0.8))).normalized() * L / 2; w.beam(c - d, c + d, .22)
    if v: mesh("schutt", v, f, RB)
    w.build()

def foot(x0, x1, y):
    v, f = [], []
    for i in range(int((x1 - x0) * 2.6)):
        r = 0.25 + 1.15 * rng.random() ** 2.6; boulder(v, f, (rng.uniform(x0, x1), y + rng.uniform(-1.4, .6), -r * .45 + rng.uniform(-.25, .1)), r, rng, .62, 3, .55)
    mesh("fels", v, f, stone("felsfuss", (0.25, 0.24, 0.225), (0.075, 0.073, 0.07), moss=.9, bricks=False), False)

if BLUE:
    # Mächtiger Rundbergfried mit Treppentürmchen, Palas mit Schieferdach, Torbau, eckiger Geschützturm
    tower("bergfried", (-11.2, 3.2), "rund", 5.0, 18.2, 1.25, .13, [(-2.6, 13.2, 1), (1.2, 11.0, 1), (-1.4, 6.4, 1), (2.6, 15.0, 0)], .6, 1.15)
    tower("treppenturm", (-13.4, 4.2), "rund", 1.95, 24.0, .5, .0, [(-.4, 21.6, 0), (.8, 19.6, 0)], .28, .0, False, 15.0, seed=2)
    roof((-13.4, 4.2), 2.05, 24.4, 30.6)
    tube("palas", (1.2, 5.4), outline((6.2, 2.8), 0, 160), -1, 10.4, .8, ST, seed=5, gone=GONE, core=RB); gable(-5.0, 7.4, 2.6, 8.2, 10.4, 15.6)
    for x in (-3.4, -.6, 4.6): window(x, 2.6, 9.0 if x > 4 else 9.3, .7, 1.3)
    curtain(-7.4, 6.6, -.6, 7.2, -1.2, 3.0, 4.4); hoarding(-3.6, 1.4, -1.8, 6.6)
    buttress(-5.6, -1.7, 1.2, 5.2); buttress(3.4, -1.7, 1.2, 5.2)
    tower("geschuetzturm", (8.6, -.6), (2.95, 2.75), 0, 15.0, .95, .10, [(-1.2, 11.2, 1), (1.1, 7.6, 1), (-1.0, 4.4, 1)], .5, .9, seed=4)
    window(8.9, -3.45, 12.4, .55, 1.0)
    foot(-18, 13.2, -3.4)
    if state: rubble([(4.6, -4.2, 2.4, 1.2, 42), (-15.4, -2.6, 2.2, 1.0, 36), (11.6, -4.0, 1.6, .9, 24)])
    if state > 1: rubble([(2.6, -3.9, 3.8, 3.2, 150), (-8.0, -3.4, 3.8, 3.0, 130), (-15.6, -2.4, 3.0, 2.0, 80), (11.4, -4.0, 2.4, 2.0, 70)])
else:
    # Achteckiger Donjon mit Hurde und Zeltdach, schlanker Wachturm, runder Geschützturm
    tower("donjon", (-8.2, 3.0), 8, 5.6, 16.4, 1.2, .10, [(-2.0, 12.6, 1), (1.6, 9.4, 1), (-1.6, 5.8, 1)], .55, 1.1)
    roof((-8.2, 3.0), 4.3, 17.4, 24.6, 8, .3)
    tower("wachturm", (-16.6, .6), "rund", 2.35, 20.4, .7, .10, [(-.3, 17.6, 1), (.5, 12.8, 0), (-.5, 8.2, 0)], .5, .9, seed=2)
    roof((-16.6, .6), 2.2, 21.6, 27.8)
    curtain(-14.6, 6.4, -.6, 6.6, 1.4, 2.8, 4.2)
    for x in (-12.4, -7.4, -3.0, 4.6): buttress(x, -1.7, 1.15, 4.8)
    window(-8.2, -2.5, 14.2, .8, 1.4); window(-5.2, -1.9, 12.6, .6, 1.1)
    hoarding(-1.4, 4.2, -1.8, 6.1)
    tower("geschuetzturm", (8.6, -.2), "rund", 3.05, 15.0, .95, .12, [(-1.1, 11.6, 1), (.9, 7.8, 1), (-.6, 4.4, 1)], .5, .9, seed=4)
    foot(-20, 13.0, -3.4)
    if state: rubble([(2.4, -4.2, 2.4, 1.2, 42), (-5.4, -3.6, 2.2, 1.1, 36), (-17.6, -2.8, 1.8, .9, 26)])
    if state > 1: rubble([(1.0, -3.9, 3.6, 3.0, 140), (-6.0, -3.5, 3.4, 2.8, 120), (-16.6, -2.6, 3.0, 2.6, 110), (11.4, -4.0, 2.2, 1.8, 60)])

camera(-24, 16, -4, 34, px); render(f"{out}/burg_{who}_{state}.png")
