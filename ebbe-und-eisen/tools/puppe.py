"""Gliederpuppe: zerlegt ein Standbild in Körperteile und setzt es in neuen Haltungen zusammen.
Winkel in Grad, im Uhrzeigersinn positiv (y zeigt nach unten). Alle Maße in Bildpunkten der Vorlage."""
import math, numpy as np, cv2

def load(path, k, erode=0):
    im = cv2.imread(path, cv2.IMREAD_UNCHANGED).astype(np.float32) / 255
    if erode: im[..., 3] = cv2.GaussianBlur(cv2.erode(im[..., 3], np.ones((3, 3)), iterations=erode), (3, 3), 0)
    p = im.copy(); p[..., :3] *= p[..., 3:]
    p = cv2.resize(p, None, fx=k, fy=k, interpolation=cv2.INTER_AREA); a = np.maximum(p[..., 3:], 1e-4)
    p[..., :3] = np.clip(p[..., :3] / a, 0, 1); return p

def mask(shape, polys, k):
    m = np.zeros(shape[:2], np.uint8)
    for q in (polys if isinstance(polys[0], list) else [polys]): cv2.fillPoly(m, [np.round(np.array(q, np.float64) * k * 16).astype(np.int32)], 255, cv2.LINE_AA, 4)
    return m.astype(np.float32) / 255

def blue(im, only=None, never=None, k=1.0):
    """Roter Stoff wird blau; Haut, Holz, Leder und Fell bleiben."""
    hsv = cv2.cvtColor(im[..., :3], cv2.COLOR_BGR2HSV); h, s, v = hsv[..., 0], hsv[..., 1], hsv[..., 2]
    d = np.minimum(h, 360 - h); w = np.clip((s - .38) / .14, 0, 1) * np.clip(((24 if only else 13) - d) / 6, 0, 1)
    if only: w *= mask(im.shape, only, k)
    if never: w *= 1 - mask(im.shape, never, k)
    w = cv2.GaussianBlur(w, (3, 3), 0)[..., None]
    hsv2 = np.dstack([np.full_like(h, 219), np.clip(s * .84, 0, .84), np.clip(v * 1.0, 0, 1)]).astype(np.float32)
    out = im.copy(); out[..., :3] = im[..., :3] * (1 - w) + cv2.cvtColor(hsv2, cv2.COLOR_HSV2BGR) * w; return out

def rot(joint, to, deg):
    """Dreht um joint und legt joint auf to."""
    c, s = math.cos(math.radians(deg)), math.sin(math.radians(deg))
    return np.array([[c, -s, to[0] - c * joint[0] + s * joint[1]], [s, c, to[1] - s * joint[0] - c * joint[1]], [0, 0, 1.]])

def at(m, p): q = m @ np.array([p[0], p[1], 1.]); return (q[0], q[1])
def angle(a, b): return math.degrees(math.atan2(b[1] - a[1], b[0] - a[0]))

class Puppet:
    def __init__(s, im, k, parts):
        """parts: name -> (Vieleck(e), [Teile, die davor liegen und hier aufgefüllt werden])"""
        s.k, s.parts = k, {}
        for n, (poly, over) in parts.items():
            own = mask(im.shape, poly, k); rgb = im[..., :3].copy(); al = im[..., 3].copy()
            if over:
                cut = np.zeros(im.shape[:2], np.float32)
                for o in over: cut = np.maximum(cut, mask(im.shape, parts[o][0], k))
                hole = cv2.dilate((cut > .05).astype(np.uint8), np.ones((3, 3)), iterations=2)
                bad = ((hole > 0) | (al < .5)).astype(np.uint8)
                small = np.clip(rgb * 255, 0, 255).astype(np.uint8)
                rgb = cv2.inpaint(small, bad, 4, cv2.INPAINT_TELEA).astype(np.float32) / 255; al = np.maximum(al, (hole > 0) * 1.0)
            al = al * own; s.parts[n] = np.dstack([rgb * al[..., None], al]).astype(np.float32)
    def draw(s, out, name, m, origin):
        """origin: Bildpunkt der Leinwand, auf dem der Vorlagenpunkt (0,0) liegt."""
        k = s.k; a = m[:2].copy(); a[:, 2] = a[:, 2] * k + np.array(origin)
        q = cv2.warpAffine(s.parts[name], a, (out.shape[1], out.shape[0]), flags=cv2.INTER_LINEAR)
        out *= 1 - q[..., 3:]; out += q

class Leg:
    """Bein aus Oberschenkel, Unterschenkel und Fuß; das Knie ergibt sich aus Hüfte und Knöchel."""
    def __init__(s, names, hip, knee, ankle): s.n, s.h, s.kn, s.a = names, hip, knee, ankle; s.l1, s.l2 = math.dist(hip, knee), math.dist(knee, ankle)
    def solve(s, hip, ankle, foot=0.0):
        dx, dy = ankle[0] - hip[0], ankle[1] - hip[1]; d = min(math.hypot(dx, dy), (s.l1 + s.l2) * .999); d = max(d, abs(s.l1 - s.l2) * 1.02)
        base = math.atan2(dy, dx); c = (s.l1 ** 2 + d * d - s.l2 ** 2) / (2 * s.l1 * d); t = base - math.acos(max(-1, min(1, c)))   # Knie nach vorn (+x)
        kn = (hip[0] + s.l1 * math.cos(t), hip[1] + s.l1 * math.sin(t)); an = (hip[0] + d * math.cos(base), hip[1] + d * math.sin(base))
        return {s.n[0]: rot(s.h, hip, math.degrees(t) - angle(s.h, s.kn)), s.n[1]: rot(s.kn, kn, angle(kn, an) - angle(s.kn, s.a)), s.n[2]: rot(s.a, an, foot)}

def step(ph, reach, lift):
    """Fußweg über einen Schritt: 0–0,6 am Boden nach hinten, danach nach vorn geschwungen. Liefert (dx, dy, Fußwinkel)."""
    ph %= 1.0
    if ph < .6: q = ph / .6; return reach * (1 - 2 * q), 0.0, 14 * max(0, (q - .75) / .25) - 10 * max(0, 1 - q / .12)
    q = (ph - .6) / .4; e = q * q * (3 - 2 * q); return reach * (-1 + 2 * e), -lift * math.sin(math.pi * q), 14 + 16 * math.sin(math.pi * q) * (1 - q) - 24 * q

def keys(t, table):
    """Weich zwischen Schlüsselwerten: table = [(Zeit, Wert oder Tupel), …]"""
    t = max(table[0][0], min(table[-1][0], t))
    for (a, x), (b, y) in zip(table, table[1:]):
        if t <= b:
            q = (t - a) / max(b - a, 1e-9); q = q * q * (3 - 2 * q)
            return tuple(u + (w - u) * q for u, w in zip(x, y)) if isinstance(x, tuple) else x + (y - x) * q
    return table[-1][1]
