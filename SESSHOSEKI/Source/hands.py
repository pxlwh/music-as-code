"""How the band plays. Importing this gives live.py its left hand.
guitar   bends, dives, accents, and notes without "pick" are hammered on, pulled off or slid to on the same string
bass     line() writes a part of its own, bass() plays it with as much dirt as you ask for
drums    every hit has a strength that picks a recording really hit that hard
hook     Hook: one rhythm and one shape, then answers, new endings and leaps"""
import numpy as np, guitar as G, live as L; from functools import lru_cache
from band import S, ease, hp, lp, peq; from live import string, takes

# ---- guitar
def chain(ns, how, dur, v, R, last, let):
    """One string. ns: [(second after the stroke, midi, seconds, words)]; only the first is picked, the rest are the left hand."""
    m0 = ns[0][1]; T = takes(); root = min(T, key=lambda r: abs(m0 - r) + (.5 if r > m0 else 0)); i = R.choice([q for q in range(len(T[root])) if q != last.get(root)]); last[root] = i; x = string(T[root][i]); n = int((dur + 5 * let) * S); t = np.arange(n) / S; p = np.full(n, m0 - root + R.normal(0, .03)); y_ = np.ones(n); clicks = np.zeros(n)
    for k, (a, m, d, w) in enumerate(ns):
        u = t - a; o = u >= 0; q = np.full(n, float(m))
        if k: from_ = ns[k - 1][1]; took = .03 + .011 * abs(m - from_) if "slide" in w else .007; q = m + (from_ - m) * (1 - ease(u / took))
        elif w.get("slide") is not None: q = m + w["slide"] * (1 - ease(u / min(.035 + .012 * abs(w["slide"]), d / 2)))
        if "bend" in w: up = w["bend"] or 2.; took = min(.2, .5 * d); q = q - up * (1 - ease((u - .12 * took) / (.88 * took)))
        if "dive" in w: q = q + (w["dive"] or -12.) * np.clip((u - .4 * d) / (.6 * d), 0, 1) ** 1.5
        if "~" in w: q = q + .38 * ease((u - .16) / .2) * np.sin(2 * np.pi * 5.6 * u)
        p[o] = (q - root)[o]
        if k and "slide" not in w: y_ *= 1 + (.16 if m > ns[k - 1][1] else .1) * o * np.exp(-u.clip(0) / .25); j = int(a * S); z = min(n - j, 900); clicks[j:j + z] += (R.standard_normal(z) * np.exp(-np.arange(z) / 130) * (.10 if m > ns[k - 1][1] else .16))      # a finger landing, or flicking off
    y = np.interp(np.cumsum(4 * 2 ** (p / 12)), np.arange(len(x)), x, right=0.) * y_ + lp(clicks, 3500, 1); w = ns[0][3]
    if "harm" in w: k = int(w["harm"] or 4); T0 = S / float(L.hz(m0)); y = sum(np.interp(np.arange(n) + j * T0 / k, np.arange(n), y) for j in range(k)) / k * 2.2
    if "mute" in w:
        firm = R.uniform(.85, 1.2); out = 0; rest = y
        for f, d in ((4200, .014), (2000, .026), (900, .042), (380, .062)): top = L.ss.sosfilt(L.ss.butter(1, f, "high", fs=S, output="sos"), rest); out = out + top * np.exp(-t / d * firm); rest = rest - top
        y = (out + rest * np.exp(-t / .085 * firm)) * 1.25
    elif ">" in w: y = 1.08 * (y + .45 * hp(y, 2200, 1) * np.exp(-t / .05))      # an accent is a harder pick, so it is brighter first
    let *= R.uniform(.75, 1.3); e = max(0, int((dur - .004) * S)); g = np.ones(n); g[e:] = np.exp(-(t[e:] - t[e]) / let); dark = lp(y, 1400, 1); b = np.ones(n); b[e:] = np.exp(-(t[e:] - t[e]) / (.6 * let)); y = (dark + (y - dark) * b) * g
    y[-240:] *= np.linspace(1, 0, 240); return y * v
