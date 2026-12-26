"""Can a synth scream? Four throats at once.
zigzag   the Miku way: sung soft and breathy, the pitch thrown up and down some 60 times a second, crushed flat, then an amp
stack    the other Miku way: three of her, 3 semitones apart, each through a flanger, then torn
throat   no voice left, only the mouth: cords that never repeat (a chaotic map) and false folds slapping shut on top, behind her vowels
demon    all of it at once
blend    what the song uses: zigzag in front, the demon behind it"""
import numpy as np, amps as AM, girl; from scipy import signal as ss; from band import NOW, S, hp, lp, peq
one_ = lambda y: y / (np.percentile(abs(y), 99.5) + 1e-9)
def sung(w, e, zigzag=(0., 0., 0), take=0, shift=0, **st):
    q = dict(breath=2.2, glide=.03, scoop=2.5, vib=0., bright=2.6, flat=.8, alive=.6, talk=0., head=1.08) | st; t, x = girl.raw(("ja", w, [(a, m + shift, d) for a, m, d in e], "sing"), take, growl=0., zigzag=zigzag, **q); return t, x.astype("f8")
def crush(x, floor=.02): v = np.sqrt(lp(x ** 2, 20, 1).clip(1e-12)); g = np.clip(v / v.max() / floor, 0, 1) ** 1.5; return x / np.maximum(v, floor * v.max()) * g      # a whisper and a shout come out the same size
def tear(x, g, bias=.25): x = one_(x); return ss.resample_poly(np.tanh(g * ss.resample_poly(x, 4, 1) + bias) - np.tanh(bias), 1, 4)[:len(x)]
def through(x, name="5152ts", box="even", push=.12): y = ss.oaconvolve(AM.amp((one_(x) * push).astype("f4"), name).astype("f8"), AM.speaker(box))[:len(x)]; return one_(np.r_[y, np.zeros(len(x) - len(y))])
def shape(x): return one_(lp(peq(peq(peq(hp(x, 260, 2), 480, .8, -4.), 1300, .7, 4.), 3000, .8, 5.), 10000, 2))      # the scream lives between 1 and 4 kHz
def flanger(x, rate, lo, hi, back, seed):
    n = len(x); t = np.arange(n) / S; d = (lo + (hi - lo) * (.5 + .5 * np.sin(2 * np.pi * rate * t + seed))) * S / 1000; y = x.copy(); i = np.arange(n); z = x
    for k in range(1, 6): z = back * np.interp(i - d, i, z, left=0.); y = y + z
    return y
def zigzag(w, e, s=0): t, x = sung(w, e, (7., 62., 3 + s), s % 3, cents=9 * s, seed=s, head=1.08 + .04 * s); return t, shape(.8 * through(crush(x)) + .5 * tear(crush(x), 4))
def stack(w, e, s=0):
    out = 0; T = 0
    for k, up in enumerate((0, 3, -3)): T, x = sung(w, e, (.9, 30., 9 + k), (k + s) % 3, up, seed=k + 5 * s, head=1.06 + .03 * s); y = tear(flanger(crush(x), 5.5 + 1.3 * k, .6, 2.6, .72, k + s), 5); y = np.pad(y, (0, max(0, 0 if np.isscalar(out) else len(out) - len(y)))); out = y if np.isscalar(out) else out + y[:len(out)] * (.8 if k else 1)
    return T, shape(through(out, push=.1) + .4 * tear(out, 3))
