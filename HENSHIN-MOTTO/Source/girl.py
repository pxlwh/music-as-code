"""Her voice, evened out. The released version has a private singer; without it a stand in from voice.py sings the same notes and words."""
import os, subprocess as sp, sys; from functools import lru_cache
import numpy as np
from scipy import signal as ss
from scipy.ndimage import maximum_filter1d, uniform_filter1d
import amps as AM; from band import NOW
from romaji import spell as romaji; from voices import S, hp, lp, peq
if os.environ.get("SINGER"): sys.path.insert(0, os.environ["SINGER"]); from singer import sing, phones
else:
    from voice import FLITE, sing
    @lru_cache(None)
    def phones(word): return tuple(p for p in sp.check_output([FLITE, "-voice", "slt", "-ps", "-t", word, "none"], text=True).split() if p != "pau")
POP = dict(glide=.07, scoop=1.2, vib=.4, breath=1.1, flat=.25, bright=1.9); MOUTH = dict(tight=.8, wide=0., sharp=0.)
OWN = dict(ja=dict(sung=2, flow=True, crisp=0., clear=1.7, mouth=MOUTH), en=dict(sung=True, flow=False, crisp=.6, clear=.6, mouth=MOUTH))      # OWN only means something to the private singer


def cap(x):
    """Hold back any s or t that jumps out."""
    h = ss.sosfilt(ss.butter(2, 2800, "high", fs=S, output="sos"), x); e = maximum_filter1d(abs(h), 145); v = np.sqrt((x[abs(x) > .02] ** 2).mean()); return (x * uniform_filter1d(np.minimum(1, 2.2 * v / np.maximum(e, 1e-6)), 97)).astype("f4")

STYLE = dict(sing=dict(glide=.03, scoop=.6, vib=.35, breath=.9, bright=2.2, flat=.25, growl=.35), scream=dict(glide=.02, scoop=0., vib=0., bright=2.2, talk=1.), growl=dict(glide=.02, scoop=0., vib=0., bright=1.8, talk=2.))
def english(text): p = list(phones(text)); return " ".join(p[:-1] + ["pau", p[-1], "hh"]) if p[-1] in ("k", "p") else " ".join(p)
def raw(line, take, **st):
    """line: (language, words, [(sixteenth, midi, sixteenths)], kind). Its first beat lands 1.4 s after second 0."""
    l, w, ns, kind = line; u = 15 / NOW["bpm"]; q = [(1.4 + a * u, m, d * u * .97) for a, m, d in ns]
    t, x = sing(w, q, spell=romaji(w) if l == "ja" else english(w), **{**POP, **STYLE[kind], **st, **OWN[l], "other": take}); return t, cap(x)

# ---- the loud ones
def press(x, amount=.8):
    """Shouting has no quiet parts."""
    v = np.sqrt(lp(x ** 2, 14, 1).clip(1e-9)); return x * (np.maximum(v, .04 * v.max()) / v.max()) ** -amount
def drive(x, g): return (ss.resample_poly(np.tanh(g * ss.resample_poly(x / np.percentile(abs(x), 99.5), 4, 1) + .15) - np.tanh(.15), 1, 4)[:len(x)])
def edge(x, rate, depth, seed):
    """The rasp of a strong voice: fast and shallow, never every other cycle (that is a sore throat)."""
    R = np.random.default_rng(seed); w = ss.lfilter(*ss.butter(1, 30, fs=S), R.standard_normal(len(x))); p = 2 * np.pi * np.cumsum(rate * (1 + .15 * w / w.std())) / S; low = lp(x, 500, 1); return low + (x - low) * (1 - depth * (.5 + .5 * np.sin(p)))
def rage(line, take, seed=0, head=1.):
    """The scream: a healthy shout at full power, through a guitar amp, with some of the plain shout under it."""
    up = line[3] == "scream"; t0, x = raw(line, take, cents=0 if up else 500, head=head * 1.03, glide=.05, scoop=3.5, vib=0., breath=.25, bright=2.8, flat=.7, alive=.5, talk=2.5, seed=seed); n = len(x); clean = hp(press(x.astype("f8")), 260, 2)
    fit = lambda y: np.r_[y, np.zeros(max(0, n - len(y)))][:n]; one = lambda y: y / np.percentile(abs(y), 99.5); shout = one(lp(peq(peq(drive(edge(clean, 118, .55, seed + 1), 2.5), 1400, .8, 4.), 3200, .8, 4.), 9000, 1))
    a = AM.amp(one(peq(clean, 1500, .7, 4.)) * .12, "5152ts").astype("f8"); a = fit(ss.oaconvolve(a, AM.speaker("even"))); gate = np.clip(np.sqrt(lp(clean ** 2, 25, 1).clip(0)) / clean.std() / .25, 0, 1)
    return t0, one(one(peq(a, 3000, .8, 4.)) * gate + .55 * shout).astype("f4")
