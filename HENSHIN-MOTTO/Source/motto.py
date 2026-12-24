"""MOTTO, more: she can not stop, and keeps asking if she is still cute. 150 BPM, drop C. python motto.py"""
import sys, json; from pathlib import Path; H = Path(__file__).resolve().parent; sys.path[:0] = [str(H), str(H.parents[1] / "engine")]; sys.dont_write_bytecode = True
import sounds; sounds.fetch()
import numpy as np, band, girl, live as L; from multiprocessing import Pool; from band import S, drum, ease, hp, lp, peq, room, sec
from riffs import *; from mix import Track, mix; from pattern import rng; from play import Part
band.tune(150, 3, (36, 43, 48, 53, 57, 62)); TAKES = json.loads((H / "takes.json").read_text())["MOTTO"]

# ---- the song: name, bars, how loud the guitars are
FORM = [("intro", 2, .7), ("riff", 6, 1.), ("verse", 8, .75), ("build", 8, .85), ("hook", 16, 1.), ("gap", 2, 1.), ("break1", 8, 1.05), ("verse", 8, .75), ("build", 4, .85), ("hook", 16, 1.), ("gap", 2, 1.), ("break2", 16, 1.08), ("hook", 8, 1.), ("gap", 2, 1.), ("break3", 9, 1.12)]
AT = np.r_[0, np.cumsum([n for _, n, _ in FORM])].astype(int); TOTAL = int(AT[-1])
gr = lambda x, y: [(0, pc(33), 1.8, "pick >"), *m(3, 4), (6, pc(33), 1.8, "pick >"), *m(9, 10), (12, pc(x), 1.8, "pick"), (14, pc(y), 1.8, "pick")]
RIFF = [gr(34, 33), gr(36, 34), gr(34, 33), [(0, pc(33), 1.8, "pick >"), *m(3, 4), (6, (45, 46), 1.8, "pick >"), *m(9, 10), (12, 52, 3.6, "pick harm:4 ~ >")]]
bounce = lambda r: [(0, pc(r), 1.6, "pick >"), (3, r, .9, "mute", .95), (6, pc(r), 1.6, "pick"), (10, r, .9, "mute", .95), (11, r, .9, "mute", .9), (14, pc(r), 1.6, "pick")]
wide = lambda r: [(0, pc(r), 3.7, "pick >"), (4, pc(r), 1.8, "pick"), (6, pc(r), 3.7, "pick >"), (10, r, .9, "mute", .9), (11, r, .9, "mute", .9), (12, pc(r), 3.7, "pick")]
X = [[(0, P5(33), 2.6, "pick >"), *m(3, 4), (6, P5(33), 1.8, "pick >"), (10, P5(34), 1.8, "pick"), (12, (45, 46), 3.6, "pick >")], [*m(0, 1), (3, P5(33), 2.8, "pick >"), *m(6, 7), (8, P5(33), 1.8, "pick"), (11, P5(34), 4.7, "pick > slide:2")]]
Y = [[(0, P5(33), 7.4, "pick >"), (8, P5(34), 5.6, "pick >"), *m(14, 15)], [(0, P5(33), 7.4, "pick >"), (10, (45, 46), 1.8, "pick >"), (12, 52, 3.6, "pick harm:4 ~ >")]]
Z = [[(0, P5(33), 11.5, "pick >"), (12, P5(34), 3.6, "pick >")], [(0, P5(33), 9.5, "pick >"), *m(10, 11), (12, (45, 46), 3.6, "pick >")]]
HOOK = [41, 43, 45, 48, 41, 43, 40, 45]
def bars(kind, n):
    if kind in ("intro", "riff"): return [gr(34, 33), gr(36, 34)] if n == 2 else RIFF + RIFF[2:]
    if kind == "verse": return [bounce(r) for r in (33, 33, 33, 33, 41, 41, 40, 40)]
    if kind == "build": return [wide(r) for r in (38, 38, 40, 40)][:4 if n == 8 else 2] + ([trem(41), trem(43)] if n == 8 else []) + [trem(40), [(0, pc(40), 3.7, "pick >"), (4, pc(40), 3.7, "pick >"), (8, pc(40), 2.6, "pick >")]]
    if kind == "hook": return ([wide(r) for r in HOOK] * 2)[:n]
    if kind == "gap": return [[(0, P5(33), 1.8, "pick >")], []]
    if kind == "break1": return X * 4
    if kind == "break2": return X * 2 + Y * 2 + X * 2 + Y * 2
    if kind == "break3": return Z * 2 + Y + Z + [[(0, pc(33), 15., "pick >")]]
