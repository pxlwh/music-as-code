"""DIZZY, the spinning, and the real things that answer her: a camera, a cork, a jewel, a phone."""
import numpy as np; from voices import S, hp, lp


def wobble(x, cents, rate):
    """A bent record: the pitch leans up and down by `cents`, `rate` times a second."""
    n = len(x); t = np.arange(n) / S; d = cents / 100 * np.log(2) / 12 / (2 * np.pi * rate) * S; q = np.clip(np.arange(n) + d * np.sin(2 * np.pi * rate * t), 0, n - 1); return np.stack([np.interp(q, np.arange(n), x[:, c]) for c in (0, 1)], 1).astype("f4")
def orbit(x, period, depth=.85, phase=0.):
    """The whole part walks around your head once every `period` seconds, a little duller behind you."""
    t = np.arange(len(x)) / S; a = 2 * np.pi * (t / period + phase); p = depth * np.sin(a); back = (.5 - .5 * np.cos(a))[:, None] * .6; m = x.mean(1, keepdims=True); y = .35 * x + .65 * m; y = y * (1 - back) + lp(y, 2200, 1) * back; return (y * np.sqrt(np.stack([1 - p, 1 + p], 1))).astype("f4")
def shutter(R):
    """A film camera: mirror up, curtain, mirror down, then the flash pops and whines as it charges again."""
    n = int(.5 * S); t = np.arange(n) / S; y = np.zeros((n, 2))
    for at_, g, f, d in ((0., 1., 2600, .006), (.012, .7, 4200, .004), (.062, .9, 1900, .008), (.074, .6, 3500, .005)):
        i = int(at_ * S); q = t[:n - i]; body = sum(np.sin(2 * np.pi * f * k * q + k) * np.exp(-q / (d / k ** .5)) for k in (1, 1.53, 2.31)); y[i:] += g * (.5 * body[:, None] + 1.3 * hp(R.standard_normal((n - i, 2)), 1500, 2) * np.exp(-q / d)[:, None])
    i = int(.02 * S); q = t[:n - i]; y[i:] += .55 * hp(lp(R.standard_normal((n - i, 2)), 9000, 2), 900, 2) * (np.exp(-q / .035) * np.minimum(1, q / .002))[:, None]      # the pop
    w = np.sin(2 * np.pi * np.cumsum(3200 + 3800 * (1 - np.exp(-t / .25))) / S) * np.minimum(1, t / .1) * np.minimum(1, (t[-1] - t) / .15) * .05; y = np.tanh(5 * y / abs(y).max()) / 1.6; return (y + w[:, None]).astype("f4")
def cork(R):
    """Champagne: a hollow pop that jumps up, then the fizz climbing over the rim."""
    n = int(.75 * S); t = np.arange(n) / S; z = R.standard_normal((n, 2)); f = 330 + 620 * (1 - np.exp(-t / .012)); y = (1.5 * np.sin(2 * np.pi * np.cumsum(f) / S) * np.exp(-t / .028))[:, None] + .9 * hp(z, 1200, 2) * np.exp(-t / .005)[:, None]
    q = np.maximum(t - .05, 0); y += .30 * hp(z, 4200, 2) * ((t > .05) * np.minimum(1, q / .03) * np.exp(-q / .2))[:, None]
    for _ in range(34): i = int(R.uniform(.09, .68) * S); m = min(n - i, 500); f = R.uniform(2500, 7000); p = R.uniform(-.7, .7); y[i:i + m] += R.uniform(.04, .12) * (np.sin(2 * np.pi * f * t[:m]) * np.exp(-t[:m] / .003))[:, None] * np.sqrt([1 - p, 1 + p])
    return (np.tanh(2.5 * y / abs(y).max()) / 1.5).astype("f4")
def bling(T):
    """Light catching a jewel: three tiny bells running up the chord, the last one left to shimmer."""
    n = int(.9 * S); t = np.arange(n) / S; y = np.zeros((n, 2))
    for j, (m, g, d) in enumerate(((T[0] + 36, .5, .07), (T[2] + 36, .6, .09), (T[0] + 48, 1., .26))):
        i = int(j * .045 * S); q = t[:n - i]; f = 440 * 2 ** ((m - 69) / 12)
        for k, a, c in ((1, 1., 1.), (1.004, .6, .9), (2.76, .3, .4), (5.4, .12, .2)):
            if f * k < 16000: y[i:] += (g * a * np.sin(2 * np.pi * f * k * q) * np.exp(-q / (d * c)) * np.minimum(1, q / .001))[:, None] * (1 + .35 * np.sin(2 * np.pi * 9 * q[:, None] + np.array([0, np.pi])))
    return (y / abs(y).max() / 1.5 * np.minimum(1, (t[-1] - t) / .05)[:, None]).astype("f4")
def ring(T):
    """One ring of a phone: two high notes of the chord trading places very fast, through a speaker the size of a coin."""
    n = int(.36 * S); t = np.arange(n) / S; which = (t * 22).astype(int) % 2; f = np.where(which == 0, 440 * 2 ** ((T[1] + 24 - 69) / 12), 440 * 2 ** ((T[2] + 24 - 69) / 12)); p = 2 * np.pi * np.cumsum(f) / S
    y = np.sin(p) + .35 * np.sin(2 * p) + .25 * np.sin(3 * p); y = np.tanh(1.6 * y) * np.minimum(1, t / .004) * np.minimum(1, (t[-1] - t) / .06) * (.6 + .4 * np.exp(-((t * 22) % 1) * 2)); return (lp(hp(y, 700, 2), 7500, 2) / 1.5).astype("f4")
