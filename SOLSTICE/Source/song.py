"""SOLSTICE. 165 BPM, D minor opening into F major. One cell (three short steps, then a long note) that climbs.

python song.py          renders everything into build/
python song.py BUS ...  renders only those parts, then mixes again
"""
import sys, subprocess as sp
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
ENGINE = Path(__file__).resolve().parents[2] / "engine"; sys.path.insert(0, str(ENGINE)); sys.dont_write_bytecode = True
import numpy as np
import kit, bright
from voices import S, note, hp, lp, bp, sin, tm, ease
from pattern import p, breaks, strokes, rng
from space import space
from form import Form, Section
from edits import Editor

U = 15 / 165; BARS = 124; N = round(BARS * 16 * U * S); OUT = Path(__file__).resolve().parent / "build"
# ---- score
NIGHT = [(26, (53, 57, 60, 64)), (34, (53, 57, 60, 62)), (31, (53, 58, 62, 69)), (33, (52, 55, 62, 64))]       # two bars each
DAY = [(34, (53, 57, 60, 62)), (36, (52, 55, 60, 62)), (33, (52, 55, 60, 64)), (26, (53, 57, 60, 64)),
       (34, (53, 57, 62, 65)), (36, (52, 55, 60, 67)), (29, (53, 57, 60, 67)), (29, (57, 60, 62, 67))]         # one bar each
DUSK = [(0, 69, 3), (3, 74, 3), (6, 76, 4), (10, 77, 7), (20, 76, 4), (24, 74, 2), (26, 72, 6), (32, 74, 3), (35, 77, 3), (38, 76, 4), (42, 74, 7),
        (52, 69, 4), (56, 72, 8), (64, 70, 3), (67, 74, 3), (70, 77, 4), (74, 79, 8), (84, 77, 4), (88, 74, 8), (96, 76, 3), (99, 79, 3), (102, 81, 11),
        (116, 79, 2), (118, 76, 4), (122, 73, 6)]
DAWN = [(0, 74, 3), (3, 77, 3), (6, 81, 4), (10, 84, 8), (20, 81, 2), (22, 79, 2), (24, 76, 3), (27, 79, 5), (32, 72, 3), (35, 76, 3), (38, 79, 4), (42, 81, 8),
        (52, 77, 2), (54, 79, 2), (56, 81, 8), (64, 74, 3), (67, 77, 3), (70, 81, 4), (74, 86, 8), (84, 84, 2), (86, 81, 2), (88, 79, 4), (92, 76, 4),
        (96, 72, 3), (99, 77, 3), (102, 81, 4), (106, 84, 12), (120, 81, 2), (122, 79, 2), (124, 77, 4)]
SCALE = [0, 2, 3, 5, 7, 8, 10]


def flip(tune, about=1):
    """Upside down inside D minor."""
    out = []
    for a, n, d in tune:
        o, k = divmod(n - 74, 12); deg = min(range(7), key=lambda i: abs(SCALE[i] - k)) + 7 * o; q, r = divmod(about - deg, 7)
        out.append((a, 74 + 12 * q + SCALE[r], d))
    return out


FLIP = flip(DUSK)[:-3] + [(116, 76, 2), (118, 79, 4), (122, 76, 6)]


def stretch(tune, k): return [(a * k, n, d * k) for a, n, d in tune if a * k < 128]


