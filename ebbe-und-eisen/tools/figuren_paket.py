"""Baut aus den Standbildern in tools/vorlagen/paket die Truppenbögen (assets/hd) und data/figuren.json.
Aufruf: python tools/figuren_paket.py [schwert axt bogen reiter katapult] [--probe ordner]   (braucht numpy, opencv, pillow)"""
import sys, os, json, math, numpy as np, cv2
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from puppe import *
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."); V = R + "/tools/vorlagen/paket/"
SS = 3                          # so viel feiner wird gerechnet als gespeichert
UNIT = 0.345 * 1.5              # Spieleinheiten je Bildpunkt im Bogen (hd_art.gd: 0.345 * SHEET)
ZOOM = 105 / 90

class Canvas:
    """Leinwand mit Fußpunkt; Größe in fertigen Bildpunkten."""
    def __init__(s, w, h, fx, fy): s.w, s.h, s.fx, s.fy = w, h, fx, fy
    def new(s): return np.zeros((s.h * SS, s.w * SS, 4), np.float32)
    def org(s, foot, k): return (s.fx * SS - foot[0] * k, s.fy * SS - foot[1] * k)
    def done(s, c): return cv2.resize(c, (s.w, s.h), interpolation=cv2.INTER_AREA)

def whole(c, cv, deg, dx=0, dy=0, sy=1.0):
    """Ganze Figur um den Fußpunkt kippen."""
    m = rot((cv.fx * SS, cv.fy * SS), ((cv.fx + dx) * SS, (cv.fy + dy) * SS), deg)[:2]
    if sy != 1.0: q = np.array([[1, 0, 0], [0, sy, (1 - sy) * cv.fy * SS], [0, 0, 1.]]); m = (q @ np.vstack([m, [0, 0, 1]]))[:2]
    return cv2.warpAffine(c, m, (c.shape[1], c.shape[0]), flags=cv2.INTER_LINEAR)

def settle(c, cv, y=1.0):
    """Schiebt die Figur so, dass ihr tiefster Punkt auf dem Boden liegt."""
    rows = np.where(c[..., 3].max(1) > .4)[0]
    if len(rows) == 0: return c
    return cv2.warpAffine(c, np.array([[1, 0, 0], [0, 1, (cv.fy + y) * SS - rows[-1]]], np.float64), (c.shape[1], c.shape[0]))

# --- Schwert- und Axtkämpfer -------------------------------------------------
SW = dict(file="swordsman_red.png", tall=62.0, foot=(285, 790), height=785, parts={
    "schild": ([(446, 222), (580, 170), (622, 212), (628, 400), (602, 636), (585, 632), (530, 590), (468, 440), (448, 330)], ["klinge"]),
    "klinge": ([[(168, 480), (186, 502), (206, 455), (293, 486), (349, 505), (440, 537), (529, 566), (530, 562), (453, 515), (349, 463), (227, 415), (241, 378), (216, 374), (196, 425)], [(90, 385), (130, 383), (133, 432), (95, 430)]], []),
    "elle": ([(143, 282), (186, 258), (243, 300), (240, 335), (206, 390), (207, 425), (188, 464), (128, 448), (116, 405), (138, 385), (146, 330)], []),
    "oberarm": ([(246, 172), (300, 150), (337, 200), (328, 262), (278, 304), (240, 316), (168, 278), (178, 218), (233, 203)], ["elle"]),
    "kopf": ([(326, 122), (342, 60), (385, 6), (440, 6), (482, 60), (497, 95), (484, 140), (474, 182), (440, 184), (425, 200), (380, 186), (345, 158)], []),
    "rumpf": ([(244, 178), (300, 138), (340, 138), (440, 160), (450, 200), (472, 240), (478, 398), (440, 388), (395, 385), (402, 430), (488, 515), (472, 545), (355, 602), (347, 642), (300, 627), (256, 607), (230, 642), (188, 625), (243, 560), (250, 480), (214, 395), (243, 350), (246, 300)], ["oberarm", "elle", "klinge", "kopf", "schild"]),
    "h1": ([(196, 440), (262, 398), (350, 410), (350, 560), (250, 612), (190, 648), (78, 602), (138, 532)], ["rumpf", "klinge", "elle"]), "h2": ([(84, 585), (192, 640), (165, 692), (108, 738), (58, 700)], []), "h3": ([(2, 765), (8, 728), (58, 685), (112, 728), (140, 790), (82, 806), (38, 795)], []),
    "v1": ([(372, 430), (470, 440), (487, 560), (487, 628), (388, 642), (383, 560)], ["rumpf", "klinge", "schild"]), "v2": ([(390, 598), (487, 598), (477, 722), (400, 738), (390, 700)], []), "v3": ([(384, 786), (390, 710), (470, 702), (552, 750), (550, 788)], [])},
    back=Leg(("h1", "h2", "h3"), (292, 480), (150, 610), (76, 722)), front=Leg(("v1", "v2", "v3"), (412, 470), (436, 606), (432, 724)),
    shoulder=(285, 200), elbow=(212, 280), wrist=(165, 420), neck=(392, 176), shield=(455, 300), hip=(320, 480), reach=118, lift=48,
    never=[[(425, 100), (490, 100), (485, 185), (425, 185)], [(110, 380), (210, 380), (205, 465), (115, 465)]])
