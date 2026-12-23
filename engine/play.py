"""Players. A Part turns written notes into a performance: timing that leans, loudness that follows the phrase, slides, strums and ringing.

    b = Part(bpm, beats, "guitar", lean=6)            lean: ms behind the beat (negative pushes ahead)
    b.tune("nylon", [(beat, midi, beats[, vel])])     one line, shaped as phrases
    b.chord("piano", beat, midis, beats, vel, strum=25, up=False)
    b.sing([...])                                     the growling singer, whole phrases in one breath
Every number a player adds is drawn from the part's name, so a render is always the same.
"""
import numpy as np
from bank import BANK, note
from pattern import rng
from sing import phrases, sing
from voices import S, ease

HELD = {n for n, (f, *_) in BANK.items() if f in ("held", "shape")} | {"lead_sun", "lead_far", "pulse_lead", "drawbar", "acid", "fuzz_bass", "reese", "sub"}
STRONG = {0.: 1., 2.: .96, 1.: .92, 3.: .92}                        # how hard each beat of the bar leans


def bend(x, by, ms):
    """Start `by` semitones away and arrive within about ms."""
    t = np.arange(len(x)) / S; q = np.cumsum(2 ** (by * np.exp(-(t * 1000 / ms * 1.6) ** 1.4) / 12)) - 1; q += -q[0]; i = np.minimum(q.astype(int), len(x) - 2); w = (q - i)[:, None].clip(0, 1); return (x[i] * (1 - w) + x[i + 1] * w).astype("f4")


class Part:
    def __init__(self, bpm, beats, name, lean=0., loose=4., swing=.5):
        """loose: ms of wander in the timing. swing: where the second sixteenth of each pair falls, .5 is straight, .66 a triplet."""
        self.beat = 60 / bpm; self.n = round(beats * self.beat * S); self.a = np.zeros((self.n + 6 * S, 2), "f4"); self.R = rng("part", name); self.lean, self.loose, self.swing = lean, loose, swing
        self.name, self.drift, self.take, self.log = name, 0., 0, []

    def sec(self, beat):
        k = np.floor(beat * 2 + 1e-6); r = beat * 2 - k; s = self.swing; return (k + (r * 2 * s if r <= .5 else s + (r - .5) * 2 * (1 - s))) / 2 * self.beat

    def when(self, beat):
        """A player's error carries over: late on one note means still a little late on the next."""
        self.drift = .6 * self.drift + self.R.normal(0, self.loose * .8); return max(0, self.sec(beat) + (self.lean + self.drift) / 1000)

    def put(self, sec, x, g=1., pan=0.):
        i = round(sec * S); x = np.asarray(x); x = x if x.ndim == 2 else np.stack([x, x], 1); x = x[:max(0, len(self.a) - i)]; self.a[i:i + len(x)] += x * g * np.sqrt([1 - pan, 1 + pan])

    def shape(self, ev, vel):
        """Loudness: up toward the top of each phrase, a little more on strong beats and long notes, softer on quick notes between."""
        out = []; run = []
        def close():
            if not run: return
            hi = max(e[1] for e in run); lo = min(e[1] for e in run); n = len(run)
            for i, e in enumerate(run):
                arc = .88 + .12 * np.sin(np.pi * min(1, (i + 1) / n * .9)); rise = .93 + .07 * (e[1] - lo) / max(1, hi - lo); on = STRONG.get(round(e[0] % 4, 3), .86 if e[0] % .5 == 0 else .78)
                v = e[3] if len(e) > 3 else 1.; out.append((*e[:3], float(np.clip(vel * v * arc * rise * (on + .08 * min(1, e[2])) * self.R.normal(1, .035), .08, 1))))
            run.clear()
        for e in sorted(ev):
            if run and e[0] - run[-1][0] - run[-1][2] > .9: close()
            run.append(e)
        close(); return out

    def tune(self, inst, ev, vel=.85, gain=1., pan=0., var=0, slide=0., ring=None, wide=0.):
        """slide: chance a small step is slid into. ring: let notes sound on this many beats past their end. wide: spread low to high across the ears."""
        ev = self.shape(ev, vel); held = inst in HELD; was = None
        for i, (b, m, d, v) in enumerate(ev):
            t = self.when(b); L = d * self.beat; touch = was is not None and b - was[0] - was[2] < .06; v_ = var(i, b, v) if callable(var) else var
            if held and i + 1 < len(ev) and ev[i + 1][0] - b - d < .06: L += .035                       # joined notes overlap a hair
            x = note(inst, m, L + (ring or 0) * self.beat, v, v_, self.take % 5); self.take += 1
            if touch and 0 < abs(m - was[1]) <= 5 and self.R.random() < slide:
                x = bend(x, float(np.clip(was[1] - m, -3, 3)), 55 + 25 * d)
            if held and touch: x = x * (1 - .35 * np.exp(-np.arange(len(x)) / S / .02))[:, None]       # and the second one does not start over
            self.put(t, x, gain, float(np.clip(pan + wide * (m - 64) / 24, -.9, .9))); self.log.append((b, m, d, inst)); was = (b, m, d)

    def chord(self, inst, b, ms, d, vel=.7, gain=1., strum=14., up=False, pan=0., wide=.5, var=0, ring=0.):
        """strum: ms from first string to last. The hand speeds up as it goes, and the last string lands hardest going down."""
        ms = sorted(ms, reverse=up); t = self.when(b); k = len(ms)
        for i, m in enumerate(ms):
            u = i / max(1, k - 1); v = float(np.clip(vel * (.88 + .12 * (u if not up else 1 - u)) * self.R.normal(1, .04), .08, 1)); late = strum / 1000 * u ** .85 * self.R.uniform(.9, 1.1)
            self.put(t + late, note(inst, m, max(.05, (d + ring) * self.beat - late), v, var, self.take % 5), gain / k ** .35, float(np.clip(pan + wide * (2 * (i if not up else k - 1 - i) / max(1, k - 1) - 1), -.9, .9))); self.take += 1; self.log.append((b, m, d, inst))

    def sing(self, ev, vel=.9, gain=1., mood=(.1, .03, .1, 0), pan=0.):
        ev = [(self.when(b), m, d * self.beat, v, mood) for b, m, d, v in self.shape(ev, vel)]
        for i, ph in enumerate(phrases(ev)): t, y, _ = sing(ph, int(self.R.integers(1 << 30))); self.put(t, y, gain * .5, pan)
        self.log += [(t / self.beat, m, d / self.beat, "lean") for t, m, d, *_ in ev]


def clashes(parts, over=.2):
    """Half steps, and half steps an octave apart, between parts that last longer than `over` beats: (beat, part, midi, part, midi)."""
    N = [(b, m, d, p.name) for p in parts for b, m, d, _ in p.log]; out = []
    for i, (b, m, d, p) in enumerate(N):
        for c, n, e, q in N[i + 1:]:
            if p != q and abs(m - n) in (1, 13) and min(b + d, c + e) - max(b, c) > over: out.append((round(float(max(b, c)), 2), p, m, q, n))
    return sorted(set(out))
