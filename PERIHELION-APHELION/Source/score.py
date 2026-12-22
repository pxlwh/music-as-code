"""PERIHELION / APHELION: every note, by hand. No audio in here.

The tune (THEME_Q) is an orbit: its notes last 10 6 4 3 2 [2] 2 3 4 6 10 steps, shortest at the
top. The last chorus of I takes six bars to fall into its peak. II plays it upside down, once at
its own speed and then at half. The slingshot in I shrinks whole phrases the same way: 4, 3, 2, 1, 1 bars.

Tune text is Pitch.steps, r is a rest, ! an accent, ~ a slide from below, ^ from above.
"""
import re
import zlib
from functools import lru_cache
from timeline import BARS, TRIPLET

VOICES = "lead_sun lead_far tine dulcimer carrier choir strings brass stab bow bell reese sub organ".split()
STYLES = ("roll ride tear burn half ghosts mark fill".split(), "step skip slab dust mark fill".split())
KINDS = "riser fall impact swell stutter tape dark hush".split()
BASSES = ("reese", "sub", "organ")
LEADS = ("lead_sun", "lead_far")
RANGE = dict(lead_sun=(66, 90), lead_far=(55, 80), tine=(48, 91), dulcimer=(48, 91), carrier=(60, 80),
             choir=(46, 78), strings=(46, 78), brass=(44, 75), stab=(48, 78), bow=(48, 84), bell=(55, 92),
             reese=(25, 54), sub=(25, 49), organ=(27, 58))
SWING = .17                          # added to odd sixteenths in II, carrier excepted; the same as kit.py

PC = dict(C=0, D=2, E=4, F=5, G=7, A=9, B=11)
FLAT, SHARP = "C Db D Eb E F Gb G Ab A Bb B".split(), "C C# D D# E F F# G G# A A# B".split()


def midi(s):
    m = re.fullmatch(r"([A-G])([b#]?)(\d)", s)
    return PC[m[1]] + {"": 0, "b": -1, "#": 1}[m[2]] + 12 * int(m[3]) + 12


