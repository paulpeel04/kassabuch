"""Packt die Truppenbögen auf zwei Drittel ihrer Auflösung um und passt data/figuren.json an.
Auf dem Bildschirm sind die Figuren kleiner als im Bogen; so sparen sie über die Hälfte an Bildspeicher und Ladezeit.
Aufruf nach bogen.py: python verkleinern.py <assets/hd> <data/figuren.json> [namensanfang]   (danach SHEET in hd_art.gd = 1.5)"""
import sys, json
from PIL import Image
out, js = sys.argv[1], sys.argv[2]; only = sys.argv[3] if len(sys.argv) > 3 else ""; PAD = 4; W = 1024
data = json.load(open(js)); done = data.get("_klein", [])
for n in [k for k in data if not k.startswith("_") and k.startswith(only) and k not in done]:
    s = Image.open(f"{out}/{n}.png").convert("RGBA"); ims = []
    for x, y, w, h, ox, oy in data[n]:
        # auf Vielfache von 3 auffüllen, damit die Verkleinerung genau aufgeht
        c = Image.new("RGBA", ((w + 2) // 3 * 3, (h + 2) // 3 * 3)); c.paste(s.crop((x, y, x + w, y + h)), (0, 0))
        # mit Deckkraft gewichtet verkleinern (RGBa), sonst entstehen dunkle Säume
        p = c.convert("RGBa")
        ims.append((p.resize((c.width * 2 // 3, c.height * 2 // 3), Image.LANCZOS).convert("RGBA"), round(ox * 2 / 3, 2), round(oy * 2 / 3, 2)))
    x = y = h = 0; pos = [None] * len(ims)
    for i in sorted(range(len(ims)), key=lambda i: -ims[i][0].height):
        im = ims[i][0]
        if x + im.width + PAD > W: x, y, h = 0, y + h + PAD, 0
        pos[i] = (x, y); x += im.width + PAD; h = max(h, im.height)
    t = Image.new("RGBA", (W, (y + h + 3) // 4 * 4))
    for (im, _, _), q in zip(ims, pos): t.paste(im, q)
    t.save(f"{out}/{n}.png"); data[n] = [[q[0], q[1], im.width, im.height, ox, oy] for (im, ox, oy), q in zip(ims, pos)]; done.append(n)
    print(n, s.size, "->", t.size)
data["_klein"] = done; json.dump(data, open(js, "w"), separators=(",", ":"))
