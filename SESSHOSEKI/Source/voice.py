"""A robot girl who sings words. Flite speaks a line in a monotone, that is taken apart into mouth shapes, and the
mouth shapes are played back by new vocal cords on exact notes, with a smaller head."""
import os, re, subprocess as sp, sys, tempfile; from functools import lru_cache; from pathlib import Path
import numpy as np
from scipy import signal as ss
from scipy.io import wavfile
from voices import S, ease, hp, hz, lp, peq
NOISE = 1.1
FLITE = os.environ.get("FLITE", "flite"); F0, HOPS, NF = 200., .0025, 1025
VOWEL = set("aa ae ah ao aw ax axr ay eh er ey ih iy ow oy uh uw".split()); HISS = set("s sh ch f th k p t hh".split()); BUZZ = set("z zh jh v dh b d g".split())


@lru_cache(None)
def speak(text, slow=1.5, spell=None):
    """Mouth shapes: 2.5 ms frames of loudness over frequency, and [(phone, start, end)]."""
    with tempfile.TemporaryDirectory() as d:
        log = sp.check_output([FLITE, "-voice", "slt", "-psdur", "--setf", f"int_f0_target_mean={F0}", "--setf", "int_f0_target_stddev=0", "--setf", f"duration_stretch={slow}", *(["-p", spell] if spell else ["-t", text]), f"{d}/a.wav"], text=True)
        r, x = wavfile.read(f"{d}/a.wav")
    ends = [(p, float(e)) for p, e in re.findall(r"(\w+):([\d.]+)", log)]; ph = [(p, a, b) for (p, b), a in zip(ends, [0] + [e for _, e in ends])]
    x = x / 32768.; w = int(3 * r / F0); win = np.hanning(w); n = int(len(x) / r / HOPS); pad = np.pad(x, w)
    fr = np.stack([pad[int(i * HOPS * r) + w - w // 2:][:w] * win for i in range(n)]); P = abs(np.fft.rfft(fr, 2 * (NF - 1))) ** 2 + 1e-12      # three periods, so harmonics blur
    k = max(3, int(F0 / (r / 2 / (NF - 1)))) | 1; P = ss.oaconvolve(P, np.ones((1, k)) / k, "same", axes=1); L = np.log(np.maximum(P, 1e-12))
    c = np.fft.irfft(L, axis=1); q = np.arange(c.shape[1]); q = np.minimum(q, c.shape[1] - q) / r; s = np.sinc(F0 * q) * (1.18 - .18 * np.cos(2 * np.pi * F0 * q) * 1.); c *= s * (q < 1 / F0 * 1.4)
    return np.exp(np.fft.rfft(c, axis=1).real / 2), r, ph


def plan(ph, notes):
    """Line the words up with the notes: each vowel starts on its note, the consonants before it borrow from the note before."""
    v = [i for i, (p, *_) in enumerate(ph) if p in VOWEL]; assert len(v) == len(notes), ([p for p, *_ in ph], len(v), len(notes)); lo = 1 if ph[0][0] == "pau" else 0; hi = len(ph) - (ph[-1][0] == "pau"); T, X = [], []
    lead = sum(b - a for _, a, b in ph[lo:v[0]]); lead = min(lead, .16); src = ph[lo][1]
    for k, i in enumerate(v):
        t, m, d = notes[k]; stop = t + d; j = v[k + 1] if k + 1 < len(v) else hi; cons = [q for q in ph[i + 1:j] if q[0] != "pau"]; need = sum(b - a for _, a, b in cons)
        gap = notes[k + 1][0] - t if k + 1 < len(v) else None
        if k == 0: T += [t - lead]; X += [src]
        T += [t]; X += [ph[i][1]]; nxt = notes[k + 1][0] if gap is not None else stop + min(need, .16); room = min(need, .45 * (nxt - t), .2) if cons else 0
        if gap is not None and nxt - stop > .06: end = min(stop, nxt - room)                    # a rest: finish the vowel, hold still, then the consonants
        else: end = nxt - room
        a, b = ph[i][1:]; T += [min(t + .3 * (b - a), t + .4 * (end - t)), end]; X += [a + .35 * (b - a), b - .12 * (b - a)]
        if cons: T += [nxt - room + 1e-4]; X += [cons[0][1]]
    T += [nxt + .02]; X += [ph[hi - 1][2]]; return np.maximum.accumulate(np.array(T) + 1e-6 * np.arange(len(T))), np.array(X)


def zig(t, depth, rate, seed):
    """Pitch thrown up and down: depth in semitones, rate times a second, never twice the same."""
    if not depth: return 0.
    R = np.random.default_rng(seed); n = int((t[-1] - t[0]) * rate * 2) + 4; at = t[0] + np.cumsum(R.uniform(.55, 1.45, n)) / (2 * rate); return np.interp(t, at, depth * (-1.) ** np.arange(n) * R.uniform(.35, 1., n))


def sing(text, notes, head=1., glide=.012, breath=.5, vib=.25, cents=0., octave=0, rasp=0., seed=0, slow=1.5, talk=0., spell=None, zigzag=(0., 0., 0), **_):
    """notes: [(sec, midi, sec)] one per syllable, or several midi notes in a tuple for one vowel over all of them. spell: the sounds by hand. Returns (first second, mono)."""
    head *= 1.17; E, r, ph = speak(text, slow, spell); T, X = plan(ph, notes); notes = [(a + d * i / len(k), q, d / len(k)) for a, k, d in notes for k in [k if isinstance(k, tuple) else (k,)] for i, q in enumerate(k)]; R = np.random.default_rng(seed + 7); t0 = T[0] - .02; n = int((T[-1] - t0 + .12) * S); t = np.arange(n) / S + t0
    m = np.full(n, float(notes[0][1])); ons = [q[0] for q in notes]
    for (a, k, d), prev in zip(notes[1:], notes): m += (k - prev[1]) * ease((t - a + glide) / (2 * glide))
    for a, k, d in notes:
        u = ((t - a) / d).clip(0, 1); m += talk * (.25 - u ** 1.5) * ((t >= a) & (t < a + d))      # speech falls inside every syllable
        if d > .35: u = t - a - .22; m += vib * np.sin(2 * np.pi * 5.8 * u) * ease(u / .25) * (t < a + d + .05)
    if talk: m = lp(m - m[0], 14, 1) + m[0]
    m[:] -= .5 * np.exp(-np.maximum(t - ons[0], 0) / .03) * (t >= ons[0]); m = m + zig(t, *zigzag); f = 440 * 2 ** ((m + 12 * octave + cents / 100 - 69) / 12); p = np.cumsum(f) / S
    # which part of the speech each moment comes from, at control rate
    H = 120; tc = t[::H]; x = np.interp(tc, T, X, left=X[0], right=X[-1]); fi = np.clip(x / HOPS, 0, len(E) - 1.001); i = fi.astype(int); w = (fi - i)[:, None]; e = E[i] * (1 - w) + E[i + 1] * w
    who = np.array([next((q for q, a, b in ph if a <= z < b), "pau") for z in x]); voiced = np.where(np.isin(who, list(HISS)), 0., np.where(np.isin(who, list(BUZZ)), .75, 1.)) * (who != "pau"); voiced = ss.sosfiltfilt(ss.butter(1, 35, fs=S / H, output="sos"), voiced).clip(0, 1); hiss = np.where(np.isin(who, list(HISS)), 1., np.where(np.isin(who, ["z", "zh", "jh", "v", "dh"]), .6, 0.)); hiss = ss.sosfiltfilt(ss.butter(1, 60, fs=S / H, output="sos"), hiss).clip(0, 1)
    bins = r / 2 / (NF - 1); top = 7600.
    def env(freq):                                                       # mouth shape at a frequency, with a guess above what the speech holds
        g = freq / head; b = np.minimum(g, top) / bins; j = b.astype(int); c = np.arange(len(e)); v = e[c, j] * (1 - (b - j)) + e[c, np.minimum(j + 1, NF - 1)] * (b - j); return v * np.where(g > top, (top / np.maximum(g, 1)) ** 2.5, 1)
    y = np.zeros(n); fc = f[::H]; cc = np.arange(len(tc)) * H; idx = np.arange(n)
    for h in range(1, int(min(110, 15500 / fc.min())) + 1):
        a = env(h * fc) * (h * fc < 15500) * voiced * np.sqrt(fc / F0)
        if a.max() < 1e-5: continue
        y += np.interp(idx, cc, a) * np.sin(2 * np.pi * h * p + 1.7 * np.sin(h * 2.4))                    # scattered phases, less buzzy than a click train
    z = R.standard_normal(n + 1024); win = np.hanning(512); k = len(tc); fr = np.fft.rfft(np.stack([z[q * H:q * H + 512] * win for q in range(k)])); F = np.fft.rfftfreq(512, 1 / S)
    A = np.stack([env(np.full(k, q)) for q in F], 1) * (F > 300); fr = np.fft.irfft(fr * A * (hiss + breath * .1 * voiced)[:, None]) * win; s = np.zeros(n + 1024)
    for q in range(k): s[q * H:q * H + 512] += fr[q]
    y = y + s[256:256 + n] * NOISE
    y = hp(y, 140, 2); y = y + 1.6 * hp(y, 1500, 1); y = peq(peq(peq(y, 560, .7, -5), 3600, .8, 4), 9500, .7, 4); rms = np.sqrt((y ** 2).mean()) + 1e-9; y = y / rms * .13
    if rasp: y = ss.resample_poly(np.tanh((1 + 5 * rasp) * ss.resample_poly(y, 4, 1)), 1, 4)[:n]
    e_ = np.sqrt(lp(y ** 2, 12, 1).clip(1e-9)); y = y * (np.maximum(e_, .015) / .13) ** -.45                 # squeezed flat, like a pop vocal
    return t0, (y * ease((t - t0) / .008) * ease((t[-1] - t) / .03)).astype("f4")
