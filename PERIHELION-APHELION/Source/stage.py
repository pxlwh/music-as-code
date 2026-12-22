"""Renders notes, drums and moves into stems.

python stage.py PART BAR0 BAR1 [--stems]   one chunk, with every tail
python stage.py all [WORKERS] [PART]       every chunk, stems only, for join.py

A chunk renders only the events that start inside it. Everything up to the stems is either
linear (filters, echo, reverb) or a gain that depends on absolute time (sidechain, pad carving,
hush), so chunks overlap-add to the same stems as one long render. Nonlinear and mix-wide work
is in glue() below and in join.py.
"""
import sys, time, zlib
from collections import OrderedDict, defaultdict
from functools import lru_cache
from pathlib import Path
import numpy as np
from scipy import signal as ss
from timeline import S, BARS, LENGTH, sample, secs, when
import kit, score, voices

# ---------------------------------------------------------------- tuning tables
# voice: bus, gain in I, gain in II, pan, width, highpass Hz, room, hall, echo steps, send, feedback
VOICE = {
    "lead_sun": ("lead",  .57, .46,  .00, 1.3, 170, .22, .32, 3, .20, .42),
    "lead_far": ("lead",  .40, .42, -.04, 1.2, 130, .08, .52, 3, .28, .55),
    "tine":     ("keys",  .44, .47, -.18, 1.4, 130, .22, .24, 3, .16, .40),
    "dulcimer": ("keys",  .46, .34,  .24, 1.5, 180, .24, .30, 3, .20, .45),
    "carrier":  ("still", .30, .30,  .10, 1.0, 200, .12, .20, 4, .16, .40),
    "choir":    ("pad",   .38, .36,  .00, 1.5, 170, .16, .44, 0, 0, 0),
    "strings":  ("pad",   .40, .36,  .00, 1.7, 150, .16, .36, 0, 0, 0),
    "brass":    ("pad",   .64, .34,  .05, 1.3, 130, .18, .26, 0, 0, 0),
    "stab":     ("keys",  .38, .36, -.10, 1.6, 150, .16, .34, 3, .36, .58),
    "bow":      ("pad",   .32, .34,  .20, 1.3, 140, .06, .60, 0, 0, 0),
    "bell":     ("keys",  .34, .36, -.28, 1.2, 190, .08, .55, 6, .30, .55),
    "reese":    ("bass",  .48, .40,  .00, 1.0,  24, .02, .00, 0, 0, 0),
    "sub":      ("bass",  .36, .36,  .00, 0.0,  24, .00, .00, 0, 0, 0),
    "organ":    ("bass",  .44, .49,  .00, 0.6,  28, .04, .03, 0, 0, 0),
}
# The last note before a gap is thrown at the echo: send in I, send in II, feedback, gap in steps
THROW = {"stab": (.40, .62, .78, 5), "lead_far": (.40, .55, .72, 6), "bell": (.35, .55, .74, 6),
         "lead_sun": (.34, .40, .60, 6), "dulcimer": (.30, .40, .62, 8), "tine": (.24, .36, .62, 8)}

# drum: trim on top of the groove's own balance, room, hall
HIT = {"kick": (.90, .02, .00), "kick2": (.78, .03, .00), "snare": (1.0, .10, .03), "snare2": (1.0, .12, .05),
       "clap": (.76, .14, .10), "rim": (1.0, .14, .16), "ghost": (1.0, .12, .02), "hat": (1.7, .05, .00),
       "open": (1.3, .07, .01), "ride": (1.3, .08, .02), "crash": (.85, .12, .16), "tom": (1.0, .14, .08),
       "shaker": (1.0, .07, .01), "perc": (1.0, .16, .18)}
CHOP = ((1.0, .08, .01), (1.4, .10, .10))                   # the same for break slices, per part
DRUMS = (.68, .64)                                          # all drums, per part
STYLE = {"ghosts": (1.6, 2.2), "dust": (1.0, 3.5), "slab": (1.2, 1.2), "mark": (1.5, 2.0)}      # room and hall factors

