"""Drums. Modal shells, plates and wires, a drummer in a room, the edits, and the grooves."""
import numpy as np
from scipy import signal as ss
from functools import lru_cache as cache

S = 48000
TAU = 2 * np.pi


def tm(d): return np.arange(int(round(d * S))) / S
def rn(*k): return np.random.default_rng([ord(c) for c in "".join(map(str, k))])
def fil(x, f, k="lowpass", n=2):
    return ss.sosfilt(ss.butter(n, f, k, fs=S, output="sos"), x, axis=0).astype("f")
def hp(x, f, n=2): return fil(x, f, "highpass", n)
def bp(x, l, h, n=2): return fil(x, [l, h], "bandpass", n)
def two(x): return np.stack([x, x], 1)
def pan(x, p): return x * np.sqrt([1 - p, 1 + p])
def pk(x): return (x / (abs(x).max() + 1e-9)).astype("f")
def tail(x, r=.02):
    n = min(len(x), int(r * S)); x[-n:] *= np.linspace(1, 0, n)[:, None] ** 1.5
    return x


def centre(x, f=170):
    """Mono below f, narrower above."""
    m, s = x.mean(1), .6 * hp((x[:, 0] - x[:, 1]) / 2, f)
    return np.stack([m + s, m - s], 1).astype("f")


def add(a, x, at, g=1.0):
    n = max(0, int(at)); m = min(len(x), len(a) - n)
    if m > 0: a[n:n + m] += x[:m] * g


def bank(f, amp, d, n):
    """Sum of decaying sines; amp (modes, 2). Factoring time makes hundreds of modes cheap."""
    s = (-1 / d + 1j * TAU * f) / S
    r = int(n ** .5) + 1
    a = np.exp(np.outer(np.arange(r) * r, s))
    b = np.exp(np.outer(s, np.arange(r))).astype("c8")
    return np.stack([((a * amp[:, c]).astype("c8") @ b).imag.ravel()[:n] for c in (0, 1)], 1).astype("f")


def comp(x, thr, ratio, att, rel, block=24):
    """Peak compressor with the detector run once per block."""
    n = len(x) // block + 1
    e = np.pad(abs(x).max(1), (0, n * block - len(x))).reshape(n, block).max(1)
    ka, kr = np.exp(-block / S / att), np.exp(-block / S / rel)
    y, env = 0., np.empty(n)
    for i, v in enumerate(e.tolist()):
        k = ka if v > y else kr
        y = v + (y - v) * k
        env[i] = y
    g = np.maximum(env / thr, 1) ** (1 / ratio - 1)
    return (x * np.interp(np.arange(len(x)), np.arange(n) * block + block, g)[:, None]).astype("f")


def tape(x, drive=1.5, top=17500):
    y = x + .55 * hp(x, 3800, 1)
    y = np.tanh(drive * y + .09) - np.tanh(.09)
    return fil(y - .34 * hp(y, 3800, 1), top, n=1) / drive ** .55


@cache(8)
def space(kind):
    """Shoebox room, image sources for the early part, diffuse noise after it."""
    size, t60, absorb = {"live": ((7.1, 5.3, 3.1), .52, .80), "dry": ((4.3, 3.4, 2.5), .24, .66),
                         "hall": ((15.7, 11.2, 6.3), 1.15, .86)}[kind]
    size = np.array(size); src = size * [.42, .37, .24]
    n = int(t60 * 1.1 * S); h = np.zeros((n, 2)); k = np.arange(-4, 5)
    g = np.stack(np.meshgrid(k, k, k, indexing="ij"), -1).reshape(-1, 3)
    for c, mic in enumerate((size * [.71, .72, .55], size * [.23, .81, .6])):
        for flip in np.ndindex(2, 2, 2):
            pos = (1 - 2 * np.array(flip)) * src + 2 * g * size
            d = np.linalg.norm(pos - mic, axis=1)
            order = abs(2 * g - flip).sum(1)
            t = (d / 343 * S).astype(int); ok = t < n
            np.add.at(h[:, c], t[ok], (absorb ** order / d)[ok] * np.where(order[ok] % 2, -1, 1))
    h = h[np.flatnonzero(abs(h).sum(1))[0]:]; t = np.arange(len(h)) / S
    dark = np.exp(-t / (t60 * .16))[:, None]
    h = fil(h, 9500, n=1) * dark + fil(h, 2600, n=1) * (1 - dark)
    z = rn("room", kind).normal(size=h.shape)
    z = bp(z, 180, 5200) * (np.minimum(t / .03, 1) * 10 ** (-3 * t / t60))[:, None]
    h = h / np.linalg.norm(h) + .75 * z / np.linalg.norm(z)
    return tail((h / np.linalg.norm(h) * 1.4).astype("f"), .05)


def room(x, kind):
    m = np.stack([.75 * x[:, 0] + .25 * x[:, 1], .25 * x[:, 0] + .75 * x[:, 1]], 1)
    return ss.oaconvolve(m, space(kind), axes=0).astype("f")


# ---- shells ------------------------------------------------------------------------------

HEAD = np.array([1, 1.52, 1.79, 1.97, 2.26, 2.51, 2.87, 3.17, 3.62, 4.18, 4.9, 5.7])
AXIAL = np.array([1, 0, 1, 0, 0, 1, 0, 0, 1, 0, 1, 0])