def job(q): s, kind, n, what = q; return perform(s, bars(kind, n), what)
JOBS = sorted([(s, k, n, w) for s, (k, n, _) in enumerate(FORM) for w in ("main", "in", "thick", "bite", "bass")], key=lambda q: -q[2])

# ---- the words
def verse(ps): at = {5: (0, 3, 6, 8, 12), 6: (0, 3, 6, 8, 11, 14)}[len(ps)]; return [(a, p, (b - a) if b else 9) for a, p, b in zip(at, ps, (*at[1:], None))]
def hop(*ps): return [(2 * i, p, 2 if i < 6 else 8) for i, p in enumerate(ps)]                        # seven quick ones, the last one held: a new hook rhythm
W = dict(again=("ja", "mo iq ka i da ke", verse((67, 68, 70, 72, 70, 68))), stop=("ja", "to ma ra na i no", verse((72, 70, 68, 67, 68, 67))), sweet_=("ja", "a ma i a ma i", verse((68, 70, 72, 70, 68, 72))), voice=("ja", "ki mi no ko e", verse((74, 72, 71, 72, 74))),
         run=("ja", "ni ge na i de ne", verse((67, 67, 68, 70, 68, 67))), play=("ja", "a so bo o yo", verse((72, 70, 68, 67, 67))), fangs=("ja", "ki ba mo tsu me mo", verse((68, 70, 72, 70, 68, 72))), cute=("ja", "ka wa i i de sho", verse((74, 74, 72, 71, 72, 74))),
         yet=("ja", "ma da ta ri na i", verse((72, 72, 77, 75, 74, 72))), give=("ja", "moq to cho da i", verse((74, 74, 75, 74, 71))),
         bow=("en", "one more ribbon one more bow", hop(72, 72, 75, 75, 74, 72, 74)), go=("en", "one more bite and then i go", hop(72, 72, 75, 75, 77, 75, 79)), called=("en", "everybody wants some more", hop(79, 79, 77, 75, 77, 75, 74)), mute_=("en", "everyone is on the floor", hop(74, 74, 75, 74, 72, 71, 72)),
         crown=("en", "one more heart and one more crown", hop(72, 72, 75, 75, 74, 72, 74)), tower=("en", "one more little tower down", hop(72, 72, 75, 75, 77, 75, 79)))
LINES = dict(more_=("ja", "moq to", [(0, 74, 3.7), (4, 79, 11)], "scream"), eat=("ja", "ta be cha u zo", [(0, 74, 1.9), (2, 74, 1.9), (4, 76, 1.9), (6, 76, 1.9), (8, 79, 14)], "scream"), sure=("ja", "ka wa i i de sho", [(0, 74, 3.8), (4, 74, 1.9), (6, 74, 1.9), (8, 76, 3.8), (12, 76, 3.8), (16, 79, 11)], "scream"),
             still=("en", "am i still cute", [(0, 67, 3.5), (4, 67, 3.5), (8, 67, 3.8), (12, 65, 12)], "growl"), answer=("en", "answer me", [(0, 67, 3.8), (4, 67, 3.8), (8, 64, 14)], "growl")) | {k: (*q, "sing") for k, q in W.items()}
