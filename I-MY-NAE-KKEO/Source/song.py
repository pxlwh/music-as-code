"""I, MY, 내 거 (I, my, mine): a clingy crush. K-pop, 131 BPM, F# minor, 88 bars. The drums stay clean and springy; only the dance break gets the dirt. python song.py"""
import os, sys; from pathlib import Path; H = Path(__file__).resolve().parent; sys.path[:0] = [str(H), str(H.parents[1] / "engine")]; sys.dont_write_bytecode = True; os.environ["MATPLOTLIBRC"] = str(H / "matplotlibrc")      # a font that has Hangul, for the spectrogram's title
import numpy as np, kit; from concurrent.futures import ProcessPoolExecutor
from bank import note; from mix import Track, mix; from pattern import rng; from play import Part, bend; from voices import S, hp, lp, peq
from lines import *
FORM = [("chant", 4), ("verse", 8), ("build", 4), ("chorus", 8), ("chant 2", 4), ("break", 8), ("verse 2", 8), ("build 2", 4), ("chorus 2", 8), ("chant 3", 4), ("bridge", 8), ("soft", 4), ("chorus 3", 8), ("chant 4", 4), ("out", 4)]; AT, N = {}, 0
for k, n in FORM: AT[k] = N; N += n
at = lambda b, a=0.: (b * 16 + a) * U; CH = lambda b: ((26, (61, 62, 66, 69)), (28, (59, 64, 66, 68)), (30, (61, 64, 66, 69)), (25, (59, 61, 64, 68)))[b % 4]      # Dmaj7 E F#m7 C#m7
R = rng("kpop full"); hits = []; P = {q: Part(BPM, N * 4 + 8, q, loose=0.) for q in "girl soft ads chops boots growl kicks tops bass keys walls".split()}

# ---- her
def vocals():
    J = [(*q, ()) for q in V1 + V2 + BUILD + HOOK + BRIDGE] + [(*q, SIDE[s]) for q in BUILD + HOOK + BRIDGE + [CHANT] for s in (-1, 1)] + [(t, under(ev), ()) for t, ev in HOOK] + [(*CHANT, ()), (*NAE, ()), (*YOOHOO, SMALL), *[(*q, ()) for q in CUT.values()]]; J = list(dict.fromkeys(J))
    with ProcessPoolExecutor(3) as ex: got = dict(zip(J, ex.map(sing, J)))
    print("sung", len(J), flush=True)
    def put(p, b, a, j, g, pan=0.): z, x = got[j]; w = (b * 16 + a) * U - 1 + z; P[p].put(max(0., w), x[max(0, round(-w * S)):].astype("f4"), g, pan)
    def sung(b, q, wide, p="girl"): put(p, b, 0, (*q, ()), 1.); wide and [put(p, b, .1, (*q, SIDE[s]), wide, .85 * s) for s in (-1, 1)]
    for k, w in (("chant", 0.), ("chant 2", .4), ("chant 3", .4), ("chant 4", .45), ("out", .2)):
        for i in range(4): sung(AT[k] + i, CHANT, w or (.25 if i > 1 else 0.)); i % 2 and put("girl", AT[k] + i, 11, (*NAE, ()), .85)      # mine, in Korean, on its own and slower
    for k, L in (("verse", V1), ("verse 2", V2)): [sung(AT[k] + b, q, 0.) for b, q in enumerate(L)]
    for k in ("build", "build 2"): [sung(AT[k] + b, q, .15 + .05 * b) for b, q in enumerate(BUILD)]
    for k, w, h in (("chorus", .35, .28), ("chorus 2", .4, .38), ("chorus 3", .45, .45)):
        for b, (t, ev) in enumerate(HOOK): z = AT[k] + b; sung(z, (t, ev), w); put("girl", z, .05, (t, under(ev), ()), h, .3); k == "chorus 3" and b in (1, 5) and put("ads", z, 12, (*YOOHOO, SMALL), .8, .5 if b == 1 else -.5)
    for b, q in enumerate(BRIDGE): sung(AT["bridge"] + 2 * b, q, .3, "soft")
    for b, q in enumerate(HOOK[:4]): sung(AT["soft"] + b, q, .12, "soft")
    return got

