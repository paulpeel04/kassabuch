"""Übernimmt gerenderte Geräte und Knöpfe und schneidet die Knopfbilder der Truppen aus großen Einzelbildern. Aufruf:
python packen.py <geräteordner|-> <ziel> [<truppe> <einzelbild> <x> <y> <breite> ...]"""
import sys, os
from PIL import Image
ger, out, rest = sys.argv[1], sys.argv[2], sys.argv[3:]
if ger != "-":
    for f in os.listdir(ger): Image.open(f"{ger}/{f}").save(f"{out}/{f}")
for k, f, x, y, w in zip(*[iter(rest)] * 5):
    x, y, w = int(x), int(y), int(w); Image.open(f).convert("RGBA").crop((x, y, x + w, y + w)).resize((256, 256), Image.LANCZOS).save(f"{out}/bild_{k}.png")
