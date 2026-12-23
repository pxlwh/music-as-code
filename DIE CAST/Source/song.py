"""DIE CAST. 155 BPM, F phrygian. The kick is the bassline: a sine torn up in three stages and tuned to every root."""
import sys; from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "engine")); sys.dont_write_bytecode = True
from concurrent.futures import ProcessPoolExecutor
from functools import lru_cache
import numpy as np
from scipy import signal as ss
import kit
from bank import note
from instruments import n_, over
from mix import Track, mix
from pattern import breaks, rng
from play import Part, bend, clashes
from voices import S, bank as ring, synth, bp, clip, ease, hp, hz, lp, move, noise, peq, phase, sin, tm
BPM, BARS = 155, 52; T = 60 / BPM; OUT = Path(__file__).resolve().parent / "build"
FORM = [("machine", 0, 8), ("drop", 8, 24), ("press", 24, 32), ("drop 2", 32, 48), ("shutdown", 48, 53)]
P = lambda name, **k: Part(BPM, BARS * 4 + 4, name, **{**dict(loose=0.), **k})
at = lambda bar, ev, up=0: [(bar * 4 + a / 4, m + up, d / 4) for a, m, d in ev]
# ---- score
LINE1 = [(29, 29, 29, 29), (29, 29, 30, 29), (29, 29, 29, 29), (32, 32, 30, 30)]        # one root per beat
ROOT2 = [29, 29, 32, 32, 34, 34, 30, 30]
CHORD = [(53, 60, 65, 68), (53, 60, 65, 68), (56, 60, 63, 68), (56, 60, 63, 68), (53, 58, 61, 65), (53, 58, 61, 65), (54, 58, 61, 66), (53, 58, 61, 65)]
RIFF = [[(2, 65, 1), (3, 65, 1), (6, 66, 2), (10, 65, 2), (14, 68, 2)], [(2, 65, 1), (3, 65, 1), (6, 63, 2), (10, 65, 4)], [(2, 65, 1), (3, 65, 1), (6, 66, 2), (10, 68, 2), (14, 72, 2)], [(2, 77, 5), (10, 66, 2), (14, 65, 1)]]
TUNE = [[(0, 72, 3), (3, 77, 3), (6, 75, 2), (8, 77, 4), (12, 72, 4)], [(0, 68, 3), (3, 72, 3), (6, 70, 2), (8, 68, 8)], [(0, 72, 3), (3, 75, 3), (6, 73, 2), (8, 75, 4), (12, 72, 4)], [(0, 68, 3), (3, 70, 3), (6, 72, 2), (8, 75, 8)],
        [(0, 77, 3), (3, 80, 3), (6, 78, 2), (8, 77, 4), (12, 73, 4)], [(0, 70, 3), (3, 73, 3), (6, 77, 2), (8, 73, 8)], [(0, 78, 3), (3, 77, 3), (6, 73, 2), (8, 78, 4), (12, 80, 4)], [(0, 77, 3), (3, 73, 3), (6, 70, 2), (8, 72, 4)]]


