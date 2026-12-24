"""HENSHIN, the transformation: she puts on the dress and likes it too much. 200 BPM, D minor. python henshin.py"""
import sys, json; from pathlib import Path; H = Path(__file__).resolve().parent; sys.path[:0] = [str(H), str(H.parents[1] / "engine")]; sys.dont_write_bytecode = True
import sounds; sounds.fetch()
import numpy as np, band, girl, live as L; from multiprocessing import Pool; from band import S, drum, ease, hp, lp, peq, room, sec
from riffs import *; from mix import Track, mix; from pattern import rng; from play import Part
band.tune(200, 5, (38, 45, 50, 55, 59, 64)); TAKES = json.loads((H / "takes.json").read_text())["HENSHIN"]      # which recording of each sound to use, chosen for the private singer

# ---- the song: name, bars, how loud the guitars are
FORM = [("riff", 4, 1.), ("scream", 4, 1.), ("climb", 8, 1.), ("verse", 8, .62), ("build", 8, .85), ("hook", 16, 1.), ("scream", 4, 1.), ("climb", 4, 1.), ("verse", 8, .62), ("build", 8, .85), ("hook", 16, 1.),
        ("breakdown", 16, 1.08), ("bridge", 8, .5), ("build", 4, .8), ("hook", 16, 1.), ("lead", 8, 1.), ("end", 5, 1.)]
AT = np.r_[0, np.cumsum([n for _, n, _ in FORM])].astype(int); TOTAL = int(AT[-1])
gal = lambda r, top: [(0, pc(r), 1.8, "pick >"), *[(a, r, .9, "mute", .9) for a in (3, 4, 6, 7, 8, 11, 12)], (14, pc(top), 1.8, "pick")]
low8 = lambda r: [(0, pc(r), 5.6, "pick >"), *[(a, r, .9, "mute", .88) for a in (6, 8, 10)], (12, pc(r), 3.6, "pick")]
SLOW = [[(0, 33, 6., "pick >"), (8, pc(34), 5.6, "pick >"), (14, 33, .9, "mute", 1.), (15, 33, .9, "mute", 1.)], [(0, 33, 6., "pick >"), (8, (45, 46), 3.8, "pick >"), (12, 52, 3.6, "pick harm:4 ~ >")]]
def bars(kind, n):
    if kind in ("riff", "scream"): return R1
    if kind == "climb": return (CLIMB * 2)[:n]
    if kind == "verse": return [gal(33, 36), gal(33, 38), gal(33, 36), gal(33, 40), gal(41, 43), gal(41, 45), gal(43, 45), gal(43, 47 - 0)]
    if kind == "build": return ([low8(r) for r in (41, 43, 45, 48)] if n == 8 else []) + [trem(41), trem(43), trem(45), [(0, pc(45), 3.8, "pick >"), (4, pc(45), 3.8, "pick >"), (8, pc(45), 2.6, "pick >")]]
    if kind in ("hook", "lead"): return ([sweet(r) for r in CUTE] * 2)[:n]
    if kind == "breakdown": return BD * 2 + BD * 2 + SLOW * 2 + BD + [BD[0], [(0, 33, 7.6, "pick >")]]
    if kind == "bridge": return [[(0, (r, r + 7), 15.6, "pick", .6)] for r in (41, 43, 45, 48, 41, 43, 45, 45)]
    if kind == "end": return R1[:3] + [CLIMB[1], [(0, pc(33), 15.5, "pick >")]]
TUNE = [(77, 77, 76, 74, 79, None, 76, None), (77, None, 76, 74, 72, 77, None, None), (74, 74, 76, 77, 79, None, 76, None), (77, None, 74, 74, 76, 77, None, None)]      # the hook in quarters, for the lead guitar
def lead(third=0):
    out = []; scale = [57, 58, 60, 62, 64, 65, 67, 69, 70, 72, 74, 76]
    for i, row in enumerate(TUNE):
        for j, m in enumerate(row):
            if m is None: continue
            d = 4 * (1 + next((k for k, q in enumerate(row[j + 1:]) if q is not None), len(row) - j - 1)); q = m - 12; q = scale[max(0, scale.index(q) - 2)] if third else q; out.append((i * 32 + j * 4, q, d - .2, "pick ~" if d > 4 else "pick", .9))
    return out