def cords(n, f, R, slap=92.):
    """f: how fast the cords beat (Hz). Each beat's size comes from the one before by a map that never settles; on top the false folds slap shut at their own ragged pace."""
    w = lambda c: (lambda q: q / q.std())(ss.lfilter(*ss.butter(1, c, fs=S), R.standard_normal(n))); ph = np.cumsum(f * 2 ** (.05 * w(4) + .10 * w(90))) / S; m = int(ph[-1]) + 2; a = np.empty(m); a[0] = .37
    for i in range(1, m): a[i] = 3.93 * a[i - 1] * (1 - a[i - 1])
    beat = a[ph.astype(int)]; u = ph % 1; pulse = np.diff(np.r_[0, np.exp(-5 * u) * beat]); q = np.cumsum(slap * np.clip(1 + .25 * w(9) + .3 * w(60), .4, 2)) / S; fold = np.exp(-2.6 * (q % 1)) * (.6 + .4 * R.random(int(q[-1]) + 2)[q.astype(int)])
    air = hp(R.standard_normal(n), 400, 1); return (pulse / pulse.std() * .8 + air * (.25 + beat * .75) * .9) * (.18 + fold)
def mouth(x, car, size=1., open_=1.):
    """car spoken by the mouth of x. size over 1: shorter throat, brighter vowels, a scream; under 1: a growl."""
    n = len(x); f, _, X = ss.stft(x, S, nperseg=1024, noverlap=768); _, _, C = ss.stft(car, S, nperseg=1024, noverlap=768); g = np.exp(-.5 * (np.arange(-14, 15) / 5.) ** 2); g /= g.sum(); sm = lambda A: np.sqrt(ss.oaconvolve(np.pad(np.abs(A) ** 2, ((14, 14), (0, 0)), "reflect"), g[:, None], "valid", axes=0).clip(0) + 1e-14)
    env = sm(X); env = np.stack([np.interp(np.arange(len(f)) / size, np.arange(len(f)), c) for c in env.T], 1); loud = np.sqrt((env ** 2).sum(0)); env = (env / (loud + 1e-9)) ** open_ * (loud / loud.max()) ** .35 * (loud > .006 * loud.max()); wide = C / sm(C.mean(1, keepdims=True) * 0 + np.sqrt((np.abs(C) ** 2).mean(1, keepdims=True)))      # keeps the slaps, only levels the colour
    return np.r_[ss.istft(wide * env, S, nperseg=1024, noverlap=768)[1], np.zeros(n)][:n]
def throat(w, e, s=0, size=1.1, f=560., slap=92., g=3.):
    u16 = 15 / NOW["bpm"]; t, x = sung(w, e, take=s % 3, seed=s); n = len(x); c = np.arange(n) / S + t; pitch = np.full(n, 1.)
    for a, m, d in e: o = (c >= 1.4 + a * u16) & (c < 1.4 + (a + d) * u16); u = (c[o] - 1.4 - a * u16) / (d * u16); pitch[o] = 2 ** ((m - 74 + 1.5 * np.minimum(1, u * 6) - (6 * np.clip(u - .72, 0, 1) / .28 if d > 8 else 0)) / 12)      # pushes up into the note, falls off the end
    y = mouth(x, cords(n, f * lp(pitch, 20, 1).clip(.3), np.random.default_rng(40 + s), slap), size, 1.15); return t, shape(tear(y, g) + .35 * through(y, push=.08))
def demon(w, e, s=0):
    parts = [(throat(w, e, s), 1.), (zigzag(w, e, s), .55), (stack(w, e, s), .4), (throat(w, tuple((a, m - 7, d) for a, m, d in e), s + 5, .82, 240., 66., 4.), .5)]; t0 = min(t for (t, _), _ in parts); n = max(int((t - t0) * S) + len(x) for (t, x), _ in parts); y = np.zeros(n)
    for (t, x), g in parts: i = int((t - t0) * S); y[i:i + len(x)] += x * g
    return t0, one_(y)
def blend(w, e, s=0):
    (t, x), (u, y) = zigzag(w, e, s), demon(w, e, s); t0 = min(t, u); i, j = int((t - t0) * S), int((u - t0) * S); z = np.zeros(max(i + len(x), j + len(y))); z[i:i + len(x)] += x; z[j:j + len(y)] += .8 * y; return t0, one_(z)
