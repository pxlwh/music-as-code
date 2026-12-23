"""The low end of CONTINUE?: jumpstyle and hardstyle kicks and basses, 150 BPM. One step is a sixteenth, .1 s.

    from lowend import jump, hard, reverse, place
    place(part_kicks, part_bass, jump(["E", "E", "C", "D"]), bar=8, hits=HITS)
Everything is mono (1-D float32, peak about .9) and tuned: a kick's pitch drop is a whole number of turns, so its tail sits exactly on
the phase of its own note, and a bass told how long `after` the kick it starts joins the same wave instead of fighting it.
Notes are MIDI numbers or names ("E", "F#"). root() puts any of them in 28..39, E1 to D#2, where a kick has weight.
"""
import sys; from collections import namedtuple; from functools import lru_cache; from pathlib import Path
sys.path[:0] = [str(Path(__file__).resolve().parents[2] / "engine")]; sys.dont_write_bytecode = True
import numpy as np
from scipy import signal as ss
from voices import S, ease, hp, hz, lp, move, sin
BPM = 150; U = 60 / BPM / 4; K = 4                                          # the voices run at K times the rate, so filters below take f / K
NAMES = {n: i for i, n in enumerate("C C# D D# E F F# G G# A A# B".split())}
# kicks, bass: [(start in steps, audio, gain)]. notes: [(beat, midi, beats)] for clashes(). hits: [(start in steps, amount)] for ducking
Bars = namedtuple("Bars", "kicks bass notes", defaults=((), ())); Bars.hits = property(lambda s: [(a, min(1., g)) for a, _, g in s.kicks])