# ---- sounds
@lru_cache(None)
def kick(m, d, kind=0):
    """kind 0 straight, 1 a tail that opens like a jaw, 2 long and falling, 3 short for rolls."""
    t = tm(d + .02); n = len(t); f0 = float(hz(m)); R = rng("kick", kind); sag = 1 - (.35 * ease(t / d) if kind == 2 else 0)
    p = phase(f0 * sag + 210 * np.exp(-t / .017) + 1500 * np.exp(-t / .0016)); s = sin(p); jaw = [.35, 0, .3, .5][kind] + (ease((t - .06) / .16) if kind == 1 else 0)
    def crush(x):                                                    # drive, take the bottom out, push two bands, drive again (filters run at four times the rate)
        for lo, mid, top, k in ((70, 380, 1400, 40), (110, 640, 2300, 22), (140, 520, 3100, 9)): x = np.tanh(k * x + .2) - np.tanh(.2); x = peq(peq(x - .8 * lp(x, lo / 4, 1), mid / 4, .8, 8), top / 4, 1., 9); x = x / (abs(x).max() + 1e-9)
        return np.tanh(2.5 * x)
    body = hp(over(s * (1 + .5 * np.exp(-t / .03)), crush), 125, 3); body = .7 * body + .9 * move(body, 450 + 1700 * jaw * np.ones(n), 2.4, 1); body = np.tanh(1.6 * body); body = lp(np.tanh(body + 2.2 * hp(body, 1700, 1)), 9500)
    gap = 1 - .55 * np.exp(-((t - .075) / .018) ** 2)                 # a breath between the punch and the tail
    click = bp(noise(R, n), 1800, 9000) * np.exp(-t / .0035) * .5; low = lp(np.tanh(1.8 * s), 120, 3)
    body *= 1.0 * low.std() / body.std(); fade = .5 + .5 * np.exp(-np.maximum(t - .09, 0) / .16) if kind != 2 else np.exp(-t / 1.2)
    y = np.stack([body, np.interp(np.arange(n) - 11, np.arange(n), body)], 1) * (gap * fade)[:, None] + (.85 * low * fade ** .6 * (1 - .25 * np.exp(-((t - .075) / .02) ** 2)) + click)[:, None]
    y = np.tanh(1.1 * y); lowmono = lp(y.mean(1), 150, 2); return ((y - lp(y, 150, 2)) + lowmono[:, None]) * (ease(t / .0006) * ease((t[-1] - t) / .025))[:, None]


@lru_cache(None)
def screech(m, d, fall=0., bite=1.):
    """A saw talking through two sharp filters into a wall of drive."""
    t = tm(d + .06); n = len(t); u = clip(t / d); f = hz(m + 7 * np.exp(-t / .013) - fall * ease((t - .35 * d) / (.65 * d)) ** 1.5 + .18 * sin(7 * t) * ease((t - .15) / .1)); p = phase(f); k = np.arange(4 * n) / 4; q = np.interp(k, np.arange(n), p)
    z = np.tanh(4 * np.sin(2 * np.pi * (q + .34 * np.sin(2 * np.pi * 2 * q) + .16 * np.sin(2 * np.pi * 3 * q)))); x = ss.resample_poly(z, 1, 4)[:n]; w = 480 + 760 * np.sin(np.pi * u ** .6) * bite
    y = move(x, w, 5, 1) + .8 * move(x, 2.3 * w, 6, 1) + .15 * x; y = over(y, lambda v: np.tanh(2.6 * v)); y = lp(hp(y, 150), 4200); i = np.arange(n)
    return np.stack([y + .5 * np.interp(i - 380, i, y, left=0), y + .5 * np.interp(i - 610, i, y, left=0)], 1) * (ease(t / .003) * ease((t[-1] - t) / .05))[:, None]


@lru_cache(None)
def anvil(v, long=1.):
    """Struck plate: crowded, inharmonic, dirty."""
    R = rng("anvil", v); t = tm(1.6 * long); f = (310, 415, 268, 520)[v] * np.sort(np.r_[1, R.uniform(1.3, 14, 22)]); a = 1 / (1 + np.arange(23)) ** .45; s = R.uniform(-.8, .8, 23); x = np.zeros(len(t), "f4"); x[:900] = R.standard_normal(900) * np.exp(-np.arange(900) / 160)
    y = n_(ring(x, f, long * R.uniform(.12, .8, 23), a * np.sqrt(1 - s), a * np.sqrt(1 + s))); return hp(over(y, lambda q: np.tanh(3.2 * q)), 240) * (ease(t / .0006) * ease((t[-1] - t) / .2))[:, None]


@lru_cache(None)
def press(v=0):
    """A pneumatic press: hiss in, slam, air out."""
    R = rng("press", v); t = tm(1.5); z = noise(R, len(t), 2); slam = np.tanh(3 * sin(phase(48 + 170 * np.exp(-t / .03))) * np.exp(-t / .3)); out = bp(z, 1800, 9000) * (.5 * ease((t - .16) / .05) * np.exp(-np.maximum(t - .2, 0) / .24))[:, None]
    return slam[:, None] * .8 + out + .7 * bp(z, 200, 1600) * np.exp(-t / .045)[:, None] + .35 * np.pad(anvil(2), ((0, max(0, len(t) - len(anvil(2)))), (0, 0)))[:len(t)]