# internal bus: stem, duck depth in I and II, how much of its mid the lead carves out in I and II
BUS = {"hits": ("drums", 0, 0, 0, 0), "chops": ("breaks", .22, .15, 0, 0), "bass": ("bass", .74, .64, 0, 0),
       "lead": ("lead", .22, .16, 0, 0), "keys": ("music", .38, .32, .16, .14),
       "pad": ("music", .60, .48, .36, .30), "still": ("music", .10, .06, 0, 0), "fx": ("fx", .34, .28, 0, 0),
       "wet": ("wet", .46, .34, .16, .10)}
DUCK = ((.45, 2.3), (.55, 2.0))                             # hold and release in steps, per part
CARVE = (1500, .75)                                         # centre Hz and Q of the lead's place

BELL = {"chops": ((3900, .6, -3.5), (3600, .6, -1.5)), "hits": ((5200, .6, -2.8), (3200, .6, -2.0)),
        "bass": ((115, .8, 0), (115, .8, -2.5))}
                                                            # Hz, Q and dB on an internal bus, per part

# stem: gain, drive of its soft saturation (join.py and the audition mix)
STEM = {"drums": (.92, 1.15), "breaks": (.84, 1.5), "bass": (.90, 1.25), "lead": (.95, .8),
        "music": (1.0, .7), "fx": (.80, .8), "wet": (1.0, .5)}
DRY = ("drums", "breaks", "bass", "lead", "music")

SPACE = ((1.6, 1.15), (.75, 1.25))                            # room and hall return, per part
RIDE = ([(0, 1.0), (4, .8), (118, .8), (126, 2.0), (136, 2.0)],   # hall send over the bars: it opens as
        [(0, 1.2), (4, 1.0), (84, 1.0), (98, 1.6), (104, 1.6)])    # each part empties towards its join
ECHO = ((210, 5200, .90), (190, 3900, .84))                 # band of the first echo, darkening per repeat
ECHO_HALL = .28
FX = ((.17, .20, .50), (.26, .20, .46))                     # riser, fall and impact level, per part

PRE = S // 4
STEMS = list(STEM)
CHUNKS = [(p, b, min(b + 8, BARS[p])) for p in (0, 1) for b in range(0, BARS[p], 8)]


def path(p, b0, b1, kind=""):
    return Path("build") / f"p{p}_{b0}_{b1}{kind}.npy"


def flt(x, hz, kind, n=2):
    return ss.sosfilt(ss.butter(n, hz, kind, fs=S, output="sos"), x, axis=0).astype("f")


def around(x, hz, q):
    """The part of x near hz, in phase with it: add or subtract some for a bell curve."""
    return ss.lfilter(*ss.iirpeak(hz, q, fs=S), x, axis=0).astype("f")


# ---------------------------------------------------------------- score, read once for the whole part
@lru_cache(None)
def notes(p):
    """Notes in time order with the empty steps that follow each one in its own voice."""
    out, onset = [], {}
    for n in sorted(score.notes(p), key=lambda n: -n[0]):
        step, voice, _, steps = n[:4]
        t = onset.setdefault(voice, [1e9, 1e9])
        if step < t[0] - .3:
            t[1], t[0] = t[0], step
        out.append((n, t[1] - step - steps))
    return out[::-1]


@lru_cache(None)
def drums(p):
    out = []
    for bar, style, inside, limit, gain in score.drums(p):
        rng = np.random.default_rng([p, bar, zlib.crc32(style.encode())])
        out.append((bar, style, gain, kit.groove(p, style, inside, limit, rng)))
    return out


@lru_cache(None)
def keys(p):
    """(seconds, strength, step length) of everything that ducks, in this part's time, with the
    other part's on both sides because tails ring across the joins."""
    def own(q):
        return [(float(when(q, bar * 16 + e[0])) + e[4], e[5] * min(gain, 1), secs(q, bar * 16 + e[0], 1), q)
                for bar, _, gain, events in drums(q) for e in events if e[5] > 0]
    here, there = LENGTH[p] / S, LENGTH[1 - p] / S
    return own(p) + [(t + d, k, u, q) for d in (here, -there) for t, k, u, q in own(1 - p)]


