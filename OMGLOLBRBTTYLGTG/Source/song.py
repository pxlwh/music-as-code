"""OMGLOLBRBTTYLGTG: six text message shorthands and a scream. Scene electropop, 152 BPM, E minor, 100 bars. A real band under a cheap keyboard. python song.py"""
import sys; from pathlib import Path; H = Path(__file__).resolve().parent; sys.path[:0] = [str(H), str(H.parents[1] / "engine")]; sys.dont_write_bytecode = True
import sounds; sounds.fetch()
import numpy as np, band, girl, kit, live, scream; from multiprocessing import Pool; from scipy import signal as ss
from band import S, hp, lp, peq, room, sec; from bank import note; from mix import Track, mix; from play import Part, bend; from riffs import P5, ch, m, perform
from lines import *
TITLE = "OMGLOLBRBTTYLGTG"; FORM = [("intro", 4), ("verse", 8), ("pre", 4), ("chorus", 8), ("break", 8), ("verse 2", 8), ("pre 2", 4), ("chorus 2", 8), ("break 2", 8), ("quiet", 8), ("chant", 4), ("chorus 3", 8), ("chorus 4", 8), ("break 3", 8), ("out", 4)]; AT, N = {}, 0
for k, n in FORM: AT[k] = N; N += n
def setup(): band.tune(BPM, 7, (40, 45, 50, 55, 59, 64))
setup(); R = np.random.default_rng([ord(c) for c in "B neon pop"]); hits = []      # the drummer's timing
#          level, rank, reverb, duck, low cut, body, tilt
SET = dict(gtr=(6., 2, .07, .05, 90, 3.), low=(-1., 2, 0., .3, 28, 5., -2.), kick=(2.5, 1, .02, 0, 30), snare=(6., 2, .14, 0, 110), cym=(-7., 2, .1, .1, 350, 4.), sub=(2., 2, 0., .45, 26, 4., 6.), beat=(3., 1, .06, 0, 28), syn=(6.5, 2, .08, .3, 200, 4.),
           growl=(4., 1, .02, .35, 30, 6., 5.), verse=(6.5, 0, .07, 0, 165, 0.), song=(8.5, 0, .05, 0, 170, 0.), rough=(7.5, 0, .08, 0, 170, 0.), chops=(5.5, 1, .1, 0, 200, 0.))
P = {k: Part(BPM, N * 4 + 8, k, loose=0.) for k in SET}

# ---- her
AUTO = dict(glide=.012, scoop=0., vib=0., breath=.8, flat=.5, bright=2.4, alive=.35, head=1.08, talk=0.)      # tuned hard, every step a stair
MOOD = dict(verse=dict(glide=.045, quick=.4), pre=dict(talk=.3), hook={}, quiet=dict(breath=1.9, bright=1.7, head=1.05, flat=.3), chant=dict(talk=.4))
level = lambda x: (x * (.13 / np.sqrt((x[abs(x) > .02 * abs(x).max()] ** 2).mean()))).astype("f4")
def let_go(x, fall=5., run=.42, fade=.75):
    """The end of a scream: the pitch drops as the air runs out, it gets duller, and it fades. The distortion had flattened all of that."""
    e = np.sqrt(lp(x.astype("f8") ** 2, 20, 1).clip(0)); end = int(np.flatnonzero(e > .25 * e.max())[-1]); a = max(0, end - int(run * S)); n = int(run * S * 1.45); u = np.arange(n) / n
    pos = a + np.cumsum(2 ** (-fall * u ** 1.3 / 12)); y = np.r_[x[:a], np.interp(pos, np.arange(len(x)), x, right=0.)]; k = min(len(y), int(fade * S)); w = np.arange(k) / k; z = y[-k:]; y[-k:] = (z * (1 - w) + lp(z, 1800, 2) * w) * np.cos(np.pi / 2 * w) ** 1.4; return y.astype("f4")
def echo(x, step=3 * U, back=.42, g=.3):
    """Four repeats, side to side, thinner each time."""
    wet = lp(hp(x, 450, 2), 3800, 2); out = x.copy(); d = int(step * S)
    for i in range(1, 5): out[i * d:] += (wet[:len(x) - i * d] * g * back ** (i - 1) * np.array([1.25, .5] if i % 2 else [.5, 1.25])).astype("f4")
    return out
