"""Test piece for the bank, the players and the mixer. 132 BPM two-step, E minor, 48 bars and a last chord."""
import sys; from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "engine")); sys.dont_write_bytecode = True
from concurrent.futures import ProcessPoolExecutor
import numpy as np
import kit
from play import Part, clashes
from mix import Track, mix
from pattern import rng
from voices import S, bp, ease, sin, tm
BPM, BARS = 132, 48; OUT = Path(__file__).resolve().parents[1] / "engine/build/first_light"; T = 60 / BPM; SW = .575
FORM = [("guitar", 0, 8), ("groove", 8, 16), ("hook", 16, 24), ("break", 24, 32), ("hook 2", 32, 44), ("end", 44, 49)]
P = lambda name, **k: Part(BPM, BARS * 4 + 4, name, swing=SW, **k)
# ---- score. steps are sixteenths
ROOT = [28, 36, 33, 35, 28, 36, 30, 35]                                                # Em9 Cmaj9 Am9 B7 Em9 Cmaj9 F#m7b5 B7
CHORD = [(55, 59, 62, 64), (52, 55, 59, 62), (55, 60, 64, 67), (57, 63, 66, 69), (55, 59, 62, 64), (52, 55, 59, 62), (52, 57, 60, 64), (57, 63, 66, 69)]
RIFF = [[(0, 40, 6), (3, 66, 3), (6, 67, 2), (8, 66, 2), (10, 62, 1), (11, 59, 3), (14, 62, 2)], [(0, 48, 6), (3, 64, 3), (6, 67, 2), (8, 66, 2), (10, 62, 1), (11, 59, 3), (14, 55, 2)],
        [(0, 45, 6), (3, 64, 3), (6, 67, 2), (8, 71, 2), (10, 69, 1), (11, 64, 3), (14, 60, 2)], [(0, 47, 6), (3, 63, 3), (6, 66, 2), (8, 69, 2), (10, 66, 1), (11, 63, 3), (14, 57, 2)],
        [(0, 40, 6), (3, 66, 3), (6, 67, 2), (8, 71, 2), (10, 67, 1), (11, 66, 3), (14, 62, 2)], [(0, 48, 6), (3, 64, 3), (6, 67, 2), (8, 74, 2), (10, 71, 1), (11, 67, 3), (14, 64, 2)],
        [(0, 42, 6), (3, 64, 3), (6, 69, 2), (8, 72, 2), (10, 69, 1), (11, 64, 3), (14, 60, 2)], [(0, 47, 6), (3, 63, 3), (6, 66, 2), (8, 69, 2), (10, 71, 4)]]
HOOK = [[(0, 71, 2), (3, 74, 1), (4, 76, 3), (8, 71, 2), (11, 74, 1), (12, 71, 3)], [(2, 67, 2), (4, 71, 3), (8, 74, 2), (10, 71, 3)], [(0, 72, 2), (3, 76, 1), (4, 79, 3), (8, 76, 2), (11, 74, 1), (12, 72, 3)], [(2, 69, 2), (4, 71, 3), (8, 75, 3)],
        [(0, 71, 2), (3, 74, 1), (4, 76, 3), (8, 71, 2), (11, 74, 1), (12, 71, 3)], [(2, 67, 2), (4, 71, 3), (8, 74, 2), (10, 79, 3)], [(0, 81, 2), (3, 79, 1), (4, 76, 3), (8, 72, 2), (11, 76, 1), (12, 72, 3)], [(0, 75, 3), (4, 71, 6)]]
ANSWER = {1: [(14, 79, 1), (15, 83, 1)], 3: [(12, 78, 1), (13, 81, 1), (14, 83, 2)], 5: [(14, 83, 1), (15, 86, 1)], 7: [(10, 78, 1), (11, 81, 1), (12, 83, 1), (14, 87, 2)]}
at = lambda bar, ev, up=0: [(bar * 4 + a / 4, m + up, d / 4) for a, m, d, *_ in ev]
span = lambda *names: [b for n, a, z in FORM if n in names for b in range(a, min(z, BARS))]


def guitar():
    p = P("guitar", lean=4, loose=5)
    for b in [*range(0, 28), *range(32, 48)]:
        r = RIFF[b % 8]; low, top = [e for e in r if e[1] < 50], [e for e in r if e[1] >= 50]
        if b >= 44: top = [e for e in top if b < 46 or e[0] < 9]
        p.tune("nylon", at(b, low), .62, 1, -.1, 1, ring=.5); p.tune("nylon", at(b, top), .85 if b < 8 else .8, 1, .12, lambda i, _, v: 2 if v > .82 and b >= 16 else 0, slide=.25, ring=.35)
        if b not in (0, 1) and b < 24 or b in (24, 25, 26, 27): p.chord("nylon", b * 4 + 1, CHORD[b % 8][:3], .4, .33, .7, 16, True); p.chord("nylon", b * 4 + 3, CHORD[b % 8][:3], .4, .36, .7, 13)
    p.chord("nylon", 192, (40, 47, 55, 59, 62, 66), 3.5, .7, 1.2, 90); return p


