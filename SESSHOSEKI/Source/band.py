"""The band: four guitar performances through real amps, a coded bass, a coded kick and snare to put inside the real ones, and one room around everybody."""
import guitar as G, amps as AM, live as L, kit; import numpy as np; from functools import lru_cache; from scipy import signal as ss
from voices import S, bp, ease, hp, hz, lp, peq, tm
NOW = dict(bpm=200, up=5)
def tune(bpm, up, strings): NOW.update(bpm=bpm, up=up); G.OPEN["low"] = strings
def sec(b, a=0.): return (b * 16 + a) * (15 / NOW["bpm"])
#         amps (left/right pair, inner pair), speakers, how hard the string hits them, curve afterwards: (Hz, Q, dB)
RIGS = dict(main=(("5152ts", "6505red"), ("brutal", "even"), .13, [(170, .7, -5.), (1100, .7, 3.), (3400, .8, 4.)]),
            thick=(("5150boost", "5150boost"), ("brutal", "even"), .22, [(420, .8, -3.), (3600, .9, 2.5)]),
            bite=(("6505red", "jsx"), ("brutal", "godmode"), .2, [(160, .7, -5.), (300, .8, -2.), (1600, .7, 3.), (3800, .8, 4.)]))
def human(notes, R):
    """Down strokes land harder than up strokes, and no two chugs are the same."""
    out = []
    for i, (a, m, d, *h) in enumerate(notes): how, v = (h + ["", .92][len(h):])[:2]; mute = "mute" in how; out.append((a + R.normal(0, .018 if mute else .012), m, d, how, float(np.clip(v * (1 if a % 2 < .5 else .86) * R.normal(1, .07 if mute else .04), .3, 1.1)) if mute else v * R.normal(1, .04)))
    return out
def gate(y, dry, floor=.03, shut=.004, release=.07):
    """Listens to the clean string, as a pedal board gate does, and closes on the amp between chugs."""
    e = ss.sosfiltfilt(ss.butter(1, 55, fs=S, output="sos"), abs(dry)); e = e / np.percentile(e, 95); g = np.clip((e - shut) / (floor - shut), 0, 1) ** 1.2; g = np.log(g + 1e-5); k = np.arange(len(g)) / S / release; g = np.exp(np.maximum.accumulate(g + k) - k)      # opens at once, closes like a hand
    e = np.log(ss.sosfiltfilt(ss.butter(1, 38, fs=S, output="sos"), abs(dry)).clip(1e-7)); fall = np.arange(len(e)) / S / .3; top = np.maximum.accumulate(e + fall) - fall; return y * g * np.exp(1.1 * (e - top))     # each pick stroke stands up out of the one before