def skin(R, f, vel, where, d, dur, glide=.16, sink=.011):
    """Membrane struck at `where` (0 centre, 1 edge), sharpening with force."""
    t = tm(dur); w = t + vel * (glide * sink * (1 - np.exp(-t / sink)) + .0011 * (1 - np.exp(-t / .0012)))
    amp = np.where(AXIAL, 1 - .55 * where, .15 + where) * np.exp(-HEAD * f / (380 + 1500 * vel))
    amp *= R.uniform(.75, 1.25, len(HEAD))
    x = np.zeros(len(t))
    for r, a in zip(HEAD * R.uniform(.992, 1.008, len(HEAD)), amp):
        x += a * np.sin(TAU * f * r * w + .1) * np.exp(-t * r ** .8 / d)
    return x / amp.sum()


@cache(None)
def wires(*seed):
    """Impulse response of twenty loose steel coils."""
    R = rn("wire", *seed); f = np.sort(500 * 32 ** R.random(900))
    a = R.normal(size=(900, 2)) * .55 + R.normal(size=(900, 1)) * .9
    a *= np.exp(-(np.log2(f / 2600) / np.where(f > 2600, 2.1, 1.3)) ** 2)[:, None]
    h = bank(f, a, R.uniform(.0006, .0021, 900), 600)
    return h / np.linalg.norm(h)


def snare_hit(R, f=196, vel=1., where=.3, d=.062, wire=1., length=.075, crack=.5, dur=.42, coil=0, fizz=0.):
    t = tm(dur); b = skin(R, f, vel, where, d, dur)
    b /= abs(b).max()
    push = np.maximum(-np.roll(b, 48), 0) + .35 * abs(b)          # coils slap the lower head
    press = ss.lfilter([.02], [1, -.98], push)
    z = R.normal(size=(len(t), 2)) * [.55, .55] + R.normal(size=(len(t), 1)) * .83
    e = (.95 * press / press.max() + .85 * np.exp(-t / (length * (.6 + .4 * vel))) * np.minimum(t / .0016, 1)
         + .22 * np.exp(-t / (length * 2.1)))
    loose = (R.random((len(t), 1)) < 1400 * np.exp(-t / .13)[:, None] / S) * R.normal(size=(len(t), 2)) * 3.2
    n = ss.oaconvolve(z * e[:, None] + loose * (np.exp(-t / .16) * .5)[:, None], wires(int(f), coil), axes=0)[:len(t)]
    n = hp(n, 600 + 500 * (1 - vel), 1); n *= .27 / n[:2400].std()
    tip = bp(R.normal(size=(len(t), 1)), 1300, 8000) * np.exp(-t / .0011)[:, None]
    shell = bank(f * np.array([4.7, 6.3, 8.9, 12.1]) * R.uniform(.99, 1.01, 4),
                 np.ones((4, 2)) * [[1], [.8], [.5], [.35]], np.array([.017, .013, .008, .005]), len(t))
    n += fizz * bp(z, 9000, 15500) * (np.exp(-t / .026) * np.minimum(t / .001, 1))[:, None]
    x = two(b) * 1.45 + n * wire * (.55 + .45 * vel) + crack * vel * (shell * .3 + tip * 1.2)
    return tail(hp(x, 95).astype("f"))


def kick_hit(R, f=52.5, punch=1., d=.085, hold=.055, beater=1., drive=1.7, dur=.36):
    t = tm(dur)
    p = f * t + punch * (1.55 * (1 - np.exp(-t / .0085)) + .95 * (1 - np.exp(-t / .03))) \
        + .95 * (1 - np.exp(-t / .0011))
    e = np.exp(-np.maximum(t - hold, 0) / d) * np.minimum(t / .0006, 1)
    x = np.sin(TAU * p) + .16 * np.sin(TAU * 2 * p + .4) * np.exp(-t / .05)
    x = np.tanh(drive * x * e) / np.tanh(drive)
    x += .2 * np.sin(TAU * 131 * t) * np.exp(-t / .032)
    knock = bank(np.array([820, 1730, 2910, 4350]) * R.uniform(.98, 1.02, 4),
                 np.ones((4, 2)) * [[.5], [.55], [.6], [.35]], np.array([.007, .005, .0035, .002]), len(t))
    slap = bp(R.normal(size=(len(t), 1)), 1500, 7500) * np.exp(-t / .0032)[:, None]
    return tail(hp(two(x) + beater * (.24 * knock + .5 * slap), 26).astype("f"), .05)


# ---- plates ------------------------------------------------------------------------------

@cache(8)
def plate(name):
    n, lo, hi, d0, slope, shape = {
        "ride": (620, 250, 16000, 1.25, .5, [(250, -13), (500, -9), (1100, -13), (2600, -7), (4600, -3), (9000, 0), (16000, -8)]),
        "hat": (430, 340, 17000, .30, .22, [(340, -23), (900, -20), (2500, -14), (5000, -8), (9500, 0), (13000, 0), (17000, -7)]),
        "crash": (950, 210, 16500, .85, .42, [(210, -13), (450, -6), (1000, -6), (3000, -3), (6000, -1), (10000, 0), (16500, -8)]),
    }[name]
    R = rn("plate", name); f = np.linspace(lo, hi, n) + R.uniform(-.75, .75, n) * (hi - lo) / n
    x, y = np.array(shape, float).T
    a = 10 ** (np.interp(np.log(f), np.log(x), y) / 20)
    return f, a, d0 * (np.maximum(f, 500) / 1000) ** -slope


