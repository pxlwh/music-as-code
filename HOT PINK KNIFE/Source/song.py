"""HOT PINK KNIFE. 190 BPM hardcore and breakcore in F harmonic minor. A music box and a sweet voice, then the kicks. She is obsessed with you."""
import sys; from pathlib import Path
HERE = Path(__file__).resolve().parent; sys.path[:0] = [str(HERE), str(HERE.parents[1] / "engine")]; sys.dont_write_bytecode = True
from concurrent.futures import ProcessPoolExecutor; from functools import lru_cache
import numpy as np, kit
from bank import note
from instruments import over
from mix import Track, mix
from pattern import breaks, rng, strokes
from play import Part, bend, clashes
from voices import S, ease, hp, lp, move, noise, peq, phase, sin, tm
from lowend import kick_hard, root as low
from lines import *
from girl import say
BARS = 128; T = 60 / BPM; OUT = HERE / "build"
FORM = [("music box", 0, 4), ("verse 1", 4, 12), ("build 1", 12, 18), ("drop 1", 18, 26), ("rampage", 26, 34), ("drop 1b", 34, 42), ("verse 2", 42, 58), ("build 2", 58, 66), ("drop 2", 66, 74), ("solo", 74, 86), ("bridge", 86, 98), ("build 3", 98, 106), ("last drop", 106, 122), ("end", 122, 128)]
#        a letter a bar: F minor, D flat, B flat minor, C seven
SONG = "FFCC" "FFDDFFCC" "CCCCCC" "FFBBDDCC" "FFBBDDCC" "FFBBDDCC" "FFDDFFCCBBFFDDCC" "CCCCCCCC" "FFBBDDCC" "FFDDBBCCFFCC" "FFDDBBCCFFCC" "CCCCCCCC" "FFBBDDCC" "FFBBDDCC" "FFCCFF"
assert len(SONG) == BARS
TONES = dict(F=(56, 60, 65), D=(56, 61, 65), B=(58, 61, 65), C=(55, 58, 64)); ROOT = dict(F="F", D="C#", B="A#", C="C")
P = lambda name, **k: Part(BPM, BARS * 4 + 6, name, **{**dict(loose=0.), **k}); sec = lambda b, a=0.: (b * 16 + a) * U
r = lambda b: low(ROOT[SONG[b]]); HOOKS = (18, 34, 66, 106, 114); DROPS = [b for h in HOOKS for b in range(h, h + 8)]; RAGE = [*range(26, 34), *range(78, 86)]; BUILDS = ((12, 18), (58, 66), (98, 106)); LAST = range(106, 122); HOT = {b for b, l, *_ in PLAN if l[0].startswith("hot pink") and b in DROPS}      # bars where the beat gets out of the way of "hot pink knife"


