"""Katapult mit denselben Werkstoffen, demselben Licht und derselben Kamera wie die Truppen (krieger.py), eigener Entwurf. Aufruf:
python katapult.py <team 0|1> <zielordner> [bilder-von] [bilder-bis] [bildpunkte je Meter]
Bilder: 0–9 Stand (geladen, Wimpel weht) · 10–37 Schuss, Spannen, Laden (14 = Anschlag des Arms) · 38–51 Zerstörung · 52–67 nur die Räder.
Die Räder sind eine eigene Ebene, damit sie auch rollen können, während der Arm gespannt wird."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *
team, out = int(sys.argv[1]), sys.argv[2]; a0, a1 = (int(sys.argv[3]), int(sys.argv[4])) if len(sys.argv) > 4 else (0, 99); px = float(sys.argv[5]) if len(sys.argv) > 5 else 90
V = Vector; Y = V((0, 1, 0)); TAU = math.tau
FOLGE = [("steh", 10), ("schuss", 28), ("tod", 14), ("rad", 16)]
def lerp(a, b, t): return a + (b - a) * t
def sm(t): t = max(0., min(1., t)); return t * t * (3 - 2 * t)
PIV = V((.08, 0, .88)); REST, STOP, L = -.020, 1.48, 1.50     # Drehpunkt, Armwinkel geladen/Anschlag, Armlänge bis Schale

def zustand(name, i):
    """Armwinkel, Windendrehung, Weg des Steins in die Schale (0 = in der Rinne, 1 = geladen, None = fliegt), Rückstoß"""
    if name != "schuss": return REST, 0., 1., 0.
    if i < 4: t = (i / 4) ** 1.6; return lerp(REST, STOP, t), 0., 1., 0.
    if i < 8: q = i - 4; return STOP - (.0, .16, .05, .09)[q], 0., 0., (1., .55, -.35, .12)[q]
    if i < 22: t = (i - 7) / 14; return lerp(STOP - .09, REST, sm(t)), t * 5.2, 0., 0.
    return REST, 5.2, sm((i - 21) / 6.), 0.

def build(name, i, n, ziel):
    random.seed(7); reset(44); bpy.context.scene.cycles.adaptive_threshold = .02; lights(4.3, sky=1.0)
    d = bpy.data.lights.new("rand", "SUN"); d.energy = 2.0; d.angle = .15; d.color = (.62, .74, .95); o = link(bpy.data.objects.new("rand", d)); o.rotation_euler = V((.55, -.75, -.45)).to_track_quat("-Z", "Y").to_euler()
    TC = (.026, .064, .185) if team == 0 else (.235, .020, .014); T2 = (.40, .385, .34) if team == 0 else (.42, .27, .07)
    def cloth(nm, c):
        m = M(nm); o = m.coord(); a = m.noise(5, 6, .7, o); w = m.noise(90, 3, .6, o)
        x = m.mix(tuple(v * .50 for v in c), tuple(min(1, v * 1.12) for v in c), m.ramp(a, [(.28, 0.), (.66, 1.)])); x = m.mix(tuple(v * .14 for v in c), x, m.ramp(m.ao(.10), [(.05, 0.), (.72, 1.)]))
        return m.done(x, .93, m.bump(a, .28, .022, m.bump(w, .35, .005)))
    def metal(nm, c, r):
        m = M(nm); o = m.coord(); a = m.noise(16, 6, .7, o); k = m.noise(55, 3, .6, m.coord("Object", (1, 1, 5))); ru = m.noise(9, 8, .8, o)
        x = m.mix(tuple(v * .45 for v in c), c, m.ramp(a, [(.25, 0.), (.6, 1.)])); x = m.mix(x, (.085, .045, .022), m.ramp(ru, [(.60, 0.), (.74, .75)])); x = m.mix(tuple(v * .10 for v in c), x, m.ramp(m.ao(.08), [(.05, 0.), (.7, 1.)]))
        return m.done(x, m.ramp(a, [(.2, r + .22), (.8, r)]), m.bump(a, .25, .02, m.bump(k, .35, .004)), 1.)
    def holz(nm, a, b):       # Maserung läuft längs der z-Achse jedes Balkens
        m = M(nm); o = m.coord(); fib = m.noise(1., 7, .7, m.coord("Object", (30, 30, 2.2))); g = m.noise(3.2, 6, .7, o); z = m.new("ShaderNodeSeparateXYZ"); m.l.new(m.new("ShaderNodeNewGeometry").outputs["Position"], z.inputs[0]); fl = m.noise(5, 8, .75, o)
        x = m.mix(b, a, m.ramp(fib, [(.30, 0.), (.68, 1.)])); x = m.mix(x, m.mix(x, (.55, .55, .56), 1., "MULTIPLY"), m.ramp(g, [(.42, 0.), (.68, 1.)])); x = m.mix(tuple(v * .22 for v in b), x, m.ramp(m.ao(.12), [(.05, 0.), (.7, 1.)]))
        if name != "tod": x = m.mix(x, (.070, .052, .034), m.ramp(m.math("ADD", z.outputs[2], m.math("MULTIPLY", fl, .5)), [(.34, .85), (.74, 0.)]))
        return m.done(x, .74, m.bump(fib, .75, .010, m.bump(g, .3, .02)))
    H1, H2 = holz("eiche", (.265, .155, .078), (.095, .052, .026)), holz("esche", (.36, .225, .118), (.150, .086, .043)); IR, ST, BR = metal("eisen", (.22, .22, .23), .42), metal("stahl", (.44, .45, .47), .27), metal("messing", (.46, .29, .085), .32)
    CO, C2 = cloth("tuch", TC), cloth("zeichen", T2); LE = plain("leder", (.135, .068, .032), .50, 0, .5, 16); SE = plain("seil", (.33, .245, .14), .9, 0, 1., 60); SN = stone("stein", (.40, .38, .34), (.14, .135, .125), bricks=False, moss=0)
    root = link(bpy.data.objects.new("wurzel", None)); G = {}
    def grp(k, at, par=root): e = link(bpy.data.objects.new(k, None)); e.location = at; e.parent = par; G[k] = e; return e
    KO = grp("korpus", (0, 0, 0)); GN = grp("nah", (0, -.50, .5), KO); GF = grp("fern", (0, .50, .5), KO); GB = grp("holm", (.28, 0, 1.76), KO); GA = grp("arm", PIV, KO); WI = grp("winde", (-1.15, 0, .47), KO)
    def add(o, g=KO):     # Weltlage behalten, an die Gruppe hängen
        w = o.matrix_basis.copy(); p = V(g.location) + (V(g.parent.location) if g.parent is not root and g is not KO else V()); o.parent = g; o.matrix_basis = Matrix.Translation(-p) @ w; return o
    def bev(o, w): q = o.modifiers.new("b", "BEVEL"); q.width = w; q.segments = 2; return o
    def bar(a, b, w, h, mat, g=KO, up="Y", taper=1., j=.004):
        a, b = V(a), V(b); l = (b - a).length; v = [V((x * w / 2 * (taper if z else 1) + random.uniform(-j, j), y * h / 2 * (taper if z else 1) + random.uniform(-j, j), (z - .5) * l)) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1)) for z in (0, 1)]
        o = bev(mesh("balken", v, [(0, 2, 3, 1), (2, 4, 5, 3), (4, 6, 7, 5), (6, 0, 1, 7), (0, 6, 4, 2), (1, 3, 5, 7)], mat), min(w, h) * .09); o.matrix_basis = Matrix.Translation((a + b) / 2) @ (b - a).to_track_quat("Z", up).to_matrix().to_4x4(); return add(o, g)
    def box(c, s, mat, g=KO, rot=None, b=.005): k = Kit("k", mat, b); k.box(c, s, rot); return add(k.build(), g)
    def lathe(c, ax, prof, mat, g=KO, n=40):
        """Drehkörper: prof = (Lage längs der Achse, Halbmesser)"""
        c, ax = V(c), V(ax).normalized(); e = ax.orthogonal().normalized(); f_ = ax.cross(e); v = [c + ax * z + (e * math.cos(a) + f_ * math.sin(a)) * r for z, r in prof for a in (k * TAU / n for k in range(n))]; m = len(prof)
        return add(mesh("dreh", v, [(q * n + k, q * n + (k + 1) % n, (q + 1) * n + (k + 1) % n, (q + 1) * n + k) for q in range(m - 1) for k in range(n)] + [tuple(range(n))[::-1], tuple((m - 1) * n + k for k in range(n))], mat, False), g)
    def reif(c, r0, r1, w, mat, g, n=56):      # Ring mit Rechteckquerschnitt um die y-Achse
        c = V(c); v = [c + V((r * math.cos(a), y, r * math.sin(a))) for a in (k * TAU / n for k in range(n)) for r, y in ((r0, -w), (r1, -w), (r1, w), (r0, w))]
        return add(bev(mesh("reif", v, [(k * 4 + q, k * 4 + (q + 1) % 4, (k + 1) % n * 4 + (q + 1) % 4, (k + 1) % n * 4 + q) for k in range(n) for q in range(4)], mat), .006), g)
    def niet(c, r, g=KO, mat=IR, ax=(0, -1, 0)): lathe(c, ax, [(0, r), (r * .5, r * .8), (r * .8, r * .3)], mat, g, 10)
    def seil(pts, r, g=KO):        # gedrehtes Seil
        v, f = [], []; n = 10; pts = [V(p) for p in pts]; s = 0.
        for q, p in enumerate(pts):
            t = (pts[min(len(pts) - 1, q + 1)] - pts[max(0, q - 1)]).normalized(); e = t.orthogonal().normalized() if q == 0 else (e - t * e.dot(t)).normalized(); f_ = t.cross(e); s += (p - pts[q - 1]).length if q else 0
            v += [p + (e * math.cos(a) + f_ * math.sin(a)) * r * (1 + .22 * math.sin(3 * a + s * 34 / max(r / .02, .4))) for a in (k * TAU / n for k in range(n))]
        return add(mesh("seil", v, [(q * n + k, q * n + (k + 1) % n, (q + 1) * n + (k + 1) % n, (q + 1) * n + k) for q in range(len(pts) - 1) for k in range(n)], SE, True), g)
    def wickel(c, ax, hw, hh, w, g=KO, k=4):   # Seilwicklung um einen Balken
        c, ax = V(c), V(ax).normalized(); e = Y; f_ = ax.cross(e).normalized(); cs = [(-1, -1), (1, -1), (1, 1), (-1, 1)]
        seil([c + ax * lerp(-w, w, q / (k * 4)) + e * cs[q % 4][0] * hh + f_ * cs[q % 4][1] * hw for q in range(k * 4 + 1)], .014, g)
    ang, wind, lad, stoss = zustand(name, i)
    # -- Fahrgestell
    for s in (-1, 1):
        y = .50 * s; bar((-1.78, y, .52), (1.42, y, .52), .15, .20, H1, up="Y")
        for x in (-1.70, -1.15, .95, 1.34): box((x, y, .52), (.055, .166, .216), IR); niet((x, y - .083, .57), .016); niet((x, y - .083, .47), .016)
    for x in (-1.60, -.72, .62, 1.26): bar((x, -.60, .52), (x, .60, .52), .13, .14, H1, up="X")
    for x in (-1.15, .95): bar((x, -.80, .42), (x, .80, .42), .085, .085, H2, up="X")
    for q in range(4): bar((.70, -.33 + q * .22, .615), (1.30, -.33 + q * .22, .615), .20, .03, H2, up="Y")
    # -- Böcke mit Querholm und Polster
    for s, g in ((-1, GN), (1, GF)):
        y = .50 * s; bar((-.46, y, .60), (.24, y, 1.76), .125, .125, H1, g); bar((1.02, y, .60), (.32, y, 1.76), .125, .125, H1, g); bar((-.18, y + .02 * s, 1.18), (.74, y + .02 * s, 1.18), .085, .07, H2, g)
        for x, z, a in ((-.46, .64, 1), (1.02, .64, -1)): box((x + .02 * a, y - .066, z), (.16, .02, .10), IR, g, Matrix.Rotation(-.54 * a, 3, "Y")); [niet((x + .02 * a + dx, y - .076, z + dx * .4), .013, g) for dx in (-.045, .045)]
        wickel((-.08, y, 1.205), (.70, 0, 1.16), .075, .075, .045, g); wickel((.65, y, 1.205), (-.70, 0, 1.16), .075, .075, .045, g)
        box((.28, y, 1.76), (.22, .15, .16), IR, g); [niet((.28 + dx, y - .075, 1.76 + dz), .016, g, BR) for dx in (-.07, .07) for dz in (-.045, .045)]
    bar((.30, -.62, 1.76), (.30, .62, 1.76), .16, .17, H1, GB, up="X"); P = box((.185, 0, 1.70), (.12, .52, .30), LE, GB, b=.045); [box((.185, y, 1.70), (.135, .035, .315), IR, GB, b=.01) for y in (-.18, .18)]
    # Tuch in der Farbe der Seite über dem Holm
    v = []; NX, NY = 18, 14
    for a in range(NX + 1):
        for b in range(NY + 1):
            t = a / NX; y = lerp(-.56, .56, b / NY); w_ = .012 * math.sin(b * 1.9 + a * .3); z = [(.205, 1.86), (.40, 1.86), (.415, 1.80), (.425 + w_, 1.55 - .035 * (b % 4 == 2) - .03 * (b % 3 == 0))]; q = t * 3; k = min(2, int(q)); v.append(V((lerp(z[k][0], z[k + 1][0], q - k), y, lerp(z[k][1], z[k + 1][1], q - k) + .004)))
    o = add(mesh("tuch", v, [(a * (NY + 1) + b, a * (NY + 1) + b + 1, (a + 1) * (NY + 1) + b + 1, (a + 1) * (NY + 1) + b) for a in range(NX) for b in range(NY)], CO, True), GB); o.modifiers.new("d", "SOLIDIFY").thickness = .012
    # -- Seilbündel mit Spannscheiben
    for s in (-1, 1):
        lathe((PIV.x, .575 * s, PIV.z), (0, s, 0), [(0, .155), (.03, .155), (.04, .14), (.04, .11), (.075, .105), (.085, .09), (.085, .0)], BR if s < 0 else IR); box((PIV.x, .60 * s, PIV.z), (.045, .07, .30), IR, rot=Matrix.Rotation(.5, 3, "Y")); [niet((PIV.x + .13 * math.cos(a), .612 * s, PIV.z + .13 * math.sin(a)), .011, mat=IR) for a in (k * TAU / 8 for k in range(8)) if s < 0]
        box((PIV.x, .50 * s, .81), (.40, .17, .42), H1); [box((PIV.x + dx, .50 * s, .81), (.035, .18, .43), IR) for dx in (-.17, .17)]
    for q in range(9):
        a = q * TAU / 9; seil([(PIV.x + .065 * math.cos(a + z * 1.1), lerp(-.50, .50, z), PIV.z + .065 * math.sin(a + z * 1.1)) for z in (k / 14 for k in range(15))], .026)
    # -- Arm mit Schale; zeigt in der Gruppe nach -x
    pv = PIV; bar(pv + V((.17, 0, 0)), pv + V((-L + .10, 0, 0)), .135, .125, H2, GA, taper=.80)
    for x in (.24, .30, .78, .84, 1.24): box(pv + V((-x, 0, 0)), (.030, .150 - x * .02, .160 - x * .022), IR, GA)
    wickel(pv + V((-.52, 0, 0)), (1, 0, 0), .078, .075, .06, GA, 5); wickel(pv + V((-1.04, 0, 0)), (1, 0, 0), .072, .068, .05, GA, 4)
    SC = pv + V((-L, 0, .085)); m_ = 9; lathe(SC, (0, 0, 1), [(-.17 + .0, .03)] + [(-.17 * math.cos(q / m_ * 1.62), .215 * math.sin(q / m_ * 1.62) + .004) for q in range(1, m_ + 1)] + [(.012, .225), (.016, .20)] + [(-.145 * math.cos(q / m_ * 1.6), .195 * math.sin(q / m_ * 1.6)) for q in range(m_, 0, -1)], IR, GA, 36)
    GA.rotation_euler = (0, ang, 0)
    def stein(c, k, g=KO, dreh=0.):
        v, f = [], []; boulder(v, f, (0, 0, 0), .175, random.Random(k), .94, 4, .22); o = mesh("stein", v, f, SN, True); o.matrix_basis = Matrix.Translation(V(c)) @ Matrix.Rotation(dreh, 4, "X") @ Matrix.Rotation(k * 1.3, 4, "Z"); return add(o, g)
    # -- Rinne auf der Gegenseite: ein Stein rollt nach dem Spannen in die Schale, die nächsten rücken nach
    RX = PIV.x - L; rinne = lambda t: V((RX, lerp(.40, 1.42, t / 3), lerp(1.17, 1.53, t / 3)))
    for dx in (-.15, .15): bar(rinne(-.35) + V((dx, 0, -.15)), rinne(2.9) + V((dx, 0, -.15)), .05, .11, H2, up="X")
    for y, z in ((.50, 1.02), (1.16, 1.23)):
        for dx in (-.15, .15): bar((RX + dx * 1.0, .50, .60), (RX + dx, y, z), .06, .06, H1, up="X")
    for q in range(3): p = rinne(q + 0.) + V((0, 0, -.19)); bar(p + V((-.18, 0, 0)), p + V((.18, 0, 0)), .06, .035, H2)
    nach = lad if name == "schuss" and i >= 22 else (0. if name == "schuss" and i >= 4 else 1.)
    for q in range(3): stein(rinne(q + (1. - nach)), 11 + q, dreh=nach * 1.9)
    if name != "tod" or i < 1:
        if lad >= 1.: stein(SC + V((0, 0, .055)), 10, GA)
        elif lad > 0.: p = rinne(0.); e = V((RX, 0, PIV.z + .085 + .055 + .07)); t = lad; stein(p.lerp(e, t) + V((0, 0, .10 * math.sin(t * math.pi))), 10, dreh=t * 2.2)
    # -- Winde mit Haspel und Zugseil
    lathe((-1.15, -.44, .47), (0, 1, 0), [(0, .10), (.03, .10), (.03, .075), (.85, .075), (.85, .10), (.88, .10)], H2, WI)
    for q in range(11): a = q * .9; seil([(-1.15 + .085 * math.cos(b), -.16 + (q + b / TAU) * .029, .47 + .085 * math.sin(b)) for b in (k * TAU / 14 for k in range(15))], .013, WI)
    for s in (-1, 1):
        lathe((-1.15, .60 * s, .47), (0, s, 0), [(0, .06), (.12, .06), (.13, .045)], H2, WI)
        for q in range(4): a = q * math.pi / 2 + .5; bar((-1.15, .68 * s, .47), (-1.15 + .27 * math.cos(a), .68 * s, .47 + .27 * math.sin(a)), .045, .045, H2, WI, taper=.8)
    WI.rotation_euler = (0, -wind, 0)
    if name != "tod": h = PIV + Matrix.Rotation(ang, 3, "Y") @ V((-1.10, 0, -.07)); a_ = V((-1.15 + .05, 0, .55)); dl = max(0., (h - a_).length - .2); seil([a_.lerp(h, t) + V((-.16 * math.sin(t * math.pi) * min(1, dl) * (1 if name == "schuss" and i < 12 else .15), 0, 0)) for t in (k / 16 for k in range(17))], .015)
    # -- Schild mit dem Zeichen der Seite, an Lederriemen am Bock
    SH = V((.30, -.645, 1.20)); half = lambda t: .20 * (1. if t < .35 else max(0., 1 - ((t - .35) / .65) ** 2.1)); hz = lambda t: .25 - .54 * t
    def flaeche(mat, k, dy, dk=0.):
        v, f = [], []; m = 26
        for q in range(m + 1):
            t = q / m
            for a in range(9): x = (a / 4 - 1) * half(t) * k; v.append(SH + V((x, dy + .55 * x * x, lerp(-.02, hz(t), k))))
        f = [(q * 9 + a, q * 9 + a + 1, (q + 1) * 9 + a + 1, (q + 1) * 9 + a) for q in range(m) for a in range(8)]; o = add(mesh("schild", v, f, mat, True), GN); q = o.modifiers.new("d", "SOLIDIFY"); q.thickness = .024 if dk else .006; q.offset = 0; return o
    flaeche(IR, 1.07, 0., 1); flaeche(CO, .98, -.020)
    def band(pts, w): 
        v = []
        for q, p in enumerate(pts): t = (pts[min(len(pts) - 1, q + 1)] - pts[max(0, q - 1)]).normalized(); e = t.cross(Y).normalized() * w / 2; v += [p - e, p + e]
        o = add(mesh("band", v, [(q * 2, q * 2 + 1, q * 2 + 3, q * 2 + 2) for q in range(len(pts) - 1)], C2), GN); q = o.modifiers.new("d", "SOLIDIFY"); q.thickness = .006; q.offset = 0
    auf = lambda x, z: SH + V((x, -.030 + .55 * x * x, z))
    if team == 0:
        for z in (.13, .02, -.09): r_ = half((.25 - z) / .54) * .88; band([auf(x, z + .024 * math.sin(x * 32 + z * 7)) for x in (lerp(-r_, r_, q / 36) for q in range(37))], .036)
    else:
        v, f = [], []
        for q in range(14): a = q * TAU / 14; l = .155 if q % 2 == 0 else .112; pt = lambda r, b: auf(r * math.cos(b), .045 + r * math.sin(b)); e = len(v); v += [pt(.062, a - .16), pt(l, a), pt(.062, a + .16), pt(.050, a)]; f.append((e, e + 1, e + 2, e + 3))
        v += [auf(.052 * math.cos(q * TAU / 28), .045 + .052 * math.sin(q * TAU / 28)) for q in range(28)]; f.append(tuple(range(56, 84))); o = add(mesh("sonne", v, f, C2), GN); q = o.modifiers.new("d", "SOLIDIFY"); q.thickness = .006; q.offset = 0
    lathe(SH + V((0, -.02, .045 if team else .02)), (0, -1, 0), [(0, .036), (.018, .030), (.03, .012)], ST, GN, 20)
    for s in (-1, 1): box(SH + V((.12 * s, .02, .36)), (.03, .012, .26), LE, GN); box(SH + V((.12 * s, .008, .22)), (.045, .012, .035), BR, GN)
    # -- Stange mit wehendem Wimpel
    MA = V((.30, 0, 1.84)); lathe(MA, (0, 0, 1), [(0, .022), (.78, .016)], H2, GB, 14); lathe(MA + V((0, 0, .78)), (0, 0, 1), [(0, .03), (.02, .035), (.05, .02), (.12, .001)], BR, GB, 14)
    ph = i / n * TAU if name == "steh" else i * .55; v, w = [], []; m_ = 26
    for a in range(m_ + 1):
        t = a / m_; k = 1 if name != "tod" else 1 - .8 * sm(i / 6); c = MA + V((-.02 - .74 * t * (.45 + .55 * k), .060 * math.sin(t * 7.5 - ph) * t ** .6, .60 - (.07 + .5 * (1 - k)) * t * t + .030 * math.sin(t * 6 - ph + 1) * t)); h_ = lerp(.165, .095, t); cut = max(0, t - .72) / .28 * h_ * .95
        v += [c + V((0, 0, h_)), c + V((0, 0, cut)), c - V((0, 0, cut)), c - V((0, 0, h_))]
    fs = [(q * 4 + a, q * 4 + a + 1, q * 4 + a + 5, q * 4 + a + 4) for q in range(m_) for a in ((0, 2) if q >= m_ * .72 else (0, 1, 2))]; o = add(mesh("wimpel", v, fs, CO, True), GB); q = o.modifiers.new("d", "SOLIDIFY"); q.thickness = .008
    sv = []
    for a in range(m_ + 1): p, r_ = v[a * 4], v[a * 4 + 3]; sv += [p.lerp(r_, .0) + V((0, 0, .006)), p.lerp(r_, .13)]
    o = add(mesh("saum", sv, [(q * 2, q * 2 + 1, q * 2 + 3, q * 2 + 2) for q in range(m_)], C2, True), GB); q = o.modifiers.new("d", "SOLIDIFY"); q.thickness = .016; q.offset = 0
    # -- Räder
    RD = []; roll = i * TAU / 4 / 16 if name == "rad" else 0.
    for x in (-1.15, .95):
        for s in (-1, 1):
            c = V((x, .70 * s, .42)); g = grp(f"rad{x}{s}", c); b = len(bpy.data.objects); vor = set(bpy.data.objects)
            reif(c, .315, .405, .036, H1, g); reif(c, .402, .420, .040, IR, g); lathe(c - V((0, .085, 0)), (0, 1, 0), [(0, .05), (.02, .078), (.06, .088), (.11, .088), (.15, .078), (.17, .05)], H2, g, 28); reif(c - V((0, .055, 0)), .080, .093, .010, IR, g, 28); reif(c + V((0, .055, 0)), .080, .093, .010, IR, g, 28); lathe(c - V((0, .085, 0)), (0, -1, 0), [(0, .035), (.03, .033), (.04, .02)], IR, g, 14)
            for q in range(8): a = q * TAU / 8 + .2; e = V((math.cos(a), 0, math.sin(a))); bar(c + e * .07, c + e * .33, .050, .046, H2, g, taper=.8)
            for q in range(8): a = q * TAU / 8 + .2 + TAU / 16; e = V((math.cos(a), 0, math.sin(a))); box(c + e * .36, (.024, .080, .098), IR, g, Matrix.Rotation(-a + math.pi / 2, 3, "Y"), .003)
            g.rotation_euler = (0, roll + x, 0); RD.append((g, s, x))
    # -- Zustände
    if name == "schuss": KO.location = (-.035 * stoss, 0, .012 * abs(stoss)); KO.rotation_euler = (0, -.022 * stoss, 0)
    if name == "tod":
        t = i / (n - 1); f = lambda a, b: min(1., max(0., (t - a) / (b - a))) ** 1.9; bo = lambda a, b: f(a, b) - .06 * math.sin(max(0., min(1., (t - b) / .16)) * math.pi)
        k = bo(.05, .42); KO.location = (0, 0, -.41 * k); KO.rotation_euler = (.05 * k, .055 * k, 0)
        k = bo(.14, .66); GN.rotation_euler = (1.36 * k, 0, .10 * k); GN.location = V((0, -.50, .5)) + V((0, -.16 * k, .02 * k)); k = bo(.22, .74); GF.rotation_euler = (-1.30 * k, 0, 0); GF.location = V((0, .50, .5)) + V((0, .12 * k, 0))
        k = bo(.10, .60); GB.location = V((.28, 0, 1.76)).lerp(V((.86, -.10, .86)), k); GB.rotation_euler = (.12 * k, 1.35 * k, .42 * k); k = bo(.0, .45); GA.rotation_euler = (.25 * k, lerp(REST, -.10, k), .16 * k); 
        for (g, s, x) in RD: k = bo(.06 if s < 0 else .12, .62); g.location = V((x, .70 * s, .42)).lerp(V((x + .22 * (1 if x > 0 else -1), .98 * s, .07)), k); g.rotation_mode = "YXZ"; g.rotation_euler = (1.42 * k * (1 if s < 0 else -1), (x + .9 * k) * 1., 0)
    root.parent = piv = link(bpy.data.objects.new("dreh", None)); piv.rotation_euler = (0, 0, -.46)
    raeder = {c for g, _, _ in RD for c in g.children}; alle = {o for o in bpy.data.objects if o.type == "MESH"}
    if name == "rad": [setattr(o, "is_holdout", True) for o in alle - raeder]
    elif name != "tod": [setattr(o, "visible_camera", False) for o in raeder]
    camera(-2.4, 2.4, -.30, 3.10, px, 5.0); render(ziel)

nr = 0
for name, n in FOLGE:
    for i in range(n):
        if a0 <= nr <= a1: build(name, i, n, f"{out}/katapult_{team}_0_{nr:02d}.png")
        nr += 1
