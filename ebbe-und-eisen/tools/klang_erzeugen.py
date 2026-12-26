#!/usr/bin/env python3
"""Erzeugt alle Klänge und beide Musikstücke von "Ebbe & Eisen" rein rechnerisch.

Aufruf:  python3 tools/klang_erzeugen.py   (braucht numpy und ffmpeg)
"""
import os, subprocess, wave
import numpy as np

SR = 32000
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets", "audio")
rng = np.random.default_rng(7)


def t(d): return np.arange(int(SR * d)) / SR
def noise(d): return rng.uniform(-1, 1, int(SR * d))
def env(d, a=0.004, k=6.0):
    x = t(d); return np.minimum(x / a, 1) * np.exp(-k * x / d)
def lp(x, fc):
    a = 1 - np.exp(-2 * np.pi * np.broadcast_to(fc, x.shape) / SR); y = np.empty_like(x); s = 0.0
    for i in range(len(x)):
        s += a[i] * (x[i] - s); y[i] = s
    return y
def hp(x, fc): return x - lp(x, fc)
def sweep(d, f0, f1): return np.sin(2 * np.pi * np.cumsum(np.geomspace(f0, f1, int(SR * d))) / SR)
def mix(*parts):
    n = max(int(o * SR) + len(p) for o, p in parts); y = np.zeros(n)
    for o, p in parts:
        i = int(o * SR); y[i:i + len(p)] += p
    return y
def pluck(f, d, bright=0.5, damp=0.996):
    n = int(SR / f); buf = lp(rng.uniform(-1, 1, n), 1200 + 5000 * bright); y = np.empty(int(SR * d))
    for i in range(len(y)):
        j = i % n; y[i] = buf[j]; buf[j] = damp * 0.5 * (buf[j] + buf[(j + 1) % n])
    return y / (np.abs(y).max() + 1e-9) * np.minimum(1, (d - t(d)) / 0.05)
def drum(f=70, d=0.45): return sweep(d, f * 2.2, f) * env(d, 0.002, 6) + 0.25 * lp(noise(d), 900) * env(d, 0.001, 22)
def flute(f, d, v=0.012):
    x = t(d); ph = 2 * np.pi * f * x + v * f / 5 * np.sin(2 * np.pi * 5 * x) * np.minimum(x / 0.4, 1)
    e = np.minimum(x / 0.09, 1) * np.minimum((d - x) / 0.12, 1)
    return (np.sin(ph) + 0.22 * np.sin(2 * ph) + 0.08 * np.sin(3 * ph) + 0.05 * lp(noise(d), 3000)) * e
def drone(f, d):
    x = t(d); return sum(np.sin(2 * np.pi * f * k * x + k) / k ** 1.6 * (1 + 0.25 * np.sin(2 * np.pi * (0.13 + .05 * k) * x)) for k in range(1, 7))


SFX = {
    "schuss": lambda: mix((0, 0.8 * pluck(98, 0.35, .9, .985)), (0, 0.6 * hp(noise(.22), 900) * env(.22, .003, 9)), (0, 0.6 * drum(90, .2))),
    "treffer": lambda: mix((0, 0.7 * lp(noise(.16), 1800) * env(.16, .001, 10)), (0, 0.8 * sweep(.14, 260, 90) * env(.14, .001, 7))),
    "mauer": lambda: mix((0, drum(62, .35)), (0.02, 0.8 * lp(noise(.5), 1400) * env(.5, .002, 8)), (0.12, 0.3 * lp(noise(.3), 2600) * env(.3, .002, 8))),
    "explosion": lambda: mix((0, 1.1 * drum(42, .9)), (0, 1.2 * lp(noise(1.1), np.geomspace(4200, 180, int(SR * 1.1))) * env(1.1, .002, 5))),
    "platsch": lambda: mix((0, 0.9 * hp(lp(noise(.5), np.geomspace(1200, 4200, int(SR * .5))), 400) * env(.5, .03, 7)), (.03, .4 * sweep(.2, 220, 640) * env(.2, .01, 7))),
    "feuer": lambda: mix((0, lp(noise(.9), 1500) * env(.9, .06, 4)), *[(rng.uniform(.05, .8), .7 * noise(.012)) for _ in range(16)]),
    "netz": lambda: mix((0, .8 * hp(lp(noise(.3), 3500), 700) * env(.3, .06, 6)), (.1, .4 * pluck(196, .3, .3, .98))),
    "rollen": lambda: lp(noise(.7), 340) * env(.7, .03, 3) * (1.6 + np.sin(2 * np.pi * 13 * t(.7))) * 2.4,
    "glocke": lambda: sum(np.sin(2 * np.pi * 196 * r * t(3.0)) * np.exp(-t(3.0) * k) * a for r, k, a in [(.5, .9, .5), (1, 1.2, .8), (1.19, 1.6, .5), (1.5, 2, .35), (2, 2.4, .4), (2.74, 3.6, .25), (5.4, 6, .12)]) * np.minimum(t(3.0) / .002, 1),
    "taler": lambda: mix((0, .5 * np.sin(2 * np.pi * 1870 * t(.18)) * env(.18, .001, 7)), (.05, .5 * np.sin(2 * np.pi * 2490 * t(.25)) * env(.25, .001, 7))),
    "klick": lambda: mix((0, .7 * lp(noise(.05), 2600) * env(.05, .001, 7)), (0, .5 * sweep(.06, 520, 300) * env(.06, .001, 6))),
    "horn": lambda: sum(np.sin(2 * np.pi * 116.5 * k * t(1.3) + .3 * np.sin(2 * np.pi * 4 * t(1.3))) / k ** 1.1 for k in range(1, 8)) * np.minimum(t(1.3) / .16, 1) * np.minimum((1.3 - t(1.3)) / .4, 1),
    "aufstellen": lambda: mix((0, .7 * drum(120, .16)), (.09, .6 * drum(150, .16)), (0, .3 * pluck(294, .4, .5))),
    "hammer": lambda: mix(*[(o, .8 * (np.sin(2 * np.pi * 1400 * t(.12)) * .3 + lp(noise(.12), 2400)) * env(.12, .001, 9)) for o in (0, .22, .44)]),
    "faellt": lambda: mix((0, .5 * sweep(.25, 420, 130) * env(.25, .005, 5)), (.12, .7 * drum(80, .2))),
    "klemmt": lambda: mix(*[(o, .7 * pluck(f, .2, .9, .95)) for o, f in ((0, 311), (.07, 233), (.14, 185))]),
    "sieg": lambda: mix(*[(o, .55 * pluck(f, 1.6, .7) + 0) for o, f in ((0, 293.7), (.16, 370), (.32, 440), (.5, 587.3), (.5, 440), (.82, 740), (.82, 587.3))], (.5, .3 * flute(587.3, 1.3)), (0, drum(70)), (.5, drum(70))),
    "niederlage": lambda: mix(*[(o, .6 * pluck(f, 1.8, .3)) for o, f in ((0, 293.7), (.35, 261.6), (.7, 233.1), (1.1, 146.8), (1.1, 220))], (1.1, drum(50, .9))),
}

