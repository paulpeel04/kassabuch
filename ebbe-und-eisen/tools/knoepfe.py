"""Zeichnet die Knopfleiste: Ringe, dunklen Grund und die silbernen Sinnbilder. Alles eigene Zeichnung, nichts abgepaust.
Aufruf: python -I tools/knoepfe.py <zielordner> [uebersicht.png]
Das Pferd stammt aus dem eigenen 3D-Modell (NUR_PFERD=1 python tools/blender/krieger.py reiter 0 1 <ordner> 13 13 60)."""
import sys, os, math
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
OUT = sys.argv[1]; HERE = os.path.dirname(os.path.abspath(__file__)); N = 1024; F = 256
rng = np.random.default_rng(5)
yy, xx = np.mgrid[0:N, 0:N]; X = (xx + .5) / N * 2 - 1; Y = (yy + .5) / N * 2 - 1; R = np.hypot(X, Y); T = np.arctan2(Y, X)

def save(a, n): Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), "RGBA").resize((F, F), Image.LANCZOS).save(f"{OUT}/{n}.png")
def noise(s, seed): return np.array(Image.fromarray((np.random.default_rng(seed).random((s, s)) * 255).astype(np.uint8)).resize((N, N), Image.BICUBIC)) / 255.0

# Ringe: runder Metallreif, Licht von links oben
def ring(n, hell, mitte, dunkel):
    a, b = .775, .985; m, h = (a + b) / 2, (b - a) / 2; q = np.clip((R - m) / h, -1, 1); nz = np.sqrt(1 - q * q)
    nx, ny = q * np.cos(T), q * np.sin(T); L = np.array((-.50, -.58, .64)); d = nx * L[0] + ny * L[1] + nz * L[2]
    lit = .42 + .50 * d + .25 * (-np.cos(T) * .65 - np.sin(T) * .76); lit += .55 * np.clip(d, 0, 1) ** 14; lit += (noise(40, 2) - .5) * .05
    c = np.zeros((N, N, 4)); t = np.clip(lit, 0, 1.15)[..., None]; D, M, H = (np.array(v, float) for v in (dunkel, mitte, hell))
    c[..., :3] = np.where(t < .55, D + (M - D) * (t / .55), M + (H - M) * np.clip((t - .55) / .5, 0, 1))
    edge = np.clip((1 - np.abs(q)) * h * N / 2 / 5, 0, 1); c[..., :3] *= (.35 + .65 * edge)[..., None]
    c[..., 3] = np.clip((h - np.abs(R - m)) * N / 2 + .5, 0, 1) * 255; save(c, n)
ring("ring_bereit", (255, 246, 168), (232, 203, 78), (92, 74, 18))
ring("ring_laden", (206, 206, 206), (138, 138, 138), (48, 48, 50))

# Grund: fast schwarz, feines Korn, unten ein matter Schein
g = 21 + 20 * np.exp(-((X * .9) ** 2 + (Y - .62) ** 2) / .17) + 9 * np.exp(-((X) ** 2 + (Y + .5) ** 2) / .5) + (noise(210, 1) - .5) * 13 + (noise(46, 3) - .5) * 7
g *= 1 - .55 * np.clip((R - .52) / .3, 0, 1); c = np.zeros((N, N, 4)); c[..., 0], c[..., 1], c[..., 2] = g * 1.02, g, g * .99; c[..., 3] = np.clip((.90 - R) * N / 2, 0, 1) * 255; save(c, "knopfgrund")

# Sinnbilder ------------------------------------------------------------------
class Z:
    """Zeichenfläche: Koordinaten -1..1, y nach unten."""
    def __init__(s): s.m = Image.new("L", (N, N), 0); s.d = ImageDraw.Draw(s.m)
    def p(s, v): return [((x + 1) * N / 2, (y + 1) * N / 2) for x, y in v]
    def poly(s, v, f=255): s.d.polygon(s.p(v), fill=f)
    def ball(s, x, y, r, f=255, ry=None): ry = ry or r; s.d.ellipse(s.p([(x - r, y - ry), (x + r, y + ry)])[0] + s.p([(x + r, y + ry)])[0], fill=f)
    def bar(s, a, b, w, w2=None, f=255):
        a, b = np.array(a, float), np.array(b, float); d = (b - a) / np.linalg.norm(b - a); n = np.array((-d[1], d[0])); w2 = w if w2 is None else w2
        s.poly([a + n * w / 2, b + n * w2 / 2, b - n * w2 / 2, a - n * w / 2], f); s.ball(*a, w / 2, f); s.ball(*b, w2 / 2, f)
    def path(s, v, w, f=255):
        for a, b in zip(v, v[1:]): s.bar(a, b, w, None, f)