AX = dict(file="axeman_red.png", tall=64.0, foot=(290, 768), height=765, parts={
    "axt": ([(264, 498), (290, 528), (330, 508), (430, 430), (470, 424), (505, 385), (560, 345), (605, 300), (618, 360), (540, 414), (580, 432), (700, 384), (737, 312), (692, 303), (648, 240), (654, 212), (600, 202), (552, 250), (562, 275), (490, 338), (455, 340), (412, 368)], ["elle"]),
    "elle": ([(192, 360), (280, 328), (332, 405), (384, 428), (384, 462), (338, 502), (295, 484), (278, 448), (213, 412)], []),
    "oberarm": ([(192, 255), (208, 182), (300, 182), (333, 220), (322, 300), (290, 348), (215, 366), (178, 352), (172, 320)], ["elle"]),
    "kopf": ([(303, 120), (322, 50), (390, 3), (442, 40), (475, 95), (468, 150), (462, 202), (420, 200), (396, 172), (350, 128)], []),
    "rumpf": ([(148, 312), (143, 260), (188, 168), (250, 116), (330, 122), (405, 160), (440, 208), (448, 310), (428, 342), (440, 384), (380, 400), (402, 440), (478, 505), (412, 592), (290, 614), (270, 582), (200, 532), (83, 496), (165, 375), (185, 340)], ["oberarm", "elle", "axt", "kopf"]),
    "h1": ([(175, 460), (280, 470), (292, 560), (207, 634), (82, 562), (108, 515)], ["rumpf", "elle", "axt"]), "h2": ([(80, 560), (212, 628), (168, 662), (124, 712), (60, 705), (18, 692)], []), "h3": ([(3, 735), (16, 685), (62, 680), (126, 700), (170, 762), (164, 778), (70, 778)], []),
    "v1": ([(345, 460), (460, 470), (482, 600), (380, 634), (352, 592)], ["rumpf", "axt"]), "v2": ([(370, 592), (474, 588), (472, 684), (395, 718), (384, 660)], []), "v3": ([(378, 752), (388, 688), (470, 672), (564, 720), (562, 752)], [])},
    back=Leg(("h1", "h2", "h3"), (235, 480), (142, 592), (78, 698)), front=Leg(("v1", "v2", "v3"), (402, 480), (424, 600), (426, 692)),
    shoulder=(260, 225), elbow=(236, 352), wrist=(335, 455), neck=(395, 165), shield=None, hip=(310, 480), reach=112, lift=44,
    never=[[(375, 95), (475, 95), (470, 205), (375, 200)], [(170, 235), (325, 235), (300, 350), (170, 360)], [(285, 400), (390, 410), (390, 505), (285, 500)], [(405, 335), (505, 335), (505, 425), (405, 425)], [(140, 115), (450, 115), (450, 160), (360, 220), (300, 190), (200, 195), (165, 320), (140, 320)], [(260, 480), (330, 480), (330, 530), (260, 530)]])

