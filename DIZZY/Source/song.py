"""DIZZY. 150 BPM half time in E minor. Everything high up walks in circles around her, and "spin it back" grabs the beat and runs it backwards."""
import sys; from pathlib import Path; HERE_ = Path(__file__).resolve().parent; sys.path[:0] = [str(HERE_), str(HERE_.parents[1] / "engine")]; sys.dont_write_bytecode = True
import numpy as np, kit; from effects import bling, cork, orbit, ring, shutter, wobble; from lines import *
from bank import note; from mix import Track, mix; from pattern import breaks, rng; from play import Part, bend, clashes
from voices import S, hp, move, noise, peq, tm
at = lambda b, a=0.: (b * 16 + a) * U
FORM = [("intro", 4), ("hook 1", 8), ("verse 1", 8), ("hook 2", 8), ("drop 1", 16), ("verse 2", 8), ("hook 3", 8), ("bridge", 8), ("build", 4), ("drop 2", 16), ("hook 4", 8), ("last hook", 8), ("out", 4)]
AT, z = {}, 0
for n_, k_ in FORM: AT[n_] = z; z += k_
N = z; WH = [(n, i) for n, k in FORM for i in range(k)]; LEN = dict(FORM)
Em, C, F, B, Am, G = (28, (59, 64, 67)), (36, (60, 64, 67)), (29, (60, 65, 69)), (35, (59, 63, 66)), (33, (60, 64, 69)), (31, (59, 62, 67))
LOOP = {"verse 1": [Em, Em, F, Em, C, Em, F, B], "verse 2": [Em, Em, F, Em, C, Em, F, B], "bridge": [Am, Am, F, F, C, C, B, B], "build": [Em, Em, F, B], "drop 1": [Em, C, F, Em, Em, G, F, B], "drop 2": [Em, G, F, Em, C, G, F, B]}
CH = [LOOP.get(n, [Em, C, F, Em])[i % len(LOOP.get(n, [0] * 4))] for n, i in WH]; ch = lambda b: CH[min(b, N - 1)]


