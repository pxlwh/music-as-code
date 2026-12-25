"""AFK. 140 BPM in E minor: half time trap, then a gear change into club kicks and double time breaks, and a slam back. She went outside."""
import sys; from pathlib import Path; HERE_ = Path(__file__).resolve().parent; sys.path[:0] = [str(HERE_), str(HERE_.parents[1] / "engine")]; sys.dont_write_bytecode = True
import numpy as np, kit; from lines import *
from bank import note; from mix import Track, mix; from pattern import rng; from play import Part, bend, clashes
from voices import S, hp, lp, move, noise, peq, tm
U = STEP; sec = lambda b, a=0.: (b * 16 + a) * U; ADS = dict(ADLIBS)
FORM = [("intro", 4), ("hook 1", 4), ("chops 1", 8), ("verse 1", 8), ("hook 2", 4), ("wind up", 4), ("gear change", 4), ("verse 2", 8), ("club", 8), ("double", 8), ("hook 3", 4), ("chops 2", 4), ("bridge", 4), ("phone died", 2), ("hook 4", 4), ("both", 8), ("last hook", 4), ("out", 4)]
AT, z = {}, 0
for n, k in FORM: AT[n] = z; z += k
BARS = z; LEN = dict(FORM); where = lambda b: next((n, b - AT[n]) for n, k in FORM if AT[n] <= b < AT[n] + k)
EM, C, G, D = ((T, r) for T, r in zip(TONES, ROOT)); TURN = [C, D, EM, G]                      # the club half climbs instead of falling
CH = [(TURN if n in ("club", "double") else [EM, C, G, D])[i % 4] for b in range(BARS) for n, i in [where(b)]]; CH[AT["phone died"]] = EM; CH[AT["phone died"] + 1] = D; CH[-1] = EM
P = lambda n: Part(140, BARS * 4 + 6, n, loose=0.); R = rng("afk", "switch up"); hits = []
girl, ads, bits, kicks, bass, club, tops, keys, walls, stabs, air = PS = [P(q) for q in "girl ads bits kicks bass club tops keys walls stabs air".split()]

# ---- her
def lines(at, L, place, soft=1.):
    for i, (text, ev) in enumerate(L):
        t, x = voice(text, ev); x = x.copy()
        if text.endswith(("fake", "lake")): e = int((1.02 + 16 * U - t) * S); x = x[:e + 5000]; x[e:] *= np.linspace(1, 0, len(x) - e)       # these two rang into the next line
        girl.put(sec(at + i) - 1 + t, x, soft); girl.log.extend(((at + i) * 4 + a / 4, m, d / 4 * .9, "girl") for a, m, d in ev)
    for j, (i, a, name) in enumerate(place): say(at + i, a, name, .5 * (-1) ** j)
def say(b, a, name, side=0., g=1.): t, x = voice(name, ADS[name]); ads.put(sec(b, a) - 1 + t, x, g, side)
for n in ("hook 1", "hook 2", "hook 3", "hook 4"): lines(AT[n], HOOK, PLACE["HOOK"])
lines(AT["last hook"], HOOK, PLACE["LAST"]); lines(AT["verse 1"], VERSE1, PLACE["VERSE1"]); lines(AT["verse 2"], VERSE2, PLACE["VERSE2"]); lines(AT["bridge"], BRIDGE, PLACE["BRIDGE"], .85)

# ---- her, cut up: (step, letter, which chord note, length)
ONE = ((0, 0, 1, .9), (1, 0, 1, .9), (3, 1, 2, 1.6), (6, 0, 1, 1.6), (8, 2, 0, .9), (10, 0, 2, .9), (11, 0, 2, .9), (13, 1, 1, 1.6))          # the main tune
TWO = ((0, 5, 2, 1.6), (3, 0, 1, .9), (4, 0, 1, .9), (6, 1, 0, 1.6), (9, 2, 1, .9), (11, 0, 2, 1.6), (14, 0, 1, .9), (15, 0, 0, .9))          # an answer to it
HOP = ((0, 0, 0, .9), (2, 0, 1, .9), (3, 2, 2, .9), (6, 5, 2, 1.6), (8, 0, 1, .9), (11, 5, 2, 1.6), (14, 1, 0, 1.6))                        # sits on the bouncing kick
RUN = ((0, 0, 0, .8), (1, 0, 1, .8), (2, 0, 2, .8), (4, 1, 1, 1.4), (6, 0, 2, .8), (7, 0, 1, .8), (8, 0, 0, .8), (10, 5, 2, 1.4), (12, 0, 1, .8), (13, 0, 1, .8), (14, 1, 0, 1.4))
GAPS = ((9.9, 0, 2, .9), (11, 0, 2, .9), (12, 5, 1, 1.4), (14, 1, 0, 1.4))                                                             # only in the space verse 2 leaves
def riff(b, pat=ONE, g=1., up=0, wide=.35, only=lambda a: True):
    T = CH[b][0]
    for j, (a, k, n, d) in enumerate(pat):
        if only(a): bits.put(sec(b, a), chop(k, d, T[n] + up - HOOK[0][1][k][1]), g, wide * (-1) ** j)
