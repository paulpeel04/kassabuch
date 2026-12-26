"""Zeichnet die Werkstatt: Holztafel mit vergoldetem Rankenrahmen, Steintafeln und vier fehlende Sinnbilder.
Alles eigene Zeichnung; der Löwe in den Ecken stammt von der Fahne des Bannerträgers. Aufruf: python tools/werkstatt.py <zielordner>"""
import sys, os, math, numpy as np, cv2
Z = sys.argv[1]; HERE = os.path.dirname(os.path.abspath(__file__)); V = HERE + "/vorlagen/paket/"; W, H = 1500, 1000; rng = np.random.default_rng(3)
def blur(a, r): return cv2.GaussianBlur(a.astype(np.float32), (0, 0), r)
def noise(w, h, sx, sy, seed): return cv2.resize(np.random.default_rng(seed).random((max(2, int(h / sy)), max(2, int(w / sx)))).astype(np.float32), (w, h), interpolation=cv2.INTER_CUBIC)
def wr(n, im): cv2.imwrite(f"{Z}/{n}.png", (np.clip(im, 0, 1) * 255 + .5).astype(np.uint8)); print(n, im.shape)
def gold(m, r=2.4, seed=1):
    """Relief aus einer Maske, Licht von links oben; liefert Farbe"""
    h = blur(m, r) + .5 * blur(m, r * 2.2); gx, gy = cv2.Sobel(h, cv2.CV_32F, 1, 0), cv2.Sobel(h, cv2.CV_32F, 0, 1); l = .50 + (gx * .55 + gy * .8) * 1.5 + (noise(m.shape[1], m.shape[0], 5, 5, seed) - .5) * .16; l = np.clip(l, 0, 1.15)[..., None]
    lo, mi, hi = (np.array(v, np.float32) / 255 for v in ((14, 30, 62), (46, 112, 178), (170, 226, 255))); return np.where(l < .55, lo + (mi - lo) * l / .55, mi + (hi - mi) * np.clip((l - .55) / .5, 0, 1))
def lay(c, col, m): c[...] = c * (1 - m[..., None]) + col * m[..., None]
def stroke(m, pts, w): cv2.polylines(m, [np.round(np.array(pts) * 16).astype(np.int32)], False, 1.0, max(1, int(round(w))), cv2.LINE_AA, 4)
def spiral(cx, cy, r, turns, start, side, n=60): return [(cx + r * (1 - .82 * t) * math.cos(start + side * turns * math.tau * t), cy + r * (1 - .82 * t) * math.sin(start + side * turns * math.tau * t)) for t in np.linspace(0, 1, n)]