def light(bar): return 56 <= bar < 80 or 88 <= bar
def chord(bar):
    if bar >= 116: return DAY[7]
    if light(bar): return DAY[bar % 8]
    r, c = NIGHT[bar % 8 // 2]; return (r, (52, 55, 61, 64)) if bar % 8 == 7 else (r, c)


END = {15: 12, 31: 10, 47: 8, 63: 8, 79: 12, 87: 14, 103: 12, 111: 10}                                    # where the beat drops out early
BEAT = {0: None, 8: "ghosts", 16: "roll", 24: "ride", 32: "tear", 40: "tear", 48: None, 56: "ghosts", 64: "tear", 72: "burn", 80: "half", 88: "ride", 96: "burn", 104: "roll", 112: None, 120: None}
def style(bar): return "ghosts" if 4 <= bar < 8 else BEAT[bar // 8 * 8]


class Bus:
    def __init__(self, name): self.a = np.zeros((N + 8 * S, 2), "f4"); self.R = rng("solstice", name)
    def put(self, bar, at, x, g=1., pan=0., dur=None, fade=.05, shift=0.):
        i = max(0, round(((bar * 16 + at) * U + shift) * S)); x = x[:len(self.a) - i] * g
        if dur is not None:
            m = min(len(x), int((dur * U + fade) * S)); w = min(m, int(fade * S)); x = x[:m].copy(); x[-w:] *= np.linspace(1, 0, w)[:, None] ** 1.5
        self.a[i:i + len(x)] += x * np.sqrt([1 - pan, 1 + pan]) if pan else x
    def tune(self, bar, tune, voice, g, up=0, hold=.95, touch=lambda i, n, d: 1 if i % 4 == 0 else 0):
        for i, (a, n, d) in enumerate(tune):
            v = self.R.uniform(.88, 1.0) * (1 if d > 3 else .9)
            self.put(bar, a, note(voice, n + up, d * U * hold, v, touch(i, n, d)), g, 0, None, shift=self.R.uniform(0, .006))


def pads(b):
    for bar in range(120):
        r, c = chord(bar)
        if bar and chord(bar - 1) == (r, c) and bar not in (56, 88, 112): continue
        n = 1
        while bar + n < 120 and chord(bar + n) == (r, c): n += 1
        level = .8 if bar < 16 else .9 if 48 <= bar < 64 else .55 if style(bar) else 1.
        for k, m in enumerate(c):
            voice = "strings" if 64 <= bar < 80 or 88 <= bar < 104 else "choir" if bar < 8 or 48 <= bar < 56 or bar >= 112 else None
            pan = (-.6, .5, -.25, .7)[k]
            if voice: b.put(bar, 0, note(voice, m, n * 16 * U + .5, .8, k % 2), .5 * level, pan * .5)
            b.put(bar, 0, bright.light(m, "w", 0, min(n * 16 * U + 1.2, 7.)), .62 * level, pan, n * 16, 1.1)


def keys(b):
    def piano(bar, tune, g, up=0):
        for a, n, d in tune: b.put(bar, a, bright.key(n + up, 0), g * b.R.uniform(.85, 1), (n - 74) * .02, d + 10, .5, b.R.uniform(0, .01))
    def tine(bar, tune, g, up=0):
        for a, n, d in tune: b.put(bar, a, bright.key(n + up, 1), g * b.R.uniform(.85, 1), (74 - n) * .02, d + 5, .3)
    piano(4, DUSK[:4], .8); piano(6, [(a - 64, n, d) for a, n, d in DUSK[13:17]], .8)
    piano(8, DUSK, 1); piano(24, DUSK, .5, -12); piano(48, stretch(DUSK, 2)[:12], 1.1); tine(56, DAWN[:15], .8)
    piano(80, FLIP, .8); piano(104, DAWN, .75); piano(112, [(0, 72, 6), (6, 77, 6), (12, 81, 8), (20, 84, 24), (48, 81, 4), (52, 79, 4), (56, 77, 40)], .9)
    comp = p("k . . k . . k . | . . k . . k . . | k . . k . . . k | . k . . k . . .")                    # chords answering the beat
    for bar in [*range(16, 48), *range(64, 80), *range(88, 112)]:
        for a, d, _ in comp(bar):
            for k, m in enumerate(chord(bar)[1]): b.put(bar, a, bright.key(m, 1), .30 * b.R.uniform(.8, 1.05), (-.5, .3, -.2, .5)[k], 3.4, .12, .004 * k)


def lead(b):
    b.tune(24, DUSK, "lead_far", .8, 0); b.tune(32, DUSK, "lead_sun", 1.); b.tune(40, FLIP, "lead_sun", .95)
    b.tune(56, [n for n in DAWN if n[0] >= 64], "lead_far", .7)
    for bar in (64, 72, 88, 96): b.tune(bar, DAWN, "lead_sun", 1.)
    for bar in (72, 96): b.tune(bar, DAWN, "lead_far", .42, -12)
    under = [(0, 62, 15), (16, 64, 15), (32, 60, 15), (48, 65, 15), (64, 62, 15), (80, 64, 15), (96, 65, 15), (112, 69, 14)]
    for bar in (88, 96): b.tune(bar, under, "brass", .42)
    b.tune(80, stretch(DUSK, 2)[:12], "bow", .7, -12)


def arps(b):
    run = p("0 2 1 3 2 . 3 1 0 2 3 . 1 2 0 3 | 0 1 3 2 . 1 2 3 1 . 0 2 3 1 2 .").every(4, lambda x: x.rev())
    slow = p("0 . . 2 . . 1 . . 3 . . 2 . . .").turn(2)
    for bar in range(120):
        c = [m + 12 for m in chord(bar)[1]]
        if 16 <= bar < 48 or 64 <= bar < 80 or 88 <= bar < 112:
            for a, d, v in run(bar): b.put(bar, a, bright.light(c[int(v)], "s"), .5 * (1 if a % 4 == 0 else .72), .7 * sin(bar / 5 + a / 23), 3, .06)
        if bar < 16 or 48 <= bar < 64 or 80 <= bar < 88 or bar >= 104:
            for a, d, v in slow(bar): b.put(bar, a, bright.light(c[int(v)] + 12 * (bar % 3 == 2), "p"), .55 * b.R.uniform(.7, 1), .8 * sin(bar / 7 + a / 11), 14, .4)
        if 72 <= bar < 80 or 96 <= bar < 104:
            for a, d, v in p("0(5,16)")(bar): b.put(bar, a, note("dulcimer", c[int(a) % 4] + 12, .3, .7, 0), .4, -.4)


def bass(b):
    walk = p("r _ _ _ _ _ _ . . . r _ _ _ _ . | r _ _ _ _ . f _ _ . r _ _ _ o . | r _ _ r _ _ _ _ _ . r _ _ _ _ . | r _ _ _ _ . . . r _ f _ _ _ o .")
    for bar in range(8, 119):
        r = chord(bar)[0]; r += 12 * (r < 29); kind = style(bar); end = END.get(bar, 16)
        if 48 <= bar < 56 or bar >= 112: hits = [(0, 15.7 if light(bar) else 31.7, "r")] if bar % 2 == 0 or light(bar) else []; tone = 0
        elif kind == "ghosts": hits = [(0, 15.5, "r")]; tone = 0
        elif kind == "half": hits = [(0, 9.5, "r"), (11, 4.5, "o")]; tone = 3
        else: hits = walk(bar); tone = {"roll": 1, "ride": 1, "tear": 2, "burn": 3}[kind]
        for a, d, v in hits:
            if a < end: b.put(bar, a, bright.low(r + {"r": 0, "f": 7, "o": 12}[v] - 12 * (r > 36), tone), 1, 0, (d if d > 16 else min(d, end - a)) - .2, .02)


def fx(b):
    for bar in (16, 32, 64, 88):
        t = tm(2.2); b.put(bar, 0, (sin(np.cumsum(38 + 120 * np.exp(-t / .05)) / S) * np.exp(-t / .5) * ease(t / .003))[:, None] * np.ones(2), .5)
    for bar in (16, 32, 48, 64, 72, 88, 96): b.put(bar, 0, kit.crash_hit(b.R, 2.7), .5, .15)
    for bar, n in ((14, 2), (30, 2), (60, 4), (86, 2)):
        t = tm(n * 16 * U * .98); a = t / t[-1]; z = b.R.normal(size=(len(t), 2))
        b.put(bar, 0, (bp(z, 500, 2300) * (1 - a[:, None]) + bp(z, 3000, 14000) * a[:, None] ** 2) * (a ** 2 * np.minimum(1, (1 - a) / .03))[:, None], .5)
    z = b.R.normal(size=b.a.shape); g = np.interp(np.arange(len(z)) / S / U / 16, [0, 2, 14, 17, 46, 49, 62, 64, 108, 114, 122, 124], [0, 1, 1, .3, .3, 1, 1, .25, .25, 1, 1, 0])[:, None]
    b.a += (bp(z, 350, 1100) * .018 + bp(z, 2400, 7000) * .004) * g


# ---- drums
CUT = {"ghosts": dict(kit=3, wild=.05, hold=.8), "roll": dict(kit=1, wild=.15, hold=.85), "ride": dict(kit=0, wild=.2, hold=.75),
       "tear": dict(kit=0, wild=.75, hold=.3), "burn": dict(kit=1, wild=.9, hold=.3, step=1), "half": dict(kit=5, wild=.3, hold=.3)}
CUTS = {k: breaks(seed=5, bars=4 if k in ("tear", "burn") else 2, **v) for k, v in CUT.items()}
TOP = {"roll": p("[h . h .]*4 | [h . h s]*4") | p("r(5,16)").turn(3) | p(". . . . . . . . . . . . . . o .").every(2, lambda x: x.late(-8)),
       "ride": p("R . r . r . R . r . r . R . r . | r . R . r . r . R . r . r . R .") | p("s(3,16,5)").turn(1) | p(". | . | . | . . . . . . . o"),
       "tear": p("[. . h .]*4").every(4, lambda x: x.ply(2)) | p("r(7,16)").turn(5).drop(.2) | p(". . . . . . o ."),
       "burn": p("r . o . r . o . r . o . r . o .") | p("s(5,16)").turn(3) | p("t . . . | . | . | . . . t t . t t").when(lambda b: b % 8 < 4, lambda x: x.drop(1)),
       "half": p("[. . h .]*4") | p("k . . <. k> . . k . . . <k .> k . . <. k> . | k . . . . . . k . . k . . . . .") | p(". . . . . . . . S . . . . . . .") | p("R(3,16)").turn(2), "ghosts": p(".")}
LEVEL = dict(h=("hat", .14, -.34), s=("shaker", .13, .5), r=("ride", .11, .36), R=("ride", .24, .36), o=("open", .19, -.3), t=("tom", .42, 0), k=("kick", .8, 0), S=("snare", .92, -.04))
GAIN = dict(ghosts=(.8, 0), roll=(.5, 1), ride=(.4, 1), tear=(.68, .95), burn=(.74, .98), half=(.42, 0))


def pattern(bar):
    s = style(bar); end = END.get(bar, 16); g, layer = GAIN[s]; ev = []; cuts = CUTS[s]; R = rng("new", bar); swing = lambda a: a + .03 * (a % 2 == 1)
    for a, d, v in cuts(bar):
        if a < end: ev.append((swing(a), dict(chop=v["chop"], index=v["index"], steps=min(d, end - a), pitch=v["pitch"], rev=v["rev"]), g * v["v"], v.get("pan", 0), 0, 0))
    if layer:
        for a, _, k in strokes(cuts)(bar):
            if a >= end: continue
            w = kit.LEVEL.get(k, .5) * layer * (1 if a % 4 == 0 else .82) * R.uniform(.95, 1.05)
            if k in "Kk": ev.append((swing(a), dict(hit="kick", var=int(R.integers(4))), w, 0, 0, min(1, w * 1.08)))
            else: ev.append((swing(a), dict(hit="snare2" if s == "burn" else "snare", var=int(R.integers(4))), w, -.04, .0015, .4 * w))
    for a, d, k in TOP[s](bar):
        name, w, pan = LEVEL[k]
        if a < end: ev.append((swing(a), dict(hit=name, var=3 if k == "R" else int(R.integers(3))), w * R.uniform(.82, 1.1) * (.65 if a % 2 == 1 and k in "hs" else 1), pan, 0, w if k == "k" else .4 if k == "S" else 0))
    return ev


def beat(b):
    b.pump = np.zeros(len(b.a), "f4"); t = tm(.18); shape = ease(t / .004) * (.5 + .5 * np.cos(np.pi * np.clip((t - .035) / .143, 0, 1)))
    for bar in range(4, 112):
        if not style(bar): continue
        for at, src, g, pan, shift, key in pattern(bar):
            x = kit.hit(src["hit"], src["var"]) if "hit" in src else kit.chop(src["chop"], src["index"], src["steps"] * U, src["pitch"], src["rev"])
            b.put(bar, at, x, g, pan, None, 0, shift)
            if key: i = max(0, round((bar * 16 + at) * U * S) - 190); np.maximum(b.pump[i:i + len(t)], shape * key, out=b.pump[i:i + len(t)])


LIFT = [0.32, -0.74, 0.44, 0.18, 0.99, 0.87, 0, -0.58, 1.33, 2.47, -0.94, 0.15, 2.13, 0.23, 0]    # dB for the drums, every 8 bars


def echo(x, g, d=3):
    z = bp(x, 400, 5000); out = x.copy()
    for j, w in enumerate((.26, .17, .1, .06)):
        n = round(U * S * d * (j + 1)); out[n:] += z[:-n, ::-1] * np.array([w, .3 * w] if j % 2 else [.3 * w, w]) * g
    return out


def mix():
    L = lambda n: np.load(OUT / f"{n}.npy"); d = L("beat"); pump = L("pump")[:, None]; q = 8 * 16 * U * S
    d = d * 10 ** (np.interp(np.arange(len(d)), np.ravel([(i * q, i * q + q - 200) for i in range(15)]), np.repeat(LIFT, 2)) / 20)[:, None]
    D = np.tanh(1.15 * d) * .74; B = hp(L("bass"), 22) * .30 * (1 - .82 * pump)
    P = hp(L("pads"), 150) * .17; K = echo(hp(L("keys"), 110) * .27, .5); T = echo(hp(L("lead"), 150) * .62, .8); A = echo(hp(L("arps"), 200) * .20, .7); F = L("fx") * .3
    send = .55 * P + .42 * K + .24 * T + .5 * A + .35 * F
    small = 0.1641 * space(D, .6, .28, bass=.8, air=.6, lo=300, hi=9500, pre=.004, early=.9, drift=2, seed=4)
    big = 1.2134 * space(send, 3.6, 1.1, bass=1.1, air=.5, lo=260, hi=8500, pre=.03, early=.5, drift=11, seed=9)
    x = D + small + B + (P + F) * (1 - .4 * pump) + (K + A + T) * (1 - .25 * pump) + big * (1 - .35 * pump); x = x[:N].astype("f4")
    form = Form([Section(n, 0, 32 * 16 * U, []) for n in "abc"] + [Section("d", 0, 28 * 16 * U, [])]); form.cue[-1] = N; form.length = N
    e = Editor(x, form)
    for s, b in (("a", 16), ("b", 0), ("c", 0), ("c", 24)): e.lift(s, b)
    x[-6 * S:] *= np.cos(np.linspace(0, np.pi / 2, 6 * S))[:, None] ** 1.3; x[:480] *= np.linspace(0, 1, 480)[:, None]
    assert np.isfinite(x).all(); x.tofile(OUT / "premaster.raw")
    (OUT / "master.txt").write_text(f"split {N}\nlufs -10.8 -10.8\nlevelling .22 .22\nfloor -8\nwidth 1.1\n")
    exe = OUT / "master"; sp.check_call(["g++", "-O3", "-march=native", "-ffast-math", ENGINE / "master.cpp", "-o", exe])
    print(sp.check_output([exe, OUT / "premaster.raw", OUT / "master.raw", OUT / "master.txt"], text=True).strip())
    sp.check_call(["ffmpeg", "-y", "-v", "error", "-f", "f32le", "-ar", str(S), "-ac", "2", "-i", OUT / "master.raw", "-metadata", "title=SOLSTICE",
                   "-c:a", "flac", "-sample_fmt", "s32", "-bits_per_raw_sample", "24", OUT / "SOLSTICE.flac"])
    sp.check_call([sys.executable, ENGINE / "listen.py", OUT / "SOLSTICE.flac", "--out", OUT, "--name", "Spectrogram - SOLSTICE"], stdout=sp.DEVNULL)


def render(name):
    b = Bus("beat_new" if name == "beat" else name); globals()[name](b); assert np.isfinite(b.a).all()
    np.save(OUT / name, b.a)
    if name == "beat": np.save(OUT / "pump", b.pump)
    return name


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    with ProcessPoolExecutor(4) as pool:
        for name in pool.map(render, sys.argv[1:] or "pads lead keys beat arps bass fx".split()): print(name, flush=True)
    mix()