def fighter(D, team):
    k = D["tall"] / UNIT * SS / D["height"]; im = load(V + D["file"], k, 1)
    if team == 0:
        q = D["parts"]; cloth = [q["rumpf"][0]] + ([q["schild"][0]] if "schild" in q else []); im = blue(im, only=cloth, never=D["never"], k=k)
    p = Puppet(im, k, D["parts"]); cv = Canvas(300, 210, 150, 176); org = cv.org(D["foot"], k); axe = "axt" in D["parts"]; foot = D["foot"]
    hb, hf = D["back"].h, D["front"].h; mid = ((hb[0] + hf[0]) / 2, (hb[1] + hf[1]) / 2)
    def pose(lean=0.0, bob=0.0, head=0.0, arm=(0, 0, 0), shield=(0, 0, 0), feet=None, shift=0.0, sink=0.0, lay=0.0):
        """arm: absolute Drehung von Oberarm, Unterarm und Waffe; feet: Knöchelversatz ((dx, dy, Winkel) hinten, vorn)"""
        c = cv.new(); body = rot(D["hip"], (D["hip"][0] + shift, D["hip"][1] + bob + sink), lean); m = {"rumpf": body}
        for leg, h, f in ((D["back"], hb, feet and feet[0]), (D["front"], hf, feet and feet[1])):
            hp = at(body, h)
            if f is None: a = (leg.a[0], leg.a[1], 0)
            else: hp = (hp[0] + (mid[0] - h[0]) * .62, hp[1]); g = foot[1] - 66 - (0 if leg is D["back"] else 14); a = (mid[0] - 28 + (h[0] - mid[0]) * .30 + f[0], g + f[1], f[2])
            if lay: d = 1 if leg is D["front"] else -1; a = (a[0] + (hp[0] + 26 + 16 * d - a[0]) * lay, a[1] + (hp[1] + leg.l1 + leg.l2 - 12 - a[1]) * lay, 12 * d * lay)
            m.update(leg.solve(hp, a[:2], a[2]))
        m["kopf"] = body @ rot(D["neck"], D["neck"], head)
        sh = at(body, D["shoulder"]); m["oberarm"] = rot(D["shoulder"], sh, arm[0]); el = at(m["oberarm"], D["elbow"]); m["elle"] = rot(D["elbow"], el, arm[1]); wr = at(m["elle"], D["wrist"]); m["axt" if axe else "klinge"] = rot(D["wrist"], wr, arm[2])
        if D["shield"]: q = at(body, D["shield"]); m["schild"] = rot(D["shield"], (q[0] + shield[0], q[1] + shield[1]), shield[2])
        # Reihenfolge von hinten nach vorn: fernes Bein ist das vordere im Bild
        order = ["v1", "v2", "v3", "h1", "h2", "h3", "rumpf", "kopf"] + (["oberarm", "axt", "elle"] if axe else ["schild", "oberarm", "klinge", "elle"])
        for n in order: p.draw(c, n, m[n], org)
        return c
    out = []
    for i in range(10): s = math.sin(i / 10 * math.tau); out.append(pose(lean=.7 * s, bob=3 * s, head=-.8 * s, arm=(1.5 * s, 1.8 * s, 2.2 * s), shield=(0, 2 * s, 0)))
    for i in range(16):
        q = i / 16; s = math.cos(q * math.tau); f = (step(q + .5, D["reach"], D["lift"]), step(q, D["reach"], D["lift"])); b = -9 * math.cos(2 * q * math.tau)
        out.append(pose(lean=1.5 + .8 * math.sin(2 * q * math.tau), bob=-4 + b, head=-1.5, arm=(6 * s, 8 * s, 6 * s) if not axe else (3 * s, 3 * s, 4 * s + 2), shield=(3 * s, b * .3, -2 * s), feet=f))
    n = 20 if axe else 16
    for i in range(n):
        t = i / (n / 2) - 1      # -1 Anfang, 0 Aufprall, 1 Ende
        if axe: a = keys(t, [(-1, (0, 0, 0)), (-.32, (-38, -100, -96)), (-.18, (-40, -104, -100)), (0, (-26, -8, 30)), (.25, (-14, 8, 44)), (1, (0, 0, 0))]); l, sx, hd = keys(t, [(-1, (0, 0, 0)), (-.25, (-9, -16, 5)), (0, (12, 34, -6)), (.3, (13, 34, -6)), (1, (0, 0, 0))]); sd = (0, 0, 0)
        else: a = keys(t, [(-1, (0, 0, 0)), (-.36, (66, 176, 222)), (-.2, (74, 184, 232)), (0, (232, 268, 366)), (.25, (262, 290, 398)), (1, (360, 360, 360))]); l, sx, hd = keys(t, [(-1, (0, 0, 0)), (-.25, (-7, -14, 3)), (0, (10, 36, -5)), (.3, (10, 36, -5)), (1, (0, 0, 0))]); sd = keys(t, [(-1, (0, 0, 0)), (-.25, (8, -14, -6)), (0, (-26, 6, 5)), (1, (0, 0, 0))])
        out.append(pose(lean=l, head=hd, arm=a, shield=sd, shift=sx, sink=abs(sx) * .25))
    for i in range(6): e = math.sin(math.pi * (i + .5) / 6); out.append(pose(lean=-9 * e, head=-9 * e, arm=(10 * e, 14 * e, 20 * e) if not axe else (-6 * e, -10 * e, -12 * e), shield=(-6 * e, -8 * e, -7 * e), shift=-18 * e, sink=5 * e))
    for i in range(14):
        q = i / 13; e = min(1, q / .82) ** 1.7; f = min(1, q / .4)
        g = keys(q, [(0, 0.0), (.25, .15), (.8, 1.0), (1, 1.0)])
        c = pose(lean=-10 * f + 6 * g, head=-14 * f + 8 * g, arm=(30 * f - 62 * g, 44 * f - 84 * g, 60 * f + 4 * g) if not axe else (-14 * f, -20 * f - 8 * g, -14 * f + 78 * g), shield=(8 * f - 60 * g, -10 * f, 10 * f + 8 * g), sink=22 * math.sin(math.pi * min(1, q * 1.2)), lay=g)
        out.append(settle(whole(c, cv, -86 * e, 14 * e, 0), cv, 1 + 2 * e))
    return [cv.done(c) for c in out], cv