def strike(R, name, dur, short=1., bright=0., near=.75):
    f, a, d = plate(name); w = R.normal(size=(len(f), 1)) * near + R.normal(size=(len(f), 2)) * (1 - near ** 2) ** .5
    w = (a * (f / 4000) ** bright)[:, None] * w * np.exp(1j * R.uniform(0, TAU, (len(f), 1)))
    return f, w, d * short, len(tm(dur))


def hat_hit(R, vel=1., gap=0., dur=None):
    """gap 0 is clamped shut, 1 is open; loose hats chatter."""
    dur = dur or .11 + .42 * gap
    f, w, d, n = strike(R, "hat", dur, .10 + .055 * R.random() + .62 * gap, .55 * (vel - .7))
    x = bank(f, w, d, n); x /= x[:2400].std() * 4; t = tm(dur)
    z = hp(R.normal(size=(n, 2)) * .5 + R.normal(size=(n, 1)) * .8, 6200) * .2
    chat = 1 + gap * .8 * fil(R.normal(size=(n, 1)), 170, n=1) * 9
    x = x * chat + z * (np.exp(-t / (.012 + .1 * gap)) + .5 * np.exp(-t / .003))[:, None]
    tip = bp(R.normal(size=(n, 1)), 2500, 9000) * np.exp(-t / .0009)[:, None]
    return tail(hp(x + .5 * vel * tip, 7000 if gap < .3 else 5200), .03)


def ride_hit(R, vel=1., bell=0., dur=1.7):
    f, w, d, n = strike(R, "ride", dur, .8 + .3 * vel, .25 * (vel - .7), .8); t = tm(dur)
    wash = bank(f, w, d, n); wash /= wash[:4800].std() * 5
    pf = np.array([2870, 3390, 4180, 5230, 6610.]) * R.uniform(.997, 1.003, 5)
    ping = bank(pf, R.uniform(.5, 1, (5, 1)) * [1, .85], np.array([.12, .1, .08, .06, .04]), n)
    bf = np.array([623, 934, 1565, 2221, 3140.])
    cup = bank(bf, np.array([[.5], [1], [.8], [.6], [.4]]) * [.9, 1], np.array([.24, .26, .22, .17, .12]), n)
    tip = bp(R.normal(size=(n, 1)), 3000, 12000) * np.exp(-t / .0012)[:, None]
    return tail((wash * (.3 + .26 * vel) + .11 * ping + .13 * bell * cup + 1.1 * tip * vel).astype("f"), .4)


def crash_hit(R, dur=2.7):
    f, w, d, n = strike(R, "crash", dur, R.uniform(.9, 1.1), 0, .6)
    rise = .0015 + .022 * np.clip((f - 700) / 6000, 0, 1)
    x = bank(np.r_[f, f], np.r_[w, -w * .85], np.r_[d, 1 / (1 / d + 1 / rise)], n)
    x = np.tanh(x / x[:9600].std() * .35)
    return tail(x + bp(R.normal(size=(n, 1)), 900, 9000) * np.exp(-tm(dur) / .004)[:, None] * .3, .9)


def clap_hit(R, dur=.4):
    t = tm(dur); x = np.zeros((len(t), 2), "f")
    for i, at in enumerate((0, .0095, .0185, .0275, .0305)):
        n = int(.05 * S); s = np.arange(n) / S; c = R.uniform(950, 1500)
        z = R.normal(size=(n, 1))
        y = bp(z, c * .75, c * 1.5) * 2.3 + .45 * bp(z, c * 1.9, c * 7)
        y = pan(y * (np.exp(-s / (.0036 if i < 3 else .015)))[:, None], R.uniform(-.55, .55))
        add(x, y, (at + R.uniform(-.0012, .0012)) * S, (.72, .8, .9, 1, .7)[i])
    wash = bp(R.normal(size=(len(t), 2)), 850, 10000) * (np.exp(-np.maximum(t - .03, 0) / .052) * (t > .029))[:, None]
    return tail(np.tanh(1.5 * hp(x + .36 * wash, 480)), .05)


GAP = {"hat": (0, .02, .05, 0), "open": (.55, .8, .65, 1)}