def harmony(seed): a, b = band.real(lead(), 200, "main", seed, True, (0,)), band.real(lead(1), 200, "main", seed + 3, True, (1,)); k = min(len(a), len(b)); return a[:k] * [.6, 1.] + b[:k] * [1., .6]
def quiet(seed):
    """Eight bars with no amp at all, each string its own hand."""
    R = np.random.default_rng(seed); x = 0
    for v in range(4):
        q = [(b * 16 + 2 * k, (r + 5 + 12 * (r + 5 < 50) + np.array([0, 7, 12, 15 if r == 45 else 16]))[v], 15 - 2 * k, "pick", R.uniform(.6, .85)) for b, r in enumerate((41, 43, 45, 48, 41, 43, 45, 45)) for k in range(8) if (0, 1, 2, 3, 2, 3, 1, 2)[k] == v]
        y = L.strings([(a, int(m), d, h, g) for a, m, d, h, g in q], .075, R, 8 * 1.2 + .8); x = x + y[:, None] * [1 - .25 * (v - 1.5) / 1.5, 1 + .25 * (v - 1.5) / 1.5]
    x = room(peq(hp(x, 140), 3000, .7, 3.), .7); return x / np.percentile(abs(x), 99.9) * .5
def job(q): s, kind, n, what = q; return perform(s, bars(kind, n), what, dict(lead=harmony, arp=quiet).get(what))
JOBS = sorted([(s, k, n, w) for s, (k, n, _) in enumerate(FORM) for w in (("arp", "bass") if k == "bridge" else ("main", "in", "thick", "bite", "bass") + (("lead",) if k == "lead" else ()))], key=lambda q: -q[2])

# ---- the words
LINES = dict(break_=("ja", "ko wa shi te", [(0, 74, 3.5), (4, 74, 3.5), (8, 76, 3.5), (12, 77, 13)], "scream"),
             laugh=("ja", "wa ra e", [(0, 74, 3.5), (4, 76, 3.5), (8, 77, 14)], "scream"),
             mirror=("ja", "ka ga mi no na ka de", [(0, 74, 4), (4, 74, 4), (8, 72, 4), (12, 70, 4), (16, 72, 4), (20, 74, 4), (24, 76, 7)], "sing"),
             who=("ja", "wa ra u no wa da re", [(0, 77, 4), (4, 76, 4), (8, 74, 4), (12, 72, 4), (16, 74, 4), (20, 72, 4), (24, 69, 7)], "sing"),
             pretty=("en", "pretty little monster", [(0, 77, 4), (4, 77, 4), (8, 76, 4), (12, 74, 4), (16, 79, 8), (24, 76, 7)], "sing"),
             smile=("en", "smile until you are mine", [(0, 77, 8), (8, 74, 4), (12, 74, 4), (16, 76, 2), (18, 76, 2), (20, 77, 11)], "sing"),
             look=("en", "look at me now", [(0, 67, 2.5), (3, 67, 2.5), (6, 67, 4), (12, 65, 12)], "growl"),
             now=("en", "smile for me now", [(0, 67, 2.5), (3, 67, 2.5), (6, 67, 4), (12, 64, 16)], "growl"))
def fit(ps): return {5: (0, 4, 8, 12, 16), 6: (0, 3, 6, 8, 12, 16), 7: (0, 3, 6, 8, 11, 14, 16), 8: (0, 2, 4, 6, 8, 11, 14, 16)}[len(ps)]
def sung(ps, last=9): at = fit(ps); return [(a, p, (b - a) if b else last) for a, p, b in zip(at, ps, (*at[1:], None))]
W = dict(ribbon=("ja", "ri bon o mu sun de", sung((69, 69, 72, 74, 72, 69))), dress=("ja", "hi ka ri no do re su", sung((72, 72, 74, 72, 69, 67, 69))), cute=("ja", "ka wa i i da ke ja", sung((70, 70, 72, 74, 72, 70, 74))), more=("ja", "mo ta ri na i no", sung((72, 72, 74, 76, 74, 72))),
         magic=("ja", "ma ho no ko to ba", sung((69, 69, 72, 74, 72, 69))), tears=("ja", "ki ra ki ra no na mi da", sung((72, 72, 74, 74, 72, 69, 67, 69))), scary=("ja", "ko wa i ka o mo", sung((70, 70, 72, 74, 72, 74))), love=("ja", "su ki ni naq te ne", sung((72, 72, 74, 76, 74, 76))),
         became=("en", "what have i become", [(0, 77, 8), (8, 76, 4), (12, 74, 4), (16, 72, 4), (20, 77, 11)]), every=("en", "everybody loves me", [(0, 74, 4), (4, 74, 4), (8, 76, 4), (12, 77, 4), (16, 79, 8), (24, 76, 7)]), hungry=("en", "hungry for some more", [(0, 77, 4), (4, 77, 4), (8, 76, 4), (12, 74, 4), (16, 77, 14)]))