# --- Bogenschütze: fertige Bewegungsbilder als Schlüsselbilder ----------------
AR = dict(parts={"leib": ([(0, 0), (320, 0), (320, 290), (196, 300), (150, 312), (70, 300), (0, 290)], []),
    "h1": ([(86, 270), (150, 270), (150, 338), (93, 346)], ["leib"]), "h2": ([(84, 322), (146, 328), (124, 390), (76, 390)], []), "h3": ([(48, 416), (60, 374), (118, 372), (146, 402), (142, 418)], []),
    "v1": ([(146, 270), (198, 270), (195, 342), (143, 338)], ["leib"]), "v2": ([(143, 326), (194, 328), (188, 390), (147, 390)], []), "v3": ([(142, 416), (146, 374), (192, 376), (232, 400), (230, 418)], [])},
    back=Leg(("h1", "h2", "h3"), (128, 272), (120, 330), (96, 384)), front=Leg(("v1", "v2", "v3"), (166, 272), (170, 330), (166, 386)))
KEYS = {"walk_0": (1.0, 145), "shoot_3": (1.0, 148), "shoot_0": (1.09, 150), "shoot_1": (1.155, 140), "shoot_2": (1.13, 160), "death_0": (1.03, 155), "death_1": (1.1, 160), "death_2": (1.24, 170), "death_3": (1.2, 170)}

KEEP = {"death_0": (165, 85, 240, 145), "death_1": (155, 128, 220, 195), "death_2": (195, 262, 280, 290), "death_3": (190, 320, 235, 365)}
STRING = {"walk_0": [(262, 103), (228, 236)], "shoot_3": [(272, 53), (212, 268)], "shoot_0": [(218, 16), (227, 261)], "shoot_1": [(186, 16), (112, 141), (230, 268)], "shoot_2": [(203, 18), (252, 264)], "death_0": [(303, 170), (236, 274)], "death_1": [(303, 258), (246, 350)], "death_2": [(303, 350), (222, 378)]}
def clean(path, k):
    """Heller Saum und weiße Reste zwischen den Gliedern stammen vom Freistellen und werden entfernt."""
    im = cv2.imread(path, cv2.IMREAD_UNCHANGED); hsv = cv2.cvtColor(im[..., :3], cv2.COLOR_BGR2HSV); al = im[..., 3]
    pale = ((hsv[..., 1] < 40) & (hsv[..., 2] > 205) & (al > 0)).astype(np.uint8); n, lab, st, _ = cv2.connectedComponentsWithStats(pale, connectivity=4)
    rim = cv2.dilate((al < 128).astype(np.uint8), np.ones((3, 3)), iterations=2) > 0
    for i in range(1, n):
        q = lab == i
        if st[i, 4] > 60 and st[i, 1] > 95 or (q & rim).sum() > st[i, 4] * .5: al = np.where(cv2.dilate(q.astype(np.uint8), np.ones((3, 3))) > 0, 0, al).astype(np.uint8)
    n = os.path.basename(path)[:-4]
    if n in KEEP: x0, y0, x1, y1 = KEEP[n]; al[y0:y1, x0:x1] = im[y0:y1, x0:x1, 3]
    if n in STRING:
        ln = np.zeros(al.shape, np.uint8); cv2.polylines(ln, [np.array(STRING[n], np.int32)], False, 255, 3, cv2.LINE_AA); w = (ln.astype(np.float32) / 255 * (al < 128))[..., None]
        im[..., :3] = (im[..., :3] * (1 - w) + np.array([150, 178, 196]) * w).astype(np.uint8); al = np.maximum(al, (w[..., 0] * 255).astype(np.uint8))
    im[..., 3] = al; t = os.path.join("/tmp", "claude_sauber.png"); cv2.imwrite(t, im); r = load(t, k, 1); os.remove(t); return r