@cache(None)
def hit(name, var=0):
    v = var % 4; R = rn("hit", name, v)
    if name == "kick":
        x = kick_hit(R, 53 + .4 * v, d=.075, hold=.048, beater=1.4, drive=1.8)
        x += .1 * fil(room(x, "dry")[:len(x)], 900, n=1)
    elif name == "kick2":
        x = kick_hit(R, 47.5 + .3 * v, .8, .12, .06, 1.1, 2.3, .5)
    elif name in ("snare", "snare2", "ghost"):
        kw = {"snare": dict(f=191, vel=1.05, d=.07, length=.088, crack=.6), "ghost": dict(f=203, vel=.34, where=.62, d=.04, length=.05, crack=.2, dur=.25),
              "snare2": dict(f=232, vel=1.1, where=.35, d=.06, length=.066, crack=.7, wire=.95)}[name]
        x = snare_hit(R, coil=v, fizz=.3 if name == "ghost" else .6, **kw); x = np.pad(x, ((0, 9600 if name == "snare" else 2400), (0, 0)))
        if name != "ghost":
            r = room(x, "live" if name == "snare" else "dry")[:len(x)]
            x = x + .8 * comp(r, .09, 5, .004, .09)
            x = tape(pk(x) * 1.15, 1.9)
    elif name == "clap":
        x = clap_hit(R); x = np.pad(x, ((0, 9600), (0, 0))); x = tape(x + .28 * hp(room(x, "live")[:len(x)], 400), 1.5)
    elif name == "rim":
        f = np.array([468, 1135, 1702, 2390, 3720, 5250]) * (1 + .012 * (v - 1.5))
        x = bank(f, np.array([[.8], [1], [.9], [.5], [.35], [.2]]) * R.uniform(.8, 1.2, (6, 2)),
                 np.array([.02, .016, .013, .009, .006, .004]), int(.22 * S))
        x += two(np.sin(TAU * 216 * tm(.22)) * np.exp(-tm(.22) / .02)) * .5
        x += .5 * room(x, "live")[:len(x)]
    elif name in GAP: x = hat_hit(R, .85 + .08 * v, GAP[name][v])
    elif name == "ride": x = ride_hit(R, .8 + .1 * (v % 3), float(v == 3))
    elif name == "crash": x = crash_hit(R)
    elif name == "tom":
        f = (92, 118, 149, 186)[v]; b = skin(R, f, 1, .25, .2, .7, .22, .03); b /= abs(b).max()
        x = two(b) + bp(R.normal(size=(len(b), 1)), 900, 5000) * np.exp(-tm(.7) / .004)[:, None] * .5
        x = tape((x + .5 * comp(room(x, "live")[:len(x)], .1, 4, .004, .1)).astype("f"), 1.7)
    elif name == "shaker":
        t = tm(.15); e = .35 * np.exp(-((t - .022) / .012) ** 2) + np.exp(-((t - .062) / .017) ** 2)
        g = (R.random((len(t), 1)) < .11) * R.normal(size=(len(t), 1)) + .3 * R.normal(size=(len(t), 2)) * .3
        x = bp(g * e[:, None], 4200 + 300 * v, 12500)
    elif name == "perc":
        f = (523, 698, 622, 932)[v] * np.array([1, 1.004, 2.71, 5.18, 7.9])
        x = bank(f, np.array([[1], [.8], [.7], [.4], [.2]]) * R.uniform(.6, 1, (5, 2)), np.array([.11, .1, .06, .035, .02]), int(.6 * S))
        x += bp(R.normal(size=(len(x), 1)), 1500, 8000) * np.exp(-tm(.6) / .002)[:, None] * .7
        x += .12 * room(x, "hall")[:len(x)]
    else: raise KeyError(name)
    x = centre(x); x[:12] *= np.linspace(0, 1, 12)[:, None]
    return tail(pk(x))


# ---- the drummer -------------------------------------------------------------------------
# Hands and feet: K kick, k soft kick, S snare, s soft snare, R rimshot, g ghost, f flam, d drag, 1234 toms.
# Metal: x hat, X accent, o loose, O open, r ride, b bell, c crash.
PERF = [
    dict(bpm=165, swing=.03, space="live", snare=dict(f=212, d=.05, length=.07, crack=.75), kick=61, drive=1.9,
         play="K.gKS..g.gKgS.gk" "K.g.S.gK.kKgS..g" ".gK.S.dgK.gKf.gs" "KgkgS.gsK.sSg3dS",
         tin="c.r.r.b.r.r.b.r." "r.rrb.r.r.r.b.rr" "r.r.b.r.rrb.r.r." "r.b.r.r.X.xOx.x."),
    dict(bpm=168, swing=.05, space="dry", snare=dict(f=243, d=.044, length=.054, crack=.8), kick=66, drive=2.3,
         play="K.gkR.ggK.KgRg.g" "Kg.gRgK.g.KgR.gs" "KgK.R.gs.gK.gRkg" "K.gRg.KgRgkgRdgf",
         tin="XxxxXxxoxxXxXxxx" "XxxxXxOxxxXxXxxo" "XxxxXxxxOxXxxXxx" "XxxxXxxxXxxOxxxx"),
    dict(bpm=123, swing=.17, space="hall", snare=dict(f=178, d=.075, length=.105, crack=.5), kick=57, drive=1.5,
         play="K..gS..k.gK.S..g" "K.g.S..g..kgS.g." "K..gS.gk..K.f..g" "k.g.S..K.gKdS.21",
         tin="X.xxx.X.x.Xxx.O." "X.xxx.Xxx.X.x.xx" "X.xxx.X.x.Xxx.Ox" "X.x.r.rrr.rrb.r."),
]