def piano():
    p = P("piano", lean=8, loose=5)
    for b in range(24, 32):
        i = b % 8; p.chord("piano", b * 4, (ROOT[i] + 12, *CHORD[i]), 3.6, .5 + .02 * i, 1, 30, ring=.3)
        if b < 28: p.tune("piano", at(b, [(6, CHORD[i][3] + 12, 2), (10, CHORD[i][2] + 12, 5)]), .55, .8, .2, ring=1)
        else: p.tune("piano", at(b, HOOK[i], 0), .6 + .05 * (b - 28), .9, .1, ring=.6)
    for b in span("hook 2")[4:]:
        for a in (3, 6, 11): p.chord("piano", b * 4 + a / 4, CHORD[b % 8][1:], .3, .6, .7, 8)
    return p


def organ():
    p = P("organ", lean=2)
    for b in span("hook", "hook 2"):
        for a, d in ((2, 1.4), (6, 1.4), (11, 1), (14, 1.4))[: 3 if b % 4 == 3 else 4]: p.chord("drawbar", b * 4 + a / 4, CHORD[b % 8], d / 4, .8 if a in (6, 14) else .65, 1, 3)
    for b in range(28, 32): p.chord("drawbar", b * 4, CHORD[b % 8], 3.9, .3 + .12 * (b - 28), .8, 10, var=1)
    return p


def voice():
    p = P("voice", lean=-2, loose=3)
    for b in span("hook", "hook 2"):
        ev = HOOK[b % 8]
        if b >= 40 and b % 4 == 3: ev = ev[:2]
        p.tune("chop", at(b, ev), .95, 1, 0, lambda i, q, v: (0, 1, 2, 0, 1, 0)[(i + b) % 6] if q % 1 else 2 if q % 4 == 1 else 0, slide=.3)
    for b in (15, 31): p.tune("chop", at(b, [(12, 71, 1), (13, 71, 1), (14, 74, 1), (15, 74, 1)]), .7, .8, 0, 1)
    for b in (44, 46): p.tune("chop", at(b, HOOK[0][:3]), .6, .8, -.2, 1)
    return p


def lead():
    p = P("lead", lean=10)
    for b in range(28, 31): p.sing(at(b, HOOK[b % 8], -12), .7)
    for b in range(40, 44): p.sing(at(b, HOOK[b % 8], -12), .8)
    return p


def vibes():
    p = P("vibes", lean=6)
    for b in [4, 6, *span("groove"), *span("hook", "hook 2")]:
        if b % 8 in ANSWER: p.tune("vibes", at(b, ANSWER[b % 8]), .75, 1, .35, ring=2.)
    for b in (4, 6): p.tune("vibes", at(b, [(8, CHORD[b % 8][3] + 12, 8)]), .5, .9, -.3, ring=1)
    p.chord("vibes", 192.5, (71, 74, 78), 3, .5, .8, 120, wide=.6); return p


def bass():
    p = P("bass", lean=3, loose=2.5)
    for b in range(8, 48):
        if 24 <= b < 32: continue
        i = b % 8; r = ROOT[i]; nxt = ROOT[(b + 1) % 8]; into = nxt + (1 if nxt < r else -1) if abs(nxt - r) != 1 else r + 7
        if b < 16 or b >= 44: p.tune("upright_bass", at(b, [(0, r, 5), (6, r + 12 if r < 33 else r, 2), (10, r + 7, 3), (14, into, 1.6)] if b < 46 else [(0, r, 10)]), .85 if b < 44 else .6, 1, 0, slide=.35)
        else:
            ev = [(0, r, 2.4), (3, r, 1), (6, r + 12, 1.5), (10, r + 7 if r < 36 else r, 2), (13, r, 1), (14, into, 1.6)]
            p.tune("organ", at(b, ev if b % 4 != 3 else ev[:4]), .95, 1, 0, lambda i, q, v: 2 if q % 4 == 0 else 0)
    p.tune("upright_bass", [(192, 28, 4)], .6); return p


def low():
    p = P("low", loose=0)
    for b in span("hook", "hook 2"): r = ROOT[b % 8]; p.tune("sub", at(b, [(0, r, 2.8), (6, r, 2.2), (10, r, 3)]), .9)
    return p