def archer(team):
    cv = Canvas(300, 190, 150, 160); k0 = 64.0 / UNIT * SS / 393; im = {}
    def get(n, wide=1.0):
        if n not in im:
            q = clean(V + "bogen/%s.png" % n, k0 * KEYS[n][0]); im[n] = blue(q) if team == 0 else q
        return im[n]
    def still(n, dx=0.0, dy=0.0, deg=0.0, sy=1.0):
        q = get(n).copy(); q[..., :3] *= q[..., 3:]; k = k0 * KEYS[n][0]; c = cv.new(); o = cv.org((KEYS[n][1], 408), k)
        c = cv2.warpAffine(q, np.array([[1, 0, o[0] + dx * SS], [0, sy, o[1] + dy * SS + (1 - sy) * 408 * k]], np.float64), (c.shape[1], c.shape[0]), flags=cv2.INTER_LINEAR); return whole(c, cv, deg) if deg else c
    def mix(a, b, q): return a * (1 - q) + b * q
    def seq(t, table):
        """Hält jedes Schlüsselbild und blendet kurz ins nächste."""
        for (a, x), (b, y) in zip(table, table[1:]):
            if t < b: w = .10; return still(x) if t < b - w else mix(still(x), still(y), (t - b + w) / w)
        return still(table[-1][1])
    out = [still("shoot_3", sy=1 + .006 * math.sin(i / 10 * math.tau)) for i in range(10)]
    p = Puppet(get("walk_0"), k0, AR["parts"]); org = cv.org((145, 408), k0)
    for i in range(16):
        q = i / 16; c = cv.new(); b = -4 * math.cos(2 * q * math.tau); body = rot((145, 280), (145, 278 + b), 1.5 + .8 * math.sin(2 * q * math.tau)); m = {"leib": body}
        for leg, ph in ((AR["back"], q + .5), (AR["front"], q)):
            dx, dy, fa = step(ph, 52, 22); hp = at(body, (145 + (leg.h[0] - 145) * .5, 272)); m.update(leg.solve(hp, (140 + dx + (leg.h[0] - 145) * .2, 384 + dy), fa))
        for n in ("v1", "v2", "v3", "h1", "h2", "h3", "leib"): p.draw(c, n, m[n], org)
        out.append(c)
    for i in range(24): out.append(seq(i / 12 - 1, [(-1, "shoot_3"), (-.72, "shoot_0"), (-.42, "shoot_1"), (.02, "shoot_2"), (.42, "shoot_0"), (.8, "shoot_3")]))
    for i in range(6): e = math.sin(math.pi * (i + .5) / 6); out.append(still("shoot_3", dx=-3 * e, deg=-6 * e))
    for i in range(14): out.append(seq(i / 13, [(0, "death_0"), (.28, "death_1"), (.52, "death_2"), (.78, "death_3")]))
    return [cv.done(c) for c in out], cv

# --- Reiter ------------------------------------------------------------------
RI = dict(parts={
    "lanze": ([(302, 398), (312, 412), (380, 385), (470, 348), (700, 262), (845, 228), (880, 230), (975, 185), (970, 176), (862, 180), (838, 200), (560, 282), (440, 338)], ["hand"]),
    "hand": ([[(316, 260), (345, 222), (440, 250), (440, 285), (485, 312), (478, 345), (440, 352), (400, 332), (330, 312)], [(520, 280), (562, 274), (566, 305), (524, 312)]], []),
    "kopf": ([(585, 385), (600, 330), (700, 285), (742, 262), (806, 262), (812, 310), (865, 432), (845, 482), (800, 470), (775, 465), (722, 420), (716, 520), (690, 530), (640, 480)], []),
    "schweif": ([(0, 672), (40, 570), (180, 462), (240, 465), (235, 510), (190, 540), (170, 610), (70, 706)], []),
    "leib": ([(45, 312), (290, 60), (290, 40), (400, 5), (480, 25), (545, 125), (530, 200), (530, 300), (600, 345), (715, 460), (722, 580), (755, 625), (585, 685), (545, 690), (440, 660), (425, 715), (345, 690), (285, 690), (185, 650), (195, 560), (185, 490), (250, 455), (310, 440), (235, 430), (160, 412), (75, 385)], ["lanze", "hand", "kopf"]),
    "a1": ([(150, 600), (245, 600), (300, 660), (200, 710), (195, 760), (115, 770), (120, 700)], ["leib"]), "a2": ([(108, 730), (185, 735), (150, 800), (165, 865), (196, 905), (95, 910), (62, 850)], []),
    "b1": ([(240, 640), (390, 640), (350, 690), (310, 740), (345, 765), (290, 775), (230, 740)], ["leib"]), "b2": ([(262, 725), (320, 732), (385, 775), (400, 850), (385, 900), (325, 850), (330, 815), (270, 770)], []),
    "c1": ([(560, 620), (665, 620), (670, 760), (640, 790), (600, 740)], ["leib"]), "c2": ([(604, 740), (674, 745), (650, 800), (570, 855), (480, 880), (478, 860), (520, 815), (580, 800)], []),
    "d1": ([(640, 600), (760, 620), (795, 665), (785, 715), (735, 715), (735, 690), (650, 685)], ["leib"]), "d2": ([(738, 690), (793, 680), (775, 790), (730, 815), (680, 868), (672, 800), (735, 750)], [])})
