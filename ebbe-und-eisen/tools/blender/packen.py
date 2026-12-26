"""Fasst Einzelbilder zu Bilderbögen zusammen und setzt die Knopfbilder. Aufruf: python packen.py <figurenordner> <geräteordner> <ziel>"""
import sys, os
from PIL import Image
fig, ger, out = sys.argv[1:4]; W, H = 357, 273
for k, C, Z in (("schwert", 8, 44), ("bogen", 6, 23)):
    if not os.path.exists(f"{fig}/{k}_0_00.png"): continue
    for t in (0, 1):
        s = Image.new("RGBA", (W * C, H * (-(-Z // C))))
        for i in range(Z): s.paste(Image.open(f"{fig}/{k}_{t}_{i:02d}.png").convert("RGBA").resize((W, H)), (i % C * W, i // C * H))
        s.save(f"{out}/{k}_{t}.png")
    im = Image.open(f"{fig}/{k}_0_00.png"); b = im.getbbox(); c = (204 + (6 if k == "schwert" else 2), b[1] + 52); im.crop((c[0] - 50, c[1] - 48, c[0] + 50, c[1] + 52)).resize((256, 256), Image.LANCZOS).save(f"{out}/bild_{k}.png")
for f in os.listdir(ger): Image.open(f"{ger}/{f}").save(f"{out}/{f}")
# Katapultbild aus den Einzelteilen
s = Image.new("RGBA", (700, 700)); g = [Image.open(f"{ger}/katapult_{n}.png").convert("RGBA") for n in ("rad", "arm_1", "gestell")]; o = (330, 560)
a = Image.new("RGBA", (700, 700)); a.paste(g[1], (int(o[0] + 12 - 312), int(o[1] - 93 - 96)), g[1]); a = a.rotate(-14, center=(o[0] + 12, o[1] - 93)); s.alpha_composite(a); s.alpha_composite(g[2], (o[0] - 300, o[1] - 330))
for x in (-120, 120): s.alpha_composite(g[0], (o[0] + x - 66, o[1] - 54 - 66))
s.crop((100, 210, 560, 670)).resize((256, 256), Image.LANCZOS).save(f"{out}/bild_katapult.png")