@lru_cache(None)
def shove(m, d, v=0):
    """Reverse bass: a thick saw that swells into the next kick instead of away from the last one."""
    t = tm(d + .012); n = len(t); f0 = float(hz(m)); u = clip(t / d); p = phase(np.full(n, f0)); c = np.array([[0.], [6], [-7]]) * np.ones((1, n // 64 + 2))
    x = synth(np.full(n, f0), c, [0, .5, -.5], [.8, .4, .4], [0, .3, .6], 260 + (1100 + 500 * v) * u ** 1.3, 1.4, 1.2, [0, 1, 0], .42).astype(float); x = over(n_(x), lambda q: np.tanh(3.5 * q)); m_ = x.mean(1)
    y = lp(hp(m_, 70, 2), 420, 2)[:, None] * 1.1 + .55 * hp(x, 420, 2) + .75 * sin(p)[:, None]; return np.tanh(1.2 * y) * ((.25 + .75 * u ** .8) * ease(t / .006) * ease((t[-1] - t) / .012))[:, None]


# ---- parts
KEYS = []
def kicks():
    p = P("kicks")
    def hit(b, a, m, d, kind=0, g=1.): x = kick(m, round(d * T / 4, 4), kind); p.put(p.sec(b * 4 + a / 4), x, g); KEYS.append((p.sec(b * 4 + a / 4), g)); p.log.append((b * 4 + a / 4, m, d / 4, "kick"))
    for b in range(4, 8):
        for a in (0, 4, 8, 12) if b < 7 else (0,): hit(b, a, 29, 3.4, 3, .8)
    for b in range(8, 24):
        i = b % 4; fill = b in (15, 23)
        if fill: [hit(b, a, m, d, k) for a, m, d, k in ((0, 29, 3.4, 0), (4, 29, 3.4, 1), (8, 32, 1.8, 3), (10, 32, 1.8, 3), (12, 30, .95, 3), (13, 30, .95, 3))]; continue
        for j, m in enumerate(LINE1[i]): hit(b, 4 * j, m, 2.2, 1 if b >= 16 and j % 2 else 0)
    for b in range(24, 30): hit(b, 0, [29, 29, 29, 29, 32, 32][b - 24], 7.5 if b % 2 == 0 else 15, 2, .75)
    for b in range(32, 48):
        r = ROOT2[b % 8]
        if b in (39, 47): S_ = [(0, 3.4, 0), (4, 3.4, 1), (8, 1.8, 3), (10, 1.8, 3), (12, .95, 3), (13, .95, 3), (14, .95, 3)] if b == 39 else [(0, 3.4, 0), (4, 1.3, 3), (5.333, 1.3, 3), (6.667, 1.3, 3), (8, 1.3, 3), (9.333, 1.3, 3), (10.667, 1.3, 3)]
        elif b < 40: S_ = [(0, 2.2, 0), (4, 2.2, 1), (8, 2.2, 0), (12, 2.2, 1)]
        else: S_ = [(0, 2.8, 0), (3, 2.8, 1), (6, 1.8, 3), (8, 2.8, 0), (11, 2.8, 1), (14, 1.8, 3)] if b % 2 else [(0, 3.6, 0), (4, 3.6, 1), (8, 3.6, 0), (12, 1.8, 3), (14, 1.8, 3)]
        for a, d, k in S_: hit(b, a, r, d, k)
    hit(48, 0, 29, 30, 2, 1.); return p


def bass():
    p = P("bass")
    for b in [*range(8, 24), *range(32, 47)]:
        if b in (15, 23, 39): beats = (0, 1)
        elif b >= 40: beats = (0, 1, 2) if b % 2 == 0 else ()
        else: beats = range(4)
        for j in beats:
            r = LINE1[b % 4][j] if b < 24 else ROOT2[b % 8]; two = j == 3 and b % 2
            for a, d in (((2, .95), (3, .95)) if two else ((2, 1.95),)): p.put(p.sec(b * 4 + j + a / 4), shove(r if a == 2 or not two else r + 12, round(d * T / 4, 4), int(b >= 16)), 1.); p.log.append((b * 4 + j + a / 4, r, d / 4, "bass"))
    return p


def screeches():
    p = P("screeches")
    for b in range(8, 24):
        for a, m, d in RIFF[b % 4]:
            if b == 23 and a > 6: continue
            p.put(p.sec(b * 4 + a / 4), screech(m - 12, round(d * T / 4 * .92, 4), 7. if d >= 4 else 0., .7 if d < 2 else 1.15), .8 if d < 2 else 1., (-.25, .25)[a % 4 == 2] if d < 4 else 0); p.log.append((b * 4 + a / 4, m - 12, d / 4, "s"))
    for b in (39, 47): p.put(p.sec(b * 4 + 3), screech(65, round(T * .95, 4), 12., 1.3), 1.)
    p.put(p.sec(30 * 4), screech(53, round(8 * T * .98, 4), -24., 1.4), .7); return p


def tune():
    p = P("tune", loose=2.)
    for b in range(32, 48):
        ev = TUNE[b % 8]
        p.tune("lead_sun", at(b, ev, -12), .95, 1, 0, 0, slide=.5)
        if b >= 40: p.tune("fuzz_guitar", at(b, ev, -12), .95, .75, 0, 0, slide=.4)
        for a, m, d in ev: p.put(p.sec(b * 4 + a / 4), screech(m - 12, round(d * T / 4 * .95, 4), 0., .55), .28)
    return p


def ghost():
    """The tune, far off in the press hall."""
    p = P("ghost", loose=6., lean=10)
    p.tune("bow", [(96 + a * 2 / 4 + 8 * i, m - 12, d * 2 / 4) for i, bar in enumerate(TUNE[:3]) for a, m, d in bar], .8); return p


def walls():
    p = P("walls")
    for b in range(24, 30): p.chord("fuzz_guitar", b * 4, (41, 41, 44)[(b - 24) // 2:][:1], 3.9, .9, 1.3, 0, var=2, wide=0)
    for b in range(24, 32): p.chord("choir", b * 4, CHORD[[0, 0, 0, 0, 2, 2, 6, 6][b - 24]], 3.95, .8, .8, 0)
    for b in range(32, 48): p.chord("saw_chord", b * 4, [m for m in CHORD[b % 8] if all(abs(m - n + 12) != 1 for _, n, _ in TUNE[b % 8])], 3.8 if b % 8 != 7 else 1.9, .75, 1, 0)
    return p


def metal():
    p = P("metal"); R = rng("metal", 3); h = lambda b, a, x, g, pan=0.: p.put(p.sec(b * 4 + a / 4), x, g * R.uniform(.93, 1.05), pan)
    LOOP = [(0, 0), (3, 1), (6, 0), (7, 3), (10, 2), (14, 1)]
    for b in range(0, 48):
        if b in (7, 31): continue
        if 24 <= b < 32:
            if b < 30: h(b, 8, press(b % 2), 1.1); h(b, 14, anvil(3), .3, .6)
            continue
        soft = b < 8
        for a, v in LOOP:
            if b < 2 and a in (3, 7): continue
            h(b, a, anvil(v, .35 if a % 4 else .7), (.5 if soft else .34) * (1 if a in (0, 6) else .7), (-.5, .45, .15, -.7)[v])
        if b % 2 == 1: h(b, 8 if soft else 4, press(b % 3), .7 if soft else .4)
    for b in (8, 24, 32, 40, 48): h(b, 0, anvil(2, 2.2), .9)
    return p


def tops():
    p = P("tops", loose=1.); h = lambda b, a, name, v, g, pan=0.: p.put(p.when(b * 4 + a / 4), kit.hit(name, v), g, pan)
    for b in range(4, 48):
        if 24 <= b < 30 or b in (7, 31): continue
        if 30 <= b < 31:
            for a in range(16): h(b, a, "snare2", a % 4, .15 + .5 * (a / 16) ** 1.5)
            continue
        if b < 8: [h(b, a, "hat", a % 3, .3, .2) for a in (2, 6, 10, 14)]; continue
        for a in (4, 12): h(b, a, "clap", b % 4, .55)
        for a in (2, 6, 10, 14): h(b, a, "open", (a + b) % 4, .42, -.15)
        for a in range(1, 16, 2): h(b, a, "hat", a % 4, .16, .35)
    for b in (8, 16, 32, 40): h(b, 0, "crash", 0, .55, .15)
    return p


def chops():
    p = P("chops")
    for lo, hi, cuts in ((20, 23, breaks(seed=11, kit=0, wild=.7, hold=.3, bars=4)), (40, 47, breaks(seed=4, kit=1, wild=.95, hold=.3, bars=4, step=1))):
        for b in range(lo, hi):
            for a, d, v in cuts(b): p.put(p.sec(b * 4 + a / 4), kit.chop(v["chop"], v["index"], d * T / 4, v["pitch"], v["rev"]), v["v"], v.get("pan", 0))
    p.a = hp(over(p.a / max(1e-9, abs(p.a).max()), lambda x: np.tanh(3.5 * x), 2), 230, 3).astype("f4"); return p


def shout():
    p = P("shout")
    for b, a in ((7, 8), (7, 12), (15, 14), (31, 8), (31, 12), (39, 14)):
        x = sum(note("chop", m, .3, 1., 2, i) for i, m in enumerate((53, 53.12, 65))); p.put(p.sec(b * 4 + a / 4), over(x, lambda q: np.tanh(3 * q)), 1.)
    return p


def air():
    p = P("air"); R = rng("air"); n = len(p.a); t = np.arange(n) / S; bar = t / T / 4
    hum = np.tanh(2.5 * (sin(43.65 * t) + .7 * sin(87.6 * t) + .5 * sin(130.2 * t + .3 * sin(.4 * t)))) * (.75 + .25 * sin(6.46 * t)); g = np.interp(bar, [0, .3, 7, 7.02, 24, 24.1, 30, 31, 31.02, 48, 48.5, 51.5, 52.3], [0, .8, 1, 0, 0, .5, .6, .8, 0, 0, .8, .5, 0])
    p.a = ((lp(hp(hum, 60), 900)[:, None] + bp(noise(R, n, 2), 300, 2600) * .25) * g[:, None]).astype("f4")
    for b, L in ((5, 2), (29, 2)): t = tm(L * 4 * T * .98); u = t / t[-1]; p.put(b * 4 * T, move(noise(R, len(t), 2), 400 + 7000 * u ** 2, 1.5, 1) * (u ** 2 * np.minimum(1, (1 - u) / .01))[:, None], 1.6)
    for b in (8, 24, 32, 48): t = tm(3.); p.put(b * 4 * T, np.tanh(2 * sin(phase(34 + 110 * np.exp(-t / .07))) * np.exp(-t / .7)) * ease(t / .003), .8 if b == 24 else .35)
    return p


#              level rank send duck low cut
SET = dict(kicks=(0, 1, .02, 0, 27, 5., 3.5), bass=(-3.5, 1, .02, .5, 30, 5., 2.), tune=(0, 1, .2, .4, 130), screeches=(-.5, 2, .16, .3, 150), shout=(-1, 2, .3, 0, 150), walls=(-3.5, 3, .2, .8, 260), ghost=(-5, 2, .5, .3, 150), metal=(-1.5, 3, .2, .25, 200), tops=(-2.5, 3, .06, .1, 300), chops=(-1.5, 3, .08, .35, 230), air=(-9, 4, .15, .5, 28))
def one(name): p = globals()[name](); return name, p.a, p.log, KEYS


if __name__ == "__main__":
    with ProcessPoolExecutor(4) as pool: got = {n: (a, l, k) for n, a, l, k in pool.map(one, SET)}
    class N: pass
    ps = []
    for n in SET: q = N(); q.name, q.log = n, got[n][1]; ps.append(q)
    print("clashes:", clashes(ps, .3) or "none")
    mix({n: Track(got[n][0], *s) for n, s in SET.items()}, OUT / "DIE CAST", got["kicks"][2], -7.5, dict(seconds=1.6, size=.9, bass=.7, air=.7, lo=280, hi=8000), glue=.05, seconds=BARS * 4 * T, title="DIE CAST", tail=3., sections=[(n, a * 4 * T, min(z, 52) * 4 * T) for n, a, z in FORM])