def rider(team):
    tall = 104.0; u = UNIT * ZOOM; k = tall / u * SS / 895; im = load(V + "cavalry_red.png", k, 1)
    im[:, int(975 * k):][600 * im.shape[0] // 919:] = 0
    if team == 0: im = blue(im, only=[[(285, 90), (290, 40), (400, 3), (480, 20), (475, 62), (430, 60), (330, 100)], [(45, 320), (300, 215), (380, 165), (530, 180), (530, 330), (440, 380), (415, 460), (305, 440), (240, 430), (75, 388)], [(300, 435), (480, 470), (485, 550), (425, 715), (285, 690), (185, 648)], [(555, 520), (720, 560), (750, 625), (580, 690)]], never=[[(490, 130), (535, 130), (530, 200), (490, 200)], [(425, 300), (490, 300), (480, 350), (425, 345)]], k=k)
    p = Puppet(im, k, RI["parts"]); cv = Canvas(330, 230, 160, 196); org = cv.org((400, 900), k); mid = (440, 560)
    LEGS = {"a": ((205, 640), (150, 735)), "b": ((335, 670), (285, 745)), "c": ((625, 650), (645, 760)), "d": ((720, 640), (768, 700))}
    BASE = {"a": (120, 94), "b": (124, 59), "c": (80, 144), "d": (51, 115)}      # Richtung von Ober- und Unterbein in der Vorlage
    def pose(pitch=0.0, bob=0.0, legs=None, neck=0.0, lance=0.0, push=0.0, tail=0.0, fall=False):
        c = cv.new(); b = rot(mid, (mid[0], mid[1] + bob), pitch); m = {"leib": b, "kopf": b @ rot((640, 460), (640, 460), neck), "schweif": b @ rot((215, 490), (215, 490), tail)}
        m["hand"] = b @ rot((400, 260), (400 + push * .8, 260), lance * .25); m["lanze"] = b @ rot((455, 330), (455 + push, 330 + lance * .3), lance)
        for n, (h, kn) in LEGS.items():
            a1 = legs[n][0] - BASE[n][0]; a2 = legs[n][1] - BASE[n][1] - a1; up = b @ rot(h, h, a1); m[n + "1"] = up; m[n + "2"] = up @ rot(kn, kn, a2)
        for n in (("b2", "b1", "c2", "c1", "a2", "a1", "d2", "d1", "schweif") if fall else ("b2", "b1", "c2", "c1", "schweif", "a2", "a1", "d2", "d1")) + ("kopf", "leib", "lanze", "hand"): p.draw(c, n, m[n], org)
        return c
    # Stand: alle vier Beine senkrecht
    stand = {"a": (120, 90), "b": (122, 88), "c": (108, 86), "d": (84, 92)}
    out = []
    for i in range(10): s = math.sin(i / 10 * math.tau); out.append(settle(pose(pitch=.4 * s, legs=stand, neck=2.0 * s + 2, lance=-4 + 1.0 * s, tail=5 * s), cv))
    for i in range(16):
        q = i / 16 * math.tau; L = {}
        for n, ph in (("a", 0.0), ("b", .8), ("c", 3.3), ("d", 4.1)):
            si, up = math.sin(q + ph), max(0.0, -math.cos(q + ph)); L[n] = (116 + 27 * si, 92 + 26 * si + 46 * up) if n in "ab" else (80 + 32 * si, 88 + 24 * si + 78 * up)
        c = pose(pitch=2.2 * math.sin(q + .6), bob=-10 + 11 * math.sin(q + 2.0), legs=L, neck=-4 * math.sin(q + .6), lance=1.6 * math.sin(q + 1.2) - 2, tail=9 * math.sin(q))
        rows = np.where(c[..., 3].max(1) > .4)[0]; low = max(0, rows[-1] - (cv.fy + 1) * SS)
        out.append(cv2.warpAffine(c, np.array([[1, 0, 0], [0, 1, -low]], np.float64), (c.shape[1], c.shape[0])))
    for i in range(16):
        t = i / 8 - 1; la, pu, pi = keys(t, [(-1, (-4, 0, 0)), (-.3, (14, -46, -3)), (0, (17, 78, 3)), (.3, (16, 70, 3)), (1, (-4, 0, 0))])
        out.append(settle(pose(pitch=pi, legs=stand, neck=2 - pi, lance=la, push=pu, tail=6 * math.sin(t * 3)), cv))
    for i in range(6): e = math.sin(math.pi * (i + .5) / 6); out.append(settle(pose(pitch=-5 * e, legs=stand, neck=-9 * e + 2, lance=-4 - 8 * e, tail=12 * e), cv))
    for i in range(14):
        q = i / 13; e = min(1, q / .8) ** 1.6; L = {n: (a + d * e, b2 + g * e) for (n, (a, b2)), d, g in zip(stand.items(), (-62, -66, -76, -58), (66, 70, 74, 70))}
        c = pose(pitch=9 * e, legs=L, neck=26 * e, lance=-4 + 30 * e, push=30 * e, tail=-20 * e, fall=True); c = whole(c, cv, 7 * e, 0, 0, 1 - .16 * e); out.append(settle(c, cv, 1 + 2 * e))
    return [cv.done(c) for c in out], cv

# --- Katapult ----------------------------------------------------------------
KA = dict(parts={
    "arm": ([(560, 150), (700, 92), (720, 30), (770, 15), (800, 2), (890, 60), (890, 120), (850, 160), (760, 168), (705, 150), (560, 205), (525, 200), (525, 150)], []),
    "stein": ([(752, 60), (780, 12), (830, 5), (872, 25), (890, 60), (890, 110), (850, 138), (800, 138), (757, 110)], []),
    "rad1": ([[(278 + 122 * math.cos(a / 24 * math.tau), 550 + 122 * math.sin(a / 24 * math.tau)) for a in range(24)]], []),
    "rad2": ([[(765 + 122 * math.cos(a / 24 * math.tau), 550 + 134 * math.sin(a / 24 * math.tau)) for a in range(24)]], []),
    "m1": ([(130, 265), (180, 200), (235, 220), (235, 300), (232, 340), (345, 400), (345, 440), (300, 435), (190, 398), (190, 495), (20, 500), (70, 390), (90, 310)], []),
    "m1b": ([(75, 480), (180, 480), (175, 560), (150, 612), (165, 690), (35, 692), (60, 610), (72, 550)], ["m1"]), "m1a": ([(60, 480), (130, 480), (100, 560), (60, 600), (50, 680), (2, 680), (20, 570)], ["m1", "m1b"]),
    "m2": ([(820, 440), (870, 370), (920, 325), (985, 345), (985, 420), (960, 470), (1006, 490), (1000, 570), (950, 572), (900, 510)], []),
    "m2b": ([(880, 500), (950, 500), (965, 600), (1000, 650), (1000, 682), (905, 682), (910, 600), (880, 560)], ["m2"]),
    "wagen": ([(337, 151), (415, 145), (510, 137), (590, 145), (590, 238), (574, 243), (692, 412), (765, 415), (765, 572), (500, 578), (500, 628), (380, 632), (290, 572), (290, 384), (384, 243), (337, 240)], ["arm", "rad1", "rad2", "m1", "m2", "seil"]),
    "seil": ([(596, 420), (668, 150), (704, 150), (625, 420)], [])})
def catapult(team):
    u = UNIT * ZOOM; k = 119.0 / u * SS / 1000; im = load(V + "catapult_red.png", k, 1)
    if team == 0: im = blue(im, only=[[(20, 510), (85, 400), (85, 310), (130, 262), (195, 275), (240, 340), (190, 410), (185, 500)], [(815, 440), (870, 368), (940, 355), (960, 400), (930, 440), (880, 450), (905, 500), (890, 590), (860, 520)]], k=k)
    P0 = dict(KA["parts"]); p = Puppet(im, k, P0); cv = Canvas(380, 220, 190, 184); org = cv.org((500, 684), k)
    flip = np.array([[-1, 0, 1000], [0, 1, 0], [0, 0, 1.]]); pv = (460, 195)     # Wurfarm zeigt gespannt nach hinten
    def arm(c, deg, stone=True):
        m = rot(pv, pv, deg) @ flip; p.draw(c, "arm" if stone else "arm_leer", m, org)
    # Arm ohne Stein: Schale von innen, dunkel ausgemalt
    q = p.parts["arm"].copy(); ms = mask(q.shape, KA["parts"]["stein"][0], k); bowl = mask(q.shape, [(750, 60), (770, 108), (820, 128), (868, 112), (868, 126), (820, 146), (752, 130), (738, 80)], k)[..., None]
    q *= 1 - ms[..., None]; q = q * (1 - bowl) + np.dstack([np.full(ms.shape, v, np.float32) for v in (.07, .12, .20, 1)]) * bowl; p.parts["arm_leer"] = q.astype(np.float32)
    def wheels(c, way, only=None, off=None, turn=0):
        for n, ce in (("rad1", (278, 550)), ("rad2", (765, 550))):
            to = (off or {}).get(n, ce); p.draw(c, n, rot(ce, to, way), org)
    def crew(c, q=None, fall=0.0):
        for legs, body, foot, a in ((("m1a", "m1b"), "m1", (100, 684), (110, 480)), (("m2b",), "m2", (950, 680), (915, 505))):
            f = rot(foot, foot, (-78 if body == "m1" else 80) * fall)
            for i, n in enumerate(legs): s = 0 if q is None else 13 * math.sin(q * math.tau + i * math.pi); p.draw(c, n, f @ rot(a, a, s), org)
            if body == "m2" and q is not None: p.draw(c, "m2b", f @ rot(a, (a[0] - 6, a[1]), -13 * math.sin(q * math.tau)), org)
            p.draw(c, body, f @ rot(a, (a[0], a[1] + (0 if q is None else 2.5 * math.cos(2 * q * math.tau))), 0), org)
    def body(deg, stone, jolt=0.0):
        c = cv.new(); arm(c, deg, stone); p.draw(c, "wagen", rot((500, 600), (500 + jolt, 600), jolt * .12), org); return c
    LOAD, STOP = -4, 118
    out = [body(LOAD + .5 * math.sin(i / 10 * math.tau), True) for i in range(10)]
    out += [body(LOAD + (STOP - LOAD) * ((i + 1) / 4.4) ** 1.8, i < 3) for i in range(4)]
    out += [body(STOP - 9 * math.sin(i * 1.4), False, 7 * math.cos(i * 1.5) * (1 - i / 4)) for i in range(4)]
    out += [body(STOP + (LOAD - STOP) * keys(i / 13, [(0, 0.), (1, 1.)]), False) for i in range(14)]
    for i in range(6):
        q = (i + 1) / 6; c = body(LOAD, i == 5)
        if i < 5: m = rot(pv, pv, LOAD) @ flip; p.draw(c, "stein", rot((0, 0), (-70 * (1 - q), 150 * (1 - q) ** 1.5), 0) @ m @ rot((820, 70), (820, 70), 120 * (1 - q)), org)
        out.append(c)
    for i in range(14):
        q = i / 13; e = min(1, q / .75) ** 1.8; c = cv.new(); p.draw(c, "arm", rot((500, 300), (500 - 90 * e, 300 + 300 * e), -44 * e) @ rot(pv, pv, LOAD) @ flip, org)
        w = cv.new(); p.draw(w, "wagen", rot((500, 620), (500, 620 + 26 * e), 7 * e), org); w = whole(w, cv, 0, 0, 0, 1 - .52 * e); c = c * (1 - w[..., 3:]) + w
        wheels(c, 60 * e, off={"rad1": (278 - 70 * e, 550), "rad2": (765 + 60 * e, 550)}); crew(c, None, min(1, q / .6) ** 1.5); out.append(settle(c, cv, 1 + 2 * e))
    for i in range(16): c = cv.new(); crew(c, i / 16); wheels(c, 90 * i / 16); out.append(c)
    return [cv.done(c) for c in out], cv

# --- Bögen packen --------------------------------------------------------------
def pack(ims, cv, name, data):
    from PIL import Image
    W, PAD, L = 1024, 4, []
    for q in ims:
        a = np.maximum(q[..., 3:], 1e-4); s = np.dstack([np.clip(q[..., :3] / a, 0, 1)[..., ::-1], np.clip(q[..., 3], 0, 1)]); s = Image.fromarray((s * 255 + .5).astype(np.uint8), "RGBA")
        b = s.getchannel("A").point(lambda v: 255 if v > 5 else 0).getbbox(); assert b[0] > 0 and b[1] > 0 and b[2] < s.width and b[3] < s.height, (name, len(L), b, s.size); L.append((s.crop(b), b))
    x = y = h = 0; pos = [None] * len(L)
    for i in sorted(range(len(L)), key=lambda i: -L[i][0].height):
        im = L[i][0]
        if x + im.width + PAD > W: x, y, h = 0, y + h + PAD, 0
        pos[i] = (x, y); x += im.width + PAD; h = max(h, im.height)
    t = Image.new("RGBA", (W, (y + h + 3) // 4 * 4))
    for (im, _), q in zip(L, pos): t.paste(im, q)
    t.save(R + "/assets/hd/%s.png" % name); data[name] = [[q[0], q[1], im.width, im.height, b[0] - cv.fx, b[1] - cv.fy] for (im, b), q in zip(L, pos)]; print(name, t.size, len(L))

MAKE = {"schwert": lambda t: fighter(SW, t), "axt": lambda t: fighter(AX, t), "bogen": archer, "reiter": rider, "katapult": catapult}
if __name__ == "__main__":
    a = sys.argv[1:]; probe = a[a.index("--probe") + 1] if "--probe" in a else None; todo = [n for n in a if n in MAKE] or list(MAKE)
    for n in todo:
        for t in ((1,) if probe else (0, 1)):
            ims, cv = MAKE[n](t)
            if probe:
                C = 10; H, Wd = ims[0].shape[:2]; o = np.full((-(-len(ims) // C) * H, C * Wd, 3), .52, np.float32)
                for i, q in enumerate(ims): y, x = i // C * H, i % C * Wd; o[y:y + H, x:x + Wd] = o[y:y + H, x:x + Wd] * (1 - q[..., 3:]) + q[..., :3]; cv2.line(o, (x, y + cv.fy), (x + Wd, y + cv.fy), (.3, .3, .3), 1)
                cv2.imwrite(f"{probe}/p_{n}.png", np.clip(o * 255, 0, 255).astype(np.uint8))
            else:
                js = R + "/data/figuren.json"; data = json.load(open(js)); data.pop("_klein", None)
                for v in (1, 2): data.pop(f"{n}_{t}_{v}", None)
                pack(ims, cv, f"{n}_{t}_0", data); json.dump(data, open(js, "w"), separators=(",", ":"))
