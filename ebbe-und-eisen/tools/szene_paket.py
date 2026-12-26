"""Baut aus tools/vorlagen/paket Hintergrund, Burgen, Balliste und Knöpfe für Rotfels.
Aufruf: python tools/szene_paket.py <zielordner, z. B. assets/hd>   (braucht numpy und opencv)
Lage im Spiel: 1 Bildpunkt der Vorlage = 1 Spieleinheit, x_spiel = x - 212, y_spiel = y - 158."""
import sys, os, math, glob, numpy as np, cv2
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from puppe import mask, blue
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."); V = R + "/tools/vorlagen/paket/"; Z = sys.argv[1]
OLD = R + "/tools/vorlagen/paket/geruest/"
def rd(f): return cv2.imread(f, cv2.IMREAD_UNCHANGED).astype(np.float32) / 255
def wr(n, im): cv2.imwrite(f"{Z}/{n}.png", (np.clip(im, 0, 1) * 255 + .5).astype(np.uint8)); print(n, im.shape[1], im.shape[0])
def soft(m, r): return cv2.GaussianBlur(m, (0, 0), r) if r else m
def lay(dst, src, m): dst[...] = dst * (1 - m[..., None]) + src * m[..., None]
def up(im, k, sharp=.5):
    q = cv2.resize(im, None, fx=k, fy=k, interpolation=cv2.INTER_CUBIC); return np.clip(q + (q - cv2.GaussianBlur(q, (0, 0), 1.4)) * sharp, 0, 1)
P = rd(V + "background_source_16x9.png")[..., :3]; H, W = P.shape[:2]

def scene():
    b = P.copy()
    def shifted(d): q = np.roll(P, -d, 1); return q
    # Burgen entfernen: Himmel und Berge aus der Bildmitte einsetzen, unten entlang der Felsen
    red = mask(b.shape, [(30, 318), (440, 318), (440, 660), (412, 660), (370, 662), (345, 642), (325, 648), (305, 628), (275, 630), (250, 652), (215, 642), (180, 657), (60, 652), (52, 560), (40, 440)], 1)
    blu = mask(b.shape, [(1262, 318), (1660, 318), (1660, 652), (1535, 652), (1500, 652), (1470, 647), (1440, 657), (1425, 627), (1400, 630), (1385, 652), (1360, 667), (1350, 642), (1310, 639), (1290, 649), (1272, 655)], 1)
    for m, d in ((red, 460), (blu, -470)):
        wide = m.copy(); wide[600:] = m[600]; ramp = np.clip((np.arange(H) - 560) / 40, 0, 1)[:, None]; lay(b, shifted(d), soft(wide, 14) * (soft(m, 1.5) * ramp + 1 - ramp))      # seitlich weich, unten scharf an den Felsen
    # Wrack links durch Felsen ersetzen
    r = P[612:708, 190:318][:, ::-1]; m = np.zeros((H, W), np.float32); m[628:700, 66:180] = 1; t = b.copy(); t[612:708, 60:188] = r; lay(b, t, soft(m, 5))
    # Himmel nach oben verlängern, Brücke durchhängen lassen wie die Lauflinie (tide.gd)
    T = 210; b = cv2.copyMakeBorder(b, T, 0, 0, 0, cv2.BORDER_REFLECT_101); x0, x1 = 122, 1582; K = 1.5
    ys, xs = np.mgrid[0:int((H + T) * K), 0:int((x1 - x0) * K)].astype(np.float32); sx = xs / K + x0; sy = ys / K; xw = sx - 212
    sag = np.where((xw > 250) & (xw < 1030), 26 * np.sin(np.pi * (xw - 250) / 780), 0); q = np.clip((sy - T - 600) / 90, 0, 1); sy2 = sy - sag * q * q * (3 - 2 * q)
    o = cv2.remap(b, sx, sy2.astype(np.float32), cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE); o = np.clip(o + (o - cv2.GaussianBlur(o, (0, 0), 1.3)) * .5, 0, 1)
    wr("hintergrund", o)
    # Klippen und Pfeiler noch einmal freigestellt: sie stehen vor bzw. im Wasser
    A = np.zeros((H + T, W), np.float32)
    for q in ([(100, 742), (478, 742), (500, 790), (520, 850), (552, 945), (100, 945)], [(1206, 742), (1190, 800), (1165, 860), (1132, 945), (1672, 945), (1672, 742)]): A = np.maximum(A, mask(A.shape, [(x, y + T) for x, y in q], 1))
    A = soft(A, 2); fade = np.clip((860 - (np.arange(H + T) - T)) / 95, 0, 1)[:, None] ** 1.3; pier = np.zeros_like(A)
    for a, c in ((594, 658), (795, 875), (988, 1072)): pier[T + 740:, a:c] = 1
    A = np.maximum(A, soft(pier, 1.2) * fade); al = cv2.remap(A, sx, sy2.astype(np.float32), cv2.INTER_LINEAR)
    y0 = int((T + 740) * K); wr("vorn", np.dstack([o, al])[y0:])

