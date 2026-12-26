"""Real strings and real drums, played so that no recording is heard twice in a row. sounds.py says where they come from."""
import re, subprocess as sp; from functools import lru_cache; from pathlib import Path
import numpy as np; from scipy import signal as ss
import guitar as G                                                       # first: it knows where the engine is
from voices import S, ease, hp, hz, lp, peq
from sounds import HERE as REAL
NOTE = dict(zip("C C# D D# E F F# G G# A A# B".split(), range(12)))

def read(p, ch): return np.frombuffer(sp.run(["ffmpeg", "-v", "error", "-i", str(p), "-ac", str(ch), "-ar", str(S), "-f", "f32le", "-"], capture_output=True, check=True).stdout, "f4").reshape(-1, ch)
def start(x, much): a = abs(x) if x.ndim == 1 else abs(x).max(1); return max(0, int(np.argmax(a > much * a.max())) - 60)

@lru_cache(None)
def takes():
    """{midi: [files]} for the hard strokes, thickest string first when two strings have the note."""
    out = {}
    for p in sorted((REAL / "guitar").glob("bridge_*.wav")):
        n, o, s, soft = re.match(r"bridge_([A-G]#?)(\d)_s(\d)(_soft)?_", p.name).groups()
        if not soft: out.setdefault(NOTE[n] + 12 * (int(o) + 1), []).append(p)
    return out
@lru_cache(None)
def string(p):
    x = read(p, 1)[:, 0]; x = x[start(x, .08):][:int(5 * S)].astype("f8"); x = hp(x, 45, 2); return ss.resample_poly(x / np.sqrt(np.mean(x[2400:12000] ** 2)), 4, 1)

def note(m, dur, how, v, R, last, let=.03):
    """One string, one stroke: a real take, moved to the note, with the picking hand's palm and the fretting hand's release."""
    w = G.words(how); T = takes(); root = min(T, key=lambda r: abs(m - r) + (.5 if r > m else 0)); i = R.choice([q for q in range(len(T[root])) if q != last.get(root)]); last[root] = i; x = string(T[root][i])
    n = int((dur + 5 * let) * S); t = np.arange(n) / S; p = np.full(n, m - root + R.normal(0, .03))
    if w.get("slide") is not None: took = min(.035 + .012 * abs(w["slide"]), dur / 2); p += w["slide"] * (1 - ease(t / took))
    if "~" in w: p += .35 * ease((t - .08) / .15) * np.sin(2 * np.pi * 5.6 * t)
    y = np.interp(np.cumsum(4 * 2 ** (p / 12)), np.arange(len(x)), x, right=0.)
    if "harm" in w:
        k = int(w["harm"] or 4); T0 = S / float(hz(m)); y = sum(np.interp(np.arange(n) + j * T0 / k, np.arange(n), y) for j in range(k)) / k * 2.2
    if "mute" in w:                                                         # the palm: high partials die first, the low thump last
        firm = R.uniform(.85, 1.2); out = 0; rest = y
        for f, d in ((4200, .014), (2000, .026), (900, .042), (380, .062)): top = ss.sosfilt(ss.butter(1, f, "high", fs=S, output="sos"), rest); out = out + top * np.exp(-t / d * firm); rest = rest - top
        y = (out + rest * np.exp(-t / .085 * firm)) * 1.25
    let *= R.uniform(.75, 1.3); e = max(0, int((dur - .004) * S)); g = np.ones(n); g[e:] = np.exp(-(t[e:] - t[e]) / let); dark = lp(y, 1400, 1); b = np.ones(n); b[e:] = np.exp(-(t[e:] - t[e]) / (.6 * let)); y = (dark + (y - dark) * b) * g      # the hand comes off: the top goes first, the rest sinks away
    y[-240:] *= np.linspace(1, 0, 240); return y * v

def strings(notes, step, R, total):
    """Everything one hand plays, as the clean signal off the pickup."""
    out = np.zeros(int((total + .2) * S)); last = {}; notes = sorted(notes, key=lambda q: q[0])
    for i, (a, m, d, how, v) in enumerate(notes):
        nxt = notes[i + 1][0] if i + 1 < len(notes) else a + d + 9; gap = (nxt - a - d) * step; dur = max(.02, (nxt - a if gap < .6 * step else d) * step); let = .016 if "mute" in how else .045 if gap < .05 else .11; up = a % 2 >= .5; ms = sorted(m) if isinstance(m, tuple) else [m]
        for j, q in enumerate(ms):
            c = (len(ms) - 1 - j if up else j) * R.uniform(.0012, .003); at = int(max(0., a * step + .001 + c) * S); y = note(q, dur, how, v * (.8 if j else 1.), R, last, let); y = y[:len(out) - at]; out[at:at + len(y)] += y
    return lp(peq(peq(out, 900, .7, 4.), 5200, 1., -4.), 7500, 1)[:int(total * S)]        # one thin pickup made to sound like a fat one

KIT = dict(kick=("KdrumR", .45, .55), snare=("Snare1", .3, .9), china=("China", .5, 1.8), crash=("CrashL", .5, 2.2), open=("HihatOpen", .5, 1.), ride=("RideRBell", 1., 1.4), tomh=("Tom2", .5, .8), toml=("Tom4", .5, 1.1))
@lru_cache(None)
def pieces(name):
    folder, share, sec = KIT[name]; xs = []
    for p in (REAL / "kit").glob(f"{folder}_*.flac"): x = read(p, 2); x = x[start(x, .3 if name in ('kick', 'snare') else .06):][:int(sec * S)]; xs.append((float(np.sqrt(np.mean(x[:4800] ** 2))), p.name, x))
    xs = sorted(xs, key=lambda q: q[:2])[::-1]; xs = [x for *_, x in xs[:max(3, int(len(xs) * share))]]; out = []
    for x in xs:
        x = x.astype("f8"); w = int(.3 * len(x)); x = x.copy(); x[-w:] *= np.linspace(1, 0, w)[:, None] ** 2
        if name == "kick": x = peq(peq(peq(x, 62, .9, 4.), 380, .8, -8.), 4200, .7, 9.); x = np.tanh(1.8 * x / abs(x).max())
        if name == "snare": x = peq(peq(peq(x, 195, 1., 3.), 600, 1., -3.), 4800, .7, 4.); x = np.tanh(2. * x / abs(x).max())
        out.append((x / abs(x).max()).astype("f4"))
    return out
LAST = {}
def drum(name, v=0):
    xs = pieces(name); R = np.random.default_rng([len(LAST.setdefault(name, [])), len(name), ord(name[0])]); i = int(R.choice([q for q in range(len(xs)) if q not in LAST[name][-1:]])); LAST[name].append(i); return xs[i]
