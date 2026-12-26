"""Fußtruppen mit gemeinsamem Gelenkaufbau und Schlüsselposen, eigene Entwürfe. Aufruf:
python krieger.py <schwert|bogen|axt|reiter> <team 0|1> <variante 0|1|2> <zielordner> [bilder-von] [bilder-bis] [bildpunkte je Meter]
Blau führt das Wellenwappen, Rot die Sonne. Jede Seite hat je Truppe drei Kämpfer mit eigenem Aussehen."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *
import pferd as ross
kind, team, var, out = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]
a0 = int(sys.argv[5]) if len(sys.argv) > 5 else 0; a1 = int(sys.argv[6]) if len(sys.argv) > 6 else 99; px = float(sys.argv[7]) if len(sys.argv) > 7 else 105
V = Vector; RI = kind in ("schwert", "reiter")      # Ritter: Kettenhemd, Waffenrock, Plattenteile
FOLGE = [("steh", 10), ("lauf", 16), ("hieb", {"schwert": 16, "bogen": 24, "axt": 20, "reiter": 16}[kind]), ("treffer", 6), ("tod", 14)]
def lerp(a, b, t): return a + (b - a) * t
def sm(t): t = max(0., min(1., t)); return t * t * (3 - 2 * t)

# ------------------------------------------------------------------ Posen
# pel: Becken x,z · lean: Vorneigung · tw: Drehung der Schultern · fl/fr: Fuß links/rechts (x, Höhe, Kippung)
# hl/hr: Hand links/rechts relativ zum Hals · g: Schwertwinkel (0 = oben, + = nach vorn) · nod: Kopf · nz: Schild flach
W = dict(pel=(.0, .885), lean=.06, tw=-.18, fl=(.23, 0, 0), fr=(-.21, 0, 0), hl=(.36, .07, -.27), hr=(.30, -.25, -.30), g=.42, nod=.02, nz=0., sw=0., dr=0., ar=1., ba=0.)
# Bogen: dr = Spannung, ar = Pfeil aufgelegt, ba = Pfeilrichtung (0 = waagrecht, + = nach oben)
if kind == "bogen": W.update(pel=(-.01, .895), lean=.03, tw=-.45, fl=(.20, 0, 0), fr=(-.19, 0, 0), hl=(.34, .12, -.36), hr=(.19, -.07, -.33), ba=-.42)
# Axt: beide Hände am Stiel, hl unten, hr oben; die Stielrichtung folgt aus den Händen
if kind == "axt": W.update(pel=(.0, .88), lean=.08, tw=-.22, fl=(.25, 0, 0), fr=(-.24, 0, 0), hl=(.25, -.01, -.44), hr=(.31, -.13, -.13))
if kind == "reiter": W.update(lean=.04, tw=-.12, hl=(.30, .20, -.33), hr=(.24, -.29, -.33), g=.20)
def mixp(a, b, t):
    return {k: tuple(lerp(x, y, t) for x, y in zip(a[k], b[k])) if isinstance(a[k], tuple) else lerp(a[k], b[k], t) for k in a}
def keyed(keys, i):
    for (i0, p0), (i1, p1) in zip(keys, keys[1:]):
        if i <= i1: return mixp(p0, p1, sm((i - i0) / (i1 - i0)))
    return keys[-1][1]
def K(base, **k): return {**base, **k}

def pose(name, i, n, P0=False):
    if name in ("hieb", "tod"): i = i * 10 / n        # Schlüsselbilder zählen 0–9; Aufprall bei 5 = Folgenmitte
    if kind == "bogen" and name in ("steh", "lauf", "hieb"): return pose_bogen(name, i, n)
    if kind == "reiter" and not P0: return pose_reiter(name, i, n)
    if kind == "axt" and not P0: return pose_axt(name, i, n)
    if name == "steh":
        a = i / n * math.tau; b = math.sin(a); c = math.cos(a)
        return K(W, pel=(.012 * c, .885 - .008 * b), lean=.06 + .012 * b, tw=-.18 + .03 * c, hl=(.36, .07, -.27 + .014 * b), hr=(.30, -.25, -.30 + .018 * b), g=.42 + .05 * c, nod=.02 - .03 * b)
    if name == "lauf":
        def foot(p):
            p %= 1.
            if p < .6: q = p / .6; return (.29 - .58 * q, .055 * max(0, q - .72) / .28, .26 * max(0, 1 - q * 5) - .55 * max(0, q - .66) / .34)
            q = (p - .6) / .4; return (-.29 + .60 * sm(q), .055 * (1 - q) + .13 * math.sin(q * math.pi), lerp(-.62, .30, sm(q)))
        p = i / n; s = math.cos(p * math.tau); d = math.cos(p * math.tau * 2)
        return K(W, pel=(.03, .895 - .022 * d), lean=.12 + .015 * d, tw=-.12 - .20 * s, fl=foot(p), fr=foot(p + .5), hl=(.35 - .03 * s, .08, -.27 + .02 * d), hr=(.24 + .10 * s, -.27, -.33 + .02 * d), g=.50 + .12 * s, nod=-.04)
    if name == "hieb":
        k1 = K(W, pel=(-.04, .885), lean=.0, tw=-.42, hr=(.06, -.33, .02), g=-.35, hl=(.38, .05, -.22))
        k2 = K(W, pel=(-.06, .895), lean=-.12, tw=-.62, fl=(.30, .07, .15), hr=(-.05, -.29, .33), g=-1.25, hl=(.40, .02, -.18), nod=.05)
        k3 = K(W, pel=(.06, .885), lean=.04, tw=-.25, fl=(.42, .02, .12), hr=(.17, -.23, .20), g=-.80, hl=(.36, .10, -.24))
        k4 = K(W, pel=(.15, .835), lean=.24, tw=.34, fl=(.44, 0, 0), fr=(-.24, .03, -.28), hr=(.50, -.04, .02), g=1.32, hl=(.22, .22, -.30), nod=-.12)
        k5 = K(k4, pel=(.17, .815), lean=.34, tw=.52, hr=(.42, .08, -.33), g=2.15, hl=(.16, .26, -.32), nod=-.18)
        k6 = K(k5, pel=(.14, .83), lean=.28, tw=.42, hr=(.34, .06, -.40), g=2.30)
        k7 = K(W, pel=(.05, .87), lean=.12, tw=.0, fl=(.30, .02, .0), hr=(.32, -.16, -.34), g=1.15)
        return keyed([(0, k1), (2, k2), (3, k2), (4, k3), (5, k4), (6, k5), (7, k6), (9, k7)], i)
    if name == "treffer":
        h = K(W, pel=(-.12, .865), lean=-.26, tw=-.50, fr=(-.33, 0, 0), fl=(.20, .03, .22), hl=(.30, .24, -.12), hr=(.12, -.40, -.22), g=.95, nod=.30)
        return mixp(W, h, [.55, .95, 1., .8, .5, .2][i])
    h = K(W, pel=(-.10, .86), lean=-.30, tw=-.55, fr=(-.33, 0, 0), fl=(.18, .02, .2), hl=(.24, .30, -.12), hr=(.10, -.42, -.10), g=.9, nod=.38)
    s1 = K(h, pel=(-.05, .74), lean=-.10, tw=-.35, fr=(-.38, .05, -.6), fl=(.10, 0, 0), hl=(.16, .30, -.36), hr=(.16, -.34, -.38), g=1.5, nod=-.25, sw=.15)
    kn = K(h, pel=(-.06, .50), lean=.16, tw=-.10, fr=(-.42, .05, -1.35), fl=(-.36, .05, -1.35), hl=(.12, .28, -.46), hr=(.16, -.28, -.44), g=1.75, nod=-.55, sw=.7)
    f1 = K(kn, pel=(.0, .42), lean=.72, tw=.0, hl=(.22, .30, -.38), hr=(.30, -.28, -.36), g=1.6, nod=-.40, nz=.35, sw=1.)
    f2 = K(f1, pel=(.10, .24), lean=1.38, tw=.12, fr=(-.62, .02, -1.5), fl=(-.58, .02, -1.5), hl=(.20, .40, -.02), hr=(.10, -.42, .18), nod=.05, nz=.9)
    f3 = K(f2, pel=(.12, .185), lean=1.50, fr=(-.72, .0, -1.55), fl=(-.68, .0, -1.55), hl=(.12, .42, .02), hr=(.06, -.44, .22), nod=.12, nz=1.)
    return keyed([(0, h), (2, s1), (4, kn), (6, f1), (8, f2), (9, f3)], i)

def foot(p, sw=.29):
    p %= 1.
    if p < .6: q = p / .6; return (sw - 2 * sw * q, .055 * max(0, q - .72) / .28, .26 * max(0, 1 - q * 5) - .55 * max(0, q - .66) / .34)
    q = (p - .6) / .4; return (-sw + 2 * sw * sm(q), .055 * (1 - q) + .13 * math.sin(q * math.pi), lerp(-.62, .30, sm(q)))
def pose_bogen(name, i, n):
    if name == "steh":
        a = i / n * math.tau; b = math.sin(a); c = math.cos(a)
        return K(W, pel=(-.01 + .012 * c, .895 - .007 * b), lean=.03 + .012 * b, tw=-.45 + .03 * c, hl=(.34, .12, -.36 + .015 * b), hr=(.19, -.07, -.33 + .015 * b), ba=-.42 + .04 * c, nod=.02 - .04 * b)
    if name == "lauf":
        p = i / n; c = math.cos(p * math.tau); d = math.cos(p * math.tau * 2)
        return K(W, pel=(.03, .905 - .022 * d), lean=.11 + .015 * d, tw=-.34 - .14 * c, fl=foot(p), fr=foot(p + .5), hl=(.35 - .02 * c, .10, -.40 + .02 * d), hr=(.20 - .02 * c, -.09, -.37 + .02 * d), ba=-.50 + .05 * c, nod=-.02)
    k0 = K(W, ar=0., hr=(.05, -.30, -.40), hl=(.38, .12, -.30), ba=-.25)                                        # Hand geht zum Köcher
    k1 = K(k0, hr=(-.13, -.30, -.50), nod=-.12, ba=-.15)                                                       # Pfeil greifen
    k2 = K(W, pel=(-.02, .885), tw=-.75, hl=(.46, .14, -.10), hr=(.24, .02, -.14), ba=.02, nod=.0, ar=1.)        # auflegen
    k3 = K(W, pel=(-.05, .875), lean=-.05, tw=-1.12, fl=(.27, 0, 0), fr=(-.25, 0, 0), hl=(.555, .13, .055), hr=(-.015, -.045, -.035), ba=.17, nod=.05, dr=1., ar=1.)   # voll gespannt am Kinn
    k4 = K(k3, hl=(.575, .13, .045), hr=(-.10, -.16, -.02), dr=0., ar=0., lean=-.03)                             # gelöst: Hand gleitet zurück
    k5 = K(k4, hr=(-.12, -.20, -.06), hl=(.55, .13, .01))
    if i < 1.2: return keyed([(0, k0), (1.2, k1)], i)
    if i < 5: q = keyed([(1.2, k1), (2.6, k2), (4.4, k3), (5, k3)], i); return K(q, ar=1.)
    return keyed([(5, k4), (6.6, k5), (9.6, K(W, ar=0.))], i)

def pose_axt(name, i, n):      # i zählt bei Hieb und Tod schon 0–10
    if name == "steh":
        a = i / n * math.tau; b = math.sin(a); c = math.cos(a)
        return K(W, pel=(.014 * c, .88 - .010 * b), lean=.08 + .016 * b, tw=-.22 + .03 * c, hl=(.25, -.01, -.44 + .016 * b), hr=(.31 + .006 * c, -.13, -.13 + .020 * b), nod=.0 - .03 * b)
    if name == "lauf":
        p = i / n; c = math.cos(p * math.tau); d = math.cos(p * math.tau * 2)
        return K(W, pel=(.03, .890 - .026 * d), lean=.16 + .018 * d, tw=-.16 - .18 * c, fl=foot(p), fr=foot(p + .5), hl=(.22 - .03 * c, -.01, -.45 + .02 * d), hr=(.31 + .02 * c, -.14, -.15 + .025 * d), nod=-.05)
    if name == "treffer":
        h = K(W, pel=(-.13, .86), lean=-.24, tw=-.50, fr=(-.35, 0, 0), fl=(.20, .03, .22), hl=(.27, .03, -.30), hr=(.22, -.17, .0), nod=.30)
        return mixp(W, h, [.55, .95, 1., .8, .5, .2][i])
    if name == "tod":
        q = pose(name, i * n / 10, n, True); t = sm(i / 3.5); return K(q, hl=tuple(lerp(x, y, t) for x, y in zip((.27, .03, -.30), q["hl"])), hr=tuple(lerp(x, y, t) for x, y in zip((.22, -.17, .0), q["hr"])))
    k1 = K(W, pel=(-.05, .875), lean=-.02, tw=-.55, hl=(.20, -.02, -.12), hr=(.04, -.20, .12))
    k2 = K(W, pel=(-.09, .895), lean=-.16, tw=-.70, fl=(.30, .08, .16), fr=(-.27, 0, 0), hl=(.12, -.02, .23), hr=(-.10, -.17, .40), nod=.06)     # Axt hinter dem Kopf
    k3 = K(W, pel=(.05, .89), lean=.02, tw=-.30, fl=(.44, .03, .12), hl=(.28, -.01, .14), hr=(.20, -.12, .43))
    k4 = K(W, pel=(.17, .82), lean=.30, tw=.22, fl=(.48, 0, 0), fr=(-.26, .03, -.30), hl=(.24, .03, -.16), hr=(.54, -.05, -.10), nod=-.12)            # Aufprall
    k5 = K(k4, pel=(.19, .785), lean=.48, tw=.36, hl=(.18, .05, -.30), hr=(.38, -.04, -.45), nod=-.22)
    k6 = K(k5, pel=(.17, .80), lean=.42, tw=.30)
    k7 = K(W, pel=(.05, .865), lean=.15, tw=.0, fl=(.32, .02, 0), hl=(.24, .0, -.44), hr=(.36, -.11, -.19))
    return keyed([(0, k1), (2.2, k2), (3.4, k2), (4.3, k3), (5, k4), (6, k5), (7.2, k6), (9.5, k7)], i)

def pose_reiter(name, i, n):   # Oberkörper im Sattel; Becken und Füße setzt build() nach dem Pferd
    if name == "steh":
        a = i / n * math.tau; b = math.sin(a); return K(W, lean=.03 + .012 * b, hr=(.24, -.29, -.33 + .012 * b), g=.20 + .02 * math.cos(a), nod=-.02 * b)
    if name == "lauf":
        a = (i / n - .10) * math.tau; c = math.cos(a); d = math.sin(a); return K(W, lean=.26 - .06 * c, tw=-.20, hl=(.36, .18, -.34 + .02 * d), hr=(.14, -.30, -.30 - .02 * d), g=1.22 + .05 * c, nod=.10 - .05 * c)
    k1 = K(W, lean=-.06, tw=-.55, hr=(-.16, -.32, -.18), g=1.46, nod=.04)
    k2 = K(W, lean=.36, tw=.42, hr=(.50, -.13, -.14), g=1.63, hl=(.22, .26, -.34), nod=.16)
    k3 = K(k2, lean=.42, tw=.48, hr=(.51, -.11, -.18), g=1.68)
    if name == "hieb": return keyed([(0, K(W, g=.9, hr=(.10, -.30, -.28))), (2.6, k1), (3.8, k1), (5, k2), (6, k3), (7, k3), (9.6, K(W, g=.75, hr=(.16, -.30, -.30)))], i)
    if name == "treffer": return mixp(W, K(W, lean=-.32, tw=-.50, hl=(.26, .26, -.18), hr=(.08, -.40, -.24), g=.45, nod=.30), [.55, .95, 1., .8, .5, .2][i])
    h = K(W, lean=-.34, tw=-.5, hl=(.22, .32, -.10), hr=(.06, -.42, -.14), g=.5, nod=.34); q = pose(name, i * n / 10, n, True); t = sm((i - 1.5) / 4.); return K(mixp(h, q, t), sw=sm((i - .8) / 5.))

# ------------------------------------------------------------------ Aufbau
def build(name, i, n, ziel):
    P = pose(name, i, n); reset(44); bpy.context.scene.cycles.adaptive_threshold = .02; lights(4.3, sky=1.0)
    d = bpy.data.lights.new("rand", "SUN"); d.energy = 2.0; d.angle = .15; d.color = (.62, .74, .95); o = link(bpy.data.objects.new("rand", d)); o.rotation_euler = V((.55, -.75, -.45)).to_track_quat("-Z", "Y").to_euler()
    d = bpy.data.lights.new("gesicht", "SUN"); d.energy = 1.25; d.angle = .3; d.color = (1., .90, .78); d.use_shadow = False; o = link(bpy.data.objects.new("gesicht", d)); o.rotation_euler = V((-.35, .85, .22)).to_track_quat("-Z", "Y").to_euler()
    # -- Werkstoffe
    TC = (.026, .064, .185) if team == 0 else (.235, .020, .014); T2 = (.40, .385, .34) if team == 0 else (.42, .27, .07)
    f_ = (1., .72, 1.25)[var]; g_ = (0., .10, .16)[var]; TC = tuple(lerp(v * f_, sum(TC) / 3, g_) for v in TC)
    def cloth(nm, c, dirt=1., weave=90):
        m = M(nm); o = m.coord(); a = m.noise(5, 6, .7, o); w = m.noise(weave, 3, .6, o)
        x = m.mix(tuple(v * .50 for v in c), tuple(min(1, v * 1.12) for v in c), m.ramp(a, [(.28, 0.), (.66, 1.)])); x = m.mix(tuple(v * .14 for v in c), x, m.ramp(m.ao(.10), [(.05, 0.), (.72, 1.)]))
        z = m.new("ShaderNodeSeparateXYZ"); m.l.new(m.new("ShaderNodeNewGeometry").outputs["Position"], z.inputs[0]); fl = m.noise(4.5, 8, .75, o)
        if name != "tod": x = m.mix(x, (.070, .052, .034), m.math("MULTIPLY", m.ramp(m.math("ADD", z.outputs[2], m.math("MULTIPLY", fl, .5)), [(.50, .9), (.92, 0.)]), dirt))
        return m.done(m.mix(x, m.mix(x, (.46, .42, .36), 1., "MULTIPLY"), m.ramp(fl, [(.48, 0.), (.68, 1.)])), .93, m.bump(a, .28, .022, m.bump(w, .35, .005)))
    def metal(nm, c, r, scr=.35):
        m = M(nm); o = m.coord(); a = m.noise(16, 6, .7, o); k = m.noise(55, 3, .6, m.coord("Object", (1, 1, 5))); ru = m.noise(9, 8, .8, o)
        x = m.mix(tuple(v * .45 for v in c), c, m.ramp(a, [(.25, 0.), (.6, 1.)])); x = m.mix(x, (.085, .045, .022), m.ramp(ru, [(.60, 0.), (.74, .75)])); x = m.mix(tuple(v * .10 for v in c), x, m.ramp(m.ao(.08), [(.05, 0.), (.7, 1.)]))
        return m.done(x, m.ramp(a, [(.2, r + .22), (.8, r)]), m.bump(a, .25, .02, m.bump(k, scr, .004)), 1.)
    m = M("kette"); o = m.coord(); vo = m.new("ShaderNodeTexVoronoi"); vo.inputs["Scale"].default_value = 78; vo.inputs["Randomness"].default_value = .35; m.l.new(o, vo.inputs["Vector"])
    x = m.mix((.022, .022, .026), (.30, .305, .32), m.ramp(vo.outputs["Distance"], [(.12, 1.), (.50, 0.)])); x = m.mix((.02, .02, .022), x, m.ramp(m.ao(.12), [(.05, 0.), (.7, 1.)])); MAIL = m.done(x, .38, m.bump(vo.outputs["Distance"], 1., .014), .85)
    CO, C2 = cloth("rock", TC), cloth("zeichen", T2, .6); GA = cloth("wams", (.23, .185, .115)); HO = cloth("hose", (.105, .080, .055))
    LE = plain("leder", (.135, .068, .032), .50, 0, .5, 16); DL = plain("stiefel", (.062, .036, .021), .55, 0, .5, 16); SK = plain("haut", ((.50, .285, .19), (.56, .335, .235), (.36, .195, .115))[var], .5, 0, .10, 10); HR = plain("bart", (((.085, .045, .022), (.36, .23, .095), (.24, .23, .215)), ((.19, .070, .022), (.045, .030, .022), (.12, .070, .035)))[team][var], .85, 0, 1., 55)
    ST, IR, BR = metal("stahl", (.44, .45, .47), .27), metal("eisen", (.22, .22, .23), .42), metal("messing", (.46, .29, .085), .32); BL = metal("klinge", (.62, .64, .67), .17, .15)
    FU = plain("fell", ((.105, .066, .040), (.20, .175, .145), (.050, .038, .032))[var] if team == 0 else ((.060, .040, .030), (.150, .090, .045), (.21, .19, .165))[var], .95, 0, 1., 40)
    root = link(bpy.data.objects.new("root", None)); parts = []
    def add(ob): ob.parent = root; parts.append(ob); return ob
    def sub(ob, k=1): s = ob.modifiers.new("s", "SUBSURF"); s.levels = s.render_levels = k; return ob
    def rings(R, mat, n=36, cap=True, k=1):
        v = [p for r in R for p in r]; f = [(a * n + j, a * n + (j + 1) % n, (a + 1) * n + (j + 1) % n, (a + 1) * n + j) for a in range(len(R) - 1) for j in range(n)]
        if cap: f += [tuple(range(n))[::-1], tuple((len(R) - 1) * n + j for j in range(n))]
        return sub(add(mesh("r", v, f, mat, True)), k)
    def loft(secs, mat, F=None, n=36, cap=True, k=1): F = F or Matrix.Identity(3); return rings([[V(c) + F @ V((rx * math.cos(a), ry * math.sin(a), 0)) for a in (j * math.tau / n for j in range(n))] for c, rx, ry in secs], mat, n, cap, k)
    def ball(c, r, mat, s=(1, 1, 1), F=None):
        bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=24, v_segments=14, radius=r); me = bpy.data.meshes.new("b"); bm.to_mesh(me); bm.free(); me.materials.append(mat); me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
        ob = add(link(bpy.data.objects.new("b", me))); ob.matrix_local = Matrix.Translation(V(c)) @ (F or Matrix.Identity(3)).to_4x4() @ Matrix.Diagonal((*s, 1)); return ob
    def kbox(c, size, mat, rot=None, bev=.006): k = Kit("k", mat, bev); k.box(c, size, rot); return add(k.build())
    def bar(a, b, w, mat, h=None): k = Kit("k", mat, .004); k.beam(a, b, w, h); return add(k.build())
    def ribbon(pts, nrm, w, th, mat):
        """Durchgehendes Band entlang pts, flach auf der Fläche mit den Normalen nrm."""
        v, f = [], []; m = len(pts)
        for q in range(m):
            t = (pts[min(m - 1, q + 1)] - pts[max(0, q - 1)]).normalized(); n_ = nrm[q].normalized(); e = t.cross(n_).normalized() * w / 2; v += [pts[q] - e, pts[q] + e, pts[q] + e * .82 + n_ * th, pts[q] - e * .82 + n_ * th]
        for q in range(m - 1): f += [(q * 4 + k, q * 4 + (k + 1) % 4, q * 4 + 4 + (k + 1) % 4, q * 4 + 4 + k) for k in range(4)]
        f += [(0, 1, 2, 3), tuple((m - 1) * 4 + k for k in (3, 2, 1, 0))]; return add(mesh("band", v, f, mat))
    def tufts(roots, l, w):
        """Fell: viele spitze Büschel als ein Netz; roots = [(Wurzel, Richtung)]"""
        v, f = [], []; w_ = random.Random(len(roots))
        for p, d in roots:
            d = d.normalized(); a = d.cross(V((w_.uniform(-1, 1), w_.uniform(-1, 1), w_.uniform(-1, 1)))).normalized(); b = d.cross(a); L = l * w_.uniform(.7, 1.25); e = len(v)
            v += [p + a * w / 2, p - a * w / 4 + b * w * .43, p - a * w / 4 - b * w * .43, p + d * L * .55 + (a + b) * w * .18, p + d * L - V((0, 0, L * .22))]; f += [(e, e + 1, e + 3), (e + 1, e + 2, e + 3), (e + 2, e, e + 3), (e, e + 1, e + 4), (e + 1, e + 2, e + 4), (e + 2, e, e + 4)]
        return add(mesh("fell", v, f, FU))
    def path(a, j, b, r=.09, m=18):
        """Weicher Verlauf Schulter–Ellbogen–Hand statt zweier Röhren mit Kugelgelenk."""
        u, w = (a - j), (b - j); r = min(r, u.length * .8, w.length * .8); p0, p1 = j + u.normalized() * r, j + w.normalized() * r; pts = []
        for q in range(m + 1):
            t = q / m
            pts.append(a.lerp(p0, t / .38) if t < .38 else p1.lerp(b, (t - .62) / .38) if t > .62 else (lambda s: p0 * (1 - s) ** 2 + j * 2 * s * (1 - s) + p1 * s * s)((t - .38) / .24))
        return pts
    def sleeve(pts, prof, mat, n=22, wr=.05, seed=0., t0=0., t1=1., flat=1.):
        R = []; ref = V((0, 1, 0)); m = len(pts) - 1
        for q, p in enumerate(pts):
            t = q / m
            if t < t0 - 1e-6 or t > t1 + 1e-6: continue
            d = (pts[min(m, q + 1)] - pts[max(0, q - 1)]).normalized(); x = ref.cross(d).normalized(); y = d.cross(x)
            r = next(lerp(c0, c1, sm((t - s0) / (s1 - s0))) for (s0, c0), (s1, c1) in zip(prof, prof[1:]) if t <= s1 + 1e-6)
            R.append([p + (x * math.cos(a) + y * math.sin(a) * flat) * r * (1 + wr * (noise.noise(V((math.cos(a) * 1.6 + seed, math.sin(a) * 1.6, t * 9))) * 1.5 + math.sin(t * 46 + 2 * math.sin(a + seed)) * .55 * math.exp(-((t - .5) / .20) ** 2))) for a in (j * math.tau / n for j in range(n))])
        return rings(R, mat, n)
    if kind == "reiter":
        hz = ross.gang(name, i * 10 / n if name in ("hieb", "tod") else i, n); RP = ross.pferd(dict(rings=rings, loft=loft, ball=ball, bar=bar, ribbon=ribbon, tufts=tufts, add=add, kbox=kbox), hz, team, var, (CO, C2, LE, DL, BR, ST, MAIL, FU)); hparts, parts = parts, []; hroot, root = root, link(bpy.data.objects.new("reiter", None))
        if os.environ.get("NUR_PFERD"):   # silbernes Pferd für den Knopf (tools/knoepfe.py)
            bpy.context.view_layer.update(); bpy.context.view_layer.material_override = plain("silber", (.62, .62, .62), .42, .55)
            camera(-1.45, 1.45, -.15, 2.35, 200, 0); render(f"{out}/pferd_{name}_{i}.png"); os._exit(0)
        off = sm((i * 10 / n - 1.8) / 4.2) if name == "tod" else 0.; P["pel"] = (lerp(RP["seat"].x - .01, P["pel"][0], off), lerp(RP["seat"].z + .045, P["pel"][1], off)); P["lean"] -= hz["pi"] * .5 * (1 - off)
    # -- Gerüst: vorn = +x, linke Körperseite = +y
    lean, tw = P["lean"], P["tw"]; up = V((math.sin(lean), 0, math.cos(lean))); fw = V((up.z, 0, -up.x)); pel = V((P["pel"][0], 0, P["pel"][1])); Y = V((0, 1, 0))
    FL = Matrix((fw, Y, up)).transposed(); FT = lambda q: FL @ Matrix.Rotation(tw * q, 3, "Z"); at = lambda q, x=0., y=0., f=0.: pel + up * q + FT(f) @ V((x, y, 0)); neck = at(.585)
    def ik(a, b, l1, l2, pole):
        d = b - a; L = min(d.length, (l1 + l2) * .995); u = d.normalized(); b = a + u * L; c = (l1 * l1 - l2 * l2 + L * L) / (2 * L); h = math.sqrt(max(0, l1 * l1 - c * c)); s = (pole - u * pole.dot(u)).normalized(); return a + u * c + s * h, b
    # -- Beine: Fuß steht, Knie folgt
    legs = []
    for s, ft in ((1, P["fl"]), (-1, P["fr"])):
        h = pel + V((0, s * .095, -.03)); fx, fz, pi = ft; ank = V((fx - .09 * math.sin(max(0, -pi)) * .6, s * (.115 if name != "tod" else .13), .092 + fz + .13 * max(0, math.sin(-pi)))); 
        if kind == "reiter": ank = RP["stirrup"][0 if s > 0 else 1].lerp(ank, off); pi = lerp(.10, pi, off)
        knee, ank = ik(h, ank, .435, .435, V((1, s * (.16 if kind != "reiter" else .16 + .7 * (1 - off)), .12 if lean < .9 else -.6))); legs.append((h, knee, ank))
        pts = path(h, knee, ank, .10); sleeve(pts, [(0, .100), (.18, .100), (.42, .076), (.52, .072), (.66, .074), (.86, .050), (1, .046)], HO if kind != "bogen" or s > 0 or var == 2 else CO, 24, .05, s * 3.)
        up_, lo_ = (knee - h).normalized(), (ank - knee).normalized(); fr_ = V((0, 1, 0)).cross((up_ + lo_).normalized()).normalized(); fr_ = fr_ if fr_.dot(fw) > -.2 else -fr_
        shin = V((0, 1, 0)).cross(lo_).normalized(); shin = shin if shin.x * up.z + shin.z * -up.x > -.4 else -shin; SF = Matrix((shin, lo_.cross(shin), lo_)).transposed()
        if RI:
            # Beinschiene mit Grat, Riemen und Kniebuckel mit Seitenflügel
            gv = []; N = 14
            for a in range(9):
                t = a / 8; c = knee.lerp(ank, .12 + .74 * t); r = lerp(.074, .053, t) * (1 + .12 * math.sin(t * math.pi))
                for b in range(N + 1): q = (b / N - .5) * 2.7; gv.append(c + SF @ V((math.cos(q) * r * (1.10 + .10 * math.exp(-(q / .22) ** 2)), math.sin(q) * r * 1.04, 0)))
            gf = [(a * (N + 1) + b, a * (N + 1) + b + 1, (a + 1) * (N + 1) + b + 1, (a + 1) * (N + 1) + b) for a in range(8) for b in range(N)]; g = add(mesh("schiene", gv, gf, ST, True)); q = g.modifiers.new("d", "SOLIDIFY"); q.thickness = .007; q.offset = 1; sub(g)
            for t in (.30, .72): c = knee.lerp(ank, t); r = lerp(.082, .058, t); loft([(c - lo_ * .010, r, r), (c + lo_ * .010, r, r)], LE, SF, 24, False)
            KF = Matrix((fr_, (up_ + lo_).normalized().cross(fr_), (up_ + lo_).normalized())).transposed(); ball(knee + fr_ * .022, .068, ST, (.82, .98, 1.12), KF); loft([(knee - (up_ + lo_).normalized() * .055 + fr_ * .01, .084, .082), (knee - (up_ + lo_).normalized() * .040 + fr_ * .012, .088, .084)], IR, KF, 24, False); ball(knee + fr_ * .01 - V((0, .068, 0)), .034, ST, (1.1, .4, 1.1), KF)
        if not RI:   # Wadenwickel und hoher weicher Stiefelschaft
            for q in range(6): t = .40 + .085 * q; c = knee.lerp(ank, t); rr_ = lerp(.079, .056, (t - .4) / .5); loft([(c - lo_ * .016, rr_, rr_), (c + lo_ * .014, rr_ + .004, rr_ + .004)], GA if q < 4 else DL, SF @ Matrix.Rotation((-1) ** q * .16, 3, "X"), 24, False)
            loft([(knee + (up_ - lo_) * .0 + lo_ * .055, .083, .080), (knee + lo_ * .080, .081, .078)], LE, SF, 24, False)
            if kind == "axt": tufts([(ank - lo_ * .150 + SF @ V((math.cos(b) * .060, math.sin(b) * .058, 0)), SF @ V((math.cos(b), math.sin(b), 0)) * .55 + lo_) for b in (z * math.tau / 34 for z in range(68))], .062, .020)
        # Stiefel mit Sohle, Spitze und Riemen
        FF = Matrix.Rotation(-pi, 3, "Y") @ Matrix.Rotation(s * .16, 3, "Z"); T = lambda x, y, z: ank + FF @ V((x, y, z))
        loft([(T(-.004, 0, .125), .066, .062), (T(0, 0, .06), .056, .052), (T(.006, 0, .0), .070, .050), (T(.040, 0, -.032), .108, .052), (T(.056, 0, -.056), .128, .055), (T(.058, 0, -.074), .130, .054)], DL, FF, 28); loft([(T(.058, 0, -.060), .128, .052), (T(.060, 0, -.070), .139, .060), (T(.060, 0, -.092), .137, .059)], DL, FF, 28); loft([(T(.004, 0, .028), .064, .057), (T(.008, 0, .010), .070, .058)], LE, FF, 24, False)
    # -- Rumpf: Kettenhemd, darüber Waffenrock mit Falten, die den Oberschenkeln folgen
    down = (V((0, 0, -1)).lerp(-up, sm((abs(lean) - .15) / .7))).normalized(); out_ = V((-down.z, 0, down.x))
    def skirt(length, grow, folds, amp, mat, ragged, n=72, lv=9):
        R = []
        for a in range(lv + 1):
            t = a / lv; dd = t * length; c = pel + down * dd; xs = [0.]
            for h, kn, _ in legs: v = kn - h; comp = max(.16, v.dot(down)); xs.append((h + v * min(1.05, dd / comp) - c).dot(out_))
            lo_, hi = min(xs), max(xs); rx = max(.176 + .085 * t, (hi - lo_) / 2 + .156 * min(1., .55 + t)) + grow; ry = .212 + (.062 if kind != "reiter" else .165) * min(1., t * 1.6) + grow; c = c + out_ * (hi + lo_) / 2; ring = []
            for j in range(n):
                b = j * math.tau / n; w = 1 + amp * t ** .8 * (math.sin(b * folds + 1.3) + .6 * math.sin(b * (folds * 2 - 3) + t * 1.5) + .8 * noise.noise(V((math.cos(b) * 2.4, math.sin(b) * 2.4, t * 1.5 + team))))
                rag = ragged * t ** 3 * (noise.noise(V((math.cos(b) * 5, math.sin(b) * 5, 4. + team))) * .06 + noise.noise(V((math.cos(b) * 17, math.sin(b) * 17, 1.))) * .022)
                ring.append(c + out_ * (rx * w * math.cos(b)) + Y * (ry * w * math.sin(b)) + down * rag)
            R.append(ring)
        o = rings(R, mat, n, False); return o
    LR = (.355, .300, .395)[var]; skirt(LR + .050, -.012, 13, .022, MAIL, .3) if kind != "bogen" else skirt((.42, .36, .45)[var], -.010, 26, .030, GA, .15)
    if kind != "schwert": LR = {"bogen": (.24, .20, .27), "axt": (.33, .28, .36), "reiter": (.34, .28, .37)}[kind][var]
    skirt(LR, .010, 10, .095, CO, 1.)
    body = [(-.02, .172, .198, 0), (.06, .160, .186, .1), (.15, .158, .184, .25), (.27, .178, .206, .5), (.38, .182, .224, .8), (.455, .160, .232, 1), (.515, .115, .175, 1), (.56, .076, .088, 1), (.60, .064, .070, 1)]
    def torso(g, mat, i0, i1, wr, n=60):
        R = []
        for q, rx, ry, f in body[i0:i1]:
            F = FT(f); R.append([at(q) + F @ V(((rx + g) * math.cos(a) * (1.05 if math.cos(a) > 0 else .96) * (1 + wr * noise.noise(V((math.cos(a) * 2, math.sin(a) * 2, q * 9)))), (ry + g) * math.sin(a) * (1 + wr * noise.noise(V((math.cos(a) * 3, math.sin(a) * 3, q * 7 + 5)))), 0)) for a in (j * math.tau / n for j in range(n))])
        return rings(R, mat, n, True)
    if RI: torso(.0, MAIL, 0, 9, .02); torso(.013, CO, 0, 6, .09)
    elif kind == "axt":   # Schuppenpanzer: überlappende Eisenplättchen in Reihen, Schulterfell
        torso(.0, MAIL, 0, 9, .02); torso(.010, LE, 0, 6, .02); v, f = [], []; v2, f2 = [], []
        for a in range(11):
            q = .02 + .044 * a; k_ = next(k for k in range(len(body) - 1) if q <= body[k + 1][0] + 1e-6); b0, b1 = body[k_], body[k_ + 1]; t = (q - b0[0]) / (b1[0] - b0[0]); rx, ry, fq = (lerp(b0[z], b1[z], t) for z in (1, 2, 3)); F = FT(fq); m_ = 34
            for b in range(m_):
                b = (b + .5 * (a % 2)) * math.tau / m_; nn = F @ V((math.cos(b), math.sin(b), 0)); tt = F @ V((-math.sin(b), math.cos(b), 0)); c = at(q) + F @ V(((rx + .016) * math.cos(b) * 1.03, (ry + .016) * math.sin(b), 0)); V_, F_ = (v2, f2) if var == 0 and a in (4, 8) else (v, f); e = len(V_)
                V_ += [c + tt * x + up * z + nn * y for x, z, y in ((-.0205, .034, 0), (.0205, .034, 0), (.0215, -.012, .010), (.012, -.030, .013), (0, -.036, .014), (-.012, -.030, .013), (-.0215, -.012, .010), (0, .000, .017))]
                F_ += [(e + 7, e + z, e + (z + 1) % 7) for z in range(7)]
        for V_, F_, mt in ((v, f, IR if var != 1 else plain("horn", (.17, .085, .038), .45, 0, .5, 16)), (v2, f2, BR)):
            if V_: add(mesh("schuppen", V_, F_, mt))
        F = FT(1.); w_ = random.Random(3); tufts([(at(.470 + .075 * z) + F @ V(((.158 - .045 * z) * math.cos(b) * 1.1, (.250 - .090 * z) * math.sin(b), 0)), F @ V((math.cos(b) * .9, math.sin(b), 0)) - up * w_.uniform(.35, 1.0)) for z in (0, .35, .7, 1.) for b in (w_.uniform(0, math.tau) for _ in range(95))], .085, .026)
    else:                 # gesteppter Wams mit echten Steppwülsten, darüber Überwurf in der Farbe der Seite
        R = []
        for a in range(33):
            q = -.02 + .56 * a / 32; k_ = next(k for k in range(len(body) - 1) if q <= body[k + 1][0] + 1e-6); b0, b1 = body[k_], body[k_ + 1]; t = (q - b0[0]) / (b1[0] - b0[0]); rx, ry, f_q = (lerp(b0[z], b1[z], t) for z in (1, 2, 3)); F = FT(f_q)
            R.append([at(q) + F @ V(((rx + .004 + .006 * abs(math.sin(b * 14))) * math.cos(b), (ry + .004 + .006 * abs(math.sin(b * 14))) * math.sin(b), 0)) for b in (j * math.tau / 168 for j in range(168))])
        rings(R, GA, 168, False, 0); torso(.016, CO if var != 1 else LE, 0, 6, .09)
    # Gürtel mit Schnalle, herabhängendem Ende, Tasche und Schwertscheide
    F0 = FT(.05); belt = lambda q, g: (at(q), .186 + g, .212 + g); loft([belt(-.022, .004), belt(.026, .0)], LE, F0, 48, False); kbox(at(.002) + F0 @ V((.155, -.128, 0)), (.045, .012, .058), BR, F0 @ Matrix.Rotation(-.85, 3, "Z")); bar(at(-.01) + F0 @ V((.14, -.16, 0)), at(-.01) + F0 @ V((.14, -.17, 0)) + down * .17, .020, LE, .008)
    kbox(at(-.075) + F0 @ V((-.03, -.232, 0)), (.105, .050, .100), LE, F0, .018); kbox(at(-.052) + F0 @ V((-.03, -.256, 0)), (.110, .012, .055), DL, F0, .008); ball(at(-.082) + F0 @ V((-.03, -.264, 0)), .010, BR)
    if kind == "schwert":
        sc = at(-.03) + V((.02, .235, 0)); sd = (down + V((-.55 if name != "tod" else -.55 - 3.5 * i / n, .05, 0))).normalized() if lean < .9 else (-up + V((0, .1, 0))).normalized(); bar(sc, sc + sd * .70, .048, DL, .022); bar(sc + sd * .64, sc + sd * .72, .054, BR, .028); bar(sc, sc + sd * .05, .054, BR, .028)
    # Schrägriemen mit Nieten
    sp, sn = [], []; SW = {"schwert": .042, "bogen": .030, "axt": .105, "reiter": .042}[kind]; sg = 1.12 if kind == "axt" else 1.
    for q in range(33):
        t = q / 32; a = lerp(1.25, -1.35, t); rx, ry = lerp(.150, .186, math.sin(t * math.pi) ** .7), lerp(.205, .216, t); F = FT(lerp(1., .1, t)); sp.append(at(lerp(.515, .03, t)) + F @ V((rx * math.cos(a) * 1.09 * sg, ry * math.sin(a) * 1.05 * sg, 0))); sn.append(F @ V((math.cos(a), math.sin(a), .1)))
        if q % 5 == 2 and kind != "axt": ball(sp[-1] + sn[-1] * .013, .008, BR)
    ribbon(sp, sn, SW, .011, LE if kind != "axt" else CO)
    if kind == "bogen":   # Hüftköcher mit Pfeilen, Dolch, Faustschild mit eigenem Zeichen
        qd = (down * -1 + V((-.46, -.10, 0))).normalized() if lean < .9 else (up + V((0, -.2, .15))).normalized(); qb = at(-.17) + F0 @ V((-.085, -.262, 0)); QF = qd.to_track_quat("Z", "Y").to_matrix()
        loft([(qb - qd * .17, .040, .034), (qb - qd * .10, .050, .040), (qb + qd * .12, .056, .044), (qb + qd * .20, .062, .048)], LE, QF, 28); loft([(qb + qd * .175, .066, .052), (qb + qd * .205, .066, .052)], DL, QF, 28, False); loft([(qb - qd * .10, .054, .044), (qb - qd * .085, .054, .044)], BR, QF, 28, False)
        rr = random.Random(7)
        for q in range(11 if P["ar"] < .5 or name != "hieb" else 10):
            p0 = qb + qd * .17 + QF @ V((rr.uniform(-.040, .040), rr.uniform(-.028, .028), 0)); qe = (qd + V((rr.uniform(-.08, .08), rr.uniform(-.06, .06), 0))).normalized(); bar(p0, p0 + qe * .19, .009, HO)
            for z in range(3): kbox(p0 + qe * .135 + (Matrix.Rotation(z * 2.09, 3, qe) @ qe.cross(Y).normalized()) * .014, (.026, .003, .085), C2 if q % 3 else CO, Matrix.Rotation(z * 2.09, 3, qe) @ Matrix((qe.cross(Y).normalized(), Y, qe)).transposed(), .001)
        db = at(-.04) + F0 @ V((.09, -.215, 0)); bar(db, db + (down + V((-.18, 0, 0))).normalized() * .20, .030, DL, .016); bar(db - down * .10, db, .022, BR, .018); bar(db + fw * .035, db - fw * .035, .014, BR)
        bc = at(-.10) + F0 @ V((-.205, .06, 0)); bn = (F0 @ V((-1, -.35, 0))).normalized(); BF = bn.to_track_quat("Z", "Y").to_matrix(); loft([(bc, .125, .125), (bc + bn * .014, .122, .122), (bc + bn * .022, .100, .100)], CO, BF, 40); loft([(bc + bn * .004, .130, .130), (bc + bn * .018, .128, .128)], IR, BF, 40, False); ball(bc + bn * .026, .040, ST, (1, 1, .7), BF)
        for a in range(8): b = a * math.tau / 8; ball(bc + BF @ V((math.cos(b) * .085, math.sin(b) * .085, .026)), .009, BR)
    # -- Arme
    sho = [neck + FT(1.) @ V((0, s * .205, -.062)) for s in (1, -1)]; hand = []; arms = []
    for s, o, tg in ((1, sho[0], P["hl"]), (-1, sho[1], P["hr"])):
        tg = neck + FL @ V(tg); tg.z = max(tg.z, .05); pole = FL @ (V((-.45, s * .55, -.8)) if s < 0 else V((-.2, .5, -.9))); el, wr = ik(o, tg, .290, .262, pole); arms.append((o, el, wr)); pts = path(o, el, wr, .08)
        sleeve(pts, [(0, .098), (.12, .098), (.36, .074), (.50, .070), (.62, .064), (.85, .044), (1, .036)], GA, 22, .07, s * 5.)
        if kind != "bogen": sleeve(pts, [(0, .112), (.12, .110), (.36, .088), (.46, .092)] if var < 2 and RI else [(0, .118), (.14, .114), (.40, .086), (.52, .080), (.70, .076)], MAIL, 26, .05, s * 2., 0, .45 if var < 2 and RI else .68)
        fd = (wr - el).normalized(); sd_ = fd.cross(V((0, 0, 1)) if abs(fd.z) < .9 else fw).normalized(); AF = Matrix((sd_, fd.cross(sd_), fd)).transposed()
        for a in range(10 if var < 2 and RI else 0): b = a * math.tau / 10; c = lambda t, r: el.lerp(wr, t) + AF @ V((math.cos(b) * r, math.sin(b) * r, 0)); bar(c(.34, .062), c(.93, .044), .020, ST if a % 2 else IR, .008)
        for t, r in ((.42, .066), (.82, .053))[0 if var < 2 else 1:] if RI else (): c = el.lerp(wr, t); loft([(c - fd * .012, r, r), (c + fd * .012, r, r)], LE, AF, 22, False)
        ud = (el - o).normalized(); ax = (FT(1.) @ V((0, s * .75, .75))).normalized()
        if var < 2 and RI:
            ud = (el - o).normalized(); eb = ((el - o).normalized() - fd).normalized(); EF = eb.to_track_quat("Z", "Y").to_matrix(); ball(el + eb * .018, .055, IR, (1.0, 1.0, .62), EF); ball(el + eb * .040, .022, ST, (1, 1, .9), EF)
            # Schulter: drei überlappende Platten
            ax = (FT(1.) @ V((0, s * .75, .75))).normalized(); OF = ax.to_track_quat("Z", "Y").to_matrix(); ball(o + V((0, 0, .004)) - ax * .022, .110, ST, (1.10, 1.02, .66), OF); loft([(o + ax * .000, .116, .110), (o + ax * .012, .114, .108)], IR, OF, 32, False)
            for q in (1, 2): dq = ax.lerp(ud, .34 * q + .12).normalized(); c = o + ud * (.030 * q) + dq * .012; QF = ud.to_track_quat("Z", "Y").to_matrix(); loft([(c + ud * .010, .106 - .004 * q, .106 - .004 * q), (c + ud * .044, .112 - .005 * q, .112 - .005 * q)], IR if q == 1 else ST, QF, 28, False)
        if var < 2 and RI: ball(o + ax * .052, .011, BR)
        if kind == "axt":     # Lederschienen mit Eisenreifen
            loft([(el.lerp(wr, .30), .080, .078), (el.lerp(wr, .62), .068, .066), (el.lerp(wr, .95), .052, .050)], LE, AF, 28)
            for t in (.36, .62, .88): c = el.lerp(wr, t); q = lerp(.082, .058, (t - .36) / .52); loft([(c - fd * .012, q, q), (c + fd * .012, q, q)], IR if t != .62 else BR, AF, 28, False)
        if kind == "bogen":   # Schulterkappe des Überwurfs, Armschutz an der Bogenhand
            UF = ud.to_track_quat("Z", "Y").to_matrix(); loft([(o + ax * .040 - ud * .02, .070, .066), (o + ud * .015, .112, .108), (o + ud * .075, .114, .110), (o + ud * .095, .110, .106)], CO if var != 1 else LE, UF, 28)
            if s > 0:
                loft([(el.lerp(wr, .34), .068, .066), (el.lerp(wr, .62), .062, .060), (el.lerp(wr, .92), .050, .048)], LE, AF, 28)
                for t in (.42, .62, .82): c = el.lerp(wr, t); q = lerp(.068, .055, (t - .42) / .4); loft([(c - fd * .008, q, q), (c + fd * .008, q, q)], DL, AF, 28, False)
            else: loft([(el.lerp(wr, .80), .054, .052), (el.lerp(wr, .98), .048, .046)], DL, AF, 24, False)
        hand.append((wr + fd * .055, fd))
    # -- Schwert
    if kind == "schwert":
        h, fd = hand[1]; g = P["g"]; sx = V((math.sin(g), -.12, math.cos(g))).normalized(); s0 = P["sw"]
        if s0 > 0: tgt = V((.62, -.42, .035)); t = s0 ** 1.5; sh = h.lerp(tgt, t); sx = sx.lerp(V((.93, -.36, .0)), t).normalized()
        else: sh = h
        yy = V((0, 1, 0)); xx = yy.cross(sx).normalized(); yy = sx.cross(xx); R = Matrix((xx, yy, sx)).transposed(); v = []
        for t, w in ((.060, .030), (.30, .029), (.60, .025), (.80, .018)): v += [sh + R @ V(q) for q in ((-w, 0, t), (-w * .35, -.0085, t), (0, -.0045, t), (w * .35, -.0085, t), (w, 0, t), (w * .35, .0085, t), (0, .0045, t), (-w * .35, .0085, t))]
        v.append(sh + sx * .895); f = [(a * 8 + b, a * 8 + (b + 1) % 8, a * 8 + 8 + (b + 1) % 8, a * 8 + 8 + b) for a in range(3) for b in range(8)] + [(24 + b, 24 + (b + 1) % 8, 32) for b in range(8)]; add(mesh("klinge", v, f, BL))
        for q in (-1, 1): bar(sh + R @ V((0, 0, .052)), sh + R @ V((q * .112, 0, .066)), .024, BR, .020); ball(sh + R @ V((q * .114, 0, .066)), .016, BR)
        bar(sh - sx * .085, sh + sx * .045, .027, LE); 
        for q in range(5): c = sh - sx * (.07 - q * .025); loft([(c, .018, .018), (c + sx * .006, .018, .018)], DL, R, 12, False)
        ball(sh - sx * .105, .028, BR, (1, .7, 1), R)
    elif kind == "reiter":   # Lanze mit Handschutz und wehendem Wimpel, Zügel zur linken Hand
        h, fd = hand[1]; g = P["g"]; sx = V((math.sin(g), -.10, math.cos(g))).normalized(); s0 = P["sw"]; sh = h
        if s0 > 0: t = s0 ** 1.4; sh = h.lerp(V((.75, -.50, .05)), t); sx = sx.lerp(V((.97, -.25, .0)), t).normalized()
        xx = Y.cross(sx).normalized(); yy = sx.cross(xx); R = Matrix((xx, yy, sx)).transposed(); X = lambda x, y, z: sh + R @ V((x, y, z)); LZ = plain("lanze", (.27, .150, .070), .55, 0, .5, 18)
        loft([(X(0, 0, -.60), .017, .017), (X(0, 0, -.20), .024, .024), (X(0, 0, .12), .023, .023), (X(0, 0, 1.38), .0155, .0155)], LZ, R, 16); loft([(X(0, 0, .085), .060, .060), (X(0, 0, .10), .062, .062), (X(0, 0, .175), .028, .028)], ST, R, 22)
        loft([(X(0, 0, 1.30), .020, .020), (X(0, 0, 1.42), .017, .017), (X(0, 0, 1.45), .038, .010), (X(0, 0, 1.52), .034, .009), (X(0, 0, 1.68), .001, .001)], BL, R, 16); loft([(X(0, 0, 1.29), .024, .024), (X(0, 0, 1.33), .024, .024)], BR, R, 16)
        for q in range(9): z = -.52 + q * .06; loft([(X(0, 0, z), .0255, .0255), (X(0, 0, z + .012), .0255, .0255)], C2 if q % 2 else CO, R, 14) if z < -.12 else None
        wn = V((-sx.z, 0, sx.x)).normalized(); fi = math.pi * sm((g - .45) / .5) if s0 < .3 else math.pi / 2; wd = wn * math.cos(fi) - Y * math.sin(fi) if s0 < .3 else V((-.25, -.97, 0)); wd = (wd - sx * wd.dot(sx)).normalized(); v, f = [], []; m_ = 14; ph = (i / n) * math.tau if name in ("steh", "lauf") else i * .8
        nn = sx.cross(wd).normalized()
        for a in range(m_ + 1):
            t = a / m_; w_ = lerp(.105, .050, t); wa = nn * (.030 * math.sin(t * 8 - ph * 2) * t) - V((0, 0, .06 * t * t)); c = X(0, 0, 1.17) + wd * (.018 + .40 * t) + wa; v += [c + sx * w_, c - sx * w_] if a < m_ - 3 else [c + sx * w_, c + sx * w_ * lerp(.0, .8, (a - m_ + 3) / 3)]
        f = [(a * 2, a * 2 + 1, a * 2 + 3, a * 2 + 2) for a in range(m_)]; o = add(mesh("wimpel", v, f, CO, True)); q = o.modifiers.new("d", "SOLIDIFY"); q.thickness = .006
        if off < .5:
            for b_ in RP["bit"]: e_ = hand[0][0] + V((0, .0, -.03)); pr = [b_.lerp(e_, z) - V((0, 0, .10 * math.sin(z * math.pi))) for z in (k / 8 for k in range(9))]; ribbon(pr, [V((0, (1 if b_.y > 0 else -1), .2))] * 9, .018, .006, LE)
    elif kind == "axt":   # Langstielige Axt: Stiel durch beide Hände, geschmiedetes Blatt mit heller Schneide
        s0 = P["sw"]; h, h2 = hand[0][0], hand[1][0]; sx = (h2 - h).normalized(); sh = h
        if s0 > 0: t = s0 ** 1.5; sh = h.lerp(V((.15, -.46, .035)), t); sx = sx.lerp(V((.95, -.28, .0)), t).normalized()
        ed = (Y.cross(sx) if s0 == 0 else Y.cross(sx).lerp(V((.28, .95, 0)), s0 ** 1.5)); ed = (ed - sx * ed.dot(sx)).normalized(); yy = sx.cross(ed); R = Matrix((ed, yy, sx)).transposed(); X = lambda x, y, z: sh + R @ V((x, y, z))
        loft([(X(0, 0, -.15), .021, .018), (X(0, 0, -.13), .024, .021), (X(0, 0, .10), .0175, .0155), (X(0, 0, .55), .0175, .0155), (X(0, 0, .885), .020, .017)], plain("stiel", (.24, .125, .055), .5, 0, .6, 22), R, 16); loft([(X(0, 0, -.155), .026, .023), (X(0, 0, -.125), .026, .023)], IR, R, 16)
        for q in range(7): c = -.05 + .030 * q; loft([(X(0, 0, c), .022, .020), (X(0, 0, c + .010), .022, .020)], DL, R, 14, False)
        loft([(X(0, 0, .72), .030, .028), (X(0, 0, .745), .034, .032), (X(0, 0, .845), .034, .032), (X(0, 0, .87), .030, .028)], IR, R, 20)
        def blade(sg, top, bot, wid):    # Blattumriss von der Tülle zur Schneide, mittig dick, vorn scharf
            m_ = 14; v, f = [], []
            for a in range(m_ + 1):
                t = a / m_; z = lerp(bot, top, t); bow = wid * (1 - .20 * (2 * t - 1) ** 2); z0 = lerp(.755, .835, t)
                for x_, zz, th in ((.028, z0, .016), (bow * .45, lerp(z0, z, .42), .011), (bow * .84, lerp(z0, z, .90), .0065), (bow, z, .0008)): v += [X(sg * x_, th, zz), X(sg * x_, -th, zz)]
            for a in range(m_):
                for k in range(3):
                    e, g_ = a * 8 + k * 2, (a + 1) * 8 + k * 2; f += [(e, e + 2, g_ + 2, g_), (e + 1, g_ + 1, g_ + 3, e + 3)]
                e = a * 8 + 6; f.append((e, e + 1, e + 9, e + 8))
            for a in (0, m_): f += [(a * 8 + k * 2, a * 8 + k * 2 + 1, a * 8 + k * 2 + 3, a * 8 + k * 2 + 2) for k in range(3)]
            o = add(mesh("blatt", v, f, plain("blattstahl", (.40, .42, .45), .34, .55, .25, 14))); o.data.materials.append(BL); [setattr(pl, "material_index", 1) for pl in o.data.polygons if sum(abs((R.transposed() @ (o.data.vertices[z].co - sh)).x) for z in pl.vertices) / len(pl.vertices) > wid * .84]
        if var == 0: blade(1, .935, .615, .215); kbox(X(-.052, 0, .795), (.050, .036, .060), IR, R)
        elif var == 1: blade(1, .930, .660, .180); blade(-1, .930, .660, .180); loft([(X(0, 0, .87), .020, .018), (X(0, 0, .99), .003, .003)], ST, R, 12)
        else: blade(1, .975, .640, .190); loft([(X(-.030, 0, .795), .020, .020), (X(-.150, 0, .775), .003, .003)], ST, R @ Matrix.Rotation(-1.4, 3, "Y"), 12)
        for q in (.745, .845): loft([(X(0, 0, q - .006), .036, .034), (X(0, 0, q + .006), .036, .034)], BR, R, 20, False)
    else:                 # Langbogen: biegt sich beim Spannen, Sehne läuft durch die Zughand
        s0 = P["sw"]; h, h2 = hand[0][0], hand[1][0]; dr = P["dr"]; ad = V((math.cos(P["ba"]), -.04, math.sin(P["ba"])))
        if dr > .02: ad = ad.lerp((h - h2).normalized(), sm(dr)).normalized()
        bu = (V((-ad.z, 0, ad.x)) + V((0, .16, 0))).normalized(); bu = (bu - ad * bu.dot(ad)).normalized(); bh = h
        if s0 > 0: t = s0 ** 1.5; bh = h.lerp(V((.42, .34, .04)), t); bu = bu.lerp(V((.96, -.28, .0)), t).normalized(); ad = ad.lerp(V((.2, .9, .0)), t).normalized(); ad = (ad - bu * ad.dot(bu)).normalized()
        sy = ad.cross(bu); pts = [bh + bu * q * (.80 - .085 * dr) + ad * (.035 - (.115 + .23 * dr) * abs(q) ** 1.9 + .035 * abs(q) ** 7) for q in (k / 20 - 1 for k in range(41))]; R = []
        for q, p in enumerate(pts):
            t = (pts[min(40, q + 1)] - pts[max(0, q - 1)]).normalized(); n_ = t.cross(sy).normalized(); e = .0265 * (1 - .58 * abs(q / 20 - 1) ** 1.6); R.append([p + n_ * e * math.cos(a) + sy * e * .85 * math.sin(a) for a in (k * math.tau / 12 for k in range(12))])
        rings(R, plain("eibe", (.30, .155, .060), .38, 0, .35, 26), 12); loft([(bh - bu * .055, .033, .031), (bh + bu * .055, .033, .031)], LE, Matrix((ad, sy, bu)).transposed() if abs(ad.cross(sy).dot(bu)) > .5 else None, 18, False)
        for q in (0, 40): ball(pts[q], .013, C2)
        rest = (pts[0] + pts[-1]) / 2; nock = rest.lerp(h2, min(1, dr * 1.0)) if s0 == 0 else rest; SE = plain("sehne", (.62, .58, .50), .7); [loft([(a_, .0062, .0062), (b_, .0062, .0062)], SE, (b_ - a_).to_track_quat("Z", "Y").to_matrix(), 8) for a_, b_ in ((pts[0], nock), (nock, pts[-1]))]
        if P["ar"] > .5 and s0 == 0:
            if name == "hieb" and i * 10 / n < 1.9: a0_, dv = h2, V((.35, .1, .93)).normalized().lerp(ad, sm((i * 10 / n - 1.2) / .7)).normalized()
            else: a0_ = nock if dr > .02 or name != "hieb" else h2.lerp(nock, sm((i * 10 / n - 1.9) / .6)); dv = ad.lerp(((bh + sy * -.018 + bu * .022) - a0_).normalized(), sm(dr)).normalized()
            bar(a0_, a0_ + dv * .76, .0165, plain("schaft", (.40, .28, .15), .6)); AFx = Matrix((dv, bu.cross(dv).normalized(), bu)).transposed(); loft([(a0_ + dv * .755, .016, .013), (a0_ + dv * .775, .027, .010), (a0_ + dv * .835, .002, .002)], ST, dv.to_track_quat("Z", "Y").to_matrix(), 10)
            for z in range(3): kbox(a0_ + dv * .085 + (Matrix.Rotation(z * 2.09, 3, dv) @ bu) * .015, (.105, .003, .030), C2 if z else CO, Matrix.Rotation(z * 2.09, 3, dv) @ AFx, .001)
    # -- Hände mit Fingern um Griff oder Schildriemen
    for q, (h, fd) in enumerate(hand):
        gx = sx if kind == "axt" and s0 < .1 else (sx if RI else sy) if q and s0 < .1 else (bu if kind == "bogen" else V((0, .25, 1)).normalized()) if not q else (fd.cross(Y) + V((0, 0, .01))).normalized(); a = (fd - gx * fd.dot(gx)).normalized(); b = gx.cross(a); ball(h - a * .022, .040, LE, (.9, .72, 1.05), Matrix((a, b, gx)).transposed())
        loft([(h - fd * .075, .046, .046), (h - fd * .035, .040, .038)], LE, fd.to_track_quat("Z", "Y").to_matrix(), 20, False)
        for e in range(4):
            c = h + gx * (.030 - .020 * e); p = [c + a * -.004 + b * -.034, c + a * .024 + b * -.024, c + a * .030 + b * .004, c + a * .010 + b * .022]
            if (s0 > .3 and (q or not RI)) or (name == "tod" and i > n * .7): p = [c + a * (.01 + .022 * k) - b * .012 * (1 + .2 * k) for k in range(4)]
            for k in range(3): bar(p[k], p[k + 1], .017, LE)
    # -- Kopf: geformtes Gesicht, Bart, Kettenhaube, Helm
    hl = lean * (.45 if lean < .9 else .9) - P["nod"]; hu = V((math.sin(hl), 0, math.cos(hl))); HF = Matrix((V((hu.z, 0, -hu.x)), Y, hu)).transposed() @ Matrix.Rotation(tw * .35, 3, "Z"); hc = neck + hu * .150 + HF @ V((.018, 0, 0)); H = lambda x, y, z: hc + HF @ V((x, y, z))
    def face(p):
        x, y, z = p; r = 1.0
        gs = lambda y0, z0, sy, sz: math.exp(-((y - y0) / sy) ** 2 - ((z - z0) / sz) ** 2) if x > 0 else 0
        r += .30 * gs(0, -.10, .15, .20) * (1.0 if z < .12 else .4) + .07 * gs(0, .30, .55, .12) - .15 * (gs(.36, .12, .16, .13) + gs(-.36, .12, .16, .13)) + .06 * (gs(.45, -.18, .22, .18) + gs(-.45, -.18, .22, .18)) + .10 * gs(0, -.80, .28, .22) - .05 * gs(0, -.40, .30, .06)
        return V((x * r * .098, y * .080 * (1 - .22 * max(0, -z)), z * .122))
    bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=48, v_segments=32, radius=1.); 
    for q in bm.verts: q.co = H(*face(q.co))
    me = bpy.data.meshes.new("kopf"); bm.to_mesh(me); bm.free(); me.materials.append(SK); me.polygons.foreach_set("use_smooth", [True] * len(me.polygons)); add(link(bpy.data.objects.new("kopf", me)))
    for s in (-1, 1): ball(H(.080, s * .031, .014), .0115, C2 if False else plain("auge", (.55, .52, .48), .25)); ball(H(.0905, s * .031, .013), .0058, DL); kbox(H(.092, s * .032, .034), (.014, .040, .010), HR, HF @ Matrix.Rotation(s * -.18, 3, "X"))
    rr = random.Random(5)
    for q in range(((90, 26, 70), (90, 60, 0))[team][var]):   # Bart aus einzelnen Strähnen
        a = rr.uniform(-1.15, 1.15); z = rr.uniform(-.105, -.040) if abs(a) > .25 else rr.uniform(-.108, -.066); p = H(.094 * math.cos(a) * (1 - .1 * abs(a)), .078 * math.sin(a), z); bar(p, p + HF @ V((.010 * math.cos(a) + rr.uniform(-.004, .008), rr.uniform(-.008, .008), -rr.uniform(.022, .046))), .0085, HR)
    for s in (-1, 1) if (team, var) != (1, 2) else (): bar(H(.104, s * .004, -.046), H(.092, s * .036, -.062), .013, HR)
    N = 40; R_ = []       # Kettenhaube mit Gesichtsöffnung
    for z, rx, ry, op in ((-.245, .178, .205, 0), (-.20, .150, .176, 0), (-.155, .112, .118, .0), (-.118, .104, .098, .20), (-.07, .108, .097, .75), (-.02, .110, .098, .85), (.04, .112, .100, .8), (.09, .108, .098, .3), (.13, .078, .074, 0)):
        ring = []
        for j in range(N): a = j * math.tau / N; c = max(0, math.cos(a)) ** 3; ring.append(H(-.012 + rx * math.cos(a) - op * c * .075, ry * math.sin(a), z) if z > -.15 else neck + FT(.7) @ V((-.004 + rx * math.cos(a), ry * math.sin(a), z + .150)))
        R_.append(ring)
    if RI or kind == "axt" and var != 1: rings(R_, MAIL, N)
    def shell(mat, prof, g=1.0):
        R_ = []
        for z, rx, ry, op in prof:
            R_.append([H(-.012 + rx * math.cos(a) - op * max(0, math.cos(a)) ** 3 * .075, ry * math.sin(a), z) for a in (j * math.tau / 40 for j in range(40))])
        return rings(R_, mat, 40)
    if kind == "bogen":
        CAP = [(z, rx + .006, ry + .006, op) for z, rx, ry, op in ((-.245, .196, .222, 0), (-.20, .170, .196, 0), (-.155, .122, .126, .0), (-.118, .108, .102, .30), (-.07, .112, .102, .85), (-.02, .114, .103, .95), (.04, .117, .106, .85), (.09, .116, .104, .35), (.14, .086, .080, 0), (.158, .030, .030, 0))]
        def cowl(mat, z1=9.):
            R_ = []
            for z, rx, ry, op in CAP:
                if z > z1: continue
                R_.append([(H(-.012 + rx * math.cos(a) - op * max(0, math.cos(a)) ** 3 * .078, ry * math.sin(a), z) if z > -.15 else neck + FT(.7) @ V((-.004 + rx * math.cos(a) * (1 + .05 * math.sin(a * 7)), ry * math.sin(a) * (1 + .04 * math.sin(a * 6 + 1)), z + .150))) for a in (j * math.tau / 44 for j in range(44))])
            return rings(R_, mat, 44)
        hair = lambda z0, z1, x0: [ribbon([H(x0 - .02 + (.104 - .02 * q) * math.cos(a), .098 * math.sin(a), lerp(z0, z1, q)) for q in (0., .35, .7, 1.)], [HF @ V((math.cos(a), math.sin(a), 0))] * 4, .020, .007, HR) for a in (1.0 + k * (math.tau - 2.0) / 26 for k in range(27))]
        if var == 0:      # Gugel mit langem Zipfel
            cowl(CO if team == 0 else C2); zp = [H(-.105, 0, .085), H(-.155, .01, .045), H(-.170, .015, -.03), H(-.165, .02, -.12), H(-.172, .02, -.22)]; rings([[p + HF @ V((math.cos(a) * w_, math.sin(a) * w_, 0)) for a in (k * math.tau / 14 for k in range(14))] for p, w_ in zip(zp, (.052, .040, .028, .021, .013))], CO if team == 0 else C2, 14)
        elif var == 1:    # Schulterkragen, Haare, breiter Filzhut (Blau) oder flache Kappe (Rot), Feder
            cowl(CO, -.14); hair(.05, -.10, .0)
            if team == 0: loft([(H(.0, 0, .046), .205, .188), (H(.0, 0, .058), .150, .138), (H(0, 0, .070), .122, .112), (H(-.004, 0, .125), .112, .102), (H(-.010, 0, .162), .070, .064), (H(-.012, 0, .170), .012, .012)], CO, HF, 44); loft([(H(0, 0, .070), .126, .115), (H(0, 0, .092), .122, .112)], C2, HF, 44, False)
            else: loft([(H(0, 0, .050), .122, .111), (H(.0, 0, .078), .150, .138), (H(-.006, 0, .108), .150, .136), (H(-.010, 0, .128), .095, .088), (H(-.010, 0, .134), .012, .012)], CO, HF, 44); loft([(H(0, 0, .040), .127, .115), (H(0, 0, .066), .127, .115)], C2, HF, 44, False)
            fs = [H(-.02 - .05 * q, -.118 - .01 * q, .075 + .16 * q - .05 * q * q) for q in (0., .25, .5, .75, 1.)]; ribbon(fs, [HF @ V((0, -1, 0))] * 5, .034, .003, C2 if team == 0 else plain("feder", (.10, .10, .11), .7))
        else:             # Eisenkappe über Bundhaube (Blau) oder Stoffbinde und offenes Haar (Rot)
            cowl(CO, -.14)
            if team == 0: shell(GA, [(-.10, .108, .100, .75), (-.05, .110, .101, .95), (.0, .112, .102, .95), (.05, .114, .103, .5), (.09, .110, .100, 0), (.13, .080, .075, 0), (.150, .02, .02, 0)]); loft([(H(-.004, 0, .050), .126, .114), (H(-.004, 0, .090), .121, .110), (H(-.008, 0, .135), .088, .082), (H(-.010, 0, .162), .010, .010)], ST, HF, 44); loft([(H(-.004, 0, .044), .131, .119), (H(-.004, 0, .062), .130, .118)], IR, HF, 44, False)
            else:
                hair(.09, -.13, .0); loft([(H(-.012, 0, .04), .112, .102), (H(-.014, 0, .10), .102, .094), (H(-.016, 0, .135), .060, .056), (H(-.016, 0, .145), .01, .01)], HR, HF, 36); loft([(H(-.006, 0, .034), .118, .107), (H(-.006, 0, .046), .124, .113), (H(-.006, 0, .062), .117, .106)], CO, HF, 40, False); bar(H(-.115, .02, .046), H(-.170, .04, -.07), .030, CO, .007)
    elif kind == "reiter" and var == 0:   # Topfhelm mit Sehschlitz, Kreuzbeschlag und Zimier-Flügel
        loft([(H(.006, 0, -.135), .126, .112), (H(.004, 0, -.06), .132, .118), (H(.002, 0, .03), .130, .118), (H(-.002, 0, .115), .118, .108), (H(-.004, 0, .128), .108, .100), (H(-.004, 0, .136), .012, .012)], ST if team == 0 else IR, HF, 48)
        ring_ = lambda z, w, mt, b0=-1.25, b1=1.25: ribbon([H(.003 + .134 * math.cos(b), .121 * math.sin(b), z) for b in (lerp(b0, b1, k / 16) for k in range(17))], [HF @ V((math.cos(b), math.sin(b), 0)) for b in (lerp(b0, b1, k / 16) for k in range(17))], w, .009, mt)
        ring_(.018, .013, DL, -1.05, 1.05); ring_(.036, .020, BR); ring_(.0, .020, BR); ribbon([H(.139, 0, z) for z in (.125, .06, 0., -.06, -.13)], [HF @ V((1, 0, 0))] * 5, .026, .011, BR)
        for a in range(4):
            for z in range(3): b = .32 + .17 * a; ball(H(.003 + .137 * math.cos(-b), .124 * math.sin(-b), -.040 - .026 * z), .0062, DL)
        loft([(H(-.002, 0, .108), .124, .114), (H(-.002, 0, .126), .127, .117), (H(-.002, 0, .144), .118, .108)], CO, HF, 40, False)
        for q in range(9):      # Helmdecke: Stoffstreifen vom Wulst in den Nacken
            b = (q - 4) * .30; ribbon([H(-.004 - (.128 + .055 * z + .05 * z * z) * math.cos(b), -(.118 + .02 * z) * math.sin(b) + .02 * math.sin(z * 4 + q), .128 - (.20 + .035 * (q % 3)) * z) for z in (0., .25, .5, .75, 1.)], [HF @ V((-math.cos(b), -math.sin(b), .1))] * 5, .058, .009, CO if q % 2 else C2)
    elif kind == "axt" and var == 1:   # bloßer Kopf: langes Haar, Stirnband, geflochtener Zopf
        loft([(H(-.012, 0, .035), .113, .103), (H(-.014, 0, .09), .106, .098), (H(-.018, 0, .130), .072, .068), (H(-.018, 0, .148), .012, .012)], HR, HF, 36)
        [ribbon([H(-.02 + (.108 + .012 * math.sin(q * 3)) * math.cos(a), (.102 + .010 * math.sin(q * 3)) * math.sin(a), lerp(.09, -.21, q)) for q in (0., .25, .5, .75, 1.)], [HF @ V((math.cos(a), math.sin(a), 0))] * 5, .024, .008, HR) for a in (.95 + k * (math.tau - 1.9) / 30 for k in range(31))]
        loft([(H(-.006, 0, .036), .117, .107), (H(-.006, 0, .048), .123, .112), (H(-.006, 0, .062), .117, .106)], CO, HF, 40, False); ball(H(.116, 0, .049), .012, BR)
        for q in range(7): ball(H(-.125 - .006 * q, -.045 - .004 * q, -.02 - .038 * q), .024 - .0016 * q, HR, (1, 1, 1.15), HF)
        ball(H(-.166, -.072, -.275), .016, BR)
    elif kind == "axt" and var == 0:   # Brillenhelm: Halbkugel mit Grat, Reif und Augenschutz
        loft([(H(0, 0, .030), .127, .115), (H(0, 0, .058), .127, .115), (H(-.002, 0, .110), .112, .103), (H(-.004, 0, .150), .076, .071), (H(-.006, 0, .172), .014, .014)], ST if team == 0 else IR, HF, 48); loft([(H(0, 0, .026), .133, .121), (H(0, 0, .052), .133, .121)], BR, HF, 48, False)
        pr = [(k * math.pi / 14) for k in range(15)]; ribbon([H(.122 * math.cos(b) - .003, 0, .046 + .113 * math.sin(b)) for b in pr], [HF @ V((math.cos(b), 0, math.sin(b) + .05)) for b in pr], .026, .016, BR)
        ribbon([H(.040 + .092 * math.cos(b), .103 * math.sin(b), -.022 - .020 * math.sin(abs(b) * 2)) for b in (-1.15 + .115 * k for k in range(21))], [HF @ V((math.cos(b), math.sin(b), 0)) for b in (-1.15 + .115 * k for k in range(21))], .017, .010, IR)
        bar(H(.132, 0, .050), H(.139, 0, -.052), .026, IR, .012)
        for s in (-1, 1): bar(H(.066, s * .103, .040), H(.060, s * .104, -.030), .016, IR, .010)
        for a in range(10): b = a * math.tau / 10; ball(H(.134 * math.cos(b), .122 * math.sin(b), .039), .007, ST)
    elif kind == "axt":                # Spitzhelm mit Helmbusch in der Farbe der Seite
        loft([(H(0, 0, .030), .126, .114), (H(0, 0, .058), .126, .114), (H(-.002, 0, .110), .108, .100), (H(-.006, 0, .165), .066, .062), (H(-.010, 0, .215), .022, .021), (H(-.010, 0, .250), .012, .012)], ST, HF, 48); loft([(H(0, 0, .026), .132, .120), (H(0, 0, .054), .132, .120)], IR, HF, 48, False); bar(H(.130, 0, .050), H(.137, 0, -.045), .030, IR, .012); loft([(H(-.010, 0, .235), .018, .018), (H(-.010, 0, .262), .018, .018)], BR, HF, 16)
        rr_ = random.Random(4)
        for q in range(26): a = rr_.uniform(-.5, .5); g_ = rr_.uniform(.8, 1.15); ribbon([H(-.010 - .20 * g_ * t ** 1.0, .05 * a * t * 2, .262 + .075 * g_ * math.sin(t * 2.3) - .22 * g_ * t * t) for t in (0., .2, .4, .6, .8, 1.)], [HF @ V((.3, a, 1))] * 6, .016, .006, CO if team == 0 else C2)
    elif var == 1 and team == 0:      # Beckenhaube, vorn offen
        shell(ST, [(-.095, .120, .110, .55), (-.05, .122, .110, .95), (.0, .124, .112, .95), (.045, .126, .113, .6), (.070, .124, .112, .0), (.12, .108, .100, 0), (.165, .070, .066, 0), (.205, .022, .022, 0)])
        for s in (-1, 1):
            for q in range(5): ball(H(.030 - .012 * q, s * .110, -.080 + .032 * q), .0065, BR)
        ribbon([H(.114 * math.cos(b) + .002, .114 * math.sin(b), .056) for b in (k * math.pi / 14 - math.pi / 2 for k in range(15))], [HF @ V((math.cos(b), math.sin(b), 0)) for b in (k * math.pi / 14 - math.pi / 2 for k in range(15))], .022, .008, BR)
    elif var == 1:                  # schlichter Kegelhelm mit breitem Nasenschutz
        loft([(H(0, 0, .030), .126, .114), (H(0, 0, .060), .125, .113), (H(-.002, 0, .115), .104, .096), (H(-.006, 0, .175), .060, .056), (H(-.010, 0, .225), .010, .010)], IR, HF, 48); loft([(H(0, 0, .026), .132, .120), (H(0, 0, .050), .131, .119)], ST, HF, 48, False); bar(H(.129, 0, .050), H(.137, 0, -.045), .034, ST, .012); pr = [(.127, .058), (.118, .088), (.104, .118), (.083, .148), (.060, .178), (.034, .204), (.008, .230)]; ribbon([H(x, 0, z) for x, z in pr] + [H(-x - .010, 0, z) for x, z in pr[::-1]], [HF @ V((1, 0, .6))] * 7 + [HF @ V((-1, 0, .6))] * 7, .020, .009, ST)
        for a in range(10): b = a * math.tau / 10; ball(H(.133 * math.cos(b), .121 * math.sin(b), .038), .0065, BR)
    elif var == 2 and team == 0:    # Lederkappe mit Eisenreif über der Kettenhaube
        loft([(H(-.006, 0, .040), .124, .110), (H(-.006, 0, .085), .120, .107), (H(-.010, 0, .130), .092, .084), (H(-.012, 0, .158), .040, .038), (H(-.012, 0, .163), .010, .010)], LE, HF, 40); loft([(H(-.006, 0, .036), .129, .115), (H(-.006, 0, .062), .128, .114)], IR, HF, 40, False)
        for q in range(4): b = q * math.pi / 4; ribbon([H(-.008 + .122 * math.cos(c_) * math.cos(b), .109 * math.cos(c_) * math.sin(b), .062 + .098 * math.sin(c_)) for c_ in (k * math.pi / 10 for k in range(11))], [HF @ V((math.cos(c_) * math.cos(b), math.cos(c_) * math.sin(b), math.sin(c_) + .1)) for c_ in (k * math.pi / 10 for k in range(11))], .010, .004, DL)
    elif var == 2:                  # Kettenhaube mit gewickelter Stoffbinde
        for q in range(3): loft([(H(-.008, 0, .030 + .020 * q), .118, .106), (H(-.008, 0, .040 + .020 * q), .130 - .003 * q, .117 - .003 * q), (H(-.008, 0, .052 + .020 * q), .118 - .003 * q, .106 - .003 * q)], C2 if q == 1 else CO, HF @ Matrix.Rotation((-1) ** q * .07, 3, "X"), 40, False)
        bar(H(-.120, .02, .05), H(-.165, .05, -.10), .032, CO, .008); bar(H(-.120, -.01, .05), H(-.155, -.02, -.13), .028, C2, .008)
    elif team == 0:         # Eisenhut: breite, leicht hängende Krempe, Kreuzbänder, Nieten
        loft([(H(.004, 0, .022), .190, .168), (H(.002, 0, .036), .176, .156), (H(0, 0, .062), .124, .112), (H(0, 0, .080), .119, .108), (H(0, 0, .125), .108, .100), (H(0, 0, .165), .074, .070), (H(0, 0, .186), .020, .020)], ST, HF, 48); loft([(H(.004, 0, .016), .194, .172), (H(.004, 0, .026), .194, .172)], IR, HF, 48, False); loft([(H(0, 0, .064), .127, .115), (H(0, 0, .084), .124, .112)], IR, HF, 48, False)
        for a in range(12): b = a * math.tau / 12; ball(H(.128 * math.cos(b), .116 * math.sin(b), .074), .0075, BR)
        for s in (0, math.pi / 2):
            pt = [H(.121 * math.cos(b) * math.cos(s), .110 * math.cos(b) * math.sin(s), .080 + .112 * math.sin(b)) for b in (k * math.pi / 12 for k in range(13))]
            ribbon(pt, [q - H(0, 0, .05) for q in pt], .024, .008, IR)
    else:                 # Spangenhelm: Spitze, Messingspangen, Nasenschutz, Wangenklappen
        loft([(H(0, 0, .034), .124, .112), (H(0, 0, .056), .124, .112), (H(0, 0, .105), .112, .102), (H(-.004, 0, .160), .078, .072), (H(-.010, 0, .205), .036, .034), (H(-.014, 0, .238), .008, .008)], ST, HF, 48); loft([(H(0, 0, .030), .130, .118), (H(0, 0, .060), .130, .118)], BR, HF, 48, False); bar(H(.128, 0, .056), H(.136, 0, -.040), .026, BR, .012); ball(H(-.015, 0, .246), .014, BR)
        for a in range(6):
            b = a * math.tau / 6 + .5; pt = [H(-.012 * t + r * math.cos(b), r * .92 * math.sin(b), z) for t, r, z in ((0, .127, .060), (.3, .115, .105), (.7, .081, .160), (1, .039, .205), (1, .012, .236))]
            ribbon(pt, [H(math.cos(b), math.sin(b), .35) - H(0, 0, 0)] * 5, .022, .009, BR)
        for s in (-1, 1): kbox(H(.044, s * .104, -.022), (.070, .012, .100), IR, HF, .010)
    if RI:
        # -- Schild: gewölbt, Lederrand, Nieten, eigenes Zeichen, Kerben
        o, el, wr = arms[0]; c = el.lerp(wr, .70) + V((.150, -.065, .03)); nv = V((.90, -.44, .02)).lerp(V((.10, -.12, 1.)), sm(P["nz"])).normalized(); 
        if P["nz"] > .5: c = V((c.x, c.y + .05, max(c.z, .06)))
        vz = V((0, 0, 1)) if P["nz"] < .4 else V((.0, 0, 1)).lerp(V((1, .3, 0)), sm((P["nz"] - .3) / .5)); u = vz.cross(nv).normalized(); w = nv.cross(u)
        half = lambda t: .232 * (1 if t < .30 else math.sqrt(max(0, 1 - ((t - .30) / .70) ** 2.2))); N = 44
        def surf(mat, sc, off, test=None, th=.012):
            v, f = [], []
            for j in range(N + 1):
                t = j / N; hw = max(.004, half(t) * sc)
                for k in range(N + 1): q = k / N * 2 - 1; x = q * hw; v.append(c + u * x + w * (.30 - .68 * t) * sc + nv * (off - .075 * (x / .232) ** 2 - .030 * (t - .4) ** 2 + .0035 * noise.noise(V((x * 16, t * 9, 2.)))))
            for j in range(N):
                for k in range(N):
                    x, t = ((k + .5) / N * 2 - 1) * half((j + .5) / N) / .232, (j + .5) / N
                    if not test or test(x, t): a = j * (N + 1) + k; f.append((a, a + 1, a + N + 2, a + N + 1))
            ob = add(mesh("schild", v, f, mat, True)); s = ob.modifiers.new("d", "SOLIDIFY"); s.thickness = th; return ob
        surf(LE if var != 1 else IR, 1.05, -.010, None, .024)
        if var == 2: surf(C2, 1.0, .008); surf(CO, .87, .014)       # Feld mit breitem Rand
        else: surf(C2 if var else CO, 1.0, .010)                     # Variante 1: Farben getauscht
        ZE = CO if var == 1 else C2
        on = lambda x, t, h=.024: c + u * x * .232 + w * (.30 - .68 * t) + nv * (h - .075 * x * x - .030 * (t - .4) ** 2)
        if team == 0:         # drei Wellen
            for z in (.24, .42, .60):
                xs = [q / 40 * 2 - 1 for q in range(41)]; ys = [z + .034 * math.sin(x * 6.4 + z * 9) for x in xs]; pt = [on(x * .97, y) for x, y in zip(xs, ys) if abs(x) < half(y) / .232 * .97]; ribbon(pt, [nv] * len(pt), .044, .006, ZE)
        else:                 # Sonne mit abwechselnd langen und kurzen Strahlen
            P2 = lambda r, a: on(r * math.cos(a), .42 - r * math.sin(a) / 2.93, .029); v, f = [], []
            for q in range(14): a = q * math.tau / 14; l = .80 if q % 2 == 0 else .58; e = len(v); v += [P2(.32, a - .15), P2(l, a), P2(.32, a + .15), P2(.27, a)]; f.append((e, e + 1, e + 2, e + 3))
            v += [P2(.26, q * math.tau / 28) for q in range(28)]; f.append(tuple(range(56, 84))); ob = add(mesh("sonne", v, f, ZE)); q = ob.modifiers.new("d", "SOLIDIFY"); q.thickness = .006; q.offset = 0
        ball(c + nv * .026 + w * .035, .040, ST, (1, 1, 1)); 
        for a in range(16): t = (a % 8 + .4) / 8.6; x = half(t) * .965 * (1 if a < 8 else -1); ball(c + u * x + w * (.30 - .68 * t) + nv * (.028 - .075 * (x / .232) ** 2), .0085, BR)
    if name == "tod":     # nichts sinkt in den Boden: Stoff und Körper liegen auf
        if kind == "reiter":      # Pferd kippt vom Betrachter weg, der Reiter stürzt davor zu Boden
            HM = Matrix.Translation(V((-.20 * off, .10 * math.sin(hz["roll"]), .27 * math.sin(hz["roll"])))) @ Matrix.Rotation(-hz["roll"], 4, "X"); hroot.matrix_local = HM; root.location = (.62 * off, -.62 * off, 0)
        for ob in parts + (hparts if kind == "reiter" else []):
            if ob.type != "MESH": continue
            mw = (HM if kind == "reiter" and ob in hparts else Matrix.Identity(4)) @ ob.matrix_local; mi = mw.inverted()
            for q in ob.data.vertices:
                w_ = mw @ q.co
                if w_.z < .012: w_.z = .012 + .004 * noise.noise(w_ * 9); q.co = mi @ w_
    piv = link(bpy.data.objects.new("dreh", None)); root.parent = piv; [setattr(z, "parent", piv) for z in ([hroot] if kind == "reiter" else [])]; piv.rotation_euler = (0, 0, -.60)
    if name == "tod" and kind != "reiter": root.location = (-.10 * sm(i / (n - 1)), 0, 0)
    k = (1., 1.035, .965)[var] if kind != "reiter" else 1.; root.scale = (k, k, k) if kind != "axt" else (k * 1.05, k * 1.09, k * 1.045)
    camera(*((-2.1, 1.7, -.30, 2.85) if kind != "reiter" else (-2.5, 2.5, -.30, 3.65)), px, 5.0); render(ziel)

nr = 0
for name, n in FOLGE:
    for i in range(n):
        if a0 <= nr <= a1: build(name, i, n, f"{out}/{kind}_{team}_{var}_{nr:02d}.png")
        nr += 1