# --- Burgen ------------------------------------------------------------------
KB = 3.2; OX, OY = 130, 235          # Bildpunkte je Spieleinheit, Bodenmitte (wie tools/blender/burg.py)
def cut(x0, y0, x1, y1): return P[y0:y1, x0:x1].copy()
def fit(im, w, h): return cv2.resize(im, (int(round(w * KB)), int(round(h * KB))), interpolation=cv2.INTER_CUBIC if im.shape[1] < w * KB else cv2.INTER_AREA)
class Castle:
    def __init__(s): s.c = np.zeros((832, 832, 4), np.float32)
    def put(s, im, x, y, m=None):
        """x, y in Spieleinheiten relativ zur Bodenmitte (y nach unten)"""
        i, j = int(round((x + OX) * KB)), int(round((y + OY) * KB)); h, w = im.shape[:2]; a = np.ones((h, w), np.float32) if m is None else m
        if im.shape[2] == 4: a = a * im[..., 3]
        d = s.c[j:j + h, i:i + w]; h, w = d.shape[:2]; a = a[:h, :w, None]; d[..., :3] = d[..., :3] * (1 - a) + im[:h, :w, :3] * a; d[..., 3:] = np.maximum(d[..., 3:], a)
def crisp(im, n=.05, seed=1):
    g = np.random.default_rng(seed).normal(0, 1, im.shape[:2]).astype(np.float32); g = cv2.GaussianBlur(g, (0, 0), .9) * 1.8
    q = im.copy(); q[..., :3] = np.clip(im[..., :3] + (im[..., :3] - cv2.GaussianBlur(im[..., :3], (0, 0), 2.2)) * .9 + (g * n)[..., None] * (.35 + im[..., :3]), 0, 1); return q
def to_red(im):
    h = cv2.cvtColor(im, cv2.COLOR_BGR2HSV); w = np.clip((h[..., 1] - .42) / .15, 0, 1) * (np.abs(h[..., 0] - 218) < 28); q = np.dstack([np.full_like(h[..., 0], 2), np.clip(h[..., 1] * .98, 0, .9), h[..., 2] * .92]).astype(np.float32); w = w[..., None].astype(np.float32); return im * (1 - w) + cv2.cvtColor(q, cv2.COLOR_HSV2BGR) * w
