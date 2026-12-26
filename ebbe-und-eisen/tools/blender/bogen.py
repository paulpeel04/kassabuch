"""Packt Figurenbilder dicht in Bögen und schreibt data/figuren.json. Aufruf:
python bogen.py <bilderordner> <figur> <anzahl> <zielordner> <figuren.json> [bildpunkte je Meter]"""
import sys, os, json
from PIL import Image
src, kind, n, out, js = sys.argv[1], sys.argv[2], int(sys.argv[3]), sys.argv[4], sys.argv[5]; px = float(sys.argv[6]) if len(sys.argv) > 6 else 105
FUSS = tuple(m * px for m in {"reiter": (2.5, 3.65), "katapult": (2.4, 3.10)}.get(kind, (2.1, 2.85))); PAD = 3          # Fußpunkt im Kamerabild der Figuren
data = json.load(open(js)) if os.path.exists(js) else {}; cut = 0
for t in (0, 1):
    for v in ((0,) if kind == "katapult" else (0, 1, 2)):
        ims = []
        for i in range(n):
            im = Image.open(f"{src}/{kind}_{t}_{v}_{i:02d}.png").convert("RGBA"); b = im.getchannel("A").point(lambda a: 255 if a > 6 else 0).getbbox()
            if b[0] == 0 or b[1] == 0 or b[2] == im.width or b[3] == im.height: cut += 1; print("ABGESCHNITTEN", t, v, i, b)
            ims.append((im.crop(b), b))
        W = 1536; x = y = h = 0; pos = [None] * n
        for i in sorted(range(n), key=lambda i: -ims[i][0].height):
            im = ims[i][0]
            if x + im.width + PAD > W: x, y, h = 0, y + h + PAD, 0
            pos[i] = (x, y); x += im.width + PAD; h = max(h, im.height)
        s = Image.new("RGBA", (W, (y + h + 3) // 4 * 4))
        for (im, b), p in zip(ims, pos): s.paste(im, p)
        s.save(f"{out}/{kind}_{t}_{v}.png"); data[f"{kind}_{t}_{v}"] = [[p[0], p[1], im.width, im.height, round(b[0] - FUSS[0], 1), round(b[1] - FUSS[1], 1)] for (im, b), p in zip(ims, pos)]
        print(kind, t, v, s.size)
json.dump(data, open(js, "w"), separators=(",", ":")); print("abgeschnitten:", cut)