def root(m): m = NAMES[m] if isinstance(m, str) else m; return 28 + (m - 28) % 12
def _t(d): return np.arange(round(d * S) * K) / S / K
def _n(x): return x / (abs(x).max() + 1e-9)
def _r(x): return x / (np.sqrt((x[len(x) // 4:] ** 2).mean()) + 1e-9)     # by its body, not by the spike at the front
def _out(x, d, top, rel, atk=.0004):
    """Back to 48 kHz, scaled, starting and ending on zero."""
    x = ss.resample_poly(x, 1, K)[:round(d * S)]; t = np.arange(len(x)) / S; x = hp(x, 22, 1)
    return (top * _n(x * ease(t / atk) * ease((t[-1] - t) / rel))).astype("f4")
def _tear(x, f, drive, body, teeth, scream, fc):
    """Three layers from one torn wave: body to 900 Hz, teeth above, and a resonance that sweeps at fc, torn again. drive is in Hz: how
    high the edges stay sharp, the same on every note. The note itself comes back clean
    afterwards. The minus and the .09 turn in the kicks line the first two overtones up with it, so they add instead of cancelling."""
    x = np.tanh(drive / f * (x + .24)); b = _r(lp(hp(x, 1.55 * f / K, 4), 900 / K, 2)); z = np.tanh(4 * _r(hp(x, 260 / K, 2))); w = np.tanh(1.8 * _r(move(z, fc / K, 3.5, 1) + 0.3 * move(z, 1.9 * fc / K, 4, 1)))
    return -lp(np.tanh(.6 * (body * b - teeth * _r(hp(z, 500 / K, 3)) - scream * _r(hp(w, 400 / K, 2)))) / .6, 9500 / K, 3)

# ---- kicks
@lru_cache(64)
def kick_jump(m="E", d=.19, dirt=1.):
    """Short and hard: a snap, a fast drop, a square little body on the note, then out of the way before the offbeat."""
    f = float(hz(root(m))); t = _t(d); p = f * t + 3 * (1 - np.exp(-t / .016)) + 2 * (1 - np.exp(-t / .0022)); s = sin(p)
    low = np.tanh(1.8 * (s + .3 * sin(2 * p + .09))) * (.62 + .38 * np.exp(-t / .05)); y = _tear(s, f, 4500, .75, .35, .3, 1500 + 2600 * np.exp(-t / .03))
    return _out(np.tanh(.95 * (1.1 * low + dirt * y * (.42 + .5 * np.exp(-t / .035)))), d, .92, .05)


@lru_cache(64)
def kick_hard(m="E", d=.385, scream=1., click=1.):
    """The full one: click, punch, then a tail torn up until it screams on the note. Longer d holds the scream."""
    f = float(hz(root(m))); t = _t(d); p = f * t + 4 * (1 - np.exp(-t / .024)) + 3 * (1 - np.exp(-t / .0016)); s = sin(p); u = t / max(t[-1], .3)
    low = np.tanh(1.7 * (s + .3 * sin(2 * p + .09))) * (.62 + .38 * np.exp(-t / .07))
    y = _tear(s, f, 9000, .75, .4, .36 * scream, 800 + 1500 * np.sin(np.pi * np.clip(u * .85 + .12, 0, 1)) ** 2 + 2500 * np.exp(-t / .02))
    dip = 1 - .4 * np.exp(-((t - .075) / .03) ** 2)                          # the punch lets go for a moment before the scream arrives
    snap = click * .5 * sin(2600 * t + 1.5 * (1 - np.exp(-t / .001))) * np.exp(-t / .0022)
    return _out(np.tanh(.72 * (1.1 * low + y * dip * (.9 + .2 * np.exp(-t / .02)) + snap)), d, .92, .03)


# ---- basses
def _bass(m, d, after, blip, fc, drive, amp, grit):
    f = float(hz(m)); t = _t(d); p = f * (t + after) + blip * (1 - np.exp(-t / .011)); s = sin(p)
    if f < 60: under, thick = .8, .68 * sin(2 * p) + .52 * sin(3 * p) + .38 * sin(4 * p) + .26 * sin(5 * p) + .16 * sin(6 * p)
    else: under, thick = .95, .55 * sin(2 * p) + .38 * sin(3 * p) + .22 * sin(4 * p)
    x = np.tanh(drive / f * (s + .5 * sin(2 * p + .1) + .35 * sin(3 * p) + .2)); x = hp(x, 4 * f / K, 2); x = np.tanh(2.6 * _n(move(x, fc(t) / K, 1.6, 0) + .5 * move(x, 1.7 * fc(t) / K, 3, 1)))
    x = x + 1.6 * hp(x, 1100 / K, 1); x = _r(lp(hp(x, max(180, 3 * f) / K, 3), 7500 / K, 2)); return np.tanh(.75 * (under * s + thick) + .34 * grit * x) * amp(t)


@lru_cache(256)
def bass_bounce(m="E", d=.17, after=2 * U, grit=1.):
    """The offbeat. A quick drop into the note, open then closing, fat between 45 and 300 Hz. m can go up to 52 for octave jumps."""
    m = root(m) if isinstance(m, str) else m
    return _out(_bass(m, d, after, 1, lambda t: 750 + 3600 * np.exp(-t / .05), 3500, lambda t: .72 + .28 * np.exp(-t / .06), grit), d, .9, .016, .0025)


@lru_cache(256)
def bass_reverse(m="E", d=3 * U, after=U, grit=1.):
    """Swells and opens from behind the kick, loudest just before the next one."""
    m = root(m) if isinstance(m, str) else m
    return _out(_bass(m, d, after, 0, lambda t: 380 + 3800 * (t / t[-1]) ** 1.8, 4500, lambda t: ease(t / .02) * (.3 + .7 * ease(1.3 * t / t[-1])), grit), d, .9, .012, .002)


# ---- patterns
FILLS = dict(double=(0, 4, 8, 10, 12, 14), triplet=(0, 4, 8, 8 + 4 / 3, 8 + 8 / 3, 12, 12 + 4 / 3, 12 + 8 / 3), roll=(0, 4, 8, 10, 12, 13, 14, 15), stop=(0, 4, 8))
def _beats(r): return [*r] if isinstance(r, (list, tuple)) else [r] * 4    # one root for the bar, or four, one for each beat
def _lay(roots, fill, kick, long, bass):
    ks, bs, notes = [], [], []; n = len(roots); at = [(16 * i + a, _beats(r)[int(a // 4)]) for i, r in enumerate(roots) for a in (FILLS[fill] if fill and i == n - 1 else (0, 4, 8, 12))]; ends = [a for a, _ in at[1:]] + [16 * n]
    for (a, r), z in zip(at, ends):
        full = z - a > 3.5; ks.append((a, kick(r, round(min(long, (z - a) * U - .004), 4)), 1. if full else .9)); notes.append((a / 4, root(r), (z - a) / 4))
        if full: bs += [(a + b, x, g) for b, x, g in bass(int(a), r)]
    return Bars(ks, bs, notes)


def jump(roots=("E",), fill=None, busy=0, dirt=1., grit=1.):
    """Jumpstyle: kick on the beat, bass between. busy 1 adds an octave hop on the last offbeat, 2 also a pickup sixteenth on beats 2 and 4."""
    def bass(a, r):
        m = root(r); last = a % 16 == 12; hop = busy and last; out = [(2, bass_bounce(m, .092 if hop or busy > 1 and a % 8 == 4 else .17, 2 * U, grit), 1.)]
        if hop: out.append((3, bass_bounce(m + 12, .088, 3 * U, grit), .85))
        elif busy > 1 and a % 8 == 4: out.append((3, bass_bounce(m, .088, 3 * U, grit), .8))
        return out
    return _lay(roots, fill, lambda r, d: kick_jump(r, d, dirt), .19, bass)


def hard(roots=("E",), fill=None, scream=1.):
    """Hardstyle: the kick's own tail is the bass, so there is no other bass here."""
    return _lay(roots, fill, lambda r, d: kick_hard(r, d, scream), .385, lambda a, r: [])


def reverse(roots=("E",), fill=None, grit=1.):
    """Early hardstyle: a short kick and the bass swelling up behind it into the next one."""
    return _lay(roots, fill, lambda r, d: kick_jump(r, min(d, .13)), .13, lambda a, r: [(1, bass_reverse(root(r), 2.93 * U, U, grit), 1.15)])


def place(kicks, bass, bars, bar=0, hits=None, gain=1.):
    """Put a pattern into two play.Part tracks at a bar of the song, and add (seconds, amount) to hits for mix(kicks=hits)."""
    for part, ev in ((kicks, bars.kicks), (bass, bars.bass)):
        for a, x, g in ev: part.put((bar * 16 + a) * U, x, g * gain)
    kicks.log += [(bar * 4 + b, m, d, "low end") for b, m, d in bars.notes]
    if hits is not None: hits += [((bar * 16 + a) * U, g * min(1, gain)) for a, g in bars.hits]