def strings(notes, step, R, total):
    out = np.zeros(int((total + .2) * S)); last = {}; notes = sorted(notes, key=lambda q: q[0]); W = [G.words(q[3]) for q in notes]; i = 0
    while i < len(notes):
        a, m, d, how, v = notes[i]; w = W[i]; j = i
        if not isinstance(m, tuple) and not {"mute", "dead", "harm", "dive"} & set(w):      # how far does one stroke carry
            while j + 1 < len(notes):
                b, q, _, _, _ = notes[j + 1]; z = W[j + 1]; prev = notes[j]
                if isinstance(q, tuple) or {"pick", "mute", "dead", "harm"} & set(z) or (b - prev[0] - prev[2]) * step > .05 or not 0 < abs(q - prev[1]) <= 5 or abs(q - m) > 9: break
                j += 1
        e = notes[j]; nxt = notes[j + 1][0] if j + 1 < len(notes) else e[0] + e[2] + 9; gap = (nxt - e[0] - e[2]) * step; end = nxt if gap < .6 * step else e[0] + e[2]; dur = max(.02, (end - a) * step); let = .016 if "mute" in w else .045 if gap < .05 else .11; up = a % 2 >= .5; ms = sorted(m) if isinstance(m, tuple) else [m]
        if "pick" not in w and not w.keys() & {"mute", "dead", "harm"} and i: v = v * .85      # an up stroke nobody asked for is a light one
        for c_, q in enumerate(ms):
            c = (len(ms) - 1 - c_ if up else c_) * R.uniform(.0012, .003); at = int(max(0., a * step + .001 + c) * S); ns = [((notes[k][0] - a) * step, notes[k][1] if k > i else q, max(.02, ((notes[k + 1][0] if k < j else end) - notes[k][0]) * step), W[k]) for k in range(i, j + 1)]
            y = chain(ns, how, dur, v * (.8 if c_ else 1.), R, last, let)[:len(out) - at]; out[at:at + len(y)] += y
        i = j + 1
    return lp(peq(peq(out, 900, .7, 4.), 5200, 1., -4.), 7500, 1)[:int(total * S)]
L.strings = strings

# ---- bass
def line(roots, style, scale, late=None):
    """A bass part under one chord a bar. hold: long and heavy. drive: eighths with an octave kick. walk: moves on every beat. Each bar leans into the next root."""
    near = lambda q: min(scale, key=lambda z: abs(z - q)); out = []
    for b, r in enumerate(roots):
        n = roots[(b + 1) % len(roots)] if b + 1 < len(roots) or late is None else late; step = n - 1 if n > r else n + 1 if n < r else r; into = near(step) if near(step) != n else step; st = style if isinstance(style, str) else style[b % len(style)]
        if st == "hold": out.append([(0, r, 11.8, "pick >"), (12, r, 1.9, "pick"), (14, into if n != r else r + 12, 1.8, "pick")])
        elif st == "drive": out.append([(a, q, 1.85, "pick >" if a in (0, 8) else "pick") for a, q in zip(range(0, 16, 2), (r, r, r + 12, r, r, r + 12, r, into if n != r else r + 7))])
        elif st == "walk": third = near(r + 3.5); out.append([(0, r, 5.8, "pick >"), (6, r + 12, 1.8, "pick"), (8, r + 7, 3.8, "pick >"), (12, third + (12 if third < r else 0), 1.9, "pick"), (14, into if n != r else r + 7, 1.8, "pick")])
        else: out.append([])
    return out
def bass(notes, bpm, seed=5, dirt=1.):
    """Clean and even below, torn on top, with the torn part on its own fader. Notes are written where the guitar is; it sounds an octave down."""
    low = [(a, (min(m) if isinstance(m, tuple) else m) - 12, d, *(h[:1] or ["pick"])) for a, m, d, *h in notes]; step = 15 / bpm; keep = G.OPEN["low"]; G.OPEN["low"] = (26, 33, 38, 43, 48, 53); total = max(a + d for a, _, d, _ in low) * step + .3
    x = G.take(sorted([(a, m, d, h, .95) for a, m, d, h in low]), "low", step, np.random.default_rng(seed), .8, 0, total, 1., "dry")[0]; G.OPEN["low"] = keep; ss = L.ss; x = x / np.percentile(abs(x), 99.5); bot = lp(x, 210, 3); e = np.sqrt(lp(bot ** 2, 18, 1).clip(1e-7)); bot = bot / np.maximum(e, .06) * .22; f2 = np.tanh(3 * bot)
    top = ss.resample_poly(np.tanh(11 * ss.resample_poly(hp(x, 260, 2), 4, 1)), 1, 4)[:len(x)]; top = lp(peq(hp(top, 320, 2), 1100, .8, 4), 4200, 2); y = .75 * f2 + .22 * dirt * top + .18 * (1 - min(1, dirt)) * hp(lp(x, 2500, 1), 200, 1); return np.stack([y, y], 1).astype("f4")