def curve(v, n=14):
    """Glatte Kurve (Catmull-Rom) durch geschlossene Punkte."""
    o = []; v = [np.array(q, float) for q in v]; k = len(v)
    for i in range(k):
        a, b, c_, d = v[i - 1], v[i], v[(i + 1) % k], v[(i + 2) % k]
        for j in range(n): t = j / n; o.append(.5 * (2 * b + (c_ - a) * t + (2 * a - 5 * b + 4 * c_ - d) * t * t + (3 * b - a - 3 * c_ + d) * t ** 3))
    return [tuple(q) for q in o]
def pfeil(z, spitze, ende, w, kopf, feder):
    """Pfeil mit Blattspitze und drei Federn."""
    a, b = np.array(spitze, float), np.array(ende, float); d = (a - b) / np.linalg.norm(a - b); n = np.array((-d[1], d[0]))
    z.bar(a - d * kopf * 1.2, b, w); z.poly([a, a - d * kopf * 1.55 + n * kopf * .62, a - d * kopf * 1.15, a - d * kopf * 1.55 - n * kopf * .62])
    for s in (-1, 1): z.poly([b + d * feder * 1.5, b + d * feder * .95 + n * s * feder * .5, b - d * feder * .30 + n * s * feder * .5, b - d * feder * .02])
def flamme(z, x, y, k, lean=0.0):
    """Flamme mit zwei Zungen, unten rund."""
    v = [(.0, .52), (-.30, .44), (-.42, .16), (-.34, -.10), (-.23, -.30), (-.20, -.08), (-.12, -.06), (-.06, -.36), (.04 + lean, -.72), (.10, -.38), (.20, -.16), (.27, -.30), (.36, -.04), (.42, .20), (.30, .44)]
    z.poly(curve([(x + p * k, y + q * k) for p, q in v]))
def hohl(z, v): z.poly(v, 0)

def fertig(z, n, soft=2.2, relief=26.0, extra=None):
    """Mattes Silber: leichte Wölbung aus der Form, Licht von links oben, dunkler Saum."""
    m = z.m.filter(ImageFilter.GaussianBlur(1.4)); a = np.array(m) / 255.0
    h = sum(np.array(m.filter(ImageFilter.GaussianBlur(r))) / 255.0 * w for r, w in ((7, .30), (18, .35), (44, .35))); gy, gx = np.gradient(h)
    lit = .86 + relief * (gx * .62 + gy * .72); lit = np.clip(lit, .42, 1.14); lit *= 1.05 - .20 * (Y * .5 + .5); lit += (noise(150, 9) - .5) * .05
    col = np.clip(lit * 226, 40, 252); o = np.zeros((N, N, 4)); sh = np.array(z.m.filter(ImageFilter.GaussianBlur(20))) / 255.0
    al = np.clip(a + sh * .55 * (1 - a), 0, 1); base = np.where(al > 0, a / np.maximum(al, 1e-6), 0)
    for i, t in enumerate((1.0, 1.0, .985)): o[..., i] = col * t * base
    o[..., 3] = al * 255; save(o, n)

