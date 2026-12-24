"""BITE. 140 BPM dubstep in F minor. She has teeth, and a second her at the sides who will not stop talking."""
import sys; from pathlib import Path; HERE = Path(__file__).resolve().parent; sys.path[:0] = [str(HERE), str(HERE.parents[1] / "engine")]; sys.dont_write_bytecode = True
import numpy as np, kit; from functools import lru_cache; from concurrent.futures import ProcessPoolExecutor
from bank import note; from instruments import over; from mix import Track, mix; from pattern import breaks, rng; from play import Part, bend, clashes
from voices import S, bp, ease, hp, move, noise, peq, phase, sin, tm; from lines import *; from girl import phones, raw
TONES = dict(F=(56, 60, 65), D=(56, 61, 65), E=(55, 58, 63), C=(55, 60, 64)); ROOT = dict(F=29, D=37, E=39, C=36); OUT = HERE / "build"
P = lambda n, **k: Part(BPM, BARS * 4 + 6, n, **{**dict(loose=0.), **k}); sec = lambda b, a=0.: (b * 16 + a) * U; low_ = lambda b: (lambda m: m if m < 37 else m - 12)(ROOT[SONG[b]])      # the deep root
D1, B1, D2, Q2, B2, D3 = range(32, 48), range(48, 64), range(80, 96), range(96, 104), range(104, 112), range(116, 132); BUILDS = ((24, 32), (72, 80), (112, 116)); HALF = [*D1, *B1, *D2, *B2]; h8 = lambda b: (b - (32 if b < 48 else 80 if b < 96 else 116)) % 8


# ---- her
@lru_cache(None)
def say(l, take=None, **k):
    """A line, hard tuned. The bites get extra T."""
    return raw(l[0], [(1 + a * U, m, d * U * .96) for a, m, d in l[2]], TAKES.get(l[0], 0) if take is None else take, l[1] or " ".join(phones(l[0])), 2.4 if "bite" in l[0] else 1., **{**dict(glide=.012, scoop=0., vib=0., breath=.7, flat=.35, bright=2.3), **k})
def girl(share=0, of=1):
    p = P("girl")
    for b, a, l, g, wide, high in [*[(b, 0, l, g, w, o) for b, l, g, w, o in PLAN], *[(b, a, l, 1., .28, .1) for b, a, l in SPLIT]][share::of]:
        k = dict(talk=.6) if b < 24 or 64 <= b < 72 else {}; t, x = say(l, **k); at = sec(b, a) - 1; p.put(at + t, x, g); p.log.extend((b * 4 + (a + q) / 4, m, d / 4 * .9, "girl") for q, m, d in l[2])
        for s in (-1, 1): t, y = say(l, cents=13 * s, seed=5 + s, head=1 + .03 * s, **k); p.put(at + t + .010 + .005 * s, y, g * wide, .85 * s)
        if high: t, y = say(l, octave=1, head=1.1, breath=1.3, seed=9); p.put(at + t, y, g * high, .3)
    return p
#     the cat noise at 0:40: sounds, notes, take, and whether to drop the first syllable
CAT = ("ah n y aa", ((0, 66, 1.6), (1.6, 68, 3.)), 0, 1)
def ads():
    p = P("ads"); sp, n, tk, drop = CAT; t, x = say(("cat", sp, n), tk, head=1.03, talk=.6, breath=.6, glide=.03)
    if drop: k = int((1 + 1.6 * U - t - .085) * S); x = x[k:].copy(); x[:400] *= np.linspace(0, 1, 400); t = 1.
    p.put(sec(23, 8) - 1 + t, x, .5, -.3)
    for i, (b, a, w, ms) in enumerate(ADS):
        l = (w, WORD[w], tuple((j * 1.6, m, 1.3 if j < len(ms) - 1 else 2.8) for j, m in enumerate(ms))); ni = w == "nini"
        if ni:                                                                   # an n at the start of a breath sounds like an m, so sing "a nigh nigh" and drop the a
            l = (w, WORD[w], ((0, ms[0] - 2, 1.6), (1.6, ms[0], 2.2), (3.8, ms[1], 3.6))); t, x = say(l, 1, head=1.02, talk=.5, breath=.7); n = int((1 + 1.6 * U - t - .085) * S); x = x[n:].copy(); x[:400] *= np.linspace(0, 1, 400); t = 1.
        else: t, x = say(l, i % 3, head=1.04, talk=2.2, breath=1.1)
        at = sec(b, a) - 1 + t; s = .6 * (-1) ** i; far = b < 8 or 96 <= b < 104 or b >= 132
        p.put(at, x, .5 if b < 8 else .62 if b < 16 else .8 if far else 1.1 if ni else .95, s)
        for k in range(1, 4 if far else 2): p.put(at + (3 if far else 2) * k * U, hp(x, 700), (.28 if b < 8 else .45 if far else .25) * .6 ** (k - 1), s * (-1) ** k)
    return p
