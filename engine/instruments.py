"""The bank's synthetic instruments. name(midi, seconds, vel, var, R) -> stereo, the shape voices.py uses. Measured ones are in real.py."""
import numpy as np
from scipy import signal as ss
from voices import (S, HOP, hz, tm, sin, ease, clip, phase, lp, hp, bp, peq, move, pan, width, wander, up, env, synth, harm, bank, noise, _under, _glide)
import bright
from sing import sing

n_ = lambda x: x / (abs(x).max() + 1e-9)


def over(x, fn, k=4):
    """Run a distortion at k times the rate, so what it adds above hearing is thrown away instead of folding back down."""
    return ss.resample_poly(fn(ss.resample_poly(x, k, 1, axis=0)), 1, k, axis=0)[:len(x)]


def off(t, d, rel, tail=.05):
    """Damp from d on, and reach exactly zero at the end."""
    return (ease(t / .0005) * np.exp(-np.maximum(t - d, 0) / rel) * ease((t[-1] - t) / tail))[:, None]


def wire(f, R, pos, ring, damp, top, B=2e-5, cents=(0,), sides=(0,), pickup=None):
    """The modes of plucked strings: where it is plucked, how long it rings, how fast the highs die, how bright the touch is."""
    F, T, L, Q = [], [], [], []
    for c, s in zip(cents, sides):
        h = np.arange(1, 1 + max(3, min(70, int(16000 / f)))); fr = f * 2 ** (c / 1200) * h * np.sqrt((1 + B * h * h) / (1 + B))
        a = abs(np.sin(np.pi * h * pos)) / h ** .7 / (1 + (fr / top) ** 2) * R.uniform(.88, 1.12, len(h))
        if pickup: a = a * (.15 + abs(np.sin(np.pi * h * pickup)))
        F.append(fr); T.append(ring / (1 + damp * (h - 1) ** 1.25) * R.uniform(.92, 1.08, len(h))); L.append(a * np.sqrt(1 - s)); Q.append(a * np.sqrt(1 + s))
    return tuple(np.concatenate(z) for z in (F, T, L, Q))


def tap(n, R, ms=.6, grit=.05, decay=.004, f=0):
    """What the finger, pick or mallet pushes in. It must let go within two thirds of a wave of f, or it mutes the note it is playing."""
    if f: ms = min(ms, 660 / f)
    x = np.zeros(n, "f4"); w = max(8, int(ms * S / 1000)); x[:w] = np.hanning(w) / w * 12; k = min(n, 3600)
    x[:k] += grit * R.standard_normal(k) * np.exp(-np.arange(k) / S / decay); return x


# ---- plucked

def clean(m, d, v, var, R):
    f = float(hz(m)); t = tm(d + .5); n = len(t); hit = .4 + .6 * v
    if var == 1: d = min(d, .12)                                     # palm on the bridge
    y = n_(bank(tap(n, R, [.5, .9, .35][var], .03, f=f), *wire(f, R, .16, [4.5, .5, 4.5][var] * (196 / f) ** .4, .07, [4200, 1500, 6500][var] * hit + f, 3e-5, pickup=.23))).mean(1)
    y = over(y, lambda x: np.tanh(1.5 * (x + .12)) - np.tanh(.18)); y = peq(peq(lp(y, 6500), 2400, .9, 3), 400, .8, -2)
    i = np.arange(n); wob = lambda a: np.interp(i - S * (.011 + .0024 * sin(.55 * t + a)), i, y, left=0)
    return hp(np.stack([y + .55 * wob(0), y + .55 * wob(.5)], 1), 70) * off(t, d, .07)