@cache(3)
def tapes(kit):
    """One four-bar take: (close mix, room mics alone, slice markers, samples per sixteenth)."""
    P = PERF[kit]; R = rn("take", kit); L = 15 * S / P["bpm"]; N = int(66 * L + 1.2 * S)
    K, SN, C = (np.zeros((N, 2), "f") for _ in range(3)); marks = []; drift = 0.
    for j, (h, m) in enumerate(zip(P["play"], P["tin"])):
        drift = .8 * drift + R.normal(0, .0011)
        t = (j + 1 + P["swing"] * (j % 2)) * L + drift * S; first = []
        lean = .93 + .07 * (j % 16 in (0, 4, 12)) + R.normal(0, .035)
        def snare(v, where, late=0.):
            at = t + (late + R.normal(0, .0012)) * S; first.append(at)
            kw = dict(P["snare"], where=np.clip(where + R.normal(0, .08), 0, 1))
            add(SN, snare_hit(R, vel=v ** .6, **kw), at, v)
        if h in "Kk":
            v = (1 if h == "K" else .62) * lean; at = t + R.normal(0, .001) * S; first.append(at)
            add(K, kick_hit(R, P["kick"] * R.uniform(.99, 1.01), .8 * v, .06, .03, .5 + .6 * v, 1.3, .3), at, v)
            add(SN, snare_hit(R, vel=.3, **dict(P["snare"], crack=0)), at + 70, .035)
        elif h == "S": snare(lean, .25, .0015)
        elif h == "R": snare(1.04 * lean, .5, .001)
        elif h == "s": snare(.62 * lean, .4, .002)
        elif h == "g": snare(R.uniform(.13, .27), .65, .004)
        elif h == "f": snare(.4, .5, -.021); snare(lean, .3, .002)
        elif h == "d": snare(.15, .6, .001); snare(.2, .6, .5 * L / S); snare(.26, .55, .75 * L / S)
        elif h in "1234":
            at = t; first.append(at); add(SN, hit("tom", int(h) - 1), at, .85 * lean)
        if m != ".":
            at = t + R.normal(-.0012, .0013) * S; first.append(at)
            a = 1.15 if j % 4 == 0 else .95 if j % 2 == 0 else .45
            a *= R.uniform(.85, 1.12)
            if m in "xX": y, g, p = hat_hit(R, .6 + .3 * (m == "X"), R.uniform(0, .05)), .24 * (1 + .45 * (m == "X")), .32
            elif m in "oO": y, g, p = hat_hit(R, .9, .35 if m == "o" else .85), .3, .32
            elif m in "rb": y, g, p = ride_hit(R, .75, .8 * (m == "b"), .9), .17, -.38
            else: y, g, p = crash_hit(R, 1.6), .26, .2
            add(C, pan(y, p), at, g * a)
        marks.append(int(min(first, default=t)) - 36)
    marks.append(int(65 * L))
    snare_mic = tape(comp(SN + .1 * two(C.mean(1)) + .13 * hp(K, 90), .45, 3, .012, .06), P["drive"] * .7)
    over = C + .3 * np.roll(SN, 118, 0) + np.roll(SN, 131, 0)[:, ::-1] * .12 + .2 * np.roll(K, 150, 0)
    far = room(K * .8 + SN + C * .5, P["space"])[:N]
    far = tape(comp(far * .5, .1, 7, .006, .11) * 2.2, 2.)
    x = .8 * K + snare_mic + 1.05 * over + (.36, .3, .42)[kit] * far
    x = tape(comp(x, .6, 2.2, .014, .07), P["drive"] * .7, (18500, 17000, 13500)[kit])
    x = centre(hp(x, (98, 105, 88)[kit]))
    bed = 10 ** (-62 / 20) * bp(R.normal(size=x.shape), 200, 9000)
    x = x + bed
    far = bp(far + .12 * x, 210, (5200, 6200, 3800)[kit], 3)
    far = np.tanh(1.6 * far / np.percentile(abs(far), 99.9)).astype("f")
    top = np.percentile(abs(x[abs(x) > .3]), 99.5)
    return x / top, far, np.array(marks), L


