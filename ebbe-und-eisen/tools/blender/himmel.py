"""Gemalter Sturmhimmel aus verzerrtem Rauschen mit Lichtdurchbruch; dazu weiche Rauchwolke und Wasserrauschen.
Aufruf: python himmel.py <zielordner>"""
import numpy as np, sys
from PIL import Image
out = sys.argv[1]; rng = np.random.default_rng(5)
def grid(n): return rng.random((n, n), dtype=np.float32)
G = [grid(256) for _ in range(12)]
def vn(x, y, g):
    xi, yi = np.floor(x).astype(int), np.floor(y).astype(int); fx, fy = x - xi, y - yi; fx, fy = fx * fx * fx * (fx * (fx * 6 - 15) + 10), fy * fy * fy * (fy * (fy * 6 - 15) + 10); n = g.shape[0]
    a, b, c, d = g[yi % n, xi % n], g[yi % n, (xi + 1) % n], g[(yi + 1) % n, xi % n], g[(yi + 1) % n, (xi + 1) % n]
    return a + (b - a) * fx + (c - a) * fy + (a - b - c + d) * fx * fy
def fbm(x, y, o, k=0, gain=.52):
    s, a, t = 0, 1, 0
    for i in range(o): s = s + a * vn(x, y, G[(i + k) % 12]); t += a; a *= gain; x, y = x * 2.03 + 11.3, y * 2.03 + 5.7
    return s / t
W, H = 2048, 1024
u, v = np.meshgrid(np.linspace(0, 1, W, dtype=np.float32), np.linspace(0, 1, H, dtype=np.float32))
hz = 0.80; e = np.clip((hz - v) / hz, 0, 1)
persp = 1 / (e * .95 + .16); X, Y = (u - .5) * 5.2 * persp * .62 + 20, persp * 3.0 + 9
def dens(X, Y, k):
    wx, wy = fbm(X * .7, Y * .7, 4, k + 3), fbm(X * .7 + 40, Y * .7 + 7, 4, k + 5); return fbm(X + wx * 1.7, Y + wy * 1.5, 8, k)
D = dens(X, Y, 0); sx, sy = .56, .60
# Beleuchtung: Dichte Richtung Sonne abtasten
dx, dy = (sx - u), (sy - v); L = np.sqrt(dx * dx + dy * dy) + 1e-4
def shift(d): 
    vv = np.clip(v + dy / L * d, 0, 1); uu = u + dx / L * d; ee = np.clip((hz - vv) / hz, 0, 1); p = 1 / (ee * .95 + .16); return dens((uu - .5) * 5.2 * p * .62 + 20, p * 3.0 + 9, 0)
lit = np.clip((D - shift(.03)) * 5.0 + .42, 0, 1.4) * .6 + np.clip((D - shift(.075)) * 3.2 + .4, 0, 1.3) * .4
cov = np.clip((D - .345) / .20, 0, 1) * np.clip((hz - v) / .05, 0, 1); cov = cov * cov * (3 - 2 * cov)
sun = np.exp(-(((u - sx) * 1.9) ** 2 + ((v - sy) * 1.5) ** 2) / .035); wide = np.exp(-(((u - sx) * 1.5) ** 2 + ((v - sy) * 1.2) ** 2) / .16)
C = lambda *c: np.array(c, dtype=np.float32)[None, None, :]
mix = lambda a, b, t: a + (b - a) * t[..., None]
base = mix(C(.25, .32, .385), C(.66, .66, .62), np.clip(1 - e * 1.7, 0, 1) ** 1.3); base = base + C(1., .80, .50) * (sun * .75 + wide * .22)[..., None]
shade = mix(C(.085, .10, .125), C(.30, .325, .35), np.clip(lit, 0, 1)); shade = mix(shade, C(.80, .76, .69), np.clip((lit - .62) * 1.6, 0, 1) * (.32 + .68 * wide)); shade = shade + C(.95, .62, .30) * (wide * np.clip(lit, 0, 1) * .34 + sun * .30)[..., None]
thin = 1 - np.clip((D - .42) / .22, 0, 1); img = mix(base, shade, cov * (.94 - .25 * sun)); img = img + C(1., .82, .52) * (thin * cov * wide * .40)[..., None]
# tiefe Wolkenbänke am Horizont
band = fbm(u * 9 + 3, v * 34, 6, 2); hb = np.exp(-((v - hz + .05) / .06) ** 2); img = mix(img, C(.62, .60, .57) + C(.3, .2, .08) * wide[..., None], np.clip((band - .42) * 4, 0, 1) * hb * .75)
img = mix(img, C(.52, .53, .53) + C(.34, .24, .10) * wide[..., None], np.clip((v - hz + .16) / .18, 0, 1) * .80)
r = np.exp(-(((v - .3) / .5) ** 2)); img *= (1 - .32 * np.clip(np.abs(u - .5) * 2 - .45, 0, 1) - .22 * np.clip(.35 - v, 0, 1))[..., None]
img = np.clip(img * 1.02, 0, 1); img = img * img * (3 - 2 * img) * .45 + img * .55; g = rng.normal(0, .009, (H, W, 1)); Image.fromarray((np.clip(img + g, 0, 1) * 255).astype(np.uint8)).save(f"{out}/himmel.png")
# ziehende Wolkenfetzen
w, h = 1024, 256; u2, v2 = np.meshgrid(np.linspace(0, 1, w), np.linspace(0, 1, h)); d = fbm(u2 * 7 + fbm(u2 * 4, v2 * 3, 3) * 2, v2 * 4, 7, 4); fade = np.sin(np.pi * u2) ** .7 * np.sin(np.pi * v2) ** 1.1
a = np.clip((d * fade - .30) * 3.4, 0, 1); l = np.clip((1 - v2) * .7 + d * .5, 0, 1); rgb = np.stack([.40 + .42 * l, .41 + .39 * l, .42 + .34 * l], -1); Image.fromarray((np.clip(np.dstack([rgb, a * .62]), 0, 1) * 255).astype(np.uint8)).save(f"{out}/wolke.png")
# Rauchballen
n = 192; x, y = np.meshgrid(np.linspace(-1, 1, n), np.linspace(-1, 1, n)); d = fbm(x * 2.6 + 9, y * 2.6 + 4, 6, 1); a = np.clip(1.25 - np.sqrt(x * x + y * y) * 1.5 - (d - .5) * 1.5, 0, 1); a = a * a * (3 - 2 * a) * np.clip((1 - np.sqrt(x * x + y * y)) * 5, 0, 1); l = np.clip(.62 - y * .28 + (d - .5) * 1.4 - x * .1, 0, 1)
Image.fromarray((np.dstack([l, l, l, a]) * 255).astype(np.uint8)).save(f"{out}/rauch.png")
# kachelbares Wasserrauschen
n = 256; t = np.zeros((n, n)); fr = [np.fft.fftfreq(n) * n] * 2; k = np.hypot(*np.meshgrid(fr[0] * .32, fr[1])); amp = np.where(k > 0, 1 / np.maximum(k, 1) ** 1.15, 0) * (k < 70); t = np.real(np.fft.ifft2(np.fft.fft2(rng.normal(size=(n, n))) * amp)); t = (t - t.min()) / (t.max() - t.min()); Image.fromarray((t * 255).astype(np.uint8)).save(f"{out}/wellen.png")
print("Himmel fertig")