def bit(k, long, shift=0., rev=False, slow=0., of=None):
    """The k-th bite of the hook (or syllable k of another line) as a sample: any length, any pitch, backwards, or slowing down like a tape."""
    l = of or HOOK[0]; t, x = say(l); i = max(0, int((1 + l[2][k][0] * U - t) * S) - 900); n = int(long * U * S); y = np.interp(np.cumsum(2 ** (shift / 12) * np.linspace(1, 1 - slow, n)), np.arange(len(x) - i), x[i:], right=0.); e = min(n // 3, 500); y[:60] *= np.linspace(0, 1, 60); y[-e:] *= np.linspace(1, 0, e); return y[::-1].copy() if rev else y
#           step, which word, steps long, chord note, backwards
SRC = dict(B=(HOOK[0], 0), T=(HOOK[2], 4), C=(CLOSE, 0), P=(HOOK[2], 0))
GLITCH = [((0, "B", 1.9, 2), (3, "B", .9, 2), (4, "B", .9, 3), (6, "T", 3.8, 4), (12, "B", .9, 3), (13, "B", .9, 3), (14, "B", 1.9, 2)), ((0, "C", 2.8, 4), (3, "C", 2.8, 3), (6, "B", .9, 2), (7, "B", .9, 2), *((8 + i / 2, "B", .48, 2 + i) for i in range(4)), (12, "T", 3.8, 2)),
          ((0, "T", .9, 4), (1, "T", .9, 4), (2, "T", 1.9, 3), (6, "P", .9, 2), (7, "P", .9, 3), (8, "C", 3.8, 4, 1), *((12 + i * 4 / 3, "B", 1.3, (3, 3, 4)[i]) for i in range(3))), (*((i / 2, "B", .48, 2 + i // 4) for i in range(8)), (6, "T", 3.6, 4), (10, "C", 1.9, 3), (12, "C", .9, 3), (13, "C", .9, 3), (14, "C", 1.9, 2)),
          ((0, "C", 1.9, 4, 1), (2, "B", .9, 2), (3, "B", .9, 2), (6, "B", .9, 3), (8, "T", 1.9, 4), (10, "T", 1.9, 3), *((12 + i / 2, "P", .48, 2 + i % 4) for i in range(8))), ((0, "B", 3.8, 2), (4, "B", .9, 4), (5, "B", .9, 4), (8, "P", .9, 3), (9, "P", .9, 3), (10, "P", .9, 4), (12, "T", 3.8, 3))]
#       bars where she is cut up instead of singing, how loud, which patterns
CHOPPED = [(range(16, 24), .5, (0, 2, 5, 1)), (range(64, 68), .6, (5, 2)), ((41, 42, 43, 45, 46, 47), .8, (1, 0, 3, 4)), (B1, 1., (0, 1, 2, 3, 5, 4, 0, 3)), (range(84, 88), .8, (2, 3, 0, 4)), ((89, 90, 91, 93, 94, 95), .85, (4, 5, 3, 1)), (range(98, 104), .4, (5, 1)), (B2, 1., (3, 4, 2, 1)), ((117, 118, 119, 121, 122, 123), .8, (3, 1, 4, 0))]
def bits():
    p = P("bits"); f = lambda b, a, *k, g=1., s=0., **q: p.put(sec(b, a), bit(*k, **q), g, s)
    for z in (31, 79, 115): [f(z, a, 0, .9, 0, g=.8, s=(-.4, .4)[i % 2]) for i, a in enumerate((12, 13, 14, 15))]
    for z, l, k in ((29, HOOK[0], 0), (77, WIDE, 2), (113, HOOK[0], 0)):             # the end of a build: one syllable, faster and higher until it stops
        ev = [*np.arange(0, 8, 2), *np.arange(8, 16, 4 / 3), *np.arange(16, 24, 1), *np.arange(24, 32, .5)]
        for i, a in enumerate(ev): d = ([*ev, 32][i + 1] - a) * .95; m = (60, 64, 67, 72, 76)[min(4, int(a / 6.4))]; f(z, a, k, d, m - l[2][k][1], of=l, g=(.55 + .4 * a / 32) * (1.5 if z == 77 else 1), s=.45 * (-1) ** i)
    f(7, 0, 2, 14, -5, slow=.6, g=.65)
    for bars, g, pats in CHOPPED:
        for n, b in enumerate(bars):
            T = sorted(TONES[SONG[b]])
            for i, (a, w, d, deg, *rev) in enumerate(GLITCH[pats[n % len(pats)]]): l, k = SRC[w]; m = T[deg % 3] + 12 * (deg // 3); f(b, a, k, d, m - l[2][k][1], bool(rev), of=l, g=g, s=.4 * (-1) ** i)
    for b in (98, 101): f(b, 0, 2, 12, -12, True, g=.6)
    f(135, 8, 0, 6, 0, g=.9); return p


# ---- low end
HITS = []; KEY = dict(F="F", D="C#", E="D#", C="C")
FAST = lambda b: ((0, 5.8), (6, 3.8), (10, 5.8)) if b % 2 == 0 else ((0, 2.9), (3, 2.9), (6, 1.9), (8, 3.8), (12, 1.9), (14, 1.9)) if b % 4 == 3 else ((0, 2.9), (3, 2.9), (6, 1.9), (8, 7.5))
def kicks():
    from lowend import kick_hard
    p = P("kicks")
    def K(b, a, x, g=1., duck=1.): p.put(sec(b, a), x, g); HITS.append((sec(b, a), min(1., g * duck)))
    for b in [*range(8, 24), *range(64, 72)]: [K(b, a, kit.hit("kick2", int(a) % 4), .8) for a in ((0, 10) if b % 2 == 0 else (0, 3, 11) if b >= 16 else (0, 11))]
    for z, e in BUILDS:
        for b in range(z, e - 1): [K(b, a, kit.hit("kick2", 0), .7) for a in ((0, 8) if b < e - 4 else (0, 4, 8, 12))]
    for b in HALF:
        K(b, 0, kit.hit("kick", 0), 1.45); HITS.append((sec(b, 8), .7)) 
        if b % 2: K(b, 6, kit.hit("kick", 1), 1.2)
        if b >= 40: K(b, 11, kit.hit("kick", 2), .9)
        if b in B2: K(b, 3, kit.hit("kick", 3), .8)
    for b in D3: [K(b, a, kick_hard(KEY[SONG[b]], round(d * U - .003, 4), .8), 1.) for a, d in FAST(b)]
    K(132, 0, kit.hit("kick", 0), 1.1); return p
R1 = [((2, 1.8, "mandible", 0), (6, 1.8, "mandible", 12), (12, 1.2, "shear", 0), (13.33, 1.2, "shear", 0), (14.67, 1.2, "shear", 7)), ((3, 2.8, "shear", 0), (10, 1.8, "mandible", 0), (12, .9, "mandible", 12), (13, .9, "mandible", 0), (14, 1.8, "shear", 7)),
      ((2, 3.6, "shear", 12), (10, 2, "mandible", 0), (13, 2.8, "mandible", 7)), tuple((a, 1.9, ("mandible", "shear")[int(a) % 4 // 2], (0, 12, 0, 7)[i % 4]) for i, a in enumerate(range(8, 16, 2)))]
R2 = [((2, .9, "shear", 12), (3, .9, "shear", 0), (6, 1.8, "mandible", 0), (12, .9, "mandible", 12), (13, .9, "mandible", 7), (14, .9, "mandible", 3), (15, .9, "mandible", 0)), ((2.67, 1.2, "mandible", 0), (6.67, 1.2, "mandible", 12), (9.33, 1.2, "shear", 0), (10.67, 1.2, "shear", 7), (12, 3.8, "mandible", -12 + 12)),
      ((2, 1.8, "mandible", 12), (6, 1.8, "shear", 0), (12, 3.8, "shear", 12)), tuple((a, .95, ("mandible", "shear")[int(a) % 4 // 2], (0, 12, 0, 7)[i % 4]) for i, a in enumerate(range(8, 16)))]
R3 = [((0, 3.8, "shear", 0), (4, 1.8, "mandible", 12), (6, 1.8, "mandible", 0), (10, 1.8, "mandible", 12), (12, 1.2, "shear", 0), (13.33, 1.2, "shear", 7), (14.67, 1.2, "shear", 12)), ((0, 1.8, "mandible", 0), (3, 2.8, "shear", 7), (6, 1.8, "fuzz_bass", 0), (10, .9, "mandible", 0), (11, .9, "mandible", 12), (12, .9, "mandible", 0), (13, .9, "mandible", 12), (14, 1.8, "shear", -5)),
      ((0, 5.6, "shear", 12), (6, 1.8, "mandible", 0), (10, 5.6, "mandible", 0)), ((0, 1.2, "mandible", 0), (1.33, 1.2, "mandible", 0), (2.67, 1.2, "mandible", 12), (4, 3.8, "shear", 0), (10, .9, "mandible", 12), (11, .9, "mandible", 7), (12, .9, "mandible", 3), (13, .9, "mandible", 0), (14, 1.8, "shear", -5))]
def bass():
    p = P("bass")
    def low(b, a, m, d, inst, g=1., dive=0): m = m if m > 26 else m + 12; x = note(inst, m, round(d * U, 5), .95, 0, int(a) % 5); p.put(sec(b, a), bend(x, dive, 90) if dive else x, g); p.log.append((b * 4 + a / 4, m, d / 4 * .6, inst))
    for b in range(8, 24):
        [low(b, a, low_(b), d, "long_808", .9, v) for a, d, v in (((0, 9, 0), (10, 5.5, 0)) if b % 2 == 0 else ((0, 9, 0), (11, 4.5, 5)))]
        if b >= 16 and b % 4 == 3: low(b, 12, low_(b), 3.6, "mandible", .7)
    for b in range(64, 72): low(b, 0, low_(b), 9, "long_808", .9); low(b, 11, low_(b) + (12 if b % 2 else 0), 4.6, "mandible" if b % 2 else "shear", .8)
    for z, e in BUILDS: [low(b, 0, low_(b), 15.5, "sub", .5) for b in range(z, e - 1)]
    for b in [0, 4, 96, 98, 100, 102]: low(b, 0, low_(b), 28, "sub", .5)
    for b in [*D1, *D2]:
        low(b, 0, low_(b), 7.5, "sub", .7); r = (R1 if b < 48 else R2)[h8(b) % 4]
        if b == 38: r = [q for q in r if q[0] >= 10]                          # leave "you said you won't" alone
        [low(b, a, low_(b) + o, d, i, 1.15) for a, d, i, o in r]; [low(b, a, low_(b), d, "fuzz_bass", .6) for a, d, i, o in r if d > 1]      # a thick plain bass under every growl
    for b in [*B1, *B2]:
        low(b, 0, low_(b), 7.5, "sub", .6)
        if b in B1 and b % 4 < 2 and b < 56: r = R1[b % 4]
        else: r = R3[b % 4]
        [low(b, a, low_(b) + o, d, i, 1.15) for a, d, i, o in r]; [low(b, a, low_(b), d, "fuzz_bass", .6) for a, d, i, o in r if d > 1]
    for b in D3: low(b, 0, ROOT[SONG[b]], 15.5, "reese", 1.); low(b, 0, ROOT[SONG[b]], 15.5, "fuzz_bass", .5)
    low(132, 0, 29, 40, "long_808", .9); return p


# ---- drums
def tops():
    p = P("tops", loose=1.); R = rng("bite", "tops"); h = lambda b, a, name, g, pan=0., v=None: p.put(sec(b, a), kit.hit(name, int(R.integers(4)) if v is None else v), g * R.uniform(.93, 1.05), pan)
    for b in [*range(8, 24), *range(64, 72)]:
        h(b, 8, "clap", .6); h(b, 8, "rim", .4, .2); [h(b, a, "hat", .22 if a % 4 == 0 else .14, .2) for a in range(0, 16, 2 if b >= 12 else 4)]
        if b % 4 == 3: [h(b, a, "hat", .1 + .03 * (a - 12), .5 * np.sin(3 * a), 0) for a in np.r_[np.arange(12, 14, 1 / 3), np.arange(14, 16, .25)]]
        if b % 2: h(b, 5, "perc", .25, -.5)
    for z, e in BUILDS:
        n = e - z
        for b in range(z, e - 1): k = b - (e - 5); st = (8, 4, 2, 1)[min(3, k)] if k >= 0 else 0; [h(b, a, "snare2", .16 + .09 * k + .01 * a, 0, int(a) % 4) for a in (np.arange(0, 16, st) if k >= 0 else ())]; k < 0 and h(b, 8, "clap", .5)
    for b in HALF:
        h(b, 8, "snare", 1.2, 0, 1); h(b, 8, "clap", .7); [h(b, a, "hat", .22, .3) for a in range(0, 16, 2)]; h(b, 4, "open", .2, -.3)
        if b in [*D2, *B2]: [h(b, a, "ride", .16, .35) for a in range(0, 16, 4)]
        if b % 8 == 7: [h(b, 12 + i * 2 / 3, "snare2", .3 + .07 * i, .4 * (-1) ** i) for i in range(6)]
    for b in D3: [h(b, a, "snare", .6) for a in (4, 12)]; [h(b, a, "clap", .4) for a in (4, 12)]; [h(b, a, "ride", .18, .35) for a in range(0, 16, 2)]; [h(b, a, "open", .3, -.2) for a in (2, 6, 10, 14)]
    for b in (8, 32, 40, 48, 56, 64, 80, 88, 104, 116, 124, 132): h(b, 0, "crash", .5, .2 * (-1) ** (b // 8))
    return p
def chops():
    p = P("chops")
    for r, z, g in ((B1, breaks(seed=12, kit=0, wild=.6, hold=.5, bars=4), .7), (D2, breaks(seed=8, kit=1, wild=.5, hold=.6, bars=4), .6), (B2, breaks(seed=71, kit=1, wild=1., hold=.3, bars=4, step=1), 2.), (D3, breaks(seed=31, kit=1, wild=1., hold=.3, bars=4, step=1), 2.2), (Q2, breaks(seed=5, kit=0, wild=.3, hold=.6, bars=4), .25)):
        for b in r:
            if r is B1 and b < 56: continue
            for a, d, v in z(b - r[0]): p.put(sec(b, a), hp(kit.chop(v["chop"], v["index"], round(d * U, 5), v["pitch"], v["rev"]), 150 if r is not Q2 else 500, 2), v["v"] * g, v.get("pan", 0))
    return p


# ---- colour
BELL = {"F": ((0, 77), (6, 80), (12, 72)), "D": ((0, 77), (6, 73), (12, 80)), "E": ((0, 75), (6, 79), (12, 70)), "C": ((0, 76), (6, 72), (12, 79))}
def keys():
    p = P("keys", loose=3.)
    def bell(b, inst, ev, g, long=.9): [(p.put(sec(b, a), note(inst, m, long, .8, 0, i % 5), g, .4 * (-1) ** i), p.log.append((b * 4 + a / 4, m, .3, inst))) for i, (a, m) in enumerate(ev)]
    for b in [*range(0, 8), *range(96, 104)]: bell(b, "bell", BELL[SONG[b]], .9, 1.6); b % 2 and bell(b, "music_box", [(a + 3, m) for a, m in BELL[SONG[b]]], .5)
    for b in [*range(8, 24), *range(64, 72)]: bell(b, "bell", BELL[SONG[b]][b % 2::2], .7)
    for z, e in BUILDS: [bell(b, "music_box", [(a, (76, 79, 82, 79)[i % 4]) for i, a in enumerate(range(0, 16, 4 if b < e - 4 else 2))], .5) for b in range(z, e - 1)]
    for b in D3: bell(b, "music_box", [(a, sorted(TONES[SONG[b]])[(i * 2 + b) % 3] + 12) for i, a in enumerate(range(0, 16, 2))], .7, .4)
    for b in (132, 134): bell(b, "bell", BELL["F"], .9, 2.)
    return p
TUNE = {"F": ((0, 72, 6), (6, 68, 4), (10, 65, 6), (16, 68, 4), (20, 70, 4), (24, 72, 8)), "D": ((0, 73, 6), (6, 72, 4), (10, 68, 6), (16, 65, 6), (22, 68, 4), (26, 73, 6)), "E": ((0, 75, 6), (6, 70, 4), (10, 67, 6), (16, 70, 6), (22, 72, 4), (26, 75, 6)), "C": ((0, 76, 6), (6, 72, 4), (10, 67, 6), (16, 72, 4), (20, 70, 4), (24, 76, 8))}
def lead():
    p = P("lead"); at = lambda b, up=0: [(b * 4 + a / 4, m + up, d / 4) for a, m, d in TUNE[SONG[b]]]
    for b in [*range(56, 64, 2), *range(104, 112, 2)]: p.tune("fuzz_guitar", at(b, -12), .95, 1.5, .1, 0, slide=.5); p.tune("lead_sun", at(b, -12 if b < 64 else 0), .9, .8, .1, 0, slide=.4)
    for b in range(100, 104, 2): p.tune("lead_far", at(b), .7, .6, .1, 0, slide=.5)
    for b in D3: p.tune("fuzz_guitar", [(b * 4, low_(b) + 12, 3.8)], .9, .8, .1, 2)
    return p
def walls():
    p = P("walls")
    for b in [*range(0, 24, 2), *range(64, 72, 2), *range(96, 104, 2)]: p.chord("wide_pad", b * 4, TONES[SONG[b]], 7.8, .6, .9, 0)
    for b in range(96, 104, 2): p.chord("choir", b * 4, TONES[SONG[b]], 7.8, .6, .8, 0, wide=.8)
    for z, e in BUILDS: [p.chord("saw_chord", b * 4, TONES["C"], 3.8, .7, .3 + .6 * (b - z) / (e - z), 0, wide=.8) for b in range(z, e - 1)]
    for b in [*range(56, 64), *D2, *B2]: p.chord("saw_chord", b * 4, TONES[SONG[b]], 1.8, .8, .7, 0, wide=.85)
    for b in D3: [p.chord("saw_chord", b * 4 + a / 4, TONES[SONG[b]], d / 4, .85, 1., 0, wide=.85) for a, d in ((0, 5.6), (6, 5.6), (12, 3.6))]
    p.chord("wide_pad", 132 * 4, TONES["F"], 14, .6, .9, 0); return p
def air():
    p = P("air"); R = rng("bite", "air")
    for z, e in BUILDS: t = tm(sec(e - z - 1)); u = t / t[-1]; p.put(sec(z), move(noise(R, len(t), 2), 400 + 8000 * u ** 2, 1.5, 1) * (u ** 2 * np.minimum(1, (1 - u) / .01))[:, None], 1.)
    for b in (7, 63, 103): t = tm(8 * U); u = t / t[-1]; p.put(sec(b, 8), move(noise(R, len(t), 2), 500 + 7000 * u ** 2, 1.5, 1) * (u ** 2 * np.minimum(1, (1 - u) / .02))[:, None], .8)
    for b in (32, 48, 80, 96, 104, 116, 132): t = tm(1.8); p.put(sec(b), np.tanh(2 * sin(phase(36 + 130 * np.exp(-t / .05))) * np.exp(-t / .45)) * ease(t / .003), .7)
    return p


CUTS = [(39, 14, 2, "loop", .5), (47, 12, 4, "stop", 0), (51, 12, 4, "loop", .5), (55, 8, 8, "loop", 1), (59, 12, 4, "loop", .25), (63, 8, 8, "stop", 0), (71, 12, 4, "stop", 0), (87, 14, 2, "loop", .25), (95, 8, 8, "stop", 0), (107, 12, 4, "loop", .5), (111, 8, 8, "stop", 0), (119, 14, 2, "loop", .5), (123, 12, 4, "loop", 1), (127, 14, 2, "loop", .5), (131, 8, 8, "stop", 0)]
def cut(p):
    if p.name in ("girl", "ads", "air", "keys"): return
    for b, st, n, kind, q in CUTS:
        i, j = round(sec(b, st) * S), round(sec(b, st + n) * S); x = p.a[i:j]; L_ = len(x)
        if kind == "stop": v = np.linspace(1, 0, L_) ** .8; g = np.cumsum(v).clip(0, L_ - 1.01); k = g.astype(int); w = (g - k)[:, None]; x[:] = (x[k] * (1 - w) + x[k + 1] * w) * ease(np.arange(L_)[::-1] / (.12 * L_))[:, None]
        else: k = round(q * U * S); z = x[:k] * np.minimum(1, np.minimum(np.arange(k), np.arange(k)[::-1]) / 90)[:, None]; x[:] = np.tile(z, (-(-L_ // k), 1))[:L_]; x[-120:] *= np.linspace(1, 0, 120)[:, None]


#              level rank send duck low give body
SET = dict(girl=(2., 1, .035, 0, 170), ads=(-.5, 1, .08, 0, 260), bits=(2.5, 2, .06, .1, 220, 8.), kicks=(1.5, 2, .01, 0, 27, 4.), bass=(6.5, 3, .02, .5, 26, 6., -4.5), tops=(0., 3, .05, .1, 280, 5.), chops=(0., 3, .05, .15, 150, 9.), keys=(-3.5, 3, .3, .15, 300, 7.), lead=(1.5, 3, .12, .3, 110, 9.), walls=(-3, 4, .16, .5, 200, 9.), air=(-10, 4, .15, 0, 30))
def one(job):
    name, *part = job; p = globals()[name](*part); cut(p)
    for a, z, g in ((8, 24, .74), (48, 64, 1.12), (64, 72, .8), (104, 112, 1.05)): i, j = int(sec(a) * S), int(sec(z) * S); p.a[i:j] *= g      # verses sit back, breaks step forward
    if name == "bass": p.a = peq(p.a, 125, .8, 5.); i, j = int(sec(32) * S), int(sec(48) * S); p.a[i:j] *= 1.2; i, j = int(sec(80) * S), int(sec(96) * S); p.a[i:j] *= 1.2      # the meat
    if name in ("kicks", "tops"):
        for a, z in ((32, 48), (80, 96)): i, j = int(sec(a) * S), int(sec(z) * S); p.a[i:j] *= 1.15
    k = dict(girl=.2, tops=.42, chops=.4, ads=.2).get(name)
    if k: q = hp(p.a, 5000, 2); p.a = (p.a - q + k * np.tanh(q / k)).astype("f4")
    return name, p.a, p.log, HITS
if __name__ == "__main__":
    note("reese", 29, .5); got = {}; N = 4
    with ProcessPoolExecutor(3) as pool:
        for n, a, l, k in pool.map(one, [*[("girl", i, N) for i in range(N)], *[(n,) for n in SET if n != "girl"]]): got[n] = (got[n][0] + a, got[n][1] + l, k) if n in got else (a, l, k)
    class Q: pass
    ps = []
    for n in ("girl", "bass", "keys", "lead", "walls"): q = Q(); q.name, q.log = n, got[n][1]; ps.append(q)
    c = clashes(ps, .3); print("clashes:", len(c), c[:14]); inside = lambda s: any(sec(b, a) < s < sec(b, a + n) for b, a, n, *_ in CUTS); hits = [k for k in got["kicks"][2] if not inside(k[0])]
    mix({n: Track(got.pop(n)[0], *s) for n, s in SET.items()}, OUT / "BITE", hits, -8.6, dict(seconds=1.3, size=.7, bass=.7, air=.8, lo=300, hi=9500), glue=.07, seconds=sec(BARS), title="BITE", tail=2., sections=[(n, sec(a), sec(z)) for n, a, z in FORM])