@cache(512)
def chop(kit, index, seconds, pitch=0, rev=False):
    """Slice of a take. Kits 3..5 are the room mics alone of takes 0..2: far, filtered.

    Whole numbers of sixteenths are re-cut on every hit so they land on the new tempo.
    """
    near, far, marks, L = tapes(kit % 3); src = far if kit > 2 else near
    r = 2 ** (pitch / 12); n = max(int(seconds * S), 64); i = index % 64
    q = n * r / L; k = int(round(q)); out = np.zeros((n, 2), "f")
    if k < 1 or abs(q / k - 1) > .13: k = 0
    step = n / max(k, 1)
    for j in range(max(k, 1)):
        a = marks[(i + j) % 64]; b = marks[(i + j) % 64 + 1]
        if k == 0: b = marks[min(i + max(int(q), 1), 64)] if q < 1.6 else a + int(n * r) + 1
        lead = (a - marks[i] - j * L) / r if 0 < j < 64 - i else 0
        at = int(max(j * step + np.clip(lead, -1200, 1200), 0)); m = min(int(step) + 1250, n - at)
        z = np.arange(m) * r; end = b - a - 2; gone = int(min(1.3 * end / r, m))    # mirror the ring over small gaps
        z = np.clip(np.where(z > end, 2 * end - z, z), 0, end - 1); u = z.astype(int); f = (z - u)[:, None]
        x = src[a + u] * (1 - f) + src[a + u + 1] * f
        if gone < m: x[gone:] = 0; x[gone - 200:gone] *= np.linspace(1, 0, 200)[:, None]
        w = min(m // 2, 48)
        if j: out[at:at + w] *= np.linspace(1, 0, w)[:, None]; out[at + w:] = 0
        x[:w] *= np.linspace(0, 1, w)[:, None]
        out[at:at + m] += x
    if kit == 5: out *= np.linspace(1, 0, n)[:, None] ** 1.4
    w = min(n // 3, 130); out[-w:] *= np.linspace(1, 0, w)[:, None]
    if rev:
        out = out[::-1].copy(); out[:w] *= np.linspace(0, 1, w)[:, None]
    return out.astype("f")


# ---- edits -------------------------------------------------------------------------------
# A bar of break is written as source/length tokens laid end to end from step 0:
#   4/2 play the take from sixteenth 4 for two steps      4/2@-5 pitched      4/2< backwards
#   4/2*3^7 three retriggers over two steps, bending up seven semitones      -/1 silence

@cache(None)
def parse(row):
    out, at = [], 0
    for w in row.split():
        rev = w.endswith("<"); w = w.rstrip("<")
        w, _, bend = w.partition("^"); w, _, n = w.partition("*"); w, _, p = w.partition("@")
        src, d = w.split("/")
        if src != "-": out.append((at, int(src), float(d), int(n or 1), float(bend or 0), float(p or 0), rev))
        at += float(d)
    assert at == 16, (row, at)
    return out


ROLL = ["0/8 8/8", "0/8 24/8", "16/8 8/8", "32/8 40/4 28/2 45/2",
        "0/6 6/2 24/8", "16/8 0/4 28/4", "32/6 6/2 8/8", "0/6 54/2 56/8"]
RIDE = ["0/8 8/8", "16/8 24/8", "0/8 24/8", "32/8 8/8", "16/8 8/8", "0/6 22/2 24/8", "32/4 4/4 24/8", "0/4 52/4 8/4 44/4"]
TEAR = [(0, "0/4 4/2 20/1*2 7/1 8/4 12/4"), (0, "16/4 20/3 23/1 24/2 36/1 43/1 12/2 63/2*3^-5"),
        (0, "34/2 0/2 4/2 4/1 3/1 40/4 28/2 28/2*4^7"), (0, "0/3 3/1 4/4 56/2 4/1< 59/1 44/2 -/1 63/1"),
        (1, "0/4 4/3 7/1 8/2 36/2*3^4 12/4"), (1, "32/4 20/2 54/2 56/4 28/1 28/1*2^-3 45/2"),
        (1, "0/2 0/2@-5 4/4 26/2 -/1 3/1 12/2 12/2<"), (1, "16/4 4/4 48/3 36/1 60/1 36/3*8^12")]
BURN = [(1, "0/2 2/1 3/1 4/2 36/1 3/1 8/2 36/2*4^5 12/2 28/2*3"), (1, "16/3 20/1 4/2 4/1*2 54/1 56/2 26/1 56/1 60/4"),
        (0, "0/3 3/1 4/2 59/1 63/1 26/1 43/1 4/1*3^3 3/1 12/1 28/1 36/2*6^-12"),
        (1, "0/2 34/1 36/1 4/1 4/1 -/1 0/1 8/2 12/4*12^12 60/1 51/1"),
        (2, "0/4 4/2 20/1 10/1 10/2 44/1*2 35/1 12/2 52/2*3^7"), (2, "0/2 0/1 10/1 36/3 39/1 42/2 20/1 4/1 28/2 60/2"),
        (0, "16/2 23/1 26/1 20/2 36/1*2 3/1 40/2 59/1 3/1 28/1 4/1*2^2 4/1*3^4 63/1*4^6"),
        (1, "0/4 4/2 36/1 36/1< 8/1 -/1 56/2*5^-7 12/4*16^-14")]
HALF = ["0/4 5/3 1/1 4/8", "2/3 7/1 9/1 17/3 4/4 29/3 31/1", "0/4 13/3 7/1 20/4 25/3 35/1", "18/2 5/2 35/1 37/3 4/3 59/1 60/2 62/2"]
FILLS = [[(1, "0/4 4/2 36/1 3/1 8/2 36/2*4^7 60/4"), (0, "0/4 4/3 47/1 52/2*4^-5 58/2 60/4"),
          (1, "0/4 4/4 -/2 36/2< 45/1 -/1 63/2*6^9"), (0, "16/4 20/3 63/1 59/1 47/1 59/1 47/1 61/1 59/1 61/1 63/1")],
         [(2, "48/8 8/2 58/6"), (2, "0/4 4/4 -/3 59/1 28/2*3^-4 62/2"), (2, "16/4 20/3 -/5 4/4<"), (2, "0/4 36/4 10/1 -/2 59/1 60/4")]]

LEVEL = dict(K=.92, S=.86, R=.86, f=.8, s=.45)


def groove(part, style, bar, limit, rng):
    ev = []; block, row = bar // 8, (bar + 4 * (bar // 8)) % 8; turn = bar % 4 == 3
    alt = 3 if turn else (bar + bar // 4) % 3
    U = rng.uniform
    def put(at, src, g, p=0., shift=0., key=0.):
        if 0 <= at < limit: ev.append((float(at), src, float(g), float(p), float(shift), float(key)))
    def one(at, name, g, p=0., var=None, shift=0., key=0.):
        put(at, dict(hit=name, var=int(rng.integers(4)) if var is None else var), g * U(.93, 1.07), p, shift, key)
    def kick(at, g=.92, name="kick"): one(at, name, g, 0, None, 0, min(1, g * 1.08))
    def snare(at, g=.86, name="snare", late=.0008): one(at, name, g, -.04, None, late, .4 * g)
    def cut(kit, line, g, layer=0., base=0, skin="snare"):
        sw = .17 if part else PERF[kit % 3]["swing"]
        for at, src, d, n, bend, p, rev in parse(line):
            for i in range(n):
                t = at + d * i / n; u = i / max(n - 1, 1)
                if t >= limit: break
                if n > 1: w = (.62 + .42 * u if bend > 0 else 1.02 - .4 * u) * (1 if i % 2 == 0 or n < 4 else .86)
                else: w = U(.94, 1.04)
                put(t + sw * (t % 2 == 1), dict(chop=kit, index=src, steps=min(d / n + (n == 1) * sw * ((t + d) % 2 - t % 2), limit - t), pitch=base + p + round(bend * u, 2), rev=rev),
                    g * w, .42 * np.sin(3 * u) * (n > 2) * (-1) ** row, 0)
            if not layer or rev or p: continue
            for i in range(int(d) if n == 1 else 1):
                h = PERF[kit % 3]["play"][(src + i) % 64]; t = at + i + sw * ((at + i) % 2)
                if h == "K": kick(t, LEVEL[h] * layer * (1 if (at + i) % 4 == 0 or d > 1 else .86))
                elif h in LEVEL: snare(t, LEVEL[h] * layer * (1 if (at + i) % 8 == 4 else .68), skin, .022 if h == "f" and i == 0 else .0015)
    def hats(steps, g, p=.3, name="hat", swing=0.):
        for s in steps: one(s + swing * (s % 2), name, g * (1.25 if s % 4 == 2 else 1 if s % 2 == 0 else .62), p)

    if part == 0:
        if bar == 0 and style in ("roll", "ride", "tear", "burn"): one(0, "crash", .42, .18)
        if style == "roll":
            cut(1, ROLL[row], .5, 1)
            hats(range(0, 16, 2), .13, -.34)
            if bar % 2: one(14 if turn else 6, "open", .2, -.3)
            if bar >= 4: hats((3, 7, 11, 15), .13, .5, "shaker")
            for s in (2, 6, 10, 14): one(s, "ride", .1, .36, int(rng.integers(3)))
        elif style == "ride":
            cut(0, RIDE[row], .4, 1)
            for s in range(0, 16, 2):
                bell = (bar * 16 + s) % 6 == 0
                one(s, "ride", .27 if bell else .19 * U(.8, 1.1), .36, 3 if bell else int(rng.integers(3)))
            if bar % 2: hats((3, 9, 15), .11, -.45, "shaker")
            if turn: one(14, "open", .22, -.3)
        elif style == "tear":
            kit, line = TEAR[row]; cut(kit, line, .68, .95)
            for s in (2, 6, 10, 14): one(s, "open" if (s + 2 * bar) % 8 == 6 else "hat", .15, -.34)
            for s in (2, 6, 10, 14): one(s, "ride", .1, .36, int(rng.integers(3)))
            if bar % 8 == 4: one(0, "crash", .3, -.25)
        elif style == "burn":
            kit, line = BURN[row]; cut(kit, line, .74, .98, 5 * (kit == 2), "snare2")
            for s in range(0, 16, 4): one(s, "ride", .2, .36, 3 if s == 0 else None); one(s + 2, "open", .16, -.36)
            if bar % 4 == 0 and bar: one(0, "crash", .36, (-1) ** (bar // 4) * .3)
        elif style == "half":
            for s in [(0, 11), (0, 6, 11), (0, 10), (0, 3, 10, 14), (0, 7, 11), (0, 10), (0, 3, 11), (0, 6, 10, 13)][row]: kick(s, .92 if s == 0 else .74)
            snare(8, .92); one(8, "clap", .3, .1, None, .006)
            cut(2, HALF[alt], .42, 0, 5)
            hats(range(2, 16, 4), .15, -.3); one(4 if bar % 2 else 12, "ride", .22, .4, 3)
            if turn: one(14, "tom", .4, -.3, 1); one(15, "tom", .44, .25, 0)
        elif style == "ghosts":
            cut(3 + block % 2, (RIDE if block % 2 == 0 else ROLL)[row], .8)
        elif style == "mark":
            for s in (4, 12): one(s, "rim", .6, -.12)
    else:
        sw = .17
        def clap(at, g=.54, body=.4):
            one(at, "clap", g, .05, None, U(.009, .014), .3 * g); snare(at, body)
        if style == "step":
            for s in [(0, 7), (0, 7, 10), (0, 6, 11), (0, 3, 10, 15), (0, 10), (0, 7, 11), (0, 6, 10), (0, 3, 11)][row]:
                kick(s + sw * (s % 2), .92 if s == 0 else .78)
            clap(4); clap(12)
            hats([s for s in range(16) if s % 4 and not (turn and s in (9, 10, 11))], .17, .3, swing=sw)
            for s in [(2, 10), (6,), (2, 14), (6, 14)][bar % 4]: one(s, "open", .19, .34)
            for s in [(7, 9), (3, 14), (7, 15), (6, 9, 11)][(bar + block) % 4]: one(s + sw * (s % 2), "rim", .27 * U(.7, 1.1), -.38)
            cut(2, ["0/8 8/8", "16/8 24/8", "32/8 8/8", "0/8 52/4 60/4"][alt], .3)
            if bar % 8 == 6: one(11 + sw, "perc", .16, .5, 1)
        elif style == "skip":
            for s in [(0,), (0, 7, 11), (3, 10), (0, 10), (0, 6), (0, 11), (3, 8), (0, 7, 10)][row]: kick(s + sw * (s % 2), .9 if s in (0, 3) else .74)
            for s in [(12,), (4, 12), (12,), (4, 11)][bar % 4]: clap(s + sw * (s % 2), .54 if s != 11 else .42)
            hats([(2, 3, 6, 10), (3, 6, 7, 14), (2, 6, 9, 15), (2, 3, 7)][(bar + block) % 4], .17, .32, swing=sw)
            for s, v in [((7, 0), (9, 1)), ((9, 2),), ((5, 0), (7, 1)), ((14, 3),)][bar % 4]: one(s + sw * (s % 2), "rim", .3, -.4, v)
            cut(2, ["-/5 5/3 -/2 58/1 -/1 12/4", "-/2 18/6 -/3 39/1 28/4", "35/1 -/3 36/3 -/2 59/1 -/1 11/1 12/4", "0/4 4/4 -/3 59/1 -/1 62/1 62/2*3^-5"][bar % 4], .42)
            if bar % 4 == 1: one(10, "perc", .17, .5, 2)
        elif style == "slab":
            for s in [(0, 10), (0, 7), (0, 3, 10), (0, 11, 14), (0, 11), (0, 7, 10), (0,), (0, 3, 14)][row]:
                kick(s + sw * (s % 2), .95 if s == 0 else .74, "kick2")
            clap(8, .72, .85)
            cut(0, ["0/2 -/2 5/3 23/1 4/4 13/2 15/2", "32/2 -/4 38/2 20/4 -/2 46/2", "0/3 7/1 -/2 22/2 4/6 11/1 31/1", "2/2 -/2 5/2 47/1 63/1 36/2 38/2 60/4"][alt], .4, 0, -5)
            hats([(2, 6, 11, 14), (3, 6, 10, 15)][bar % 2], .17, .3, swing=sw)
            one(4, "ride", .26, -.4, 3)
            if turn: one(13 + sw, "tom", .45, .3, 1); one(14, "tom", .5, -.1, 0)
        elif style == "mark":
            for s in (4, 12): clap(s, .32, .16)
        elif style == "dust":
            for s, src, g, p in [((0, 32, .5, 0), (11, 7, .5, .3)), ((8, 4, .5, -.1),), ((3, "rim", .15, -.5), (14, "perc", .1, .5)), ((8, 36, .5, .1), (13, 47, .4, -.3)),
                                 ((0, "ride", .13, .4),), ((8, 20, .5, 0), (11, "rim", .12, .5)), ((6, "perc", .09, -.5),), ((8, 4, .45, .2), (14, 62, .5, -.2))][row]:
                s += sw * (s % 2)
                if isinstance(src, str): one(s, src, g, p, 3 if src == "ride" else None)
                else: put(s, dict(chop=5, index=src, steps=min(3., limit - s), pitch=-2, rev=False), g * U(.85, 1.1), p)
    if style == "fill":
        i = int(rng.integers(4)); kit, line = FILLS[part][i]
        cut(kit, line, (.66, .5)[part], (.95, .85)[part])
        if part == 0 and i == 3:
            for k, s in enumerate((8, 9, 10, 12, 13, 14)): one(s, "tom", .5, .5 - .2 * k, 3 - k // 2)
    elif not ev and style != "dust": raise KeyError((part, style))
    return ev


TEMPO = {(0, "roll"): 158, (0, "ride"): 163, (0, "tear"): 168, (0, "burn"): 173, (0, "half"): 160, (0, "ghosts"): 156,
         (0, "fill"): 168, (1, "step"): 129, (1, "skip"): 125, (1, "slab"): 121, (1, "dust"): 118, (1, "fill"): 127}


def demo(part, style, first=0, bars=4):
    u = 15 / TEMPO[part, style]; out = np.zeros((int((bars * 16 * u + 1.5) * S), 2)); rng = rn("demo", part, style, first)
    for b in range(bars):
        for at, src, g, p, shift, _ in groove(part, style, first + b, 16, rng):
            x = hit(src["hit"], src["var"]) if "hit" in src else chop(src["chop"], src["index"], src["steps"] * u, src["pitch"], src["rev"])
            add(out, pan(x, p), ((b * 16 + at) * u + shift) * S, g)
    return (np.tanh(out * .8) * .8).astype("f")[:int(bars * 16 * u * S)]


def measure(x):
    m = x.mean(1); f, _, Z = ss.stft(m, S, nperseg=4096, noverlap=2048); P = (abs(Z) ** 2).mean(1)
    edges = (25, 60, 150, 400, 1500, 4000, 9000, 17000)
    b = np.array([P[(f >= l) & (f < h)].sum() for l, h in zip(edges, edges[1:])])
    _, _, Y = ss.stft(m, S, nperseg=1024, noverlap=768)
    flux = np.maximum(np.diff(np.log1p(200 * abs(Y)), axis=1), 0).mean(0)
    pk_, _ = ss.find_peaks(flux, height=ss.medfilt(flux, 61) * 1.7 + .004, distance=8)
    crest = 20 * np.log10(abs(x).max() / np.sqrt(np.mean(x ** 2)))
    return "%5.1f on/s  crest %4.1f  " % (len(pk_) / len(x) * S, crest) + " ".join("%6.1f" % v for v in 10 * np.log10(b / b.sum() + 1e-9))


if __name__ == "__main__":
    import sys
    first = int(sys.argv[1]) if len(sys.argv) > 1 else 0
    print(" " * 38 + "sub   bass lowmid   mid  himid   pres    air")
    for part, style in TEMPO:
        x = demo(part, style, first); np.save(f"build/groove_{style if style != 'fill' else f'fill{part}'}.npy", x)
        print(style.ljust(15), measure(x), " %d ev/bar" % np.mean([len(groove(part, style, first + b, 16, rn(b))) for b in range(4)]))
