"""Streitross für die Reiterfigur: Körper, Gangarten, Zaumzeug und Schabracke. Wird von krieger.py benutzt."""
from lib import *
V = Vector
def lerp(a, b, t): return a + (b - a) * t
def sm(t): t = max(0., min(1., t)); return t * t * (3 - 2 * t)
# z: Höhe des Rumpfs · pi: Neigung (+ = vorn hoch) · nk: Halswinkel · hd: Kopfwinkel · f: Hufe (x, Höhe) VL VR HL HR
STAND = dict(z=.0, pi=.0, nk=.0, hd=.0, f=((.44, 0), (.40, 0), (-.56, 0), (-.66, 0)), roll=0., tail=0., x=.0)
def ik(a, b, l1, l2, pole):
    d = b - a; L = min(d.length, (l1 + l2) * .995); u = d.normalized(); b = a + u * L; c = (l1 * l1 - l2 * l2 + L * L) / (2 * L); h = math.sqrt(max(0, l1 * l1 - c * c)); s = (pole - u * pole.dot(u)).normalized(); return a + u * c + s * h, b
def huf(p, x0, sw, lift):
    p %= 1.
    if p < .44: return (x0 + sw - 2 * sw * p / .44, 0.)
    q = (p - .44) / .56; return (x0 - sw + 2 * sw * sm(q), lift * math.sin(q * math.pi) ** .8)
def mix(a, b, t): return {k: tuple(tuple(lerp(x, y, t) for x, y in zip(p, q)) for p, q in zip(a[k], b[k])) if k == "f" else lerp(a[k], b[k], t) for k in a}
def gang(name, i, n):
    """Haltung des Pferdes. i zählt bei Hieb und Tod 0–10."""
    if name == "steh":
        a = i / n * math.tau; return {**STAND, "z": -.006 * math.sin(a), "nk": .03 * math.sin(a), "hd": .05 * math.cos(a), "tail": .5 * math.sin(a)}
    if name == "lauf":              # Galopp: hinten, Diagonale, vorn, Schwebe
        p = i / n; c = math.cos((p - .10) * math.tau); s = math.sin((p - .10) * math.tau)
        return {**STAND, "z": .03 + .045 * s, "pi": .075 * c, "nk": -.16 - .10 * c, "hd": .10 + .06 * s, "f": (huf(p + .42, .46, .42, .30), huf(p + .72, .44, .42, .30), huf(p + .72 + .28, -.46, .42, .20), huf(p + .12 + 1, -.50, .42, .20)), "tail": .9 + .35 * s}
    if name == "hieb":
        b = {**STAND, "z": -.03, "pi": .03, "x": -.05, "nk": .10, "hd": -.05}; c = {**STAND, "z": -.035, "pi": -.035, "x": .10, "nk": -.10, "hd": .10, "f": ((.58, 0), (.40, 0), (-.56, 0), (-.74, 0))}
        return mix(STAND, b, sm(i / 3)) if i < 3.4 else mix(b, c, sm((i - 3.4) / 1.6)) if i < 5 else mix(c, STAND, sm((i - 6.2) / 3.4))
    if name == "treffer":
        h = {**STAND, "z": -.02, "pi": .10, "x": -.07, "nk": .28, "hd": -.22, "f": ((.52, .16), (.34, .03), (-.56, 0), (-.66, 0)), "tail": .8}; return mix(STAND, h, [.55, .95, 1., .8, .5, .2][i])
    a = {**STAND, "z": .02, "pi": .16, "nk": .34, "hd": -.25, "f": ((.62, .26), (.46, .14), (-.52, 0), (-.62, 0)), "tail": .8}
    b = {**STAND, "z": -.30, "pi": -.22, "nk": -.15, "hd": .20, "f": ((.10, .03), (.04, .03), (-.50, 0), (-.62, 0)), "tail": .4}
    c = {**STAND, "z": -.68, "pi": -.05, "nk": -.55, "hd": .35, "f": ((.34, .02), (.20, .02), (-.20, .02), (-.34, .02)), "roll": .35, "tail": .2}
    d = {**STAND, "z": -.56, "pi": .0, "nk": -.85, "hd": .25, "f": ((.78, .30), (.62, .40), (-.62, .30), (-.80, .40)), "roll": 1.42, "tail": .0}
    ks = ((0, a), (2.6, b), (5.6, c), (8.4, d), (10, d))
    for (i0, p0), (i1, p1) in zip(ks, ks[1:]):
        if i <= i1: return mix(p0, p1, sm((i - i0) / (i1 - i0)))