def gate(w, h):
    """Torbogen mit Fallgitter, w × h Spieleinheiten"""
    gw, gh = int(w * KB), int(h * KB); q = np.zeros((gh, gw, 4), np.float32); yy, xx = np.mgrid[0:gh, 0:gw].astype(np.float32); cx = gw / 2; r = gw / 2 - 1
    def arch(ra): return ((np.hypot(xx - cx, yy - r) < ra) & (yy <= r)) | ((np.abs(xx - cx) < ra) & (yy > r))
    out, inn = arch(r), arch(r * .76); st = cv2.resize(cut(1560, 588, 1612, 638), (gw, gh), interpolation=cv2.INTER_CUBIC) * 1.05
    ang = np.degrees(np.arctan2(r - yy, xx - cx)); joint = np.where(yy < r, np.abs((ang % 20) - 10) > 9.0, (yy % 26) < 2.0); q[..., :3] = st * np.where(joint, .45, 1.0)[..., None]
    d = np.zeros((gh, gw, 3), np.float32); d[:] = (.045, .045, .05); d += np.clip((yy / gh - .55), 0, 1)[..., None] * np.array([.02, .05, .10], np.float32)
    for v in np.arange(cx % 13, gw, 13): b = np.abs(xx - v) < 2.1; d[b] = (.17, .18, .20); d[np.abs(xx - v + 1) < .8] = (.34, .35, .37)
    for v in np.arange(8, gh - 6, 16): d[np.abs(yy - v) < 1.8] = (.15, .16, .18)
    q[..., :3] = np.where(inn[..., None], d, q[..., :3]); q[..., :3] *= np.where(arch(r * .84) & ~inn, .6, 1)[..., None]; q[..., 3] = out; q[..., 3] = cv2.GaussianBlur(q[..., 3], (3, 3), 0); return q
def ell(h, w, p=2.6, s=.16):
    y, x = np.mgrid[-1:1:h * 1j, -1:1:w * 1j]; return np.clip((1 - (np.abs(x) ** p + np.abs(y) ** p)) / s, 0, 1).astype(np.float32)