def words():
    out = []; nth = {}
    for (kind, n, _), b in zip(FORM, AT):
        i = nth[kind] = nth.get(kind, -1) + 1; add = lambda *qs: out.extend((k, int(b) + o) for k, o in qs)
        if kind == "riff": add(("more_", 0), ("eat", 2), ("more_", 4))
        if kind == "verse": add(*zip((("again", "stop", "sweet_", "voice"), ("run", "play", "fangs", "voice"))[i], (0, 2, 4, 6)))
        if kind == "build": add(("yet", 0), ("give", 2)) if n == 8 else add(("yet", 0))
        if kind == "hook": add(*zip(("bow", "go", "called", "mute_", "crown", "tower", "called", "mute_") if i < 2 else ("crown", "tower", "called", "mute_"), range(0, 16, 2)))
        if kind == "gap": add(("cute" if i < 2 else "sure", 0))
        if kind == "break1": add(("still", 0), ("answer", 2), ("more_", 6))
        if kind == "break2": add(("still", 0), ("answer", 2), ("eat", 6), ("still", 8), ("answer", 10), ("more_", 14))
        if kind == "break3": add(("still", 0), ("answer", 2), ("still", 4), ("answer", 6), ("more_", 8))
    return out
def vocals(pool):
    P = lambda n: Part(150, TOTAL * 4 + 8, n, loose=0.); song, rough, crowd = P("song"), P("rough"), P("crowd"); R = np.random.default_rng(5)
    girl.perform(pool, song, rough, LINES, TAKES, words(), lambda k, b: k == "cute", sec, .3, .15, .17); hits = []
    for (k, n, _), b in zip(FORM, AT):
        if k == "hook": hits += [(b + i, a) for i in range(1, n, 2) for a in (8, 12)]                        # she sings, they answer
        if k == "build": hits += [(b + n - 4 + i, a) for i in range(4) for a in ((), (12,), (0, 4, 8, 12), (0, 4))[i]] if n == 4 else [(b + 4 + i, a) for i in range(4) for a in ((0, 8), (0, 8), (0, 4, 8, 12), (0, 4))[i]]
        if k in ("break1", "break2"): hits += [(b + i, a) for i in (4, 5) + ((12, 13) if n == 16 else ()) for a in (0, 8)]
    girl.crowd(crowd, "moq to", [(0, 71, 1.7), (2, 72, 1.7)], hits, R, sec)
    return dict(song=Track(song.a, 6., 0, .04, 0, 160, 0.), rough=Track(rough.a, 5., 0, .06, 0, 150, 0.), crowd=Track(crowd.a, 3.5, 1, .1, 0, 180, 2.))

