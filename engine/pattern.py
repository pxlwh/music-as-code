"""Rhythms as small pieces that transform and combine.

A pattern is a function: give it a bar number, get that bar's hits as (start, length, value), counted in
sixteenths. Nothing is stored between bars, so any bar can be asked for on its own and always comes out the same.

    hats = p(". h . h*2 | . h . o")              two bars, then round again
    hats.every(4, lambda x: x.rev()).drop(.2)    backwards each fourth bar, a fifth of the hits missing

In p(): `.` rest, `_` hold, [a b] squeezed into one step, <a b> one per bar, a*3 repeated, a(3,8) spread
evenly, a? sometimes, | next bar. breaks() writes chopped drum breaks.
"""
import re, zlib
from functools import lru_cache
import numpy as np
from kit import PERF

BAR = 16


def rng(*k): return np.random.default_rng(zlib.crc32(repr(k).encode()))
def num(x): return round(float(x), 6)


class Pat:
    def __init__(self, f): self.f = f
    def __call__(self, bar): return sorted(((num(a), num(d), v) for a, d, v in self.f(int(bar))), key=lambda h: h[:2])
    def each(self, g): return Pat(lambda b: [h for x in self(b) for h in [g(b, *x)] if h])

    # time
    def fast(self, k): return Pat(lambda b: [((i * BAR + a) / k, d / k, v) for i in range(k) for a, d, v in self(b * k + i)])
    def slow(self, k): return Pat(lambda b: [(a * k - b % k * BAR, d * k, v) for a, d, v in self(b // k) if b % k * BAR <= a * k < (b % k + 1) * BAR])
    def late(self, n): return Pat(lambda b: [(a + n + s, d, v) for s, c in ((-BAR, b - 1), (0, b), (BAR, b + 1)) for a, d, v in self(c) if 0 <= a + n + s < BAR])
    def rev(self): return Pat(lambda b: [(max(0, BAR - a - d), d, v) for a, d, v in self(b)])
    def turn(self, n): return Pat(lambda b: [((a - n * b) % BAR, d, v) for a, d, v in self(b)])            # starts n steps later each bar
    def linger(self, n): return Pat(lambda b: [(i + a, d, v) for i in range(0, BAR, n) for a, d, v in self(b) if a < n])
    def swing(self, n): return self.each(lambda b, a, d, v: (a + n * (a % 2 == 1), d, v))
    def ply(self, n): return Pat(lambda b: [(a + d * i / n, d / n, v) for a, d, v in self(b) for i in range(n)])

    # choosing
    def when(self, test, g):
        other = g(self); return Pat(lambda b: other(b) if test(b) else self(b))
    def every(self, n, g, at=-1): return self.when(lambda b: b % n == at % n, g)
    def some(self, chance, g, seed=0): return self.when(lambda b: rng("some", seed, b).random() < chance, g)
    def drop(self, chance, seed=0): return self.each(lambda b, a, d, v: None if rng("drop", seed, b, a).random() < chance else (a, d, v))
    def until(self, limit): return self.each(lambda b, a, d, v: (a, min(d, limit(b) - a), v) if a < limit(b) else None)

    # joining
    def __or__(self, o): return Pat(lambda b: self(b) + o(b))
    def off(self, n, g): return self | g(self).late(n)


def euclid(k, n, turn=0): return [((i + turn) * k) % n < k for i in range(n)]


@lru_cache(None)
def _tree(text):
    out = [[]]; stack = [out]
    for w in re.findall(r"[\[\]<>|]|[^\s\[\]<>|]+", text):
        if w in "[<": node = [w, [[]], ""]; stack[-1][-1].append(node); stack.append(node[1])
        elif w in "]>": stack.pop()
        elif w == "|": stack[-1].append([])
        elif w[0] in "*(?" and stack[-1][-1] and isinstance(stack[-1][-1][-1], list): stack[-1][-1][-1][2] = w
        else:
            m = re.match(r"([^*(?]+)(.*)", w); stack[-1][-1].append([m[1], None, m[2]])
    assert len(stack) == 1, text
    return out


def _play(node, bar, a, d, out, seed):
    name, inner, mod = node
    if m := re.match(r"\((\d+),(\d+)(?:,(\d+))?\)", mod):
        on = euclid(int(m[1]), int(m[2]), int(m[3] or 0)); w = d / len(on)
        for i, x in enumerate(on):
            if x: _play([name, inner, mod[m.end():]], bar, a + i * w, w, out, seed)
    elif m := re.match(r"\*(\d+)", mod):
        for i in range(int(m[1])): _play([name, inner, mod[m.end():]], bar, a + i * d / int(m[1]), d / int(m[1]), out, seed)
    elif mod.startswith("?"):
        if rng("?", seed, bar, num(a)).random() < .5: _play([name, inner, mod[1:]], bar, a, d, out, seed)
    elif name == "[": _line(inner[0], bar, a, d, out, seed)
    elif name == "<": _play(inner[0][bar % len(inner[0])], bar // len(inner[0]), a, d, out, seed)
    elif name == "_":
        if out: out[-1] = (out[-1][0], out[-1][1] + d, out[-1][2])
    elif name != ".": out.append((a, d, name))


def _line(nodes, bar, a, d, out, seed):
    for i, x in enumerate(nodes): _play(x, bar, a + i * d / len(nodes), d / len(nodes), out, seed)


def p(text, seed=0):
    bars = _tree(text); n = len(bars)
    def f(b):
        out = []; _line(bars[b % n], b // n, 0, BAR, out, seed); return out
    return Pat(f)


# ---- breaks -----------------------------------------------------------------------------
# After Nick Collins's description of automatic break cutting: a phrase is filled with blocks an odd number of
# steps long (eighths, or sixteenths for frantic ones), each played once or twice, and may end in a stutter. Added here: phrases come back as a form
# (aaba), rolls grow more likely towards the end, and out of many tries the one that best keeps the pulse wins.

def _phrase(R, bars, wild, hold, step):
    row = BAR // step; total = row * bars; at = 0; out = []         # (start, source, length, treatment), in steps
    while at < total:
        left = total - at
        if left <= row // 2 and at % (row // 4) == 0 and R.random() < .25 + .5 * wild:
            src = int(R.integers(total)); out.append((at, src, left, "end")); break
        n = int(R.choice([1, 3, 5], p=[.30, .58, .12] if step > 1 else [.5, .45, .05])) if R.random() > hold else int(R.choice([2, 4])) * 2 // step
        while n > left: n -= 1
        again = 1 + (R.random() < .38) * (n < 4) + (R.random() < .12) * (n == 1)
        if n * again > left: n, again = left, 1
        src = at if R.random() < .55 else int(R.integers(32 // step)) * 2 + at % 2
        for i in range(again):
            how = "roll" if n <= 3 and i == again - 1 and R.random() < wild * (.10 + .5 * (at / total) ** 2) else ""
            out.append((at, src, n, how)); at += n
    return out


def _score(out, play, bars, hold, step):
    """How much the listener is given to hold on to: beats one, a snare on two and four, few repeats of the plain take."""
    hits = {}
    for at, src, n, how in out:
        if how != "end":
            for i in range(step * n): hits[step * at + i] = play[(step * src + i) % 64]
    snare = [hits.get(b * 16 + s, ".") in "SRf" for b in range(bars) for s in (4, 12)]
    one = [hits.get(b * 16, ".") == "K" for b in range(bars)]
    stray = np.mean([hits.get(b * 16 + s, ".") in "SRf" for b in range(bars) for s in (0, 8)])
    moved = np.mean([src != at for at, src, _, _ in out])
    return -abs(np.mean(snare) - (.55 + .4 * hold)) - .8 * abs(np.mean(one) - (.7 + .3 * hold)) - .9 * stray - .5 * abs(moved - .55 * (1 - .5 * hold)) + .1 * snare[1]


@lru_cache(None)
def _best(kit, bars, wild, hold, step, *seed):
    R = rng("break", kit, *seed); play = PERF[kit % 3]["play"]
    return max((_phrase(R, bars, wild, hold, step) for _ in range(160)), key=lambda o: _score(o, play, bars, hold, step))


@lru_cache(None)
def _bars(kit, bars, wild, hold, step, seed, letter, number):
    """Hits of a whole phrase. The body belongs to the letter, the last bar to this turn of it."""
    body, last = (_best(kit, bars, wild, hold, step, seed, letter, k) for k in ("body", number)); cut = BAR // step * (bars - 1); out = []
    R = rng("cut", kit, seed, letter, number)
    blocks = [(a, s, min(n, cut - a), h) for a, s, n, h in body if a < cut] + [(max(a, cut), s + max(0, cut - a), n - max(0, cut - a), h) for a, s, n, h in last if a + n > cut]
    for at, src, n, how in blocks:
        a, d, i = step * at, step * n, step * src % 64
        if not how:
            out.append((a, d, dict(index=i, pitch=0, rev=n == 1 and R.random() < .3 * wild, v=R.uniform(.95, 1.05)))); continue
        steps = d if how == "end" else min(d, 2); a += d - steps                      # a roll takes the end of its block
        if d > steps: out.append((a - d + steps, d - steps, dict(index=i, pitch=0, rev=False, v=1.)))
        k = int(R.choice([3, 4, 6] if steps <= 2 else [6, 8, 12])); curve = float(R.choice([1, 1, .82, 1.2])) if wild > .3 else 1.
        w = curve ** np.arange(k); w = w / w.sum() * steps; t = np.r_[0, w.cumsum()]; bend = float(R.choice([0, 0, 3, 5, 7, -5]))
        for j in range(k):
            u = j / (k - 1)
            out.append((a + t[j], w[j], dict(index=(i // 8 * 8 + 4) % 64, pitch=round(bend * u, 2), rev=False, v=(.6 + .4 * u) if bend > 0 else 1 - .45 * u, pan=.4 * np.sin(3 * u))))
    return out


def breaks(kit=0, seed=1, form="aaba", bars=4, wild=.4, hold=.5, step=2):
    """Chopped breaks from one of the kit's four-bar takes. wild 0 to 1 adds rolls, hold 0 to 1 keeps the backbeat,
    step is the grid it cuts on in sixteenths."""
    def f(b):
        n = b // bars; x = b % bars * BAR
        return [(a - x, d, dict(v, chop=kit)) for a, d, v in _bars(kit, bars, wild, hold, step, seed, form[n % len(form)], n) if x <= a < x + BAR]
    return Pat(f)


def strokes(cuts):
    """The kick and snare strokes inside a break pattern, for laying a clean drum on top of them."""
    def f(b):
        out = []
        for a, d, v in cuts(b):
            if v["rev"] or v["pitch"]: continue
            play = PERF[v["chop"] % 3]["play"]
            out += [(a + i, 1, play[(v["index"] + i) % 64]) for i in range(max(1, int(d))) if a + i < BAR and play[(v["index"] + i) % 64] in "KkSRsf"]
        return out
    return Pat(f)