def real(notes, bpm, rig, seed=0, live=False, hands=range(4)):
    """Four performances through real heads: two hard left and right, two further in through the other amp."""
    heads, boxes, push, curve = RIGS[rig]; step = 15 / bpm; notes = sorted(notes, key=lambda q: q[0]); total = max(a + d for a, _, d, *_ in notes) * step + .8; out = 0
    for k in hands:
        R = np.random.default_rng([seed, k, 77]); played = sorted(human(notes, R), key=lambda q: q[0]); x = L.strings(played, step, R, total) if live else G.take(played, "low", step, R, .5, 0, total, 1., "dry")[0]; x = hp(x.astype("f8"), 75, 1); x = x / np.percentile(abs(x), 99) * push * (1 if k < 2 else .8)
        y = AM.amp(x, heads[k // 2]).astype("f8"); y = gate(y, x); y = ss.oaconvolve(y, AM.speaker(boxes[k // 2]))[:len(x)]; y = y / y.std()
        w = 1. if k < 2 else .65; w = w * (-1 if k % 2 == 0 else 1); out = out + (1. if k < 2 else .5) * np.stack([y * (1 - w) / 2, y * (1 + w) / 2], 1)
    out = lp(hp(out, 105, 3), 10500, 2)
    for f, q, db in curve: out = peq(out, f, q, db)
    return (out / np.percentile(abs(out), 99.9) * .5).astype("f4")
@lru_cache(None)
def air_(seconds=.42):
    """A small live room, left and right different: a few walls, then a short dark wash."""
    R = np.random.default_rng(12); n = int(seconds * 1.6 * S); t = np.arange(n) / S; x = R.standard_normal((n, 2)) * (np.exp(-6.9 * t / seconds) * ease((t - .006) / .02))[:, None]; x = lp(hp(x, 220, 2), 5200, 1); x = x / np.sqrt((x ** 2).sum(0))
    for _ in range(9): x[int(R.uniform(.004, .032) * S), int(R.integers(2))] += R.choice([-1, 1]) * R.uniform(.12, .3)
    return x
def room(x, wet): h = air_(); return (x + wet * np.stack([ss.oaconvolve(x[:, 0] * .7 + x[:, 1] * .3, h[:, 0])[:len(x)], ss.oaconvolve(x[:, 1] * .7 + x[:, 0] * .3, h[:, 1])[:len(x)]], 1)).astype("f4")
def bass(notes, bpm, seed=5):
    """The guitar's roots an octave down, picked hard: under 220 Hz clean and even, above it torn and clanky."""
    low = [(a, (min(m) if isinstance(m, tuple) else m) - 12, d, *([h[0].replace("harm:4", "").replace("mute", "")] if h else [""]), *h[1:]) for a, m, d, *h in notes if (min(m) if isinstance(m, tuple) else m) < 53 + NOW["up"]]; step = 60 / bpm / 4
    keep = G.OPEN["low"]; G.OPEN["low"] = (26, 33, 38, 43, 48, 53); total = max(a + d for a, _, d, *_ in low) * step + .3; q = sorted([(a, m, d, h or "pick", .95) for a, m, d, h, *_ in low]); x = G.take(q, "low", step, np.random.default_rng(seed), .8, 0, total, 1., "dry")[0]; G.OPEN["low"] = keep
    x = x / np.percentile(abs(x), 99.5); bot = lp(x, 210, 3); e = np.sqrt(lp(bot ** 2, 18, 1).clip(1e-7)); bot = bot / np.maximum(e, .06) * .22; f2 = np.tanh(3 * bot); top = ss.resample_poly(np.tanh(11 * ss.resample_poly(hp(x, 260, 2), 4, 1)), 1, 4)[:len(x)]; top = lp(peq(hp(top, 320, 2), 1100, .8, 4), 4200, 2); y = .75 * f2 + .22 * top; return np.stack([y, y], 1).astype("f4")
pk = lambda x: (x / (abs(x).max() + 1e-9)).astype("f4"); rn = lambda *k: np.random.default_rng([ord(c) for c in "".join(map(str, k))])
@lru_cache(None)
def drum(name, v=0):
    R = rn(name, v)
    if name == "kick":
        t = tm(.28); w = 2 * np.pi * np.cumsum(52 + 150 * np.exp(-t / .009) + 35 * np.exp(-t / .035)) / S; x = np.tanh(2. * np.sin(w) * np.exp(-t / .075)); click = bp(R.standard_normal(len(t)), 2600, 7500) * np.exp(-t / .0035) * 1.3 + np.sin(2 * np.pi * 3600 * t) * np.exp(-t / .002) * .5; return pk(np.stack([x + .55 * click] * 2, 1) * ease((.28 - t) / .03)[:, None])
    if name == "snare":
        a, b = kit.hit("snare", v % 4), kit.hit("snare2", (v + 1) % 4); n = int(.55 * S); x = np.zeros((n, 2)); x[:min(n, len(a))] += a[:n]; x[:min(n, len(b))] += .7 * b[:n]; t = np.arange(n) / S; body = np.sin(2 * np.pi * np.cumsum(188 + 60 * np.exp(-t / .012)) / S) * np.exp(-t / .07); x += .8 * body[:, None]; tail = lp(hp(R.standard_normal((n, 2)), 400), 7000) * (np.exp(-t / .11) * ease(t / .01))[:, None]; return pk(np.tanh(1.6 * x + .22 * tail))