def castle(team, st):
    c = Castle(); tint = (lambda q: q) if team == "blau" else to_red; dark = [1.0, .90, .66][st]
    # Palas: Wehrmauer mit Banner, hinter den Zinnen das Dach
    c.put(fit(tint(cut(1466, 436, 1530, 478)), 96, 30), -118, -137.5); rear = fit(tint(cut(1412, 517, 1508, 655)), 96, 138)
    hs = cv2.cvtColor(rear, cv2.COLOR_BGR2HSV); m = np.ones(rear.shape[:2], np.float32); hh = int(11 * KB); m[:hh] = np.clip((hs[:hh, :, 2] - .27) / .10, 0, 1); m = np.maximum(cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((9, 9))), 0); c.put(rear, -118, -138, m)
    # Bergfried: Zinnenkranz, Schaft mit Fenster, darunter weiterer Schaft
    c.put(fit(tint(cut(1450, 446, 1520, 470)), 66, 24), -30, -217.5)
    c.put(fit(cut(1548, 548, 1630, 640), 66, 76), -30, -76); c.put(fit(cut(1548, 482, 1630, 612), 66, 116), -30, -190)
    seam = fit(cut(1548, 560, 1630, 590), 66, 24); g = np.clip(np.minimum(np.arange(seam.shape[0]), np.arange(seam.shape[0])[::-1]) / 24, 0, 1)[:, None] * np.ones((1, seam.shape[1])); c.put(seam, -30, -88, g.astype(np.float32))
    crown = fit(cut(1535, 448, 1640, 488), 66, 33); hs = cv2.cvtColor(crown, cv2.COLOR_BGR2HSV); m = np.ones(crown.shape[:2], np.float32); hh = int(11 * KB); m[:hh] = np.clip((hs[:hh, :, 2] - .27) / .10, 0, 1); m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((7, 7)))
    lo = int(26 * KB); m[lo:] *= np.linspace(1, 0, m.shape[0] - lo)[:, None]; c.put(crown, -30, -218, m)
    # Torhaus
    a = cut(1388, 517, 1427, 581); wall = np.concatenate([a, a[:, ::-1], a, a[:, ::-1]], 1)[:, :138]; g = fit(wall, 138, 64); c.put(g, -22, -64); c.put(gate(46, 50), 53, -50)
    for x in (-22, 36): w = int(5 * KB); sh = np.tile(np.linspace(.55, 0, w, dtype=np.float32), (int(64 * KB), 1)); c.put(np.zeros((sh.shape[0], w, 3), np.float32), x if x > 0 else -30, -64, sh * (x > 0))
    # Holzgerüst mit Geschützplattform aus der bisherigen Burg
    k = rd(OLD + f"geruest_{team}_{st}.png"); c.put(k, 44, -168)
    # Schäden
    hole = cut(312, 580, 364, 646); burst = cut(1288, 568, 1348, 652)
    def dmg(im, x, y, w, h, flip=False): q = fit(im[:, ::-1] if flip else im, w, h); c.put(q, x, y, ell(*q.shape[:2]))
    if st >= 1: dmg(hole, -112, -92, 34, 43); dmg(hole, 0, -150, 30, 38, True)
    if st == 2:
        dmg(burst, -66, -70, 38, 56); dmg(hole, -26, -92, 32, 40); dmg(hole, 2, -206, 26, 32)
        dmg(hole, -84, -124, 30, 36, True)
    # Felsbrocken am Fuß
    rk = cut(1290, 646, 1384, 704); rk = np.concatenate([rk, rk[:, ::-1], rk], 1)[:, :250]; q = fit(rk, 250, 40); h, w = q.shape[:2]; xs = np.arange(w); edge = 34 + 14 * np.sin(xs * .021) + 10 * np.sin(xs * .057 + 1) + 7 * np.sin(xs * .13)
    m = np.clip((np.arange(h)[:, None] - edge[None] * .9) / 9, 0, 1) * np.clip((h - np.arange(h))[:, None] / 14, 0, 1) * np.clip(np.minimum(xs, xs[::-1])[None] / 10, 0, 1); c.put(q, -125, -22, m.astype(np.float32))
    lim = int((OY - 1) * KB); c.c[:lim, :int((OX - 119) * KB), 3] = 0; c.c[:lim, int((OX + 117) * KB):, 3] = np.where(np.arange(lim)[:, None] < (OY - 100) * KB, c.c[:lim, int((OX + 117) * KB):, 3], 0)     # Felsen nicht über die Trefferfläche hinaus
    im = crisp(c.c, seed=st + 1); im[..., :3] *= dark
    if st: s = cv2.GaussianBlur(np.random.default_rng(7 + st).random((26, 26)).astype(np.float32), (0, 0), 1.6); s = cv2.resize(s, (832, 832), interpolation=cv2.INTER_CUBIC); im[..., :3] *= 1 - np.clip((s - .47) * [0, 3, 6][st], 0, .55)[..., None]
    wr(f"burg_{team}_{st}", im)
def ruin(team):
    q = rd(OLD + f"ruine_{team}.png"); g = q[..., :3].mean(2, keepdims=True); q[..., :3] = q[..., :3] * .35 + g * np.array([1.02, 1.0, .96], np.float32) * .65; wr(f"burg_{team}_3", q)

# --- Balliste ------------------------------------------------------------------
def ballista():
    q = rd(V + "ballista_blue.png")[:, ::-1].copy(); k = .36
    mv = mask(q.shape, [(40, 185), (180, 180), (300, 205), (590, 0), (740, 0), (910, 190), (1172, 245), (1172, 312), (905, 390), (730, 590), (615, 580), (625, 505), (520, 425), (300, 415), (290, 490), (60, 492)], 1); a = q.copy(); a[..., 3] *= mv
    rgb = (q[..., :3] * 255).astype(np.uint8); hole = np.zeros(q.shape[:2], np.uint8); cv2.line(hole, (380, 295), (660, 530), 1, 34); hole[mv > .5] = 1; hole[q[..., 3] < .5] = 1
    f = np.dstack([cv2.inpaint(rgb, hole, 5, cv2.INPAINT_TELEA).astype(np.float32) / 255, q[..., 3]]); poly = mask(q.shape, [(415, 400), (560, 400), (570, 480), (690, 610), (740, 640), (740, 710), (170, 710), (170, 640), (300, 590), (410, 490)], 1); f[..., 3] = np.where(hole > 0, 1, f[..., 3]) * poly
    e = a.copy(); s = np.zeros(q.shape[:2], np.uint8); s[258:296, 325:1172] = 1; s[225:325, 995:1172] = 1; er = np.roll(a[..., :3], -64, 0) * .55; e[..., :3] = np.where(s[..., None] > 0, er, a[..., :3]); e[..., 3][:, 985:][s[:, 985:] > 0] = 0
    def small(im, fx, fy): p = im.copy(); p[..., :3] *= p[..., 3:]; p = cv2.resize(p, None, fx=fx, fy=fy, interpolation=cv2.INTER_AREA); p[..., :3] /= np.maximum(p[..., 3:], 1e-4); return p
    wr("balliste_1", small(a, k, k)); wr("balliste_0", small(e, k, k)); wr("balliste_fuss", small(f[400:710, 170:740], k, k * .62))