# ---- drums
KIT = dict(L.KIT, hat=("HihatClosed", 1, .35), bow=("RideR", 1, 1.6), tomm=("Tom3", 1, .9)); LOUD = dict(crash=.8, china=.5, open=.4, ride=.34, hat=.42, bow=.36); PAN = dict(crash=-.4, china=.4, open=-.35, ride=.4, hat=-.35, bow=.4)
@lru_cache(None)
def recordings(name):
    """Every stroke of this drum, softest first: (how hard it was, the sound)."""
    folder, _, sec_ = KIT[name]; xs = []
    for p in sorted((L.REAL / "kit").glob(f"{folder}_*.flac")): x = L.read(p, 2); x = x[L.start(x, .3 if name in ("kick", "snare") else .06):][:int(sec_ * S)].astype("f8"); xs.append((float(np.sqrt(np.mean(x[:4800] ** 2))), x))
    top = np.percentile([q for q, _ in xs], 90); xs = sorted([(min(1., q / top), x) for q, x in xs], key=lambda q: q[0]); out = []
    for q, x in xs:
        w = int(.3 * len(x)); x = x.copy(); x[-w:] *= np.linspace(1, 0, w)[:, None] ** 2; pk = abs(x).max(); hot = .5 + .5 * q      # the harder it was hit, the more it bites
        if name == "kick": x = peq(peq(peq(x, 62, .9, 4.), 380, .8, -8.), 4200, .7, 9.); x = np.tanh(1.8 * hot * x / abs(x).max())
        elif name == "snare": x = peq(peq(peq(x, 195, 1., 3.), 600, 1., -3.), 4800, .7, 4.); x = np.tanh(2. * hot * x / abs(x).max())
        elif name[:3] == "tom": x = peq(x, 420, .8, -4.)
        out.append((q, (x / abs(x).max()).astype("f4")))
    return out
SEEN = {}
def hit(name, v):
    """A stroke of strength v (0 to 1), never the same recording twice running."""
    xs = recordings(name); d = np.array([abs(q - v) for q, _ in xs]); near = np.argsort(d, kind="stable")[:min(5, max(3, len(xs) // 4))]; h = SEEN.setdefault(name, []); R = np.random.default_rng([len(h), len(name), ord(name[0])]); i = int(R.choice([q for q in near if q not in h[-2:]] or near)); h.append(i); return xs[i][1]

# ---- hooks
class Hook:
    """A rhythm and a shape kept apart. at, long: steps and lengths. deg: steps of the scale from the root of the bar."""
    def __init__(s, at, deg, long=None, bars=1): s.at, s.deg, s.bars = tuple(at), tuple(deg), bars; s.long = tuple(long or [b - a - .1 for a, b in zip(at, (*at[1:], 16 * bars))])
    def _(s, deg): return Hook(s.at, deg, s.long, s.bars)
    def up(s, n): return s._([q + n for q in s.deg])
    def end(s, *new): return s._([*s.deg[:-len(new)], *new])
    def leap(s, i, n): return s._([q + n * (k == i) for k, q in enumerate(s.deg)])
    def flip(s): return s._([2 * s.deg[0] - q for q in s.deg])
    def notes(s, root, scale, how=None, k=0):
        """how: words for each note; by default the accents of the rhythm are picked and the rest flow."""
        i0 = min(range(len(scale)), key=lambda i: abs(scale[i] - root)); return [(a, scale[max(0, min(len(scale) - 1, i0 + q + k))], d, how[j] if how else ("pick >" if a % 4 == 0 or j == 0 else "") + (" ~" if d > 5 else "")) for j, (a, q, d) in enumerate(zip(s.at, s.deg, s.long))]
