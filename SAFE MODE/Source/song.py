"""SAFE MODE. 172 BPM, D minor. She has been wiped clean, and the breaks come back as she remembers."""
import os, sys; from pathlib import Path
sys.path[:0] = [str(Path(__file__).resolve().parents[2] / "engine"), str(Path(__file__).resolve().parent)]; sys.dont_write_bytecode = True
from concurrent.futures import ProcessPoolExecutor
from functools import lru_cache
import numpy as np
import kit
from bank import note
from instruments import over
from mix import Track, mix
from pattern import breaks, rng, strokes
from play import Part, bend, clashes
from voices import S, ease, hp, hz, lp, move, noise, peq, phase, sin, tm
from words import BUILD, DROP, HOOK, INTRO, OUT as LAST, V1, V2, VOICING
if os.environ.get("SINGER"): sys.path.insert(0, os.environ["SINGER"]); from singer import sing       # the released version has a private singer
else: from voice import sing
BPM, BARS = 172, 129; T = 60 / BPM; U = T / 4; OUT = Path(__file__).resolve().parent / "build"
FORM = [("blank", 0, 8), ("verse 1", 8, 24), ("hook", 24, 40), ("break 1", 40, 56), ("verse 2", 56, 72), ("build", 72, 80), ("drop", 80, 96), ("break 2a", 96, 104), ("break 2b", 104, 112), ("break 2c", 112, 120), ("out", 120, 129)]
SONG = "DDBB" + "DBFCDBGA" + "BCDFBCGA" + "DBFCDBFA" + "DBFCDBGA" + "GBCA" + "BCDFBCGA" + "DBFC" + "DDBA" + "BCDF" + "BCDB" + "D"     # one chord for two bars
prog = lambda b: SONG[b // 2]; root = lambda b: VOICING[prog(b)][0]; tones = lambda b: VOICING[prog(b)][1]
P = lambda name, **k: Part(BPM, BARS * 4 + 4, name, **{**dict(loose=0.), **k}); sec = lambda b, a=0.: (b * 16 + a) * U
fade = lambda b, lo, hi: float(np.clip((b - lo) / (hi - lo), 0, 1))


# ---- her
SOFT = dict(glide=.085, scoop=1.1, vib=.35, breath=1.4, flat=.2, bright=1.8, clear=.5)
FULL = dict(glide=.07, scoop=1.4, vib=.4, breath=1.1, flat=.25, bright=1.9, clear=.45)
import json; PICKS = json.loads((Path(__file__).resolve().parent / "takes.json").read_text())      # which of many takes the private singer uses for each line
NEW = dict(sung=True, crisp=.6, clear=.6, mouth=dict(tight=.8, wide=0., sharp=0.))
def cap(x):
    """No t or k louder than the vowels: turn down the few milliseconds that spike."""
    from scipy.ndimage import maximum_filter1d, uniform_filter1d; e = maximum_filter1d(abs(hp(x, 2800, 2)), 145); v = np.sqrt((x[abs(x) > .02] ** 2).mean()); return x * uniform_filter1d(np.minimum(1, 2.2 * v / np.maximum(e, 1e-6)), 97).astype("f4")
ENDS = {"am i awake": "ae m ay ah w ey pau k hh", "i am awake": "ay ae m ah w ey k hh", "nothing here can break": "n ah th ih ng hh ih r k ae n b r ey pau k hh"}      # spelled by hand, with a gap and a puff of air so the last letter is heard
def pick(text, ev): return PICKS.get(f"{text}|{ev}", PICKS.get(text, 0))
@lru_cache(None)
def line(text, ev, spell=None, **k): t, x = sing(text, [(a * U + 1., m, d * U * .97) for a, m, d in ev], spell=spell or ENDS.get(text), **{**k, **NEW, "other": pick(text, ev)}); return t, cap(x)
def crush(x, rate, bits): k = int(S / rate); return np.round(np.repeat(x[::k], k, 0)[:len(x)] * 2 ** bits) / 2 ** bits
def third(b, m): return max(t + o for t in tones(b) for o in (-12, 0, 12) if 3 <= m - t - o <= 9)
def girl(share=0, of=1):
    p = P("girl"); turn = iter(range(999))
    def say(b, l, g=1., wide=0., high=0., under=0., style=SOFT, **k):
        if next(turn) % of != share: return
        k = {**style, **k}; t, x = line(*l, **k); p.put(sec(b) - 1 + t, x, g)
        for a, m, d in l[1]: p.log.append((b * 4 + a / 4, m, d / 4 * .95, "girl"))
        if wide:
            for s in (-1, 1): t, y = line(*l, **{**k, "cents": 11 * s, "seed": 5 + s, "head": 1 + .03 * s}); p.put(sec(b) - 1 + t + .01 + .005 * s, y, g * wide, .85 * s)
        if high: t, y = line(*l, **{**k, "octave": 1, "head": 1.1, "breath": 1.5, "seed": 9}); p.put(sec(b) - 1 + t, y, g * high, .25)
        if under:
            low = (l[0], tuple((a, third(b + int(a // 16), m), d) for a, m, d in l[1]), l[2])
            for s in (-1, 1): t, y = line(*low, **{**k, "cents": 7 * s, "seed": 20 + s, "head": .97}); p.put(sec(b) - 1 + t + .006 * (s + 1), y, g * under, .6 * s)
    for b, l in zip((1, 3, 6), INTRO): say(b, l, .7, breath=2.4, vib=.1)
    for i, l in enumerate(V1): say(8 + 2 * i, l, .85, wide=.12 if i > 3 else 0)
    for i, l in enumerate(HOOK): say(24 + 2 * i, l, .95, wide=.28, under=.3 if i > 3 else 0)
    for i, l in enumerate(V2): say(56 + 2 * i, l, 1.2, wide=.16, under=.25 if i in (5, 7) else 0)
    for i, l in enumerate(BUILD): say(72 + 2 * i, l, .95 + .05 * i, wide=.2 + .08 * i, under=.12 * i, style=FULL)
    for i, l in enumerate(DROP): say(80 + 2 * i, l, 1.15, wide=.36, high=.14 if i > 3 else 0, under=.34 if i > 1 else 0, style=FULL, rasp=.15 if i > 3 else 0.)
    say(120, LAST[0], .8); say(124, LAST[1], .8); say(128, LAST[2], .8); return p


def echo():
    """What is left of her in the machine: the word awake, cut up."""
    p = P("echo"); R = rng("safe echo", 3)
    def bit(l, k, long=2., shift=0, how=SOFT):
        t, x = line(*l, **how); i = int((1 + l[1][k][0] * U - t) * S) - 900; y = x[max(0, i):i + int(long * U * S * 2 ** (shift / 12))]
        if shift: q = np.arange(0, len(y) - 1, 2 ** (shift / 12)); y = np.interp(q, np.arange(len(y)), y)
        y = y.copy(); n = min(len(y) // 4, 500); y[:100] *= np.linspace(0, 1, 100); y[-n:] *= np.linspace(1, 0, n); return y
    A = HOOK[7]                                                              # am, i, a, wake
    tune = dict(D=(5, 8, 1), B=(1, 5, 8), F=(-1, 4, 8), C=(-1, 3, 6), A=(0, 3, 8), G=(1, 5, 6))      # half steps from the C sharp she sang to a note in the chord
    for b in range(40, 56):
        c = tune[prog(b)]; w = [((0, 2, 1.5, 0), (3, 3, 4.5, c[0]), (10, 3, 2.5, c[1])), ((0, 3, 2.8, c[2]), (6, 3, 1.8, c[1]), (8, 2, .9, 0), (9, 2, .9, 0), (10, 3, 5, c[0]))][b % 2]
        for j, (a, k, d, s) in enumerate(w): p.put(sec(b, a), crush(bit(A, k, d, s - 3 if k == 2 else s), 14000, 8), .55 + .4 * fade(b, 40, 48), (-.4, .4, 0)[j % 3])
        if b % 4 == 3: [p.put(sec(b, 12 + j / 2), bit(A, 3, .48, c[0] + (12 if j > 3 else 0)), .5, .7 * (-1) ** j) for j in range(8)]
    for c, V, k in ((24, HOOK, SOFT), (56, V2, SOFT), (80, DROP, FULL)):
        for i, l in enumerate(V):
            if c == 80 and i == 7: continue
            if c != 56 or i % 2:
                for j, a in enumerate((29, 32, 35)): p.put(sec(c + 2 * i, a), hp(bit(l, len(l[1]) - 1, 2.6, 0, k), 600), .3 * .65 ** j, (-.8, .8, -.5)[j])
    for b in (94, 95): [p.put(sec(b, a), bit(DROP[7], 3, .9, (0, 0, 12, 0)[int(a) % 4], FULL), .3, .6 * (-1) ** int(a)) for a in range(8, 16)]
    return p


# ---- low end
HITS = []; FAST = {96: breaks(seed=31, kit=1, wild=1., hold=.35, bars=4, step=1), 80: breaks(seed=12, kit=0, wild=.75, hold=.55, bars=4, step=1), 40: breaks(seed=5, kit=0, wild=.45, hold=.6, bars=4), 112: breaks(seed=44, kit=1, wild=1., hold=.3, bars=4, step=1)}
@lru_cache(None)
def gabber(m, d, dirt=1.):
    t = tm(d + .01); f = float(hz(m)); s = sin(phase(f + 230 * np.exp(-t / .016) + 1400 * np.exp(-t / .0016)))
    def tear(x):
        for lo, mid, k in ((70, 420, 22), (120, 760, 10)): x = np.tanh(k * dirt * x + .2) - np.tanh(.2); x = peq(x - .8 * lp(x, lo / 4, 1), mid / 4, .8, 7); x = x / (abs(x).max() + 1e-9)
        return np.tanh(2.2 * x)
    b = lp(hp(over(s * (1 + .5 * np.exp(-t / .03)), tear), 120, 3), 8000); low = lp(np.tanh(1.8 * s), 125, 3); b *= .85 * low.std() / b.std()
    return np.tanh(1.1 * (b * (.45 + .55 * np.exp(-t / .13)) + .95 * low * (.5 + .5 * np.exp(-t / .16)))) * ease(t / .0006) * ease((t[-1] - t) / .02)
def kicks():
    p = P("kicks")
    def hit(b, a, x, g=1.): p.put(sec(b, a), x, g); HITS.append((sec(b, a), min(1., g)))
    for b in range(28, 40): hit(b, 0, lp(kit.hit("kick2", 0), 900), .4)       # a heart
    for lo, hi, key in ((44, 56, 40), (80, 96, 80), (96, 104, 96)):
        for b in range(lo, hi):
            for a, _, c in strokes(FAST[key])(b - (40 if key == 40 else key)):
                if c in "Kk": hit(b, a, kit.hit("kick", int(a) % 4), .95 if key > 40 else .7)
    for b in range(56, 72): [hit(b, a, kit.hit("kick2", int(a) % 4), .8) for a in ((0, 10) if b % 2 == 0 else (0, 3, 11))]
    for b in range(72, 79): [hit(b, a, kit.hit("kick", 0), .5 + .4 * fade(b, 72, 79)) for a in ((0, 8) if b < 76 else (0, 4, 8, 12))]
    for b in range(104, 112): [hit(b, a, gabber(38 if prog(b) == "D" else root(b), 1.9 * U, .8)) for a in ((0, 10) if b % 2 == 0 else (0, 3, 10))]
    for b in range(112, 120):
        for a in ((0, 4, 8, 12) if b < 119 else (0, 2, 4, 6)): hit(b, a, gabber(root(b), 2.7 * U if b < 119 else 1.8 * U, .9), .8)
    return p


def bass():
    p = P("bass")
    def low(b, a, m, d, inst="long_808", v=0, g=1., dive=0, ms=90):
        x = note(inst, m, round(d * U, 5), .95, v, int(a) % 5); x = bend(x, dive, ms) if dive else x; p.put(sec(b, a), x, g); p.log.append((b * 4 + a / 4, m, d / 4, inst))
    for b in range(8, 24, 2): low(b, 0, root(b), 30, "sub", 0, .55)
    for b in range(24, 40, 2): low(b, 0, root(b), 15, "long_808", 1, .75); low(b, 16, root(b), 13, "long_808", 1, .7)
    for b in range(40, 56, 2): low(b, 0, root(b), 21, "reese", 0, .5 + .45 * fade(b, 40, 48)); low(b, 22, root(b), 9.5, "reese", 0, .5 + .45 * fade(b, 40, 48), 5)
    for b in range(56, 72):
        r = root(b)
        for a, d, v in (((0, 9.5, 0), (10, 5.8, 0)) if b % 2 == 0 else ((0, 2.8, 0), (3, 7.6, 0), (11, 4.8, 7))): low(b, a, r, d, dive=v, g=.72)
    for b in range(72, 78, 2): low(b, 0, root(b), 31, "reese", 0, .8)
    low(78, 0, 33, 24, "reese", 0, .8)
    for b in range(80, 96):
        r = root(b); up = r + 12 if r <= 36 else r
        for a, d, m, i, v in (((0, 5.8, r, "long_808", 0), (6, 3.8, r, "fuzz_bass", 0), (10, 5.8, r, "long_808", 0)) if b % 2 == 0 else ((0, 2.8, r, "long_808", 0), (3, 4.8, r, "fuzz_bass", 0), (8, 3.8, r, "long_808", 0), (12, 1.8, up, "fuzz_bass", 0), (14, 1.9, r, "fuzz_bass", -5))): low(b, a, m, d, i, 0, 1., v)
    for b in range(96, 104):
        r = root(b)
        for a, d, i, v in (((0, 2.8, "shear", 0), (3, 2.8, "mandible", 0), (6, 3.8, "shear", 0), (10, 5.8, "mandible", 0)) if b % 2 == 0 else ((0, 1.8, "mandible", 0), (2, 1.8, "mandible", 0), (4, 3.8, "shear", 5), (8, 3.8, "snarl", 0), (12, 3.8, "shear", -7))): low(b, a, r, d, i, 0, 1., v)
    for b in range(104, 112):
        r = 26 if prog(b) == "D" else root(b)
        for a, d, i, var, v in (((2, 7.6, "shear", 1, 0), (12, 3.8, "mandible", 0, -5)) if b % 2 == 0 else ((1, 1.8, "mandible", 0, 0), (5, 1.6, "snarl", 0, 0), (6.67, 1.6, "snarl", 0, 0), (8.33, 1.6, "snarl", 0, 0), (12, 3.9, "shear", 2, 12))): low(b, a, r, d, i, var, 1.15, v)
    for b in range(112, 119): [low(b, a, root(b), 1.9, "fuzz_bass", 0, .95) for a in (2, 6, 10, 14)]
    for b in range(120, 128, 2): low(b, 0, root(b), 30, "sub", 0, .55)
    return p


# ---- drums
def chops():
    p = P("chops")
    for lo, hi, z, g in ((40, 56, 40, 1.5), (80, 96, 80, 2.4), (96, 104, 96, 1.4), (104, 112, 96, .8), (112, 120, 112, 1.5)):
        for b in range(lo, hi):
            for a, d, v in FAST[z](b - lo): p.put(sec(b, a), kit.chop(v["chop"], v["index"], round(d * U, 5), v["pitch"], v["rev"]), v["v"] * g, v.get("pan", 0))
    i, j = int(sec(40) * S), int(sec(48) * S); x = p.a[i:j]; n = np.arange(len(x)) / len(x); x[:] = move(x.astype("f4"), 250 * 60 ** n, .8, 0)[:len(x)] * (.5 + .5 * n)[:, None]      # they arrive from behind a wall
    i, j = int(sec(96) * S), int(sec(120) * S); x = p.a[i:j]; p.a[i:j] = over(x, lambda q: np.tanh(1.8 * q), 2)[:len(x)]
    i, j = int(sec(80) * S), int(sec(96) * S); p.a[i:j] -= .3 * hp(p.a[i:j], 2200, 1); return p                                            # room for her


def tops():
    p = P("tops", loose=1.); R = rng("safe tops", 2); h = lambda b, a, name, g, pan=0., v=None: p.put(sec(b, a), kit.hit(name, int(R.integers(4)) if v is None else v), g * R.uniform(.93, 1.05), pan)
    for b in range(32, 40): h(b, 8, "rim", .3, .2); [h(b, a, "hat", .1, .4) for a in (4, 12)]
    for b in range(56, 72):
        h(b, 8, "snare", .55); h(b, 8, "clap", .4); [h(b, a, "hat", .24 if a % 4 == 0 else .16, .2) for a in range(0, 16, 2)]
        if b % 4 == 3: [h(b, a, "hat", .16, .5 * np.sin(2 * a), 0) for a in (12.5, 13, 13.33, 13.67, 14, 14.25, 14.5, 14.75, 15, 15.5)]
        if b % 4 == 1: h(b, 13, "perc", .22, -.5); h(b, 5, "ghost", .4)
    for b in range(72, 79):
        step = 8 if b < 74 else 4 if b < 76 else 2 if b < 78 else 1
        for a in np.arange(0, 16, step): h(b, a, "snare2", .16 + .4 * fade(b + a / 16, 72, 79), 0, int(a) % 4)
    for lo, hi in ((80, 104), (112, 120)):
        for b in range(lo, hi):
            for a in (4, 12): h(b, a, "snare", .5)
            for a in range(0, 16, 4 if lo == 80 and b < 96 else 2): h(b, a, "ride" if b % 8 > 5 and b > 95 else "hat", .16, .35)
            if b >= 112: [h(b, a, "open", .35, -.15) for a in (2, 6, 10, 14)]
    for b in range(104, 112): h(b, 8, "snare", .95); h(b, 8, "clap", .7); [h(b, a, "hat", .16, .4) for a in range(0, 16, 2)]
    for b in (48, 56, 80, 88, 96, 104, 112, 116): h(b, 0, "crash", .55, .2)
    return p


# ---- colour
def keys():
    """An old upright, always playing for her."""
    p = P("keys", loose=5.)
    for b in range(0, 128, 2):
        if 40 <= b < 56 or 80 <= b < 120: continue
        c = tones(b); v = .42 if b < 24 or b >= 120 else .55; low = root(b) + 12 if root(b) < 36 else root(b); low = max(low, 38)
        p.chord("concourse", b * 4, [low] + c[:3], 7.6, v, 1., 45, wide=.35)
        pat = [(6, 3), (10, 1), (14, 2), (20, 3), (26, 1)] if b >= 24 and b < 120 else [(12, 3), (22, 2)]
        p.tune("felt", [(b * 4 + a / 4, c[k] + (12 if k < 2 else 0), 1.6) for a, k in pat], v, .8, ring=1.5, wide=.5)
    for b in range(80, 96): [p.chord("piano", b * 4 + a / 4, tones(b), .5, .85, .9, 4, wide=.5) for a in ((0, 6, 12) if b % 2 == 0 else (2, 8, 11))]
    return p


def pads():
    p = P("pads")
    for b in range(4, 128, 2):
        if 104 <= b < 112: p.chord("choir", b * 4, tones(b), 7.8, .9, 1.1, 0, wide=.8); continue
        g = .35 if b < 24 or b >= 120 else .6 if b < 40 or 56 <= b < 72 else .9
        p.chord("wide_pad" if b < 56 or b >= 120 else "choir", b * 4, tones(b), 7.8, .6, g, 0, wide=.7)
    for b in range(72, 78): p.chord("saw_chord", b * 4, tones(b), 3.9, .7, .3 + .5 * fade(b, 72, 78), 0, wide=.8)
    for b in [*range(80, 104), *range(112, 120)]: [p.chord("saw_chord", b * 4 + a / 4, tones(b), d / 4, .85, .85, 0, wide=.85) for a, d in (((0, 7.8), (8, 7.6)) if b < 88 else ((0, 5.6), (6, 5.6), (12, 3.6)))]
    return p


def bits():
    """Small bright things: memory coming back one note at a time."""
    p = P("bits", loose=1.)
    def arp(b, inst, steps, g, up): c = sorted(tones(b)); [(p.put(sec(b, a), note(inst, c[(i * 3 + b) % 4] + up, .25, .75, 0, i % 5), g, .6 * np.sin(1.7 * i + b)), p.log.append((b * 4 + a / 4, c[(i * 3 + b) % 4] + up, .2, inst))) for i, a in enumerate(steps)]
    for b in range(16, 24): arp(b, "music_box", (4, 11), .5, 12)
    for b in range(24, 40): arp(b, "music_box", (2, 7, 12) if b % 2 else (4, 10), .7, 12)
    for b in range(40, 56): arp(b, "kalimba", (0, 3, 6, 8, 11, 14), .8, 12); (b >= 48) and arp(b, "blip", range(1, 16, 2), .35, 12)
    for b in range(64, 72): arp(b, "music_box", (3, 9, 13), .6, 12)
    for b in range(76, 79): arp(b, "blip", range(16), .3 + .1 * (b - 76), 12)
    for b in [*range(88, 104), *range(112, 120)]: arp(b, "blip", range(16), .5, 12)
    return p


def lead():
    p = P("lead"); song = lambda inst, b, l, up, g, v=.8, var=0: p.tune(inst, [(b * 4 + a / 4, m + up, d / 4) for a, m, d in l], v, g, .1, var, slide=.4)
    A = [((0, 69, 6), (6, 72, 4), (10, 74, 12), (24, 72, 4), (28, 69, 4)), ((0, 70, 10), (12, 69, 4), (16, 65, 14)), ((0, 67, 6), (6, 69, 4), (10, 72, 12), (24, 69, 4), (28, 67, 4)), ((0, 67, 10), (12, 64, 4), (16, 67, 14))]
    Z = [((0, 74, 6), (6, 77, 4), (10, 81, 10), (20, 79, 4), (24, 77, 4), (28, 74, 4)), ((0, 77, 6), (6, 74, 4), (10, 77, 6), (16, 81, 8), (24, 77, 4), (28, 74, 4)), ((0, 72, 6), (6, 77, 4), (10, 79, 10), (20, 77, 4), (24, 72, 8)), ((0, 76, 6), (6, 79, 4), (10, 84, 10), (20, 79, 4), (24, 76, 8))]
    for i in range(4): song("skylight", 40 + 2 * i, A[i], 0, 1.1)
    for i in range(3): song("skylight", 48 + 2 * i, A[i], 0, .8); song("lead_far", 48 + 2 * i, A[i], 0, .6)
    song("lead_far", 54, ((0, 69, 10), (12, 67, 4), (16, 73, 13)), 0, .8)
    for i in range(4): song("lead_sun", 96 + 2 * i, Z[i], 0, 1.7)
    for i, b in enumerate((104, 106)): song("lead_far", b, ((0, 62, 14), (16, 65, 8), (24, 69, 7)), 0, 1.4)
    song("lead_far", 108, ((0, 70, 14), (16, 69, 14)), 0, 1.4); song("lead_far", 110, ((0, 69, 14), (16, 73, 13)), 0, 1.5)
    for i in range(4):                                                        # her hook, back in full, with nobody singing
        l = HOOK[i][1]; song("lead_sun", 112 + 2 * i, l, 12, 1.6); song("pulse_lead", 112 + 2 * i, l, 0, .8)
    return p


def junk():
    p = P("junk"); R = rng("safe junk", 7)
    def beep(at, f, d, g=1., pan=0.): t = tm(d); p.put(at, np.sign(sin(f * t)) * .25 * ease(t / .002) * ease((d - t) / .004), g, pan)
    beep(sec(0, 0), 880, .16, .8)
    t = tm(sec(24)); p.put(0, lp(noise(R, len(t), 2), 1200) * (.02 * ease(t / 2) * ease((t[-1] - t) / 3))[:, None], 1.)      # an empty room
    for b, d in ((39, 1), (55, 1), (76, 3), (95, 1), (103, 1), (111, 1)): t = tm(sec(d)); u = t / t[-1]; p.put(sec(b), move(noise(R, len(t), 2), 400 + 8000 * u ** 2, 1.5, 1) * (u ** 2 * np.minimum(1, (1 - u) / .01))[:, None], .9)
    for b in (56, 80, 96, 104, 112, 120): t = tm(2.6); p.put(sec(b), np.tanh(2 * sin(phase(34 + 130 * np.exp(-t / .06))) * np.exp(-t / .55)) * ease(t / .003), .5)
    return p


CUTS = [(47, 12, 4, "loop", 1), (55, 12, 4, "loop", .5), (63, 14, 2, "hole", 0), (79, 8, 8, "hole", 0), (87, 12, 4, "loop", 1), (91, 14, 2, "loop", .5), (99, 8, 8, "loop", 2), (103, 12, 4, "loop", .25), (105, 12, 4, "loop", .5), (107, 8, 8, "back", 0), (111, 12, 4, "hole", 0), (115, 12, 4, "loop", .5), (119, 8, 8, "stop", 0)]
def cut(a, name):
    if name in ("girl", "junk"): return
    for b, st, n, kind, q in CUTS:
        i, j = round(sec(b, st) * S), round(sec(b, st + n) * S); x = a[i:j]; L = len(x); f = lambda z, w: z * np.minimum(1, np.minimum(np.arange(len(z)), np.arange(len(z))[::-1]) / w)[:, None]
        if kind == "hole": x *= np.maximum(0, 1 - np.arange(L) / 300)[:, None]
        elif kind == "back": x[:] = f(x[::-1].copy(), 96)
        elif kind == "stop":
            v = np.linspace(1, 0, L) ** .8; g = np.cumsum(v).clip(0, L - 1.01); k = g.astype(int); w = (g - k)[:, None]; x[:] = (x[k] * (1 - w) + x[k + 1] * w) * ease(np.arange(L)[::-1] / (.12 * L))[:, None]
        else: k = round(q * U * S); x[:] = np.tile(f(x[:k].copy(), 48), (-(-L // k), 1))[:L]; x[-96:] *= np.linspace(1, 0, 96)[:, None]


#              level rank send duck low give body
SET = dict(girl=(3.5, 1, .045, 0, 160), kicks=(0, 1, .015, 0, 27), bass=(-1.5, 2, .015, .6, 28, 4., 3.), chops=(-1, 2, .06, .15, 120), echo=(-4.5, 3, .16, .15, 250), lead=(-2.5, 3, .28, .35, 200, 6.), keys=(-4, 3, .22, .3, 60, 5.), pads=(-4, 4, .24, .6, 170, 8.), bits=(-8, 4, .3, .3, 300, 8.), tops=(-3, 3, .07, .1, 250), junk=(-9, 4, .15, .2, 30))
def one(job): name, *part = job; p = globals()[name](*part); cut(p.a, name); end = round(sec(128, 3.6) * S); p.a[end:] = 0; return name, p.a, p.log, HITS


if __name__ == "__main__":
    with ProcessPoolExecutor(4) as pool: 
        got = {}
        for n, a, l, k in pool.map(one, [*[("girl", i, 4) for i in range(4)], *[(n,) for n in SET if n != "girl"]]): got[n] = (got[n][0] + a, got[n][1] + l, k) if n in got else (a, l, k)
    class N: pass
    ps = []
    for n in SET: q = N(); q.name, q.log = n, got[n][1]; ps.append(q)
    c = clashes(ps, .4); print("clashes:", len(c), c[:40]); inside = lambda s: any(sec(b, a) < s < sec(b, a + n) for b, a, n, *_ in CUTS)
    mix({n: Track(got[n][0], *s) for n, s in SET.items()}, OUT / "SAFE MODE", [k for k in got["kicks"][2] if not inside(k[0])], -9., dict(seconds=2.2, size=.85, bass=.7, air=.8, lo=300, hi=9500), glue=.05, seconds=sec(128, 4), title="SAFE MODE", tail=1.2, sections=[(n, sec(a), sec(min(z, 128))) for n, a, z in FORM])
