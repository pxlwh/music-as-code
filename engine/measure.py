"""Measure recordings of real plucked and struck instruments, so real.py can build the same sound from sines and noise.

python measure.py FOLDER        reads FOLDER/{harp,marimba,upright,guitar,vibes,bass}, writes measured.json
For every note: each partial's pitch, and its loudness over time as a sum of up to three fades; then what is left once
the partials are gone, the knock and scrape, as fades in eight bands. No audio is kept. The recordings are VSCO 2 CE (public
domain) and the University of Iowa Musical Instrument Samples (free for any use).
"""
import json, re, subprocess as sp, sys
from multiprocessing import Pool
from pathlib import Path
import numpy as np
from scipy import optimize, signal as ss

S = 48000
FADES = np.geomspace(.012, 14, 22)                       # seconds to fall by e
BANDS = np.geomspace(90, 16000, 9)
SEMI = dict(C=0, D=2, E=4, F=5, G=7, A=9, B=11)
hz = lambda m: 440 * 2 ** ((m - 69) / 12)
def midi(s): m = re.fullmatch(r"([A-G])([s#b]?)(-?\d)", s); return 12 + SEMI[m[1]] + (m[2] in ("s", "#")) - (m[2] == "b" and m[2] != "") + 12 * int(m[3])
def load(p): return np.frombuffer(sp.check_output(["ffmpeg", "-v", "error", "-i", str(p), "-f", "f32le", "-ar", str(S), "-ac", "1", "-"]), "f4").astype(float)


def start(x):
    """First sample of the note: where the level has come up to a twentieth of its peak."""
    e = np.sqrt(ss.sosfiltfilt(ss.butter(2, 300, fs=S, output="sos"), x ** 2).clip(0)); return max(0, int(np.argmax(e > .05 * e.max())) - 96)


def split(x, n):
    """Starts of n notes played one after another: cut at the n - 1 quietest moments at least four seconds apart."""
    e = np.log(np.sqrt(np.add.reduceat(x ** 2, np.arange(0, len(x), 2400)) / 2400) + 1e-7); out = []
    for i in np.argsort(e):
        if 80 < i < len(e) - 80 and all(abs(i - k) > 80 for k in out): out.append(i)
        if len(out) == n - 1: break
    return [0] + [(i + 1) * 2400 for i in sorted(out)]


def tune(x, f):
    """The real pitch, within 70 cents of where it should be."""
    y = x[int(.05 * S):int(1.2 * S)]; N = 1 << 19; F = abs(np.fft.rfft(y * np.hanning(len(y)), N)); c = np.arange(-70, 70.5, .5); s = 0
    for h in (1, 2, 3): s = s + np.log(F[(h * f * 2 ** (c / 1200) * N / S).astype(int)] + 1e-3 * F.max())
    return f * 2 ** (c[np.argmax(s)] / 1200)


def fit(e, t):
    """An envelope as a sum of fades, none of them negative."""
    w = 1 / (e + .02 * e.max() + 1e-9); a, _ = optimize.nnls(np.exp(-t[:, None] / FADES) * w[:, None], e * w); return a


def peaks(x, f, bars):
    N = 1 << 18; y = x[int(.004 * S):int((.3 if bars else .7) * S)]; F = abs(np.fft.rfft(y * np.hanning(len(y)), N)); fr = np.arange(len(F)) * S / N
    if not bars:                                         # a string: near multiples, stretching as they go up
        out, B = [], 0.
        for h in range(1, 45):
            g = h * f * np.sqrt(1 + B * h * h)
            if g > 15000: break
            w = max(4, min(.3 * f, .012 * g)); i, j = int((g - w) * N / S), int((g + w) * N / S); k = i + F[i:j + 1].argmax(); p = fr[k]; near = np.median(F[int((g - .5 * f) * N / S):int((g + .5 * f) * N / S)])
            if F[k] < 5 * near: p = g
            elif h > 3: B = .7 * B + .3 * max(0, ((p / h / f) ** 2 - 1) / h / h)
            out.append(p)
        return out, B
    k, q = ss.find_peaks(F, height=F.max() * 10 ** (-55 / 20), distance=int(.6 * f * N / S)); k = k[fr[k] > .7 * f]; k = k[np.argsort(-F[k])][:14]; p = sorted(fr[k]); i = int(np.argmin(abs(np.array(p) - f))); p[i] = f
    return p, 0.


