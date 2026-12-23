"""The growling singer. One throat for a whole phrase, so notes slide into each other.

sing(phrase, seed) -> (start, stereo, distance). phrase: [(sec, midi, seconds, vel, (distance 0-1, slide in s, air 0-1, 0)), ...]
"""
import numpy as np
from voices import S, HOP, ease, harm, hz, move, noise, phase, up, wander

HISS, REF, JOIN = 1., 2.9, .35            # raw level that just starts to saturate; a longer gap is a new breath


def phrases(ev):
    out = []
    for e in ev:
        if out and e[0] - out[-1][-1][0] - out[-1][-1][2] < JOIN: out[-1].append(e)
        else: out.append([e])
    return out


def sing(ev, seed, growl_=.12, before=None):
    """ev: [(sec, midi, seconds, vel, mood)], one phrase. Returns (start sec, stereo sound, distance per sample). before: a pitch to slide in from."""
    t0 = ev[0][0]; last_rel = .9 if ev[-1][2] > 4 else .045 + .09 * ev[-1][4][2]
    n = round((ev[-1][0] - t0 + ev[-1][2] + 9 * last_rel) * S); nb = n // HOP + 2; tb = np.arange(nb) * HOP / S; Q = np.random.default_rng(seed)
    pit, vol, mouth, growl = np.zeros((4, nb)); step = np.zeros((4, nb)); mean = np.mean([m for _, m, *_ in ev])
    for i, (a, m, d, v, (dist, glide, air, _)) in enumerate(ev):
        a -= t0; k0 = int(np.ceil(a / HOP * S - 1e-6)); q = tb[k0:] - a; h = np.minimum(q, d); end = i == len(ev) - 1
        start = pit[k0] if i else before or m - 2                 # slide from wherever the voice really is, or scoop up into a first note
        leap = abs(m - start); start -= .7 * (i > 0 and leap < .5)   # a repeated note is leaned into, or the two would be one
        g = min(glide * (1.5 if leap > 4 else 1), .16 * d)
        long = ease((d - .9) / 1.2); rel = last_rel if end else .045
        wide = (.12 + .07 * v) * ease((q - .35 - .15 * long) / .4) * (1 + .35 * long * ease((q - 1) / 1.5))
        pit[k0:] = m + (start - m) * np.exp(-(q / g) ** 1.3) + wide * np.sin(2 * np.pi * (5.1 - .5 * air) * q)
        if end and d < 2 and glide > .018: pit[k0:] -= 1.6 * ease((q - d) / (6 * rel))              # it lets go downward, after the written note is over
        top = 1 + .025 * np.clip(m - mean, -5, 5); swell = 1 + .42 * long * np.sin(np.pi * np.clip(h / d, 0, 1) ** 1.3)
        e = v ** 1.5 * (.75 if d > 4 else 1) * top * ease(h / (.018 + .035 * air)) * (.72 + .28 * np.exp(-h / .12)) * swell * np.exp(-np.maximum(q - d, 0) / rel)
        vol[k0:] = np.maximum(e, vol[k0:] * np.exp(-q / .02))
        old = np.exp(-q / .012) if i else 0
        new = ease(q / .16) * (1 - (.45 - .3 * long) * ease((q - .45) / .8)) * (.62 + .38 * v)
        mouth[k0:] = new + (mouth[k0:] - new) * old
        growl[k0:] = (ease(q / .008) * np.exp(-q / .09) * (.4 + .6 * v) + .12) * np.clip(d / .4, 0, 1) ** 2 * np.clip((96 - m) / 20, 0, 1)      # short and high notes stay clean, or the octave below wins
        step[:, k0:] = np.array([v, air, dist, 0])[:, None]
    w = np.hanning(33); vel, air, dist, _ = np.stack([np.convolve(np.pad(s, 16, "edge"), w / w.sum(), "valid") for s in step])
    f = up(hz(pit + .04 * wander(Q, n, 2)[0]), n); H = 28; h = np.arange(1, H + 1)[:, None]; fh = h * hz(pit); lift = 1 + .18 * ease((mean - 65) / 6)
    F1, F2, F3 = 400 + 420 * mouth, 900 + 650 * mouth, 2700 + 200 * mouth; bri = .85 + .4 * ease((mean - 62) / 8)
    form = .22 + sum(g / (1 + ((fh - c * lift) / b) ** 2) for c, b, g in ((F1, 170, 1.), (F2, 230, .85 * bri), (F3, 420, .55 * bri)))
    amp = form * h ** -(.32 + .8 * (1 - vel)) * vol * (1 - .3 * air) * np.clip((12500 - fh) / 1500, 0, 1) / (1 + (fh / 6500) ** 4)
    out = np.zeros((n, 2), "f4"); p = phase(f)
    for side, c, g in ((0, 0, 1.), (-.8, -7, .38), (.8, 8, .38)):
        q = p * 2 ** (c / 1200); q = q + growl_ * up(growl, n) * np.sin(np.pi * q); harm(out, q, g * amp, np.zeros(H), side)
    z = noise(Q, n, 2); hiss = up(vol * (.02 + .16 * np.clip(growl - .12, 0, 1) + .22 * air), n)
    out += HISS * move(z, up(F2 * 1.6, n), 1.5, 1) * hiss[:, None]
    out = np.tanh(1.1 * out / REF) * .7; w = int(.02 * S); out[-w:] *= np.linspace(1, 0, w)[:, None]
    return t0, out.astype("f4"), up(dist, n)