def name(m, sharp=False):
    return (SHARP if sharp else FLAT)[m % 12] + str(m // 12 - 1)


# name: bass, then the pad voicing from the bottom. Written to move by step from chord to chord and to
# stay under the lead.
CHORDS = {k: (midi(v.split()[0]), [midi(x) for x in v.split()[1:]]) for k, v in {
    "Dbmaj9": "Db2 F3 Ab3 C4 Eb4", "Dbmaj9#11": "Db2 F3 G3 C4 Eb4", "Eb9/Db": "Db2 F3 G3 Bb3 Eb4",
    "Dbadd9": "Db2 F3 Ab3 Db4 Eb4", "Db_low": "Db1 F3 Ab3 C4 Eb4", "Eb9": "Eb1 F3 G3 Bb3 Db4",
    "Bbm7/F": "F1 F3 Ab3 Bb3 Db4", "Abmaj9": "Ab1 Eb3 G3 Bb3 C4", "Cm7": "C2 Eb3 G3 Bb3 Eb4",
    "Ab6/C": "C2 Eb3 Ab3 C4 F4", "Bbm9": "Bb1 Db3 F3 Ab3 C4", "Bbm11": "Bb1 F3 Ab3 C4 Eb4",
    "Bbm7": "Bb1 F3 Ab3 Db4 F4", "Bbm7no3": "Bb1 F3 Ab3 Bb3 F4", "Fm11": "F1 Eb3 Ab3 Bb3 C4",
    "Fm7/Ab": "Ab1 C3 Eb3 Ab3 C4", "Eb13": "Eb2 Db3 G3 Bb3 C4", "Gbmaj9": "Gb1 Db3 Ab3 Bb3 F4",
    "Gbmaj9#11": "Gb1 F3 Ab3 Bb3 C4", "Ab/Gb": "Gb1 Eb3 Ab3 C4 Eb4", "Ab13sus": "Ab1 Gb3 Bb3 Db4 F4",
    "Ab9sus": "Ab1 Gb3 Bb3 Db4 Eb4", "Ab13": "Ab1 Eb3 Gb3 C4 F4", "Ebm9": "Eb2 Db3 Gb3 Bb3 F4",
    "Ebm7": "Eb2 Db3 Gb3 Bb3 Db4", "Ebm9/Db": "Db2 Eb3 Gb3 Bb3 F4", "Ebm11": "Eb2 Gb3 Ab3 Bb3 F4",
    "Db/F": "F1 Db3 Ab3 Db4 Eb4", "Dbmaj7/F": "F1 Db3 F3 Ab3 C4", "Cbmaj9": "B1 Eb3 Gb3 Bb3 Db4",
    # the sharp side: E lydian and its relatives
    "Emaj9": "E1 G#3 B3 D#4 F#4", "Emaj9#11": "E1 G#3 A#3 D#4 F#4", "F#/E": "E1 G#3 A#3 C#4 F#4",
    "D#m7": "D#2 F#3 A#3 C#4 F#4", "C#m9": "C#2 E3 G#3 B3 D#4", "G#m7": "G#1 D#3 F#3 B3 D#4",
    "G#m11": "G#1 F#3 B3 C#4 D#4", "Amaj9": "A1 E3 G#3 B3 C#4", "Amaj9#11": "A1 E3 G#3 B3 D#4",
    "B/A": "A1 D#3 F#3 B3 D#4", "E/G#": "G#1 E3 G#3 B3 F#4", "F#m11": "F#1 E3 A3 B3 C#4",
    "F#13": "F#1 E3 A#3 C#4 D#4", "E/F#": "F#1 E3 G#3 B3 C#4", "B9sus": "B1 E3 A3 C#4 E4",
    "B9": "B1 D#3 A3 C#4 F#4", "B13sus": "B1 A3 C#4 E4 G#4"}.items()}
SCALES = [{(r + d) % 12 for d in (0, 2, 4, 5, 7, 9, 11)} for r in (1, 8, 6, 4, 11)]


def scale(chord):
    b, v = CHORDS[chord]
    return next(s for s in SCALES if {x % 12 for x in v + [b]} <= s)


def degree(m, n, chord):
    """n scale steps from m, in the scale the chord belongs to."""
    s = scale(chord)
    while n:
        m += 1 if n > 0 else -1
        if m % 12 in s:
            n -= 1 if n > 0 else -1
    return m


def prog(text):
    """'Dbmaj9 Cm7:32' -> [(chord, steps)], one bar unless told otherwise."""
    return [(c.split(":")[0], int((c.split(":") + [16])[1])) for c in text.split()]


def parse(text):
    """-> [(offset, midi, steps, mark)], total"""
    out, t = [], 0
    for tok in text.replace("|", " ").split():
        m = re.fullmatch(r"(r|[A-G][b#]?\d)\.(\d+)([!~^]*)", tok)
        if m[1] != "r":
            out.append((t, midi(m[1]), int(m[2]), m[3]))
        t += int(m[2])
    return out, t


class Part:
    def __init__(self, part):
        self.part, self.n, self.d, self.m, self.h, self.s, self.late = part, [], [], [], [], [], []

    def add(self, step, voice, m, steps, vel, pan=0., var=0):
        j = zlib.crc32(f"{step:.3f}{voice}{m}".encode()) % 1000 / 999 - .5
        self.n.append((float(step), voice, int(m), float(steps),
                       round(min(1., max(.05, vel * (1 + .09 * j))), 3), round(pan, 3), var))

    def sec(self, bar, title, chords):
        self.s.append((bar, title))
        t = bar * 16
        for c, d in prog(chords):
            self.h.append((t, d, c))
            t += d

    def over(self, bar, bars):
        """Chords between two bars, clipped to them."""
        a, b = bar * 16, (bar + bars) * 16
        return [(max(s, a), min(s + d, b) - max(s, a), c) for s, d, c in self.h if s < b and s + d > a]

    def sw(self, t):
        return t + SWING if self.part and t % 2 == 1 else t

    def tune(self, voice, bar, text, vel=.8, pan=0., up=0, hold=.97, var=0):
        ev, total = parse(text)
        assert total % 16 == 0, (bar, total, text)
        lo, hi = min(e[1] for e in ev), max(e[1] for e in ev)
        for i, (t, m, d, mark) in enumerate(ev):
            v = .8 + .14 * (m - lo) / max(1, hi - lo) + (.05 if t % 16 == 0 else 0)
            v += .06 if "!" in mark else 0
            v -= .06 if i == len(ev) - 1 else 0
            k = 1 if "~" in mark else 2 if "^" in mark else var
            a, b = self.sw(bar * 16 + t), self.sw(bar * 16 + t + d)
            self.add(a, voice, m + up, (b - a) * hold, vel * v, pan, k)

    def pad(self, voice, bar, bars, vel=.5, up=0, pick=None, swell=0., tie=64):
        """Chords as held voices. A tone shared by the next chord is held, not struck again."""
        live = {}
        for t, d, c in self.over(bar, bars):
            tones = CHORDS[c][1]
            tones = [tones[i] + up for i in pick or range(len(tones))]
            if up:                                           # nothing a semitone from the pad it doubles
                tones = [x for x in tones if all(abs(x - y) != 1 for y in CHORDS[c][1])]
            for m in [m for m in live if m not in tones or t - live[m][0] >= tie]:
                self._pad(voice, m, *live.pop(m), vel, bar, bars, swell)
            for m in tones:
                live[m] = (live[m][0], t + d) if m in live else (t, t + d)
        for m in list(live):
            self._pad(voice, m, *live.pop(m), vel, bar, bars, swell)

    def _pad(self, voice, m, a, b, vel, bar, bars, swell):
        x = (a / 16 - bar) / bars
        self.add(a, voice, m, b - a, vel * (1 + swell * (x - .5)), .55 * ((m * 7) % 5 / 2 - 1))

    def bass(self, voice, bar, bars, pats, vel=.85, first=0, var=0):
        """Patterns are 'step:length:degree', degree in scale steps over the bass note; a and b
        approach the next bar's bass from the scale step below or above."""
        for i in range(bars):
            t = (bar + i) * 16
            here = self.over(bar + i, 1)
            for tok in pats[(i + first) % len(pats)].split():
                p, d, *g = tok.split(":")
                p, d, g = float(p), float(d), g[0] if g else "0"
                if g in "ab":
                    self.late.append((t + 16, -1 if g == "a" else 1, self.sw(t + p), voice, d * .96, vel * .85))
                    continue
                c = [h for h in here if h[0] <= t + p][-1][2]
                m = degree(CHORDS[c][0], int(g), c)
                # no tritone over the bass note, and no semitone under a tone of the chord
                while g not in "07" and ((m - CHORDS[c][0]) % 12 == 6 or any((x - m) % 12 == 1 for x in CHORDS[c][1])):
                    m = degree(m, 1, c)
                self.add(self.sw(t + p), voice, m, d * .96, vel * (1 if p == 0 else .93 if g == "0" else .85),
                         0, 2 if g == "7" else var)

    def comp(self, voice, bar, bars, pats, vel=.6, up=0, pick=(0, 1, 2, 3), pan=.25):
        """Chord hits: 'step:length ...' per bar, cycling."""
        for i in range(bars):
            t = (bar + i) * 16
            for k, tok in enumerate(pats[i % len(pats)].split()):
                p, d = map(float, tok.split(":"))
                c = [h for h in self.over(bar + i, 1) if h[0] <= t + p][-1][2]
                for j in pick:
                    self.add(self.sw(t + p), voice, CHORDS[c][1][j] + up, d,
                             vel * (1 if k == 0 else .86), pan * (-1) ** (i + k), 2 if k == 0 else 0)

    def arp(self, voice, start, steps, order, rate, vel=.4, up=0, width=.5, swell=0., steps_long=None):
        """Walks the chord tones (stacked in octaves) in an order that never lines up with the bar."""
        i, t = 0, 0.
        while t < steps - 1e-6:
            c = [h for h in self.h if h[0] <= start + t + 1e-6][-1][2]
            v = CHORDS[c][1]
            o = order[i % len(order)]
            m = v[o % len(v)] + 12 * (o // len(v)) + up
            a = 1 if (start + t) % 8 == 0 else .72 + .1 * (i % 3 == 0)
            self.add(self.sw(start + t), voice, m, steps_long or rate * .92,
                     vel * a * (1 + swell * (t / steps - .5)), width * (-1) ** i * (.4 + .6 * (i % 5) / 4))
            i, t = i + 1, t + rate

    def carrier(self, bar, bars, sets, rate, v0=.5, v1=None):
        """Groups of four, always. One set of four pitches per bar."""
        v1 = v0 if v1 is None else v1
        n = round(bars * 16 / rate)
        for i in range(n):
            t = i * rate
            q = CARRIER[sets[int((t + 1e-6) // 16) % len(sets)]]
            self.add(bar * 16 + t, "carrier", q[i % 4], rate * .9,
                     (v0 + (v1 - v0) * i / n) * (1, .78, .86, .72)[i % 4], (-.18, .3, .1, -.32)[i % 4])

    def beat(self, bar, text, g0=1., g1=None):
        """'roll*7 fill/10': styles, repeats, and the step the last of them stops at. - is no drums."""
        rows = []
        for tok in text.split():
            m = re.fullmatch(r"([a-z]+|-)(?:\*(\d+))?(?:/(\d+))?", tok)
            k = int(m[2] or 1)
            rows += [(m[1], int(m[3]) if m[3] and i == k - 1 else 16) for i in range(k)]
        g1 = g0 if g1 is None else g1
        for i, (style, limit) in enumerate(rows):
            if style != "-":
                self.d.append((bar + i, style, i, limit, round(g0 + (g1 - g0) * i / max(1, len(rows) - 1), 3)))
        return len(rows)

    def move(self, kind, bar, steps, amount=1., at=0):
        self.m.append((kind, float(bar * 16 + at), float(steps), amount))

    def done(self):
        """Basses are one line: a note stops where the next begins."""
        for t, way, at, voice, d, vel in self.late:
            c = [h for h in self.h if h[0] <= t][-1][2]
            self.add(at, voice, degree(CHORDS[c][0], way, c), d, vel, 0, 1)
        self.n.sort(key=lambda e: (e[0], e[1], e[2]))
        low = [i for i, e in enumerate(self.n) if e[1] in BASSES]
        for i, j in zip(low, low[1:]):
            a, b = self.n[i], self.n[j]
            assert b[0] > a[0], ("two basses at once", a, b)
            if a[1] == "organ":                              # garage bass, but with a floor under it
                a = self.n[i] = a[:3] + (round(a[3] * 1.6, 3),) + a[4:]
            if a[0] + a[3] > b[0] - .04:
                self.n[i] = a[:3] + (b[0] - a[0] - .04,) + a[4:]
        return self


# Four pitches, in the order they are always played. The first two are the first two notes of the tune.
CARRIER = {k: [midi(x) for x in v.split()] for k, v in dict(
    home="Ab4 Eb5 C5 F4", lyd="G4 Eb5 Bb4 F4", low="Ab4 Db5 Bb4 F4", dor="Gb4 Db5 Bb4 F4",
    cm="G4 Eb5 C5 Eb4").items()}

THEME_Q = "Ab4.10 Eb5.6 | Db5.4 F5.3 G5.2 Bb5.2! G5.2 F5.3 | Eb5.4 C5.6 Bb4.10 r.12"
THEME_A = "Ab4.10 F5.6 | Eb5.4 G5.3 Ab5.2 C6.2! Bb5.2 G5.3 | F5.4 Eb5.6 Db5.10 r.12"
GRAND = ("Ab4.16 | Eb5.14 Db5.12 F5.10 C5.8 F5.8 Eb5.6 G5.6 | F5.4 Ab5.3 G5.3 Bb5.2 C6.2 Db6.1 Eb6.1 |"
         "F6.2! Eb6.2 C6.2 Bb5.3 Ab5.3 G5.4 | F5.6 Eb5.10 | Db5.12 r.4 | Ab4.20~ r.22 Gb5.2 F5.2 Eb5.2")
# I's second tune: short, short, long, always leaning downhill. It is written to fit over THEME too.
SECOND = "F5.3 Eb5.3 C5.10 | F5.3 Eb5.3 Bb4.10 | Eb5.3 F5.3 Bb5.10 | Ab5.3 F5.3 Eb5.6 r.4"
SECOND_B = "F5.3 Eb5.3 C5.10 | F5.3 Eb5.3 Bb4.6 C5.4 | Db5.3 Eb5.3 Ab5.10 | Gb5.3 F5.3 Eb5.6 r.4"
# THEME upside down at half speed.
FAR_Q = "C5.20 F4.12 | Gb4.8 Eb4.6 Db4.4 Bb3.4! Db4.4 Eb4.6 | F4.8 Ab4.12 Bb4.20 r.24"
FAR_A = "C5.20 Eb4.12 | F4.8 Db4.6 C4.4 Ab3.4! Bb3.4 Db4.6 | Eb4.8 F4.12 Gb4.20 r.24"

ROLL = ["0:3 3:5 10:3:7 13:3:4", "0:6 6:2:7 10:4 14:2:a", "0:3 3:3 6:4:4 10:6", "0:5 7:3:7 10:3:4 13:3:b",
        "0:3 3:3 8:2:7 10:3 13:3:4", "0:7 7:1:4 8:2:7 10:4 14:2:b", "0:2 3:5 10:3:6 13:3:7", "0:4 6:2 8:2:4 10:2:7 13:3:a"]
LIQUID = ["0:9 10:6:4", "0:6 6:4:7 12:4:b", "0:10 11:3:4 14:2:7", "0:7 8:4:4 13:3:a"]
TEAR = ["0:2 3:2 6:3:7 10:2 12:2:4 14:2:7", "0:5 6:2:4 8:2 11:3:7 14:2:a", "0:3 3:3 6:2:7 8:3:6 11:3:4 14:2",
        "0:2 2:3 7:2:7 9:3 12:4:b", "0:4 5:2:7 8:2 10:2 13:3:4"]


def perihelion():
    p = Part(0)
    # The carrier comes in from II's last bar. The tune is heard after six seconds.
    p.sec(0, "dawn", "Dbmaj9:64 Dbmaj9 Eb9/Db Cm7 Bbm9")
    p.carrier(0, 8, ["home"] * 5 + ["lyd", "cm", "home"], TRIPLET, .5, .4)
    p.add(0, "bell", midi("Ab5"), 12, .32, -.4)
    p.add(38, "bell", midi("Eb5"), 12, .26, .45)
    p.pad("choir", 2, 6, .36, swell=.6)
    p.tune("lead_sun", 4, THEME_Q, .6, var=1)
    p.add(64, "sub", midi("Db2"), 30, .5)
    p.add(96, "sub", midi("C2"), 15, .5)
    p.add(112, "sub", midi("Bb1"), 15, .55)
    p.tune("dulcimer", 7, "r.6 Ab5.3 F5.3 Eb5.4", .5, .35)
    p.beat(4, "ghosts*4", .45, .7)
    p.move("swell", 4, 20, .5)

    # The answer, on the electric piano, then six bars of climbing bass with no tune at all.
    p.sec(8, "approach", "Fm11 Eb13 Gbmaj9 Ab9sus Bbm9 Cm7 Dbmaj9 Eb9/Db Ab/Gb Ab13")
    p.tune("tine", 8, THEME_A, .74, -.1)
    p.tune("dulcimer", 8, "r.10 F4.6 | r.16 | F4.4 Eb4.6 Db4.6 | r.6 Eb4.2 Gb4.2 Bb4.3 Db5.3", .5, .35)
    p.pad("strings", 8, 9, .42, swell=.7)
    p.bass("sub", 8, 4, ["0:10 10:6:4", "0:15", "0:9 12:4:b", "0:14"], .7)
    p.bass("reese", 12, 5, ["0:6 10:5", "0:3 3:6 12:4:b", "0:6 6:3:7 10:6", "0:3 3:3 8:3:7 12:4:4", "0:3 3:3 6:3 9:3:7 12:4:a"], .74)
    p.add(17 * 16, "reese", midi("Ab1"), 9, .85)
    p.comp("stab", 12, 5, ["0:2 3:2", "6:2 10:1.5", "0:2 3:2 6:4", "3:2 6:2 11:1.5", "0:1.5 3:1.5 6:1.5 9:1.5 12:1.5"], .5)
    p.arp("dulcimer", 14 * 16, 58, [0, 2, 1, 3, 4, 2, 5], 1, .42, swell=.9)
    p.pad("brass", 16, 2, .36, swell=.3)
    p.beat(8, "ghosts*8 ghosts fill/10", .75, 1)
    p.move("riser", 15, 42, .8)
    p.move("hush", 17, 6, 1, 10)

    # First chorus: eight bars and then six, so the second half runs out early.
    p.sec(18, "chorus one", "Dbmaj9 Eb9/Db Cm7 Bbm9 Fm11 Eb13 Gbmaj9 Ab13sus")
    p.tune("lead_sun", 18, THEME_Q, .92)
    p.tune("lead_sun", 22, THEME_A, .95)
    p.pad("strings", 18, 8, .46)
    p.bass("reese", 18, 8, ROLL, .9)
    p.comp("tine", 18, 8, ["2:3 10:2", "3:2 8:3", "2:3 7:2 14:2", "6:3 12:3", "2:2 5:2 10:4"], .5, pick=(1, 2, 3))
    p.tune("dulcimer", 21, "r.6 Eb4.2 F4.2 Ab4.3 C5.3", .62, .4)
    p.tune("dulcimer", 25, "r.5 F5.3 Eb5.2 Db5.2 Bb4.2 Gb4.2", .62, .4)
    p.beat(18, "roll*7 fill")
    p.move("impact", 18, 16, 1)
    p.sec(26, "chorus one, leaning", "Dbmaj7/F Eb13 Ab6/C Bbm11 Gbmaj9 Ab13sus")
    p.tune("lead_sun", 26, "C5.10~ F5.6 | Eb5.4 G5.3 Ab5.2 Bb5.2! Ab5.2 G5.3 | F5.4 Eb5.6 C5.10 r.4 Bb4.3 C5.3 Db5.2 |"
           "Eb5.3 F5.3 Ab5.10~ | Gb5.3 F5.3 Eb5.6 r.4", .92)
    p.pad("strings", 26, 6, .44)
    p.pad("choir", 28, 4, .4, swell=.5)
    p.bass("reese", 26, 6, [ROLL[2], ROLL[1], LIQUID[0], ROLL[6], "0:3 3:3 6:9", "0:3 3:3 6:5"], .88)
    p.arp("dulcimer", 26 * 16, 88, [3, 1, 2, 0, 2], 2, .36)
    p.beat(26, "ride*5 ride/12")

    # Four bars for the bass, with the second tune's rhythm hiding in the stabs.
    p.sec(32, "undertow", "Ebm9:32 Cbmaj9 Ab13sus")
    p.bass("reese", 32, 4, ["0:3 3:3 6:3:7 9:1 11:2:6 13:3:4", "0:2 3:3 6:2:4 8:2:7 10:3:8 13:3:6",
                            "0:3 3:3 6:4 11:2:4 13:3:7", "0:3 3:3 6:2:4 8:4:7 12:2:6 14:2:4"], .95, var=3)
    p.comp("stab", 32, 4, ["0:2 3:2 6:3", "7:2 10:2", "0:2 3:2 6:3 13:2", "3:2 6:3"], .5)
    p.tune("tine", 33, "r.10 Bb4.2 Db5.2 F5.2 | r.16 | r.8 Bb4.2 Db5.2 Eb5.2 Gb5.2", .6, .3, var=2)
    p.beat(32, "tear*3 fill")
    p.move("impact", 32, 12, .6)

    # The second tune. Twelve bars that lose the last one.
    p.sec(36, "second tune", "Gbmaj9#11 Ab/Gb Fm11 Bbm11 Ebm9 Ab13sus Db/F Gbmaj9 Ebm9 Cbmaj9 Ab13sus")
    p.tune("lead_sun", 36, SECOND, .84)
    p.tune("lead_sun", 40, "Gb5.3 F5.3 Db5.14 r.6 Eb5.3 F5.3 | Ab5.12~ F5.3 Eb5.3 Db5.8 r.6 |"
           "Eb5.3 F5.3 Bb5.16! Ab5.3 Gb5.3 Eb5.10 r.10", .88)
    p.pad("choir", 36, 11, .5, swell=.3)
    p.pad("strings", 40, 6, .36, up=0, pick=(1, 3))
    p.bass("sub", 36, 4, LIQUID, 1.)
    p.bass("reese", 40, 6, [LIQUID[2], LIQUID[1], LIQUID[3], ROLL[2], ROLL[6], LIQUID[0]], .82)
    p.add(46 * 16, "reese", midi("Ab1"), 7, .9)
    p.arp("tine", 37 * 16, 48, [0, 2, 3, 1, 4], 2, .34, steps_long=3)
    p.arp("tine", 40 * 16, 96, [4, 2, 3, 0, 1, 3, 2], 2, .36, steps_long=3)
    p.tune("dulcimer", 36, "r.9 Ab4.2 F4.2 Ab4.3 | r.16 | r.9 C5.2 Ab4.2 F4.3 | r.12 Bb4.2 C5.2 | r.9 F4.2 Bb4.2 Db5.3 |"
           "r.16 | r.8 C5.2 Ab4.2 Eb4.4 | r.16 | r.9 Db5.2 Bb4.2 Gb4.3 | r.16", .52, .4)
    p.beat(36, "ride*4 ride*3 roll*3 fill/8", .92, 1)
    p.move("hush", 46, 8, 1, 8)

    # Two bodies on different periods, five and seven sixteenths, over a bass that walks down
    # out of D flat and into the sharp side.
    p.sec(47, "two bodies", "Bbm9 Fm7/Ab Gbmaj9 Dbmaj7/F Ebm7 Ebm9/Db Cbmaj9 G#m7")
    p.arp("dulcimer", 47 * 16, 128, [3, 1, 2, 5, 0, 2, 4, 1, 3, 6, 2], 5, .72, up=12, width=.7, steps_long=9)
    p.arp("tine", 47 * 16 + 2, 126, [0, 3, 5, 2, 4, 6, 1], 7, .72, width=.4, steps_long=10)
    p.pad("choir", 49, 6, .4, swell=.6)
    p.bass("sub", 47, 8, ["0:15.5"], .66)
    p.tune("bow", 50, "r.8 Ab5.24 | Gb5.32 | r.16", .34, -.5)
    p.move("fall", 47, 32, .6)
    p.sec(55, "two bodies, sung", "C#m9 Amaj9 E/G# F#m11 B9sus B9")
    p.tune("lead_sun", 55, "G#4.4 D#5.12~ | C#5.10 B4.6 | r.4 B4.4 E5.4 F#5.4 | A5.10! E5.6 | F#5.12 E5.4 | C#5.10 r.6", .74, var=1)
    p.arp("dulcimer", 55 * 16, 96, [2, 0, 3, 1, 4, 2, 5, 3], 5, .46, width=.7, steps_long=8)
    p.arp("tine", 55 * 16 + 3, 90, [3, 1, 0, 2, 4], 7, .56, steps_long=9)
    p.pad("strings", 55, 6, .48, swell=.4)
    p.pad("choir", 57, 4, .36)
    p.bass("sub", 55, 6, ["0:12 13:3:a", "0:15.5", "0:9 10:6:4", "0:12 12:4:b", "0:15.5", "0:10"], .76)
    p.beat(55, "half*5 half/12", .7, .85)
    # The first two notes of the tune, sixteen and twelve steps long at first, closing up to two and one.
    p.sec(61, "closing in", "Amaj9#11 G#m7 C#m9 F#m11 B9sus B9")
    pairs = ("B4.16 F#5.12 C#5.12 G#5.8 E5.8 B5.6 F#5.6 C#6.4 E5.4 B5.3 F#5.3 C#6.2 F#5.2 D#6.2 F#5.2 D#6.1! r.5")
    p.tune("dulcimer", 61, pairs, .72, .15)
    p.tune("tine", 61, pairs, .55, -.3, up=-12)
    p.tune("lead_sun", 63, "r.30 F#5.6~ C#6.4 E5.4 B5.3 F#5.3 C#6.2 F#5.2 D#6.2 F#5.2 D#6.1 r.5", .62)
    p.pad("strings", 61, 6, .44, swell=.8)
    p.pad("brass", 64, 3, .36, swell=.6)
    p.bass("sub", 61, 3, ["0:15.5", "0:15.5", "0:8 8:7:7"], .74)
    p.bass("reese", 64, 2, ["0:8 8:4:7 12:4:b", "0:4 4:4 8:3 11:3:7 14:2:7"], .8)
    p.add(66 * 16, "reese", midi("B1"), 11, .88)
    p.beat(61, "ghosts*5 fill/11", .5, 1)
    p.move("riser", 63, 59, 1)
    p.move("stutter", 66, 6, .7, 5)
    p.move("hush", 66, 5, 1, 11)

    # The key has moved up a minor third. The tune arrives there with its long note broken.
    p.sec(67, "chorus two, in E", "Emaj9 F#/E D#m7 C#m9")
    p.tune("lead_sun", 67, "B4.7 C#5.3 F#5.6 | E5.4 G#5.3 A#5.2 C#6.2! A#5.2 G#5.3 | F#5.4 D#5.6 C#5.6 | r.8 G#4.3 B4.3~ C#5.2", .95)
    p.pad("strings", 67, 4, .48)
    p.pad("brass", 67, 4, .29, pick=(0, 1))
    p.bass("reese", 67, 4, TEAR, .94)
    p.comp("stab", 67, 4, ["3:2 10:2", "6:3", "3:2 7:2 13:2", "0:2 3:2 6:3"], .56)
    p.tune("dulcimer", 70, "r.1 B4.2 D#5.2 E5.2 G#4.1 r.8", .6, .4)
    p.beat(67, "tear*4")
    p.move("impact", 67, 16, 1)
    p.sec(71, "chorus two, call and answer", "Amaj9 B/A G#m7 C#m9 F#13 B9sus")
    p.tune("lead_sun", 71, "D#5.3 E5.3 B4.4 r.6 | D#5.3 F#5.3 B4.4 r.6 | F#5.3 G#5.3 B5.4 r.6 | r.6 B5.3^ G#5.3 D#5.4 |"
           "A#5.2 G#5.2 E5.2 r.2 A#5.2 G#5.2 E5.2 r.2 | F#5.6~ r.10", .92)
    p.tune("dulcimer", 71, "r.10 E5.2 C#5.2 G#4.2 | r.10 D#5.2 B4.2 F#4.2 | r.10 D#5.2 F#5.2 D#5.2 | B4.2 G#4.2 E4.2 r.10 |"
           "r.6 C#5.2 r.6 C#5.2 | r.6 E4.2 A4.2 C#5.2 E5.2 A5.2", .68, .4)
    p.pad("choir", 71, 6, .42)
    p.bass("reese", 71, 6, TEAR, .92, first=2)
    p.beat(71, "roll*3 tear*2 fill/12")
    p.sec(77, "chorus two, answer", "G#m11 F#13 Amaj9 B13sus C#m9 B9sus")
    p.tune("lead_sun", 77, "B4.10 G#5.6 | F#5.4 A#5.3 B5.2 D#6.2! C#6.2 A#5.3 | G#5.4 F#5.6 E5.10 r.4 E5.2 F#5.2 G#5.4 |"
           "F#5.4 D#5.12~ | E5.6 F#5.6 r.4", .96)
    p.pad("strings", 77, 6, .48)
    p.pad("choir", 77, 6, .42, up=12, pick=(0, 1), swell=.3)
    p.arp("dulcimer", 77 * 16, 92, [0, 2, 1, 3, 2, 4, 1], 1, .32)
    p.bass("reese", 77, 6, ROLL, .94, first=3)
    p.beat(77, "tear*2 roll*2 tear*1 fill")

    # Slingshot: phrases of 4, 3, 2 and 1 bars over a cell of 16, 12, 8 and 4 steps, then one bar of nothing.
    p.sec(83, "slingshot 4", "Emaj9#11:64")
    p.sec(87, "slingshot 3", "E/F#:48")
    p.sec(90, "slingshot 2", "Ab13sus:32")
    p.sec(92, "slingshot 1", "Ab13")
    p.sec(93, "nothing", "Ab13")
    p.tune("lead_sun", 85, "G#5.3 F#5.3 D#5.10 | G#5.3 F#5.3 C#5.10 |"
           "G#5.3 F#5.3 E5.6 B5.3 G#5.3 F#5.6 C#6.3 B5.3 G#5.6 B5.3 C#6.3 G#5.6 |"
           "Bb5.3 Ab5.3 F5.2 Bb5.3 Ab5.3 F5.2 | Db6.3 Bb5.3 F5.2 Db6.2 Bb5.2 Db6.2 Bb5.2 |"
           "C6.2 Ab5.2 F5.2 C6.1 Ab5.1 C6.1 Ab5.1 C6.1 Ab5.1 C6.1 Ab5.1! r.2 | r.12 Eb5.2 C5.2", .9)
    p.arp("dulcimer", 83 * 16, 64, [0, 1, 3, 2, 4], 3, .44, swell=.3, steps_long=4)
    p.arp("dulcimer", 87 * 16, 48, [1, 3, 2, 4, 0, 5, 3], 2, .48, swell=.3)
    p.arp("dulcimer", 90 * 16, 46, [0, 1, 2, 3, 4, 5, 3], 1, .5, swell=.4)
    p.pad("brass", 83, 9, .36, swell=.9, tie=32)
    p.pad("strings", 87, 6, .5, swell=.5)
    p.bass("reese", 83, 9, ["0:16", "0:6 10:6", "0:3 3:3 6:10", "0:3 3:3 6:4 10:3:7 13:3:b", "0:6 6:4:7 10:6", "0:3 3:3 6:4 10:6:7",
                            "0:3 3:3 6:3 9:3 12:4:b", "0:3 3:3 6:2 8:3 11:3 14:2:7", "0:2 2:2 4:2:7 6:2 8:2:7 10:2 12:2:7 14:2:7"], .9)
    p.add(92 * 16, "reese", midi("Ab1"), 13, .96)
    p.beat(83, "tear*2 roll tear burn*3 burn*2 fill/14", .85, 1)
    p.move("dark", 83, 64, .5)
    p.move("riser", 87, 94, 1)
    p.move("stutter", 92, 8, 1, 6)
    p.move("hush", 93, 12, 1)

    # Home, both tunes at once: the second an octave down in brass and hammered strings.
    p.sec(94, "last chorus, both tunes", "Dbmaj9 Eb9/Db Cm7 Bbm9 Fm11 Eb13 Gbmaj9 Ab13sus:8 Ab13:8")
    p.tune("lead_sun", 94, THEME_Q, .98)
    p.tune("lead_sun", 98, THEME_A.replace("Db5.10 r.12", "Db5.10 r.6 Eb5.3 C5.3"), 1.)
    for voice, v, pan, var in (("brass", 1., -.35, 2), ("dulcimer", 1., .4, 0)):
        p.tune(voice, 94, SECOND, v, pan, up=-12, var=var)
        p.tune(voice, 98, SECOND_B, v, pan, up=-12, var=var)
    p.pad("strings", 94, 8, .3)
    p.pad("choir", 94, 8, .4, up=12, pick=(0, 1))
    p.bass("reese", 94, 8, TEAR, .95)
    p.beat(94, "burn*3 tear burn*3 fill", .94)
    p.move("impact", 94, 20, 1)
    # The bass climbs a whole octave of D flat lydian under one long acceleration, and the tune
    # reaches its highest note exactly when both get there.
    p.sec(102, "last chorus, the long orbit", "Db_low Eb9 Bbm7/F Gbmaj9#11 Abmaj9 Bbm9 Dbmaj9#11 Ab6/C Bbm7 Gbmaj9 Ebm9 Ab13sus")
    p.tune("lead_sun", 102, GRAND, 1.)
    p.tune("lead_far", 102, GRAND.replace("r.22 Gb5.2 F5.2 Eb5.2", "r.28"), .62, up=-12)
    p.pad("strings", 102, 12, .5, swell=.3)
    p.pad("choir", 102, 6, .4, swell=.9)
    p.pad("choir", 108, 6, .52, up=12, pick=(0, 1))
    p.pad("brass", 105, 4, .36, swell=.8, pick=(0, 1, 2))
    up = ["0:3 3:7 10:6", "0:3 3:3 6:4:7 10:6", "0:6 6:4 10:3:7 13:3", "0:3 3:3 6:4 10:3:7 13:3:7", "0:3 3:3 6:2:7 8:4 12:4:7", "0:2 2:2 4:2:7 6:2 8:2:7 10:2 12:4:b"]
    p.bass("reese", 102, 6, up, .96)
    p.bass("reese", 108, 6, [ROLL[4], ROLL[1], ROLL[6], ROLL[3], ROLL[0], "0:3 3:3 6:4:7 10:3:4 13:3:a"], .95)
    p.arp("dulcimer", 104 * 16, 32, [0, 3, 1, 2, 4], 2, .4)
    p.arp("dulcimer", 106 * 16, 32, [0, 2, 1, 3, 4, 2, 5], 1, .42, swell=.5)
    p.tune("dulcimer", 109, "r.10 C5.2 Eb5.2 Ab5.2 | r.12 F5.2 Db5.2 | r.4 Db5.2 F5.2 Ab5.3 F5.3 Bb5.2 |"
           "Bb4.2 F5.2 Db5.2 Gb5.2 Db5.2 F5.2 Bb4.2 Db5.2 | Eb5.2 Db5.2 Bb4.2 Gb4.2 Bb4.2 Db5.2 F5.2 Bb5.2", .7, .35)
    p.tune("brass", 111, "F4.3 Eb4.3 Db4.10 | Gb4.3 F4.3 Db4.10 | F4.3 Eb4.3 Db4.6 r.4", .75, -.3, var=2)
    p.beat(102, "ride*2 roll*2 tear*2 burn*5 fill", .9, .96)
    p.move("impact", 108, 20, 1)
    p.sec(114, "last chorus, tag", "Gbmaj9 Ab/Gb Fm11 Bbm11 Ebm9 Ab13sus Dbadd9:32")
    p.tune("lead_sun", 114, "Db5.4 F5.3 Ab5.2 Bb5.2 Ab5.2 F5.3 | Eb5.4 Ab5.3 Bb5.2 C6.2 Bb5.2 Ab5.3 | F5.4 Ab5.3 C6.2 Eb6.2! C6.2 Ab5.3 |"
           "F5.4 Eb5.6 C5.6 | Db5.10 F5.6 | Eb5.8 r.8 | Db5.28~ r.4", 1.)
    p.pad("strings", 114, 8, .5)
    p.pad("choir", 114, 8, .46)
    p.pad("brass", 118, 4, .36, swell=.5, pick=(0, 1, 2))
    p.arp("dulcimer", 117 * 16, 48, [4, 2, 3, 1, 5, 0, 2], 1, .44)
    p.tune("dulcimer", 120, "r.4 Ab5.3 F5.3 Eb5.6 | r.4 Ab4.3 F4.3 Eb4.6", .62, .35)
    p.bass("reese", 114, 8, [ROLL[2], ROLL[4], TEAR[1], ROLL[6], TEAR[2], "0:3 3:3 6:4:4 10:2:7", "0:3 3:7 10:6", "0:6 6:4:7 10:6"], .95)
    p.beat(114, "burn*3 tear burn/12 fill burn*2", .94)

    # Still at full speed, seen from further and further off.
    p.sec(122, "falling past", "Gbmaj9#11:32 Dbmaj7/F:32 Eb9/Db Dbmaj9")
    p.tune("lead_sun", 124, "Ab4.16~ | Eb5.28 r.4 | r.16", .62, var=1)
    p.arp("dulcimer", 122 * 16, 30, [5, 3, 4, 2, 1], 2, .42, swell=-.5)
    p.arp("dulcimer", 124 * 16, 32, [5, 3, 1, 4, 2], 3, .36, swell=-.6, steps_long=5)
    p.pad("choir", 122, 14, .46, swell=-.7)
    p.pad("strings", 122, 6, .42, swell=-.5)
    p.carrier(124, 4, ["home", "home", "lyd", "home"], TRIPLET, .16, .4)
    p.bass("reese", 122, 4, ["0:9 10:6:4", "0:3 3:12", "0:6 6:9:7", "0:15"], .8)
    p.bass("sub", 126, 2, ["0:14"], .7)
    p.beat(122, "burn*4 ghosts*2", .95, .7)
    p.move("dark", 124, 128, .45)
    p.sec(128, "the pulse stays", "Dbmaj9:128")
    p.carrier(128, 8, ["home"], TRIPLET, .42, .5)
    p.add(128 * 16, "sub", midi("Db2"), 60, .6)
    p.tune("bow", 130, "Ab5.40 r.8", .26, -.4)
    p.add(132 * 16, "bell", midi("Eb5"), 12, .28, .4)
    p.beat(128, "ghosts*3 ghosts/8", .6, .3)
    p.beat(126, "mark*9", 1, .75)                             # the old backbeat, until the join
    return p.done()


def aphelion():
    p = Part(1)
    p.sec(0, "same pulse, other ground", "Bbm11:64 Gbmaj9#11:32 Ebm9 Fm11")
    p.carrier(0, 8, ["home"] * 6 + ["dor", "home"], 1, .5, .42)
    p.comp("stab", 0, 1, ["0:2"], .6)
    p.comp("stab", 3, 1, ["10:1.5"], .42)
    p.comp("stab", 6, 1, ["3:1.5"], .42)
    p.add(32, "organ", midi("Bb1"), 3, .85)
    p.add(48 + 11 + SWING, "organ", midi("Ab1"), 1.4, .6)
    p.bass("organ", 4, 4, ["0:3 10:2:4", "3:2 11:1:4", "0:3 7:1:7 10:2", "0:2 6:1.5:4 11:1:a"], .82)
    p.beat(0, "dust*4 skip*4", .8, .95)
    p.beat(1, "mark*3", .6, 1)                               # and the new one, over the same pulse
    p.move("swell", 2, 16, .7)
    p.tune("tine", 5, "r.3 Db5.3 C5.2 Ab4.6 r.2", .5, .1, var=1)

    # The hook: D flat, C, A flat, then room. The chord under it changes, it does not.
    p.sec(8, "far signal", "Bbm9:32 Gbmaj9#11:32 Ebm9:32 Fm11 Ab6/C Bbm9:32 Gbmaj9#11:32 Ebm9 Fm11")
    p.carrier(8, 7, ["home", "home", "home", "home", "low", "dor", "home"], 1, .36, .1)
    p.tune("tine", 10, "r.3 Db5.3! C5.2 Ab4.6 r.2 | r.16 | r.3 Db5.3! C5.2 Ab4.3 F4.5 | r.10 Ab4.3 Bb4.3 |"
           "r.3 Eb5.3! C5.2 Ab4.8 | r.16", .8, .1)
    p.tune("tine", 16, "r.3 Db5.3! C5.2 Ab4.6 r.2 | r.6 Eb5.3 Db5.3 Bb4.4 | r.3 Db5.3! C5.2 Ab4.6 r.2 | r.16 |"
           "r.3 F5.3! Db5.2 Bb4.6 r.2 | r.3 Eb5.3 C5.2 Ab4.2 r.6", .84, .1)
    G = ["0:2 3:1 6:1.5:4 10:2:6 13:1:7", "2:2 7:1:4 10:3 15:1:a", "0:2 3:1 6:1.5:7 11:1:6 14:1.5:4", "0:1.5 5:1:4 8:2:2 13:1:b",
         "0:3 6:1:4 7:1:4 10:2:7 15:1:6", "2:1.5 5:1 8:2:4 11:3:a", "0:2 3:1:7 6:2:4 10:3"]
    p.bass("organ", 8, 14, G, .86)
    p.comp("stab", 8, 14, ["7:1.5", "2:1.5 10:1", "6:1.5", "10:1.5", "3:1 14:1"], .5)
    p.pad("strings", 12, 10, .26, swell=.6, pick=(1, 2, 3))
    p.beat(8, "step*7 fill step*5 step/8")
    p.move("hush", 21, 8, .9, 8)

    # Take it away while it is still wanted. The tune from I, upside down at its own speed, is cut off here.
    p.sec(22, "hole", "Ebm9:32 Bbm11 Ebm7 Db/F:32")
    p.bass("organ", 22, 5, ["0:2 3:1 10:2:4", "6:1.5:7 11:1:4", "0:4", "3:1 6:1.5:4 10:2:7 13:1:4", "0:2 3:1"], .88)
    p.comp("stab", 22, 5, ["6:2", "14:1", "3:2", "10:1.5", "6:2"], .62)
    p.add(24 * 16, "bell", midi("Bb4"), 16, .4, -.5)
    p.tune("tine", 24, "C5.10 F4.6 | Gb4.4 Eb4.3 Db4.2 Bb3.2! Db4.2 Eb4.3 | F4.4 Ab4.12", .84, .1)
    p.beat(22, "skip*4 skip/7", .95)
    p.move("hush", 26, 25, 1, 7)
    p.move("swell", 28, 8, .8)

    # And now slowly, on the reed.
    p.sec(28, "the tune, inverted", "Bbm11:32 Ebm7:32 Db/F Dbmaj9 Gbmaj9:32")
    p.tune("lead_far", 28, FAR_Q, .84)
    p.pad("choir", 28, 8, .3, swell=.4)
    p.bass("organ", 28, 8, ["0:4 10:2:4", "6:2:7 11:1:4", "0:3 7:1:4 10:3", "3:2 14:1.5:a", "0:4 11:1:4", "0:3 6:2:4", "0:4 10:2:4 13:1:7", "2:2 8:2:4"], .8)
    p.comp("stab", 30, 6, ["7:1.5", "14:1", "10:1", "3:1.5", "10:1.5", "6:2"], .4)
    p.beat(28, "skip*8", .9)
    p.sec(36, "signal, answered", "Ebm9 Fm11 Gbmaj9#11:32")
    p.tune("tine", 36, "r.3 Db5.3! C5.2 Ab4.6 r.2 | r.3 Eb5.3! C5.2 Ab4.8 | r.3 F5.3! Eb5.2 C5.8 | r.8 Bb4.3 Ab4.3 r.2", .84, .1)
    p.bass("organ", 36, 4, [G[4], G[2], G[0], G[5]], .88)
    p.comp("stab", 36, 4, ["10:1.5", "7:1", "11:1.5", "3:1 6:1.5"], .52)
    p.pad("strings", 36, 4, .3, swell=.5)
    p.beat(36, "step*3 fill")

    # Chords twice as quick, bass up front, and the floor goes on the sixth bar.
    p.sec(40, "undertone", "Bbm9 Ab6/C Dbmaj9 Gbmaj9#11 Ebm9 Fm11")
    p.bass("organ", 40, 5, ["0:1.5 3:1:7 5:1:6 8:2:4 11:1:2 14:1.5:a", "0:2 3:1 6:1.5:2 9:1:4 12:2:7", "0:1.5 3:1:4 6:1.5:7 10:1:4 11:1:2 14:1.5:a",
                            "0:3 5:1:4 7:1:7 10:2:8 13:1:7", "0:2 3:1 7:1:4 10:1.5:7 13:2:b"], .92)
    p.add(45 * 16, "organ", midi("F1"), 5, .9)
    p.comp("stab", 40, 6, ["7:1 10:1", "3:1.5 14:1", "7:1.5", "2:1 5:1 11:1.5", "6:1.5", "0:3"], .56)
    p.tune("tine", 42, "r.10 Db5.3 C5.3 | Ab4.6 r.10 | r.3 Db5.2 C5.1 Db5.2 C5.2 Ab4.6 | r.16", .76, .1)
    p.beat(40, "step*5 fill/6")
    p.move("tape", 45, 6, .8)
    p.move("hush", 45, 10, 1, 6)

    # Alone. Now the notes are longest at the lowest point: the far end is where it hangs.
    p.sec(46, "aphelion", "Ebm11:32 Cbmaj9:32 Gbmaj9:32 Fm11:32")
    p.tune("lead_far", 46, "Db5.4 C5.6 Ab4.10 F4.12 | Eb4.20 r.12 | r.4 Db4.8 Bb3.20! | C4.12 r.4 Eb4.8~ F4.6 r.2", .86)
    p.add(46 * 16, "bow", midi("Gb4"), 60, .24, -.6)
    p.add(50 * 16, "bow", midi("Ab4"), 56, .24, .6)
    p.add(48 * 16 + 22, "bell", midi("Gb5"), 16, .34, .5)
    p.add(51 * 16 + 14, "bell", midi("Db5"), 16, .3, -.5)
    p.pad("choir", 48, 6, .26, swell=.5)
    p.sec(54, "aphelion, warmer", "Ebm11:32 Bbm11:32 Cbmaj9:32 Ab13sus:32")
    p.tune("lead_far", 54, "Ab4.10 Bb4.6 Db5.8 C5.8 | F5.6! Eb5.10 C5.16 | Db5.10 Bb4.10 Gb4.12 | Ab4.20~ r.12", .88)
    p.pad("choir", 54, 8, .38, swell=.5)
    p.pad("strings", 56, 6, .34, swell=.8, pick=(0, 1, 2))
    p.bass("sub", 54, 8, ["0:28", ""], .64)
    p.tune("tine", 59, "r.6 Ab4.3 Gb4.2 Eb4.5 | r.16 | r.10 Db5.3 C5.3", .5, .3, var=1)
    p.beat(54, "dust*7 fill", .6, 1)
    p.move("riser", 60, 32, .5)

    # The one heavy place in II.
    p.sec(62, "slab", "Fm11:32 Bbm7no3:32 Db/F Ebm7 Ab9sus:32")
    p.tune("lead_far", 62, FAR_A, .95)
    p.pad("brass", 62, 8, .42, tie=32, pick=(0, 1, 2))
    p.pad("choir", 62, 8, .42)
    p.bass("organ", 62, 8, ["0:5 7:1:7 10:4", "0:3 6:2:4 11:3:a", "0:6 10:3:4 14:2:7", "2:3 8:3 13:2:4", "0:5 10:4:7", "0:4 7:2:4 11:3:b",
                            "0:6 11:1:4 14:2:7", "0:3 6:3:7 10:4:4"], .95)
    p.comp("stab", 62, 8, ["6:2", "3:2 14:1", "10:2", "7:1.5", "6:2 11:1"], .58)
    p.tune("tine", 69, "r.3 Db5.3! Bb4.2 Ab4.6 r.2", .74, .2, var=2)
    p.beat(62, "slab*7 fill")
    p.move("impact", 62, 20, 1)
    p.sec(70, "slab, signal", "Bbm9:32 Gbmaj9#11:32 Cbmaj9 Fm11")
    p.tune("tine", 70, "r.3 Db5.3! C5.2 Ab4.8 | r.11 F5.3 Eb5.2 | Db5.3 r.3 C5.2 Ab4.8 | r.16 | r.3 Eb5.3! Db5.2 Bb4.8 | r.3 Eb5.3 C5.2 Ab4.4 r.4", .9, .1, var=2)
    p.tune("choir", 70, "r.6 Db5.6 C5.4 | Ab4.12 r.4 | r.6 F5.6 Eb5.4 | C5.12 r.4 | Bb4.16 | Ab4.12 r.4", .44, -.3)
    p.pad("brass", 70, 6, .46, tie=32, pick=(0, 1, 2), swell=.4)
    p.bass("organ", 70, 6, ["0:5 7:1:7 10:4", "0:3 6:2:4 11:3:6", "0:6 10:2:4 13:2:7", "0:3 5:1:4 8:4 14:2:4", "0:6 10:4:4", "0:10"], .96)
    p.comp("stab", 70, 6, ["10:2", "6:2", "10:1.5", "3:2 14:1", "7:2", "0:4"], .6)
    p.beat(70, "slab*5 slab/10")
    p.move("tape", 75, 8, 1, 8)

    # Each time the signal comes back it is slower and there is less around it.
    p.sec(76, "losing it", "Bbm11:48 Gbmaj9:48 Ebm11:32 Fm11:32")
    p.tune("tine", 76, "r.3 Db5.3! C5.4 Ab4.6 | r.32 | r.6 Db5.5 C5.5 | Ab4.12 r.4 | r.4 Db5.8 C5.4 | C5.4 Ab4.12 | r.48", .72, .1)
    p.add(83 * 16, "strings", midi("Ab4"), 60, .5, -.2)
    p.bass("organ", 76, 4, ["0:4 10:3:4", "", "3:2 10:3", "0:6"], .78)
    p.bass("sub", 80, 6, ["0:14", "0:14", "0:28", "", "0:30", ""], .62)
    p.comp("stab", 77, 8, ["6:2", "", "10:2", "", "", "3:2", "", ""], .5)
    p.pad("choir", 79, 7, .3, swell=-.4)
    p.beat(76, "skip*3 dust*5 dust/10", .85, .5)
    p.move("dark", 80, 96, .4)

    # The first five notes the right way up, with the bright G back in the chord, and then it does not
    # go on to the top.
    p.sec(86, "the right way up", "Dbmaj9:32 Eb9/Db:64 Cm7 Bbm11:48")
    p.tune("lead_far", 85, "r.4 Ab4.32~ Eb5.12 | Db5.8 F5.6 G5.18~ | r.32 | Eb4.8 C4.12 Bb3.20 r.24", .8)
    p.pad("strings", 86, 6, .34, swell=.4)
    p.pad("choir", 88, 8, .32, swell=-.6)
    p.bass("sub", 86, 4, ["0:30", ""], .56)
    p.add(92 * 16, "sub", midi("C2"), 15, .5)
    p.add(93 * 16, "sub", midi("Bb1"), 40, .5)
    p.add(90 * 16 + 6, "bell", midi("Bb5"), 16, .36, .4)
    p.carrier(90, 6, ["lyd", "lyd", "cm", "home", "home", "home"], 1, .12, .42)
    p.beat(86, "- - dust - - - dust/8", .45)
    p.sec(96, "only the pulse", "Dbmaj9:128")
    p.carrier(96, 8, ["home"], 1, .44, .5)
    p.pad("choir", 97, 4, .2, pick=(0, 1), swell=-.8)
    p.add(98 * 16, "bell", midi("Ab4"), 16, .28, -.4)
    p.add(101 * 16 + 8, "stab", midi("F3"), 1.5, .24, .3)
    return p.done()


@lru_cache(None)
def _part(part):
    return (perihelion, aphelion)[part]()


def notes(part):
    return list(_part(part).n)


def drums(part):
    return sorted(_part(part).d)


def moves(part):
    return sorted(_part(part).m, key=lambda e: e[1])


def sections(part):
    return list(_part(part).s)


def levels(part):
    return [[(0, .72), (4, .76), (8, .82), (17, .92), (18, 1), (31, .97), (32, 1), (46, .96), (47, .74), (55, .8), (61, .8), (66, .95),
             (67, 1), (82, 1), (83, .88), (92, 1), (94, 1.02), (101, 1.02), (102, .9), (106, .96), (108, 1.06), (112, 1.04), (113, 1), (114, 1.04), (121, 1.02), (124, .95), (128, .72), (136, .72)],
            [(0, .72), (4, .78), (8, .94), (21, .94), (22, .86), (28, .86), (36, .95), (45, .95), (46, .62), (54, .68), (61, .8), (62, .8),
             (75, .8), (76, .8), (86, .62), (96, .62), (104, .72)]][part]


# Long lead notes a semitone or a major seventh from a chord tone, each one meant. (part, step): why.
INTENDED = {(part, bar * 16 + at): why for part, bar, at, why in (
    (0, 24, 0, "major seventh of G flat"), (0, 26, 0, "major seventh of D flat, already in the chord"),
    (0, 44, 6, "major seventh of C flat"),
    (0, 55, 4, "ninth of C sharp minor, already in the chord"), (0, 74, 12, "the same ninth"),
    (0, 79, 0, "major seventh of A"), (0, 80, 12, "thirteenth of B, already in the chord"),
    (0, 81, 4, "ninth of C sharp minor again"), (0, 85, 6, "major seventh of E"),
    (0, 90, 6, "thirteenth over the suspended A flat"), (0, 104, 10, "fifth of B flat, tied into the major seventh of G flat"),
    (0, 105, 12, "major seventh of G flat, falling to E flat"), (0, 106, 10, "major seventh of A flat, on the way up"),
    (0, 100, 0, "major seventh of G flat"), (0, 118, 10, "ninth of E flat minor"),
    (1, 47, 4, "ninth of E flat minor, the first long lean of the solo"), (1, 58, 10, "major seventh of C flat"),
    (1, 66, 8, "ninth that rises into the third"))}


def rubs(part):
    p = _part(part)
    for t, v, m, d, *_ in p.n:
        if v not in LEADS or d < 3.5:
            continue
        for s, l, c in p.h:
            both = min(s + l, t + d) - max(s, t)
            if both > 2:
                b, vo = CHORDS[c]
                bad = [name(x) for x in vo + [b] if (m - x) % 12 in (1, 11)]
                if bad:
                    yield t, m, d, c, bad


def check():
    for part in (0, 1):
        ns, end = notes(part), BARS[part] * 16
        for e in ns:
            t, v, m, d, vel, pan, var = e
            assert v in VOICES and RANGE[v][0] <= m <= RANGE[v][1], e
            assert 0 <= t < end and d > 0 and t + d <= end + 1e-6, e
            assert 0 <= vel <= 1 and -1 <= pan <= 1 and var in (0, 1, 2, 3), e
        low = [e for e in ns if e[1] in BASSES]
        for a, b in zip(low, low[1:]):
            assert a[0] + a[3] <= b[0], ("bass overlap", a, b)
        for v in LEADS:
            line = [e for e in ns if e[1] == v]
            for a, b in zip(line, line[1:]):
                assert a[0] + a[3] <= b[0] + 1e-6, ("lead overlap", a, b)
        for bar, style, i, limit, g in drums(part):
            assert style in STYLES[part] and 0 <= bar < BARS[part] and 0 < limit <= 16 and g > 0
        assert all(k in KINDS and 0 <= s <= end and s + (0 if k == "swell" else l) <= end for k, s, l, a in moves(part))
        t = 0
        for s, l, c in _part(part).h:
            assert s == t, ("harmony gap", s / 16, t / 16)
            t += l
        assert t == end
        for t, m, d, c, bad in rubs(part):
            assert (part, t) in INTENDED, ("rub", part, "bar", t / 16, name(m), "for", d, "over", c, bad)
        for v in VOICES:                                     # two-bar patterns, straight repeats
            if v == "carrier":
                continue
            bars = [tuple(sorted((round(e[0] - b * 16, 2), e[2]) for e in ns if e[1] == v and b * 16 <= e[0] < b * 16 + 16))
                    for b in range(BARS[part])]
            for b in range(BARS[part] - 10):
                two = bars[b:b + 2]
                assert not any(two) or any(bars[b + 2 * k:b + 2 * k + 2] != two for k in range(1, 5)), ("loop", v, b)
    for a, b in ((0, 1), (1, 0)):
        old = [e for e in notes(a) if e[1] == "carrier" and e[0] >= BARS[a] * 16 - 32]
        new = [e for e in notes(b) if e[1] == "carrier" and e[0] < 32]
        k = min(len(old), len(new))
        k -= k % 4
        assert k >= 24 and [e[2] for e in old[-k:]] == [e[2] for e in new[:k]], "carrier breaks at the join"
        assert [e[5] for e in old[-k:]] == [e[5] for e in new[:k]] and abs(old[-1][4] / new[3][4] - 1) < .15
        assert len(old) % 4 == 0


def sheet(part):
    p = _part(part)
    print(f"\n{('I. PERIHELION', 'II. APHELION')[part]}, {BARS[part]} bars. Tune is step:note.length")
    starts = dict(p.s)
    kit = {}
    for bar, style, i, limit, g in drums(part):
        kit.setdefault(bar, []).append(style + (f"/{limit}" if limit < 16 else ""))
    for b in range(BARS[part]):
        if b in starts:
            print(f"-- {b}: {starts[b]}")
        a = b * 16
        here = [e for e in p.n if a <= e[0] < a + 16]
        ch = " ".join(c for s, l, c in p.h if a <= s < a + 16) or "'"
        sharp = any("#" in c.split("maj9")[0] or c[0] in "EAB" and c[1:2] != "b" for s, l, c in p.over(b, 1))
        who = next((v for v in (*LEADS, "tine", "dulcimer") if any(e[1] == v for e in here)), None)
        tune = [e for e in here if e[1] == who]
        many = len({e[0] for e in tune}) < len(tune)
        line = "chords" if many else " ".join(f"{e[0] - a:g}:{name(e[2], sharp)}.{e[3]:.3g}" for e in tune)
        bass = " ".join(name(e[2], sharp) for e in here if e[1] in BASSES)
        print(f"{b:4} {ch:20} {','.join(kit.get(b, ['-'])):10} {bass:28} {who or '':9} {line}")


if __name__ == "__main__":
    import sys
    if "rubs" in sys.argv:
        for q in (0, 1):
            for r in rubs(q):
                print(q, r[0] / 16, r[0], name(r[1]), round(r[2], 1), r[3], r[4])
        sys.exit()
    check()
    for q in (0, 1):
        sheet(q)
        ns = notes(q)
        print({v: sum(e[1] == v for e in ns) for v in VOICES if any(e[1] == v for e in ns)})
    print("\nall checks pass")