def pferd(G, h, team, var, mats):
    """Baut das Pferd. G: Zeichenhilfen aus krieger.py, h: Haltung. Liefert Sattelpunkt, Maulpunkt und Körperlage."""
    rings, loft, ball, bar, ribbon, tufts, add, kbox = (G[k] for k in ("rings", "loft", "ball", "bar", "ribbon", "tufts", "add", "kbox")); CO, C2, LE, DL, BR, ST, MAIL, fell = mats
    Y = V((0, 1, 0)); HC = ((.165, .078, .036), (.040, .030, .026), (.30, .29, .275)) if team == 0 else ((.21, .085, .034), (.095, .045, .024), (.36, .24, .12)); MC = ((.030, .020, .016), (.022, .018, .017), (.42, .41, .39)) if team == 0 else ((.13, .050, .022), (.020, .016, .014), (.55, .47, .34))
    m = M("pferd"); o = m.coord(); a = m.noise(4, 5, .6, o); c = HC[var]; x = m.mix(tuple(v * .62 for v in c), tuple(v * 1.15 for v in c), m.ramp(a, [(.3, 0.), (.68, 1.)])); x = m.mix(tuple(v * .25 for v in c), x, m.ramp(m.ao(.18), [(.05, 0.), (.75, 1.)])); PF = m.done(x, .52, m.bump(m.noise(120, 2, .5, o), .12, .004))
    DU = plain("dunkel", tuple(v * .42 for v in c), .6, 0, .2, 20); MA = plain("maehne", MC[var], .75, 0, .8, 60); HU = plain("huf", (.075, .060, .048), .5, 0, .4, 20)
    pi = h["pi"]; ex = V((math.cos(pi), 0, math.sin(pi))); ez = V((-ex.z, 0, ex.x)); O = V((h["x"], 0, 1.10 + h["z"])); B = lambda x, y, z: O + ex * x + Y * y + ez * z
    # Rumpf
    SEC = [(-.79, .13, .07, .05), (-.75, .13, .16, .13), (-.64, .11, .255, .215), (-.46, .06, .305, .262), (-.22, .0, .310, .285), (.04, -.025, .318, .285), (.28, .01, .322, .255), (.45, .05, .300, .215), (.57, .08, .215, .160), (.635, .10, .10, .08)]
    prof = lambda x: next((tuple(lerp(p[k], q[k], (x - p[0]) / (q[0] - p[0])) for k in (1, 2, 3)) for p, q in zip(SEC, SEC[1:]) if x <= q[0]), SEC[-1][1:])
    def ring(x, g=0., n=36): zc, rz, ry = prof(x); return [B(x, (ry + g) * math.sin(t) * (1 - .10 * max(0, math.cos(t))), zc + (rz + g) * math.cos(t)) for t in (j * math.tau / n for j in range(n))]
    rings([ring(x) for x, *_ in SEC], PF)
    # Beine: Unterarm/Schenkel, Röhre, Fessel, Huf
    for k, (fx, fz) in enumerate(h["f"]):
        front = k < 2; s = 1 if k % 2 == 0 else -1; top = B(.40 if front else -.50, s * (.135 if front else .150), -.14 if front else -.06); air = min(1., fz / .16); lie = sm(h["roll"] / 1.2)
        ft = V((h["x"] + fx - .02, s * .145, .155 + fz)) if lie < .5 else B(fx * 1.02, s * .13, -.80 + fz * .3)
        kn, ft = ik(top, ft, .43 if front else .47, .405 if front else .45, ex * (1 if front else -1) + V((0, 0, .15))); u, w = (kn - top).normalized(), (ft - kn).normalized()
        U = lambda d: Matrix((Y.cross(d).normalized(), Y, d)).transposed()
        t_ = (V((.42, 0, -1)).normalized()).lerp(V((-.75, 0, -.65)).normalized(), air) if lie < .5 else (w + ex * .3).normalized(); t_.normalize(); e = ft + t_ * .080
        # Ein durchgehendes Bein: Muskeln oben, Gelenk, Sehnen, Fesselkopf
        kn_ = [(top - u * .17, .150, .075), (top - u * .03, .132, .092), (top + u * .10, .100, .078), (top + u * .22, .074, .060), (top.lerp(kn, .86), .056, .050), (kn - u * .015, .056, .053), (kn + w * .035, .053, .050), (kn + w * .085, .042, .040), (kn + w * .17, .036, .034), (kn.lerp(ft, .80), .036, .034), (ft - w * .015, .047, .044), (ft + t_ * .020, .044, .041), (ft + t_ * .055, .038, .036), (e + t_ * .008, .046, .043)] if front else \
              [(top - u * .16, .205, .100), (top + u * .0, .185, .108), (top + u * .13, .140, .092), (top + u * .26, .096, .070), (top.lerp(kn, .84), .064, .052), (kn - u * .02, .064, .054), (kn + w * .035, .058, .050), (kn + w * .095, .044, .041), (kn + w * .19, .038, .035), (kn.lerp(ft, .82), .037, .035), (ft - w * .015, .048, .045), (ft + t_ * .020, .045, .042), (ft + t_ * .055, .039, .037), (e + t_ * .008, .047, .044)]
        R = []
        for q, (p, rx, ry) in enumerate(kn_):
            d = (kn_[min(len(kn_) - 1, q + 1)][0] - kn_[max(0, q - 1)][0]).normalized(); a_ = Y.cross(d).normalized(); R.append([p + a_ * rx * math.cos(b) + Y * ry * math.sin(b) for b in (z * math.tau / 24 for z in range(24))])
        ob = rings(R, PF, 24); ob.data.materials.append(DU)
        for pl in ob.data.polygons: pl.material_index = 1 if pl.index // 24 >= (6 if var != 2 else 8) and pl.index < 13 * 24 else 0
        hd_ = V((.10, 0, -1)).normalized().lerp(t_, max(air, lie)).normalized(); loft([(e - hd_ * .015, .048, .046), (e + hd_ * .03, .060, .056), (e + hd_ * .078, .074, .066)], HU, U(hd_), 24)
        if var != 1: tufts([(ft + t_ * .02 + V((math.cos(b) * .036, math.sin(b) * .034, 0)), V((math.cos(b) * .5 - .25, math.sin(b) * .5, -1))) for b in (z * math.tau / 16 for z in range(32))], .062, .016)
    # Hals und Kopf
    na = .98 + h["nk"] + pi; n0 = B(.40, 0, .16); nd = V((math.cos(na), 0, math.sin(na))); pts = []; N_ = 9
    for q in range(N_): t = q / (N_ - 1); pts.append(n0 + nd * (.66 * t) + V((0, 0, .055 * math.sin(t * math.pi))))
    R = []
    for q, p in enumerate(pts):
        t = q / (N_ - 1); d = (pts[min(N_ - 1, q + 1)] - pts[max(0, q - 1)]).normalized(); a_ = Y.cross(d).normalized(); rd = lerp(.235, .118, t ** .75); ry = lerp(.150, .072, t ** .7); R.append([p + a_ * rd * math.cos(b) + Y * ry * math.sin(b) for b in (j * math.tau / 30 for j in range(30))])
    rings(R, PF, 30); pol = pts[-1]; ha = na - 1.72 + h["hd"]; hx = V((math.cos(ha), 0, math.sin(ha))); hz = V((-hx.z, 0, hx.x)); HF = Matrix((hz, Y, hx)).transposed(); C = lambda x, y, z: pol + hx * x + Y * y + hz * z
    loft([(C(-.075, 0, .0), .060, .045), (C(-.03, 0, .0), .108, .076), (C(.07, 0, -.012), .122, .084), (C(.17, 0, -.010), .098, .070), (C(.29, 0, -.004), .072, .053), (C(.39, 0, -.004), .068, .052), (C(.445, 0, -.010), .056, .047), (C(.470, 0, -.014), .026, .024)], PF, HF, 32); loft([(C(.385, 0, -.004), .070, .0535), (C(.45, 0, -.012), .057, .048), (C(.474, 0, -.015), .025, .023)], DU, HF, 28)
    for s in (-1, 1):
        ball(C(.095, s * .073, .040), .019, plain("rossauge", (.012, .008, .006), .12)); ribbon([C(.065 + .06 * t, s * .080, .055 + .018 * math.sin(t * math.pi)) for t in (0., .33, .66, 1.)], [V((0, s, .3))] * 4, .014, .006, PF); ball(C(.435, s * .040, .012), .012, plain("nuester", (.02, .012, .010), .6), (1, .5, 1.4))
        e0 = C(-.045, s * .045, .085); ed = (hz * .9 - hx * .35 + Y * s * .22).normalized(); EF = ed.to_track_quat("Z", "Y").to_matrix(); loft([(e0, .026, .022), (e0 + ed * .06, .030, .020), (e0 + ed * .125, .004, .004)], PF, EF, 14)
    # Mähne, Schopf, Schweif: breite, wehende Strähnen
    rr = random.Random(9); wind = h["tail"]
    for q in range(64):
        t = (q + rr.random()) / 64; k_ = min(N_ - 2, int(t * (N_ - 1))); p = pts[k_].lerp(pts[k_ + 1], t * (N_ - 1) - k_); d = (pts[k_ + 1] - pts[k_]).normalized(); a_ = Y.cross(d).normalized(); a_ = a_ if a_.z > 0 else -a_; rd = lerp(.235, .118, t ** .75); s = -1 if q % 5 else 1; L = rr.uniform(.20, .31)
        ry_ = lerp(.150, .072, t ** .7) + .014; w_ = L / (rd + ry_) * 2.; ps, ns = [], []
        for z in (0., .16, .33, .5, .66, .83, 1.):      # liegt außen am Hals an und weht nach hinten
            fi = z * w_ * (1 - .25 * wind); n_ = a_ * math.cos(fi) + Y * s * math.sin(fi); ps.append(p + a_ * (rd + .014) * math.cos(fi) + Y * s * ry_ * math.sin(fi) + n_ * (.012 * (q % 3) + .030 * wind * z * z) - nd * L * z * (.12 + .60 * wind)); ns.append(n_)
        ribbon(ps, ns, rr.uniform(.042, .062), .007, MA)
    for q in range(6): ribbon([C(-.05 + .19 * z, rr.uniform(-.02, .02) - .02 * z, .105 + .02 * math.sin(z * 3) - .015 * z) for z in (0., .4, .8, 1.)], [hz] * 4, .024, .006, MA)
    r0 = B(-.77, 0, .21)
    for q in range(26):
        L = rr.uniform(.62, .84); y0 = rr.uniform(-.035, .035); ph = rr.uniform(0, 6); back = lerp(.16, .62, min(1, abs(wind))) if h["roll"] < .5 else .4
        ribbon([r0 + V((-back * L * math.sin(z * 1.35) - .05 * math.sin(z * 2.6), y0 * (1 + 1.6 * z) + .05 * wind * math.sin(z * 2.4 + ph * .15) + .02 * math.sin(z * 5 + ph), .06 * math.sin(min(1, z * 3) * 1.6) - L * z ** 1.35 * (1 - back * .62))) for z in (k / 7 for k in range(8))], [V((-.8, -.6, .3))] * 8, .040, .008, MA)
    # Sattel, Decke, Gurte
    F = Matrix((ex, Y, ez)).transposed(); sx = -.07
    def tuch(x0, x1, hem, g, mat, wav=.02, rag=.5, n=30, m_=15, edge=None):
        """Tuch über dem Rücken: folgt oben dem Leib und fällt seitlich bis zum Saum."""
        v, f = [], []; low = []
        for a in range(m_):
            x = lerp(x0, x1, a / (m_ - 1)); zc, rz, ry = prof(max(-.78, min(.62, x)))
            for b in range(n + 1):
                u = b / n * 2 - 1; s = 1 if u > 0 else -1; q = abs(u)
                if q < .5: t = q / .5 * 1.45; y, z = (ry + g) * math.sin(t), zc + (rz + g) * math.cos(t)
                else: k = (q - .5) / .5; z1 = zc + (rz + g) * math.cos(1.45); z = lerp(z1, hem(x) + rag * .05 * noise.noise(V((x * 7, s * 3., 1.))), k); y = (ry + g) * .993 + .035 * k + wav * k * (math.sin(x * 26 + s) + .7 * math.sin(x * 43 + 2 * s) + 1.2 * math.sin(wind * 3 + x * 9))
                p = B(x - .05 * wind * max(0, q - .5) * (1 if x < 0 else .5), y * s, z); v.append(p)
        f = [(a * (n + 1) + b, a * (n + 1) + b + 1, (a + 1) * (n + 1) + b + 1, (a + 1) * (n + 1) + b) for a in range(m_ - 1) for b in range(n)]; ob = add(mesh("tuch", v, f, mat, True)); q = ob.modifiers.new("d", "SOLIDIFY"); q.thickness = .010; q.offset = 1
        if edge:
            for b0 in (0, n): 
                pt = [v[a * (n + 1) + b0] - (v[a * (n + 1) + b0] - v[a * (n + 1) + (1 if b0 == 0 else n - 1)]).normalized() * .022 for a in range(m_)]; ribbon(pt, [Y * (-1 if b0 == 0 else 1)] * m_, .040, .017, edge)
        return v
    if var == 0: tuch(-.80, -.24, lambda x: -.42 - .05 * math.cos(x * 6), .020, CO, edge=C2); tuch(.12, .60, lambda x: -.40, .022, CO, edge=C2)
    elif var == 2: tuch(-.78, -.22, lambda x: -.24, .018, MAIL, .006, .2); tuch(.10, .60, lambda x: -.26, .020, MAIL, .006, .2)
    tuch(-.36, .24, lambda x: -.17 if var else -.20, .030, CO if var else C2, .008, .1, edge=C2 if var else CO)
    if var:      # Brust- und Schweifriemen mit Beschlägen
        for s in (-1, 1):
            pt = [B(lerp(.16, .625, t), s * (prof(lerp(.16, .625, t))[2] + .030), lerp(.10, -.02, t)) for t in (k / 7 for k in range(8))]; ribbon(pt, [V((.5 * k / 7, s, 0)) for k in range(8)], .050, .012, CO if var == 1 else LE)
            pt = [B(lerp(-.30, -.775, t), s * (prof(lerp(-.30, -.775, t))[2] + .026), lerp(.12, .06, t)) for t in (k / 7 for k in range(8))]; ribbon(pt, [V((-.5 * k / 7, s, 0)) for k in range(8)], .044, .012, CO if var == 1 else LE)
            for t in (.2, .45, .7): ball(B(lerp(.16, .625, t), s * (prof(lerp(.16, .625, t))[2] + .044), lerp(.10, -.02, t)), .017, BR)
    loft([(B(sx - .20, 0, .345), .035, .16), (B(sx - .15, 0, .325), .060, .19), (B(sx, 0, .305), .070, .175), (B(sx + .16, 0, .335), .060, .17), (B(sx + .21, 0, .36), .035, .13)], LE, Matrix((ez, Y, ex)).transposed(), 28)
    for x, zt, w in ((sx - .225, .50, .17), (sx + .215, .47, .12)): loft([(B(x, 0, .30), .028, w), (B(x - .015, 0, .42), .026, w * .9), (B(x - .02, 0, zt), .018, w * .45)], DL, F, 24); ribbon([B(x - .016, w * .86 * math.cos(b), .40 + (zt - .385) * math.sin(b)) for b in (k * math.pi / 10 for k in range(11))], [ez] * 11, .020, .008, BR)
    ribbon([V(p) for p in ring(-.02, .012)[8:29]], [(V(p) - B(-.02, 0, 0)).normalized() for p in ring(-.02, 0)[8:29]], .055, .010, LE)
    # Zaumzeug und Zügelansatz
    def band(x, g, w, mt, rx, ry, z0=0.): pt = [C(x, (ry + g) * math.sin(b), z0 + (rx + g) * math.cos(b)) for b in (k * math.tau / 18 for k in range(19))]; ribbon(pt, [(q - C(x, 0, z0)) for q in pt], w, .008, mt)
    band(.30, .004, .024, LE, .071, .053, -.004); band(.0, .004, .024, LE, .118, .081, -.006)
    for s in (-1, 1): ribbon([C(.0, s * .087, .02), C(.10, s * .090, -.02), C(.20, s * .074, -.02), C(.33, s * .060, -.03)], [Y * s] * 4, .020, .007, LE); ball(C(.345, s * .060, -.034), .017, BR, (1, .5, 1))
    if var == 0: loft([(C(-.02, 0, .115), .010, .035), (C(.10, 0, .118), .012, .050), (C(.24, 0, .084), .010, .036), (C(.31, 0, .074), .006, .018)], ST, HF, 20)      # Rossstirn
    return dict(seat=B(sx, 0, .40), bit=[C(.345, s * .064, -.034) for s in (1, -1)], ex=ex, ez=ez, stirrup=[B(sx + .16, s * .36, -.24) for s in (1, -1)], saddle=B(sx + .06, 0, .22))