def duck(p, o, n):
    """Sidechain curve for n samples starting at absolute sample o. Overlaps take the maximum."""
    y = np.zeros(n, "f")
    for t, k, step, q in keys(p):
        hold, rel = (DUCK[q][0] * step, DUCK[q][1] * step)
        a, L = round((t - .004) * S) - o, round((.006 + hold + rel) * S)
        if a >= n or a + L <= 0:
            continue
        x = np.arange(L) / S
        c = np.minimum(.5 - .5 * np.cos(np.pi * np.clip(x / .006, 0, 1)),
                       (.5 + .5 * np.cos(np.pi * np.clip((x - .006 - hold) / rel, 0, 1))) ** 1.2) * min(k, 1)
        i, j = max(a, 0), min(a + L, n)
        np.maximum(y[i:j], c[i - a:j - a], out=y[i:j])
    return y


def carve(p, o, n):
    """1 while a lead sings, with soft edges."""
    y = np.zeros(n, "f")
    for (step, voice, _, steps, *_), _ in notes(p):
        if VOICE[voice][0] != "lead":
            continue
        a, held = round((float(when(p, step)) - .05) * S) - o, secs(p, step, steps)
        L = round((held + .65) * S)
        if a >= n or a + L <= 0:
            continue
        x = np.arange(L) / S
        c = .5 - .5 * np.cos(np.pi * np.clip(np.minimum(x / .09, (held + .65 - x) / .6), 0, 1))
        i, j = max(a, 0), min(a + L, n)
        np.maximum(y[i:j], c[i - a:j - a], out=y[i:j])
    return y


def hush(p, o, n):
    y = np.ones(n, "f")
    for kind, step, steps, _ in score.moves(p):
        if kind == "hush":
            a, b = sample(p, step) - o, sample(p, step + steps) - o
            x = np.arange(n)
            y = np.minimum(y, np.clip(np.maximum((a + 480 - x) / 480, (x - b + 144) / 144), 0, 1).astype("f"))
    return y


# ---------------------------------------------------------------- sounds
class Cache(OrderedDict):
    """Least recently used arrays, limited by size."""
    def __init__(self, limit):
        super().__init__()
        self.limit, self.size = limit, 0

    def get(self, key, make):
        if key in self:
            self.move_to_end(key)
        else:
            self[key] = x = make()
            self.size += x.nbytes
            while self.size > self.limit and len(self) > 1:
                self.size -= self.popitem(last=False)[1].nbytes
        return self[key]


SOUND = Cache(500 << 20)