z = Z(); pfeil(z, (-.72, .44), (.66, -.40), .055, .17, .25); fertig(z, "symbol_bolzen")
# Speer: dicker Schaft, breite Klinge mit Fangstück, schwere Federn
z = Z(); a, b = np.array((-.72, .46)), np.array((.62, -.40)); d = (a - b) / np.linalg.norm(a - b); q = np.array((-d[1], d[0])); z.bar(a - d * .3, b, .105)
z.poly(curve([a, a - d * .20 + q * .13, a - d * .40 + q * .15, a - d * .50 + q * .05, a - d * .50 - q * .05, a - d * .40 - q * .15, a - d * .20 - q * .13], 8)); z.bar(a - d * .56 + q * .15, a - d * .56 - q * .15, .07)
for s in (-1, 1): z.poly([b + d * .36, b + d * .24 + q * s * .17, b - d * .10 + q * s * .17, b - d * .0])
fertig(z, "symbol_harpune")
z = Z(); pfeil(z, (-.44, .28), (.70, -.42), .055, .10, .25); flamme(z, -.34, .20, .60, -.02); fertig(z, "symbol_brandpfeil")
z = Z(); pfeil(z, (-.56, .42), (.54, -.40), .055, .17, .24); pfeil(z, (-.50, -.02), (.12, -.50), .034, .10, .14); pfeil(z, (-.06, .56), (.62, .06), .034, .10, .14); fertig(z, "symbol_faecher")
z = Z(); flamme(z, -.40, -.06, .52, -.02); flamme(z, .42, -.10, .52, .03); hohl(z, [(-.02 + .40 * math.cos(t) , .30 + .43 * math.sin(t)) for t in np.linspace(0, math.tau, 60)]); flamme(z, .0, .24, .66, .02); fertig(z, "symbol_glutampel")
z = Z(); z.poly([(-.56, .56), (-.62, .30), (-.46, .08), (-.52, -.14), (-.22, -.44), (.06, -.50), (.22, -.60), (.50, -.52), (.62, -.26), (.54, -.06), (.58, .10), (.34, .30), (.20, .50), (-.04, .52), (-.24, .64)]); fertig(z, "symbol_muehlstein", relief=30)
z = Z(); z.ball(.0, .26, .43); z.poly([(-.17, -.10), (-.15, -.26), (.15, -.26), (.17, -.10)]); z.path(curve([(.0, -.24), (-.02, -.40), (-.16, -.50), (-.28, -.42), (-.16, -.50), (-.02, -.40)], 6), .055)
for i, (r, w) in enumerate(((.20, .045), (.30, .035), (.24, .04), (.33, .03), (.22, .04), (.28, .03), (.2, .035))): t = 2.3 + i * .72; z.bar((-.30 + .11 * math.cos(t), -.46 + .11 * math.sin(t)), (-.30 + r * math.cos(t), -.46 + r * .8 * math.sin(t)), w, .012)
fertig(z, "symbol_donnerfass")
z = Z(); a, b = np.array((-.44, .56)), np.array((.56, -.44)); d = (b - a) / np.linalg.norm(b - a); q = np.array((-d[1], d[0])); z.bar(a, b, .13)
for c0, s in ((a, -1), (b, 1)): z.ball(*c0, .20); m = c0 + d * s * .16; hohl(z, [m - q * .085 - d * s * .16, m + q * .085 - d * s * .16, m + q * .10 + d * s * .2, m - q * .10 + d * s * .2])
z.poly([(-.42 + u, -.36 + v) for u, v in ((-.08, -.24), (.08, -.24), (.08, -.08), (.24, -.08), (.24, .08), (.08, .08), (.08, .24), (-.08, .24), (-.08, .08), (-.24, .08), (-.24, -.08), (-.08, -.08))]); fertig(z, "symbol_maurer")
# Schleudergeschütz: Rahmen auf Rädern, Wurfarm, Gegengewicht, Stein in der Schlinge
z = Z(); z.bar((-.60, .46), (.60, .46), .10); [z.ball(x, .52, .13) for x in (-.46, .46)]; [z.ball(x, .52, .045, 0) for x in (-.46, .46)]
z.bar((-.18, .44), (.10, -.16), .075); z.bar((.42, .44), (.10, -.16), .075); z.bar((-.04, .20), (.28, .20), .05); z.bar((-.46, -.58), (.36, .06), .055, .10); z.poly([(.26, .02), (.50, .0), (.50, .26), (.28, .26)]); z.bar((-.46, -.58), (-.56, -.22), .03); z.ball(-.56, -.12, .115); fertig(z, "symbol_katapult")
z = Z(); m = 1.0
bo = [(.10 + .52 * math.cos(t) * .92 - .02, .02 + .66 * math.sin(t)) for t in np.linspace(-1.42, 1.42, 40)]; k = math.radians(33); rot = lambda p: (p[0] * math.cos(k) - p[1] * math.sin(k), p[0] * math.sin(k) + p[1] * math.cos(k)); fl = lambda p: (-rot(p)[0], -rot(p)[1] * -1)
arc = [fl(p) for p in bo]
for i, (u, v) in enumerate(zip(arc, arc[1:])): z.bar(u, v, .045 + .05 * math.sin(math.pi * i / 39))
z.bar(arc[0], arc[-1], .022); mid = (np.array(arc[0]) + arc[-1]) / 2; tip = np.array(arc[20]); dr = (tip - mid) / np.linalg.norm(tip - mid); pfeil(z, tuple(mid + dr * .98), tuple(mid - dr * .30), .042, .15, .20); fertig(z, "symbol_bogen")
z = Z(); z.bar((-.46, .62), (.24, -.44), .095); hd = [(.10, -.60), (.34, -.62), (.60, -.44), (.70, -.14), (.60, .04), (.44, -.10), (.30, -.16), (.14, -.24)]
z.poly(curve([(.16, -.50), (.36, -.66), (.62, -.52), (.72, -.16), (.58, .06), (.50, -.12), (.32, -.22)], 10)); z.poly([(.20, -.32), (.06, -.48), (-.12, -.56), (.00, -.30), (.10, -.20)]); fertig(z, "symbol_axt")
z = Z(); a, b = np.array((-.60, -.60)), np.array((.34, .34)); d = (b - a) / np.linalg.norm(b - a); q = np.array((-d[1], d[0])); z.poly([a, a + d * .16 + q * .075, b + q * .085, b - q * .085, a + d * .16 - q * .075]); z.bar(b + q * .27, b - q * .27, .085); z.bar(b, b + d * .34, .085); z.ball(*(b + d * .40), .095); z.bar(a + d * .3, b - d * .1, .022, None, 175); fertig(z, "symbol_schwert")
# Pferd aus dem eigenen Modell, nach links gewandt wie die eigenen Truppen
p = Image.open(HERE + "/vorlagen/pferd_silber.png").convert("RGBA").transpose(Image.FLIP_LEFT_RIGHT); p = p.crop(p.getbbox()); k = N * .70 / max(p.size); p = p.resize((round(p.width * k), round(p.height * k)), Image.LANCZOS)
im = Image.new("RGBA", (N, N)); im.paste(p, ((N - p.width) // 2, (N - p.height) // 2 + 10)); a = np.array(im).astype(float); gr = a[..., :3].mean(-1); al = a[..., 3] / 255; gr = np.clip((gr - 60) * 1.18 + 52, 40, 245)
sh = np.array(im.getchannel("A").filter(ImageFilter.GaussianBlur(20))) / 255.0; al2 = np.clip(al + sh * .55 * (1 - al), 0, 1); o = np.zeros((N, N, 4)); o[..., :3] = (gr * al / np.maximum(al2, 1e-6))[..., None]; o[..., 3] = al2 * 255; save(o, "symbol_reiter")

if len(sys.argv) > 2:
    L = ["bolzen", "harpune", "brandpfeil", "faecher", "glutampel", "muehlstein", "donnerfass", "maurer", None, "katapult", "bogen", "reiter", "axt", "schwert"]; o = Image.new("RGB", (14 * 230, 480), (66, 66, 66)); op = lambda n, s: Image.open(f"{OUT}/{n}.png").resize((s, s), Image.LANCZOS)
    for i, n in enumerate(L):
        if not n: continue
        for s, y in ((210, 10), (74, 300)):
            x = i * 230 + 10 + (210 - s) // 2; t = Image.new("RGBA", (s, s)); t.alpha_composite(op("knopfgrund", s)); u = round(s * .74); ic = op("symbol_" + n, u)
            if n == "glutampel": r_, g_, b_, a_ = ic.split(); ic = Image.merge("RGBA", (r_.point(lambda v: min(255, int(v * 1.08))), g_.point(lambda v: int(v * .87)), b_.point(lambda v: int(v * .30)), a_))
            t.alpha_composite(ic, ((s - u) // 2, (s - u) // 2)); t.alpha_composite(op("ring_laden" if n == "maurer" else "ring_bereit", s)); o.paste(t, (x, y), t)
    o.save(sys.argv[2])