def make(name="MOTTO"):
    R = rng("motto"); P = lambda n: Part(150, TOTAL * 4 + 8, n, loose=0.); gtr, low, kick, snare, cym = ps = [P(q) for q in "gtr low kick snare cym".split()]; hits = []; L.LAST.clear(); G4 = {"main": 1., "thick": .4, "bite": .28, "in": .5}
    with Pool(6) as pool: got = pool.map(job, JOBS, 1); extra = vocals(pool)
    for (s, k, n, w), x in zip(JOBS, got):
        z, g = sec(int(AT[s])), FORM[s][2]
        if k == "gap": e = int(.55 * S); x = x[:e].copy(); x[-9600:] *= np.linspace(1, 0, 9600)[:, None] ** 2
        if w == "bass": k != "intro" and low.put(z, x, 1.)
        else: gtr.put(z, x, g * (.9 if w == "thick" and k[:5] == "break" else G4[w]))
    def at(b, a): return max(0, sec(b, a) + R.normal(0, .002))
    def K(b, a, g=1.): q = at(b, a); g *= R.uniform(.88, 1); kick.put(q, L.drum("kick"), g); kick.put(q, drum("kick", int(a) % 3), .45 * g); hits.append((q, .5))
    def SN(b, a, g=1.): q = at(b, a); snare.put(q, L.drum("snare"), g); snare.put(q, drum("snare", int(a) % 4), .4 * g)
    def TM(n, b, a, g=.8): snare.put(at(b, a), L.drum(n), g, .35 if n == "toml" else -.3)
    def C(n, b, a, g, pan): cym.put(at(b, a), L.drum(n), g * R.uniform(.85, 1), pan)
    fills = [((10, SN), (12, "tomh"), (13, "tomh"), (14, "toml"), (15, "toml")), ((8, SN), (11, SN), (12, SN), (14, SN), (15, SN)), ((12, "tomh"), (13, SN), (14, "toml"), (15, SN))]
    for s, ((k, n, _), b0) in enumerate(zip(FORM, map(int, AT))):
        bs = bars(k, n); k not in ("intro", "gap") and C("crash", b0, 0, .8, -.4); fill = fills[s % 3]
        for i in range(n):
            b = b0 + i; last = i == n - 1 and k in ("riff", "verse"); full = fill[0][0] if last else 16; picks = sorted({int(a) for a, *_ in bs[i]})
            if k == "intro": [C("open", b, a, .3, -.35) for a in range(0, 16, 4)]; i == 1 and [SN(b, a, .5 + .03 * a) for a in (8, 10, 12, 13, 14, 15)]
            elif k == "riff": [K(b, a) for a in picks if a < full]; [SN(b, a) for a in (4, 12) if a < full]; [C("open", b, a, .4, -.35) for a in range(0, full, 4)]; i == 4 and C("crash", b, 0, .6, .4)
            elif k == "verse": [K(b, a) for a in (0, 3, 6, 10, 14) if a < full]; full > 8 and SN(b, 8); [C("ride", b, a, .3 if a % 4 == 0 else .18, .4) for a in range(0, full, 2)]
            elif k == "build":
                j = i - (n - 4)
                if j < 0 or (n == 4 and j < 2): [K(b, a, .95) for a in (0, 6, 8)]; [SN(b, a, .9) for a in (4, 12)]; [C("ride", b, a, .3, .4) for a in (0, 4, 8, 12)]
                elif j < 3: [SN(b, a, .45 + .1 * j + .012 * a) for a in range(0, 16, (4, 2, 1)[j])]; [K(b, a, .8) for a in (0, 4, 8, 12)]
                else: [(K(b, a), SN(b, a), C("crash", b, a, .6, -.4)) for a in (0, 4, 8)]
            elif k == "hook": [K(b, a, .95) for a in ((0, 2, 6, 8, 10, 14) if i % 8 < 4 else range(0, 16, 2))]; [SN(b, a) for a in (4, 12)]; [C("ride", b, a, .35, .4) for a in range(0, 16, 4)]; i and i % 4 == 0 and C("crash", b, 0, .7, -.4)
            elif k == "gap": i == 0 and (K(b, 0), SN(b, 0, .9))
            else: [K(b, a) for a in picks]; i < n - (k == "break3") and SN(b, 8, 1.1); [C("china", b, a, .45, .4) for a in ((0, 8) if bs[i] in X else (0,))]; i == n - 1 and k == "break3" and (SN(b, 0), C("crash", b, 0, .8, .4))
            if last: [f(b, a, .6 + .03 * (a - 8)) if callable(f) else TM(f, b, a) for a, f in fill]
    gtr.a = room(gtr.a, .3); snare.a = room(snare.a, .35); kick.a = room(kick.a, .12); cym.a = lp(peq(room(cym.a, .3), 4200, .8, -4.), 9000, 2).astype("f4"); low.a = peq(low.a, 120, .8, 3.).astype("f4")
    SET = dict(gtr=(7.5, 1, .07, .05, 90, 3.), low=(-1., 2, 0., .3, 28, 5., -2.), kick=(2.5, 1, .02, 0, 30), snare=(6., 1, .14, 0, 110), cym=(-7., 2, .1, .1, 350, 4.))
    mix({**{p.name: Track(p.a, *SET[p.name]) for p in ps}, **extra}, H / "build" / name, hits, -8.5, dict(seconds=1.5, size=.7, bass=.6, air=.8, lo=250, hi=9000), glue=.1, seconds=sec(TOTAL), title=name, tail=2.5, sections=[(k, sec(int(a)), sec(int(z))) for (k, *_), a, z in zip(FORM, AT, AT[1:])])
if __name__ == "__main__": make()