def panel():
    c = np.zeros((H, W, 3), np.float32); xs = 0; k = 0
    while xs < W:
        w = int(rng.integers(92, 150)); g = .5 * noise(w, H, 5, 260, 10 + k) + .3 * noise(w, H, 2.2, 120, 50 + k) + .2 * noise(w, H, 14, 60, 90 + k); t = .40 + .55 * g + rng.uniform(-.07, .07)
        e = np.minimum(np.arange(w), np.arange(w)[::-1]); t = t * np.clip(.30 + e / 5, 0, 1)[None]; q = np.dstack([t * .075, t * .085, t * .44]); w2 = min(w, W - xs); c[:, xs:xs + w2] = q[:, :w2]; xs += w; k += 1
    yy, xx = np.mgrid[0:H, 0:W]; d = np.hypot((xx - W / 2) / (W * .56), (yy - H * .45) / (H * .62)); c *= np.clip(1.25 - d ** 2 * .95, .10, 1.2)[..., None]
    fr = 58; edge = np.minimum(np.minimum(xx, W - 1 - xx), np.minimum(yy, H - 1 - yy)); band = np.clip((fr - edge) / 2, 0, 1).astype(np.float32); lay(c, np.array((.030, .035, .05), np.float32) * (1 + noise(W, H, 3, 3, 5))[..., None], band)
    m = np.zeros((H, W), np.float32)
    for o, w in ((7, 5), (fr - 5, 5)): cv2.rectangle(m, (o, o), (W - 1 - o, H - 1 - o), 1.0, w, cv2.LINE_AA)
    def run(length, put):
        n = int(round((length - 2 * fr) / 44)); s = (length - 2 * fr) / n
        for i in range(n):
            u = fr + (i + .5) * s; f = 1 if i % 2 else -1
            for p, w in ((spiral(u, 29 + f * 3, 15, .95, math.pi * (0 if f > 0 else 1), f), 4), ([(u - s * .5, 29 - f * 9), (u - s * .2, 29 - f * 15), (u + s * .2, 29 + f * 15), (u + s * .5, 29 + f * 9)], 3.4)): stroke(m, [put(*q) for q in p], w)
            cv2.circle(m, tuple(int(v) for v in put(u + s * .5, 29)), 4, 1.0, -1, cv2.LINE_AA)
    run(W, lambda a, b: (a, b)); run(W, lambda a, b: (a, H - 1 - b)); run(H, lambda a, b: (b, a)); run(H, lambda a, b: (W - 1 - b, a))
    # Ecken: Schilde mit Löwen oben, Ranken unten
    f = cv2.imread(V + "standard_red.png", cv2.IMREAD_UNCHANGED).astype(np.float32) / 255; f = f[70:300, 200:480]; h = cv2.cvtColor(f[..., :3], cv2.COLOR_BGR2HSV); li = ((h[..., 1] < .52) & (h[..., 2] > .50) & (f[..., 3] > .5)).astype(np.uint8)
    n, lab, st, _ = cv2.connectedComponentsWithStats(li); b = 1 + int(np.argmax(st[1:, 4])); x, y, w, hh = st[b, :4]; lion = (cv2.dilate((lab == b).astype(np.uint8), np.ones((3, 3)))[y:y + hh, x:x + w]).astype(np.float32); lion = np.clip(blur(cv2.resize(lion, (int(150 * w / hh), 150), interpolation=cv2.INTER_CUBIC), 1.2) * 2 - .5, 0, 1); lion = np.pad(lion, 14)
    for right in (0, 1):
        cx, cy = 118, 122; sh = np.array([(-84, -92), (0, -104), (84, -92), (84, 10), (62, 62), (0, 112), (-62, 62), (-84, 10)], np.float32) + (cx, cy)
        if right: sh[:, 0] = W - 1 - sh[:, 0]
        s = np.zeros((H, W), np.float32); cv2.fillPoly(s, [sh.astype(np.int32)], 1.0, cv2.LINE_AA); m *= 1 - s; lay(c, np.array((.05, .05, .33), np.float32) * (.6 + .6 * noise(W, H, 6, 6, 8))[..., None], s); cv2.polylines(m, [sh.astype(np.int32)], True, 1.0, 9, cv2.LINE_AA)
        q = lion[:, ::-1] if not right else lion; q = q if True else q; h2, w2 = q.shape; X, Y = (W - 1 - cx if right else cx) - w2 // 2, cy - h2 // 2 - 2; m[Y:Y + h2, X:X + w2] = np.maximum(m[Y:Y + h2, X:X + w2], q)
        for a in (0, 1):
            p = spiral(96, H - 96, 46 - 14 * a, 1.1, math.pi * (.5 + .5 * a), 1 if a else -1); stroke(m, [((W - 1 - u) if right else u, v) for u, v in p], 7)
    # Trennlinien
    for y, x0 in ((612, 100), (836, 100)):
        cv2.line(m, (x0, y), (W - x0, y), 1.0, 4, cv2.LINE_AA)
        for s_ in (-1, 1): stroke(m, spiral(W / 2 + s_ * 30, y, 17, .9, math.pi * (s_ < 0), s_), 4); cv2.circle(m, (int(W / 2 + s_ * (W / 2 - x0)), y), 7, 1.0, -1, cv2.LINE_AA)
        cv2.circle(m, (W // 2, y), 8, 1.0, -1, cv2.LINE_AA)
    c *= (1 - .75 * np.clip(blur(np.roll(m, (4, 3), (0, 1)), 4), 0, 1))[..., None]; lay(c, gold(m), np.clip(m, 0, 1)); wr("werkstatt_tafel", c)

def plate(n, w, h, dark):
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32); r = h / 2 - 2; d = np.hypot(np.maximum(np.maximum(r + 2 - xx, xx - (w - 3 - r)), 0), yy - h / 2 + .5); a = np.clip(r - d, 0, 1); rim = np.clip(d - (r - 9), 0, 1) * a
    t = .20 + .16 * noise(w, h, 7, 7, 4) + .14 * noise(w, h, 2.5, 2.5, 6) + .10 * (1 - yy / h); s = np.dstack([t, t, t]) * (.28 if dark else 1.0); lay(s, gold(rim, 2.2, 9), rim); wr(n, np.dstack([s, a]))

def icons():
    N = 512; base = cv2.imread(Z + "/symbol_schwert.png", cv2.IMREAD_UNCHANGED); al = cv2.resize(base[..., 3], (N, N)).astype(np.float32) / 255
    def P(*v): return [((x + 1) * N / 2, (y + 1) * N / 2) for x, y in v]
    def fertig(n, m, warm=0.0):
        g = .10 + .05 * noise(N, N, 9, 9, 2) + .03 * noise(N, N, 3, 3, 3); c = np.dstack([g, g, g * 1.02]).astype(np.float32); m = np.clip(m, 0, 1); c *= (1 - .7 * np.clip(blur(np.roll(m, (9, 7), (0, 1)), 8), 0, 1))[..., None]
        h = blur(m, 5) + .5 * blur(m, 11); l = np.clip(.52 + (cv2.Sobel(h, cv2.CV_32F, 1, 0) * .5 + cv2.Sobel(h, cv2.CV_32F, 0, 1) * .8) * 2.6 + (noise(N, N, 6, 6, 7) - .5) * .22, .12, 1.05); col = np.dstack([l * (.74 - .42 * warm), l * (.80 - .14 * warm), l * .84]); lay(c, col.astype(np.float32), m)
        q = np.dstack([c, al]); wr("symbol_" + n, cv2.resize(q, (256, 256), interpolation=cv2.INTER_AREA))
    def fill(m, p, v=1.0): cv2.fillPoly(m, [np.round(np.array(p) * 16).astype(np.int32)], v, cv2.LINE_AA, 4)
    def disc(m, x, y, r, v=1.0, ry=None): cv2.ellipse(m, (int((x + 1) * N / 2), int((y + 1) * N / 2)), (int(r * N / 2), int((ry or r) * N / 2)), 0, 0, 360, v, -1, cv2.LINE_AA)
    m = np.zeros((N, N), np.float32)                                            # Zollkasse: Münzstapel
    for x, n in ((-.30, 4), (.06, 6), (.40, 3)):
        for i in range(n): disc(m, x, .42 - i * .125, .185, 0.0, .075); disc(m, x, .40 - i * .125, .17, 1.0, .055)
    fertig("kasse", m, 1.0)
    m = np.zeros((N, N), np.float32)                                            # Winde: Zahnrad mit Kurbel
    for i in range(10): a = i / 10 * math.tau; fill(m, P(*[(-.10 + math.cos(a + d) * r, .06 + math.sin(a + d) * r) for d, r in ((-.17, .36), (-.11, .50), (.11, .50), (.17, .36))]))
    disc(m, -.10, .06, .39); disc(m, -.10, .06, .23, 0.0); stroke(m, P((-.10, .06), (.42, -.42)), 44); disc(m, -.10, .06, .12); stroke(m, P((.42, -.42), (.58, -.26)), 40); fertig("winde", m)
    m = np.zeros((N, N), np.float32); a = np.array((-.52, .38)); b = np.array((.50, -.36)); d = (b - a) / np.linalg.norm(b - a); n = np.array((-d[1], d[0])); L = np.linalg.norm(b - a)      # Fernrohr
    for u, v, w1, w2 in ((0, .34, .10, .12), (.31, .70, .145, .165), (.66, 1.0, .195, .225)): fill(m, P(*[tuple(a + d * L * q + n * s) for q, s in ((u, w1), (v, w2), (v, -w2), (u, -w1))]))
    for u, w1 in ((.32, .165), (.67, .225), (.98, .25)): stroke(m, P(tuple(a + d * L * u + n * w1), tuple(a + d * L * u - n * w1)), 3); stroke(m, P(tuple(a + d * L * (u - .015) + n * w1), tuple(a + d * L * (u - .015) - n * w1)), 14)
    fertig("fernrohr", m, .5)
    m = np.zeros((N, N), np.float32)                                            # Fangnetz mit Gewichten
    def w_(u, v): r = .56 * (1 - .10 * math.cos(4 * math.atan2(v, u + 1e-9))); return (u * r * (1 + .12 * v), v * r + .10 * u * u - .04)
    for i in range(-3, 4):
        t = i / 3; stroke(m, P(*[w_(t, s) for s in np.linspace(-1, 1, 20)]), 11); stroke(m, P(*[w_(s, t) for s in np.linspace(-1, 1, 20)]), 11)
    for u in (-1, 1):
        for v in (-1, 1): disc(m, *w_(u, v), .085)
    fertig("fangnetz", m, .35)
panel(); plate("werkstatt_knopf", 640, 100, False); plate("werkstatt_feld", 420, 76, True); icons()