LINES |= {k: (*q, "sing") for k, q in W.items()}
HOOK = [("pretty", 0), ("became", 2), ("every", 4), ("smile", 6), ("pretty", 8), ("hungry", 10), ("every", 12), ("smile", 14)]
def words():
    out = []; nth = {}
    for (kind, n, _), b in zip(FORM, AT):
        i = nth[kind] = nth.get(kind, -1) + 1; add = lambda *qs: out.extend((k, int(b) + o) for k, o in qs)
        if kind == "scream": add(("break_", 0), ("laugh", 2))
        if kind == "verse": add(*zip((("ribbon", "dress", "cute", "more"), ("magic", "tears", "scary", "love"))[i], (0, 2, 4, 6)))
        if kind == "build" and n == 8: add(("mirror", 0), ("who", 2), ("break_", 4), ("laugh", 6))
        if kind == "build" and n == 4: add(("break_", 0), ("laugh", 2))
        if kind == "hook": add(*HOOK)
        if kind == "breakdown": add(("look", 0), ("now", 2), ("look", 8), ("now", 10), ("break_", 12))
        if kind == "bridge": add(("mirror", 0), ("who", 2), ("mirror", 4), ("who", 6))
        if kind == "end": add(("break_", 0), ("laugh", 3))
    return out
def vocals(pool):
    P = lambda n: Part(200, TOTAL * 4 + 8, n, loose=0.); song, rough, crowd = P("song"), P("rough"), P("crowd"); R = np.random.default_rng(4); br = next(int(b) for (k, n, _), b in zip(FORM, AT) if k == "bridge")
    girl.perform(pool, song, rough, LINES, TAKES, words(), lambda k, b: br <= b < br + 8, sec, .32, .2, .19); hai = []
    for (kd, n, _), b in zip(FORM, AT):
        if kd == "climb": hai += [(b + i, a) for i in range(n) for a in ((4, 12) if i % 4 < 3 else (4,))]
        if kd == "build": hai += [(b + n - 4 + i, a) for i in range(4) for a in ((4, 12), (4, 12), (0, 4, 8, 12), (0, 4))[i]]
        if kd == "hook" and b == [q for (z, *_), q in zip(FORM, AT) if z == "hook"][-1]: hai += [(b + i, a) for i in range(16) for a in (4, 12)]
        if kd == "lead": hai += [(b + i, a) for i in range(8) for a in (4, 12)]
        if kd == "breakdown": hai += [(b + i, a) for i in (4, 5, 6, 7) for a in (0, 8)]
    girl.crowd(crowd, "ha i", [(0, 72, 1.7), (1.7, 70, 1.5)], hai, R, sec)
    return dict(song=Track(song.a, 6., 0, .04, 0, 160, 0.), rough=Track(rough.a, 5., 0, .06, 0, 150, 0.), crowd=Track(crowd.a, 3., 1, .1, 0, 180, 2.))

