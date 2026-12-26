#!/usr/bin/env python3
"""Vergleicht die Burgbilder mit den Trefferflächen aus scripts/battle/fortress.gd.
Aufruf: python -I tools/burg_messen.py <bildordner> [zielbild.png]
gefüllt = Anteil der Trefferfläche, auf dem Burg zu sehen ist. überstand = Burgbild oberhalb des Bodens, das nicht zählt."""
import re, sys, os
import numpy as np
from PIL import Image, ImageDraw
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
code = open(os.path.join(R, "scripts/battle/fortress.gd")).read()
Z = [tuple(map(float, m)) for m in re.findall(r"Rect2\((-?\d+), (-?\d+), (\d+), (\d+)\)", code.split("const ZONES")[1].split("]\n")[0] + code.split("const ZONES")[1].split("\n]")[0])]
Z = list(dict.fromkeys(Z)); assert len(Z) == 4, Z
PX, OX, OY = 32, 13.0, 23.5; K = 10 / PX
tiles = []
for who in ("blau", "rot"):
    for st in range(3):
        f = os.path.join(sys.argv[1], f"burg_{who}_{st}.png")
        if not os.path.exists(f): continue
        im = Image.open(f).convert("RGBA"); a = np.array(im)[..., 3] > 128; h, w = a.shape
        k = 260.0 / w; ys, xs = np.mgrid[0:h, 0:w]; x, y = (xs + .5) * k - OX * 10, (ys + .5) * k - OY * 10
        z = np.zeros_like(a); near = np.zeros_like(a); per = []
        for X, Y, W, H in Z:
            q = (x >= X) & (x < X + W) & (y >= Y) & (y < Y + H); z |= q; per.append((q & a).sum() / q.sum() * 100)
            near |= (x >= X - 3) & (x < X + W + 3) & (y >= Y - 3) & (y < Y + H + 3)
        up = y < -4; frame = (x > 48) & (x < 120) & (y > -147) & (y < -63)  # offenes Holzgerüst zählt gesondert
        out = a & ~z & up
        print(f"{who} {st}: gefüllt {(a & z).sum() / z.sum() * 100:5.1f} %  je Fläche {[round(p, 1) for p in per]}  überstand {(out & ~frame).sum() / (a & up).sum() * 100:4.1f} % (über 3 Einheiten: {(out & ~frame & ~near).sum() / (a & up).sum() * 100:.2f} %)  Gerüstbalken {(out & frame).sum() / (frame).sum() * 100:.0f} % der offenen Fläche")
        o = np.zeros((h, w, 4), np.uint8); o[z & a] = (70, 230, 90, 105); o[z & ~a] = (255, 200, 0, 200); o[out & ~frame] = (255, 30, 30, 220); o[out & frame] = (60, 170, 255, 150)
        base = Image.new("RGBA", im.size, (66, 73, 80, 255)); base.alpha_composite(im); base.alpha_composite(Image.fromarray(o)); d = ImageDraw.Draw(base)
        for X, Y, W, H in Z: d.rectangle([(X + OX * 10) / k, (Y + OY * 10) / k, (X + W + OX * 10) / k, (Y + H + OY * 10) / k], outline=(120, 255, 140, 255), width=2)
        plain = Image.new("RGBA", im.size, (66, 73, 80, 255)); plain.alpha_composite(im); tiles.append((plain, base))
if len(sys.argv) > 2 and tiles:
    w, h = tiles[0][0].size; o = Image.new("RGB", (w * len(tiles), h * 2))
    for i, (p, b) in enumerate(tiles): o.paste(p.convert("RGB"), (i * w, 0)); o.paste(b.convert("RGB"), (i * w, h))
    o.save(sys.argv[2])
