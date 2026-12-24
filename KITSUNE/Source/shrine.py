"""Shrine instruments, all made from math. Each returns stereo at 48 kHz."""
import numpy as np; from functools import lru_cache; from scipy import signal as ss
from voices import S, bp, ease, hp, hz, lp, peq, tm
two = lambda x: np.stack([x, x], 1) if x.ndim == 1 else x
def rng(*k): import zlib; return np.random.default_rng(zlib.crc32(repr(k).encode()))
def pk(x): return (x / (abs(x).max() + 1e-9)).astype("f4")
@lru_cache(256)
def sho(m, d, take=0):
    """Mouth organ: a free reed, buzzy and even, that swells with the breath."""
    R = rng("sho", m, take); t = tm(d + .5); f = float(hz(m)) * (1 + R.normal(0, .0008)); w = 2 * np.pi * np.cumsum(f * (1 + .0006 * np.sin(2 * np.pi * 4.7 * t + R.uniform(0, 6)))) / S
    x = sum(np.stack([np.sin(k * w + p), np.sin(k * w * 1.0004 + p + .4)], 1) * g for k, g, p in [(k, k ** -.75 * (1.5 if k in (2, 3, 5) else 1) * (k * f < 15000), R.uniform(0, 6)) for k in range(1, 15)]); e = ease(t / min(.9, d * .45)) ** 1.3 * ease((d + .45 - t) / .5); return pk(hp(x, 300, 1) * e[:, None])
@lru_cache(256)
def hichiriki(m, d, slide=-2., take=0, dirt=0.):
    """Small double reed, nasal and loud, that leans up into its notes and shakes at the end of long ones."""
    R = rng("hichi", m, take); t = tm(d + .06); b = slide * np.exp(-(t / .055) ** 1.3) + .28 * np.sin(2 * np.pi * 5.6 * t) * ease((t - .16) / .25) + .05 * ss.lfilter([.002], [1, -.998], R.standard_normal(len(t))) * 20
    f = hz(m + b); w = 2 * np.pi * np.cumsum(f) / S; x = np.zeros(len(t))
    for k in range(1, 26): h = float(hz(m)) * k; x += np.sin(k * w) * (h < 17000) * (.25 + np.exp(-((h - 1150) / 420) ** 2) * 1.6 + np.exp(-((h - 2700) / 650) ** 2) * 1.1) / k ** .45
    x += .5 * bp(R.standard_normal(len(t)), 1800, 6500) * (.35 + np.exp(-t / .03)); x *= ease(t / .02) * ease((d + .05 - t) / .06) * (1 + .12 * np.sin(2 * np.pi * 5.6 * t + 1)); x = pk(x); return two(pk(np.tanh(x * (1 + dirt * 9))))
def _string(f, n, R, damp, bright, at):
    q = S / f - .5; k = int(q); w = q - k; e = R.standard_normal(k + 2); e = lp(np.r_[e, e, e], bright, 1)[k + 2:2 * k + 4]; e = e - np.roll(e, int(at * k)); x = np.zeros(n); x[:len(e)] = e; a = np.zeros(k + 3); a[0] = 1; g = damp ** (1 / f); a[k] -= g * (1 - w) / 2; a[k + 1] -= g / 2; a[k + 2] -= g * w / 2; return ss.lfilter([1], a, x)
@lru_cache(256)
def shamisen(m, d=.5, take=0, hard=1.):
    """Three strings over a skin: the plectrum slaps the drum head as it plucks, and the string rattles on the neck."""
    R = rng("sham", m, take); n = int((d + .1) * S); t = np.arange(n) / S; x = pk(_string(float(hz(m)) * (1 + R.normal(0, .001)), n, R, .02, 9000, .11)); buzz = hp(np.tanh(9 * x), 1800, 1) * np.exp(-t / .22) * .35
    slap = bp(R.standard_normal(n), 300, 2600) * np.exp(-t / .009) * 1.1 + np.sin(2 * np.pi * (230 * t - 7 * np.exp(-t / .02) * .1)) * np.exp(-t / .03) * .7; x = x * .8 + buzz + hard * slap * .55; x = peq(two(x), 900, 1.1, 5.); return pk(x * (ease((d + .08 - t) / .07) * np.exp(-t / .5))[:, None])
@lru_cache(256)
def koto(m, d=2., take=0, press=0.):
    """Long silk string on a hollow board. press: semitones the left hand bends it after the pluck."""
    R = rng("koto", m, take); n = int((d + .2) * S); t = np.arange(n) / S; f = float(hz(m)); x = pk(_string(f, n, R, .30, 5200, .2)) + .25 * pk(_string(f * 1.0016, n, R, .34, 3000, .3))
    if press: q = np.cumsum(2 ** (press / 12 * ease((t - .12) / .09) * (1 - .6 * ease((t - .4) / .15)))); x = np.interp(q, np.arange(n), x)
    x += bp(R.standard_normal(n), 900, 5000) * np.exp(-t / .004) * .4; return pk(peq(two(x), 420, .9, 3.) * ease((d + .15 - t) / .2)[:, None])