def fuzz_guitar(m, d, v, var, R):
    """no_carrier's guitar: two takes, left and right, each through its own amp. var 1 palm muted, 2 root, fifth and octave through one amp."""
    t = tm(d + .3); n = len(t); out = np.zeros((n, 2)); f0 = float(hz(m))
    for c in (0, 1):
        x = 0
        for q in ((0, 7, 12) if var == 2 else (0,)):
            f = f0 * 2 ** ((q + (.04, -.04)[c]) / 12)
            x = x + n_(bank(tap(n, R, .4, .05), *wire(f, R, (.14, .156)[c], [6, .35, 6][var] * (110 / f) ** .3, .05, 5200, 2.3e-5, pickup=(.225, .242)[c]))).mean(1)
        x = bp(n_(x), 94, 8000) * (1 + (0 if var == 1 else 1.8) * ease(t / 1.2)); x = peq(x, 1170 + 470 * c, .8, 5)
        x = over(x, lambda y: np.tanh(2.2 * np.tanh(5.5 * (.4 + .6 * v) * y + .12))); x = lp(hp(x, 110), 4700 + 300 * c, 4)
        out[:, c] = peq(peq(x, 330, .9, -3), 2100 + 400 * c, 1, 3)
    m_ = out.mean(1); return (.3 * m_[:, None] + .85 * out) * off(t, d, [.05, .03, .05][var])


# ---- wood, metal, glass

def _bar(m, d, v, R, ratios, levels, rings, ms, grit, tail, spread=.2):
    f = float(hz(m)); t = tm(d + tail); n = len(t); r = np.array(ratios) * R.uniform(.998, 1.002, len(ratios)); r[0] = ratios[0]; a = np.array(levels) / (1 + (r * f / (2200 + 5500 * v)) ** 2)
    s = R.uniform(-spread, spread, len(r)); s[0] = 0
    return f, t, n_(bank(tap(n, R, ms, grit, f=f), r * f, np.array(rings), a * np.sqrt(1 - s), a * np.sqrt(1 + s)))


def kalimba(m, d, v, var, R):
    f, t, y = _bar(m, max(d, .3), v, R, (1, 2.0, 5.42, 11.3), (1, .12, [.22, .07, .4][var], .08), (1.4 * np.clip((330 / float(hz(m))) ** .5, .5, 1.6), .5, .1, .04), [1., 1.8, .5][var], .03, .9)
    wood = n_(bank(tap(len(t), R, 1.2, .06), [310, 470, 820], [.05, .04, .03], [1, .6, .5], [.7, 1, .4])); fizz = bp(noise(R, len(t)), 3000, 8000) * clip(sin(f * t)) ** 4 * np.exp(-t / .12)
    return hp(y + .22 * wood + (.03 * v * n_(fizz))[:, None], 90) * off(t, max(d, .3), .35, .3)


def music_box(m, d, v, var, R):
    f, t, y = _bar(m, max(d, .3), v, R, (1, 1.0013, 2.01, 6.24, 9.8), (1, .6, .2, [.25, .1, .4][var], .08), (2.2, 1.7, .7, .2, .07), [.4, .8, .25][var], .02, 1.4, .7)
    click = n_(hp(noise(R, len(t)), 4000) * np.exp(-t / .002))
    return hp(y + .07 * click[:, None], 150) * off(t, max(d, .3), .7, .5)