def tone(voice, midi, seconds, vel, var, step):
    """One note, shaped for its place in the mix. Velocity is cached in steps of 1/20, and where
    the reese stands in its four-bar sweep in steps of 1/16."""
    v, d = max(1, round(vel * 20)) / 20, round(round(seconds / .005) * .005, 3)
    at = (step // 4 % 16 / 16,) if voice == "reese" else ()
    x = SOUND.get((voice, midi, d, v, var, *at), lambda: place(voices.note(voice, midi, d, v, var, *at), voice))
    return x, vel / v


def place(x, voice):
    _, _, _, pan, width, low, *_ = VOICE[voice]
    x = flt(x, low, "highpass")
    m, s = x.mean(1), (x[:, 0] - x[:, 1]) * width / 2
    x = (np.stack([m + s, m - s], 1) * np.sqrt([1 - pan, 1 + pan])).astype("f")
    x[-240:] *= np.linspace(1, 0, min(240, len(x)), dtype="f")[:, None]
    return x


def sweep(p, step, steps, up):
    """Breath through a moving band: up into a downbeat, or falling away from one."""
    d = secs(p, step, steps)
    n = round(d * S)
    a = np.arange(n, dtype="f") / n
    rng = np.random.default_rng([p, int(step * 4), up])
    z = rng.normal(size=(n, 2)).astype("f")
    lo, hi = ((320, 6500), (180, 4200))[p]
    where = np.log2(lo) + (np.log2(hi / lo)) * (a ** 1.3 if up else (1 - a) ** 1.6)
    out = np.zeros((n, 2), "f")
    centres = np.geomspace(lo, hi, 9)
    gap = np.log2(centres[1] / centres[0])
    for c in centres:
        w = np.exp(-.5 * ((where - np.log2(c)) / gap / .8) ** 2)
        out += flt(z, [c * .8, min(c * 1.25, 20000)], "bandpass", 1) * w[:, None]
    grid = np.interp(np.arange(n) / S, when(p, step + np.linspace(0, steps, 257)) - when(p, step), np.linspace(0, steps, 257))
    pulse = 1 - (.38 if p == 0 else .2) * (.5 - .5 * np.cos(np.pi * grid)) * (a if up else 1 - a)
    env = (.03 + a ** 2.3) if up else np.exp(-3.4 * a) * (1 - a)
    edge = np.clip(np.minimum(np.arange(n) / 960, (n - np.arange(n)) / 480), 0, 1)
    out *= (env * pulse * edge)[:, None]
    loud = np.sqrt(np.convolve((out ** 2).mean(1)[::8], np.ones(600) / 600, "same").max())
    return (out * .4 / loud).astype("f")


@lru_cache(None)
def impact(p):
    t = np.arange(int(2.8 * S)) / S
    rng = np.random.default_rng(77 + p)
    x = np.sin(2 * np.pi * (36 * t + (3.4, 2.6)[p] * (1 - np.exp(-t / .055)))) * np.exp(-t / (.42, .62)[p])
    x = np.stack([x, x], 1) * .8
    z = rng.normal(size=(len(t), 2))
    x += flt(z, 1500, "lowpass") * (np.exp(-t / .07) * .8)[:, None]
    x += flt(z, [2400, 9000], "bandpass", 1) * (np.exp(-t / (.5, .3)[p]) * (.17, .06)[p])[:, None]
    for i, r in enumerate((1, 2.32, 3.17, 4.25, 6.63, 8.1)):
        a = np.sin(2 * np.pi * 116 * r * t + rng.uniform(0, 6)) * np.exp(-t * (1 + .5 * i)) * .07
        x += a[:, None] * np.sqrt([1 - (-1) ** i * .6, 1 + (-1) ** i * .6])
    return (x * np.clip(np.minimum(t / .002, (t[-1] - t) / .4), 0, 1)[:, None]).astype("f")


@lru_cache(None)
def space(kind):
    """Impulse response: noise whose bands fade at their own speed. Unit gain from 300 to 2000 Hz."""
    d, pre, build, bands = {
        "room": (1.5, .004, .004, ((160, 420, .55), (420, 1500, .75), (1500, 4500, .62), (4500, 11000, .36))),
        "hall": (7.5, .034, .110, ((170, 420, 4.6), (420, 1200, 5.4), (1200, 3000, 3.3), (3000, 7000, 1.5)))}[kind]
    t = np.arange(int(d * S)) / S
    rng = np.random.default_rng(zlib.crc32(kind.encode()))
    out = 0
    for i, (a, b, rt) in enumerate(bands):
        w = flt(rng.normal(size=(len(t), 2)), [a, b], "bandpass") / np.sqrt(rt)
        out = out + w * np.exp(-6.9 * t / rt)[:, None] * (1, .95, .62, .36)[i]
    out *= (1 - np.exp(-t / build))[:, None] * np.clip((t[-1] - t) / (d * .15), 0, 1)[:, None] ** 2
    if kind == "room":
        for i in range(9):
            out[int(rng.uniform(.006, .042) * S), i % 2] += .9 * abs(out).max() * .8 ** i
    f = abs(np.fft.rfft(out, axis=0)) ** 2
    out = np.pad(out / np.sqrt(f[int(300 * d):int(2000 * d)].mean(0)), ((int(pre * S), 0), (0, 0)))
    return out.astype("f")


def wet(x, kind):
    mix = x * .82 + x[:, ::-1] * .18
    return ss.oaconvolve(mix, space(kind), axes=0)[:len(x)].astype("f")


# ---------------------------------------------------------------- one chunk
def events(p, b0, b1):
    """(start sample, sound, bus, gain, pan, room, hall, echo, step) for all that starts in here."""
    first, last = (-1e9 if b0 == 0 else b0 * 16), (1e9 if b1 == BARS[p] else b1 * 16)
    here = lambda step: first <= step < last
    out = []
    for (step, voice, midi, steps, vel, pan, var), gap in notes(p):
        if not here(step) or vel <= 0:
            continue
        bus, *level, _, _, _, room, hall, every, send, back = VOICE[voice]
        if voice in THROW and gap >= THROW[voice][3]:
            send, back = max(send, THROW[voice][p]), max(back, THROW[voice][2])
        if bus == "still":                                  # the carrier must not change at the joins
            room, hall = room / SPACE[p][0], hall / SPACE[p][1] / np.interp(step / 16, *zip(*RIDE[p]))
        x, g = tone(voice, midi, secs(p, step, steps), vel, var, step)
        if voice == "sub" and steps > 20:                   # long floors sink away, they do not switch off
            t = np.arange(len(x), dtype="f") / (secs(p, step, steps) * S)
            x = x * (.5 + .5 * np.cos(np.pi * np.clip((t - .5) / .5, 0, 1)))[:, None]
        out.append((sample(p, step), x, bus, g * level[p], pan, room, hall, (every, send, back), step, voice))
    for bar, style, gain, evs in drums(p):
        if not b0 <= bar < b1:
            continue
        r0, h0 = STYLE.get(style, (1, 1))
        for step, src, g, pan, shift, _ in evs:
            step += bar * 16
            if "chop" in src:
                d = secs(p, step, src["steps"])
                x = kit.chop(src["chop"], src["index"], d, src.get("pitch", 0), src.get("rev", False))
                level, room, hall = CHOP[p]
                name = bus = "chops"
            else:
                x = kit.hit(src["hit"], src.get("var", 0))
                level, room, hall = HIT[src["hit"]]
                name, bus = src["hit"], "hits"
            out.append((int(np.rint((when(p, step) + shift) * S)), x, bus, g * gain * DRUMS[p] * level, pan,
                        room * r0, hall * h0, (0, 0, 0), step, name))
    for kind, step, steps, amount in score.moves(p):
        if not here(step) or kind not in ("riser", "fall", "impact"):
            continue
        x = impact(p) if kind == "impact" else sweep(p, step, steps, kind == "riser")
        out.append((sample(p, step), x, "fx", amount * FX[p][("riser", "fall", "impact").index(kind)], 0,
                    .08, .5 if kind == "impact" else .22, (0, 0, 0), step, kind))
    return out


def repeats(every, send, back):
    """Echoes until one falls below -34 dB of the dry note."""
    return min(12, int(1 + np.log(.02 / send) / np.log(back))) if every and send > .02 else 0


def render(p, b0, b1, log=None):
    """Stems of shape (len(STEMS), n, 2) and the absolute sample they start at."""
    evs = events(p, b0, b1)
    o = int(sample(p, b0 * 16)) - PRE
    end = max([sample(p, e[8] + repeats(*e[7]) * e[7][0]) + len(e[1]) for e in evs] + [sample(p, b1 * 16)])
    n = int(end) - o + len(space("hall")) + S
    bus = defaultdict(lambda: np.zeros((n, 2), "f"))
    ride = lambda step: np.interp(step / 16, *zip(*RIDE[p]))
    quiet = hush(p, o, n)
    power = defaultdict(float)
    for at, x, name, gain, pan, room, hall, (every, send, back), step, who in evs:
        a = max(at - o, 0)
        L = len(x)
        z = x * (np.sqrt(np.array([1 - pan, 1 + pan])) * gain).astype("f")
        if quiet[a:a + L].min() < 1:
            z = z * quiet[a:a + L, None]
        bus[name][a:a + L] += z
        power[who] += float(np.square(z[::4]).sum()) * 4
        if room:
            bus["room"][a:a + L] += z * np.float32(room)
        if hall:
            bus["hall"][a:a + L] += z * np.float32(hall * ride(step))
        for k in range(1, repeats(every, send, back) + 1):
            b = a + int(sample(p, step + k * every)) - int(sample(p, step))
            bus["tap", k][b:b + L] += z * np.float32(send * back ** (k - 1))

    lo, hi, darker = ECHO[p]
    echo = np.zeros((n, 2), "f")
    for k in [k for k in bus if k[0] == "tap"]:
        i = k[1]
        x = flt(bus.pop(k), [lo * 1.07 ** i, hi * darker ** i], "bandpass", 1)
        near = np.sqrt([1.62, .38]).astype("f")
        echo += (x[:, ::-1] if i % 2 else x) * (near if i % 2 else near[::-1])
    bus["hall"] += echo * ECHO_HALL
    bus["wet"] = wet(bus.pop("room"), "room") * SPACE[p][0] + wet(bus.pop("hall"), "hall") * SPACE[p][1] + echo

    pump, sing = duck(p, o, n)[:, None], carve(p, o, n)[:, None]
    out = np.zeros((len(STEMS), n, 2), "f")
    for name in list(bus):
        x = bus.pop(name)
        stem, depth, cut = BUS[name][0], BUS[name][1 + p], BUS[name][3 + p]
        if cut:
            x = x - around(x, *CARVE) * (sing * cut)
        if name in BELL:
            hz, q, db = BELL[name][p]
            x = x + around(x, hz, q) * np.float32(10 ** (db / 20) - 1)
        out[STEMS.index(stem)] += x * (1 - depth * pump) if depth else x
    if log is not None:
        total = sum(power.values()) + 1e-12
        log.update({k: 10 * np.log10(v / total + 1e-9) for k, v in power.items()})
    return out, o


# ---------------------------------------------------------------- shared with join.py
def glue(name, x):
    gain, drive = STEM[name]
    return (np.tanh(x * drive) * (gain / drive)).astype("f")


def mono_low(x, hz=125):
    side = flt((x[:, 0] - x[:, 1]) / 2, hz, "highpass", 4)
    mid = x.mean(1)
    return np.stack([mid + side, mid - side], 1).astype("f")


def job(args):
    p, b0, b1, stems, audition = args
    t = time.time()
    log = {}
    y, _ = render(p, b0, b1, log)
    if stems:
        np.save(path(p, b0, b1, "_stems"), y)
    if audition:
        mix = mono_low(sum(glue(k, x) for k, x in zip(STEMS, y)))[PRE:]
        np.save(path(p, b0, b1), mix)
    body = y[:, PRE:PRE + int(sample(p, b1 * 16) - sample(p, b0 * 16))]
    level = " ".join(f"{k} {10 * np.log10(np.mean(x * x) + 1e-12):.1f}" for k, x in zip(STEMS, body))
    share = " ".join(f"{k} {v:.0f}" for k, v in sorted(log.items(), key=lambda i: -i[1]))
    return f"p{p} {b0}-{b1} {time.time() - t:.1f}s | {level}\n    dry share: {share}"


def main():
    args = [a for a in sys.argv[1:] if a != "--stems"]
    Path("build").mkdir(exist_ok=True)
    if args[0] != "all":
        print(job((*map(int, args[:3]), "--stems" in sys.argv, True)))
        return
    from multiprocessing import get_context
    todo = [c for c in CHUNKS if len(args) < 3 or c[0] == int(args[2])]
    with get_context("fork").Pool(int(args[1]) if len(args) > 1 else 4) as pool:
        for line in pool.imap_unordered(job, [(*c, True, False) for c in todo]):
            print(line, flush=True)


if __name__ == "__main__":
    main()