@lru_cache(64)
def suzu(take=0, d=1.1, shake=1.):
    """A handle of small bells, shaken once: dozens of tiny hits, each its own pitch."""
    R = rng("suzu", take); n = int(d * S); x = np.zeros((n, 2)); F = np.exp(R.uniform(np.log(3100), np.log(9800), 15))
    for _ in range(int(46 * shake)):
        i = int(abs(R.normal(0, .085)) * S); f = F[R.integers(15)]; m = min(n - i, int(.55 * S)); t = np.arange(m) / S; p = R.uniform(-.7, .7); x[i:i + m] += (np.sin(2 * np.pi * f * t) + .5 * np.sin(2 * np.pi * f * 1.483 * t + 1))[:, None] * np.exp(-t / R.uniform(.05, .2))[:, None] * R.uniform(.2, 1) * np.sqrt([1 - p, 1 + p])
    return pk(x)
@lru_cache(64)
def odaiko(take=0, f=58., d=1.8):
    """The drum as big as a person: a skin that drops as it settles, a stick, and the hall behind it."""
    R = rng("oda", take); t = tm(d); q = f * (1 + .45 * np.exp(-t / .028) + .03 * np.exp(-t / .3)); w = 2 * np.pi * np.cumsum(q) / S; x = np.sin(w) * np.exp(-t / .55) + sum(g * np.sin(w * r + R.uniform(0, 6)) * np.exp(-t / c) for r, g, c in ((1.59, .45, .22), (2.14, .32, .15), (2.65, .2, .1), (3.5, .14, .06)))
    x = two(x) + bp(R.standard_normal((len(t), 2)), 250, 3200) * np.exp(-t / .008)[:, None] * .7 + lp(R.standard_normal((len(t), 2)), 420) * (np.exp(-t / .3) * ease(t / .03))[:, None] * .35; return pk(np.tanh(1.7 * x) * ease((d - t) / .2)[:, None])
@lru_cache(64)
def clapper(take=0):
    """Two blocks of oak struck together."""
    R = rng("hyo", take); t = tm(.3); x = sum(g * np.sin(2 * np.pi * f * R.uniform(.995, 1.005) * t) * np.exp(-t / c) for f, g, c in ((1240, 1., .035), (2130, .8, .022), (3380, .5, .012), (5200, .3, .006))); return pk(two(x) + bp(R.standard_normal((len(t), 2)), 1500, 9000) * np.exp(-t / .002)[:, None] * .8)
@lru_cache(64)
def gabber(m, d, take=0, drive=1.):
    """A kick pushed until its tail screams, tuned to the song."""
    t = tm(d); f = float(hz(m)); w = 2 * np.pi * np.cumsum(f * (1 + 7 * np.exp(-t / .011) + 1.6 * np.exp(-t / .045))) / S; x = np.sin(w) * np.exp(-t / (d * .9)); x = np.tanh(9 * drive * x + .25); x = peq(two(x), 480, .8, 9.); x = np.tanh(2.6 * x); x = lp(x, 6500, 1) * .8 + .5 * two(np.sin(w)) + two(bp(rng("g", take).standard_normal(len(t)), 1500, 8000) * np.exp(-t / .004)) * .5; return pk(x * (ease(t / .001) * ease((d - t) / .02))[:, None])
def _slow(R, n, rate, sm=1):
    """Wander: smooth noise that changes about `rate` times a second, spread 1."""
    k = max(4, int(n / S * rate) + 4); return np.interp(np.arange(n) / S * rate, np.arange(k + 2), ss.lfilter([.6], [1, -.6], R.standard_normal(k + 2)))