def glass_rim(m, d, v, var, R):
    """PELAGIC's wet finger on a glass, now held as long as the note."""
    f = float(hz(m)); t = tm(d + 1.1); n = len(t); a = [.12, .4, .03][var]; out = np.zeros((n, 2), "f4"); tb = np.arange(n // HOP + 2) * HOP / S
    H = np.array([[1], [.16 + .16 * v], [.07]]) * (1 + .25 * wander(R, n, 2.2, 3)) * np.array([[1], [1], [1]]) / (1 + (np.array([[1], [2], [3]]) * f / 6000) ** 2)
    for s, c in ((0, 0), (-.8, -4), (.8, 5)): harm(out, phase(f * 2 ** ((c + 3 * up(wander(R, n, 1.)[0], n)) / 1200)), H * (.7 if s == 0 else .4), [.02, .3, .6], s)
    rub = move(noise(R, n, 2), np.full(n, f), 12, 1) * (.35 + .25 * sin(4.7 * t))[:, None]
    ping = sin(2.76 * f * t) * np.exp(-t / .16) * [.05, 0, .2][var] * (f * 2.76 < 15000)
    return hp(out + .5 * rub + ping[:, None], 120) * env(t, d, a, 1.)[:, None]


def pipe(m, d, v, var, R):
    """The drain pipe from the Culvert sketch. It sags as it is let go. var 1 far under water, 2 struck hard."""
    t = tm(d + .9); o = np.maximum(t - d, 0); f = float(hz(m)); out = np.zeros((len(t), 2)); br = [.8, .3, 1.25][var] * (.4 + .6 * v)
    p = phase(f * 2 ** ((35 * np.exp(-t / .03) - 70 * ease(o / .7) + 7 * ease((t - .25) / .4) * sin(4.3 * t)) / 1200)); mouth = np.exp(-((t - .13) / .16) ** 2)
    for k, a, rt in ((1, 1, 3), (2, .30, .9), (3, .52, 1.3), (4, .10, .5), (5, .26, .7), (7, .15, .45), (9, .07, .3)):
        if k * f > 15000: break
        e = a * np.exp(-t / rt) * (1 + 1.5 * br * mouth * (k > 1)) * (br if k > 2 else 1)
        for c, s in ((0, -1), (1, 1)): out[:, c] += e * sin(k * p + s * (.05 + .11 * t * (k > 1)))
    knock = sum(a * sin(f * r * t) * np.exp(-t / q) * (f * r < 16000) for r, a, q in ((2.76, .5, .03), (5.4, .4, .016), (8.93, .25, .008)))
    return hp((out + .5 * br * knock[:, None]) * (np.exp(-t / 2.6) * np.exp(-o / .2) * ease(t / .004) * ease((t[-1] - t) / .1))[:, None], 60)


def drip(m, d, v, var, R):
    """A drop of water, jumping up into its note. Always short. var 1 big and slow, 2 tiny."""
    ring = [.09, .17, .05][var]; t = tm(ring * 7); f = float(hz(m)); p = phase(f * (1 - .35 * np.exp(-t / (.012 + .12 * ring))))
    x = (sin(p) + .3 * v * sin(2.01 * p) * np.exp(-t / ring * 1.5) + .12 * v * sin(3.9 * p) * np.exp(-t / ring * 3)) * np.exp(-t / ring)
    x += .22 * v * n_(bp(noise(R, len(t)), min(f * 3, 5000), min(f * 9, 12000))) * np.exp(-t / .005)
    return pan(x * ease(t / .0015) * ease((t[-1] - t) / .02), 0)


def steel(m, d, v, var, R):
    """SACCHARINE's struck steel. A hit more than a note: pitch moves its size. var 1 damped, 2 long."""
    k = 2 ** ((m - 60) / 12); L = [1, .45, 2.2][var]; t = tm(.7 * max(1, L)); f = np.array([194, 337, 473, 714, 1441, 2187, 3993, 5293]) * k
    s = R.uniform(-.6, .6, 8); y = n_(bank(tap(len(t), R, .5, .1), f, L * R.uniform(.2, .75, 8), np.sqrt(1 - s) / (1 + .33 * np.arange(8)), np.sqrt(1 + s) / (1 + .33 * np.arange(8))))
    y = y + .35 * n_(bp(noise(R, len(t), 2), 690, 9100) * np.exp(-t / (.05 * L))[:, None])
    return bp(over(y, lambda x: np.tanh((1 + 1.2 * v) * x)), 167, 9000) * (ease(t / .0006) * ease((t[-1] - t) / .1))[:, None]


# ---- held

def drawbar(m, d, v, var, R):
    """Warm organ in a turning speaker. var 1 only the low bars, 2 fast rotor with a knock at the front."""
    t = tm(d + .12); n = len(t); f = float(hz(m)); tb = np.arange(n // HOP + 2) * HOP / S; spin = [.75, .7, 6.4][var]; out = np.zeros((n, 2), "f4")
    r = np.array([.5, 1.5, 1, 2, 3, 4, 5, 6, 8]); a = np.array([[.7, .45, 1, .5, .22, .16, .05, .05, .08], [.8, .2, 1, .25, .05, 0, 0, 0, 0], [.7, .6, 1, .6, .4, .3, .12, .12, .2]][var]) * (r * f < 12000)
    turn = spin * tb + R.random()
    for s in (-.85, .85):
        w = sin(turn + (.0 if s < 0 else .38)); g = a[:, None] * (1 + (.10 + .16 * (r[:, None] > 1.6)) * w)
        for i, q in enumerate(r):
            if a[i]: harm(out, phase(up(f * q * (1 + .0011 * [1, 1, 1.5][var] * np.gradient(w) / (2 * np.pi * spin * HOP / S)), n)), .3 * g[i][None], [.13 * i], s)
    if var == 2: out += pan(.35 * v * sin(3 * f * t) * np.exp(-t / .09) * (3 * f < 12000), 0)
    out = over(out, lambda x: np.tanh((.7 + .8 * v) * x)); click = bp(noise(R, n), 1200, 5000) * np.exp(-t / .003) * .012
    return hp(out + click[:, None], 40) * env(t, d, .006, .07)[:, None]


def chop(m, d, v, var, R):
    """A cut-up singer: one syllable, tight and bright. var 0 "ah", 1 "oh" turning to "ee", 2 "hey", starting on breath."""
    t = tm(d + .06); n = len(t); nb = n // HOP + 2; tb = np.arange(nb) * HOP / S; f0 = float(hz(m)); H = max(4, min(60, int(13000 / f0))); h = np.arange(1, H + 1)[:, None]
    A, O, E = (800, 1250, 2700, 3700), (450, 820, 2600, 3500), (330, 2250, 3000, 3900); x = ease(tb / min(.22, max(.08, d * .7)))
    a, b = [(O, A), (O, E), ((560, 1850, 2700, 3700), E)][var]; F = [np.maximum(p + (q - p) * x, f0 * 1.02 if i == 0 else 0) for i, (p, q) in enumerate(zip(a, b))]
    out = np.zeros((n, 2), "f4"); scoop = [-1.6, -.8, -2.6][var] * np.exp(-tb / .028)
    for s, c, g in ((0, 0, 1.), (-.75, -8, .45), (.75, 9, .45)):
        f = f0 * 2 ** ((scoop + c / 100 + .04 * wander(R, n, 4)[0] + .16 * ease((tb - .3) / .3) * sin(5.6 * tb)) / 12)
        amp = sum(l / (1 + ((h * f - w) / bw) ** 2) for w, l, bw in zip(F, (1, .75, .45, .25), (90, 120, 170, 240))) + .02
        harm(out, phase(up(f, n)), g * amp * h ** -(.75 - .35 * v), R.uniform(0, .1, H), s)
    out = n_(out) + n_(bp(noise(R, n, 2), 1500, 7000) * (np.exp(-t / [.012, .012, .035][var]))[:, None]) * [.05, .05, .22][var]
    return width(peq(hp(out, 130), 3200, .8, 2), 1.2, 250) * env(t, d, [.008, .008, .02][var], .045)[:, None]


def lean(m, d, v, var, R):
    """The EP's growling singer, one note at a time. var 1 breathy and close, 2 falling in from above."""
    a, y, _ = sing([(0., m, d, .55 + .45 * v, ((.05, .02, .05, 0), (.05, .06, .75, 0), (.05, .035, .05, 0))[var])], int(R.integers(1 << 30)), [.12, .05, .2][var], m + 5 if var == 2 else None)
    y = y[:int((d + .7) * S)].copy(); w = min(len(y), int(.05 * S)); y[-w:] *= np.linspace(1, 0, w)[:, None]; return hp(y, 90)


def pulse_lead(m, d, v, var, R):
    """SACCHARINE's hollow lead, its pulse always narrowing and widening."""
    t = tm(d + .15); n = len(t); vib = ease((t - .12) / .2) * sin(5.9 * t); f = hz(m + [-.17, -2, 2.5][var] * np.exp(-t / .023) + .13 * vib); k = (float(hz(m)) / 523) ** .4
    x = synth(f, np.array([[0.], [-6], [7], [0]]) * np.ones((1, n // HOP + 2)), [0, -.7, .7, 0], [.6, .3, .3, .25], [0, R.random(), R.random(), 0], k * (1500 + 3200 * v + 2200 * np.exp(-t / .05)), 1., .6, [1, 1, 1, 0], .3 + .17 * sin(1.1 * t + R.random()))
    return width(hp(x + pan(.3 * sin(phase(f)), 0), 110), 1.2, 220) * env(t, d, .004, .12, .15, .75)[:, None]


def cable(m, d, v, var, R):
    """Wind over a steel cable: noise poured into tuned resonators, with no oscillator in it."""
    t = tm(d + 1.2); n = len(t); f = float(hz(m)) * np.array([1, 1.0015, 2.002, 3.006, 4.01, 5.02]); a = np.array([1, .8, .5, .4, .16, .1]) * np.r_[1, 1, np.full(4, [.8, .3, 1.5][var] * (.4 + .6 * v))]
    w = noise(R, n) * (.75 + .25 * sin(.6 * t + R.random())); s = R.uniform(-.7, .7, 6); y = bank(w, f, np.full(6, 2.6), a * np.sqrt(1 - s), a * np.sqrt(1 + s)); y = y / y.std()
    return hp(y * .3, 70) * env(t, d, min(.4, .5 * d + .05), 1.)[:, None]


def _light(mode):
    def f(m, d, v, var, R):
        L = d + (.6 if mode in "wh" else .25); x = bright._light(int(round(m)), mode, var if mode == "v" else 0, int(R.integers(3)), L if mode in "wuhv" else None).copy()
        t = np.arange(len(x)) / S; return x * off(t, d, [.25, .06][mode in "uv"], .05) if mode in "wuhv" else x * off(t, max(d, .15), .25)
    return f
glass, wide_pad, halo, saw_chord, blip = (_light(k) for k in "pwhus")
def felt(m, d, v, var, R):
    x = bright._key(int(round(m)), 0, int(R.integers(3))); x = lp(x, 900 + 7000 * v ** 1.5 + float(hz(m)), 1)[:int((d + .7) * S)]; return x * off(np.arange(len(x)) / S, d, .12)


# ---- basses. The bottom is one mono sine; only what sits above it gets dirty

def finger_bass(m, d, v, var, R):
    f = float(hz(m)); t = tm(d + .25); n = len(t); hit = .4 + .6 * v
    y = n_(bank(tap(n, R, [1.4, 1.8, .35][var], .03, f=f), *wire(f, R, [.18, .24, .08][var], [3.2, .45, 3.2][var], .12, [1300, 700, 4200][var] * hit + 2 * f, 4e-5, pickup=.21))).mean(1)
    p, s = _under(np.full(n, f), t, .5); y = hp(y, 1.5 * f) * .9 + .5 * s * np.exp(-t / [1.6, .25, 1.4][var]) * ease(t / .006)
    y = over(y, lambda x: np.tanh(1.4 * x)); clack = n_(bp(noise(R, n), 1300, 5000) * np.exp(-t / .004)) * [.05, .03, .3][var] * v
    return pan(hp(y + clack, 28), 0) * off(t, d, .05)


def acid(m, d, v, var, R):
    """A squelch. var 1 slides up into the note, 2 accent."""
    t = tm(d + .06); n = len(t); f = _glide(m, t, min(var, 1), (0, -7)); p, s = _under(f, t, .3); hit = [1, .8, 1.6][var] * (.35 + .65 * v)
    x = synth(f, np.zeros((1, n // HOP + 2)), [0], [.9], [.2], 240 + 2600 * hit * np.exp(-t / [.13, .2, .19][var]), 7., 1.1).mean(1)
    x = over(hp(n_(x), 95, 3), lambda y: np.tanh(2.4 * y)); x = lp(x, 7500); y = pan(.6 * s, 0) + pan(.5 * x, 0)
    return y * env(t, d, .003, .05, .25, .75)[:, None]


def snarl(m, d, v, var, R):
    """A mouth in the bass: it opens and shuts through each note. var 1 says it backwards, 2 twice as fast."""
    t = tm(d + .07); n = len(t); f = _glide(m, t, 0); p, s = _under(f, t, .4); L = max(.2, min(d, .8)); u = clip(t / L); o = [np.sin(np.pi * u ** .7), 1 - np.sin(np.pi * u ** .7), np.sin(2 * np.pi * u) ** 2][var]
    q = ss.resample_poly(p - p[0], 4, 1, padtype="line")[:4 * n]; q = np.interp(np.arange(4 * n) / 4, np.arange(n), p); O = np.interp(np.arange(4 * n) / 4, np.arange(n), o)
    x = np.tanh(3 * np.sin(2 * np.pi * (q + (.12 + .55 * v * O) * np.sin(4 * np.pi * q) + .10 * O * np.sin(6 * np.pi * q)))); x = ss.resample_poly(x, 1, 4)[:n]
    y = move(x, 330 + 620 * o, 4, 1) + .8 * move(x, 900 + 1500 * o, 5, 1) + .35 * move(x, np.full(n, 2900), 4, 1) + .2 * x
    y = over(hp(n_(y), 115, 3), lambda z: np.tanh(2.6 * z)); y = lp(y, 7000); i = np.arange(n); y2 = np.stack([y, np.interp(i - .007 * S, i, y, left=0)], 1)
    return (pan(.62 * s, 0) + .42 * width(np.stack([y, y], 1) * .7 + .4 * y2, 1, 250)) * env(t, d, .005, .06)[:, None]


def fuzz_bass(m, d, v, var, R):
    """Blown speaker over a clean bottom. var 1 choked, 2 an octave of fuzz on top."""
    if var == 1: d = min(d, .16)
    t = tm(d + .08); n = len(t); f = _glide(m, t, 0); p, s = _under(f, t, .4)
    x = synth(f * (2 if var == 2 else 1), np.array([[0.], [8], [-7]]) + 3 * wander(R, n, 2, 3), [0, .6, -.6], [.7, .4, .4], [0, .3 + .1 * R.random(), .6], 700 + 1800 * v + 1500 * np.exp(-t / .06), .9, 1.2, [1, 0, 0], .4)
    x = over(hp(x, 120, 3), lambda y: np.tanh(4 * y + .5) - np.tanh(.5)); x = lp(peq(hp(x, 125, 4), 800, .8, 3), 4800, 3)
    return (pan(.62 * s, 0) + .3 * width(x, 1, 200)) * env(t, d, .005, .07, .4, .85)[:, None]


def long_808(m, d, v, var, R):
    """The long falling boom. var 1 soft, 2 driven."""
    t = tm(d + .12); f = float(hz(m)); p = phase(f * (1 + 2.2 * np.exp(-t / .016) + .12 * np.exp(-t / .09))); k = [1.6, .8, 3.6][var] * (.5 + .5 * v)
    s = np.sin(2 * np.pi * p); y = over(s * np.exp(-t / 1.5), lambda x: (np.tanh(k * x + .25) - np.tanh(.25)) / np.tanh(k)); click = bp(noise(R, len(t)), 1500, 6000) * np.exp(-t / .003) * .05 * v
    return pan(hp(lp(y, 3500) + click, 24), 0) * env(t, d, .002, .11)[:, None]


# ---- shapes: phosphor's pictures. Left is x and right is y, so a scope draws them; vel and time change the picture

def _shape(draw):
    def f(m, d, v, var, R):
        t = tm(d + .12); n = len(t); f0 = float(hz(m)); vib = .10 * ease((t - .3) / .5) * sin(5.1 * t); p = phase(f0 * 2 ** (vib / 12))
        i = np.arange(4 * n) / 4; q = 2 * np.pi * np.interp(i, np.arange(n), p); T = i / S; go = clip(.25 + .75 * v) * (.45 + .55 * np.sin(2 * np.pi * .23 * T + 1) ** 2)
        x, y = draw(q, T, go, var, f0); z = ss.resample_poly(np.stack([x, y], 1), 1, 4)[:n]; return lp(hp(z, 60), 11000) * env(t, d, .006, .11, .3, .8)[:, None]
    f.__doc__ = draw.__doc__; return f


def _rose(q, T, go, var, f0):
    """A flower. Petals grow out of a circle as the note goes on. var sets how many."""
    k = min([3, 2, 5][var], max(2, int(9000 / f0) - 1)); r = (1 - .7 * go) + go * np.cos(k * q); return r * np.cos(q), r * np.sin(q)
def _gear(q, T, go, var, f0):
    """A cog: a round tone with a ring of teeth. var 1 few teeth, 2 many."""
    k = min([8, 5, 14][var], max(3, int(5500 / f0))); r = .75 + .34 * go * np.tanh(2.5 * np.cos(k * q)); return r * np.cos(q), r * np.sin(q)
def _knot(q, T, go, var, f0):
    """Lissajous: two notes, one per axis, slowly turning so each ear trades places. var 0 octave, 1 fifth, 2 a twelfth."""
    a, b = [(1, 2), (1, 1.5), (1, 3)][var]; x, y = np.sin(a * q), (.45 + .4 * go) * np.cos(b * q + .4 * T); w = .5 + .35 * np.sin(2 * np.pi * .17 * T); return x * np.cos(w) - y * np.sin(w), x * np.sin(w) + y * np.cos(w)
def _polygon(q, T, go, var, f0):
    """A square, triangle (var 1) or star (var 2), corners sharpening with velocity."""
    k = [4, 3, 5][var]; c = np.pi / k; r = np.cos(c) / np.cos((q % (2 * c)) - c); r = 1 + go * 1.3 * (r - 1) if var < 2 else .75 + .7 * go * (r - .9) * 3; return r * np.cos(q), r * np.sin(q)
rose, gear, knot, polygon = (_shape(f) for f in (_rose, _gear, _knot, _polygon))

# --- LIMINAL / SUBLIMINAL ----------------------------------------------------
def concourse(m, d, v, var, R):
    """Tape upright. Sympathetic string pairs drift against an off-centre capstan."""
    t=tm(d+.98); f=float(hz(m))
    depth=[1.,1.7,.46][var]
    u=phase(f*2**((depth*(4.4*sin(t*.69+R.random())+1.15*sin(5.97*t+R.random())))/1200))/f
    # Felt contact excites the unisons and soundboard at once.
    strike=tap(len(t),R,1.1-.67*v,.018,.008,f)
    partials=wire(f,R,.131,2.75*(240/f)**.38,.116,(2050+3800*v)*[1,.64,1.26][var],
                  1.8e-5+f*1.9e-7,(-3.1,0,2.2),(-.66,0,.60))
    y=bank(strike,*partials)
    y=n_(y+.26*bp(y,228,460)+.12*bp(y,1110,1940))
    x=np.stack([np.interp(u,t,w) for w in y.T],1)
    q=f*u
    x+=pan((.61*sin(q)+.137*sin(2.0006*q)+.08*sin(q*3.002))*np.exp(-t*(.67+f*.0014)),0)
    x+=.044*bp(noise(R,len(t),2),360,3000)*np.exp(-t[:,None]/.021)
    x=lp(np.tanh(1.43*x),6200)
    return hp(x,52)*off(t,d,.23)*ease(t[:,None]/.0027)

def skylight(m,d,v,var,R):
    """Side-blown flute. Pressure drives the edge tone, air jet and overblown octave."""
    f=float(hz(m)); t=tm(d+.29); n=len(t)
    trem=sin(t*R.uniform(4.87,5.45)+R.random())*ease((t-.085)/.275)
    jet=bp(noise(R,n),460,7650)
    pressure=ease(t/[.049,.09,.026][var])*(.86+.048*trem+.07*sin(t*.74+R.random()))
    p=phase(hz(m+[.113,.172,.082][var]*trem-[.35,1.08,.12][var]*np.exp(-t/.046)+.048*jet))
    bright=(.13+.33*v**2)*[1,.61,1.62][var]
    pipe=sin(p+.008*jet)+bright*(.68*sin(2*p-.06)+.28*sin(3*p+.1)+.088*sin(4*p))*pressure**2
    breath=move(jet,np.full(n,f*1.015),10,1)*.26+.034*jet
    x=pressure*pipe+breath*(.79+2.4*np.exp(-t/.048))
    side=hp(.064*sin(p+.22)*sin(.69*t)+.025*bp(noise(R,n),1400,5900),600)
    return np.stack([x+side,x-side],1)*off(t,d,.062)*ease(t[:,None]/.013)

def directory(m,d,v,var,R):
    """A bell struck through a pair of ceiling speakers."""
    t=tm(d+1.42);f=float(hz(m))
    p=f*t+.045*sin(.94*t+R.random())
    x=sin(p+.054*np.exp(-3.1*t)*sin(2.005*p))+.33*sin(1.002*p)*np.exp(-t*.62)
    x+=(.14+.12*var)*sin(3.013*p+.04)*np.exp(-t*5)
    x=x*np.exp(-t*[1.7,1.17,2.45][var])*ease(t/.007)
    y=.75*pan(x,0)+.3*pan(np.interp(t-.037,t,x,left=0),.79)+.19*pan(np.interp(t-.078,t,x,left=0),-.76)
    return bp(np.tanh(y*1.52),260,4240)*off(t,d,.38)

def _mouth(p,d,t,v,r,R):
    # Sweep two resonators in opposite directions, passing the crossover twice.
    x=sin(2*p+.44*r*sin(3*p+.153*sin(p)))+.54*sin(3*p+.22*sin(2*p))
    x+=.32*sin(6*p+.46*r*sin(2*p))+.15*sin(11*p+.17*sin(4*p))
    a=over(x,lambda a:np.tanh(a*3.73+.28),2)
    x=move(a,241+907*r**2,4.9,1)+.53*move(a,2490-1290*r,5,1)+.19*a
    return hp(over(x,lambda y:np.tanh(2.4*y+.29*np.sin(6*y)),2),122,3)

def mandible(m,d,v,var,R):
    """FM growl. Three jaw envelopes, asymmetric drive and independent sub."""
    t=tm(d+.08); u=clip(t/d); f=float(hz(m)); spin=R.uniform(.96,1.07)
    r=[.5-.49*np.cos(2*np.pi*u**.78),.13+.86*ease(u*2.4)*ease((1-u)*6),
       .48+.45*sin(2.27*u+.18)][var]
    r=clip(r+.086*sin(6*t*spin))
    p=f*t+.025*sin(t*.94+R.random())-.06*np.exp(-t/.014)
    mono=_mouth(p,d,t,v,r,R)
    side=hp(move(sin(5.02*p+.48*sin(p*4.015)),740+3670*r,2.9,1),470)
    z=sin(p)+.19*sin(2*p-.07)+.19*sin(3*p)*(.5+.49*r)
    x=z+(.59+.46*r)*mono
    return np.stack([x+.175*side,x-.175*side],1)*off(t,d,.014,.026)*ease(t[:,None]/.0048)

def shear(m,d,v,var,R):
    """Moving comb bass. Detuned saws, wavefolding and a pair of travelling notches."""
    t=tm(d+.093);u=clip(t/d);q=hz(m)*t+.017*sin(t*1.36+R.random())
    a=R.uniform(0,1);w=[.5+.49*sin(.8*u+.155),ease(u**.58),.5+.46*sin(u*3.18+.69)][var]
    def ramp(x):return 2*(x-np.floor(x)) -1
    x=lp(ramp(2*q+t*.88+a)+ramp(2*q-t*1.13)+.47*ramp(3*q+.03*sin(3*t)),6120)
    x=over(x,lambda z:np.tanh(1.7*z+1.16*np.sin(4.36*z)),2)
    z=x-.87*np.interp(t-.00112-.00338*w,t,x,left=0)
    z=move(z,510+4040*w**2,1.49)
    z+=move(z,288+713*(1-w),4,1)
    z=hp(over(z,lambda a:np.tanh(a*2.7),2),136,3)
    lo=sin(q)+.22*sin(2*q)+.145*sin(3*q)
    side=.27*hp(np.interp(t-.014-.0018*sin(2.77*t),t,z,left=0),588)
    x=lo+.72*z
    return np.stack([x+side,x-side],1)*off(t,d,.016,.034)*ease(t[:,None]/.005)