# ---- her
@lru_cache(None)
def raw(text, ev, sp, take, k): return say(text, notes(ev), take, sp or sounds(text), **dict(k))
def sung(l, **k): return raw(l[0], l[1], l[2], l[3], tuple(sorted({**l[4], **k}.items())))
def girl(share=0, of=1):
    p = P("girl")
    def say(b, l, g=1., wide=0., under=0., high=0.):
        def lay(l, g_, pan=0., late=0., **k): t, x = sung(l, **k); p.put(sec(b) - 1 + t + late, x, g * g_, pan)
        lay(l, 1.); p.log.extend((b * 4 + a / 4, m, d / 4 * .9, "girl") for a, m, d in l[1])
        if wide: [lay(l, wide, .85 * s, .010 + .005 * s, cents=12 * s, seed=5 + s, head=1 + .03 * s) for s in (-1, 1)]
        if under:
            c = lambda a: TONES[SONG[max(b, b + int(a // 16))]]; q = (l[0], tuple((a, max(t + o for t in c(a) for o in (-12, 0, 12) if 3 <= m - t - o <= 9), d) for a, m, d in l[1]), *l[2:]); [lay(q, under, .6 * s, .006, cents=7 * s, seed=20 + s, head=.97) for s in (-1, 1)]
        if high: lay(l, high, .3, octave=1, head=1.1, breath=1.4, seed=9)
    for b, l, g, wide, under, high in PLAN[share::of]: say(b, l, g, wide, under, high)
    return p


def bits():
    """Her words as weapons."""
    p = P("bits")
    def bit(l, k, long, to, rev=False):
        t, x = sung(l); a, m, _ = l[1][k]; q = 2 ** ((to - m) / 12); i = max(0, int((1 + a * U - t) * S) - 1700); y = x[i:i + int(long * U * S * q) + 2]
        y = np.interp(np.arange(0, len(y) - 1, q), np.arange(len(y)), y); n = min(len(y) // 3, 600); y[:120] *= ease(np.linspace(0, 1, 120)); y[-n:] *= ease(np.linspace(1, 0, n)); return y[::-1].copy() if rev else y
    HOT, KNIFE, CUT, GO = (H[0], 0), (H[0], 2), (H[1], 0), (H[1], 7)
    def play(b, ev, g=1.): [p.put(sec(b, a), bit(*w, d, m, bool(z)), g, (-.5, .5, -.25, .25)[j % 4]) for j, (a, w, d, m, *z) in enumerate(ev)]
    play(3, [(8, CUT, 1.8, 60, 1), (12, HOT, 1.8, 60, 1)], .5); [play(z - 1, [(a / 2, CUT, .48, 65 + a // 4) for a in range(0, 12)], .55) for _, z in BUILDS]
    for b, top in ((26, 72), (28, 73), (30, 72), (32, 70), (78, 73), (80, 70), (82, 72), (84, 70)):
        play(b, [(0, KNIFE, 5, top), (6, CUT, 1.9, top - 7), (8, CUT, 1.9, top - 7), (10, KNIFE, 3, top - 4), (13, CUT, .95, 65), (14, CUT, .95, 65), (15, CUT, .95, 65)])
        play(b + 1, [(0, HOT, 1.9, 65), (2, HOT, 1.9, 68), (4, KNIFE, 3.8, top)] + [(8 + i / 2, CUT, .47, 65 + (0, 3, 7, 12)[i // 4]) for i in range(16)] if b % 4 else [(0, HOT, 1.9, 65), (2, HOT, 1.9, 68), (4, KNIFE, 3.8, top), (10, GO, 5, top - 2, 1)])
    play(41, [(8, KNIFE, 6, 60, 1)], .7); play(74, [(0, HOT, 3, 60), (10, KNIFE, 5, 60)]); play(76, [(0, HOT, 3, 61), (10, KNIFE, 5, 61)])
    for b in range(42, 58, 4): play(b + 3, [(10, CUT, .9, 60), (11, CUT, .9, 60), (13, CUT, 1.8, 63)], .6)                 # verse 2: she keeps cutting
    for b in (113, 117): play(b, [(12 + i / 2, CUT, .47, 65 + 3 * (i // 2)) for i in range(8)], .8)
    return p


# ---- drums
HITS = []; CUT = dict(rage=breaks(seed=31, kit=1, wild=1., hold=.3, bars=4, step=1), hook=breaks(seed=12, kit=0, wild=.7, hold=.5, bars=4, step=1), last=breaks(seed=44, kit=1, wild=.9, hold=.35, bars=4, step=1), solo=breaks(seed=71, kit=0, wild=1., hold=.25, bars=4, step=1), walk=breaks(seed=8, kit=1, wild=.35, hold=.6, bars=4), end=breaks(seed=93, kit=1, wild=1., hold=.3, bars=4, step=1))
def kicks():
    p = P("kicks")
    def h(b, a, long, g=1., scream=1.): p.put(sec(b, a), kick_hard(ROOT[SONG[b]], round(long * U - .003, 4), scream), g); HITS.append((sec(b, a), min(1., g))); p.log.append((b * 4 + a / 4, r(b), long / 4, "kick"))
    def thump(b, a, g): p.put(sec(b, a), kit.hit("kick2", int(a) % 4), g); HITS.append((sec(b, a), g))
    for b in [*range(4, 12), *range(92, 98)]: thump(b, 0, .45); thump(b, 3, .3)      # a heart, a little fast
    for lo, hi in BUILDS:
        for b in range(lo, hi - 2): [thump(b, a, .5 + .05 * (b - lo)) for a in ((0, 8) if b < hi - 4 else (0, 4, 8, 12))]
    for b in range(42, 58):                                                      # verse 2 walks: half as fast, heavy boots
        for a, d in (((0, 5), (10, 4)) if b % 4 == 0 else ((3, 3), (6, 3)) if b % 4 == 1 else ((0, 5), (7, 2.5), (10, 4)) if b % 4 == 2 else ((0, 4), (6, 2), (14, 2))): h(b, a, d, .8, .45 + .03 * (b - 42))
    for b in range(74, 78): [h(b, a, d, 1., 1.3) for a, d in (((0, 8), (10, 6)) if b % 2 == 0 else ((2, 5), (8, 4), (12, 2), (14, 2)))]
    for b in DROPS:
        mad = b >= 34; k = (b - 18) % 16
        if b in HOT: ev = [(0, 1.8), (8, 4), (12, 4)]
        elif (b - 18) % 4 == 3: ev = [(0, 4), (4, 4), (8, 2), (10, 2), (12, 4 / 3), (12 + 4 / 3, 4 / 3), (12 + 8 / 3, 4 / 3)]
        elif (b - 18) % 4 == 1 and mad: ev = [(0, 4), (4, 2), (6, 2), (8, 4), (12, 2), (14, 1), (15, 1)]
        elif (b - 18) % 2 == 1: ev = [(0, 4), (4, 4), (8, 4), (12, 2), (14, 2)]
        else: ev = [(0, 4), (4, 4), (8, 4), (12, 4)]
        [h(b, a, d, 1. if d > 3 else .9, .75 if not mad else 1.) for a, d in ev]
    for b in RAGE:
        q = b - (26 if b < 40 else 78)
        if q < 4: ev = [(0, 6), (6, 4), (10, 6)] if q % 2 == 0 else [(0, 3), (3, 3), (6, 2), (8, 8 / 3), (8 + 8 / 3, 8 / 3), (8 + 16 / 3, 8 / 3)]
        elif q < 7: ev = [(a, 4) for a in (0, 4, 8, 12)] if q % 2 == 0 else [(a, 2) for a in range(0, 16, 2)]
        else: ev = [(a / 2 * 1., .98) for a in range(0, 16, 2)]
        [h(b, a, d, 1. if d > 2 else .88, 1.15) for a, d in ev]
    h(42, 0, 8, 1., .6); return p


def bass():
    """Growls between the kicks, only while she is not singing; under her, one long low note."""
    p = P("bass")
    def lo(b, a, m, d, inst, g=1., dive=0): x = note(inst, m, round(d * U, 5), .95, 0, int(a) % 5); p.put(sec(b, a), bend(x, dive, 80) if dive else x, g); p.log.append((b * 4 + a / 4, m, d / 4 * .5, inst))
    for b in [*range(4, 16, 2), *range(58, 64, 2), *range(88, 104, 2)]: lo(b, 0, r(b), 30, "sub", .55)
    for b in range(42, 58):
        for a, d, i, m in (((0, 9.5, "reese", 0), (10, 5.5, "fuzz_bass", 0)) if b % 2 == 0 else ((0, 2.8, "reese", 0), (3, 4.5, "reese", 0), (9, 6.5, "mandible" if b % 4 == 3 else "reese", 12 if b % 4 == 3 else 0))): lo(b, a, r(b), d, i, .8, m)
    for b in range(74, 78): [lo(b, a, r(b), d, i, 1.1, m) for a, d, i, m in (((1, 8.5, "shear", 0), (11, 4.8, "mandible", 7)) if b % 2 == 0 else ((0, 1.9, "mandible", 0), (3, 4.8, "shear", 5), (9, 6.8, "mandible", -12)))]
    for b in DROPS: lo(b, 0, r(b), 15.6, "reese", .75)
    for b in RAGE:
        q = b - (26 if b < 40 else 78); ev = ((1, 4.6, "shear", 0), (6.5, 3, "mandible", 0), (11, 4.8, "mandible", 12)) if q % 4 == 0 else ((1, 1.8, "mandible", 0), (4, 1.8, "mandible", 0), (6, 1.8, "shear", 5), (8.5, 7, "shear", -7)) if q % 4 == 1 else ((0, 3.8, "fuzz_bass", 0), (4, 3.8, "mandible", 7), (8, 7.5, "shear", 12)) if q % 4 == 2 else ((0, 1.9, "mandible", 0), (2, 1.9, "mandible", 12), (4, 3.8, "shear", 0), (8, 7.5, "mandible", -12))
        [lo(b, a, r(b) if m != -99 else 0, d, i, 1., m) for a, d, i, m in ev]
    return p


def chops():
    p = P("chops")
    for lo, hi, z, g in ((18, 26, "hook", 1.3), (26, 34, "rage", 2.2), (34, 42, "last", 1.6), (42, 50, "walk", .5), (50, 58, "walk", .8), (66, 74, "hook", 1.6), (74, 78, "walk", 1.6), (78, 86, "solo", 2.3), (106, 114, "last", 1.8), (114, 122, "end", 2.)):
        for b in range(lo, hi):
            for a, d, v in CUT[z](b - lo):
                if b in HOT and a < 7.5: continue
                p.put(sec(b, a), hp(kit.chop(v["chop"], v["index"], round(d * U, 5), v["pitch"], v["rev"]), 150, 2), v["v"] * g, v.get("pan", 0))
    for u, v in ((26, 34), (74, 86)): i, j = int(sec(u) * S), int(sec(v) * S); p.a[i:j] = over(p.a[i:j], lambda q: np.tanh(1.8 * q), 2)[:j - i]
    return p


def tops():
    p = P("tops", loose=1.); R = rng("knife tops", 4); h = lambda b, a, name, g, pan=0., v=None: p.put(sec(b, a), kit.hit(name, int(R.integers(4)) if v is None else v), g * R.uniform(.92, 1.06), pan)
    for b in range(8, 12): [h(b, a, "hat", .1, .3) for a in (4, 12)]; h(b, 8, "rim", .3, -.2)
    for lo, hi in BUILDS:
        n = hi - lo - 1
        for b in range(lo, hi - 1):
            k = b - lo - (n - 5)                                                 # the roll gets twice as fast every bar
            if k >= 0: [h(b, a, "snare2", .2 + .09 * k + .01 * a, 0, int(a) % 4) for a in np.arange(0, 16 if b < hi - 2 else 8, (8, 8, 4, 2, 1)[k])]
            else: h(b, 8, "rim", .3, -.2); [h(b, a, "hat", .12, .3) for a in (4, 12)]
    for b in range(42, 58):
        h(b, 8, "snare", .75); h(b, 8, "clap", .55); [h(b, a, "hat", .22 if a % 4 == 0 else .14, .22) for a in range(0, 16, 2)]
        if b % 4 == 3: [h(b, 12 + i / 2, "hat", .1 + .02 * i, .5 * np.sin(2 * i), 0) for i in range(8)]
        if b % 4 == 1: h(b, 14, "ghost", .4); h(b, 5, "perc", .2, -.5)
    for b in range(74, 78): h(b, 8, "snare", 1.); h(b, 8, "clap", .8); [h(b, a, "open", .3, -.2) for a in (4, 12)]
    for b in [*DROPS, *RAGE]:
        for a in ((12,) if b in HOT else (4, 12)): h(b, a, "clap", .5); h(b, a, "snare", .5)
        for a in ((10, 14) if b in HOT else (2, 6, 10, 14)): h(b, a, "open", .3 if b < 26 else .4, -.18)
        if b >= 34: [h(b, a, "ride", .14 if b < 106 else .2, .35) for a in range(0, 16, 4 if b < 106 else 2)]
        if b in RAGE and b % 2: [h(b, 12 + i * 2 / 3, "snare2", .3 + .06 * i, .4 * (-1) ** i) for i in range(6)]
    for b in (18, 26, 30, 34, 38, 42, 50, 66, 70, 74, 78, 82, 86, 106, 110, 114, 118, 122): h(b, 8 if b in HOT else 0, "crash", .5, .2 * (-1) ** (b // 4))
    return p


# ---- colour
BOX = {"F": ((0, 77), (4, 84), (8, 80), (14, 79), (16, 77), (22, 72), (24, 75)), "D": ((0, 77), (4, 85), (8, 80), (14, 79), (16, 77), (24, 73)), "C": ((0, 76), (4, 82), (8, 79), (14, 77), (16, 76), (22, 72), (24, 70))}
def box():
    """A music box with a tired spring. It limps, and in the build it winds itself up."""
    p = P("box", loose=6.)
    for b in [*range(0, 12, 2), *range(42, 58, 2), *range(86, 98, 2), 122, 124]:
        c = SONG[b] if SONG[b] in BOX else "D"
        for i, (a, m) in enumerate(BOX[c]):
            if SONG[b] == "B" and m == 80: m = 82
            if (4 <= b < 12 or 42 <= b < 58 or b == 124) and i % 2: continue     # half as busy under her
            sag = b in (2, 122) and a > 12; x = note("music_box", m, .9, .7, 0, i % 5); p.put(sec(b, a + .35 * np.sin(a + b)), bend(x, -.35, 300) if sag else x, .9 if b < 4 or b > 80 else .7, .3 * np.sin(i)); p.log.append((b * 4 + a / 4, m, .3, "box"))
    for lo, hi in BUILDS:
        a = 0.; i = 0; end = (hi - 2 - lo) * 16 - 2
        while a < end: m = (76, 79, 82, 79)[i % 4]; p.put(sec(lo) + a * U, note("music_box", m, .5, .7, 0, i % 5), .5 + .28 * a / end, .4 * (-1) ** i); a += max(1., 8 * .86 ** (i * 62 / end)) if a < end - 6 else 2.; i += 1
    for i, (a, m) in enumerate(((10, 77), (14, 80), (18, 79), (24, 77))): p.put(sec(126, a), note("music_box", m, 1.4, .6, 0, i), .9, .2 * (-1) ** i)
    return p


TUNE = {"F": ((0, 72, 6), (6, 68, 6), (12, 65, 4), (16, 68, 6), (22, 70, 6), (28, 72, 4)), "B": ((0, 73, 6), (6, 70, 6), (12, 65, 4), (16, 70, 6), (22, 72, 6), (28, 73, 4)),
        "D": ((0, 77, 6), (6, 73, 6), (12, 68, 4), (16, 73, 6), (22, 72, 6), (28, 68, 4)), "C": ((0, 76, 6), (6, 72, 6), (12, 67, 4), (16, 70, 4), (20, 72, 4), (24, 76, 8))}
SOLO = [((0, 77, 3), (3, 80, 3), (6, 84, 6), (12, 82, 2), (14, 80, 2), (16, 77, 6), (22, 75, 4), (26, 77, 6)), ((0, 77, 3), (3, 80, 3), (6, 85, 8), (14, 84, 2), (16, 80, 6), (22, 77, 4), (26, 73, 6)),
        ((0, 77, 3), (3, 82, 3), (6, 85, 6), (12, 84, 2), (14, 82, 2), (16, 77, 6), (22, 73, 4), (26, 70, 6)), ((0, 76, 3), (3, 79, 3), (6, 82, 6), (12, 84, 4), (16, 88, 10), (26, 84, 6))]
def lead():
    p = P("lead"); at = lambda b, l, up=0: [(b * 4 + a / 4, m + up, d / 4) for a, m, d in l]
    for b in range(26, 34, 2): p.tune("lead_sun", at(b, TUNE[SONG[b]]), .9, 1.5, .1, 0, slide=.4); p.tune("fuzz_guitar", at(b, TUNE[SONG[b]], -24), .95, 1.2, .1, 2)
    for i in range(6):                                                            # the solo: guitar up front, an octave down so it is not shrill
        l = SOLO[i % 4] if i < 4 else SOLO[(0, 3)[i - 4]]; p.tune("fuzz_guitar", at(74 + 2 * i, l, -12), .95, 1.5, .1, 0, slide=.5); p.tune("lead_sun", at(74 + 2 * i, l, -12), .9, .9 if i > 1 else .5, .1, 0, slide=.4); p.tune("fuzz_guitar", [((74 + 2 * i) * 4 + q, r(74 + 2 * i) + 12, 3.8) for q in (0, 4)], .95, .9, .1, 2)
    for b in [*range(34, 42, 2), *range(66, 74, 2), *range(106, 122, 2)]: p.tune("fuzz_guitar", [(b * 4, r(b) + 12, 3.8), (b * 4 + 4, r(b) + 12, 3.8)], .9, .9, .1, 2)
    for b in range(114, 122, 2): p.tune("lead_sun", at(b, TUNE[SONG[b]], -12), .85, .55, .1, 0, slide=.4)                       # the last time round, the rampage tune underneath her
    return p


def walls():
    p = P("walls")
    for b in [*range(4, 12, 2), *range(42, 58, 2), *range(86, 98, 2), 122, 124]: p.chord("wide_pad", b * 4, TONES[SONG[b]], 7.8, .5, .5, 0)
    for b in [*range(4, 12, 2), *range(50, 58, 2), *range(90, 98, 2)]: p.chord("choir", b * 4, TONES[SONG[b]], 7.8, .5, .12 * ((b - 4) % 8 if b < 40 else 4), 0, wide=.7)
    for lo, hi in BUILDS:
        for b in range(lo, hi - 1, 2): p.chord("saw_chord", b * 4, TONES["C"], 7.8 if b < hi - 2 else 1.8, .7, .3 + .5 * (b - lo) / (hi - lo), 0, wide=.8)
    for b in range(42, 58): [p.chord("stab", b * 4 + a / 4, TONES[SONG[b]], .4, .7, .35, 0, wide=.7) for a in ((3,) if b % 2 else (6,))]
    for b in DROPS: [p.chord("saw_chord", b * 4 + a / 4, TONES[SONG[b]], d / 4, .85, .8 if b < 26 else 1.05 if b < 106 else 1.2, 0, wide=.85) for a, d in ((0, 5.6), (6, 5.6), (12, 3.6))]
    for b in range(106, 122, 2): p.chord("choir", b * 4, TONES[SONG[b]], 7.8, .8, .8, 0, wide=.8)
    for b in [*RAGE, *range(74, 78)]: p.chord("saw_chord", b * 4, TONES[SONG[b]], 3.9, .85, .8, 0, wide=.85)
    p.chord("choir", 126 * 4, TONES["F"], 5., .6, .7, 0, wide=.7); return p


def air():
    p = P("air"); R = rng("knife air", 3)
    def shing(b, a, g, pan=0.):
        t = tm(1.1); q = 1 + .16 * ease(t / .14); z = sum(sin(phase(f * q)) * np.exp(-t / d) for f, d in ((2110, .34), (3170, .28), (4430, .2), (5290, .15), (6870, .1))) / 5 + .5 * move(noise(R, len(t), 1)[:, 0].astype("f4"), 3000 + 4200 * ease(t / .14), 3., 1) * np.exp(-t / .1)
        p.put(sec(b, a), np.stack([z, np.roll(z, 260)], 1) * (ease(t / .025) * ease((1.1 - t) / .2))[:, None], g, pan)
    for b, a, g, q in ((3, 8, .6, 0), (17, 13, 1.5, 0), (25, 13, 1., .4), (29, 14, .8, -.4), (33, 12, 1.4, 0), (41, 13, .9, .3), (49, 12, .5, -.4), (57, 12, .6, .4), (65, 13, 1.5, 0), (73, 13, 1., -.3), (81, 14, .8, .4), (85, 12, 1.2, 0), (97, 8, .6, 0), (105, 13, 1.6, 0), (113, 13, 1., .3), (127, 0, 1.1, 0)): shing(b, a, g, q)
    for lo, hi in BUILDS: t = tm(sec(hi - lo - 1.5)); u = t / t[-1]; p.put(sec(lo), move(noise(R, len(t), 2), 400 + 8000 * u ** 2, 1.5, 1) * (u ** 2 * np.minimum(1, (1 - u) / .01))[:, None], 1.)
    for b in (18, 26, 34, 42, 66, 74, 78, 86, 106, 114, 122): t = tm(1.8); p.put(sec(b), np.tanh(2 * sin(phase(36 + 130 * np.exp(-t / .05))) * np.exp(-t / .45)) * ease(t / .003), .7)
    return p


CUTS = [(16, 8, 24, "hole", 0), (21, 12, 4, "loop", .5), (25, 12, 4, "loop", 1), (27, 12, 4, "loop", .25), (29, 8, 6, "loop", 1), (31, 12, 4, "back", 0), (33, 8, 8, "hole", 0), (37, 14, 2, "loop", .5), (41, 8, 8, "stop", 0),
        (49, 12, 4, "loop", 1), (57, 12, 4, "stop", 0), (64, 8, 24, "hole", 0), (69, 12, 4, "loop", .5), (73, 12, 4, "loop", .25), (75, 12, 4, "back", 0), (77, 12, 4, "loop", .5), (81, 8, 8, "loop", 1), (83, 12, 4, "loop", .25), (85, 8, 8, "stop", 0),
        (104, 8, 24, "hole", 0), (109, 14, 2, "loop", .5), (113, 12, 4, "loop", 1), (117, 12, 4, "loop", .5), (121, 8, 8, "stop", 0)]
SKIP = {"girl": {"loop", "back", "hole", "stop"}, "air": {"hole", "stop", "loop", "back"}, "bits": {"hole"}, "box": {"loop", "back"}}
def cut(p):
    for b, st, n, kind, q in CUTS:
        if kind in SKIP.get(p.name, ()): continue
        i, j = round(sec(b, st) * S), round(sec(b, st + n) * S); x = p.a[i:j]; L = len(x); f = lambda z, w: z * np.minimum(1, np.minimum(np.arange(len(z)), np.arange(len(z))[::-1]) / w)[:, None]
        if kind == "hole": x *= np.maximum(0, 1 - np.arange(L) / 500)[:, None]
        elif kind == "back": x[:] = f(x[::-1].copy(), 200)
        elif kind == "stop": v = np.linspace(1, 0, L) ** .8; g = np.cumsum(v).clip(0, L - 1.01); k = g.astype(int); w = (g - k)[:, None]; x[:] = (x[k] * (1 - w) + x[k + 1] * w) * ease(np.arange(L)[::-1] / (.12 * L))[:, None]
        else: k = round(q * U * S); x[:] = np.tile(f(x[:k].copy(), 90), (-(-L // k), 1))[:L]; x[-120:] *= np.linspace(1, 0, 120)[:, None]


#              level rank send duck low give body
SET = dict(girl=(5.5, 1, .035, 0, 170), kicks=(1.8, 2, .01, 0, 27, 7.), bass=(.5, 3, .015, .6, 28, 8., 3.), chops=(1., 3, .05, .15, 150, 9.), bits=(1., 2, .06, .15, 220, 8.), box=(-3, 3, .3, .1, 300), lead=(1.5, 3, .12, .35, 110, 9.), walls=(-2.5, 4, .16, .6, 200, 10.), tops=(-2, 3, .05, .1, 280, 8.), air=(-9, 4, .15, 0, 30))      # give is high so the words get through; it only bites while she sings
def one(job):
    name, *part = job; p = globals()[name](*part); cut(p); 
    for u, v in ((26, 34), (74, 86)): i, j = int(sec(u) * S), int(sec(v) * S); p.a[i:j] *= {'kicks': 1.12, 'bass': 1.2, 'chops': 1.25, 'lead': 1.2, 'walls': 1.3}.get(name, 1.)
   
    c = {"girl": .3, "tops": .42, "chops": .4}.get(name)
    if c: h = hp(p.a, 5000, 2); p.a = (p.a - h + c * np.tanh(h / c)).astype("f4")
    return name, p.a, p.log, HITS


if __name__ == "__main__":
    kick_hard("F", .3); note("reese", 29, .5)
    N = 6; got = {}
    with ProcessPoolExecutor(3) as pool:                    # three at a time: more fills the memory
        for n, a, l, k in pool.map(one, [*[("girl", i, N) for i in range(N)], *[(n,) for n in SET if n != "girl"]]): got[n] = (got[n][0] + a, got[n][1] + l, k) if n in got else (a, l, k)
    class Q: pass
    ps = []
    for n in SET: q = Q(); q.name, q.log = n, got[n][1]; ps.append(q)
    c = clashes(ps, .3); print("clashes:", len(c), c[:14]); inside = lambda s: any(sec(b, a) < s < sec(b, a + n) for b, a, n, *_ in CUTS)
    TR = {n: Track(got[n][0], *s) for n, s in SET.items()}
    mix(TR, OUT / "HOT PINK KNIFE", [k for k in got["kicks"][2] if not inside(k[0])], -8.3, dict(seconds=1.3, size=.7, bass=.7, air=.8, lo=300, hi=9500), glue=.06, seconds=BARS * 4 * T, title="HOT PINK KNIFE", tail=1.6, sections=[(n, sec(a), sec(z)) for n, a, z in FORM])