def sing(j):
    """j: (mood, line, which of her: 0 in the middle, -1 and 1 at the sides)."""
    kind, q, z = j
    if kind == "yell": t, x = scream.blend(*q, z); return t - 1.4, let_go(level(x))
    st = {**AUTO, **MOOD[kind]}; st["head"] += .03 * abs(z); t, x = girl.line(q[0], [(1 + a * U, m, d * U) for a, m, d in q[1]], *chosen(q), cents=11 * z, seed=5 + z, **st); return t - 1, level(x)
def lines_():
    """Every line in the song, once."""
    J = [(k, q, 0) for k, L in (("verse", V1 + V2 + [OUT]), ("pre", PRE), ("hook", list(dict.fromkeys(HOOK))), ("quiet", QUIET), ("chant", CHANT)) for q in L]
    return J + [(k, q, z) for k, q, _ in J for z in (-1, 1)] + [("hook", q, 0) for q in (GEE, OH)] + [("hook", (q[0], under(q[1])), 0) for q in dict.fromkeys(HOOK)] + [("yell", q, z) for q in (BREAK, GO) for z in (0, -1, 1)]
def vocals(got):
    def put(part, b, j, g=1., pan=0., late=0.): t, x = got[j]; w = sec(b) + t + late; P[part].put(max(0., w), x[max(0, round(-w * S)):], g, pan)
    def her(part, b, kind, q, side): put(part, b, (kind, q, 0)); [put(part, b, (kind, q, z), side, .85 * z, .012 + .004 * z) for z in (-1, 1)]
    def yell(b, q): [put("rough", b, ("yell", q, z), 1. if z == 0 else .42, .85 * z, .012 * abs(z)) for z in (0, -1, 1)]
    for k, L in (("verse", V1), ("verse 2", V2)): [her("verse", AT[k] + i, "verse", q, .1 if i % 2 == 0 else .3) for i, q in enumerate(L)]
    for k in ("pre", "pre 2"): [her("song", AT[k] + i, "pre", q, .2 + .06 * i) for i, q in enumerate(PRE)]
    for k in ("chorus", "chorus 2", "chorus 3", "chorus 4"):
        full = k in ("chorus 3", "chorus 4")
        for i, q in enumerate(HOOK): her("song", AT[k] + i, "hook", q, .45 if full else .3 + .1 * (i > 3)); (full or i > 3) and put("song", AT[k] + i, ("hook", (q[0], under(q[1])), 0), .35, .25)
        yell(AT[k] + 7, BREAK)
    [her("verse", AT["quiet"] + 2 * i, "quiet", q, .3) for i, q in enumerate(QUIET)]; [her("song", AT["chant"] + i, "chant", q, .15 + .12 * i) for i, q in enumerate(CHANT)]; her("verse", AT["out"] + 2, "verse", OUT, .2)
    # the breaks: "gee" and "oh" cut up and played like a keyboard, (sixteenth, sound, midi, sixteenths). s in a plan is a scream
    def chop(b, a, w, m, d, g=1., pan=0.): t, x = got["hook", w, 0]; x = x[max(0, int(-t * S) - 1200):]; n = int(d * U * S); y = np.interp(np.arange(n) * 2 ** ((m - 71) / 12), np.arange(len(x)), x, right=0.); y[:60] *= np.linspace(0, 1, 60); e = min(n // 3, 700); y[-e:] *= np.linspace(1, 0, e); P["chops"].put(sec(b, a), y.astype("f4"), g, pan)
    CUTS = {"1": ((0, GEE, 71, .9), (1, GEE, 71, .9), (2, GEE, 74, 1.8), (4, OH, 76, 1.8), (6, GEE, 74, 1.8), (8, OH, 71, 3), (12, GEE, 67, .9), (13, GEE, 67, .9), (14, GEE, 71, 1.8)),
            "2": ((0, OH, 79, 1.8), (3, GEE, 78, 1.8), (6, GEE, 76, 1.8), (8, OH, 74, 1.8), (10, GEE, 76, .9), (11, GEE, 76, .9), (12, OH, 71, 3.6)),
            "3": ((0, GEE, 76, 1.8), (2, GEE, 76, .9), (3, OH, 79, 2.7), (6, GEE, 78, 1.8), (8, OH, 74, 2.7), (11, GEE, 76, .9), (12, GEE, 74, 1.8), (14, GEE, 71, 1.8))}
    lay = lambda b, k, g=1.: [chop(b, *z, g, .3 * (-1) ** i) for i, z in enumerate(CUTS[k])]
    for k, plan in (("break", "s1s1s1s2"), ("break 2", "3132s1s2"), ("break 3", "s1s2s1s2")): [yell(AT[k] + i, GO) if z == "s" else lay(AT[k] + i, z) for i, z in enumerate(plan)]
    [lay(AT["chorus 4"] + i, "2", .35) for i in (1, 3)]; P["rough"].a = room(echo(P["rough"].a), .32)

# ---- the guitars, a section at a time, written as if the lowest string were an A
A_ = (33, 41, 36, 43)      # Em C G D
big = lambda r: [ch(0, r, 5.8, "pick >"), ch(6, r, 5.8), ch(12, r, 3.8)]; chug = lambda r: [(0, P5(r), 1.9, "pick >"), *m(2, 4, 6, 8, 10), (12, P5(r), 1.9, "pick"), *m(14)]; ring = lambda r: [ch(0, r, 14, "pick >")]
eight = lambda r: [(a, P5(r), 1.9, "pick" + (" >" if a % 4 == 0 else ""), .9) for a in range(0, 16, 2)]
BD = [[(0, P5(33), 2.8, "pick >"), *m(3, 4), (6, P5(33), 1.8, "pick >"), *m(9, 10), (12, P5(36), 3.6, "pick >")], [*m(0, 1), (3, P5(33), 2.8, "pick >"), *m(6, 7), (8, P5(34), 7.6, "pick >")]]
RUN = [[*m(0, 2, 3, 4, 6, 7, 8, 10, 11), (12, P5(36), 1.9, "pick >"), (14, P5(36), 1.9, "pick >")], [*m(0, 2, 3, 4, 6, 7), (8, P5(34), 3.8, "pick >"), (12, P5(34), 1.9, "pick >"), (14, P5(34), 1.9, "pick >")]]      # galloping, for the very end
C4 = [big(r) for r in A_]; HOOKG = C4 + C4[:3] + [[ch(0, 43, 3, "pick >")]]; PREG = [eight(41), eight(43), eight(33), eight(43)[:4]]
G = {"verse 2": [chug(r) for r in A_] * 2, "pre": [ring(41), ring(43), eight(33), eight(43)[:4]], "pre 2": PREG, "chorus": HOOKG, "chorus 2": HOOKG, "chorus 3": HOOKG, "chorus 4": HOOKG, "break": BD * 4, "break 2": [eight(r) for r in A_] + BD * 2, "break 3": BD * 2 + RUN * 2, "out": [ring(33)]}
RIGS = {"main": 1., "in": .5, "bite": .28, "bass": 1.}
def play(j): i, k, w = j; return perform(3100 + i, G[k], w)

# ---- the drums: a real kit, a drum machine on top
def drums(b, text, g=1.):
    """'K 0 3 6 | S 8 | ride 0 4' on the real kit, bar b."""
    for row in text.split("|"):
        w, *steps = row.split()
        for a in map(float, steps):
            q = max(0, sec(b, a) + R.normal(0, .002)); v = g * R.uniform(.88, 1)
            if w == "K": P["kick"].put(q, live.drum("kick"), v); P["kick"].put(q, band.drum("kick", int(a) % 3), .45 * v); hits.append((q, .5))
            elif w == "S": P["snare"].put(q, live.drum("snare"), v); P["snare"].put(q, band.drum("snare", int(a) % 4), .4 * v)
            else: P["cym"].put(q, live.drum(w), dict(crash=.8, china=.5, open=.4, ride=.34)[w] * v, dict(crash=-.4, china=.4, open=-.35, ride=.4)[w])
def box(b, text, g=1.):
    """The same, on the drum machine."""
    for row in text.split("|"):
        w, *steps = row.split()
        for a in map(float, steps): q = sec(b, a); P["beat"].put(q, kit.hit(w, int(a) % 4), dict(hat=.22, clap=.7).get(w, 1.) * g, .3 * np.sin(a) if w == "hat" else 0.); w == "kick" and hits.append((q, .9))
def boot(b, a, d, g):
    """A hard kick that is also a bass note."""
    t = np.arange(int(d * U * S)) / S; f0 = 440 * 2 ** ((28 + 12 - 69) / 12); f = f0 + 260 * np.exp(-t / .022) + 60 * np.exp(-t / .07); x = np.tanh(7 * np.sin(2 * np.pi * np.cumsum(f) / S) * np.exp(-t / .3)); x = lp(peq(x, 180, .8, 4.), 5200, 2); x[-600:] *= np.linspace(1, 0, 600); P["beat"].put(sec(b, a), x.astype("f4"), g); hits.append((sec(b, a), 1.))

# ---- the keyboard and the bass
ROOT = (28, 24, 31, 26); CH = ((64, 67, 71), (64, 67, 72), (62, 67, 71), (62, 66, 69))      # Em C G D
RIFF = [((0, 76), (3, 76), (6, 79), (8, 78), (11, 74), (14, 71)), ((0, 76), (3, 76), (6, 79), (8, 81), (11, 79), (14, 78))]
def saw(m, d, crush=0, cut=9000):
    """A cheap keyboard: three saws and a square, a hair apart, optionally through a broken sampler."""
    n = int((d + .03) * S); t = np.arange(n * 2) / S / 2; f = 440 * 2 ** ((m + 0. * t - 69) / 12); y = []
    for side in (0, 1): p = [np.cumsum(f * 2 ** (c / 1200)) / S / 2 + q for c, q in (((-13, .1), (2, .5), (11, .8)) if side else ((-10, .3), (-2, .7), (14, .2)))]; z = sum(2 * (q % 1) - 1 for q in p) / 3 + .5 * np.sign(np.sin(2 * np.pi * p[1])); y.append(ss.resample_poly(z, 1, 2)[:n])
    x = np.stack(y, 1)
    if crush: x = np.repeat(x[::crush], crush, 0)[:n]; x = np.round(x * 12) / 12
    x = lp(x, cut, 2); e = np.ones(n); a, r = 80, int(.025 * S); e[:a] = np.linspace(0, 1, a); e[-r:] = np.linspace(1, 0, r); return (.3 * x * e[:, None]).astype("f4")
def syn(b, a, m, d, g=1., pan=0., **k): P["syn"].put(sec(b, a), saw(m, d * U, **k), g, pan)
def riff(b, g=1., up=0, **k): [syn(b, a, m + up, 2. if a < 14 else 1.6, g, **k) for a, m in RIFF[b % 2]]
def arp(b, i, g, n=16): [syn(b, a, (CH[i % 4] * 2)[(a * 2) % 5 % 3] + 12 * (1 + (a % 4 == 3)), .8, g, .5 * (-1) ** a, cut=7000) for a in range(n)]
SOFT, FAT, DROP = (("sub", .8), ("long_808", .4)), (("long_808", 1.), ("mandible", .45)), (("long_808", 1.), ("mandible", .4))
def low(b, a, d, insts, r, up=0): [P["sub"].put(sec(b, a), note(i, r + up, round(d * U, 5), .95, 0, int(a) % 5), q) for i, q in insts]
# the last break's bass line: (step, steps, semitones over the low E, slides in from). Two bars that answer each other, then the same at a gallop
BASS = [((0, 1.8, 0, 0), (2, .9, 0, 0), (3, 1.8, 12, 0), (5, .9, 0, 0), (6, 1.8, 0, 5), (8, .9, 12, 0), (9, .9, 10, 0), (10, 1.8, 7, 0), (12, 1.8, 3, -3), (14, .9, 15, 0), (15, .9, 3, 0)),
        ((0, 1.8, 0, 0), (2, .9, 12, 0), (3, 2.7, 0, 7), (6, .9, 0, 0), (7, .9, 12, 0), (8, 3.6, 1, -4), (12, .9, 13, 0), (13, .9, 1, 0), (14, 1.8, 1, 8)),
        ((0, .9, 0, 0), (1, .9, 0, 0), (2, .9, 12, 0), (3, .9, 0, 0), (4, 1.8, 0, 5), (6, .9, 12, 0), (7, .9, 0, 0), (8, .9, 0, 0), (9, .9, 12, 0), (10, .9, 10, 0), (11, .9, 7, 0), (12, 1.8, 3, -3), (14, .9, 15, 0), (15, .9, 3, 0)),
        ((0, .9, 0, 0), (1, .9, 12, 0), (2, .9, 0, 0), (3, 2.7, 0, 7), (6, .9, 12, 0), (7, .9, 0, 0), (8, 1.8, 1, -4), (10, .9, 13, 0), (11, .9, 1, 0), (12, .9, 13, 0), (13, .9, 13, 0), (14, 1.8, 1, 8))]
def bassline():
    """An 808 and a plain synth carry it, with a little growl for the teeth."""
    for i, line in enumerate((0, 1, 0, 1, 2, 3, 2, 3)):
        for a, d, up, v in BASS[line]:
            L = round(d * U, 5); parts = [(note("long_808", 28 + up % 12, L, .95, 0, a % 5), 1.), (saw(28 + up, L, cut=1500), .55), (saw(40 + up, L, cut=2200), .22), (note("mandible", 28 + up, L, .95, 0, a % 5), .16)]; n = max(len(q) for q, _ in parts); z = np.zeros((n, 2))
            for q, g in parts: q = q if q.ndim == 2 else np.stack([q, q], 1); z[:len(q)] += g * q / (abs(q).max() + 1e-9)
            z = (np.tanh(1.3 * z) * .5).astype("f4"); P["growl"].put(sec(AT["break 3"] + i, a), bend(z, v, 90) if v else z, 1.)

# ---- everybody but the guitars, bar by bar. b: the bar, i: its number in the section, c: its chord
def intro(b, i, c, last, k):
    arp(b, i, .7); i > 0 and box(b, "kick 0 4 8 12"); i > 1 and box(b, "clap 4 12"); i > 1 and riff(b, .45, crush=6); last and box(b, "snare 12 13 14 15", .6)
def verse_(b, i, c, last, k):
    """Her four words, then the keyboard answers."""
    box(b, "kick 0 4 8" if last else "kick 0 4 8 12"); box(b, "clap 4" if last else "clap 4 12"); box(b, "hat 2 6" if last else "hat 2 6 10 14", 1.1); [low(b, a, 1.7, (("long_808", .8), ("mandible", .3)), ROOT[c], 12 * (a % 4 == 2)) for a in ((0, 2, 4, 6) if last else range(0, 16, 2))]
    if k == "verse 2": arp(b, i, .22)
    if last: return
    [syn(b, a, z + 12, .9, .55, .4 * (-1) ** a, crush=5) for a, z in ((12, CH[c][2]), (13, CH[c][1]), (14, CH[c][2]), (15, CH[c][0] + 12))] if i % 2 else [syn(b, a, CH[c][2] + 12, .9, .5, crush=5) for a in (14, 15)]
    if k == "verse 2": drums(b, "K 0 6 8 | S 4 12 | open 0 4 8 12" + (" | crash 0" if i == 0 else ""), .8)
def pre(b, i, c, last, k):
    arp(b, (1, 3, 0, 3)[i], .4 + .06 * i, 8 if last else 16); low(b, 0, 7 if last else 15, SOFT, (24, 26, 28, 26)[i]); box(b, ("clap 4 12", "clap 4 12", "clap 0 4 8 12", "clap 0 2 4 6")[i], .8)
    drums(b, ("K 0 8", "K 0 8", "K 0 4 8 12 | S 0 2 4 6 8 10 12 14", "K 0 | S 0 1 2 3 4 5 6 7")[i], .55 + .08 * i)
def chorus(b, i, c, last, k):
    if last: drums(b, "K 0 | crash 0 | S 8 10 12 13 14 15"); return
    drums(b, "K 0 6 8 10 | S 4 12 | open 0 4 8 12" + (" | crash 0" if c == 0 else "")); box(b, "clap 4 12 | kick 0 6 8 10", .7); arp(b, i, .5); low(b, 0, 15, SOFT, ROOT[c]); (i > 3 or k in ("chorus 3", "chorus 4")) and riff(b, .5); k == "chorus 4" and riff(b, .3, 12, crush=4)
def break_(b, i, c, last, k):
    if k == "break 2" and i < 4: drums(b, "K 0 2 6 8 10 14 | S 4 12 | ride 0 4 8 12" + (" | crash 0" if i == 0 else "")); riff(b, .7, crush=6); low(b, 0, 15, FAT, ROOT[c])
    elif k == "break 3" and i > 3: drums(b, ("K 0 2 3 6 8 | S 4 8 9 10 11 12 13 14 15" if last else "K 0 2 3 6 8 10 11 14 | S 4 12") + " | china 0 4 8 12" + (" | crash 0 8" if i % 2 == 0 else ""), 1.05); riff(b, .6, crush=6); riff(b, .3, 12, crush=4)
    else: drums(b, ("K 0 3 4 6 9 10 12 | S 8" if i % 2 == 0 else "K 0 1 3 6 7 8 | S 8 14 15") + " | china 0 4 8 12" + (" | crash 0" if c == 0 else ""), 1.05); riff(b, .55, crush=6); k != "break 3" and low(b, 0, 7, DROP, 28)
def quiet(b, i, c, last, k):
    c = (0, 3, 0, 3)[i // 2]
    if i % 2 == 0: [P["syn"].put(sec(b), note("halo", z, 31 * U, .7, 0, 0), .55, .4 * (q - 1)) for q, z in enumerate(CH[c])]
    [P["syn"].put(sec(b, a), note("music_box", CH[c][q % 3] + 12, .6, .7, 0, q % 5), .6, .5 * (-1) ** q) for q, a in enumerate((0, 3, 6, 10, 13))]; i > 3 and arp(b, c, .16 + .04 * (i - 4))
def chant(b, i, c, last, k):
    box(b, ("clap 0 8", "clap 0 4 8 12", "clap 0 4 8 12 | kick 0 4 8 12", "kick 0 2 4 6 8 10 12 14 | snare 0 2 4 6 8 9 10 11 12 13 14 15")[i], .8); [syn(b, a, 52 + 12 * (i > 1), .9, .35 + .1 * i, cut=1200 * 2 ** i) for a in range(0, 16, 2)]
def out(b, i, c, last, k):
    if i == 0: drums(b, "K 0 | crash 0 | S 0"); boot(b, 0, 8, .5)
    i < 3 and arp(b, 0, .5 - .12 * i)
PLAY = {"intro": intro, "verse": verse_, "pre": pre, "chorus": chorus, "break": break_, "quiet": quiet, "chant": chant, "out": out}

def main():
    J = lines_(); B = [(i, k, w) for i, (k, _) in enumerate(FORM) if k in G for w in RIGS]
    with Pool(3, initializer=setup) as p: got = dict(zip(J, p.map(sing, J, 1))); print(len(J), "lines sung", flush=True); band_ = list(zip(B, p.map(play, B, 1))); print(len(B), "guitar parts played", flush=True)
    for (i, k, w), x in band_: P["low" if w == "bass" else "gtr"].put(sec(AT[k]), x, RIGS[w] * {"verse 2": .6, "pre": .7, "pre 2": .85}.get(k, 1.))
    for k, n in FORM: [PLAY[k.split()[0]](AT[k] + i, i, i % 4, i == n - 1, k) for i in range(n)]
    vocals(got); bassline()
    for k, w in (("gtr", .3), ("snare", .35), ("kick", .12), ("cym", .3)): P[k].a = room(P[k].a, w)
    P["cym"].a = lp(peq(P["cym"].a, 4200, .8, -4.), 9000, 2).astype("f4"); P["low"].a = peq(P["low"].a, 120, .8, 3.).astype("f4")
    mix({k: Track(P[k].a, *SET[k]) for k in SET}, H / "build" / TITLE, sorted(hits), -9., dict(seconds=1.5, size=.7, bass=.6, air=.8, lo=250, hi=9000), glue=.1, seconds=sec(N), title=TITLE, tail=2.2, sections=[(k, sec(AT[k]), sec(AT[k] + n)) for k, n in FORM])
if __name__ == "__main__": main()