# ---- the band
def D(b, name, steps, g, pan=0., part="tops"): [P[part].put(at(b, a), kit.hit(name, int(a) % 4), g * R.uniform(.92, 1.05), pan * (-1) ** int(a // 2)) for a in steps]
def K(b, steps, g=1.): D(b, "kick", steps, g, 0, "kicks"); hits.extend((at(b, a), g) for a in steps)
def low(b, a, d, inst, up=0, g=1.): P["bass"].put(at(b, a), note(inst, CH(b)[0] + up, round(d * U, 5), .95, 0, int(a) % 5), g)
def bell(b, steps, g): T = CH(b)[1]; [P["keys"].put(at(b, a), note("glass_rim", T[(q * 2 + b) % 4] + 12, .35, .8, 0, q % 5), g, .4 * (-1) ** q) for q, a in enumerate(steps)]
def wall(b, inst, steps, d, g): [P["walls"].chord(inst, b * 4 + a / 4, CH(b)[1], d, .8, g, 0, wide=.8) for a in steps]
def growl(b, a, d, up=0, g=.8, v=0, dirt=False): x = note("mandible", CH(b)[0] + up, round(d * U, 5), .95, 0, int(a) % 5); x = np.tanh(4 * x / abs(x).max()) * .8 * abs(x).max() if dirt else x; P["growl"].put(at(b, a), bend(x, v, 100) if v else x, g)
def boot(b, a, d):
    """A hard kick that is also the bass: a falling sine, crushed, its tail on the chord's root."""
    t = np.arange(int(d * U * S)) / S; f0 = 440 * 2 ** ((CH(b)[0] + 12 - 69) / 12); f = f0 + 260 * np.exp(-t / .022) + 60 * np.exp(-t / .07); x = np.tanh(7 * np.sin(2 * np.pi * np.cumsum(f) / S) * np.exp(-t / .3)); x = lp(peq(x, 180, .8, 4.), 5200, 2); x[-600:] *= np.linspace(1, 0, 600); P["boots"].put(at(b, a), np.stack([x, x], 1).astype("f4"), .5); hits.append((at(b, a), 1.))
def rolling(b, four, ok):
    """Choruses and chants: a kick pattern that rolls over the bar, clean."""
    ks = ok((0, 2, 7, 10) if b % 2 == 0 else (0, 3, 10)); K(b, ks); D(b, "snare", ok((4, 12)), .75); D(b, "clap", ok((4, 12)), .6); D(b, "ghost", ok((7, 9, 15) if b % 2 == 0 else (6, 14)), .4, .2); D(b, "hat", ok(range(0, 16, 2)), .2, .2); D(b, "open", ok((6, 14)), .2, .3); four and D(b, "snare", ok((14, 15)), .5)
    for a, c in zip(ks, [*ks[1:], 16]): d = min(4., (c - a) * .92); low(b, a, d, "long_808"); growl(b, a, d, 12, .3)
    wall(b, "stab", ok((3, 6, 11)), .25, .6)
def dirty(b, four, ok):
    """The dance break: the kick is the bass, and the growl is crushed."""
    ks = ok((0, 6) if four else (0, 2, 7, 10) if b % 2 == 0 else (0, 3, 10, 11)); [boot(b, a, min(5., (c - a) * .92)) for a, c in zip(ks, [*ks[1:], 16])]
    if four: D(b, "snare2", ok((4, 8, 9, 10, 11, 11.5, 12, 12.5, 13, 13.5)), .75, .2)
    else: D(b, "snare", ok((4, 12)), 1.05); D(b, "clap", ok((4, 12)), .4); D(b, "ghost", ok((1, 6, 7, 9, 15) if b % 2 == 0 else (5, 7, 9, 14)), .6, .2)
    D(b, "hat", ok(range(0, 16, 2)), .3, .2); D(b, "hat", ok(range(1, 16, 2)), .16, .3); D(b, "open", ok((6, 14)), .28, .3)
    for a, d, u, v in ((0, 1.7, 0, 0), (4, 2.6, 12, 0), (7, 2.6, 0, 0), (10, 5.4, 0, 5)) if b % 2 == 0 else ((0, 2.6, 0, 0), (3, 4.6, 0, -3), (10, .9, 12, 0), (11, 4.4, 0, 0)): growl(b, a, d, u, .85, v, True)
def tough(b, ok):
    """Verse 2: the same family one size down, so the chorus still has somewhere to go."""
    ks = ok((0, 7, 10) if b % 2 == 0 else (0, 3, 10)); K(b, ks, 1.05); D(b, "snare", ok((4, 12)), .8); D(b, "clap", ok((4, 12)), .35); D(b, "ghost", ok((7, 9, 15) if b % 2 == 0 else (6, 14)), .5, .2); D(b, "hat", ok(range(0, 16, 2)), .24, .2); D(b, "hat", ok(range(1, 16, 2)), .12, .3)
    for a, c in zip(ks, [*ks[1:], 15]): low(b, a, min(5., (c - a) * .92), "long_808")
def plain(b, ok):
    """The first verse: a kick on every beat."""
    K(b, ok((0, 4, 8, 12)), .8); D(b, "clap", ok((4, 12)), .75); D(b, "snare", ok((4, 12)), .1); D(b, "open", ok((2, 6, 10, 14)), .12, .15); [low(b, a, d, "long_808", u, .68) for a, d, u in ((0, 2.7, 0), (3, 2.7, 0), (6, 1.8, 12), (8, 2.7, 0), (11, 2.7, 0), (14, 1.8, 12)) if a in ok((0, 3, 6, 8, 11, 14))]
#     the tune of the dance break: her "my" and "you", cut out and played
TUNE = (((0, "my", 73, 2), (3, "my", 73, 2), (6, "my", 71, 1.6), (8, "you", 73, 3), (12, "my", 69, 1.8), (14, "my", 71, 1.8)), ((0, "my", 71, 2), (3, "my", 71, 2), (6, "my", 69, 1.6), (8, "you", 68, 5)),
        ((0, "my", 73, 2), (3, "my", 73, 2), (6, "my", 76, 1.6), (8, "you", 73, 3), (12, "my", 71, 1.8), (14, "my", 69, 1.8)), ((0, "my", 71, 2), (3, "my", 68, 2), (6, "you", 71, 6), (13, "my", 68, .9), (14, "my", 68, .9), (15, "my", 68, .9)))
def make():
    got = vocals()
    def chop(b, a, w, m, d, g, pan): z, x = got[(*CUT[w], ())]; x = x[max(0, int((1 - z) * S) - 1500):]; n = int(d * U * S); y = np.interp(np.arange(n) * 2 ** ((m - 69) / 12), np.arange(len(x)), x, right=0.); y[:60] *= np.linspace(0, 1, 60); e = min(n // 3, 900); y[-e:] *= np.linspace(1, 0, e); P["chops"].put(at(b, a), y.astype("f4"), g, pan)
    for b, (k, i) in enumerate((k, i) for k, n in FORM for i in range(n)):
        two = k[-1] in "234"; big = k[:6] == "chorus" or k in ("chant 2", "chant 3", "chant 4", "break"); verse = k[:5] == "verse"; stop = 12 if verse and i == 7 else 14 if k == "break" and i == 7 else 16; ok = lambda s: [a for a in s if a < stop]
        if k[:5] == "build":      # no drums to stand on, only claps and a snare that comes closer
            wall(b, "halo", (0,), 3.8 if i < 3 else 2., .8); D(b, "clap", (4, 12) if i < 2 else (0, 4, 8, 12) if i == 2 else (0, 2, 4, 6), .35 + .1 * i); i < 3 and D(b, "snare", (0, 4, 8, 12) if i < 2 else range(0, 16, 2), .12 + .06 * i); i < 3 and low(b, 0, 14, "sub", 12, .24); bell(b, (0, 3, 6, 9, 12) if i < 3 else (0, 3), .4); two and i < 3 and K(b, (0, 8), .6); continue
        if k in ("bridge", "soft"):      # nobody dances: chords, a low note, a few bells
            wall(b, "wide_pad", (0,), 3.8, .8); wall(b, "tine", (0, 6) if k == "bridge" else (0, 6, 10), .9, .9); low(b, 0, 15 if k == "bridge" else 7, "sub", 12, .34); bell(b, (2, 5, 9, 14), .35)
            if k == "bridge" and i > 3: D(b, "rim", (4, 12), .35, .3)
            if k == "soft": D(b, "clap", (4, 12) if i < 3 else (4, 8, 10, 12, 13, 14, 15), .4); i > 1 and K(b, (0, 4, 8, 12) if i == 2 else (0, 4), .7)
            continue
        bell(b, ok((0, 3, 5, 8, 11, 13)) if not (k == "out" and i == 3) else (0, 3), .5); (big or k in ("chant", "out")) and wall(b, "halo", (0,), 3.8, .7); k == "verse 2" and wall(b, "tine", ok((0, 6, 10)), .4, .7)
        if k == "chant" and i < 2 or k == "out" and i > 1: continue
        if k == "break": dirty(b, i % 4 == 3, ok)
        elif big: rolling(b, i % 4 == 3, ok)
        elif k == "verse 2": tough(b, ok)
        else: plain(b, ok)
        if k == "break": [chop(b, a, w, m, d, 1. if i < 4 or q % 2 else .9, .25 * (-1) ** q) for q, (a, w, m, d) in enumerate(TUNE[i % 4]) if a < stop]; i > 3 and wall(b, "stab", ok((2, 6, 10, 14)), .25, .7)
        if k == "chorus 3": wall(b, "saw_chord", (0,), 3.6, .5); [chop(b, a, w, m, d, .4, .7) for a, w, m, d in TUNE[i % 4] if a >= 12]
    for k, g in (("verse", .12), ("chorus", .25), ("break", .25), ("chorus 2", .25), ("chorus 3", .3)): D(AT[k], "crash", (0,), g)
    for p in ("girl", "soft"): g = peq(P[p].a, 2100, .9, -2.); q = hp(g, 5000, 2); P[p].a = (g - q + .3 * np.tanh(q / .3)).astype("f4")
    #          level, rank, reverb, duck, low cut, body, meat
    SET = dict(girl=(8., 1, .06, 0, 165), soft=(6., 1, .2, 0, 165), ads=(1., 1, .18, 0, 220), chops=(6., 1, .12, .1, 200), boots=(3., 2, .01, 0, 30, 5.), growl=(1.5, 2, .03, .35, 80, 7.), kicks=(4.5, 2, .01, 0, 27, 5.), tops=(2., 2, .06, .05, 200, 5.), bass=(5., 2, 0., .4, 24, 4., 6.), keys=(-1., 3, .16, .15, 200, 4.), walls=(-1., 3, .15, .3, 180, 4.))
    mix({k: Track(p.a, *SET[k]) for k, p in P.items()}, H / "build" / "I, MY, 내 거", hits, -9.1, dict(seconds=1.2, size=.7), glue=.09, seconds=at(N), title="I, MY, 내 거", tail=2.5, sections=[(k, at(AT[k]), at(AT[k] + n)) for k, n in FORM])
if __name__ == "__main__": make()