def make():
    P = lambda q: Part(BPM, N * 4 + 6, q, loose=0.); R = rng("dizzy", "full"); hits = []
    girl, ads, bits, kicks, drums, tops, bass, growl, keys, lead, walls, air, cam = ps = [P(q) for q in "girl ads bits kicks drums tops bass growl keys lead walls air cam".split()]
    def K(b, a, name="kick", g=1.): kicks.put(at(b, a), kit.hit(name, int(a) % 4), g); hits.append((at(b, a), min(1., g)))
    def h(b, a, name, g, pan=0.): tops.put(at(b, a), kit.hit(name, int(R.integers(4))), g * R.uniform(.92, 1.06), pan)
    def low(b, a, d, L_, u=0, v=0):
        m = ch(b)[0] + u
        for inst, q in L_: x = note(inst, m, round(d * U, 5), .95, (int(a) + b) % 3 if inst == "mandible" else 0, int(a) % 5); (bass if inst in ("sub", "long_808") else growl).put(at(b, a), bend(x, v, 110) if v else x, q)
        bass.log.append((b * 4 + a / 4, m, d / 4 * .6, "bass"))
    def arp(p, b, inst, steps, up=12, g=1., d=.3): T = ch(b)[1]; [(p.put(at(b, a), note(inst, T[(k + b) % 3] + up + 12 * (k % 6 > 2), d, .8, 0, k % 5), g), p.log.append((b * 4 + a / 4, T[(k + b) % 3] + up, .12, inst))) for k, a in enumerate(steps)]
    def rise(b, a, d): t = tm(d * U); u = t / t[-1]; air.put(at(b, a), move(noise(R, len(t), 2), 400 + 6000 * u ** 2, 1.5, 1) * (u ** 2 * np.minimum(1, (1 - u) / .02))[:, None], 1.)
    def cut(line, k, long, m):
        t_, e = HOOK[line]; t, x = sing(t_, e); i = max(0, int((1 + e[k][0] * U - t) * S) - 1200); n = int(long * U * S); y = np.interp(np.arange(n) * 2 ** ((m - e[k][1]) / 12), np.arange(len(x) - i), x[i:], right=0.); z = min(n // 3, 300); y[:60] *= np.linspace(0, 1, 60); y[-z:] *= np.linspace(1, 0, z); return y
    RIFF = [((0, 2, 1, 0, 1.8), (2, 3, 2, 0, .9), (3, 2, 1, 0, 1.8), (6, 3, 0, 12, 1.8), (8, 2, 2, 0, .9), (9, 3, 1, 0, .9), (10, 2, 0, 0, 1.6)), ((0, 2, 2, 0, 1.8), (3, 3, 1, 0, .9), (4, 2, 2, 0, 1.8), (7, 3, 1, 0, .9), (8, 2, 0, 12, 1.8), (11, 2, 2, 0, .9), (12, 3, 1, 0, .9), (13, 3, 1, 0, .9), (14, 2, 0, 0, 1.6)),
            ((0, 2, 0, 12, 2.8), (4, 3, 2, 0, .9), (6, 2, 1, 0, 2.8), (10, 3, 2, 0, .9), (12, 2, 0, 12, 1.6), (14, 3, 2, 0, 1.6))]
    def riff(b, j, g=1., up=0): T = ch(b)[1]; [bits.put(at(b, a), cut(0, k, d, T[n] + o + up), g) for a, k, n, o, d in RIFF[j]]
    # ---- her
    def line(b, t_, e, g=1., wide=.16, harm=0., **st):
        k = tuple(sorted(st.items())); t, x = sing(t_, e, k); girl.put(at(b) - 1 + t, x, g); girl.log.extend((b * 4 + a / 4, m, d / 4 * .9, "girl") for a, m, d in e)
        for s in (-1, 1): t, y = sing(t_, e, tuple(sorted({**st, "cents": 12 * s, "head": 1.08 + .03 * s, "seed": 5 + s}.items()))); girl.put(at(b) - 1 + t + .013 + .005 * s, y, g * wide, .85 * s)
        if harm:                                                        # a second voice on the nearest chord note underneath
            f = tuple((a, max(m2 for q in ch(b)[1] for m2 in (q - 12, q) if m2 <= m - 3), d) for a, m, d in e)
            for s in (-1, 1): t, y = sing(t_, f, (("cents", 7 * s), ("seed", 11 + s))); girl.put(at(b) - 1 + t + .01, y, g * harm, .6 * s)
    def say(b, a, w, side=.4): t, x = sing(w, ADS[w] if w != 'woah' or 65 in ch(b)[1] else ((0, 63, 5.),), HOW.get(w, (("head", 1.),))); ads.put(at(b, a) - 1 + t, x, 1., side)
    for n, k in FORM:
        if "hook" in n:
            for i in range(k): line(AT[n] + i, *HOOK[i % 4], wide=.16 if i < 4 else .28, harm=.3 if n in ("hook 3", "hook 4") and i > 3 or n == "last hook" else 0.)
            for j in range(0, k, 4): [say(AT[n] + j + i, a, w, .4 * (-1) ** (j // 4)) for i, a, w in PLACE["hook"]]
    for n, V in (("verse 1", V1), ("verse 2", V2)): [line(AT[n] + i, *l, .95, .1 if i < 4 else .18) for i, l in enumerate(V)]; [say(AT[n] + i, a, w, .4 * (-1) ** i) for i, a, w in PLACE[n]]
    for i, l in enumerate(BR): line(AT["bridge"] + 2 * i, *l, .85, .3, .3 if i > 1 else 0., breath=1.4, vib=.3, glide=.06, bright=2.)
    for i, a in ((3, 12), (7, 8), (7, 12), (11, 12), (15, 8)): say(AT["drop 2"] + i, a, "spin it", .4 * (-1) ** i)
    [cam.put(at(AT["verse 1"] + 5, a), shutter(R), g, p) for a, g, p in ((11, 1., -.35), (14, .95, .35))]
    z = AT["verse 2"]; cam.put(at(z + 1, 12.3), cork(R), .9, .25); cam.put(at(z + 4, 13.2), bling(ch(z + 4)[1]), .7, -.2); [cam.put(at(z + 5, a), ring(ch(z + 5)[1]), .75, p) for a, p in ((8, .3), (12, -.3))]
    # ---- the beat
    L8, LG, LS = (("sub", 1.), ("long_808", .5), ("mandible", .5)), (("sub", 1.), ("mandible", .8), ("reese", .4)), (("sub", 1.), ("long_808", .5))
    BAR = [((0, 5.6, 0, 0), (6, 3.6, 0, 0), (10, 5.6, 0, 7)), ((0, 2.7, 0, 0), (3, 4, 12, 0), (7, 2.7, 0, 0), (10, 5.6, 0, -7))]; BAR2 = [((0, 2.7, 0, 0), (3, 2.7, 0, 0), (6, 3.6, 12, -12), (10, 2.7, 0, 0), (13, 2.8, 0, 5)), ((0, 3.6, 0, 0), (4, 1.8, 12, 0), (6, 3.6, 0, 0), (11, .9, 0, 0), (12, .9, 0, 0), (13, 2.8, 0, -5))]
    CUT = breaks(seed=83, kit=0, wild=1., hold=.3, bars=4, step=1); saw = lambda b, g=1., d=3.8, inst="saw_chord": walls.chord(inst, b * 4, ch(b)[1], d, .8, g, 0, wide=.6)
    def beat(b, L_, bars=BAR, hats=1, snare=1.):
        for a, d, u, v in bars[b % 2]: K(b, a); low(b, a, d, L_, u, v)
        h(b, 8, "snare", snare); h(b, 8, "clap", .7 * snare); h(b, 5, "rim", .25, -.5)
        [h(b, a, "hat", .2, .5 * np.sin(a * .8)) for a in range(0, 16, 2 if hats == 1 else 1)]; b % 2 and [h(b, a, "hat", .16, .6 * np.sin(3 * a)) for a in np.arange(12, 16, 2 / 3)]
    for b, (n, i) in enumerate(WH):
        last = i == LEN[n] - 1
        if n == "intro": saw(b, .7); arp(keys, b, "glass", range(0, 16, 2), 12, .8); i > 1 and riff(b, 0 if i == 2 else 1, .5); last and rise(b, 0, 16)
        elif "hook" in n:
            big = n in ("hook 4", "last hook"); saw(b); arp(keys, b, "glass", range(0, 16, 2 if not big else 1), 12, .8); beat(b, L8 if n != "last hook" else LG, BAR if n in ("hook 1", "hook 2", "hook 4") else BAR2, 1 if not big else 2)
            n in ("hook 3", "hook 4") and [h(b, a, "open", .16, .2) for a in (2, 6, 14)]
            if n == "last hook":                                        # the breaks join the slow beat
                for a, d, v in CUT(b): drums.put(at(b, a), hp(kit.chop(v["chop"], v["index"], round(d * U, 5), v["pitch"], v["rev"]), 150, 2), v["v"], v.get("pan", 0))
        elif n == "verse 1":                                            # most of the swirl steps back, a bouncy bass under the words
            arp(keys, b, "glass", (0, 6, 12) if i < 4 else (0, 3, 6, 10, 12), 12, .8); i > 3 and saw(b, .45)
            if last: K(b, 0); low(b, 0, 7, LS); [h(b, a, "snare2", .15 + .04 * a) for a in (8, 10, 12, 13, 14, 15)]; rise(b, 6, 10)
            else: beat(b, LS if i < 4 else L8, BAR2, 1, .85)
        elif n == "verse 2":                                            # almost nothing: a kick, a snap, her
            if i < 4: [K(b, a, g=.9) for a in (0, 6)]; low(b, 0, 5, LS); low(b, 6, 7, LS, 0, 5 if b % 2 else 0); h(b, 8, "rim", .7); h(b, 8, "clap", .35); [h(b, a, "shaker", .2, .3) for a in range(0, 16, 2)]; arp(keys, b, "music_box", (0, 6), 12, .7)
            elif last: K(b, 0); low(b, 0, 7, LS); [h(b, a, "snare2", .15 + .04 * a) for a in (8, 10, 12, 13, 14, 15)]; rise(b, 6, 10)
            else: beat(b, L8, BAR, 2, .9); saw(b, .5); arp(keys, b, "glass", (0, 3, 6, 10, 12), 12, .8)
        elif n == "drop 1":
            saw(b, 1.); arp(keys, b, "glass", range(16), 12, .8); riff(b, (0, 1, 0, 2, 1, 0, 1, 2)[i % 8]); beat(b, LG, BAR if i < 8 else BAR2, 2); i > 7 and [h(b, a, "open", .2, .1) for a in (2, 6, 10, 14)]; i > 7 and i % 2 == 1 and riff(b, 0, .4, -12)
        elif n == "bridge": saw(b, .7, 3.9, "wide_pad"); saw(b, .5, 3.9, "choir"); arp(keys, b, "music_box", (0, 3, 6, 9, 12, 15), 12, .9); i > 3 and low(b, 0, 14, (("sub", .6),))
        elif n == "build":                                              # "dizzy" over and over, closer and closer together, climbing
            saw(b, .7); q = (4, 4, 2, 1)[i]; [bits.put(at(b, a), cut(0, 2 if int(a / q) % 2 == 0 else 3, min(q, 1.8) * .95, ch(b)[1][int(a / q) % 3] + (0, 0, 0, 12)[i]), .7 + .1 * i) for a in np.arange(0, 16 if i < 3 else 12, q)]; [h(b, a, "snare2", .12 + .08 * i) for a in np.arange(0, 16 if i < 3 else 12, q)]; i == 2 and rise(b, 0, 28)
        elif n == "drop 2":                                             # twice as fast on top, same weight underneath
            saw(b, 1.); arp(keys, b, "glass", range(16), 12, .8); riff(b, (2, 1, 0, 1, 2, 0, 1, 1)[i % 8]); [low(b, a, d, LG, u, v) for a, d, u, v in (BAR2 if i < 8 else BAR)[b % 2]]; [K(b, a, "kick2") for a in (0, 4, 8, 12)] if i > 7 else [K(b, a) for a in (0, 6, 10)]
            for a, d, v in CUT(b): drums.put(at(b, a), hp(kit.chop(v["chop"], v["index"], round(d * U, 5), v["pitch"], v["rev"]), 140, 2), v["v"] * 1.15, v.get("pan", 0))
            [h(b, a, "snare", .85) for a in (4, 12)]; [h(b, a, "hat", .14, .2) for a in range(0, 16, 2)]; i > 7 and arp(lead, b, "pulse_lead", range(0, 16, 2), 12, .6, .15)
        elif n == "out": i < 3 and (saw(b, (.8, .6, .5)[i]), arp(keys, b, "glass", range(0, 16, 2), 12, .8)); i == 0 and (K(b, 0), low(b, 0, 12, L8)); i < 2 and riff(b, 0, .6 - .2 * i)
    for n in ("hook 1", "hook 2", "drop 1", "hook 3", "drop 2", "hook 4", "last hook"): h(AT[n], 0, "crash", .28, .2)
    # ---- spinning
    bar = 16 * U; walls.a = orbit(wobble(walls.a, 22, .8), bar * 2, .8); keys.a = orbit(wobble(keys.a, 14, 1.1), bar, .9, .5); bits.a = orbit(bits.a, bar, .6, .25); lead.a = orbit(lead.a, bar * .5, .8)
    # ---- "spin it back": the beat is grabbed and run backwards, faster and faster
    back = [AT[n] + i for n, k in FORM if "hook" in n for i in range(1, k, 4)] + [AT["drop 1"] + 7]
    for b in back:
        i, j = round(at(b, 10) * S), round(at(b + 1) * S); n = j - i; q = i - np.cumsum(.8 + 2.6 * np.linspace(0, 1, n) ** 1.5); hits[:] = [w for w in hits if not i / S - .01 < w[0] < j / S - .02]; o = int(q[-1]) - 2
        for p in ps:
            if p.name in ("girl", "ads", "air"): continue
            old = p.a[o:i + 1].copy(); y = np.stack([np.interp(q - o, np.arange(len(old)), old[:, c]) for c in (0, 1)], 1); y[-500:] *= np.linspace(1, 0, 500)[:, None]; p.a[i:j] = (hp(y, 120, 2) if p.name in ("bass", "growl", "kicks") else y) * (.8 if p.name != "bass" else .5)
    # ---- the end: somebody pulls the plug, and it all sinks to a stop
    i, n = round(at(N - 2) * S), round(1.7 * 16 * U * S); q = i + np.cumsum((1 - np.linspace(0, 1, n)) ** 1.3)
    for p in (walls, keys): y = np.stack([np.interp(q, np.arange(len(p.a)), p.a[:, c]) for c in (0, 1)], 1); y[-4000:] *= np.linspace(1, 0, 4000)[:, None]; p.a[i:] = 0; p.a[i:i + n] = y
    bass.a = peq(bass.a, 45, .8, 3.).astype("f4"); growl.a = hp(growl.a, 85, 2).astype("f4"); v = peq(peq(girl.a, 2100, .9, -2.5), 240, .8, 2.); q = hp(v, 5000, 2); girl.a = (v - q + .3 * np.tanh(q / .3)).astype("f4")
    #        level rank send duck low give body
    SET = dict(girl=(6.5, 1, .06, 0, 175), ads=(0., 1, .12, 0, 180), bits=(4., 1, .1, .1, 200), kicks=(2.5, 2, .01, 0, 27, 5.), drums=(1.5, 2, .05, .1, 130, 5.), tops=(-.5, 2, .06, .05, 250, 5.), bass=(5., 2, 0., .55, 24, 4., 6.), growl=(1.5, 2, .03, .4, 85, 7.), keys=(0., 3, .2, .15, 220, 4.), lead=(-2., 3, .15, .15, 220, 6.), walls=(4., 3, .2, .45, 180, 4.), air=(-12., 4, .1, 0, 60), cam=(1., 1, .12, 0, 300))
    q = hp(tops.a, 5000, 2); tops.a = (tops.a - q + .4 * np.tanh(q / .4)).astype("f4"); print("bars", N, "seconds", round(at(N), 1), "clashes", clashes([girl, bass, keys], .45)[:12], flush=True)
    mix({p.name: Track(p.a, *SET[p.name]) for p in ps}, HERE_ / "build/DIZZY", hits, -9., dict(seconds=1.3, size=.8), glue=.09, seconds=at(N), title="DIZZY", tail=1.6, sections=[(n, at(AT[n]), at(AT[n] + k)) for n, k in FORM])


if __name__ == "__main__": make()