D3 = 146.83
def hz(st): return D3 * 2 ** (st / 12)


def song(bpm, bars, chords, arp, melody, drums, drone_level):
    beat = 60 / bpm; total = bars * 4 * beat; y = np.zeros(int(SR * (total + 3)))
    def add(at, s, g):
        i = int(at * SR); y[i:i + len(s)] += g * s[:len(y) - i]
    add(0, drone(hz(-24), total), .05 * drone_level); add(0, drone(hz(-12), total), .03 * drone_level)
    cache = {}
    def pk(st, d, b):
        if (st, d, b) not in cache: cache[(st, d, b)] = pluck(hz(st), d, b)
        return cache[(st, d, b)]
    for b in range(bars):
        root, third, fifth = chords[b % len(chords)]
        add(b * 4 * beat, pk(root - 12, 2.4, .35), .34)
        for k, idx in enumerate(arp):
            if idx is None: continue
            st = [root, third, fifth, root + 12, third + 12, fifth + 12][idx]
            add((b * 4 + k * 4 / len(arp)) * beat, pk(st, 1.4, .55), .17 + .04 * (k % 4 == 0))
        for k, c in enumerate(drums):
            at = (b * 4 + k * 4 / len(drums)) * beat
            if c == "D": add(at, drum(58, .5), .5)
            if c == "d": add(at, drum(95, .25), .26)
            if c == "s": add(at, hp(noise(.07), 3000) * env(.07, .002, 7), .1)
    pos = 0.0
    for st, ln in melody:
        if st is not None: add(pos * beat, flute(hz(st), ln * beat * .96), .12)
        pos += ln
    n = int(total * SR); y[:len(y) - n] += y[n:]   # Ausklang an den Anfang falten: nahtlose Schleife
    y = y[:n]; echo = np.zeros_like(y)
    for dl, g in ((.19, .22), (.31, .16), (.47, .1)): echo += g * np.roll(y, int(dl * SR))
    return y + lp(echo, 2600)


def musik_menue():
    ch = [(0, 3, 7), (-2, 2, 5), (3, 7, 10), (-4, 0, 3), (0, 3, 7), (5, 9, 12), (-2, 2, 5), (0, 3, 7)]
    mel = [(None, 4), (12, 1.5), (14, .5), (15, 2), (14, 1), (10, 1), (7, 2), (None, 4), (12, 1.5), (10, .5), (7, 2), (9, 1.5), (12, .5), (17, 2), (14, 2), (10, 1), (9, 1), (12, 4)]
    return song(74, 16, ch, [0, 2, 3, 4, 3, 2, 1, 2], mel + mel, "D...d...", 1.0)


def musik_kampf():
    ch = [(0, 3, 7), (0, 3, 7), (-2, 2, 5), (0, 3, 7), (3, 7, 10), (-2, 2, 5), (5, 8, 12), (7, 10, 14)]
    mel = [(None, 8), (12, .5), (12, .5), (15, 1), (14, 1), (10, 1), (12, 3), (None, 1), (15, 1), (17, .5), (15, .5), (14, 1), (10, 1), (14, 2), (10, 2), (17, 1.5), (15, .5), (12, 2), (14, 1), (10, 1), (7, 2)]
    return song(112, 16, ch, [0, None, 2, 3, 0, 2, None, 3], mel + mel, "D.sdD.dsDsd.D.ds", .8)


def save(name, y, peak=.82):
    y = np.tanh(y / (np.abs(y).max() + 1e-9) * 1.25); y = y / np.abs(y).max() * peak
    tmp = os.path.join(OUT, name + ".wav")
    with wave.open(tmp, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((y * 32767).astype("<i2").tobytes())
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", tmp, "-c:a", "libvorbis", "-q:a", "3", tmp[:-4] + ".ogg"], check=True); os.remove(tmp)


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    for name, fn in SFX.items(): save(name, fn())
    save("musik_menue", musik_menue(), .7); save("musik_kampf", musik_kampf(), .7)
    print("fertig:", len(SFX) + 2, "Dateien")