def stut(b, g=.9): [bits.put(sec(b, 12 + a), chop(0 if a < 3 else 5, .5 if a >= 2 else .95, s), g, (-.4, .4)[j % 2]) for j, (a, s) in enumerate(((0, 0), (1, 0), (2, 0), (2.5, 2), (3, 4), (3.5, 7)))]
def tape(b, a, k, long, m, drop, g=1.):
    """One letter with a finger on the reel: it slows and sinks by `drop` semitones."""
    y = chop(k, long * 1.2, m - HOOK[0][1][k][1]); n = int(long * U * S); q = np.cumsum(2 ** (-drop * (np.arange(n) / n) ** 2 / 12)); y = np.interp(q, np.arange(len(y)), y, right=0.); y[-2000:] *= np.linspace(1, 0, 2000); bits.put(sec(b, a), y, g)

# ---- drums and bass
def K(b, a, name="kick", g=1.): kicks.put(sec(b, a), kit.hit(name, int(a) % 4), g); hits.append((sec(b, a), min(1., g)))
def h(b, a, name, g, pan=0.): tops.put(sec(b, a), kit.hit(name, int(R.integers(4))), g * R.uniform(.93, 1.06), pan)
LOW = (("sub", 1.), ("long_808", .35), ("mandible", .15))
def low(part, b, a, d, up=0, dive=0, buzz=.3, g=1.):
    """A deep note with the mandible bass on top, its mouth opening differently from note to note."""
    m = CH[b][1] + up
    for inst, q in LOW: q = g * q * min(1., buzz / .3); x = note(inst, m, round(d * U, 5), .95, (int(a) // 4 + b) % 3 if inst == "mandible" else 0, int(a) % 5); part.put(sec(b, a), bend(x, dive, 110) if dive else x, q)
    part.log.append((b * 4 + a / 4, m, d / 4 * .6, "bass"))
def boom(b, ev): [(K(b, a, g=1.15), low(bass, b, a, d, u, v)) for a, d, u, v in ev]
EVEN, ODD = ((0, 2.7, 0, 0), (3, 4.6, 0, 0), (10, 5.6, 0, 0)), ((0, 5.6, 0, 0), (7, 2.6, 12, 0), (10, 5.6, 0, 12))
EVEN2, ODD2 = ((0, 5.6, 0, 0), (6, 1.7, 12, 0), (10, 2.6, 0, 0), (13, 2.8, 0, 5)), ((0, 2.7, 0, 0), (3, 2.6, 0, 0), (6, 3.6, 0, 0), (11, 4.6, 0, 12))
def half(b, bars=(EVEN, ODD), hats=1, open_=False):
    """Half time: snare on three, her chops on top, low notes jumping around the kick."""
    boom(b, bars[b % 2]); h(b, 8, "clap", .9); h(b, 8, "snare2", .5); h(b, 5, "perc", .25, -.5); h(b, 13, "rim", .3, .4)
    if hats == 1: [h(b, a, "hat", .22 if a % 4 == 0 else .13, .2) for a in range(16) if a % 8 != 7]; b % 2 and [h(b, a, "hat", .16, .5 * np.sin(4 * a)) for a in np.arange(14, 16, 1 / 3)]
    if hats == 2: [h(b, a, "hat", .2, .2) for a in range(0, 16, 2)]; [h(b, a, "shaker", .16, -.3) for a in (3, 7, 11, 15)]
    if hats == 3: [h(b, a, "hat", .2, .4 * np.sin(a)) for a in (0, 2, 4, 5.333, 6.667, 8, 10, 12, 12.667, 13.333, 14, 15)]
    if open_: [h(b, a, "open", .18, -.3) for a in (6, 14)]
def four(b, clap=True, hat=True, bouncing=False):
    [K(b, a, "kick2", .95) for a in ((0, 4, 8, 11, 14) if bouncing else (0, 4, 8, 12))]
    if clap: [h(b, a, "clap", .75) for a in (4, 12)]
    if hat: [h(b, a, "open", .26, .1) for a in (2, 6, 10, 14)]; [h(b, a, "hat", .12, -.3) for a in range(1, 16, 2)]
def bounce(b, busy): [low(club, b, a, d, u, 0, .5) for a, d, u in (((0, 1.8, 0), (2, 1.6, 12), (3, 2.6, 0), (6, 1.8, 12), (8, 2.6, 0), (11, 2.6, 0), (14, 1.8, 12)) if busy else ((2, 1.6, 0), (6, 1.6, 0), (10, 1.6, 0), (14, 1.6, 12)))]
def breaks(b):
    [K(b, a, "kick", .95) for a in ((0, 6, 10) if b % 2 == 0 else (0, 2, 7, 10))]; [h(b, a, "snare2", .85) for a in (4, 12)]; [h(b, a, "clap", .4) for a in (4, 12)]; [h(b, a, "ghost", .3, .2) for a in (7, 9, 15)]; [h(b, a, "hat", .2, .15) for a in range(0, 16, 2)]; [h(b, a, "shaker", .16, -.3) for a in range(1, 16, 2)]
    [low(club, b, a, d, u, v, .4) for a, d, u, v in (((0, 5.6, 0, 0), (6, 3.6, 0, 0), (10, 5.6, 0, 7)) if b % 2 == 0 else ((0, 3.6, 0, 0), (4, 5.6, 12, 0), (10, 5.6, 0, 12)))]
def small(b, inst, steps, g=1., up=0, d=.4):
    for i, a in enumerate(steps): m = CH[b][0][(i * 2 + b) % 3] + up; keys.put(sec(b, a), note(inst, m, d, .7, 0, i % 5), g, .4 * (-1) ** i); keys.log.append((b * 4 + a / 4, m, .2, inst))
def pad(b, g=.5, beats=3.8): walls.chord("choir", b * 4, CH[b][0], beats, .6, g, 0, wide=.8)
def stab(b, steps, g=1.): [stabs.chord("stab", b * 4 + a / 4, CH[b][0], .3, .7, g, 0, wide=.8) for a in steps]
def rise(b, a=10, d=6): t = tm(d * U); u = t / t[-1]; air.put(sec(b, a), move(noise(R, len(t), 2), 500 + 7000 * u ** 2, 1.5, 1) * (u ** 2 * np.minimum(1, (1 - u) / .02))[:, None], 1.)

LOUD = 1.55                                                            # chops when nobody is singing
for b in range(BARS):
    n, i = where(b); end = i == LEN[n] - 1
    if n == "intro":                                                    # chops alone, then clicks, then the pitch-up stutter
        riff(b, ONE, 1.); pad(b); i >= 2 and [h(b, a, "hat", .14, .2) for a in range(0, 12, 2)]; i >= 2 and h(b, 8, "rim", .3, .4); end and (stut(b), rise(b))
    if n in ("hook 1", "hook 2", "hook 3", "hook 4"):
        pad(b); k = int(n[-1])
        if end: stut(b)                                                 # drums and bass gone under the last line
        else: half(b, (EVEN, ODD) if k in (1, 3) else (EVEN2, ODD2), 1 if k < 4 else 3, k > 1); riff(b, ONE if k < 3 else TWO, 1.); k == 4 and small(b, "kalimba", (0, 6, 12), .8, 12)
    if n == "chops 1":                                                  # her chops take the tune, and get an answer
        pad(b); riff(b, ONE if i % 4 < 2 else TWO, LOUD); i >= 4 and small(b, "kalimba", (2, 5, 8, 12, 14), .9, 12)
        if end: stut(b, LOUD * .8); K(b, 0); low(bass, b, 0, 6)
        else: half(b, (EVEN, ODD), 2 if i < 4 else 1, i >= 4)
    if n == "verse 1":
        i >= 4 and pad(b, .4)
        if i in (3, 7): stut(b); i == 7 and rise(b)
        elif i < 3: half(b, (EVEN, ODD), 1); riff(b, ONE, .5)
        else: boom(b, ((0, 5.6, 0, 0), (6, 5.6, 0, 0)) if i % 2 == 0 else ((0, 5.6, 0, 0), (10, 5.6, 0, 7))); h(b, 8, "rim", .5); h(b, 8, "clap", .5); [h(b, a, "shaker", .22, .3) for a in range(0, 16, 2)]; small(b, "marimba", (0, 3, 6, 11), .9)        # thinner: wood and shaker, two low notes a bar
    if n == "wind up":                                                  # half time runs out, letters get faster
        pad(b)
        if i < 2: half(b, (EVEN2, ODD2), 3); riff(b, TWO, LOUD)
        else:
            i == 2 and (K(b, 0), low(bass, b, 0, 10)); w = 2 if i == 2 else 1; [bits.put(sec(b, a), chop(0 if a % 4 else 5, w * .85, CH[b][0][int(a // w) % 3] - (67 if a % 4 else 69)), LOUD * .8, .4 * (-1) ** int(a // w)) for a in range(0, 16 if i == 2 else 14, w)]; [h(b, a, "snare2", .12 + .02 * a + .15 * (i - 2)) for a in range(0, 16 if i == 2 else 14, 4 // w if i == 3 else 4)]; end and rise(b, 0, 14)
    if n == "gear change":                                              # one kick on every beat, chops locked to it
        four(b, i >= 2, i >= 2, False); riff(b, HOP, LOUD * .85); i >= 2 and bounce(b, False); i < 3 and stab(b, (3, 10), .8)
    if n == "verse 2":                                                  # she sings short and late, chops answer in the holes
        if i in (3, 7): riff(b, GAPS, .8) if i == 3 else stut(b); bounce(b, False); h(b, 12, "clap", .75); i == 7 and rise(b)       # kick out, bass stays
        else: four(b, True, i >= 4, i >= 4); bounce(b, i >= 4); stab(b, (3, 11) if i < 4 else (3, 6, 11, 14), .8); [VERSE2[i][0].count(" ") < 4 and riff(b, GAPS, .65)]; i < 4 and [h(b, a, "hat", .16, .2) for a in (2, 6, 10, 14)]
    if n == "club":                                                     # five kick bounce, her little words used as drums
        four(b, True, True, True); bounce(b, True); riff(b, HOP if i % 4 != 3 else TWO, LOUD); stab(b, (0, 3, 6, 11), .8); i >= 4 and small(b, "kalimba", (1, 5, 9, 13), .8, 12)
        i % 4 == 3 and [say(b, a, "boop", s, .7) for a, s in ((10, -.6), (13, .6))]; i % 4 == 1 and say(b, 12, "hey", .6, .7)
    if n == "double":                                                   # double time breaks, long sliding low notes, then it all falls out
        if i < 6: breaks(b); riff(b, RUN if i % 2 == 0 else TWO, LOUD); pad(b); i == 2 and say(b, 12, "quack", .6, .8); i == 5 and [say(b, a, "yum", s, .7) for a, s in ((8, -.6), (12, .6))]
        elif i == 6: K(b, 0); low(club, b, 0, 14); riff(b, RUN, LOUD * .8); [h(b, a, "clap", .5) for a in (4, 12)]
        else: riff(b, RUN, LOUD * .8, only=lambda a: a < 10); stut(b, LOUD * .8); rise(b, 6, 10)      # only her letters are left, no beat
    if n == "chops 2":                                                  # the slam carries on, a low copy of her answers the high one
        pad(b)
        if end: K(b, 0); low(bass, b, 0, 9); riff(b, ONE, LOUD, only=lambda a: a < 9); tape(b, 10, 0, 6, 66, 12, LOUD)
        else: half(b, (EVEN2, ODD2), 3, True); riff(b, ONE, LOUD, only=lambda a: a < 8); riff(b, TWO, LOUD, -12, .15, lambda a: a >= 8)
    if n == "bridge":                                                   # no drums, one soft low note a bar, thumb piano
        pad(b, .8); small(b, "kalimba", (0, 3, 6, 10, 13), 1.1, 12); i < 3 and low(bass, b, 0, 14, 0, 0, .1, .5); i in (1, 2) and h(b, 8, "rim", .35, .3)
    if n == "phone died":                                               # two beeps, a sinking letter, then the way back
        if i == 0: K(b, 0); low(bass, b, 0, 10); tape(b, 0, 5, 8, 71, 14, LOUD); [small(b, "blip", (a,), .8, 12, .1) for a in (10, 12)]
        else: [bits.put(sec(b, a), chop(0, 1.6, s, True), .5 + a / 14, side) for a, s, side in ((4, -5, -.4), (6, -1, .4), (8, 2, -.4), (10, 4, .4))]; stut(b, 1.2); rise(b, 2, 14)
    if n == "both":                                                     # the two grooves at once: bouncing kick, slow snare, then breaks
        pad(b); j = i % 4
        if end: K(b, 0); low(bass, b, 0, 6); riff(b, HOP, LOUD, only=lambda a: a < 11); stut(b, LOUD * .8); rise(b)
        else:
            [K(b, a, "kick2", .95) for a in (0, 4, 8, 11, 14)]; [low(bass, b, a, d, u, v) for a, d, u, v in (((0, 5.6, 0, 0), (6, 1.8, 12, 0), (8, 2.7, 0, 0), (11, 4.8, 0, 0)) if b % 2 == 0 else ((0, 3.6, 0, 0), (4, 3.6, 0, 0), (8, 2.7, 0, 0), (11, 4.8, 0, 12)))]
            h(b, 8, "clap", .9); h(b, 8, "snare2", .5); [h(b, a, "open", .2, .1) for a in (2, 6, 10, 14)]; [h(b, a, "hat", .13, -.3) for a in range(1, 16, 2)]; riff(b, (HOP, TWO, HOP, ONE)[j], LOUD); i >= 4 and (stab(b, (3, 6, 11, 14), .8), [h(b, a, "ghost", .3, .2) for a in (3, 7, 15)])
            i == 3 and say(b, 12, "hi", .5, .8)
    if n == "last hook":                                                # half of it bare, one line full, then she says bye alone
        pad(b, .6)
        if i < 2: low(bass, b, 0, 5.6); low(bass, b, 10, 5.6); h(b, 8, "clap", .7); K(b, 0); riff(b, ONE, .7); i == 1 and rise(b)
        elif i == 2: half(b, (EVEN, ODD), 1, True); riff(b, TWO, 1.)
    if n == "out":                                                      # the opening again, thinner each bar, and one last low note
        i < 3 and riff(b, ONE, (1.3, 1.1, .8)[i], only=lambda a: a < (16, 16, 8)[i]); pad(b, .5, 3.8 if i < 3 else 1.6)
        if i < 2: K(b, 0); low(bass, b, 0, 9); h(b, 8, "rim", .4, .3); h(b, 8, "clap", .5)
        if i == 2: tape(b, 8, 5, 7, 69, 12, 1.1)
        if i == 3: K(b, 0); low(bass, b, 0, 20); bits.put(sec(b), chop(5, 2, -5), 1.1)
for n in ("hook 1", "verse 1", "hook 2", "gear change", "club", "double", "hook 3", "hook 4", "both"): h(AT[n], 0, "crash", .3, .2)

# ---- balance
j = int(sec(BARS - 1) * S); t = np.arange(len(bass.a) - j) / S; bass.a[j:] *= np.exp(-(t / .85) ** 1.6)[:, None]                    # the last low note dies away by itself
for q, lift in ((bass, 5.), (club, 4.5)): q.a = peq(q.a, 42, .8, lift).astype("f4")
v = peq(peq(girl.a, 2100, .9, -4.), 240, .8, 2.); q = hp(v, 4500, 2); girl.a = (v + .5 * hp(q * abs(q) / (np.sqrt((q[abs(v).max(1) > .01] ** 2).mean()) * .85 * 3 + 1e-9), 9500, 3)).astype("f4")
#          level rank send duck low give body
SET = dict(girl=(4., 1, .02, 0, 180), ads=(-3., 1, .06, 0, 260), bits=(5., 2, .05, .1, 220, 8.), kicks=(2.5, 2, .01, 0, 27, 5.), bass=(9., 3, 0., .6, 22, 4., None), club=(8., 3, 0., .7, 22, 4., None), tops=(-1.5, 3, .03, .1, 280, 6.), keys=(-4., 3, .12, .15, 250, 8.), walls=(-5., 4, .2, .5, 200, 9.), stabs=(-4., 4, .1, .5, 220, 9.), air=(-14., 4, .1, 0, 60))
ps = {p.name: p for p in PS}
for n, k in (("girl", .3), ("tops", .42), ("ads", .2), ("bits", .45)): q = hp(ps[n].a, 5000, 2); ps[n].a = (ps[n].a - q + k * np.tanh(q / k)).astype("f4")
if __name__ == "__main__":
    print("bars", BARS, "clashes", clashes([ps[n] for n in ("girl", "bass", "club", "keys")], .3)[:12])
    mix({n: Track(p.a, *SET[n]) for n, p in ps.items()}, HERE_ / "build/AFK", hits, -9., dict(seconds=1., size=.6, bass=.7, air=.8, lo=300, hi=9500), glue=.08, seconds=sec(BARS), title="AFK", tail=1.2, sections=[(n, sec(AT[n]), sec(AT[n] + k)) for n, k in FORM])