def pad():
    p = P("pad", loose=0)
    for b in [*range(8, 24, 2), *range(28, 44)]:
        step = 2 if b < 24 else 1
        for i in range(b, b + step): p.chord("wide_pad", i * 4, CHORD[i % 8], 3.9, .6, .8, 0, wide=.7, ring=.2)
    return p


KEYS = []
def drums():
    p = P("drums", loose=1.2); R = rng("drums", 2); h = lambda b, a, name, v, g, pan=0.: p.put(p.when(b * 4 + a / 4), kit.hit(name, v), g * R.uniform(.92, 1.06), pan)
    for b in range(4, 48):
        full = 8 <= b < 24 or 32 <= b < 44; last = b in (15, 23, 43); hooky = 16 <= b < 24 or 32 <= b < 44
        if 4 <= b < 8 or 44 <= b < 46:
            for a in range(2, 16, 4): h(b, a, "hat", b % 3, .16, -.3)
            for a in (4, 12): h(b, a, "rim", b % 4, .3, .15)
        if full:
            kicks = ([0, 10] if b % 2 == 0 else [0, 7, 10]) if not last else [0, 6]
            for a in kicks: h(b, a, "kick", (b + a) % 4, .95 if a == 0 else .82); KEYS.append((p.sec(b * 4 + a / 4), 1. if a == 0 else .85))
            for a in ((4, 12) if not last else (4, 10, 12, 13, 14, 15)): h(b, a, "snare2", (b + a) % 4, .62 if a in (4, 12) else .3 + .07 * (a - 10)); a in (4, 12) and h(b, a, "clap", b % 4, .3 if hooky else .16)
            for a, v in ((7, .13), (9, .2), (15, .16)): (b + a) % 3 and not last and h(b, a, "ghost", (a + b) % 4, v, -.1)
            for a in range(16):
                if a in (4, 12) or last and a > 11: continue
                if a % 4 == 2: h(b, a, "open" if (a + b * 4) % 16 == 14 else "hat", (a + b) % 4, .3 if hooky else .24, -.25)
                elif a % 2 or hooky: h(b, a, "shaker" if a % 2 else "hat", (a * 3 + b) % 4, .13 * (1 if a % 2 else .7), .35)
            if hooky and b % 4 == 1: h(b, 13, "perc", b // 4 % 4, .16, .5)
        if 28 <= b < 32:
            for a in ((4, 12), (4, 12), (0, 4, 8, 12), (0, 2, 4, 6, 8, 9, 10, 11))[b - 28]: h(b, a, "clap", a % 4, .16 + .05 * (b - 28))
    for b in (8, 16, 32, 40): h(b, 0, "crash", 0, .26, .2)
    return p


def air():
    p = P("air", loose=0); R = rng("air")
    for b, n in ((15, 1), (30, 2)):                                                      # breath in before the drops
        t = tm(n * 4 * T * .97); u = t / t[-1]; z = R.normal(size=(len(t), 2)); p.put(b * 4 * T, (bp(z, 600, 2500) * (1 - u[:, None]) + bp(z, 3000, 12000) * u[:, None]) * (u ** 2.2 * np.minimum(1, (1 - u) / .02))[:, None], .5)
    for b in (16, 32): t = tm(2.4); p.put(b * 4 * T, sin(np.cumsum(36 + 90 * np.exp(-t / .06)) / S) * np.exp(-t / .6) * ease(t / .004), .9)
    return p


#            level rank send duck low cut
SET = dict(drums=(0, 1, .05, 0, 30), voice=(-2.5, 1, .22, .1, 180), lead=(-7.5, 2, .2, .1, 160), bass=(-2., 2, .03, .5, 30, 3., 1.), low=(-5, 3, 0, .75, 25, 3., 1.), guitar=(-5, 2, .2, .1, 75), piano=(-6, 3, .22, .2, 90),
           organ=(-9.5, 4, .12, .45, 180), vibes=(-10, 3, .35, .1, 250), pad=(-14, 5, .3, .5, 220), air=(-11, 3, .25, 0, 30))
def one(name):
    p = globals()[name](); return name, p.a, p.log, KEYS


if __name__ == "__main__":
    with ProcessPoolExecutor(4) as pool: got = {n: (a, l, k) for n, a, l, k in pool.map(one, SET)}
    class N: pass
    ps = []
    for n in SET: q = N(); q.name, q.log = n, got[n][1]; ps.append(q)
    print("clashes:", clashes(ps, .3) or "none")
    mix({n: Track(got[n][0], *s) for n, s in SET.items()}, OUT / "First Light", got["drums"][2], -10.5, dict(seconds=1.7, size=.7, bass=.8, air=.6, lo=250, hi=9000), seconds=BARS * 4 * T, title="First Light", tail=5.5, sections=[(n, a * 4 * T, min(z * 4 * T, BARS * 4 * T + 4)) for n, a, z in FORM])