def torn(x, seed=0, rate=95., size=1., drive=4., clean=.0):
    """The mouth of x with torn cords behind it. rate: how fast they rattle (Hz: 60 is a growl, 130 a shriek). size: over 1 a smaller throat."""
    R = np.random.default_rng(seed); n = len(x); W, h = 1024, 256
    slow = ss.lfilter(*ss.butter(1, 5, fs=S), R.standard_normal(n)); slow /= slow.std() + 1e-9; fast = ss.lfilter(*ss.butter(1, 60, fs=S), R.standard_normal(n)); fast /= fast.std() + 1e-9
    ph = np.cumsum(rate * (1 + .07 * slow + .22 * fast).clip(.4, 2)) / S; bump = np.exp(-3.2 * (ph % 1)); bump *= (1 + .35 * np.sin(np.pi * np.floor(ph) + .3)) * (.8 + .4 * R.random(int(ph[-1]) + 2)[ph.astype(int)])
    cords = np.r_[0, np.diff(np.floor(ph))] * 9; buzz = ss.lfilter(*ss.butter(1, 5000, fs=S), cords); car = R.standard_normal(n) * (.12 + bump) + .8 * buzz; high = sum(np.sin(2 * np.pi * k * np.cumsum(rate * 5.03 * (1 + .012 * slow + .05 * fast)) / S) / k for k in (1, 2, 3)); car += .5 * high * (.3 + bump)
    f, _, X = ss.stft(x, S, nperseg=W, noverlap=W - h); _, _, C = ss.stft(car, S, nperseg=W, noverlap=W - h); g = np.exp(-.5 * (np.arange(-14, 15) / 5.) ** 2); g /= g.sum(); sm = lambda A: np.sqrt(np.apply_along_axis(lambda c: np.convolve(np.pad(c, 14, "reflect"), g, "valid"), 0, np.abs(A) ** 2) + 1e-14)
    env = sm(X); at = np.arange(len(f)) / size; env = np.stack([np.interp(at, np.arange(len(f)), c) for c in env.T], 1); loud = np.sqrt((env ** 2).sum(0)); env = env / (loud + 1e-9) * (loud / loud.max()) ** .55 * (loud > .004 * loud.max())
    tilt = 10 ** (np.interp(f, [0, 250, 700, 1500, 3200, 6000, 10000, 24000], [-14, -8, 0, 4, 9, 6, 0, -20]) / 20); y = ss.istft(C / sm(C) * env * tilt[:, None], S, nperseg=W, noverlap=W - h)[1]; y = np.r_[y, np.zeros(n)][:n]
    y = y / (np.percentile(abs(y), 99) + 1e-9); y = ss.resample_poly(np.tanh(drive * ss.resample_poly(y, 4, 1) + .2) - np.tanh(.2), 1, 4)[:n]; y = lp(hp(y, 170, 2), 9500, 2)
    if clean: q = np.tanh(3 * x / np.percentile(abs(x), 99.5)); y = y + clean * q * y.std() / q.std()
    return (y / np.percentile(abs(y), 99.5)).astype("f4")
def monster(line, take): t, x = raw(line, take, seed=3); return t, torn(x, 21, 68, .84, 5.) + .55 * torn(x, 30, 104, .95, 4.)      # what hides under the pretty English lines
def put(p, at, x, g, pan=0.): c = max(0, int(-at * S)); p.put(max(0, at), x[c:], g, pan)
def crowd(p, words, notes, hits, R, sec):
    """Eight of her, all different sizes, shouting together."""
    for i in range(8):
        t, x = raw(("ja", words, notes, "scream"), i, head=float(R.uniform(.86, 1.12)), cents=float(R.uniform(-250, 200)), seed=i, growl=.6, talk=3.); x = x / abs(x).max(); x = x + .5 * torn(x, i, 100, 1.)
        for b, a in hits: p.put(max(0, sec(b, a) - 1.4 + t + R.normal(0, .012)), x.astype("f4"), .5, -.9 + 1.8 * i / 7)
def job(q):
    line, take, soft, how, s = q
    if how == "monster": return monster(line, take)
    if line[3] != "sing": return rage(line, take, (7 + s) if s else 0, 1 + .04 * s)
    return raw(line, take, **(dict(cents=11 * s, seed=5 + s, head=1 + .03 * s) if s else {}), **(dict(growl=0., breath=1.6, bright=1.7, vib=.3) if soft else {}))
def perform(pool, song, rough, lines, takes, words, soft, sec, double, quiet_double, under):
    """words: [(name, bar)]. soft: is (name, bar) sung quietly?"""
    F = lambda l: (l[0], l[1], tuple(map(tuple, l[2])), l[3]); need = []
    for k, b in words:
        l = F(lines[k]); need += [(l, takes.get(k, 0), l[3] == "sing" and soft(k, b), "", s) for s in (0, -1, 1)] + ([(l, takes.get(k, 0), False, "monster", 0)] if l[0] == "en" and l[3] == "sing" else [])
    need = sorted(set(need)); got = dict(zip(need, pool.map(job, need, 1)))
    for k, b in words:
        l = F(lines[k]); n = takes.get(k, 0); at = sec(b) - 1.4; q = l[3] == "sing" and soft(k, b); part, g, g2, d = (song, .8 if q else 1., quiet_double if q else double, (.012, .005)) if l[3] == "sing" else (rough, 1., .4, (.013, .008))
        t, x = got[l, n, q, "", 0]; put(part, at + t, x, g)
        for s in (-1, 1): t, y = got[l, n, q, "", s]; put(part, at + t + d[0] + d[1] * s, y, g2, (.85) * s)
        if l[0] == "en" and l[3] == "sing": t, y = got[l, n, False, "monster", 0]; put(rough, at + t, y, under)
