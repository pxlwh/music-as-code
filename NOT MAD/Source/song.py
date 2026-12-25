"""NOT MAD. 176 BPM breakcore in F sharp minor. She sings dead flat at half speed, the breaks run at full speed, and her cut up words are part of the drums."""
import sys; from pathlib import Path; HERE_ = Path(__file__).resolve().parent; sys.path[:0] = [str(HERE_), str(HERE_.parents[1] / "engine")]; sys.dont_write_bytecode = True
import numpy as np, kit, snare; from lines import *
from bank import note; from mix import Track, mix; from pattern import breaks, rng, strokes; from play import Part, bend, clashes
from voices import S, hp, lp, move, noise, peq, tm
snare.use(); sec = lambda b, a=0.: (b * 16 + a) * U
FORM = [("intro", 4), ("hook 1", 8), ("break 1", 8), ("verse 1", 8), ("hook 2", 8), ("break 2", 16), ("verse 2", 8), ("hook 3", 8), ("bridge", 8), ("pause", 2), ("meltdown", 16), ("mad hook", 8), ("mad hook 2", 8), ("out", 8)]
AT, z = {}, 0
for n, k in FORM: AT[n] = z; z += k
BARS = z; WH = [(n, i) for n, k in FORM for i in range(k)]
FM, D, A, E = ((T, r) for T, r in zip(TONES, ROOT)); LOOP = dict(bridge=[D, A, E, FM], meltdown=[D, E, FM, A]); CH = [LOOP.get(n, [FM, D, A, E])[i // 2 % 4] for n, i in WH]


def make():
    P = lambda n: Part(BPM, BARS * 4 + 6, n, loose=0.); R = rng("notmad", "full"); hits = []
    girl, ads, bits, drums, door, kicks, bass, tops, keys, walls, air = ps = [P(q) for q in "girl ads bits drums door kicks bass tops keys walls air".split()]
    def lines(name, L, g=1.):
        for i, (text, ev) in enumerate(L): t, x = voice(text, ev); girl.put(sec(AT[name] + 2 * i) - 1 + t, x, g); girl.log.extend(((AT[name] + 2 * i) * 4 + a / 2, m, d / 2 * .9, "girl") for a, m, d in ev)
    def say(b, a, w, side=.5): t, x = voice(w, ADS[w], head=1.12); ads.put(sec(b, a) - 1 + t, x, 1., side)
    for n in ("hook 1", "hook 2", "hook 3"): lines(n, HOOK); say(AT[n] + 3, 8, "nah"); n != "hook 1" and say(AT[n] + 7, 8, "yeah", -.5)
    lines("verse 1", VERSE1, .9); lines("verse 2", VERSE2, .9); lines("bridge", BRIDGE, .78); lines("mad hook", MADHOOK); lines("mad hook 2", MADHOOK); say(AT["mad hook"] + 3, 8, "yeah"); say(AT["mad hook 2"] + 3, 8, "yeah", -.5)
    t, x = voice(*MAD); n_ = int((1 + 14.4 * U - t) * S); x = x[:n_].copy(); x[-1500:] *= np.linspace(1, 0, 1500); girl.put(sec(BARS - 2) - 1 + t, x, .85)      # the last word: "i'm not mad", alone
    # ---- her, cut up
    def cut(k, long, m, rev=False, L=MAD):
        t, x = voice(*L); i = max(0, int((1 + L[1][k][0] * 2 * U - t) * S) - 900); n = int(long * U * S); y = np.interp(np.arange(n) * 2 ** ((m - L[1][k][1]) / 12), np.arange(len(x) - i), x[i:], right=0.); e = min(n // 3, 300); y[:50] *= np.linspace(0, 1, 50); y[-e:] *= np.linspace(1, 0, e); return y[::-1].copy() if rev else y
    # tunes made of words: (step, word, chord note, length); words 0 i'm, 1 not, 2 mad, 5 the lower mad
    T1 = [((0, 2, 1, 1.8), (3, 2, 2, 1.8), (6, 1, 1, .9), (7, 1, 1, .9), (8, 2, 0, 1.8), (11, 5, 1, 1.8), (14, 0, 2, 1.6)), ((0, 2, 2, 1.8), (2, 1, 1, .9), (4, 2, 1, 1.8), (8, 5, 2, .9), (9, 5, 2, .9), (10, 5, 2, .9), (12, 2, 1, .5), (12.5, 2, 1, .5), (13, 2, 2, .5), (13.5, 2, 2, .5), (14, 2, 2, .5), (14.5, 2, 2, .5), (15, 2, 2, .9))]
    T2 = [((0, 2, 2, 2.8), (4, 2, 1, .9), (6, 2, 0, 1.8), (10, 1, 1, .9), (12, 2, 2, 2.6)), ((0, 5, 1, 1.8), (3, 0, 1, .9), (4, 2, 2, 1.8), (8, 2, 1, 1.8), (11, 1, 0, .9), (12, 2, 1, 2.6))]
    T3 = [((0, 2, 0, .9), (1, 2, 1, .9), (2, 2, 2, .9), (4, 2, 2, 1.8), (8, 2, 0, .9), (9, 2, 1, .9), (10, 2, 2, .9), (12, 5, 2, 1.8), (15, 1, 1, .9)), ((0, 2, 2, 1.8), (3, 2, 2, 1.8), (6, 2, 1, 1.8), (9, 2, 1, 1.8), (12, 2, 0, .5), (12.5, 2, 0, .5), (13, 2, 1, .5), (13.5, 2, 1, .5), (14, 2, 2, .5), (14.5, 2, 2, .5), (15, 2, 2, .9))]
    def riff(b, pat, g=1., up=0): [bits.put(sec(b, a), cut(k, d, CH[b][0][n] + up), g, .4 * (-1) ** j) for j, (a, k, n, d) in enumerate(pat[b % 2])]
    def answer(b, g=.9): [bits.put(sec(b, a), cut(4, d, CH[b][0][n] + o, L=HOOK[1]), g, .5 * (-1) ** j) for j, (a, n, o, d) in enumerate(((8, 1, 0, .9), (9, 1, 0, .9), (10, 2, 0, .9), (11, 2, 0, .9), (12, 0, 12, .5), (12.5, 0, 12, .5), (13, 0, 12, .5), (13.5, 0, 12, .5), (14, 1, 0, 1.8)))]
    # ---- drums, low end, colours
    def K(b, a, name="kick", g=1.): kicks.put(sec(b, a), kit.hit(name, int(a) % 4), g); hits.append((sec(b, a), min(1., g)))
    def h(b, a, name, g, pan=0.): tops.put(sec(b, a), kit.hit(name, int(R.integers(4))), g * R.uniform(.93, 1.06), pan)
    def low(b, a, d, up=0, dive=0, mand=.12, g=1.):
        m = CH[b][1] + up
        for inst, q in (("sub", 1.), ("long_808", .35), ("mandible", mand)): x = note(inst, m, round(d * U, 5), .95, (int(a) // 4 + b) % 3 if inst == "mandible" else 0, int(a) % 5); bass.put(sec(b, a), bend(x, dive, 90) if dive else x, q * g)
        bass.log.append((b * 4 + a / 4, m, d / 4 * .6, "bass"))
    def bell(b, inst, steps, g=1., up=12, d=.35): T = CH[b][0]; [(keys.put(sec(b, a), note(inst, T[(i * 2 + b) % 3] + up, d, .8, 0, i % 5), g, .4 * (-1) ** i), keys.log.append((b * 4 + a / 4, T[(i * 2 + b) % 3] + up, .15, inst))) for i, a in enumerate(steps)]
    pad = lambda b, inst="choir", g=.7: b % 2 == 0 and walls.chord(inst, b * 4, CH[b][0], 7.6, .6, g, 0, wide=.8)
    CUTS = {k: breaks(seed=s, kit=q, wild=w, hold=h_, bars=4, step=1) for k, (s, q, w, h_) in dict(calm=(12, 1, .55, .45), wild=(31, 1, 1., .3), roll=(47, 0, .8, .45), slow=(5, 2, .5, .6), burn=(83, 0, 1., .25)).items()}
    def brk(b, g, k="wild", lo=0, hi=16, talk=True, to=None, kick=True):
        for a, d, v in CUTS[k](b):
            if not lo <= a < hi: continue
            x = hp(kit.chop(v["chop"], v["index"], round(min(d, hi - a) * U, 5), v["pitch"], v["rev"]), 150, 2); (to or drums).put(sec(b, a), x, v["v"] * g, v.get("pan", 0))
            if talk and d <= 2 and (b % 2 and a > 9 if WH[b][0] in ("hook 1", "hook 2", "hook 3", "mad hook", "mad hook 2") else b % 2 or a % 8 > 3): bits.put(sec(b, a), cut((2, 1, 5, 0, 4)[v["index"] % 5], min(d, 1.8), CH[b][0][v["index"] % 3]), .75 * v["v"], .5 * np.sin(a + b))
        last = -9
        for a in sorted({q for q, _, w in strokes(CUTS[k])(b) if w in "Kk"} | {0}):
            if kick and lo <= a < hi and a - last >= 2: K(b, a); last = a
    back = lambda b, g=.5: [h(b, a, "snare", g) for a in (4, 12)]
    LOW1 = (((0, 5.6, 0, 0), (6, 3.6, 0, 0), (10, 5.6, 0, 0)), ((0, 3.6, 0, 0), (4, 3.6, 0, 0), (8, 1.8, 12, 0), (10, 5.6, 0, -5))); LOW2 = (((0, 2.8, 0, 0), (3, 2.8, 0, 0), (6, 9.6, 0, 0)), ((0, 5.6, 0, 0), (6, 1.8, 12, 0), (8, 3.6, 0, 0), (12, 3.6, 0, 7))); LOW3 = (((0, 7.6, 0, 0), (8, 7.6, 0, 12)), ((0, 7.6, 0, 0), (8, 3.6, 0, 0), (12, 3.6, 0, -12)))
    lows = lambda b, L, mand=.12: [low(b, a, d, u, v, mand) for a, d, u, v in L[b % 2]]
    def slam(b, a): K(b, a, "kick", 1.); h(b, a, "snare", 1.2); t = tm(.5); tops.put(sec(b, a), lp(noise(R, len(t), 2), 500, 2) * np.exp(-t / .09)[:, None], 1.6)
    def rise(b, a, d): t = tm(d * U); u = t / t[-1]; air.put(sec(b, a), move(noise(R, len(t), 2), 500 + 6000 * u ** 2, 1.5, 1) * (u ** 2 * np.minimum(1, (1 - u) / .02))[:, None], 1.)
    for b, (n, i) in enumerate(WH):
        end = i % 2 == 1; last = i == dict(FORM)[n] - 1
        if n == "intro": riff(b, T1, .9); i > 1 and pad(b, g=.6); i == 3 and brk(b, .7, "wild", 8, 16, False, kick=False)
        elif n == "hook 1": brk(b, .8 if end else .5, "wild" if end else "calm"); back(b); lows(b, LOW1); pad(b); bell(b, "blip", (2, 7, 13), .6); i == 7 and answer(b, .8)
        elif n == "break 1": brk(b, 1.1, "wild", 0, 12 if last else 16, i > 3); back(b); lows(b, LOW1); i < 4 and riff(b, T1, .9); pad(b); i > 3 and bell(b, "glass", (0, 3, 6, 11), .7)
        elif n == "verse 1":                                            # the door shuts on "loud" and again on "time": the drums are in the next room now
            if i < 2: brk(b, .55, "calm", 0, 8 if i == 1 else 16, False); lows(b, LOW3) if i == 0 else low(b, 0, 7.6)
            elif i < 6: brk(b, 1. if i < 4 else .7, "roll", 0, 16, False, door, False); low(b, 0, 9.5, g=.8); K(b, 0, g=.7); [h(b, a, "hat", .13, .2) for a in range(0, 16, 4)]
            elif i == 6: low(b, 0, 7.); K(b, 0)
            else: answer(b, 1.); [h(b, a, "snare2", .2 + .05 * a) for a in range(8, 16)]; rise(b, 6, 10)
            if i in (1, 3): slam(b, 8)
            i > 1 and i < 6 and bell(b, "music_box", (0, 6, 10), .6, 12); pad(b, g=.5)
        elif n == "hook 2": brk(b, .95 if end else .7, "wild" if end else "roll"); back(b); lows(b, LOW2); pad(b); bell(b, "blip", (2, 7, 10, 13), .6); i == 3 and answer(b, .7)
        elif n == "break 2":
            if i < 8: brk(b, 1.1, "burn", 0, 16, False); back(b); lows(b, LOW2, .3); riff(b, T2, 1.); pad(b); i > 3 and bell(b, "glass", (0, 3, 6, 8, 11, 14), .7)
            elif i < 12: K(b, 0); h(b, 8, "snare", 1.); lows(b, LOW3, .3); riff(b, T2, .9, -12 if i > 9 else 0); [h(b, a, "hat", .2, .2) for a in range(0, 16, 2)]; pad(b, "wide_pad", .8); i == 11 and brk(b, 1., "wild", 8, 16)      # half speed for four bars
            else: brk(b, 1.1, "wild", 0, 8 if last else 16); back(b, .5 if not last else 0); not last and lows(b, LOW1, .3); not last and riff(b, T1, .7, 0); pad(b); last and [bits.put(sec(b, 8 + j), cut(2, 7 if j else .9, 66 if j else 69), 1., 0) for j in (0, 1)]
        elif n == "verse 2":                                            # polite five kick bounce, a burst between the lines; everything goes for "so chill"
            if i < 6: [K(b, a, "kick2", .85) for a in ((0, 6, 12) if not end else (0, 6, 10))]; [h(b, a, "snare", .55) for a in (4, 12)]; [h(b, a, "hat", .18, .2) for a in range(2, 16, 4)]; low(b, 0, 5.6); low(b, 6, 9.4, 0, 0); end and brk(b, .8, "wild", 12, 16, kick=False)
            elif i == 6: low(b, 0, 14, g=.7)
            else: answer(b, .8); rise(b, 6, 10)
            pad(b, g=.5); i < 6 and bell(b, "kalimba", (0, 3, 6, 10, 13), .8, 12); i == 1 and say(b, 11, "really", -.5)
        elif n == "hook 3": brk(b, .95 if end else .7, "burn" if end else "calm"); back(b); lows(b, LOW1, .3); pad(b); bell(b, "glass", (0, 3, 6, 8, 11, 14), .6); i == 3 and answer(b, .7)
        elif n == "bridge": bell(b, "music_box", (0, 3, 6, 8, 11, 14) if i < 6 else (0, 6), .9, 12); pad(b, "choir", .9); i < 6 and low(b, 0, 14, g=.45); 2 <= i < 6 and brk(b, .6, "slow", 0, 16, False, door, False)
        elif n == "pause":
            if i == 0: [bits.put(sec(b, a), cut(2, 1.8, 66, L=MAD), .5 + .1 * j, (-.5, .5)[j % 2]) for j, a in enumerate((0, 6, 10, 13))]
            else: [bits.put(sec(b, a), cut(2, d, 66 + int(j * .8)), .6 + .04 * j, .5 * np.sin(j)) for j, (a, d) in enumerate([(q, .95) for q in range(0, 6)] + [(6 + q / 2, .5) for q in range(0, 12)])]; [h(b, a, "snare2", .15 + .05 * a) for a in np.arange(4, 13, .5)]; rise(b, 0, 13)
        elif n == "meltdown":
            brk(b, 1.15, "burn" if i < 8 else "wild", 0, 16, 4 <= i < 8 or i > 11); [K(b, a, "kick2", .9) for a in ((0, 4, 8, 12) if not last else range(0, 16, 1))]; [h(b, a, "open", .2, .2) for a in (2, 6, 10, 14)]; lows(b, LOW3 if i < 8 else LOW2, .35)
            riff(b, T3, 1.) if i < 4 or 8 <= i < 12 else None; b % 2 == 0 and walls.chord("saw_chord", b * 4, CH[b][0], 7.4, .8, .8, 0, wide=.8); i > 7 and bell(b, "glass", (0, 2, 4, 6, 8, 10, 12, 14), .7)
        elif n in ("mad hook", "mad hook 2"):
            two = n[-1] == "2"; brk(b, 1. if end else .75, ("burn" if two else "wild") if end or two else "roll"); back(b); lows(b, LOW2 if two else LOW1, .3); two and [K(b, a, "kick2", .8) for a in (0, 4, 8, 12)]
            b % 2 == 0 and walls.chord("saw_chord" if two else "choir", b * 4, CH[b][0], 7.4, .8, .7, 0, wide=.8); bell(b, "glass" if two else "blip", (0, 3, 6, 8, 11, 14), .6)
        elif n == "out":
            if i < 4: brk(b, 1.1, "wild", 0, 8 if i == 3 else 16, True); back(b, .5 if i < 3 else 0.); i < 3 and lows(b, LOW1, .3); riff(b, T1, .7) if i < 3 else None; pad(b); i == 3 and slam(b, 8)
            elif i < 6: bell(b, "music_box", (0, 6, 12), .7, 12); i == 4 and pad(b, g=.5)
    for n in ("hook 1", "break 1", "hook 2", "break 2", "hook 3", "meltdown", "mad hook", "mad hook 2", "out"): h(AT[n], 0, "crash", .3, .2)
    door.a = lp(door.a, 420, 3).astype("f4"); bass.a = peq(bass.a, 42, .8, 3.).astype("f4"); v = peq(peq(girl.a, 2100, .9, -2.5), 240, .8, 2.); q = hp(v, 4500, 2); girl.a = (v + .5 * hp(q * abs(q) / (np.sqrt((q ** 2).mean()) * 3 + 1e-9), 9500, 3)).astype("f4")
    #             level rank send duck low give body
    SET = dict(girl=(7.2, 1, .02, 0, 180), ads=(-3., 1, .06, 0, 260), bits=(7., 2, .05, .1, 220, 8.), drums=(9.5, 2, .03, .1, 120, 8.), door=(1., 3, .1, 0, 60), kicks=(2., 2, .01, 0, 27, 5.), bass=(4., 3, 0., .55, 24, 4., None), tops=(-2., 3, .03, .1, 280, 6.), keys=(-2., 3, .15, .15, 250, 8.), walls=(-3.5, 4, .2, .5, 200, 9.), air=(-14., 4, .1, 0, 60))
    for p, k in ((girl, .3), (ads, .2), (tops, .42), (bits, .3)): q = hp(p.a, 5000, 2); p.a = (p.a - q + k * np.tanh(q / k)).astype("f4")
    print("bars", BARS, "clashes", clashes([girl, bass, keys], .3)[:12]); mix({p.name: Track(p.a, *SET[p.name]) for p in ps}, HERE_ / "build/NOT MAD", hits, -8.5, dict(seconds=1., size=.6, bass=.7, air=.8, lo=300, hi=9500), glue=.08, seconds=sec(BARS), title="NOT MAD", tail=1.2, sections=[(n, sec(AT[n]), sec(AT[n] + k)) for n, k in FORM])


if __name__ == "__main__": make()