def note(job):
    kind, m, x, sec = job; bars = kind in ("marimba", "vibes"); x = ss.sosfilt(ss.butter(4, .6 * hz(m), "highpass", fs=S, output="sos"), x); x = x[start(x):][:int(sec * S)]; x = x / abs(x).max(); f = tune(x, hz(m)); P, B = peaks(x, f, bars); t = np.arange(len(x)) / S; rest = x.copy(); parts = []
    ti = np.unique(np.r_[np.arange(.004, .3, .004), np.geomspace(.3, len(x) / S - .1, 60)]); floor = 0
    for i_, p in enumerate(P, 1):
        bw = min(70, .33 * f); z = ss.sosfiltfilt(ss.butter(2, bw, fs=S, output="sos"), np.pad(x, (4800, 0)) * np.exp(-2j * np.pi * p * np.r_[np.arange(-4800, 0) / S, t]))[4800:] * 2
        i = (ti * S).astype(int); e = abs(z[i]); tail = np.median(abs(z[-S // 4:])); a = fit(np.sqrt(np.maximum(e ** 2 - tail ** 2, 0)), ti); rest -= np.real(z * np.exp(2j * np.pi * p * t))
        if a.sum() > 1e-4: parts.append([round(p / f, 5), [[round(float(a[k]), 5), round(float(FADES[k]), 4)] for k in np.argsort(-a)[:3] if a[k] > .02 * a.sum()], i_])
    knock = []; tn = np.arange(.002, .4, .004)
    for lo, hi in zip(BANDS, BANDS[1:]):
        e = np.sqrt(ss.sosfiltfilt(ss.butter(2, 120, fs=S, output="sos"), ss.sosfilt(ss.butter(2, (lo, hi), "bandpass", fs=S, output="sos"), rest[:S]) ** 2).clip(0)); a = fit((e[(tn * S).astype(int)] - np.median(e[S // 2:])).clip(0), tn); a[FADES > .5] = 0
        knock.append([[round(float(a[k]), 5), round(float(FADES[k]), 4)] for k in np.argsort(-a)[:2] if a[k] > 1e-4])
    return kind, dict(midi=m, cents=round(1200 * np.log2(f / hz(m)), 1), stiff=B, parts=parts, knock=knock, left=round(10 * np.log10((rest ** 2).sum() / (x ** 2).sum()), 1))


def jobs(root):
    for p in sorted((root / "harp").glob("*.wav")): yield "harp", midi(p.stem.split("_")[1]) + 0, load(p), 9
    for p in sorted((root / "marimba").glob("*.wav")): yield "marimba", midi(p.stem.split("_")[3]) + 0, load(p), 4
    for p in sorted((root / "upright").glob("*_mf_*.wav")): yield "upright", midi(p.stem.split("_")[1]), load(p), 12
    for k in ("vibes", "bass"):
        for p in sorted((root / k).glob("*.aif")): yield k, midi(p.stem), load(p), 9
    for p in sorted((root / "guitar").glob("*.aif")):
        a = re.fullmatch(r"([A-G]b?\d)([A-G]b?\d)?", p.stem.split(".")[1]); lo = midi(a[1]); hi = midi(a[2]) if a[2] else lo; x = load(p); on = split(x, hi - lo + 1)
        for i, m in enumerate(range(lo, hi + 1)):
            if i % 3 == 1 or hi == lo: yield "guitar", m, x[on[i]:(on + [len(x)])[i + 1] - 2000], 9


def octave(j):
    """Libraries disagree on which C is C4: listen, and move the label to the octave that is really there."""
    k, m, x, sec = j; y = x[start(x):][int(.03 * S):int(.8 * S)]; F = abs(np.fft.rfft(y * np.hanning(len(y)), 1 << 18)); at = lambda f: F[int(f * 2 ** (-60 / 1200) * (1 << 18) / S):int(f * 2 ** (60 / 1200) * (1 << 18) / S) + 2].max(initial=0)
    if k in ("marimba", "vibes"): return max((-12, 0, 12, 24), key=lambda o: at(hz(m + o)))
    s = {o: sum(np.log(at(hz(m + o) * h) + 1e-3 * F.max()) for h in (1, 2, 3, 5)) for o in (-12, 0, 12, 24)}; return max(s, key=s.get)


if __name__ == "__main__":
    J = list(jobs(Path(sys.argv[1]))); from collections import Counter, defaultdict; up = defaultdict(Counter)
    for j in J: up[j[0]][octave(j)] += 1
    print({k: dict(v) for k, v in up.items()}); J = [(k, m + up[k].most_common(1)[0][0], x, s) for k, m, x, s in J]; out = defaultdict(list)
    with Pool(4) as pool:
        for k, r in pool.imap(note, J): out[k].append(r); print(f"{k:8} {r['midi']:4} {r['cents']:6} cents  stiff {r['stiff']:.1e}  {len(r['parts']):2} partials  left over {r['left']} dB")
    (Path(__file__).parent / "measured.json").write_text(json.dumps({k: sorted(v, key=lambda r: r["midi"]) for k, v in ((k, [r for r in v if r["left"] < -7]) for k, v in out.items())}, separators=(",", ":")))
