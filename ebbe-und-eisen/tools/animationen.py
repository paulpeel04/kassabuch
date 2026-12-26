"""Animationsübersicht aus den Bilderbögen, die das Spiel selbst lädt. Aufruf: python animationen.py <ziel.png> [team]"""
import sys, os, json
from PIL import Image, ImageDraw, ImageFont
W = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."); D = json.load(open(W + "/data/figuren.json")); ziel = sys.argv[1]; team = int(sys.argv[2]) if len(sys.argv) > 2 else 0
FO = lambda n: ImageFont.truetype(W + "/assets/fonts/" + next(f for f in os.listdir(W + "/assets/fonts") if "inzel" in f and f.endswith(".ttf")), n)
T = [("katapult", "Katapult", 90, [("Bereit", (0,)), ("Fahren", (52, 58)), ("Schuss", (11, 13, 14)), ("Spannen", (21, 26)), ("Laden", (34, 36)), ("Zerstörung", (41, 44, 51))]),
     ("bogen", "Bogenschütze", 105, [("Stehen", (0,)), ("Gehen", (10, 14, 18)), ("Schuss", (28, 32, 37, 38)), ("Treffer", (52,)), ("Tod", (59, 63, 69))]),
     ("reiter", "Reiter", 90, [("Stehen", (0,)), ("Galopp", (11, 15, 19, 23)), ("Lanzenstoß", (28, 33, 34)), ("Treffer", (44,)), ("Sturz", (51, 55, 61))]),
     ("axt", "Axtkämpfer", 105, [("Stehen", (0,)), ("Gehen", (10, 14, 18)), ("Hieb", (29, 34, 36, 39)), ("Treffer", (48,)), ("Tod", (55, 59, 65))]),
     ("schwert", "Schwertkämpfer", 105, [("Stehen", (0,)), ("Gehen", (10, 14, 18)), ("Hieb", (29, 33, 34, 37)), ("Treffer", (44,)), ("Tod", (51, 55, 61))])]
T = [t for t in T if f"{t[0]}_{team}_0" in D]; BW = 2400; GR = {"katapult": .56, "reiter": .82}; HO = {"katapult": 215, "reiter": 285}; hs = [HO.get(t[0], 262) + 62 for t in T]
o = Image.new("RGB", (BW, sum(hs) + 10), (58, 64, 70)); d = ImageDraw.Draw(o); y = 0
for (k, name, px, teile), h in zip(T, hs):
    d.rectangle((0, y, BW, y + 34), fill=(34, 30, 27)); d.text((14, y + 3), name, font=FO(22), fill=(240, 212, 150)); n = sum(len(b) for _, b in teile); cw = (BW - 20) / n; x = 10.; m = 95 / px; boden = y + h - 34 - (10 if k == "katapult" else 0)
    b_ = Image.open(f"{W}/assets/hd/{k}_{team}_0.png").convert("RGBA")
    for tn, bilder in teile:
        d.text((x + 6, y + 38), tn, font=FO(17), fill=(225, 220, 210)); d.line((x, y + 40, x, y + h - 4), fill=(92, 98, 104), width=2)
        for i in bilder:
            ks = (0, i) if k == "katapult" and i >= 52 else (i,); hf = D[f"{k}_{team}_0"][ks[0]]; mitte = (hf[4] + hf[2] / 2) * m * GR.get(k, 1.)
            for j in ((0, i) if k == "katapult" and i >= 52 else (i, 52) if k == "katapult" and i < 38 else (i,)):
                f = D[f"{k}_{team}_0"][j]; q = m * GR.get(k, 1.); im = b_.crop((f[0], f[1], f[0] + f[2], f[1] + f[3])).resize((max(1, round(f[2] * q)), max(1, round(f[3] * q))), Image.LANCZOS); o.paste(im, (round(x + cw / 2 - mitte + f[4] * q), round(boden + f[5] * q)), im)
            x += cw
    y += h
o.save(ziel); print(o.size)
