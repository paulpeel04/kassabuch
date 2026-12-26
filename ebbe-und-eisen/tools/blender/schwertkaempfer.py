"""Schwertkämpfer: eigener Entwurf mit durchgehenden Gliedmaßen, Rüstungsschichten und Schlüsselposen. Aufruf:
python schwertkaempfer.py <team 0|1> <zielordner> [bilder-von] [bilder-bis] [bildpunkte je Meter]
Blau: Eisenhut und Wellenschild. Rot: Spangenhelm und Sonnenschild."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *
team, out = int(sys.argv[1]), sys.argv[2]
a0 = int(sys.argv[3]) if len(sys.argv) > 3 else 0; a1 = int(sys.argv[4]) if len(sys.argv) > 4 else 99; px = float(sys.argv[5]) if len(sys.argv) > 5 else 105
V = Vector
FOLGE = [("steh", 8), ("lauf", 12), ("hieb", 10), ("treffer", 4), ("tod", 10)]
def lerp(a, b, t): return a + (b - a) * t
def sm(t): t = max(0., min(1., t)); return t * t * (3 - 2 * t)

# ------------------------------------------------------------------ Posen
# pel: Becken x,z · lean: Vorneigung · tw: Drehung der Schultern · fl/fr: Fuß links/rechts (x, Höhe, Kippung)
# hl/hr: Hand links/rechts relativ zum Hals · g: Schwertwinkel (0 = oben, + = nach vorn) · nod: Kopf · nz: Schild flach
W = dict(pel=(.0, .885), lean=.06, tw=-.18, fl=(.23, 0, 0), fr=(-.21, 0, 0), hl=(.36, .07, -.27), hr=(.30, -.25, -.30), g=.42, nod=.02, nz=0., sw=0.)
def mixp(a, b, t):
    return {k: tuple(lerp(x, y, t) for x, y in zip(a[k], b[k])) if isinstance(a[k], tuple) else lerp(a[k], b[k], t) for k in a}
def keyed(keys, i):
    for (i0, p0), (i1, p1) in zip(keys, keys[1:]):
        if i <= i1: return mixp(p0, p1, sm((i - i0) / (i1 - i0)))
    return keys[-1][1]
def K(base, **k): return {**base, **k}

def pose(name, i, n):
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
        return [mixp(W, h, .6), h, mixp(W, h, .75), mixp(W, h, .3)][i]
    h = K(W, pel=(-.10, .86), lean=-.30, tw=-.55, fr=(-.33, 0, 0), fl=(.18, .02, .2), hl=(.24, .30, -.12), hr=(.10, -.42, -.10), g=.9, nod=.38)
    s1 = K(h, pel=(-.05, .74), lean=-.10, tw=-.35, fr=(-.38, .05, -.6), fl=(.10, 0, 0), hl=(.16, .30, -.36), hr=(.16, -.34, -.38), g=1.5, nod=-.25, sw=.15)
    kn = K(h, pel=(-.06, .50), lean=.16, tw=-.10, fr=(-.42, .05, -1.35), fl=(-.36, .05, -1.35), hl=(.12, .28, -.46), hr=(.16, -.28, -.44), g=1.75, nod=-.55, sw=.7)
    f1 = K(kn, pel=(.0, .42), lean=.72, tw=.0, hl=(.22, .30, -.38), hr=(.30, -.28, -.36), g=1.6, nod=-.40, nz=.35, sw=1.)
    f2 = K(f1, pel=(.10, .24), lean=1.38, tw=.12, fr=(-.62, .02, -1.5), fl=(-.58, .02, -1.5), hl=(.20, .40, -.02), hr=(.10, -.42, .18), nod=.05, nz=.9)
    f3 = K(f2, pel=(.12, .185), lean=1.50, fr=(-.72, .0, -1.55), fl=(-.68, .0, -1.55), hl=(.12, .42, .02), hr=(.06, -.44, .22), nod=.12, nz=1.)
    return keyed([(0, h), (2, s1), (4, kn), (6, f1), (8, f2), (9, f3)], i)

# ------------------------------------------------------------------ Aufbau
def build(name, i, n, ziel):
    P = pose(name, i, n); reset(44); bpy.context.scene.cycles.adaptive_threshold = .02; lights(4.3, sky=1.0)
    d = bpy.data.lights.new("rand", "SUN"); d.energy = 2.0; d.angle = .15; d.color = (.62, .74, .95); o = link(bpy.data.objects.new("rand", d)); o.rotation_euler = V((.55, -.75, -.45)).to_track_quat("-Z", "Y").to_euler()
    # -- Werkstoffe
    TC = (.026, .064, .185) if team == 0 else (.235, .020, .014); T2 = (.40, .385, .34) if team == 0 else (.42, .27, .07)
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
    LE = plain("leder", (.135, .068, .032), .50, 0, .5, 16); DL = plain("stiefel", (.062, .036, .021), .55, 0, .5, 16); SK = plain("haut", (.42, .225, .145), .55, 0, .12, 10); HR = plain("bart", (.085, .045, .022) if team == 0 else (.16, .065, .022), .85, 0, 1., 55)
    ST, IR, BR = metal("stahl", (.44, .45, .47), .27), metal("eisen", (.22, .22, .23), .42), metal("messing", (.46, .29, .085), .32); BL = metal("klinge", (.62, .64, .67), .17, .15)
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
    # -- Gerüst: vorn = +x, linke Körperseite = +y
    lean, tw = P["lean"], P["tw"]; up = V((math.sin(lean), 0, math.cos(lean))); fw = V((up.z, 0, -up.x)); pel = V((P["pel"][0], 0, P["pel"][1])); Y = V((0, 1, 0))
    FL = Matrix((fw, Y, up)).transposed(); FT = lambda q: FL @ Matrix.Rotation(tw * q, 3, "Z"); at = lambda q, x=0., y=0., f=0.: pel + up * q + FT(f) @ V((x, y, 0)); neck = at(.585)
    def ik(a, b, l1, l2, pole):
        d = b - a; L = min(d.length, (l1 + l2) * .995); u = d.normalized(); b = a + u * L; c = (l1 * l1 - l2 * l2 + L * L) / (2 * L); h = math.sqrt(max(0, l1 * l1 - c * c)); s = (pole - u * pole.dot(u)).normalized(); return a + u * c + s * h, b
    # -- Beine: Fuß steht, Knie folgt
    legs = []
    for s, ft in ((1, P["fl"]), (-1, P["fr"])):
        h = pel + V((0, s * .095, -.03)); fx, fz, pi = ft; ank = V((fx - .09 * math.sin(max(0, -pi)) * .6, s * (.115 if name != "tod" else .13), .092 + fz + .13 * max(0, math.sin(-pi)))); knee, ank = ik(h, ank, .435, .435, V((1, s * .16, .12 if lean < .9 else -.6))); legs.append((h, knee, ank))
        pts = path(h, knee, ank, .10); sleeve(pts, [(0, .100), (.18, .100), (.42, .076), (.52, .072), (.66, .074), (.86, .050), (1, .046)], HO, 24, .05, s * 3.)
        up_, lo_ = (knee - h).normalized(), (ank - knee).normalized(); fr_ = V((0, 1, 0)).cross((up_ + lo_).normalized()).normalized(); fr_ = fr_ if fr_.dot(fw) > -.2 else -fr_
        shin = V((0, 1, 0)).cross(lo_).normalized(); shin = shin if shin.x * up.z + shin.z * -up.x > -.4 else -shin; SF = Matrix((shin, lo_.cross(shin), lo_)).transposed()
        # Beinschiene mit Grat, Riemen und Kniebuckel mit Seitenflügel
        gv = []; N = 14
        for a in range(9):
            t = a / 8; c = knee.lerp(ank, .12 + .74 * t); r = lerp(.074, .053, t) * (1 + .12 * math.sin(t * math.pi))
            for b in range(N + 1): q = (b / N - .5) * 2.7; gv.append(c + SF @ V((math.cos(q) * r * (1.10 + .10 * math.exp(-(q / .22) ** 2)), math.sin(q) * r * 1.04, 0)))
        gf = [(a * (N + 1) + b, a * (N + 1) + b + 1, (a + 1) * (N + 1) + b + 1, (a + 1) * (N + 1) + b) for a in range(8) for b in range(N)]; g = add(mesh("schiene", gv, gf, ST, True)); q = g.modifiers.new("d", "SOLIDIFY"); q.thickness = .007; q.offset = 1; sub(g)
        for t in (.30, .72): c = knee.lerp(ank, t); r = lerp(.082, .058, t); loft([(c - lo_ * .010, r, r), (c + lo_ * .010, r, r)], LE, SF, 24, False)
        KF = Matrix((fr_, (up_ + lo_).normalized().cross(fr_), (up_ + lo_).normalized())).transposed(); ball(knee + fr_ * .022, .068, ST, (.82, .98, 1.12), KF); loft([(knee - (up_ + lo_).normalized() * .055 + fr_ * .01, .084, .082), (knee - (up_ + lo_).normalized() * .040 + fr_ * .012, .088, .084)], IR, KF, 24, False); ball(knee + fr_ * .01 - V((0, .068, 0)), .034, ST, (1.1, .4, 1.1), KF)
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
            lo_, hi = min(xs), max(xs); rx = max(.176 + .085 * t, (hi - lo_) / 2 + .156 * min(1., .55 + t)) + grow; ry = .212 + .062 * min(1., t * 1.6) + grow; c = c + out_ * (hi + lo_) / 2; ring = []
            for j in range(n):
                b = j * math.tau / n; w = 1 + amp * t ** .8 * (math.sin(b * folds + 1.3) + .6 * math.sin(b * (folds * 2 - 3) + t * 1.5) + .8 * noise.noise(V((math.cos(b) * 2.4, math.sin(b) * 2.4, t * 1.5 + team))))
                rag = ragged * t ** 3 * (noise.noise(V((math.cos(b) * 5, math.sin(b) * 5, 4. + team))) * .06 + noise.noise(V((math.cos(b) * 17, math.sin(b) * 17, 1.))) * .022)
                ring.append(c + out_ * (rx * w * math.cos(b)) + Y * (ry * w * math.sin(b)) + down * rag)
            R.append(ring)
        o = rings(R, mat, n, False); return o
    skirt(.405, -.012, 13, .022, MAIL, .3); skirt(.355, .010, 10, .095, CO, 1.); 
    body = [(-.02, .172, .198, 0), (.06, .160, .186, .1), (.15, .158, .184, .25), (.27, .178, .206, .5), (.38, .182, .224, .8), (.455, .160, .232, 1), (.515, .115, .175, 1), (.56, .076, .088, 1), (.60, .064, .070, 1)]
    def torso(g, mat, i0, i1, wr, n=60):
        R = []
        for q, rx, ry, f in body[i0:i1]:
            F = FT(f); R.append([at(q) + F @ V(((rx + g) * math.cos(a) * (1.05 if math.cos(a) > 0 else .96) * (1 + wr * noise.noise(V((math.cos(a) * 2, math.sin(a) * 2, q * 9)))), (ry + g) * math.sin(a) * (1 + wr * noise.noise(V((math.cos(a) * 3, math.sin(a) * 3, q * 7 + 5)))), 0)) for a in (j * math.tau / n for j in range(n))])
        return rings(R, mat, n, True)
    torso(.0, MAIL, 0, 9, .02); torso(.013, CO, 0, 6, .09)
    # Gürtel mit Schnalle, herabhängendem Ende, Tasche und Schwertscheide
    F0 = FT(.05); belt = lambda q, g: (at(q), .186 + g, .212 + g); loft([belt(-.022, .004), belt(.026, .0)], LE, F0, 48, False); kbox(at(.002) + F0 @ V((.155, -.128, 0)), (.045, .012, .058), BR, F0 @ Matrix.Rotation(-.85, 3, "Z")); bar(at(-.01) + F0 @ V((.14, -.16, 0)), at(-.01) + F0 @ V((.14, -.17, 0)) + down * .17, .020, LE, .008)
    kbox(at(-.075) + F0 @ V((-.03, -.232, 0)), (.105, .050, .100), LE, F0, .018); kbox(at(-.052) + F0 @ V((-.03, -.256, 0)), (.110, .012, .055), DL, F0, .008); ball(at(-.082) + F0 @ V((-.03, -.264, 0)), .010, BR)
    sc = at(-.03) + V((.02, .235, 0)); sd = (down + V((-.55 if name != "tod" else -.55 - .35 * i, .05, 0))).normalized() if lean < .9 else (-up + V((0, .1, 0))).normalized(); bar(sc, sc + sd * .70, .048, DL, .022); bar(sc + sd * .64, sc + sd * .72, .054, BR, .028); bar(sc, sc + sd * .05, .054, BR, .028)
    # Schrägriemen mit Nieten
    sp, sn = [], []
    for q in range(33):
        t = q / 32; a = lerp(1.25, -1.35, t); rx, ry = lerp(.150, .186, math.sin(t * math.pi) ** .7), lerp(.205, .216, t); F = FT(lerp(1., .1, t)); sp.append(at(lerp(.515, .03, t)) + F @ V((rx * math.cos(a) * 1.09, ry * math.sin(a) * 1.05, 0))); sn.append(F @ V((math.cos(a), math.sin(a), .1)))
        if q % 5 == 2: ball(sp[-1] + sn[-1] * .013, .008, BR)
    ribbon(sp, sn, .042, .011, LE)
    # -- Arme
    sho = [neck + FT(1.) @ V((0, s * .205, -.062)) for s in (1, -1)]; hand = []; arms = []
    for s, o, tg in ((1, sho[0], P["hl"]), (-1, sho[1], P["hr"])):
        tg = neck + FL @ V(tg); tg.z = max(tg.z, .05); pole = FL @ (V((-.45, s * .55, -.8)) if s < 0 else V((-.2, .5, -.9))); el, wr = ik(o, tg, .290, .262, pole); arms.append((o, el, wr)); pts = path(o, el, wr, .08)
        sleeve(pts, [(0, .098), (.12, .098), (.36, .074), (.50, .070), (.62, .064), (.85, .044), (1, .036)], GA, 22, .07, s * 5.); sleeve(pts, [(0, .108), (.12, .108), (.36, .088), (.46, .092)], MAIL, 26, .05, s * 2., 0, .45)
        fd = (wr - el).normalized(); sd_ = fd.cross(V((0, 0, 1)) if abs(fd.z) < .9 else fw).normalized(); AF = Matrix((sd_, fd.cross(sd_), fd)).transposed()
        for a in range(10): b = a * math.tau / 10; c = lambda t, r: el.lerp(wr, t) + AF @ V((math.cos(b) * r, math.sin(b) * r, 0)); bar(c(.34, .062), c(.93, .044), .020, ST if a % 2 else IR, .008)
        for t, r in ((.42, .066), (.82, .053)): c = el.lerp(wr, t); loft([(c - fd * .012, r, r), (c + fd * .012, r, r)], LE, AF, 22, False)
        ud = (el - o).normalized(); eb = ((el - o).normalized() - fd).normalized(); EF = eb.to_track_quat("Z", "Y").to_matrix(); ball(el + eb * .018, .055, IR, (1.0, 1.0, .62), EF); ball(el + eb * .040, .022, ST, (1, 1, .9), EF)
        # Schulter: drei überlappende Platten
        ax = (FT(1.) @ V((0, s * .75, .75))).normalized(); OF = ax.to_track_quat("Z", "Y").to_matrix(); ball(o + V((0, 0, .004)) - ax * .022, .110, ST, (1.10, 1.02, .66), OF); loft([(o + ax * .000, .116, .110), (o + ax * .012, .114, .108)], IR, OF, 32, False)
        for q in (1, 2): dq = ax.lerp(ud, .34 * q + .12).normalized(); c = o + ud * (.030 * q) + dq * .012; QF = ud.to_track_quat("Z", "Y").to_matrix(); loft([(c + ud * .010, .106 - .004 * q, .106 - .004 * q), (c + ud * .044, .112 - .005 * q, .112 - .005 * q)], IR if q == 1 else ST, QF, 28, False)
        ball(o + ax * .052, .011, BR); hand.append((wr + fd * .055, fd))
    # -- Schwert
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
    # -- Hände mit Fingern um Griff oder Schildriemen
    for q, (h, fd) in enumerate(hand):
        gx = sx if q and s0 < .1 else V((0, .25, 1)).normalized() if not q else (fd.cross(Y) + V((0, 0, .01))).normalized(); a = (fd - gx * fd.dot(gx)).normalized(); b = gx.cross(a); ball(h - a * .022, .040, LE, (.9, .72, 1.05), Matrix((a, b, gx)).transposed())
        loft([(h - fd * .075, .046, .046), (h - fd * .035, .040, .038)], LE, fd.to_track_quat("Z", "Y").to_matrix(), 20, False)
        for e in range(4):
            c = h + gx * (.030 - .020 * e); p = [c + a * -.004 + b * -.034, c + a * .024 + b * -.024, c + a * .030 + b * .004, c + a * .010 + b * .022]
            if s0 > .3 or (name == "tod" and i > 7): p = [c + a * (.01 + .022 * k) - b * .012 * (1 + .2 * k) for k in range(4)]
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
    for q in range(90):   # Bart aus einzelnen Strähnen
        a = rr.uniform(-1.15, 1.15); z = rr.uniform(-.105, -.040) if abs(a) > .25 else rr.uniform(-.108, -.066); p = H(.094 * math.cos(a) * (1 - .1 * abs(a)), .078 * math.sin(a), z); bar(p, p + HF @ V((.010 * math.cos(a) + rr.uniform(-.004, .008), rr.uniform(-.008, .008), -rr.uniform(.022, .046))), .0085, HR)
    for s in (-1, 1): bar(H(.104, s * .004, -.046), H(.092, s * .036, -.062), .013, HR)
    N = 40; R_ = []       # Kettenhaube mit Gesichtsöffnung
    for z, rx, ry, op in ((-.245, .178, .205, 0), (-.20, .150, .176, 0), (-.155, .112, .118, .0), (-.118, .104, .098, .20), (-.07, .108, .097, .75), (-.02, .110, .098, .85), (.04, .112, .100, .8), (.09, .108, .098, .3), (.13, .078, .074, 0)):
        ring = []
        for j in range(N): a = j * math.tau / N; c = max(0, math.cos(a)) ** 3; ring.append(H(-.012 + rx * math.cos(a) - op * c * .075, ry * math.sin(a), z) if z > -.15 else neck + FT(.7) @ V((-.004 + rx * math.cos(a), ry * math.sin(a), z + .150)))
        R_.append(ring)
    rings(R_, MAIL, N)
    if team == 0:         # Eisenhut: breite, leicht hängende Krempe, Kreuzbänder, Nieten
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
    surf(LE, 1.05, -.010, None, .024); surf(CO, 1.0, .010)
    on = lambda x, t, h=.024: c + u * x * .232 + w * (.30 - .68 * t) + nv * (h - .075 * x * x - .030 * (t - .4) ** 2)
    if team == 0:         # drei Wellen
        for z in (.24, .42, .60):
            xs = [q / 40 * 2 - 1 for q in range(41)]; ys = [z + .034 * math.sin(x * 6.4 + z * 9) for x in xs]; pt = [on(x * .97, y) for x, y in zip(xs, ys) if abs(x) < half(y) / .232 * .97]; ribbon(pt, [nv] * len(pt), .044, .006, C2)
    else:                 # Sonne mit abwechselnd langen und kurzen Strahlen
        P2 = lambda r, a: on(r * math.cos(a), .42 - r * math.sin(a) / 2.93, .029); v, f = [], []
        for q in range(14): a = q * math.tau / 14; l = .80 if q % 2 == 0 else .58; e = len(v); v += [P2(.32, a - .15), P2(l, a), P2(.32, a + .15), P2(.27, a)]; f.append((e, e + 1, e + 2, e + 3))
        v += [P2(.26, q * math.tau / 28) for q in range(28)]; f.append(tuple(range(56, 84))); ob = add(mesh("sonne", v, f, C2)); q = ob.modifiers.new("d", "SOLIDIFY"); q.thickness = .006; q.offset = 0
    ball(c + nv * .026 + w * .035, .040, ST, (1, 1, 1)); 
    for a in range(16): t = (a % 8 + .4) / 8.6; x = half(t) * .965 * (1 if a < 8 else -1); ball(c + u * x + w * (.30 - .68 * t) + nv * (.028 - .075 * (x / .232) ** 2), .0085, BR)
    if name == "tod":     # nichts sinkt in den Boden: Stoff und Körper liegen auf
        for ob in parts:
            if ob.type != "MESH": continue
            mw, mi = ob.matrix_local.copy(), ob.matrix_local.inverted()
            for q in ob.data.vertices:
                w_ = mw @ q.co
                if w_.z < .012: w_.z = .012 + .004 * noise.noise(w_ * 9); q.co = mi @ w_
    piv = link(bpy.data.objects.new("dreh", None)); root.parent = piv; piv.rotation_euler = (0, 0, -.60)
    if name == "tod": root.location = (-.10 * sm(i / 9), 0, 0)
    camera(-1.95, 1.45, -.18, 2.42, px, 5.0); render(ziel)

nr = 0
for name, n in FOLGE:
    for i in range(n):
        if a0 <= nr <= a1: build(name, i, n, f"{out}/schwert_{team}_{nr:02d}.png")
        nr += 1
