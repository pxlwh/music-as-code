"""TXTING. 172 BPM drum and bass in B minor, seen through fog. She is waiting for a message, then writing one."""
import sys; from pathlib import Path; HERE_ = Path(__file__).resolve().parent; sys.path[:0] = [str(HERE_), str(HERE_.parents[1] / "engine")]; sys.dont_write_bytecode = True
import numpy as np, kit; from functools import lru_cache; from concurrent.futures import ProcessPoolExecutor
from bank import note; from mix import Track, mix; from pattern import breaks, rng; from play import Part, bend, clashes
from voices import S, ease, hp, lp, move, noise, peq, tm; from lines import *; from girl import phones, raw
#     leaning on G, so it never quite lands
TONES = dict(G=(59, 62, 66), D=(57, 62, 66), B=(59, 62, 69), A=(57, 61, 64), E=(59, 64, 67)); ROOT = dict(G=31, D=38, B=35, A=33, E=28); OUT = HERE_ / "build"
P = lambda n, **k: Part(BPM, BARS * 4 + 14, n, **{**dict(loose=0.), **k}); sec = lambda b, a=0.: (b * 16 + a) * U; ch = lambda b: SONG[min(b, BARS - 1) // 2]
V1_, H1, B1, V2_, H2, Q, HV, H3 = range(16, 32), range(32, 48), range(48, 80), range(80, 96), range(96, 112), range(112, 128), range(128, 144), range(144, 160); HOOKS = [*H1, *H2, *H3]; BREAKS = [*B1, *HV]; DRUMS = [*V1_, *H1, *B1, *V2_, *H2, *HV, *H3]


# ---- her
@lru_cache(None)
def say(l, take=None, **k):
    """A line, soft and close, lightly tuned."""
    return raw(l[0], [(1 + a * 2 * U, m, d * 2 * U * .96) for a, m, d in l[1]], TAKES.get(KEY(l), 0) if take is None else take, SPELL.get(l[0]) or " ".join(phones(l[0])), 1.8, **{**dict(glide=.03, scoop=.2, vib=.15, breath=.8, flat=.35, bright=2.2, talk=.1), **k})
def under(l, b):
    """The second voice: the nearest chord note at least three semitones below hers."""
    T = [t + o for t in TONES[ch(b)] for o in (-12, 0)]; return l[0], tuple((a, max(t for t in T if t <= m - 3), d) for a, m, d in l[1])
def girl(share=0, of=1):
    p = P("girl")
    if share == 0:
        for b, l, g in WHISPER: t, x = say(l, TAKES.get(f"bar {b}"), breath=1.3); p.put(sec(b) - 1 + t, x, g * .75)
    for b, l, g, wide, low in PLAN[share::of]:
        n = TAKES.get(f"bar {b}"); t, x = say(l, n); at = sec(b) - 1; p.put(at + t, x, g); p.log.extend((b * 4 + a / 2, m, d / 2 * .9, "girl") for a, m, d in l[1])      # some lines have a take chosen over the music at that bar
        for s in (-1, 1): t, y = say(l, n, cents=11 * s, seed=5 + s, head=1 + .03 * s, breath=1.4); p.put(at + t + .012 + .005 * s, y, g * wide, .85 * s)
        if low:
            for s in (-1, 1): t, y = say(under(l, b), cents=7 * s, seed=11 + s, breath=1.3); p.put(at + t + .008, y, g * low, .6 * s)
    return p
def ads():
    p = P("ads")
    for i, (b, a, w, ms) in enumerate(ADS):
        t, x = say((w, ms), head=1.04, talk=1., breath=1.4); at = sec(b, 2 * a) - 1 + t
        for k in range(4): p.put(at + k * 3 * U, x if not k else hp(x, 500 + 300 * k), (.64 if b in HOOKS else .8) * .5 ** k, .6 * (-1) ** (i + k))
    for b, l, g in WHISPER:                                                    # the whispers themselves are in girl(), dry and close; this is only their echo
        t, x = say(l, breath=1.3)
        if b < 160: [p.put(sec(b) - 1 + t + k * 6 * U, hp(x, 700), g * .3 * .55 ** k, .7 * (-1) ** k) for k in range(1, 5)]
    return p
def bit(l, k, long, shift=0., rev=False, slow=0.):
    """One syllable of a line as a sample: any length, any pitch, backwards, or running down like a tape."""
    t, x = say(l); i = max(0, int((1 + l[1][k][0] * 2 * U - t) * S) - 2600); n = int(long * U * S); y = np.interp(np.cumsum(2 ** (shift / 12) * np.linspace(1, 1 - slow, n)), np.arange(len(x) - i), x[i:], right=0.); e = min(n // 3, 700); y[:90] *= np.linspace(0, 1, 90); y[-e:] *= np.linspace(1, 0, e); return y[::-1].copy() if rev else y
#           step, which word, steps long, semitones up, backwards. s say, h here, t ty, p ping, o three
SRC = dict(s=(HOOK[0], 0), h=(HOOK[1], 2), t=(V1[0], 2), p=(V1[0], 3), o=(V1[2], 0))
CUT = [((0, "s", 1.9, 0), (2, "s", .9, 0), (3, "s", .9, 0), (6, "h", 3.6, 0), (11, "s", .9, 5), (12, "s", 1.9, 0), (14, "t", 1.9, 0)), ((0, "h", 2.8, 0), (3, "h", 2.8, -5), (8, "s", 3.8, 0, 1), *((12 + i * 4 / 3, "s", 1.2, (0, 0, 7)[i]) for i in range(3))),
       ((2, "s", .9, 0), (3, "s", .9, 0), (4, "s", 1.9, 0), (8, "h", 1.9, 5), (10, "h", 3.8, 0)), ((0, "t", 3.8, 0, 1), (4, "h", 1.9, 0), (6, "h", 1.9, -5), *((12 + i / 2, "s", .48, i) for i in range(8))),
       ((0, "t", .9, 0), (1, "t", .9, 0), (3, "t", .9, 3), (4, "p", 3.6, 0), (10, "t", .9, 0), (11, "t", .9, 0), (12, "p", 3.6, -4)), ((0, "h", 5.8, 0), (6, "h", 5.8, 3), (12, "o", 1.9, 0), (14, "o", 1.9, 5)),
       ((0, "o", 2.8, 0), (3, "o", 2.8, 0), (6, "s", .9, 0), (7, "s", .9, 0), (8, "h", 7.6, 0)), (*((i * 4 / 3, "s", 1.2, (0, 0, 3, 0, 7, 3)[i]) for i in range(6)), (8, "h", 3.8, 0, 1), (12, "h", 3.8, 0))]
CHOPPED = [(range(24, 32), .4, (5, 4)), (range(48, 64), .85, (0, 1, 2, 3)), (range(64, 80), 1., (6, 7, 4, 1, 5, 3, 0, 7)), (range(88, 96), .5, (4, 5)), (HV, 1.05, (7, 3, 6, 1, 0, 7, 4, 3)), (range(158, 160), .5, (2, 3))]
def bits():
    p = P("bits")
    for bars, g, pats in CHOPPED:
        for n, b in enumerate(bars):
            for i, (a, w, d, up, *rev) in enumerate(CUT[pats[n % len(pats)]]):
                l, k = SRC[w]; m = l[1][k][1]; near = min((t + 12 * o for t in TONES[ch(b)] for o in (0, 1)), key=lambda q: abs(q - m - up)); x = bit(l, k, d, near - m, bool(rev)); s = .45 * (-1) ** i; p.put(sec(b, a), x, g, s); p.put(sec(b, a + 3), hp(x, 900), g * .3, -s)
    for b, w, d, up, g in ((8, "h", 14, -12, .5), (12, "o", 14, -12, .5), (112, "h", 26, -12, .6), (120, "h", 26, -7, .5), (160, "h", 24, -12, .5)): l, k = SRC[w]; p.put(sec(b), hp(bit(l, k, d, up, True), 200), g)
    for b in (47, 79, 143): [p.put(sec(b, 8 + i / 2 if i < 8 else 12 + (i - 8) / 3), bit(*SRC["s"], .45, i * .75), .35 + .03 * i, .5 * (-1) ** i) for i in range(20)]      # a stutter into the next part
    return p


# ---- drums
HITS = []
def kicks():
    p = P("kicks")
    def K(b, a, name, v, g): p.put(sec(b, a), kit.hit(name, v), g); HITS.append((sec(b, a), min(1., g)))
    for b in HOOKS: K(b, 0, "kick2", 0, .8); K(b, 10, "kick2", 1, .7)
    for b in BREAKS:
        K(b, 0, "kick", 0, .95); K(b, 10, "kick", 1, .8); b % 2 and K(b, 7, "kick", 2, .6)
        if b in HV and b % 4 == 3: K(b, 13, "kick", 3, .7)
    return p
def chops():
    """The breaks. Through a wall in the verses, in the room for the hooks, wide open in the breaks."""
    p = P("chops"); Y, W, X, Z = breaks(seed=12, kit=0, wild=.25, hold=.6, bars=4), breaks(seed=8, kit=1, wild=.6, hold=.4, bars=4), breaks(seed=31, kit=0, wild=.8, hold=.4, bars=4, step=1), breaks(seed=71, kit=1, wild=1., hold=.3, bars=4, step=1)
    for r, z, fog, g in ((V1_, Y, 3800, .95), (H1, Y, 9000, 1.25), (range(48, 64), W, 11000, 1.1), (range(64, 80), X, 13000, 1.1), (V2_, W, 3400, .95), (H2, Y, 9500, 1.3), (HV, Z, 15000, 1.2), (H3, W, 12000, 1.35)):
        for b in r:
            for a, d, v in z(b - r[0]): x = hp(kit.chop(v["chop"], v["index"], round(d * U, 5), v["pitch"], v["rev"]), 130, 2); p.put(sec(b, a), lp(x, fog, 1), v["v"] * g, v.get("pan", 0))
    return p
def tops():
    p = P("tops"); R = rng("txting", "tops"); h = lambda b, a, name, g, pan=0., v=None: p.put(sec(b, a), kit.hit(name, int(R.integers(4)) if v is None else v), g * R.uniform(.93, 1.05), pan)
    for b in HOOKS: [h(b, a, "snare2", .35) for a in (4, 12)]
    for b in BREAKS: [h(b, a, "snare", .55, 0, 1) for a in (4, 12)]; [h(b, a, "hat", .13, .3) for a in range(2, 16, 4)]; b in [*range(64, 80), *HV] and [h(b, a, "ride", .12, .35) for a in range(0, 16, 4)]
    for b in H3: [h(b, a, "ride", .1, .35) for a in range(0, 16, 4)]
    for b in (47, 79, 111, 143): [h(b, 8 + i, "snare2", .12 + .035 * i, .3 * (-1) ** i) for i in range(8)]
    for b in (16, 32, 48, 64, 80, 96, 128, 144, 160): h(b, 0, "crash", .4 if b in (48, 128, 144) else .28, .2)
    return p


# ---- low end
RIFF = [((0, 6, 0), (10, 4, 0), (16, 3, 0), (19, 3, 7), (22, 6, 0), (28, 3.6, 12)), ((0, 9, 0), (12, 3.6, 12), (16, 6, 0), (22, 3, 7), (26, 5.6, 0))]
RIFF2 = [((0, 3, 0), (3, 3, 0), (6, 4, 12), (10, 6, 0), (18, 3, 7), (22, 6, 0), (28, 1.8, 12), (30, 1.8, 7)), ((0, 5.8, 0), (6, 3.8, 0), (10, 5.8, 12), (16, 3, 0), (19, 3, 0), (22, 3, 7), (26, 5.8, 0))]
def bass():
    p = P("bass")
    def low(b, a, d, inst, g=1., up=0, dive=0): m = ROOT[ch(b)] + up; x = note(inst, m, round(d * U, 5), .9, 0, int(a) % 5); p.put(sec(b, a), bend(x, dive, 60) if dive else x, g); p.log.append((b * 4 + a / 4, m, d / 4 * .6, inst))
    for b in DRUMS[::2]:
        hook = b in HOOKS
        if b in BREAKS:
            r = (RIFF2 if b in HV else RIFF)[b // 2 % 2]; low(b, 0, 30, "sub", .75)
            for a, d, up in r: low(b, a, d, "fuzz_bass", .75, up); low(b, a, d, "reese", .55, up, -5 if up == 12 else 0); b in [*range(64, 80), *HV] and low(b, a, d, "mandible" if up else "shear", .4 if b < 128 else .6, up)
            continue
        low(b, 0, 13, "upright_bass", 1.); low(b, 20, 8, "upright_bass", .8, 7 if b % 4 else 0); low(b, 0, 26, "sub", .8)
        for a, d, up in ((0, 13, 0), (20, 8, 7 if b % 4 else 0)): low(b, a, d, "fuzz_bass", .55 if hook else .3, up)
        if hook: low(b, 0, 18, "reese", .4 if b < 144 else .55)
    for b in (8, 12): low(b, 0, 56, "sub", .4)
    for b in range(112, 128, 4): low(b, 0, 60, "sub", .5)
    low(160, 0, 48, "sub", .6); return p


# ---- fog
def keys():
    p = P("keys", loose=3.)
    def bell(b, inst, steps, g, up=12): T = sorted(TONES[ch(b)]); [p.put(sec(b, a), note(inst, T[(i * 2 + b) % 3] + up, .9, .75, 0, i % 5), g, .45 * (-1) ** i) for i, a in enumerate(steps)]
    for b in range(4, 164, 2):
        T = TONES[ch(b)]; g = .75 if b in BREAKS else 1.
        p.chord("felt", b * 4, T, 7.2, .65, 1.2 * g, 45)
        if b >= 8: p.chord("felt", b * 4 + 5, T[1:], 2.6, .4, .7 * g, 30); bell(b, "music_box", (13, 22, 28) if b % 4 else (10, 20), .4)
        if b in B1: [p.put(sec(b, a), note("felt", sorted(T)[i % 3] + 12, .7, .5, 0, i % 5), .5, .3 * (-1) ** i) for i, a in enumerate((3, 6, 9, 14, 19, 25))]
    t = np.arange(len(p.a)); q = np.clip(t + S * (.0011 * np.sin(2 * np.pi * .47 * t / S) + .0004 * np.sin(2 * np.pi * 2.9 * t / S)), 0, len(t) - 2); k = q.astype(int); w = (q - k)[:, None]      # a tape that does not run straight
    p.a = lp(p.a[k] * (1 - w) + p.a[k + 1] * w, 4200, 1).astype("f4"); return p
TUNE = dict(G=((0, 71, 11), (12, 74, 7), (20, 71, 11)), D=((0, 69, 11), (12, 66, 7), (20, 64, 11)), B=((0, 66, 11), (12, 71, 7), (20, 69, 11)), E=((0, 71, 11), (12, 67, 7), (20, 64, 11)), A=((0, 64, 11), (12, 69, 7), (20, 73, 11)))
def lead():
    p = P("lead"); at = lambda b, up=0: [(b * 4 + a / 4, m + up, d / 4) for a, m, d in TUNE[ch(b)]]
    for b in range(64, 80, 2): p.tune("lead_far", at(b), .85, 1., .1, 0, slide=.5)
    for b in range(128, 144, 2): p.tune("lead_far", at(b), .9, .9, .1, 0, slide=.5); p.tune("glass_rim", at(b, 12), .8, .5, -.2, 0, slide=.5)
    for b in range(120, 128, 2): p.tune("glass_rim", at(b), .7, .8, .1, 0, slide=.5)
    for b in range(152, 160, 2): p.tune("glass_rim", at(b, 12), .6, .35, -.3, 0, slide=.5)
    return p
def walls():
    p = P("walls")
    for b in range(0, 164, 2): T = TONES[ch(b)]; p.chord("wide_pad", b * 4, T, 7.9, .6, 1., 0); p.chord("halo", b * 4, [m + 12 for m in T[1:]], 7.9, .5, .4, 0, wide=.9)
    for b in [*Q[::2], *H3[::2]]: p.chord("choir", b * 4, TONES[ch(b)], 7.8, .6, .6, 0, wide=.8)
    for b in [*range(64, 80, 2), *HV[::2]]: p.chord("strings", b * 4, TONES[ch(b)], 7.8, .7, .6, 0, wide=.8)
    p.a = lp(p.a, 3000, 1).astype("f4"); return p
def dots():
    """Someone is typing."""
    p = P("dots"); three = lambda b, a=12., g=.7: [p.put(sec(b, a + i * 4 / 3), note("glass", (78, 78, 81)[i], .5, .7, 0, i), g, (-.5, 0, .5)[i]) for i in range(3)]
    for b in [*range(2, 16, 4), *range(16, 112, 4), *range(112, 128, 2), *range(130, 160, 4), 160, 161, 162]: three(b, g=.45 if b in BREAKS else .7)
    for a, m, g in ((0, 66, .9), (2, 71, 1.), (4, 69, .9), (7, 74, 1.1)): p.put(sec(164, 8 + a), note("glass", m, 1.4, .8, 0, 0), g); p.put(sec(164, 8 + a), note("kalimba", m, 1.2, .7, 0, 0), g * .6)      # the message arrives
    return p
def air():
    p = P("air"); R = rng("txting", "air"); t = tm(sec(164)); w = noise(R, len(t), 2); sway = 700 + 450 * np.sin(2 * np.pi * t / 7.3) + 250 * np.sin(2 * np.pi * t / 3.1); up = np.interp(t / (16 * U), [0, 6, 16, 111, 116, 126, 130, 158, 162, 164], [.5, 1.3, 1, 1, 1.6, 1.6, 1, 1, 1.3, 0]); p.put(0, move(w, sway, 1.2, 1) * (up * (.6 + .4 * np.sin(2 * np.pi * t / 9.7)))[:, None], .5)
    for b in (30, 46, 78, 126, 142): t = tm(sec(2)); u = t / t[-1]; p.put(sec(b), move(noise(R, len(t), 2), 500 + 6000 * u ** 2, 1.5, 1) * (u ** 2 * np.minimum(1, (1 - u) / .02))[:, None], .7)
    return p


CUTS = [(31, 12, 4), (79, 12, 4), (95, 12, 4), (111, 8, 8), (143, 12, 4), (159, 8, 8)]      # the tape stops
def cut(p):
    if p.name in ("girl", "ads", "air", "keys", "dots", "walls"): return
    for b, st, n in CUTS: i, j = round(sec(b, st) * S), round(sec(b, st + n) * S); x = p.a[i:j]; L = len(x); g = np.cumsum(np.linspace(1, 0, L) ** .8).clip(0, L - 1.01); k = g.astype(int); w = (g - k)[:, None]; x[:] = (x[k] * (1 - w) + x[k + 1] * w) * ease(np.arange(L)[::-1] / (.12 * L))[:, None]
#              level rank send duck low give body
SET = dict(girl=(5.1, 1, .07, 0, 190), ads=(-6.5, 1, .45, 0, 300), bits=(1.5, 2, .25, .1, 220, 5.), kicks=(-1.5, 2, .03, 0, 27, 4.), bass=(5.5, 3, .02, .4, 26, 5., -3.), tops=(-4., 3, .18, .1, 280, 5.), chops=(3., 2, .12, .1, 130, 12.), keys=(2., 2, .4, .1, 180, 10.), lead=(3., 3, .4, .2, 250, 7.), dots=(-3.5, 2, .6, 0, 500, 3.), walls=(1.5, 3, .4, .35, 160, 5.), air=(-3., 4, .3, .2, 150, 3.))
def one(job):
    name, *part = job; p = globals()[name](*part); cut(p)
    if name == "bass": p.a = peq(p.a, 125, .8, 4.).astype("f4")
    k = dict(girl=.3, ads=.2, bits=.3, tops=.4, chops=.4).get(name)
    if k: q = hp(p.a, 5000, 2); p.a = (p.a - q + k * np.tanh(q / k)).astype("f4")
    return name, p.a, p.log, HITS
if __name__ == "__main__":
    note("reese", 31, .5); got = {}; N = 4
    with ProcessPoolExecutor(3) as pool:
        for n, a, l, k in pool.map(one, [*[("girl", i, N) for i in range(N)], *[(n,) for n in SET if n != "girl"]]): got[n] = (got[n][0] + a, got[n][1] + l, k) if n in got else (a, l, k)
    class Q_: pass
    ps = []
    for n in ("girl", "bass", "keys", "lead", "walls"): q = Q_(); q.name, q.log = n, got[n][1]; ps.append(q)
    c = clashes(ps, .3); print("clashes:", len(c), c[:14]); inside = lambda s: any(sec(b, a) < s < sec(b, a + n) for b, a, n in CUTS); hits = [k for k in got["kicks"][2] if not inside(k[0])]
    mix({n: Track(got.pop(n)[0], *s) for n, s in SET.items()}, OUT / "TXTING", hits, -9.5, dict(seconds=3.4, size=1.1, bass=1., air=.6, lo=250, hi=8500), glue=.08, seconds=sec(BARS), title="TXTING", tail=4., sections=[(n, sec(a), sec(z)) for n, a, z in FORM])