@lru_cache(64)
def breath(ev, kind="reed", take=0):
    """A whole phrase in one breath. ev: ((second, midi, seconds), ...). Nothing restarts between notes: the lips slide the pitch, the
    tone thins and thickens with the air, every overtone wavers on its own, and the breath is heard. kind reed (hichiriki) or bamboo (shakuhachi)."""
    R = rng("breath", ev, kind, take); reed = kind == "reed"; end = ev[-1][0] + ev[-1][2]; n = int((end + .25) * S); t = np.arange(n) / S; C = 48; tc = t[::C]; pit = np.zeros(len(tc)); amp = np.zeros(len(tc)); tongue = np.zeros(len(tc)); was = ev[0][1] - (2.6 if reed else 1.2); last = -9.
    for i, (a, m, d) in enumerate(ev):
        k = tc >= a; u = tc[k] - a; far = abs(m - was); T = R.uniform(.045, .075) * (1 + .12 * far) * (1.5 if i == 0 else 1); g = 1 - np.exp(-(u / T) ** 1.6); over = R.uniform(.1, .3) * np.exp(-((u - 2.3 * T) / (1.2 * T)) ** 2)      # slides in, goes a little past, settles
        pit[k] = was + (m - was) * g + np.sign(m - was + 1e-6) * over; long = ease((u - .22) / .4) * (d > .4)
        rate = R.uniform(4.6, 5.4); w = 2 * np.pi * np.cumsum(rate + .5 * ease(u / 1.2) + .25 * np.interp(u, np.linspace(0, 6, 40), R.standard_normal(40))) * C / S; pit[k] += (.26 if reed else .2) * long * np.sin(w); amp[k] = (.86 + .14 * np.sin(w + .9) * long) * (1 + .1 * np.sin(np.pi * np.clip(u / d, 0, 1)))
        if d > .75: dip = R.uniform(.5, .62) * d; pit[k] -= (.9 if reed else .6) * np.exp(-((u - dip) / .06) ** 2); amp[k] *= 1 - .2 * np.exp(-((u - dip) / .07) ** 2)      # leaning out of a long note and back
        if a > last + .03 or R.random() < .45: tongue[k] += np.exp(-u / (.028 if reed else .05)); amp[k] *= 1 - (.55 if i else 0) * np.exp(-((u - .006) / .016) ** 2)
        was = m; last = a + d
    gate = ease((tc - ev[0][0]) / (.05 if reed else .11)) * ease((end + .1 - tc) / .16); pit -= 1.4 * ease((tc - end + .04) / .16)
    f_ = lambda x: np.interp(t, tc, x); amp = f_(amp * gate) * (1 + .07 * _slow(R, n, 9)); m_ = f_(pit) + .06 * _slow(R, n, 2.5) + .025 * _slow(R, n, 38); f = np.asarray(hz(m_)); ph = 2 * np.pi * np.cumsum(f) / S; press = np.clip(amp, 0, 1.3)
    G = np.linspace(0, 16000, 65); bumps = np.interp(G, G[::3], R.normal(0, 3.2 if reed else 2., len(G[::3])))                # the pipe itself: uneven, and it stays put while the notes move through it
    if reed: body = lambda q: 10 ** (np.interp(q, G, bumps) / 20) * (.10 + .9 * np.exp(-((q - 950) / 420) ** 2) + .42 * np.exp(-((q - 2350) / 600) ** 2) + .22 * np.exp(-((q - 3900) / 900) ** 2)); top = 22
    else: body = lambda q: 10 ** (np.interp(q, G, bumps) / 20) * np.exp(-q / 1500); top = 9
    x = np.zeros(n)
    for k in range(1, top + 1):
        q = f * k; own = np.exp(.22 * _slow(R, n, 6) + .10 * _slow(R, n, 30)); g = body(q) * press ** (1 + .16 * (k - 1)) * own * (q < 15000)
        g = g * ((1. if k % 2 else .72) if reed else {1: 1., 2: .55, 3: .5}.get(k, .3)); x += np.sin(k * ph + R.uniform(0, 6) + .05 * k ** .5 * _slow(R, n, 14)) * g
    x /= np.sqrt((x[press > .4] ** 2).mean()); air = R.standard_normal(n); puff = .45 + .55 * np.clip(np.sin(ph), 0, 1); tg = f_(tongue)
    if reed: z = bp(air, 1400, 7500, 1) * puff * (.10 * press + .5 * tg) + bp(air, 500, 1300, 1) * .10 * press
    else: z = (bp(air, 700, 3600, 1) * .85 + bp(air, 3600, 9000, 1) * .3) * puff * (press * (1 + .3 * _slow(R, n, 7)) + 1.8 * tg) + bp(air, 250, 800, 1) * .15 * press
    x = x + z * gate_(t, ev[0][0], end); y = two(x); r = R.standard_normal((int(.9 * S), 2)); r *= np.exp(-np.arange(len(r)) / S / .19)[:, None]; r = lp(hp(r, 300, 1), 5200, 1); r /= np.sqrt((r ** 2).sum(0)); wet = ss.fftconvolve(y, r, axes=0)[:n]; pre = int(.012 * S); wet = np.r_[np.zeros((pre, 2)), wet[:-pre]]
    return pk(lp(y + .3 * wet, 11000, 1))
def gate_(t, a, b): return ease((t - a + .02) / .04) * ease((b + .12 - t) / .16)
