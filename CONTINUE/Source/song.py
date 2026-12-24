"""CONTINUE? 150 BPM, G major leaning. She is the final boss, you keep losing, and she would hate it if you stopped. The guitar answers everything she sings."""
import os, sys; from pathlib import Path
HERE = Path(__file__).resolve().parent; sys.path[:0] = [str(Path(__file__).resolve().parents[2] / "engine"), str(HERE)]; sys.dont_write_bytecode = True
from concurrent.futures import ProcessPoolExecutor
from functools import lru_cache
import numpy as np
import kit
from guitar import echo, glitch, riff
from bank import note
from instruments import over
from lowend import Bars, hard, jump, kick_hard, place, reverse
from mix import Track, mix
from pattern import breaks, rng, strokes
from play import Part, bend, clashes
from voices import S, ease, hp, lp, move, noise, peq, phase, sin, tm
from words import *
if os.environ.get("SINGER"): sys.path.insert(0, os.environ["SINGER"]); from singer import sing       # the released version has a private singer
else: from voice import sing
BPM = 150; U = 60 / BPM / 4; PRE = .3; OUT = HERE / "build"                              # PRE: seconds before bar 0, room for her first word
P = lambda name: Part(BPM, BARS * 4 + 8, name, loose=0.); sec = lambda b, a=0.: (b * 16 + a) * U
at = lambda b, a=0: SONG[int(b + a // 16)][int(a % 16 // 8) % len(SONG[int(b + a // 16)])]            # the chord under a step
low = lambda c: POWER[c][0]; fade = lambda b, lo, hi: float(np.clip((b - lo) / (hi - lo), 0, 1))


# ---- her
PUNK = dict(glide=.05, scoop=2.2, vib=.25, breath=.8, flat=.4, bright=2.4)
SOFT = dict(**PUNK, clear=.8, growl=.16)
FULL = dict(**PUNK, clear=.95, growl=.4)
import json; PICKS = json.loads((Path(__file__).resolve().parent / "takes.json").read_text())      # which of many takes the private singer uses for each line
NEW = dict(sung=True, crisp=.6, mouth=dict(tight=.8, wide=0., sharp=0.))
def cap(x):
    """No t or k louder than the vowels: turn down the few milliseconds that spike."""
    from scipy.ndimage import maximum_filter1d, uniform_filter1d; e = maximum_filter1d(abs(hp(x, 2800, 2)), 145); v = np.sqrt((x[abs(x) > .02] ** 2).mean()); return x * uniform_filter1d(np.minimum(1, 2.2 * v / np.maximum(e, 1e-6)), 97).astype("f4")
ENDS = {"you can block the rest": "y uw k ae n b l aa k dh ah r eh s t hh", "when you win i go dark": "w eh n y uw w ih n ay g ow d aa r pau k hh", "get back up": "g eh t b ae k ah pau p hh", "let me keep this spark": "l eh t m iy k iy p dh ih s s p aa r pau k"}      # spelled by hand, with a gap and a puff of air so the last letter is heard
def pick(text, ev): return PICKS.get(f"{text}|{ev}", PICKS.get(text, 0))
@lru_cache(None)
def line(text, ev, **k): t, x = sing(text, [(a * U + 1., m, d * U * .97) for a, m, d in ev], spell=ENDS.get(text), **{**k, **NEW, "other": pick(text, ev)}); return t, cap(x)
def soft(x): h = hp(x, 1800, 2); top = 2.2 * h[abs(h) > 1e-4].std(); return (x - h + top * np.tanh(h / top)).astype("f4")      # a wide open vowel spikes; the consonants stay
def third(c, m): return max(t + o for t in VOICING[c][1] for o in (-12, 0, 12) if 3 <= m - t - o <= 9)
CUT = [(2, 1, "stutter", .5), (6, 2, "stutter", 1 / 3), (13, 1, "stutter", .5), (20, 2, "stutter", .5), (29, 1, "stutter", .5), (30, 2, "stutter", .25)]      # she and the guitar are cut in the same places      # she and the guitar are cut in the same places
def girl(share=0, of=1):
    p = P("girl"); turn = iter(range(999))
    # the layers mumble on purpose, so there is one clear set of consonants, and in the drop that one is brighter
    def say(b, l, g=1., wide=0., high=0., under=0., style=SOFT, edits=()):
        if next(turn) % of != share: return
        def lay(notes, g_, pan=0., **k):
            t, x = line(l[0], notes, **{**style, **(dict(clear=.2) if k else {}), **k}); x = soft(peq(x, 3200, .7, 6)) if style is FULL and not k else x; t = sec(b) - 1 + t
            if edits: y = np.zeros((round(40 * U * S), 2), "f4"); i = round((t - sec(b, -4)) * S); y[i:i + len(x)] += x[:len(y) - i, None]; x, t = glitch(y, [(a + 4, *e) for a, *e in edits]), sec(b, -4)      # 4 early, so a pickup stays whole
            p.put(t + PRE, x, g * g_, pan)
        lay(l[1], 1.); p.log.extend((b * 4 + a / 4, m, d / 4 * .95, "girl") for a, m, d in l[1])
        if wide: [lay(l[1], wide, .85 * s, cents=11 * s, seed=5 + s, head=1 + .03 * s) for s in (-1, 1)]
        if high: lay(l[1], high, .25, octave=1, head=1.1, breath=1.5, seed=9)
        if under: [lay(tuple((a, third(at(b, a), m), d) for a, m, d in l[1]), under, .6 * s, cents=7 * s, seed=20 + s, head=.97) for s in (-1, 1)]
    TAIL = {1: ((22, 2, "stutter", 1), (24, 4, "stutter", .5)), 3: ((25, 2, "stutter", .5), (27, 2, "stutter", 1 / 3)), 5: ((22, 6, "stop", 1.),), 7: ((24, 2, "stutter", .5), (26, 3, "stutter", .25))}      # only ever the end of a held word
    C = {**FULL, "clear": .6}; TICK = ((13, 1, "stutter", .5), (14, 2, "stutter", .25))
    for i, l in enumerate(A): say(i, l, .72, wide=(0, .08, .14, .18)[i])
    for i, l in enumerate(V1): say(8 + 2 * i, l, 1., wide=.1 if i < 4 else .16, under=.2 if i in (5, 7) else 0, edits=TAIL.get(i, ()))
    say(24, PRE1[0], .92, wide=.2, under=.15); say(26, PRE1[1], .98, wide=.24, under=.2, style=FULL); say(27, COUNT, .8, wide=.25, style=C, edits=TICK)
    for c, Z in ((28, B), (80, B2)):
        for i, l in enumerate(A + Z): say(c + i, l, 1.18, wide=.24, high=.1 if i < 4 else .14, under=.24, style=FULL)
    for c, F in ((40, FAST2), (92, FAST3)): say(c, FAST, 1.16, wide=.2, high=.12, style=FULL); say(c + 2, F, 1.16, wide=.2, high=.12, style=FULL, edits=CUT)
    for i, l in enumerate(V2): say(60 + 2 * i, l, 1.05, wide=.16, under=.2 if i in (1, 3, 5) else 0, edits=TAIL.get(i, ()))
    for i, l in enumerate(PRE2): say(72 + 2 * i, l, .8 + .08 * i, wide=.12 + .05 * i, under=.08 * i, style=FULL if i > 1 else SOFT)
    say(79, COUNT, .85, wide=.3, style=C, edits=TICK)
    for i, l in enumerate(A): say(108 + i, l, .75, wide=.14)
    return p


def bits():
    """Her, chopped: single words from the hook thrown around as an instrument while nobody sings."""
    p = P("bits")
    def bit(l, k, long, to):
        t, x = line(*l, **FULL); r = 2 ** ((to - l[1][k][1]) / 12); i = int((1 + l[1][k][0] * U - t) * S) - 900; y = x[max(0, i):max(0, i) + int(long * U * S * r) + 2]
        y = np.interp(np.arange(0, len(y) - 1, r), np.arange(len(y)), y); n = min(len(y) // 4, 500); y[:100] *= np.linspace(0, 1, 100); y[-n:] *= np.linspace(1, 0, n); return y
    PLAY, ONE, END, UP, MORE = (A[0], 0), (A[0], 2), (A[3], 2), (B[0], 2), (B[3], 2)
    T = dict(E=(64, 67, 71), G=(62, 67, 71), C=(64, 67, 72), D=(62, 66, 69)); one = [(0, UP, 1.8, 1), (3, UP, .9, 1), (4, UP, 1.8, 2), (7, PLAY, 2.8, 0), (10, END, 1.9, 1), (12, END, 3.6, 2)]; two = [(0, MORE, 2.8, 2), (3, MORE, 2.8, 1), (6, ONE, 1.8, 0), (8, MORE, .9, 1), (9, MORE, .9, 1), (10, MORE, 5., 2)]
    for lo, hi in ((36, 40), (44, 60), (88, 92), (96, 108)):
        for b in range(lo, hi):
            c = T[at(b)]
            for j, (a, (l, k), d, n) in enumerate(two if b % 2 else one): p.put(sec(b, a), bit(l, k, d, c[n]), .9, (-.4, .4, 0)[j % 3]); p.log.append((b * 4 + a / 4, c[n], d / 4, "bits"))
            if b % 4 == 3: [p.put(sec(b, 12 + j / 2), bit(*MORE, .48, c[j % 3]), .5, .7 * (-1) ** j) for j in range(8)]
    return p


# ---- the guitar
ANSWER = [(0, 76, 1, "pick >"), (1, 79, 1), (2, 84, 1, "tap"), (3, 74, 1, "pick"), (4, 79, 2, "slide >"), (6, 84, 1, "tap"), (7, 79, 1),
          (8, 79, 1, "pick >"), (9, 83, 1), (10, 86, 1, "tap"), (11, 78, 1, "pick"), (12, 83, 2, "slide >"), (14, 71, 2, "slide >"),
          (16, 78, 1, "pick >"), (17, 81, 1), (18, 86, 1, "tap"), (19, 81, 3, "slide ~ >"), (22, 78, 1, "pick"), (23, 81, 1),
          (24, 76, 1, "pick >"), (25, 79, 1), (26, 83, 1, "tap"), (27, 74, 1, "pick"), (28, 79, 4, "slide ~ >")]
ABOVE = [(0, 76, 5, "pick >"), (6, 74, 1, "pick"), (7, 76, 1), (8, 79, 3, "slide >"), (11, 84, 1, "tap"), (12, 79, 1), (13, 76, 1), (14, 79, 1), (15, 84, 1, "tap"),
         (16, 79, 5, "pick >"), (22, 78, 2, "pick"), (24, 83, 3, "slide >"), (27, 86, 1, "tap"), (28, 83, 1), (29, 79, 1),      # and it holds its breath while she falls
         (32, 78, 5, "pick >"), (38, 81, 4, "slide ~ >"), (42, 86, 1, "tap"), (43, 81, 1), (44, 78, 1), (45, 81, 1), (46, 78, 1, "pick"), (47, 81, 1),
         (48, 76, 5, "pick >"), (54, 74, 1, "pick"), (55, 76, 1), (56, 79, 2, "slide >"), (58, 83, 1, "tap"), (59, 79, 1), (60, 76, 1), (61, 79, 1), (62, 83, 1, "tap"), (63, 88, 1, "tap")]
SHRED = {c: [(0, a, 1, "pick >"), (1, b, 1), (2, d, 1, "tap"), (3, b, 3, "slide ~ >"), (6, a, 1, "pick"), (7, b, 1), (8, d, 1, "tap"), (9, b, 1), (10, a, 1, "pick >"), (11, b, 1), *t]
         for c, a, b, d, t in (("C", 76, 79, 84, [(12, 83, 4, "slide ~ >")]), ("G", 74, 79, 83, [(12, 86, 4, "slide ~ >")]), ("D", 74, 78, 81, [(12, 86, 1, "tap"), (13, 81, 1), (14, 78, 1), (15, 81, 1)]), ("E", 76, 79, 83, [(12, 88, 1, "tap"), (13, 83, 1), (14, 79, 2, "slide >")]))}
SING = [(16 * i + a, m + 12, d, "pick >" if a == 0 else "slide ~ >" if d > 4 else "") for i, l in enumerate(A + B) for a, m, d in l[1] if (i, a) != (0, -2)]
C2 = [(13, 1, "stutter", .5), (15, 1, "stutter", .5), (28, 2, "stutter", 1 / 3), (44, 2, "stutter", .5), (60, 2, "stutter", 1 / 3), (62, 2, "stutter", .25)]
C3 = [(6, 2, "stutter", .25), (14, 2, "stutter", 1 / 3), (24, 4, "order", (0, 2, 1, 2)), (30, 2, "stutter", .25), (38, 2, "back"), (46, 2, "stutter", .5), (52, 2, "jump", 12), (56, 4, "stutter", .5), (60, 4, "stutter", .25)]
def fat(ev, cuts, seed):
    """The same riff an octave down on heavier strings, power notes on the long ones, through a darker, harder amp."""
    low = [(a, (m - 12, m - 5) if d >= 3 and m % 12 != 6 else m - 12, d, *(h.replace("tap", "pick") if isinstance(h, str) else h for h in w)) for a, m, d, *w in ev]
    x = riff(low, "lead", drive=1.7, double=True, seed=seed); x = peq(peq(peq(x, 230, .8, 6), 480, .8, 4), 3000, .8, -2); x = over(x * 1.6, np.tanh, 2)[:len(x)] / 1.35; return glitch(x.astype("f4"), cuts)
def thick(x): return peq(peq(x, 420, .7, 4), 950, .8, 2.5)
def lead(share=0, of=1):
    p = P("lead"); turn = iter(range(99))
    def play(b, ev, cuts, seed, g, f, wet=0.):
        if next(turn) % of != share: return
        p.put(sec(b), fat(ev, cuts, 10 + seed), f); x = glitch(riff(ev, "lead", drive=1.1, double=True, seed=seed), cuts); p.put(sec(b), echo(x, wet) if wet else x, g); p.log.extend((b * 4 + e[0] / 4, e[1], e[2] / 4, "guitar") for e in ev)
    run = lambda b, n=4: [(16 * i + a, *w) for i in range(n) for a, *w in SHRED[at(b + i)]]
    STOP = CUT[:-2] + [(29, 5, "stop", 1.2)]
    play(4, ANSWER, CUT, 1, .82, 1.1, .13); play(6, ANSWER, STOP, 5, .82, 1.1, .13)
    for c in (28, 80): play(c, ABOVE, C2, 2 + c, .8, .8); play(c + 4, ABOVE, C3[:3] + C2[2:], 3 + c, .8, .8)
    play(36, run(36), C3, 7, 1., 1.05); play(88, run(88), C3[1:], 8, 1., 1.05)
    for c in (40, 92): play(c, ANSWER, CUT[4:], 3 + c, 1., 1.05); play(c + 2, ANSWER, CUT, 4 + c, 1., 1.05)
    play(52, run(52), C2, 21, 1., 1.05); play(56, run(56), C3, 22, 1., 1.05)
    play(100, SING[:len(SING) // 2], C2[2:], 31, 1.05, 1.15); play(104, [(a - 64, *w) for a, *w in SING[len(SING) // 2:]], C3[4:], 32, 1.05, 1.15)
    play(112, [(0, 83, 8, "slide:-4 ~ >")], [], 14, .9, 1.05, .13); p.a = thick(p.a).astype("f4"); return p


GRIND = ([(0, 1, 2.6, ">"), (3, 0, 1, "mute"), (4, 0, 1, "mute"), (6, 1, 1.7, ">"), (8, 0, 1, "mute"), (9, 0, 1, "mute"), (10, 1, 2.6, ">"), (13, 0, 1, "mute"), (14, 1, 1.8, ">")],
         [(0, 1, 1.6, ">"), (2, 0, 1, "mute"), (3, 1, 2.6, ">"), (6, 0, 1, "mute"), (7, 0, 1, "mute"), (8, 1, 3.6, ">"), (12, 0, 1, "mute"), (13, 0, 1, "mute"), (14, 0, 1, "mute"), (15, 0, 1, "mute")])
def chugs(share=0, of=1):
    """Big chords. Under her they keep her rhythm: one, the dip, and the landing. In the breaks they grind."""
    p = P("chugs"); turn = iter(range(99))
    def play(b, ev, cuts=(), g=1.):
        if next(turn) % of != share: return
        x = sum(riff(ev, "low", drive=1.4, seed=q + b) * v for q, v in ((0, 1.), (7, .8))); x = peq(peq(x, 110, .8, 5), 260, .8, 3).astype("f4"); p.put(sec(b), glitch(x, [*cuts]), g)
    def ride(b, n):
        ev = []
        for i in range(n):
            c = at(b + i); r = POWER[c]; k = 16 * i; ev += [(k, r, 5, ">"), (k + 6, r[0], 1, "mute"), (k + 7, r[0], 1, "mute"), (k + 8, r, 4.5, ">"), *([(k + 13, r[0], 1, "mute"), (k + 14, r[0], 1.7, "mute")] if c != "G" else [])]
        return ev
    both = lambda b, n: [e for i in range(2 * n) for r in [POWER[at(b, 8 * i)]] for e in ((8 * i, r, 2.6, ">"), (8 * i + 3, r[0], 1, "mute"), (8 * i + 4, r, 3.6, ">"))]
    grind = lambda b, n: [(16 * i + a, POWER[at(b + i)] if w else low(at(b + i)), d, h) for i in range(n) for a, w, d, h in GRIND[i % 2]]
    play(4, [(8 * i, POWER[at(4, 8 * i)], 7 if i % 4 < 3 else 5, ">") for i in range(8)], [(61, 5, "stop", 1.2)])
    for c in (28, 80): play(c, ride(c, 8)); play(c + 8, grind(c + 8, 4), [(46, 2, "stutter", .5), (60, 4, "stutter", .5)]); play(c + 12, both(c + 12, 4))
    play(44, grind(44, 4), [(12, 2, "stutter", .5), (28, 4, "stutter", .5), (40, 4, "order", (0, 2, 0, 3)), (56, 8, "stutter", 1)], .85); play(48, grind(48, 4), [(6, 2, "stutter", 1 / 3), (24, 4, "back"), (44, 4, "stutter", 1 / 3), (56, 4, "stutter", .5), (60, 4, "stutter", .25)], .85)
    play(52, ride(52, 8)); play(96, grind(96, 4), [(14, 2, "stutter", .25), (24, 8, "stutter", 1), (44, 4, "stutter", .5), (56, 8, "stop", 1.)], .95); play(100, ride(100, 8)); play(112, [(0, POWER["G"], 9, ">")]); return p


def muted():
    """Under the verses: the same heavy guitar, palm muted and dark, so the drops have something to open up from."""
    p = P("muted")
    def play(b, n, g, top):
        ev = [(16 * i + a, POWER[at(b + i)] if a == 0 else low(at(b + i)), 2.6 if a == 0 else 1.2, ">" if a == 0 else "mute") for i in range(n) for a in ((0, 4, 6, 8, 11, 12, 14) if i % 4 < 3 else (0, 3, 6, 8, 10, 12, 13, 14))]
        x = sum(riff(ev, "low", drive=1.1, seed=q + b) * v for q, v in ((21, 1.), (27, .8))); p.put(sec(b), lp(x, top, 2).astype("f4"), g)
    play(0, 4, 1., 1500); play(8, 8, .8, 1300); play(16, 8, .95, 1900); play(24, 3, 1.05, 2600); play(60, 12, .95, 2000); play(74, 2, .7, 1200); play(76, 3, 1., 2600); play(108, 4, 1., 1500); return p


# ---- low end
HITS = []; WILD = {44: breaks(seed=31, kit=1, wild=1., hold=.35, bars=4, step=1), 52: breaks(seed=12, kit=0, wild=.75, hold=.5, bars=4, step=1), 60: breaks(seed=5, kit=0, wild=.4, hold=.6, bars=4), 96: breaks(seed=44, kit=1, wild=1., hold=.3, bars=4, step=1), 100: breaks(seed=71, kit=0, wild=.9, hold=.4, bars=4, step=1)}
def lows():
    k, b = P("kicks"), P("bass"); lay = lambda bar, bars, g=1.: place(k, b, bars, bar, HITS, g)
    def hit(q, a, x, g): lay(q, Bars([(a, x, g)]))
    bounce = lambda c, busy=None: jump([c], busy=c in "CE" if busy is None else busy, dirt=.9, grit=1.2)
    def halves(q): return [x for a in (0, 0, 8, 8) for x in [at(q, a)]]
    for q in [*range(28, 36), *range(80, 88)]: lay(q, bounce(at(q)))
    for q in (36, 88): lay(q, hard([at(q + i) for i in range(4)], "double", scream=.8))
    for q in (40, 42, 92, 94): lay(q, hard([halves(q), halves(q + 1)], "double", scream=.6))
    for q in range(52, 60): lay(q, bounce(at(q), 2))
    for q in range(60, 72): lay(q, reverse([at(q)], grit=.6), .42)
    for q in range(16, 24): lay(q, jump([at(q)], dirt=.4, grit=.5), .4)
    for q in (100, 104): lay(q, hard([at(q + i) for i in range(4)], "double", scream=1.))
    for q in range(44, 52):                                                                # the breaks carry it; the kick lands with them
        for a, _, c in strokes(WILD[44])(q - 44):
            if c in "Kk": hit(q, a, kit.hit("kick", int(a) % 4).mean(1), .9)
    for q in range(96, 100): [hit(q, a, kick_hard(at(q), .36 if a else .55, 1.), 1.) for a in ((0, 10) if q % 2 == 0 else (0, 6, 10))]
    hit(112, 0, kick_hard("G", .75, .8), 1.)
    for q, steps in ((26, (0, 4, 8, 12)), (27, (0, 4, 8, 10, 12, 13)), (76, (0, 8)), (77, (0, 4, 8, 12)), (78, (0, 4, 8, 12)), (79, (0, 4, 8, 10, 12, 13))): [hit(q, a, hp(kit.hit("kick", 0).mean(1), 60), .55 + .02 * a) for a in steps]
    for q in [*range(0, 4), *range(108, 112)]: b.tune("sub", [(q * 4, low(at(q)), 3.8)], .8, .36)
    for q in range(4, 8): [b.tune("long_808", [(q * 4 + h * 2, low(at(q, 8 * h)), 1.8 if (q, h) != (7, 1) else 1.2)], .9, .95) for h in (0, 1)]
    for q in range(8, 16): b.tune("long_808", [(q * 4, low(at(q)), 2.3), (q * 4 + 2.5, low(at(q)), 1.3)], .8, .48)
    for q in [24, 25, 26, *range(72, 79)]: b.tune("reese", [(q * 4, low(at(q)), 3.9)], .8, .35 + .3 * (fade(q, 24, 27) if q < 30 else fade(q, 72, 79)))
    # breakbeat bass: growls that answer each other
    def growl(q, a, d, inst, dive=0, g=1.): x = note(inst, low(at(q)), round(d * U, 5), .95, 0, int(a) % 5); b.put(sec(q, a), bend(x, dive, 90) if dive else x, g)
    for q in [*range(44, 52), *range(96, 100)]:
        for a, d, i, v in (((0, 2.8, "shear", 0), (3, 2.8, "mandible", 0), (6, 3.8, "shear", 0), (10, 5.8, "mandible", 0)) if q % 2 == 0 else ((0, 1.8, "mandible", 0), (2, 1.8, "mandible", 0), (4, 3.8, "shear", 5), (8, 3.8, "snarl", 0), (12, 3.8, "shear", -7))): growl(q, a, d, i, v)
    # what never lets go: a torn bass held under the bounce. Its bottom is taken out, so the kick and the bounce keep the sub to themselves
    held = P("held")
    for q in [*range(4, 8), *range(28, 44), *range(52, 60), *range(80, 96), *range(100, 108), 112]:
        n = len(SONG[q])
        for h in range(n):
            for inst, g in (("fuzz_bass", 1.), ("reese", .7)): held.put(sec(q, 8 * h), note(inst, low(SONG[q][h]), (15.6 if n == 1 else 5 if (q, h) == (7, 1) else 7.7) * U, .95, 0, q % 4), g * (.8 if q < 8 else 1))
    x = held.a.mean(1); x = over(x / (abs(x).max() + 1e-9) * 4, np.tanh, 2)[:len(x)]; x = lp(hp(x, 85, 3), 3200, 1); b.a += (.46 * x)[:, None].astype("f4")
    for p in (k, b): p.a += 1.5 * lp(p.a, 170, 1)                                          # weight at the bottom, the same on both so they stay in step
    return k, b


# ---- drums
def chops():
    p = P("chops")
    for lo, hi, z, g in ((22, 24, 44, .5), (38, 40, 44, 1.), (44, 52, 44, 1.7), (52, 60, 52, 1.5), (60, 72, 60, .8), (90, 92, 96, 1.2), (96, 100, 96, 1.7), (100, 108, 100, 1.5)):
        for b in range(lo, hi):
            for a, d, v in WILD[z](b - lo): p.put(sec(b, a), kit.chop(v["chop"], v["index"], round(d * U, 5), v["pitch"], v["rev"]), v["v"] * g, v.get("pan", 0))
    for lo, hi in ((44, 60), (96, 108)): i, j = round(sec(lo) * S), round(sec(hi) * S); x = p.a[i:j]; p.a[i:j] = over(x, lambda q: np.tanh(1.8 * q), 2)[:len(x)]
    i, j = round(sec(60) * S), round(sec(72) * S); p.a[i:j] -= .35 * hp(p.a[i:j], 2200, 1); return p                                      # room for her


def tops():
    p = P("tops"); R = rng("freefall tops", 1); h = lambda b, a, name, g, pan=0., v=None: p.put(sec(b, a), kit.hit(name, int(R.integers(4)) if v is None else v), g * R.uniform(.93, 1.05), pan)
    for b in range(4, 8): h(b, 8, "snare", .6); h(b, 8, "clap", .4); [h(b, a, "hat", .2, .3) for a in range(0, 16, 2)]
    for b in [*range(8, 24), *range(60, 72)]:
        h(b, 8, "snare", .5); h(b, 8, "clap", .35); [h(b, a, "hat", .2 if a % 4 == 0 else .13, .25) for a in range(0, 16, 2)]
        if b % 4 == 3: [h(b, a, "hat", .15, .5 * np.sin(2 * a), 0) for a in (12.5, 13, 13.33, 13.67, 14, 14.25, 14.5, 14.75, 15, 15.5)]
        if b % 4 == 1: h(b, 13, "perc", .2, -.5)
    for b in (24, 25, 26, 27, *range(74, 80)):
        z = 27 if b < 30 else 79
        for a in np.arange(0, 14, {0: 1, 1: 2, 2: 4}.get(z - b, 8)): h(b, a, "snare2", .18 + .5 * fade(b + a / 16, z - 4, z + 1), 0, int(a) % 4)
    for b in [*range(28, 44), *range(52, 60), *range(80, 96), *range(100, 108)]:
        for a in (4, 12): h(b, a, "clap", .7); h(b, a, "snare", .35)
        for a in (2, 6, 10, 14): h(b, a, "open", .34, -.15)
        for a in range(1, 16, 2): h(b, a, "hat", .16, .4)
    for b in range(44, 52): [h(b, a, "snare", .5) for a in (4, 12)]
    for b in range(96, 100): h(b, 8, "snare", .95); h(b, 8, "clap", .7)
    for b in (4, 28, 32, 36, 40, 44, 52, 56, 80, 84, 88, 92, 96, 100, 104, 112): h(b, 0, "crash", .6, .2)
    return p


# ---- light
def chords():
    p = P("chords")
    for b in [*range(0, 4), *range(8, 27), *range(60, 79), *range(108, 112)]: p.chord("wide_pad", b * 4, VOICING[at(b)][1][:3], 3.9, .55, .35 + .03 * (b % 4), 0, wide=.7)
    for b in [*range(28, 40), *range(52, 60), *range(80, 92), *range(100, 108)]:
        for a, d in ((0, 5.6), (6, 1.8), (8, 7.6)): p.chord("saw_chord", b * 4 + a / 4, VOICING[at(b)][1], d / 4, .85, .85, 0, wide=.85)
    for b in [*range(40, 44), *range(92, 96)]:
        for a, d in ((0, 2.7), (3, .9), (4, 3.7), (8, 2.7), (11, .9), (12, 3.7)): p.chord("saw_chord", b * 4 + a / 4, VOICING[at(b, a)][1], d / 4, .85, .85, 0, wide=.85)
    for b in (25, 26, 27, 76, 77, 78, 79):
        for a in range(0, 14, 2): p.chord("saw_chord", b * 4 + a / 4, VOICING[at(b)][1], .4, .7, .25 + .6 * fade(b + a / 16, 25 if b < 30 else 76, 28 if b < 30 else 80), 0, wide=.8)
    p.chord("saw_chord", 448, VOICING["G"][1], 2.6, .85, .9, 0, wide=.85); return p


def air():
    p = P("air"); R = rng("freefall air", 1)
    for b, d, g in ((3, 1., .4), (23, 1., .4), (26, 1.875, .9), (39, 1., .5), (43, 1., .6), (51, 1., .6), (76, 3.875, .9), (91, 1., .5), (95, 1., .7), (99, 1., .7)): t = tm(sec(d)); u = t / t[-1]; p.put(sec(b), move(noise(R, len(t), 2), 400 + 8000 * u ** 2, 1.5, 1) * (u ** 2 * np.minimum(1, (1 - u) / .01))[:, None], g)
    for b in (4, 28, 44, 80, 96, 100, 112): t = tm(2.2); p.put(sec(b), np.tanh(2 * sin(phase(34 + 130 * np.exp(-t / .06))) * np.exp(-t / .5)) * ease(t / .003), .4)
    return p


# everyone but her: (bar, step, steps, what, how much). The holes are the breath before a drop
CUTS = [(23, 12, 4, "loop", .5), (27, 14, 2, "hole", 0), (43, 12, 4, "loop", .5), (47, 12, 4, "loop", 1), (49, 8, 4, "back", 0), (51, 8, 6, "loop", .5), (51, 14, 2, "hole", 0), (55, 12, 4, "loop", .5), (59, 8, 8, "stop", 0), (71, 12, 4, "hole", 0), (79, 14, 2, "hole", 0), (91, 12, 4, "loop", .5), (95, 12, 4, "hole", 0), (97, 8, 8, "loop", 1), (99, 12, 4, "loop", .25), (103, 12, 4, "loop", .5), (107, 8, 8, "stop", 0)]
def cut(a, name):
    if name in ("girl", "air"): return
    for b, st, n, kind, q in CUTS:
        i, j = round(sec(b, st) * S), round(sec(b, st + n) * S); x = a[i:j]; L = len(x); f = lambda z, w: z * np.minimum(1, np.minimum(np.arange(len(z)), np.arange(len(z))[::-1]) / w)[:, None]
        if kind == "hole": x *= np.maximum(0, 1 - np.arange(L) / 300)[:, None]
        elif kind == "back": x[:] = f(x[::-1].copy(), 96)
        elif kind == "stop":
            v = np.linspace(1, 0, L) ** .8; g = np.cumsum(v).clip(0, L - 1.01); k = g.astype(int); w = (g - k)[:, None]; x[:] = (x[k] * (1 - w) + x[k + 1] * w) * ease(np.arange(L)[::-1] / (.12 * L))[:, None]
        else: k = round(q * U * S); x[:] = np.tile(f(x[:k].copy(), 48), (-(-L // k), 1))[:L]; x[-96:] *= np.linspace(1, 0, 96)[:, None]


#              level rank send duck low give body
SET = dict(girl=(7.2, 1, .045, 0, 160), kicks=(0, 2, .01, 0, 27, 4.), bass=(3, 2, .01, .4, 27, 6., 3.), lead=(4, 3, .07, .2, 110, 3.), chugs=(3, 3, .03, .35, 60, 4.), chops=(3, 2, .05, .15, 120, 4.), bits=(-1, 3, .1, .15, 250, 4.), chords=(-5, 5, .2, .6, 220, 7.), muted=(-5, 4, .06, 0, 70), tops=(-3.5, 4, .06, .1, 250), air=(-9, 5, .15, 0, 30))
def one(job):
    name, *part = job
    got = globals()[name](*part); got = got if isinstance(got, tuple) else (got,)
    for p in got:
        cut(p.a, p.name)
        if p.name != "girl": p.a = np.concatenate([np.zeros((round(PRE * S), 2), "f4"), p.a])
    return [(p.name, p.a, p.log) for p in got], HITS


if __name__ == "__main__":
    riff([(0, 60, 1)]); got = {}; kicks = []; N = 6
    with ProcessPoolExecutor(4) as pool:
        for ps, h in pool.map(one, [("lows",), *[("girl", i, N) for i in range(N)], *[("lead", i, N) for i in range(N)], *[("chugs", i, 4) for i in range(4)], *[(n,) for n in ("bits", "chops", "chords", "muted", "tops", "air")]]):
            for n, a, l in ps: got[n] = (got[n][0] + a, got[n][1] + l) if n in got else (a, l)
            kicks = h if ps[0][0] == "kicks" else kicks
    class Q: pass
    ps = []
    for n in SET: q = Q(); q.name, q.log = n, got[n][1]; ps.append(q)
    c = clashes(ps, .2); print("clashes:", len(c), c[:30]); inside = lambda s: any(sec(b, a) < s < sec(b, a + n) for b, a, n, *_ in CUTS)
    mix({n: Track(got[n][0], *s) for n, s in SET.items()}, OUT / "CONTINUE", [(t + PRE, g) for t, g in kicks if not inside(t)], -8.5, dict(seconds=1.4, size=.7, bass=.7, air=.8, lo=300, hi=9500), glue=.05, seconds=PRE + sec(BARS - 1, 12), title="CONTINUE?", tail=1.4, sections=[(n, PRE + sec(a), PRE + sec(min(b, BARS - .3))) for n, a, b in FORM])
