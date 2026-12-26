"""Eine Burg, deren Architektur genau auf den Trefferflächen des Spiels steht. Beide Seiten haben dieselbe Geometrie,
nur Stein, Dach und Wappen unterscheiden sich. Bauzustände: 0 unversehrt, 1 beschädigt, 2 schwer zerstört, 3 eingestürzt (nur nach dem Ende des Gefechts).
Aufruf: python burg.py <blau|rot> <zustand> <zielordner> [bildpunkte] [abtastungen]

Trefferflächen aus scripts/battle/fortress.gd (ZONES), 1 Blender-Einheit = 10 Spieleinheiten:
  Palas -11,8..-2,2 x 0..13,8 | Bergfried -3,0..3,6 x 0..21,8 | Wehrmauer -2,2..11,6 x 0..6,4 | Geschützplattform 4,8..12,0 x 14,6..16,4
Alles Massive bleibt darin und füllt sie aus. Prüfung: tests/trefferflaechen.tscn"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *
who, state, out = sys.argv[1], int(sys.argv[2]), sys.argv[3]
px = float(sys.argv[4]) if len(sys.argv) > 4 else 32
reset(int(sys.argv[5]) if len(sys.argv) > 5 else 56); lights(); rng = random.Random(7)
BLUE = who == "blau"
soot = [0, 0.5, 0.85, 0.8][state]
ST = stone("mauer", soot=soot, light=(0.42, 0.40, 0.36) if BLUE else (0.375, 0.35, 0.325))
SB = stone("quader", bricks=False, soot=soot * 0.7, moss=0.45, light=(0.46, 0.44, 0.39) if BLUE else (0.41, 0.38, 0.35))
RB = stone("schutt", bricks=False, moss=0.12, soot=soot * 0.4, light=(0.40, 0.375, 0.33), dark=(0.13, 0.12, 0.11))
WD = wood("eiche"); WB = wood("verkohlt", burnt=True); IR = plain("eisen", (0.085, 0.085, 0.09), 0.5, 0.85)
TL = tiles("dach", (0.055, 0.085, 0.13), (0.13, 0.17, 0.215)) if BLUE else tiles("dach", (0.20, 0.055, 0.03), (0.36, 0.13, 0.065))
DK = plain("dunkel", (0.016, 0.014, 0.013), 1.0)
def lamp():
    """Kerzenlicht hinter altem Glas: ungleichmäßig, unten heller."""
    m = M("licht"); c = m.mix((0.55, 0.13, 0.02), (1.0, 0.50, 0.13), m.ramp(m.noise(1.3, 4, .6, m.coord()), [(.3, 0.0), (.7, 1.0)])); m.l.new(c, m.p.inputs["Emission Color"]); m.p.inputs["Emission Strength"].default_value = .85
    return m.done((0, 0, 0), 1.0)
GL = lamp()
FA = plain("farbe", (0.055, 0.115, 0.30) if BLUE else (0.36, 0.035, 0.022), 0.6, grain=.25)
FB = plain("zeichen", (0.62, 0.62, 0.58) if BLUE else (0.62, 0.39, 0.09), 0.5, 0.0 if BLUE else 0.5, grain=.2)
LF = plain("efeu", (0.055, 0.085, 0.022), 0.75, scale=2.0)
SI, CO = math.sin(math.radians(7)), math.cos(math.radians(7))
def H(s, y): """Höhe z, die in der Tiefe y im Bild auf der Höhe s erscheint."""; return (s - y * SI) / CO
q0 = Vector((3.7, 1.9, 8.8))
def nz(p, s=0.5): return noise.noise(Vector(p) * s + q0) + 0.5 * noise.noise(Vector(p) * s * 2.3 + q0)

# Schäden: (ab Zustand, Mitte, Halbachsen). Nur die Vorderseite bricht, dahinter bleibt Mauerwerk stehen: Die Trefferfläche bleibt gefüllt.
ZONES = [(1, (-1.7, -1.2, 14.0), (1.5, 1.5, 1.7)), (1, (-6.3, 1.0, 11.4), (1.7, 1.5, 1.5)), (1, (8.7, -3.7, 3.7), (1.35, 1.2, 1.3)), (1, (-2.3, -1.5, 21.4), (0.8, 0.9, 1.1)), (1, (-10.7, -0.2, 9.7), (0.9, 1.0, 1.1)),
         (2, (-7.9, 0.4, 5.0), (1.9, 1.3, 2.3)), (2, (1.7, -1.2, 9.6), (1.7, 1.4, 2.4)), (2, (3.3, -1.9, 19.9), (1.0, 0.9, 1.3)), (2, (2.2, -3.7, 3.4), (1.5, 1.2, 1.5)), (2, (-10.4, -0.4, 13.6), (1.6, 1.8, 0.8)), (2, (0.6, 0.4, 21.2), (1.8, 1.7, 1.3))]
FALLS = [(2, 5.0, 8.2, -5, -2.4, 6.6, 4.9), (2, -9.0, -3.2, -0.2, 2.6, 12.9, 9.6)]
# Eingestürzte Burg (Zustand 3): So hoch stehen die Mauerreste noch (x, Höhe)
CUT = [(-13, 5.2), (-10.6, 5.6), (-9.0, 3.6), (-6.5, 1.8), (-4.2, 2.6), (-2.9, 5.6), (-1.2, 7.2), (.6, 5.0), (2.2, 3.2), (3.6, 2.6), (4.6, 4.0), (5.6, 3.4), (7.4, 2.2), (9.0, 3.0), (10.4, 4.3), (13, 3.6)]
def cut(x):
    for (a, h), (b, k) in zip(CUT, CUT[1:]):
        if a <= x <= b: return h + (k - h) * (x - a) / (b - a)
    return 3.0
def gone(p, grow=0.0):
    if state == 3: return p[2] > cut(p[0]) + nz(p, .7) * 1.3 - grow
    for s, x0, x1, y0, y1, a, b in FALLS:
        if state >= s and x0 < p[0] < x1 and y0 < p[1] < y1 and p[2] > a + (b - a) * (p[0] - x0) / (x1 - x0) + nz(p, .55) * 1.1 - grow * 1.6: return True
    for s, c, r in ZONES:
        if state >= s:
            d = math.sqrt(sum(((p[i] - c[i]) / max(.3, r[i] + grow)) ** 2 for i in range(3)))
            if d + nz(p) * 0.42 < 1.0: return True
    return False
GONE = gone if state else None

def slits(x0, y, lst):
    k = Kit("scharten", DK, 0); sl = Kit("schartensteine", SB, .04)
    for x, s, cross in lst:
        z = H(s, y); x += x0
        if gone((x, y, z)): continue
        k.box((x, y + .05, z), (0.24, .5, 1.7))
        if cross: k.box((x, y + .05, z + .15), (.9, .5, .24))
        sl.box((x, y - .03, z - 1.02), (.8, .5, .24), jit=.02, rng=rng); sl.box((x, y - .03, z + 1.02), (.7, .46, .26), jit=.02, rng=rng)
    k.build(); sl.build()

def block(name, x0, x1, y0, y1, s1, wall=1.0, seed=0, dark=True):
    """Rechteckiger Mauerkörper von x0 bis x1, Vorderseite y0. Eckquader, Dunkelheit und Decken im Inneren."""
    c, h = ((x0 + x1) / 2, (y0 + y1) / 2), ((x1 - x0) / 2, (y1 - y0) / 2); z1 = H(s1, y0)
    tube(name, c, outline(h, 0, 200), -1.5, z1, wall, ST, 0.0, seed=seed, gone=GONE, core=RB, rough=.06)
    k = Kit("eckquader", SB, .05); j = 0; z = 0.1
    while z < z1 - .3:
        for s in (-1, 1):
            w = .95 if (j + (s > 0)) % 2 else .6; x = (x1 - w / 2 + .06) if s > 0 else (x0 + w / 2 - .06)
            if not gone((x, y0, z)): k.box((x, y0 + .22, z), (w, .62, .58), jit=.025, rng=rng)
        z += .62; j += 1
    k.build()
    if dark: d = Kit("innen", DK, 0); d.box((c[0], (y0 + y1) / 2 + .3, z1 / 2 - .4), (x1 - x0 - .3, .2, z1 + .2)); d.build()
    k = Kit("decken", WB if state >= 2 else WD); z = 3.4
    while z < z1 - .6:
        for i in range(int((x1 - x0 - 1.2) / .6)):
            x = x0 + .9 + i * .6
            if not gone((x, y0 + .6, z), -.8): k.box((x, y0 + 1.7, z), (.42, 1.9, .28), jit=.03, rng=rng)
        z += 3.7
    k.build()

def parapet(x0, x1, yf, yb, s0, s1, corbels=True, mw=1.0, gap=.62):
    """Zinnen mit geradem Abschluss auf der Bildhöhe s1. Die hintere Reihe steht versetzt und schließt im Bild die Lücken."""
    k = Kit("zinnen", SB, .055); hh = s1 - s0
    for row, y in enumerate((yf, yb)):
        z0, z1 = H(s0, y), H(s1 - .04 * row, y); n = max(1, round((x1 - x0 + gap) / (mw + gap))); t = (x1 - x0 + gap) / n; w = t - gap
        m = max(2, round((x1 - x0) / .85)); base = z0 + (z1 - z0) * .42
        for j in range(2):
            for i in range(m + j):
                a = max(x0, x0 + (i - .5 * j) * (x1 - x0) / m); b = min(x1, x0 + (i + 1 - .5 * j) * (x1 - x0) / m); c = ((a + b) / 2, y + .3 * (1 - 2 * row), z0 + (base - z0) * (j + .5) / 2)
                if not gone(c): k.box(c, (b - a + .03, .62, (base - z0) / 2 + .03), jit=.02, rng=rng)
        for i in range(n + row):
            a = x0 + (i - .5 * row) * t; b = min(x1, a + w); a = max(x0, a); c = Vector(((a + b) / 2, y + .3 * (1 - 2 * row), (base + z1 - .16) / 2))
            if b - a < .25 or gone(c): continue
            k.box(c, (b - a, .6, z1 - .16 - base), jit=.03, rng=rng); k.box((c.x, c.y, z1 - .09), (b - a + (.0 if a <= x0 or b >= x1 else .1), .78, .18), jit=.015, rng=rng)
        if row == 0 and corbels:
            m = round((x1 - x0) / .82)
            for i in range(m):
                x = x0 + (i + .5) * (x1 - x0) / m
                if gone((x, y, z0 - .5)): continue
                k.box((x, y + .30, z0 - .2), (.42, .62, .42), jit=.02, rng=rng); k.box((x, y + .42, z0 - .56), (.36, .42, .36), jit=.02, rng=rng)
    k.build()

def turret(x, y, r, s0, s1, seed=0, corbel=False, slit=()):
    """Runder Eckturm, oben gerade auf der Bildhöhe s1."""
    zt = H(s1, y - r); par = 1.55; zb = zt - par
    tube("eckturm%d" % seed, (x, y), outline("rund", r * .9, 72), -1.5 if not corbel else H(s0, y), zb, .4, ST, 0.03, seed=seed, gone=GONE, core=RB, rough=.05)
    k = Kit("turmzinnen", SB, .05)
    if corbel:
        for j in range(4):
            q = 1 - j * .24
            for i in range(14):
                a = i * math.tau / 14; c = Vector((x + r * .86 * q * math.cos(a), y + r * .86 * q * math.sin(a), H(s0, y) - .16 - j * .34))
                if not gone(c): k.box(c, (.42 * q + .1, .34, .36), Matrix.Rotation(a + math.pi / 2, 3, "Z"), .02, rng)
    n = 7 if r < 1.2 else 8
    for i in range(24):
        a = i * math.tau / 24; c = Vector((x + (r - .2) * math.cos(a), y + (r - .2) * math.sin(a), 0))
        for j in range(2):
            c.z = zb + .1 + j * .38
            if not gone(c): k.box(c, (r * .29, .4, .4), Matrix.Rotation(a + math.pi / 2, 3, "Z"), .015, rng)
    for i in range(n * 2):
        a = (i + .25) * math.pi / n; back = math.sin(a) > .15
        if i % 2 and not back: continue
        c = Vector((x + (r - .2) * math.cos(a), y + (r - .2) * math.sin(a), 0)); top = H(s1 - (.05 if back else 0), c.y); c.z = (zb + .6 + top) / 2
        if gone(c): continue
        k.box(c, (r * .52, .4, top - zb - .72), Matrix.Rotation(a + math.pi / 2, 3, "Z"), .02, rng); c.z = top - .07; k.box(c, (r * .56, .5, .15), Matrix.Rotation(a + math.pi / 2, 3, "Z"), .01, rng)
    k.build()
    if gone((x, y - r, zb)) or gone((x, y, zt - .6)): zb -= 2.6  # Turmkrone fehlt: kein dunkler Kern über der Bruchkante
    d = Kit("turmdunkel", DK, 0); d.box((x, y + .15, (zb + (-1 if not corbel else H(s0, y))) / 2), (r * 1.3, r * .3, zb - (-1 if not corbel else H(s0, y)))); d.build()
    slits(x, y - r * .92, slit)

def gable(x0, x1, y0, ym, s0, s1, over=.35, dormers=()):
    """Satteldach, First entlang x: von vorn ein geschlossenes Rechteck. Die hintere Dachhälfte bleibt immer stehen."""
    k = Kit("satteldach", TL, .012); w = Kit("stuhl", WB if state >= 2 else WD); z0, z1 = H(s0, y0 - over), H(s1, ym) - .12
    W, h = ym - y0 + over, z1 - z0; L = math.hypot(h, W); sl = math.atan2(h, W); n = int(L / .34); m = int((x1 - x0) / .44)
    for side in (-1, 1):
        for j in range(n + 1):
            q = min(1, j * .34 / L)
            for i in range(m + 1):
                x = x0 + (i + .5 * (j % 2)) * (x1 - x0) / m; x = min(max(x, x0 + .2), x1 - .2); p = Vector((x, ym + side * W * (1 - q), z0 + h * q))
                if side < 0 and (gone(p) or (state and noise.noise(p * .8) > (.40 if state == 1 else .02))): continue
                if side > 0 and state and noise.noise(p * 1.3) > .5: continue
                k.box(p, (.43, .60, .07), Matrix.Rotation(-side * sl + side * .09, 3, "X") @ Matrix.Rotation(rng.uniform(-.05, .05), 3, "Z"), .012, rng)
        r = int((x1 - x0) / .95)
        for i in range(r + 1):
            x = x0 + .15 + (x1 - x0 - .3) * i / r; a, b = Vector((x, ym + side * W, z0 - .12)), Vector((x, ym, z1 - .12))
            for s in range(5):
                p, q2 = a.lerp(b, s / 5), a.lerp(b, (s + 1) / 5)
                if side > 0 or not gone(p.lerp(q2, .5), -.9 if state == 1 else -.75): w.beam(p, q2, .19)
        for q in (.33, .66):
            w.beam((x0 + .1, ym + side * W * (1 - q), z0 + h * q - .2), (x1 - .1, ym + side * W * (1 - q), z0 + h * q - .2), .17)
    d = Kit("dachboden", DK, 0); d.box(((x0 + x1) / 2, ym + .25, (z0 + z1) / 2 - .25), (x1 - x0 - .2, .12, h - .2)); d.build()
    for i in range(int((x1 - x0) / .7)):
        p = Vector((x0 + .35 + i * (x1 - x0 - .7) / max(1, int((x1 - x0) / .7) - 1), ym, z1 + .06))
        if not gone(p): k.box(p, (.74, .42, .16), jit=.02, rng=rng)
    k.build(); w.build()
    for x, s in dormers:
        q = (H(s, ym) - z0) / h; y = ym - W * (1 - q) - .15; z = H(s, y)
        if gone((x, y, z)) or state >= 2: continue
        g = Kit("gaube", WD, .03); g.box((x, y + .5, z), (1.05, 1.3, 1.15), jit=.02, rng=rng); g.build()
        g = Kit("gaubenlicht", GL if state < 2 else DK, 0); g.box((x, y - .17, z + .02), (.5, .06, .62)); g.build()
        g = Kit("gaubenkreuz", IR, 0); g.beam((x, y - .21, z - .32), (x, y - .21, z + .34), .06); g.beam((x - .26, y - .21, z + .05), (x + .26, y - .21, z + .05), .05); g.build()
        g = Kit("gaubendach", TL, .012)
        for e in (-1, 1):
            for j in range(3):
                for i in range(4): g.box((x + e * (.68 - j * .26), y - .22 + i * .42, z + .58 + j * .24), (.36, .46, .07), Matrix.Rotation(e * .72, 3, "Y"), .012, rng)
        g.build()

def curtain(x0, x1, yf, yb, s1, gate, gw, gh):
    y, d, h = (yf + yb) / 2, (yb - yf) / 2, H(s1, yf); n = 18
    arc = [(gate + gw / 2 * math.cos(math.pi - i * math.pi / n), gh - gw / 2 + gw * .62 * math.sin(i * math.pi / n)) for i in range(n + 1)]
    def open_(p): return (abs(p[0] - gate) < gw / 2 + .1 and p[2] < gh - gw / 2 + gw * .62 * math.sqrt(max(0, 1 - ((p[0] - gate) / (gw / 2 + .1)) ** 2))) or gone(p)
    tube("wehrmauer", ((x0 + x1) / 2, y), outline(((x1 - x0) / 2, d), 0, 256), -1.5, h, .9, ST, 0.0, seed=3, gone=open_, core=RB, rough=.06)
    k = Kit("bogensteine", SB, .05)
    for i in range(n):
        a, b = arc[i], arc[i + 1]; m = Vector(((a[0] + b[0]) / 2, yf - .1, (a[1] + b[1]) / 2)); e = Vector((b[0] - a[0], 0, b[1] - a[1])); nr = Vector((-e.z, 0, e.x)).normalized()
        if not gone(m): k.box(m + nr * .34, (.74, .5, e.length * .94), Matrix((nr, Vector((0, 1, 0)), e.normalized())).transposed(), .02, rng)
    for s in (-1, 1):
        for j in range(int((gh - gw / 2) / .62) + 2): k.box((gate + s * (gw / 2 + .32 + .09 * (j % 2)), yf - .1, -.4 + j * .62), (.70 + .2 * (j % 2), .5, .58), jit=.02, rng=rng)
    k.build(); g = Kit("fallgitter", IR, .025); y = yf + .75
    if state < 2:
        for i in range(int(gw / .42) + 1): g.beam((gate - gw / 2 + i * .42, y, 0), (gate - gw / 2 + i * .42, y, gh + .3), .1)
        for j in range(int(gh / .55) + 1): g.beam((gate - gw / 2, y + .05, .4 + j * .55), (gate + gw / 2, y + .05, .4 + j * .55), .09)
    else:
        for i in range(6): g.beam((gate - gw / 2 + i * .5, y - .3 - i * .08, 0), (gate - gw / 2 + i * .55 + .1, y, gh * (.55 + .09 * (i * 3 % 5))), .1)
    g.build(); d = Kit("schwarz", DK, 0); top = h - .3 if state < 3 else 2.4; d.box(((x0 + x1) / 2, yb - .7, top / 2 - .05), (x1 - x0 - .4, .15, top)); d.build()

def buttress(x, y, w, s1, d0=1.2):
    k = Kit("strebe", SB, .05); h = H(s1, y); n = int(h / .55)
    for j in range(n):
        d = d0 * (1 - j / n * .7)
        if not gone((x, y - d / 2, .1 + j * .55)):
            for i in range(2): k.box((x + (i - .5) * w / 2 + .06 * (j % 2), y - d / 2, .1 + j * .55), (w / 2 * .98, d, .53), jit=.03, rng=rng)
    k.box((x, y - .22, .1 + n * .55), (w * 1.06, .62, .2), Matrix.Rotation(.5, 3, "X"), .02, rng); k.build()

def band(x0, x1, y, s):
    """Gesims."""
    k = Kit("gesims", SB, .04); n = round((x1 - x0) / 1.1)
    for i in range(n):
        x = x0 + (i + .5) * (x1 - x0) / n
        if not gone((x, y, H(s, y))): k.box((x, y - .02, H(s, y)), ((x1 - x0) / n * .98, .42, .26), jit=.015, rng=rng)
    k.build()

def window(x, y, s, w=.62, h=1.5, lit=True):
    z = H(s, y)
    if gone((x, y, z), .2): return
    k = Kit("laibung", SB, .04)
    for e in (-1, 1):
        for j in range(3): k.box((x + e * (w / 2 + .14), y - .12, z - h / 2 + .25 + j * h / 3), (.28 + .08 * (j % 2), .4, h / 3 * .95), jit=.015, rng=rng)
    k.box((x, y - .18, z - h / 2 - .1), (w + .7, .55, .2))
    for i in range(6):
        a = math.pi * (i + .5) / 6; k.box((x + (w / 2 + .14) * math.cos(a), y - .12, z + h / 2 - .1 + (w / 2 + .3) * math.sin(a)), (.28, .4, .32), Matrix.Rotation(-a, 3, "Y"), rng=rng)
    k.build(); g = Kit("scheibe", GL if lit and state < 2 else DK, 0); g.box((x, y - .02, z + .05), (w, .12, h + w * .6)); g.build()
    b = Kit("sprossen", IR, 0); b.beam((x, y - .12, z - h / 2), (x, y - .12, z + h / 2 + w * .5), .06)
    for j in range(int(h / .45)): b.beam((x - w / 2, y - .12, z - h / 2 + .35 + j * .45), (x + w / 2, y - .12, z - h / 2 + .35 + j * .45), .05)
    b.build()

def crest(x, y, s, k=1.0):
    """Wappenstein: Wellen für Blau, Sonne für Rot, wie auf den Schilden der Truppen."""
    z = H(s, y)
    if gone((x, y, z)): return
    def plate(name, pts, y0, d, mat):
        n = len(pts); v = [(x + a * k, y0, z + b * k) for a, b in pts] + [(x + a * k, y0 + d, z + b * k) for a, b in pts]
        o = mesh(name, v, [tuple(range(n))] + [(i, i + n, (i + 1) % n + n, (i + 1) % n) for i in range(n)], mat); b = o.modifiers.new("b", "BEVEL"); b.width = .025; b.segments = 2
    def shield(g): return [(-1 * g, 1.15 * g), (-1 * g, .1 * g)] + [(-math.cos(i * math.pi / 20) * g, .1 * g - 1.4 * g * math.sin(i * math.pi / 20) ** 1.0) for i in range(1, 10)] + [(0, -1.35 * g)] + [(math.cos(i * math.pi / 20) * g, .1 * g - 1.4 * g * math.sin(i * math.pi / 20)) for i in range(9, 0, -1)] + [(1 * g, .1 * g), (1 * g, 1.15 * g)]
    plate("wappenrand", shield(1.16), y - .16, .4, SB); plate("wappenfeld", shield(.98), y - .22, .1, FA)
    if BLUE:
        for j in range(3):
            w = .74 - .12 * j; zc = .62 - j * .55; up = [(-w + i * w / 20, zc + .12 * math.sin(i * math.pi / 7) + .1) for i in range(41)]; plate("welle", up + [(a, b - .2) for a, b in reversed(up)], y - .28, .1, FB)
    else:
        plate("sonne", [((.34 if i % 2 else .82) * math.cos(i * math.pi / 12), .0 + (.34 if i % 2 else .82) * math.sin(i * math.pi / 12)) for i in range(24)], y - .28, .1, FB); plate("sonnenkern", [(.24 * math.cos(i * math.tau / 20), .24 * math.sin(i * math.tau / 20)) for i in range(20)], y - .34, .1, FA)

def platform(x0, x1, yf, yb, s0, s1, foot_s):
    """Geschützplattform: offenes Holzgerüst auf der Wehrmauer, massiv ist nur die Bohlenbrüstung."""
    mt = WB if state >= 2 else WD; k = Kit("geruest", mt, .03); a, b = x0 + .75, x1 - .75
    for y in (yf, yb):
        zt, zb = H(s0, y) + .1, H(foot_s, y) - .8
        for x in (a, b): k.beam((x, y, zb), (x, y, zt), .44)
        for q, r in ((a, b), (b, a)):
            if state >= 2 and q > r and y == yf: k.beam((q, y - .05, zb + 2.4), ((q + r) / 2 + .4, y - .05, zb + 5.4), .2); continue
            k.beam((q, y - .05, zb + 2.2), (r, y - .05, zt - 1.0), .2)
        k.beam((a - .5, y - .1, zb + 1.9), (b + .5, y - .1, zb + 1.9), .24); k.beam((a - .5, y - .1, zt - .7), (b + .5, y - .1, zt - .7), .24)
        for x, e in ((a, 1), (b, -1)): k.beam((x + e * .1, y, zt - 2.0), (x + e * 1.4, y, zt - .1), .2)
    for x in (a, b): k.beam((x, yf, H(s0, yf) - .3), (x, yb, H(s0, yb) - .3), .26)
    if state < 2:  # Leiter zur Plattform
        u, o2 = Vector((b - 1.9, yf + .5, H(foot_s, yf) - .3)), Vector((b - 1.2, yf + .9, H(s0, yf) + .1))
        for e in (-.32, .32): k.beam(u + Vector((e, 0, 0)), o2 + Vector((e, 0, 0)), .13)
        for i in range(14): c = u.lerp(o2, (i + .7) / 14.5); k.beam(c - Vector((.36, .04, 0)), c + Vector((.36, -.04, 0)), .1)
    n = 13
    for i in range(n):  # Bohlenbelag
        x = x0 + (i + .5) * (x1 - x0) / n; k.box((x, (yf + yb) / 2 - .1, H(s0, yf) + .28), ((x1 - x0) / n * .96, yb - yf + 1.0, .2), jit=.02, rng=rng)
    k.beam((x0 + .1, yf - .5, H(s0, yf - .5) + .16), (x1 - .1, yf - .5, H(s0, yf - .5) + .16), .3)
    for y in (yf - .45, yb + .3):
        lo, hi = H(s0 + .25, y), H(s1 - .05, y)
        for i in range(n):
            x = x0 + (i + .5) * (x1 - x0) / n
            if state >= 2 and y < yf and i in (3, 8): hi2 = lo + (hi - lo) * .55
            else: hi2 = hi - rng.uniform(0, .07)
            k.box((x, y, (lo + hi2) / 2), ((x1 - x0) / n * .95, .16, hi2 - lo), jit=.02, rng=rng)
    k.box(((x0 + x1) / 2, yf - .5, H(s1, yf - .5) - .1), (x1 - x0, .3, .17), jit=.01, rng=rng); k.build()
    g = Kit("beschlag", IR, .015)
    for x in (a, b):
        g.box((x, yf - .56, H((s0 + s1) / 2, yf - .5)), (.2, .06, s1 - s0 - .2))
        for q in (.28, .55): g.box((x, yf, H(foot_s + (s0 - foot_s) * q, yf)), (.42, .42, .16))
    g.build()
    for i, x in enumerate((x0 + 2.0, (x0 + x1) / 2, x1 - 2.0)):
        if state and i == 0 or state >= 2 and i == 2: continue
        y, z = yf - .62, H((s0 + s1) / 2 + .02, yf - .6); r = .62; f = Kit("rundschild", FA if i != 1 else FB, .03)
        o = mesh("rundschild", [(x, y - .16, z)] + [(x + r * math.cos(j * math.tau / 28), y, z + r * math.sin(j * math.tau / 28)) for j in range(28)], [(0, 1 + (j + 1) % 28, 1 + j) for j in range(28)], FA if i != 1 else FB, True)
        e = Kit("schildrand", IR, .01)
        for j in range(28):
            c = (j + .5) * math.tau / 28; e.box((x + r * math.cos(c), y - .01, z + r * math.sin(c)), (.1, .1, .16), Matrix.Rotation(-c, 3, "Y"))
        e.box((x, y - .19, z), (.24, .12, .24), Matrix.Rotation(.785, 3, "Y")); e.build()

def hoarding(x0, x1, y, s0, s1, d=1.0):
    """Hölzerner Wehrgang über dem Tor mit eigenem Schindeldach."""
    k = Kit("hurde", WB if state >= 2 else WD, .02); n = round((x1 - x0) / .42); yv = y - d; hi = s1 - .78
    for i in range(n):
        x = x0 + (i + .5) * (x1 - x0) / n; a, b = H(s0, yv), H(hi, yv)
        if gone((x, yv + .6, (a + b) / 2)): continue
        if i % 3 == 1: k.box((x, yv, a + .22), ((x1 - x0) / n * .95, .12, .44), jit=.015, rng=rng); k.box((x, yv, b - .1), ((x1 - x0) / n * .95, .12, .2), jit=.015, rng=rng); k.box((x, yv + .5, (a + b) / 2), (.4, .05, b - a), rng=rng)
        else: k.box((x, yv, (a + b) / 2), ((x1 - x0) / n * .95, .12, b - a), jit=.015, rng=rng)
        if i % 2 == 0: k.beam((x, y, a - .75), (x, yv + .1, a), .17)
    k.beam((x0, yv - .04, H(s0, yv) + .02), (x1, yv - .04, H(s0, yv) + .02), .2); k.build(); t = Kit("hurdendach", TL, .012); w = Kit("hurdensparren", WB if state >= 2 else WD, .02)
    z0, z1 = H(hi - .08, yv - .4), H(s1, y + .5); L = math.hypot(y + .5 - yv + .4, z1 - z0); sl = math.atan2(z1 - z0, y + .5 - yv + .4); m = round((x1 - x0 + .2) / .4)
    for j in range(int(L / .33) + 1):
        q = min(.98, j * .33 / L)
        for i in range(m):
            p = Vector((x0 - .1 + (i + .5 + .25 * (j % 2 * 2 - 1)) * (x1 - x0 + .2) / m, yv - .4 + (y + .9 - yv) * q, z0 + (z1 - z0) * q))
            if not (gone(p) or state and noise.noise(p * .9) > (.35 if state == 1 else 0)): t.box(p, (.39, .56, .07), Matrix.Rotation(sl - .09, 3, "X"), .012, rng)
    for i in range(6): x = x0 + .1 + (x1 - x0 - .2) * i / 5; w.beam((x, yv - .4, z0 - .1), (x, y + .5, z1 - .1), .13)
    t.build(); w.build()

def ivy(x, y, h, w, seed):
    g = random.Random(seed); k = Kit("efeu%d" % seed, LF, 0)
    for i in range(int(h * 210)):
        q = g.random() ** 1.25; p = (x + g.gauss(0, w) * (1 - q * .55) + .35 * math.sin(q * 7 + seed), y - g.uniform(.02, .22), q * h)
        if gone(p) or not -11.7 < p[0] < 11.5: continue
        r = g.uniform(.09, .2); k.box(p, (r, .03, r), Matrix.Rotation(g.uniform(-.9, .9), 3, "X") @ Matrix.Rotation(g.uniform(0, 3), 3, "Y") @ Matrix.Rotation(g.uniform(-.8, .8), 3, "Z"), .02, g)
    k.build()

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

def foot(x0, x1, y, big=1.0):
    v, f = [], []
    for i in range(int((x1 - x0) * 3.0)):
        r = (.22 + .75 * rng.random() ** 2.4) * big; x = min(max(rng.uniform(x0, x1), x0 + r * .8), x1 - r * .8); boulder(v, f, (x, y + rng.uniform(-1.0, .4), -r * .55 + rng.uniform(-.3, .0)), r, rng, .62, 3, .55)
    mesh("fels", v, f, stone("felsfuss%d" % (y * 10), (.25, .24, .225), (.075, .073, .07), moss=.9, bricks=False), False)

def ruin():
    """Nach dem Einsturz: Mauerstümpfe, Schutthaufen, verkohlte Balken und Dachziegel."""
    block("palas", -11.55, -2.3, .6, 5.6, 7.0, .8, 5, False); block("bergfried", -2.85, 3.45, -1.2, 4.4, 9.2, 1.1, 8, False)
    curtain(-2.2, 10.9, -3.7, -1.5, 5.1, 5.4, 3.0, 3.75)
    for x in (-8.15, -6.0): buttress(x, .6, .7, 2.2, 1.0)
    for x in (-1.5, 1.35, 3.1, 7.7): buttress(x, -3.7, .85, 2.4)
    ivy(-10.6, -.35, 3.4, .42, 21); ivy(9.0, -3.75, 2.2, .42, 22)
    foot(-11.8, -2.0, -.7); foot(-11.8, -1.6, -1.6, 1.25); foot(-2.4, 11.9, -4.3); foot(-2.6, 11.9, -5.2, 1.25)
    piles = [(-6.8, -.9, 3.9, 2.5, 230), (-3.4, -1.6, 2.6, 2.2, 120), (.8, -4.7, 3.4, 2.9, 240), (5.6, -4.8, 3.4, 2.1, 200), (9.0, -4.7, 2.4, 1.6, 90), (-6.0, 3.2, 4.0, 3.4, 160), (.8, 1.6, 3.0, 4.2, 160)]
    rubble(piles)
    t = Kit("ziegelbruch", TL, .012); w = Kit("truemmerbalken", WB, .03)
    for x, y, r, h, n in piles:
        for _ in range(int(n * .75)):   # Dachziegel obenauf
            a, q = rng.uniform(0, 6.28), rng.random() ** .6; z = h * (1 - q) ** 1.1 + rng.uniform(.12, .4)
            t.box((x + r * q * math.cos(a), y + r * .55 * q * math.sin(a), z), (.42, .56, .07), Euler3(rng), .012, rng)
        for _ in range(max(2, n // 45)):
            a = rng.uniform(.2, 2.9); L = rng.uniform(2.0, 4.2); c = Vector((x + rng.uniform(-r, r) * .5, y - r * .1, h * .62)); d = Vector((math.cos(a), rng.uniform(-.3, .3), abs(math.sin(a)) * .9 + .1)).normalized() * L
            w.beam(c - d * .2, c + d * .6, .24)
    t.build(); w.build()

def Euler3(g): return Matrix.Rotation(g.uniform(-.7, .7), 3, "X") @ Matrix.Rotation(g.uniform(-.5, .5), 3, "Y") @ Matrix.Rotation(g.uniform(0, 3.1), 3, "Z")

def castle():
    # Palas: rechteckig, Schieferdach mit First quer zum Blick, runder Eckturm
    block("palas", -11.55, -2.3, .6, 5.6, 8.7, .8, 5); gable(-10.1, -2.4, .6, 3.1, 8.6, 13.8, dormers=((-7.6, 10.7), (-4.6, 10.7)))
    band(-9.4, -2.8, .55, 8.35); band(-9.4, -2.8, .55, 3.1)
    for x in (-8.15, -6.0, -3.9): window(x, .6, 5.75, .85, 2.7)
    for x in (-9.2, -7.08, -4.95): buttress(x, .6, .7, 7.4, 1.0)
    slits(0, .6, [(-8.15, 1.7, 0), (-6.0, 1.7, 0), (-3.9, 1.7, 0)])
    turret(-10.55, .9, 1.27, 0, 13.8, 1, slit=[(0, 10.4, 1), (.1, 6.4, 0), (-.1, 3.0, 0)])
    # Bergfried: Wehrgang mit Konsolen, zwei Ecktürmchen, dazwischen das Dach der Türmerstube
    block("bergfried", -2.85, 3.45, -1.2, 4.4, 17.6, 1.1, 8); parapet(-3.0, 3.6, -1.65, 4.0, 17.3, 19.2)
    block("tuermerstube", -2.0, 2.6, .6, 3.6, 19.4, .5, 9, True); gable(-2.35, 2.95, .6, 2.2, 18.9, 21.8, .3)
    turret(-2.05, -.75, .97, 17.2, 21.8, 11, True); turret(2.65, -.75, .97, 17.2, 21.8, 12, True)
    band(-2.85, 3.45, -1.25, 12.0); window(.3, -1.2, 14.4, .95, 2.0); window(-1.75, -1.2, 14.2, .5, 1.1); window(2.35, -1.2, 14.2, .5, 1.1); slits(0, -1.2, [ (-1.7, 9.6, 1), (2.3, 9.6, 1)])
    crest(.3, -1.25, 9.7, 1.0)
    # Wehrmauer mit Tor und rundem Eckturm
    curtain(-2.2, 10.9, -3.7, -1.5, 5.1, 5.4, 3.0, 3.75); hoarding(3.6, 7.2, -4.1, 4.55, 6.4); parapet(-2.2, 9.2, -4.0, -1.7, 4.75, 6.4)
    turret(10.3, -2.75, 1.3, 0, 6.4, 13, slit=[(0, 2.9, 1)])
    for x in (-1.5, 1.35, 3.1, 7.7): buttress(x, -3.7, .85, 3.9)
    slits(0, -3.7, [(-.1, 2.6, 1), (2.2, 2.6, 0), (8.6, 2.6, 0)])
    platform(4.8, 12.0, -3.0, -.6, 14.6, 16.4, 5.4)
    ivy(-10.6, -.35, 5.6, .42, 21); ivy(9.0, -3.75, 3.3, .42, 22); ivy(-2.0, -3.75, 3.8, .3, 23)
    foot(-11.8, -2.0, -.7); foot(-11.8, -1.6, -1.6, 1.25); foot(-2.4, 11.9, -4.3); foot(-2.6, 11.9, -5.2, 1.25)
    if state: rubble([(8.6, -4.6, 1.9, 1.1, 40), (-6.6, -.6, 2.0, .9, 34), (-1.0, -4.6, 1.2, .7, 18)])
    if state > 1: rubble([(2.4, -4.7, 3.2, 2.2, 120), (-7.8, -.7, 3.2, 2.0, 110), (8.8, -4.7, 2.4, 1.7, 70)])

if state == 3: ruin()
else: castle()
camera(-13.0, 13.0, -2.5, 23.5, px); render(f"{out}/burg_{who}_{state}.png")