def make(name="HENSHIN"):
    R = rng("henshin"); P = lambda n: Part(200, TOTAL * 4 + 8, n, loose=0.); gtr, solo, low, kick, snare, cym = ps = [P(q) for q in "gtr solo low kick snare cym".split()]; hits = []; L.LAST.clear(); G4 = dict(main=1., thick=.4, bite=.28); G4["in"] = .5
    with Pool(6) as pool: got = pool.map(job, JOBS, 1); extra = vocals(pool)
    for (s, k, n, w), x in zip(JOBS, got):
        z, g = sec(int(AT[s])), FORM[s][2]
        if w == "bass": low.put(z, x, .7 if k == "bridge" else 1.)
        elif w == "lead": solo.put(z, x)
        elif w == "arp": gtr.put(z, x, g)
        else: gtr.put(z, x, g * (.9 if w == "thick" and k == "breakdown" else G4[w]))
    def at(b, a): return max(0, sec(b, a) + R.normal(0, .002))
    def K(b, a, g=1.): q = at(b, a); g *= R.uniform(.88, 1); kick.put(q, L.drum("kick"), g); kick.put(q, drum("kick", int(a) % 3), .45 * g); hits.append((q, .5))
    def SN(b, a, g=1.): q = at(b, a); snare.put(q, L.drum("snare"), g); snare.put(q, drum("snare", int(a) % 4), .4 * g)
    def TM(n, b, a, g=.8): snare.put(at(b, a), L.drum(n), g, .35 if n == "toml" else -.3)
    def C(n, b, a, g, pan): cym.put(at(b, a), L.drum(n), g * R.uniform(.85, 1), pan)
    fills = [((8, SN), (10, SN), (12, "tomh"), (13, "tomh"), (14, "toml"), (15, "toml")), ((8, SN), (11, SN), (12, SN), (13, SN), (14, SN), (15, SN)), ((12, "tomh"), (13, SN), (14, "toml"), (15, SN))]
    for s, ((k, n, _), b0) in enumerate(zip(FORM, map(int, AT))):
        bs = bars(k, n); k not in ("bridge",) and C("crash", b0, 0, .8, -.4); fill = fills[s % 3]; cut = fill[0][0]
        for i in range(n):
            b = b0 + i; last = i == n - 1 and k not in ("bridge", "end", "build"); full = cut if last else 16; picks = sorted({int(a) for a, *_ in bs[i]})
            if k in ("riff", "scream", "climb"): [K(b, a) for a in picks if a < full]; [SN(b, a) for a in (4, 12) if a < full]; [C("open", b, a, .4, -.35) for a in range(0, full, 4)]; i and i % 2 == 0 and C("crash", b, 0, .6, .4)
            elif k == "verse": [K(b, a, .9) for a in (0, 3, 6, 8, 11, 14) if a < full]; [SN(b, a, .85) for a in (4, 12) if a < full]; [C("ride", b, a, .3, .4) for a in range(0, full, 4)]
            elif k == "build":
                j = i - (n - 4)
                if j < 0: K(b, 0); K(b, 6); SN(b, 8, .9); [C("ride", b, a, .3, .4) for a in (0, 4, 8, 12)]
                elif j < 3: [SN(b, a, .45 + .1 * j + .012 * a) for a in range(0, 16, (4, 2, 1)[j])]; [K(b, a, .8) for a in (0, 4, 8, 12)]
                else: [(K(b, a), SN(b, a), C("crash", b, a, .6, -.4)) for a in (0, 4, 8)]                  # three hits, then nothing
            elif k in ("hook", "lead"): [K(b, a, .92) for a in range(0, full, 2 if i % 8 < 4 and k == "hook" else 1)]; [SN(b, a) for a in (4, 12) if a < full]; [C("ride", b, a, .35, .4) for a in range(0, full, 4)]; i and i % 4 == 0 and C("crash", b, 0, .7, -.4)
            elif k == "breakdown":
                [K(b, a) for a in picks]
                if i < n - 1: SN(b, 8, 1.1); [C("china", b, a, .45, .4) for a in ((0, 8) if not 8 <= i < 12 else (0,))]
                last = False
            elif k == "bridge": i >= 4 and [C("ride", b, a, .2, .3) for a in (0, 8)]; i == 7 and [TM("toml", b, a, .3 + .04 * a) for a in range(8, 16, 2)]
            elif k == "end": [K(b, a) for a in picks if i < 4]; i < 4 and [SN(b, a) for a in (4, 12)]; i < 4 and [C("open", b, a, .4, -.35) for a in range(0, 16, 4)]; i == 4 and (K(b, 0), SN(b, 0), C("crash", b, 0, .8, .4))
            if last: [f(b, a, .6 + .03 * (a - 8)) if callable(f) else TM(f, b, a) for a, f in fill]
    gtr.a = room(gtr.a, .3); solo.a = room(solo.a, .5); snare.a = room(snare.a, .35); kick.a = room(kick.a, .12); cym.a = lp(peq(room(cym.a, .3), 4200, .8, -4.), 9000, 2).astype("f4"); low.a = peq(low.a, 120, .8, 3.).astype("f4")
    SET = dict(gtr=(7.5, 1, .07, .05, 95, 3.), solo=(3.5, 0, .2, 0, 200, 1.), low=(-1., 2, 0., .3, 28, 5., -2.), kick=(2.5, 1, .02, 0, 30), snare=(6.8, 1, .14, 0, 110), cym=(-7., 2, .1, .1, 350, 4.))
    mix({**{p.name: Track(p.a, *SET[p.name]) for p in ps}, **extra}, H / "build" / name, hits, -8.5, dict(seconds=1.5, size=.7, bass=.6, air=.8, lo=250, hi=9000), glue=.1, seconds=sec(TOTAL), title=name, tail=2.5, sections=[(k, sec(int(a)), sec(int(z))) for (k, *_), a, z in zip(FORM, AT, AT[1:])])
if __name__ == "__main__": make()
