"""Einheiten als Einzelbilder mit eigenem Gelenkaufbau. Aufruf:
python figuren.py <schwert|bogen> <team 0|1> <zielordner> [bilder-von] [bilder-bis] [bildpunkte je Meter]"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *
kind, team, out = sys.argv[1], int(sys.argv[2]), sys.argv[3]
a0 = int(sys.argv[4]) if len(sys.argv) > 4 else 0; a1 = int(sys.argv[5]) if len(sys.argv) > 5 else 99; px = float(sys.argv[6]) if len(sys.argv) > 6 else 105
FR = {"schwert": ["steh"] + [f"lauf{i}" for i in range(8)] + [f"hieb{i}" for i in range(6)] + ["block", "treffer"] + [f"tod{i}" for i in range(6)],
      "bogen": ["steh"] + [f"lauf{i}" for i in range(8)] + [f"schuss{i}" for i in range(6)] + ["block", "treffer"] + [f"tod{i}" for i in range(6)]}[kind]
V = Vector
def lerp(a, b, t): return a + (b - a) * t

def build(fr):
    reset(40); bpy.context.scene.cycles.adaptive_threshold = .02; lights(4.0, sky=.85)
    TC = (0.030, 0.062, 0.165) if team == 0 else (0.215, 0.022, 0.017); T2 = (0.36, 0.34, 0.29) if team == 0 else (0.34, 0.235, 0.075)
    m = M("kette"); o = m.coord(); vo = m.new("ShaderNodeTexVoronoi"); vo.inputs["Scale"].default_value = 95; m.l.new(o, vo.inputs["Vector"])
    MAIL = m.done(m.mix((0.03, 0.03, 0.034), (0.20, 0.205, 0.215), m.ramp(vo.outputs["Distance"], [(.1, 1.), (.55, 0.)])), .42, m.bump(vo.outputs["Distance"], .9, .012), .75)
    def cloth(n, c): 
        m = M(n); o = m.coord(); a = m.noise(5, 6, .7, o); w = m.noise(60, 3, .6, o)
        x = m.mix(tuple(v * .42 for v in c), c, m.ramp(a, [(.28, 0.), (.66, 1.)])); x = m.mix(tuple(v * .16 for v in c), x, m.ramp(m.ao(.12), [(.05, 0.), (.75, 1.)])); z = m.new("ShaderNodeSeparateXYZ"); m.l.new(m.new("ShaderNodeNewGeometry").outputs["Position"], z.inputs[0]); fl = m.noise(3.4, 8, .75, o)
        x = m.mix(x, (0.075, 0.055, 0.035), m.math("MULTIPLY", m.ramp(m.math("ADD", z.outputs[2], m.math("MULTIPLY", fl, .5)), [(.55, .85), (1.0, 0.)]), .9)); x = m.mix(x, m.mix(x, (.42, .38, .33), 1., "MULTIPLY"), m.ramp(fl, [(.46, 0.), (.66, 1.)]))
        return m.done(x, .92, m.bump(a, .7, .05, m.bump(w, .35, .006)))
    CO, C2 = cloth("rock", TC), cloth("rock2", T2); GA = cloth("wams", (0.185, 0.145, 0.092)); LE = plain("leder", (0.115, 0.06, 0.03), .55, 0, .5, 14); DL = plain("stiefel", (0.05, 0.03, 0.02), .6, 0, .5, 14)
    SK = plain("haut", (0.36, 0.195, 0.125), .6, 0, .15, 9); STL = plain("stahl", (0.30, 0.305, 0.32), .36, 1., .25, 18); IRN = plain("eisen", (0.16, 0.16, 0.17), .45, 1., .4, 18); BR = plain("messing", (0.36, 0.23, 0.07), .4, 1., .3, 18); WD = plain("holz", (0.22, 0.13, 0.065), .6, 0, .5, 20); BL = plain("klinge", (0.48, 0.50, 0.53), .22, 1., .12, 24); WH = plain("feder", (0.42, 0.40, 0.35), .8); HR = plain("haar", (0.10, 0.055, 0.03), .8, 0, .7, 40)
    root = link(bpy.data.objects.new("root", None)); parts = []
    def add(ob): ob.parent = root; parts.append(ob); return ob
    def loft(secs, mat, n=36, cap=True, fold=0, fa=0.0, frame=None):
        """secs: (Mittelpunkt, rx, ry). Ringe quer zur Achse z des frame."""
        v, f = [], []; F = frame or Matrix.Identity(3)
        for k, (c, rx, ry) in enumerate(secs):
            for i in range(n):
                a = i * math.tau / n; w = 1 + (fa * k / max(1, len(secs) - 1)) * math.sin(a * fold + k * .3) if fold else 1
                v.append(V(c) + F @ V((rx * w * math.cos(a), ry * w * math.sin(a), 0)))
        for k in range(len(secs) - 1):
            for i in range(n): f.append((k * n + i, k * n + (i + 1) % n, (k + 1) * n + (i + 1) % n, (k + 1) * n + i))
        if cap: f.append(tuple(range(n))[::-1]); f.append(tuple((len(secs) - 1) * n + i for i in range(n)))
        ob = add(mesh("t", v, f, mat, True)); s = ob.modifiers.new("s", "SUBSURF"); s.levels = s.render_levels = 1; return ob
    def limb(a, b, r1, r2, mat, mid=1.12):
        a, b = V(a), V(b); d = b - a; F = d.to_track_quat("Z", "Y").to_matrix(); secs = []
        for t, r in ((-.0, .55), (.04, .9), (.3, mid), (.6, 1.02), (.94, .92), (1., .6)): R = lerp(r1, r2, max(0, min(1, t))) * r; secs.append((a + d * t, R, R))
        return loft(secs, mat, 20, True, frame=F)
    def ball(c, r, mat, s=(1, 1, 1)):
        bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=24, v_segments=14, radius=r); me = bpy.data.meshes.new("b"); bm.to_mesh(me); bm.free(); me.materials.append(mat); me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
        ob = add(link(bpy.data.objects.new("b", me))); ob.location = c; ob.scale = s; return ob
    def kbox(c, size, mat, rot=None, bev=.006): k = Kit("k", mat, bev); k.box(c, size, rot); return add(k.build())
    def bar(a, b, w, mat, h=None): k = Kit("k", mat, .004); k.beam(a, b, w, h); return add(k.build())
    # ---- Pose
    num = int(fr[-1]) if fr[-1].isdigit() else 0; P = dict(hip=(.06, -.10), knee=(.10, .12), lean=.03, z=0., arm=(.35, .55), elb=(1.0, 1.1), out=(.16, .14), wr=.0, fall=0., draw=0., twist=0.)
    if fr.startswith("lauf"):
        ph = num * math.tau / 8; s = math.sin(ph); P["hip"] = (.52 * s + .06, -.52 * s + .06); P["knee"] = (.14 + .78 * max(0, math.cos(ph)) , .14 + .78 * max(0, -math.cos(ph))); P["z"] = .025 * abs(math.cos(ph)) - .03; P["lean"] = .11; P["arm"] = (.35 - .16 * s, .5 + .34 * s); P["elb"] = (1.05, 1.15 if kind == "schwert" else .8); P["twist"] = .12 * s
    if fr.startswith("hieb"):
        k = [(-.5, 2.0, -.05), (-2.5, 1.7, -.14), (-2.9, 1.2, -.10), (1.65, .35, .24), (1.0, .25, .34), (.65, .8, .16)][num]; P["arm"] = (.75, k[0] if k[0] > -2 else k[0] + math.tau); P["elb"] = (1.3, k[1]); P["lean"] = k[2]; P["hip"] = (.48 if num > 1 else .2, -.38); P["knee"] = (.42 if num > 1 else .15, .16); P["z"] = -.05 if num > 1 else -.02; P["twist"] = [-.2, -.4, -.35, .3, .35, .1][num]; P["wr"] = [.4, .2, .0, .15, .25, .0][num]
    if fr.startswith("schuss"):
        P["draw"] = [.0, .35, .8, 1., 0., 0.][num]; P["hip"] = (.34, -.30); P["knee"] = (.14, .12); P["lean"] = [.03, .0, -.04, -.06, -.02, .02][num]; P["twist"] = -.75
    if fr == "block": P.update(arm=(1.35, -.3), elb=(1.0, 1.2), lean=-.05, hip=(.42, -.30), knee=(.55, .30), z=-.08)
    if fr == "treffer": P.update(arm=(.1, -.5), elb=(.9, .8), lean=-.30, hip=(.30, -.05), knee=(.10, .35), z=-.03)
    if fr.startswith("tod"):
        q = (num + 1) / 6; P.update(fall=1.5 * q ** 1.7, lean=-.18 * q, knee=(.9 * math.sin(q * 2.6) + .1, 1.1 * math.sin(q * 2.8) + .1), hip=(.55 * q, .2 * q), arm=(.5 + 1.6 * q, .3 + 2.0 * q), elb=(.9 - .6 * q, .9 - .5 * q), out=(.3, .4), z=-.04 * q)
    # ---- Gerüst. Vorn = +x, linke Körperseite = +y
    leg = .44; hipz = .90 + P["z"]; pel = V((0, 0, hipz)); up = V((math.sin(P["lean"]), 0, math.cos(P["lean"]))); chest = pel + up * .42; neck = pel + up * .60; head = neck + V((.025 + .2 * math.sin(P["lean"]) * .3, 0, .155))
    tw = P["twist"]; sh = lambda s: neck + V((-math.sin(tw) * s * .245, math.cos(tw) * s * .245, -.07))
    D = lambda p, y=0.: V((math.sin(p), y, -math.cos(p))).normalized()
    feet = []
    for i, s in enumerate((1, -1)):
        h = pel + V((0, s * .10, -.03)); k = h + D(P["hip"][i], s * .06) * leg; f = k + D(P["hip"][i] - P["knee"][i], 0) * leg; feet.append((h, k, f))
    low = min(f.z for _, _, f in feet) - .055 if not P["fall"] else 0
    for h, k, f in feet:
        lm = MAIL if kind == "schwert" else GA
        limb(h, k, .118, .082, lm); limb(k, f + V((0, 0, -.0)), .080, .054, lm if kind == "schwert" else LE, 1.18)
        if kind == "schwert": ball(k + V((.03, 0, 0)), .078, STL, (.75, .95, 1.1))
        a = k - f; tilt = max(-.5, min(.7, math.atan2(a.x, a.z) * .55)); ob = loft([(V((-.004, 0, .15)), .070, .066), (V((0, 0, .06)), .060, .055), (V((.012, 0, .0)), .076, .058), (V((.055, 0, -.030)), .118, .058), (V((.058, 0, -.055)), .122, .056)], DL, 20); ob.location = f; ob.rotation_euler = (0, tilt, 0)
    F = Matrix((V((up.z, 0, -up.x)), V((0, 1, 0)), up)).transposed() @ Matrix.Rotation(tw * .6, 3, "Z"); at = lambda q: pel + up * q
    if kind == "schwert":
        loft([(at(-.30), .20, .215), (at(-.16), .178, .20), (at(.0), .148, .182), (at(.14), .134, .168), (at(.32), .175, .205), (at(.46), .168, .225), (at(.55), .10, .15), (at(.60), .062, .068)], MAIL, 40, True, 9, .05, F)
        loft([(at(.545), .11, .155), (at(.48), .176, .215), (at(.34), .19, .215), (at(.13), .16, .192), (at(.0), .17, .20), (at(-.10), .20, .226), (at(-.20), .222, .240), (at(-.32), .245, .256)], CO, 60, False, 11, .10, F)
    else:
        loft([(at(-.34), .205, .215), (at(-.18), .188, .205), (at(.0), .138, .168), (at(.14), .126, .156), (at(.32), .165, .205), (at(.46), .158, .22), (at(.55), .092, .13), (at(.60), .058, .06)], GA, 40, True, 16, .035, F)
        loft([(at(.535), .11, .165), (at(.46), .17, .228), (at(.32), .178, .214), (at(.12), .152, .182), (at(-.02), .165, .195), (at(-.15), .198, .222)], CO, 44, False, 6, .05, F)
    loft([(at(-.018), .182, .212), (at(.036), .174, .204)], LE, 40, False, frame=F); kbox(at(.01) + F @ V((.182, -.02, 0)), (.02, .055, .06), BR, F); kbox(at(-.07) + F @ V((.02, -.225, 0)), (.10, .055, .11), LE, F, .015)
    # ---- Arme: 0 = links (Schild/Bogen), 1 = rechts (Schwert/Sehne)
    hands = []; am = MAIL if kind == "schwert" else GA
    for i, s in enumerate((1, -1)):
        o = sh(s)
        if kind == "bogen" and (fr.startswith("schuss")):
            tgt = o + V((.56, -.06, .05)) if i == 0 else neck + V((.40 - .38 * P["draw"], -.12, .02)) if num < 4 else neck + V((-.10, -.24, .02)) if num == 4 else o + V((.15, -.05, -.38))
            d = tgt - o; L = min(d.length, .545); d.normalize(); h = math.sqrt(max(.0004, .275 ** 2 - (L / 2) ** 2)); side = V((0, -.25 if i else .2, -1 if i == 0 else .15)).normalized(); side = (side - d * side.dot(d)).normalized(); e = o + d * L / 2 + side * h; w = o + d * L
        else: e = o + D(P["arm"][i] if False else P["arm"][i], s * P["out"][i] * (1 if i else 1.2)) * .28; w = e + D(P["arm"][i] + P["elb"][i], -s * .10 if i == 0 else 0.) * .265
        limb(o, e, .092, .066, am); limb(e, w, .067, .044, am if kind == "schwert" else LE); ball(o + V((0, s * .01, .01)), .112, STL if kind == "schwert" else CO, (1, 1, .82))
        if kind == "schwert": ball(e, .072, STL, (.9, .9, 1.05))
        dd = (w - e).normalized(); ball(w + dd * .05, .047, LE if kind == "schwert" else SK, (1, .8, 1.1)); hands.append((w + dd * .05, dd, e))
        if kind == "schwert" and i == 0: bpy.data.objects.remove(parts.pop())
    # ---- Kopf
    face = head + V((.018, 0, 0)); ball(face, .094, SK, (1., .86, 1.14)); ball(face + V((.096, 0, -.012)), .021, SK, (1.1, .75, 1.3))
    for s in (-1, 1): ball(face + V((.083, s * .034, .020)), .0125, DL, (.6, 1.1, .7)); kbox(face + V((.086, s * .034, .041)), (.016, .036, .010), HR)
    if kind == "schwert":
        loft([(head + V((-.015, 0, -.20)), .165, .185), (head + V((-.018, 0, -.12)), .108, .112), (head + V((-.022, 0, -.03)), .104, .105), (head + V((-.025, 0, .06)), .108, .108), (head + V((-.02, 0, .12)), .07, .07)], MAIL, 32, True)
        if team == 0:   # Eisenhut mit breiter Krempe
            loft([(head + V((0, 0, .035)), .188, .172), (head + V((0, 0, .056)), .118, .112), (head + V((0, 0, .115)), .108, .102), (head + V((0, 0, .165)), .068, .064), (head + V((0, 0, .182)), .012, .012)], STL, 40, True)
            for i in range(10): a = i * math.tau / 10; ball(head + V((.118 * math.cos(a), .112 * math.sin(a), .066)), .0085, BR)
        else:           # Spitzer Nasalhelm
            loft([(head + V((0, 0, .04)), .122, .112), (head + V((0, 0, .055)), .122, .112), (head + V((0, 0, .10)), .112, .103), (head + V((0, 0, .165)), .070, .064), (head + V((0, 0, .235)), .008, .008)], STL, 40, True); loft([(head + V((0, 0, .036)), .127, .117), (head + V((0, 0, .064)), .127, .117)], BR, 40, False); kbox(head + V((.128, 0, -.002)), (.012, .024, .10), STL)
    else:               # Gugel mit Kragen; Rot zusätzlich mit Lederkappe
        loft([(head + V((-.01, 0, -.235)), .20, .215), (head + V((-.015, 0, -.15)), .125, .13), (head + V((-.034, 0, -.03)), .112, .112), (head + V((-.030, 0, .07)), .118, .112), (head + V((-.045, 0, .135)), .072, .07), (head + V((-.10, 0, .15)), .02, .02)], GA if team == 0 else CO, 36, True, 7, .03)
        loft([(head + V((.03, 0, -.135)), .062, .06), (head + V((.050, 0, -.095)), .055, .05)], HR, 16, True)
        if team: loft([(head + V((0, 0, .055)), .126, .118), (head + V((0, 0, .11)), .115, .108), (head + V((0, 0, .155)), .05, .05)], LE, 32, True); loft([(head + V((0, 0, .05)), .130, .122), (head + V((0, 0, .072)), .130, .122)], IRN, 32, False)
    # ---- Ausrüstung
    if kind == "schwert":
        h, dd, e = hands[1]; ax = (Matrix.Rotation(-(1.35 + P["wr"]), 3, "Y") @ dd).normalized()
        g = {"hieb0": .1, "hieb1": -1.0, "hieb2": -.7, "hieb3": 1.35, "hieb4": 1.95, "hieb5": 1.1, "block": -.5, "treffer": .9}.get(fr, .5); ax = V((math.sin(g), -.10, math.cos(g))).normalized()
        if fr.startswith("tod"): ax = V((-.3, -.1, .9)).normalized()
        if fr == "steh" or fr.startswith("lauf"): ax = V((.52, -.08, .85)).normalized()
        yy = V((0, 1, 0)); xx = yy.cross(ax).normalized(); yy = ax.cross(xx); R = Matrix((xx, yy, ax)).transposed(); L = .86
        v = []; 
        for t, w in ((.07, .031), (.55, .026), (.80, .018)): v += [h + R @ V((-w, 0, t)), h + R @ V((0, -.008, t)), h + R @ V((w, 0, t)), h + R @ V((0, .008, t))]
        v.append(h + ax * (L + .05)); f = [(k * 4 + i, k * 4 + (i + 1) % 4, k * 4 + 4 + (i + 1) % 4, k * 4 + 4 + i) for k in range(2) for i in range(4)] + [(8 + i, 8 + (i + 1) % 4, 12) for i in range(4)]; add(mesh("klinge", v, f, BL))
        bar(h + R @ V((-.105, 0, .062)), h + R @ V((.105, 0, .062)), .026, BR); bar(h - ax * .075, h + ax * .05, .026, LE); ball(h - ax * .092, .027, BR)
        # Schild: gewölbte Dreieckform mit Rand und eigenem Zeichen
        h, dd, e = hands[0]; c = (h + e) / 2 + V((.10, -.03, .03)); nrm = V((.86, -.50, .02)).normalized() if fr != "block" else V((.97, -.24, .0)).normalized(); u = V((0, 0, 1)).cross(nrm).normalized(); w = nrm.cross(u)
        half = lambda t: .235 * (1 if t < .32 else math.sqrt(max(0, 1 - ((t - .32) / .68) ** 2.1))); N = 26
        def surf(mat, sc, off, test=None):
            v, f = [], []; 
            for j in range(N + 1):
                t = j / N; hw = max(.004, half(t)) * sc; z = (.30 - .66 * t) * (sc if t > .5 else sc)
                for i in range(N + 1): q = i / N * 2 - 1; v.append(c + u * (q * hw) + w * z + nrm * (off - .20 * (q * hw / .235) ** 2 * .32))
            for j in range(N):
                for i in range(N):
                    q, t = (i + .5) / N * 2 - 1, (j + .5) / N
                    if not test or test(q * half(t) / .235, t): a = j * (N + 1) + i; f.append((a, a + 1, a + N + 2, a + N + 1))
            ob = add(mesh("schild", v, f, mat, True)); s = ob.modifiers.new("d", "SOLIDIFY"); s.thickness = .014; return ob
        surf(IRN, 1.06, -.008); surf(CO, 1.0, .010)
        if team == 0: surf(C2, 1., .017, lambda q, t: abs(t - .36 - abs(q) * .24) < .085)       # Sparren
        else: surf(C2, 1., .017, lambda q, t: (abs(q) + abs(t - .38) * 1.7 < .42) and not (abs(q) + abs(t - .38) * 1.7 < .20))    # Raute
        ball(c + nrm * .012, .035, STL, (1, 1, 1))
    else:
        h, dd, e = hands[0]; k = P["draw"]; ax = V((-.10, 0, 1)).normalized() if fr.startswith("schuss") else V((.42, -.05, .9)).normalized(); fw = V((ax.z, 0, -ax.x)); pts = []
        for i in range(25): q = i / 24 * 2 - 1; pts.append(h + ax * q * (.74 - .07 * k) + fw * (.05 - (.13 + .20 * k) * q * q + .03 * abs(q) ** 6))
        yv = V((0, 1, 0)); loft([(p, .5, .5) for p in pts], WD, 10, True); ob = parts[-1]
        for i, p in enumerate(pts):
            t = (pts[min(24, i + 1)] - pts[max(0, i - 1)]).normalized(); n_ = t.cross(yv).normalized(); rr_ = .021 * (1 - .6 * abs(i / 12 - 1))
            for j in range(10): ob.data.vertices[i * 10 + j].co = p + n_ * rr_ * math.cos(j * math.tau / 10) + yv * rr_ * math.sin(j * math.tau / 10)
        bar(h - ax * .05, h + ax * .05, .042, LE); nock = hands[1][0] + V((.03, .02, 0)) if fr.startswith("schuss") and num < 4 else (pts[0] + pts[-1]) / 2; S_ = plain("sehne", (.6, .57, .5), .7)
        bar(pts[0], nock, .007, S_); bar(nock, pts[-1], .007, S_)
        if fr.startswith("schuss") and num < 4:
            d = (h + V((0, -.03, .02)) - nock).normalized(); bar(nock, nock + d * .78, .013, WD); bar(nock + d * .77, nock + d * .84, .024, STL); 
            for s in (-1, 1): kbox(nock + d * .08, (.13, .002, .05), WH, d.to_track_quat("X", "Z").to_matrix() @ Matrix.Rotation(s * .8, 3, "X"))
        b = at(.20) + F @ V((-.19, -.07, 0)); q = (up + V((-.22, -.35, 0))).normalized(); QF = q.to_track_quat("Z", "Y").to_matrix(); loft([(b - q * .26, .044, .044), (b, .055, .055), (b + q * .24, .062, .062)], LE, 20, True, frame=QF)
        rr = random.Random(3)
        for i in range(9): p = b + q * .22 + QF @ V((rr.uniform(-.04, .04), rr.uniform(-.04, .04), 0)); bar(p, p + q * .16, .009, WD); kbox(p + q * .14, (.036, .036, .085), WH if i % 3 else C2, QF @ Matrix.Rotation(rr.uniform(0, 3), 3, "Z"), .001)
        loft([(at(.53) + V((-.05, .02, 0)), .012, .16), (at(.05) + V((.02, -.03, 0)), .012, .16)], LE, 12, True) if False else None
    root.location = (0, 0, -low); 
    if P["fall"]: root.rotation_euler = (0, -P["fall"], 0); root.location = (-.02, 0, .055 + .10 * min(1, P["fall"] / 1.5))
    piv = link(bpy.data.objects.new("dreh", None)); root.parent = piv; piv.rotation_euler = (0, 0, -.62)
    camera(-1.95, 1.45, -.18, 2.42, px, 5.0); render(f"{out}/{kind}_{team}_{FR.index(fr):02d}.png")

for i, fr in enumerate(FR):
    if a0 <= i <= a1: build(fr)