# --- Knöpfe ----------------------------------------------------------------------
ICON = {"bolzen": "standard_arrow", "harpune": "ballista", "brandpfeil": "fire_arrow", "faecher": "arrow_volley", "glutampel": "fireball", "muehlstein": "boulder", "donnerfass": "bomb", "maurer": "healing_arrow", "katapult": "catapult", "bogen": "crossbow", "reiter": "cavalry", "axt": "battle_axe", "schwert": "crossed_swords", "mauern": "lion_shield", "helm": "knight_helm"}
def icons():
    def circle(q):
        """Mittelpunkt und Halbmesser des goldenen Reifs"""
        h = cv2.cvtColor(q[..., :3], cv2.COLOR_BGR2HSV); g = ((h[..., 0] > 28) & (h[..., 0] < 62) & (h[..., 1] > .45) & (h[..., 2] > .35) & (q[..., 3] > .5)); best = (0,)
        ys, xs = np.nonzero(g)
        for cy in np.arange(116, 141, 1.5):
            for cx in np.arange(110, 143, 1.5):
                n = np.histogram(np.hypot(xs - cx, ys - cy), bins=40, range=(80, 140))[0]; v = np.sort(n)[-9:].sum() - n[:12].sum()
                if v > best[0]: best = (v, cx, cy)
        r = np.hypot(xs - best[1], ys - best[2]); return best[1], best[2], np.percentile(r[r > 95], 3)
    ring = rd(V + "symbole/boulder.png"); cx, cy, rin = circle(ring); N = 256
    yy, xx = np.mgrid[0:N, 0:N].astype(np.float32); d = np.hypot(xx - 127.5, yy - 127.5) / 127.5
    def center(q, x, y, s): return cv2.warpAffine(q, np.array([[s, 0, 127.5 - x * s], [0, s, 127.5 - y * s]], np.float64), (N, N), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_CONSTANT)
    IN = .80; g = center(ring, cx, cy, IN * 127.5 / rin); a = np.clip((d - IN) / .02, 0, 1) * np.clip((1.0 - d) / .012, 0, 1); g[..., 3] = np.where((d > IN) & (g[..., 3] < .5), 0, 1) * a; wr("ring_bereit", g)
    s = g.copy(); l = s[..., :3].mean(2); s[..., :3] = np.dstack([l * 1.0, l * .98, l * .96]) * .95 + .05; wr("ring_laden", s)
    for n, f in ICON.items():
        q = rd(V + f"symbole/{f}.png"); x, y, r = circle(q); print(f, round(x, 1), round(y, 1), round(r, 1), end=" "); q = center(q, x, y, .805 * 127.5 / r); q[..., 3] = np.clip((.83 - d) / .02, 0, 1); q[..., :3] = np.where(q[..., 3:] > 0, q[..., :3], 0); wr("symbol_" + n, q)
if __name__ == "__main__":
    scene(); [castle(t, s) for t in ("blau", "rot") for s in range(3)]; [ruin(t) for t in ("blau", "rot")]; ballista(); icons()
