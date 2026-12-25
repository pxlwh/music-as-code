"""URUSAI (so loud / shut up): gum, a cracked phone, nail polish. 196 BPM speed metal, D minor, with a half speed nu metal drop. python urusai.py"""
from album import *
FORM = [("in", 4), ("theme", 8), ("verse", 16), ("pre", 4), ("drop", 8), ("chorus", 16), ("theme4", 4), ("verse2", 16), ("pre2", 4), ("chorus2", 16), ("solo", 20), ("break", 8), ("quiet", 8), ("build", 2), ("chorus3", 16), ("out", 8), ("end", 2)]
AT, N = song("URUSAI", 196, 5, FORM, 1500, (38, 45, 50, 55, 59, 64), dirt={"break": .75, "drop": .75, "chorus3": .75, "verse": .45})
C8, V, THR = (41, 43, 33, 36, 41, 43, 40, 40), (33, 33, 36, 34), (33, 33, 41, 43, 33, 36, 38, 40)

# ---- the riffs
hits = lambda r, d: [ch(0, r, 3.6, "pick >"), ch(4, r, 3.6, "pick >"), ch(8, r, d, "pick >")]; STOPS = hits(40, 7.4); HANG = [[ch(0, 33, 3.6, "pick >")], [], [ch(0, 34, 15, "pick >")], []]; op = lambda rs: [openc(r, 8) for r in rs]
THEME = [stabs(r, (0, 6, 12)) for r in (33, 33, 41, 43)] + [stabs(r, (0, 3, 6, 10)) for r in (33, 36, 38)]
DROP = [[(0, P5(33), 3.2, "pick >"), (6, P5(33), 1.7, "pick >"), *m(10), (12, P5(36), 3.2, "pick >")], [(4, P5(33), 1.7, "pick >"), *m(6, 7), (10, P5(34), 5.4, "pick > slide:-2")], [(0, P5(33), 3.2, "pick >"), (6, P5(33), 1.7, "pick >"), *m(10), (12, P5(39), 3.2, "pick >")], [(0, P5(38), 3.2, "pick"), (4, P5(36), 1.8, "pick"), (8, 57, 7.2, "pick harm:4 ~ >")]]
#     the heavy part, all in threes, with holes for the crowd
HEAVY = [[(0, P5(33), 2.8, "pick >"), (3, P5(33), 2.8, "pick >"), (6, P5(33), 2.8, "pick >"), (9, P5(34), 2.8, "pick >"), (12, P5(36), 3.8, "pick > slide:-3")], [(0, P5(33), 2.8, "pick >"), *m(3, 4), (6, P5(33), 1.8, "pick >"), *m(9, 10), (12, 57, 3.8, "pick harm:4 ~ >")]]
VR = tuple(V[i // 2 % 4] for i in range(14))
RIFFS = {"in": [[]] * 3 + [[(8, P5(33), 7.6, "pick > slide:-7")]], "theme": THEME + [STOPS], "verse": [gal(r) if i < 8 else stabs(r, (0,) if i % 2 == 0 else (0, 8, 12)) for i, r in enumerate(VR)] + [trem(40), trem(40)], "pre": HANG, "drop": DROP * 2, "chorus": op(C8 * 2), "theme4": THEME[:4],
         "verse2": DROP * 2 + [stabs(r, (0, 6, 12)) for r in VR[:6]] + [trem(40), STOPS], "pre2": [[ch(0, 38, 15, "pick >")], [ch(0, 41, 15, "pick >")], trem(43), [ch(0, 40, 3.6, "pick >"), ch(4, 40, 2.4, "pick >")]], "chorus2": [ring(r) for r in C8] + op(C8),
         "solo": [gal(r) for r in THR] + op(C8) + [trem(41), trem(43), trem(40), STOPS], "break": HEAVY * 3 + HANG[2:], "build": [trem(40), STOPS], "chorus3": op(C8 * 2), "out": THEME + [STOPS], "end": [hits(33, 23), []]}
hit = lambda k, *bars: same([RIFFS[k][i] for i in bars]); E2 = walk((40, 40), "drive", C8[0])
BASS = {"in": same(RIFFS["in"]), "theme": walk(THR[:7], DW, 40) + hit("theme", 7), "verse": walk(VR[:8], WD, 33) + walk(VR[8:], "drive", 40) + E2, "pre": same(RIFFS["pre"]), "drop": same(RIFFS["drop"]), "chorus": walk(C8 * 2, WD, 33), "theme4": walk(THR[:4], WD, 33), "verse2": same(RIFFS["verse2"][:8]) + walk(VR[:6], "drive", 40) + E2[:1] + hit("verse2", 15),
        "pre2": walk((38, 41, 43), "hold", 40) + hit("pre2", 3), "chorus2": walk(C8, "hold", 41) + walk(C8, WD, 33), "solo": walk(THR, "drive", 41) + walk(C8, "walk", 41) + walk((41, 43, 40), "drive", 40) + hit("solo", 19), "break": same(RIFFS["break"]), "build": E2[:1] + hit("build", 1), "chorus3": walk(C8 * 2, DW, 33), "out": walk(THR[:7], WD, 40) + hit("out", 7), "end": same(RIFFS["end"])}

# ---- the leads
TUNE = [[81, 80, 81, 84, 83, 81, 80, 76], [77, 76, 77, 81, 80, 77, 76, 72], [79, 77, 79, 83, 81, 79, 77, 74], [76, 80, 83, 80, 76, 80, 83, 88]]; RUN = [TUNE[i] for i in (1, 2, 0, 2, 1, 2, 3, 3)]; O = [[]]
HI = ((77, 84), (79, 86), (81, 88), (84, 79), (77, 84), (79, 86), (80, 83), (88, 80)); LEFT = [cry(84, 33), flow(72, 1, 33), sweep(41, True), flow(91, -1, 43)] + O * 4; RIGHT = O * 4 + [cry(88, 33), sweep(36, False), flow(74, 1, 38), pedal(88, (86, 84, 83, 80), 40)]
def lead(name, hand):
    k = 2 * hand; both = longs(HI, C8, k) + tunes(RUN, C8, k); th = tunes(TUNE * 2, THR, k)
    return {"theme": th, "verse": O * 15 + [into((80, 83, 86, 88), k, 40)], "chorus": both, "theme4": th[:4], "verse2": O * 11 + [into((79, 83, 84, 79), k, 33)] + O * 4, "chorus2": both, "chorus3": both, "out": th, "end": [last3(k, 33, 22, "pick bend:2 > ~"), []],
            "solo": (LEFT, RIGHT)[hand] + tunes((TUNE[1], TUNE[2], TUNE[0], [84, 83, 81, 79, 76, 79, 84, 88]), C8, k) + [flow(q, 1, r, k) for q, r in zip((72, 74, 76, 80), C8[4:])] + [long2(89, 84, k, 41, True), long2(86, 91, k, 43), long2(88, 92, k, 40, True), bye(92 if hand else 88)]}.get(name)

# ---- the drums
def drums(s):
    HALF = ("K 0 6 10 12 | open 0 8 | g 14", "S 0 | K 4 6 10 | open 0 8 | g 14"); HIT3 = "K 0 4 8 | S 0 4 8 | tomh 12 | tomm 13 | toml 14 15 | crash 4 8"
    for k, n in FORM:
        for i in range(n):
            b = AT[k] + i; last = i == n - 1
            if k == "in": s.drums(b, (f"K 0 6 | ride {H4}", f"S 0 8 | K 4 | ride {H4}", f"K 0 6 | ride {H4}", "S 0 8:.5 10:.6 12:.7 13:.8 14:.9 15 | K 8")[i])
            elif k in ("theme", "theme4", "out"): s.drums(b, (f"{RUN16} | S 4 12 | open {H4}" if not last else HIT3 if k != "theme4" else FILL) + crash(i, 4))
            elif k == "verse": s.drums(b, (f"K 0 3 4 7 8 11 12 15 | S 4 12 | {'hat' if i < 7 else 'ride'} {H8}" if i < 8 else f"K {H8} | S 2 6 10 14 | ride {H8}" if i < 14 else ROLL) + crash(i, 8) + (" | g 7 15" if i < 7 else ""), .9 if i < 14 else .6 if i == 14 else 1.)
            elif k == "verse2": s.drums(b, (HALF[i % 2] if i < 7 else FILL if i == 7 else f"{RUN16} | S 4 12 | china 0 6 12" if i < 14 else ROLL if i == 14 else HIT3) + crash(i, 8), .95 if i != 14 else .6)
            elif k == "pre": i == 0 and s.drums(b, "K 0 | S 0 | crash 0"); i == 2 and s.drums(b, "K 0 | crash 0"); last and s.drums(b, "toml 8 10 | tomh 12 13 | S 14 15")
            elif k == "pre2": s.drums(b, (BOW, BOW + TOM4, ROLL, "K 0 4 | S 0 4 | crash 0 4")[i])
            elif k == "drop": s.drums(b, (HALF[i % 2] if not last else f"S 0 4 8:.5 9:.55 10:.6 11:.65 12:.75 13:.8 14:.9 15 | K {H4} | open 0") + crash(i, 4), 1.05)
            elif k in ("chorus", "chorus2", "chorus3"): s.drums(b, f"{RUN16} | {'S 4 12' if i % 8 != 7 else GROW} | " + (f"ride {H4}" if k == "chorus2" and i < 8 else f"open {H4}") + crash(i, 2), .95)
            elif k == "solo": s.drums(b, (f"{GALLOP} | S 4 12 | open {H4}" if i < 8 else f"{RUN16} | S 4 12 | ride {H8}" if i < 16 else f"K {H8} | S 2 6 10 14 | open {H4}" if not last else HIT3) + crash(i, 4), .92)
            elif k == "break": i < 6 and s.drums(b, (f"K 0 3 6 9 12 | S 8 | china {H4}" if i % 2 == 0 else "K 0 6 | S 8 | china 0 8") + crash(i, 2), 1.05); i == 6 and s.drums(b, "K 0 | crash 0 | S 0")
            elif k == "quiet": i == 0 and s.drums(b, "ride 0"); i in (4, 5, 6) and s.drums(b, "bow 0:.4 8:.35"); last and s.drums(b, TOMS)
            elif k == "build": s.drums(b, (ROLL, HIT3)[i])
            elif k == "end": i == 0 and s.drums(b, "K 0 4 8 | S 0 4 8 | crash 0 4 8")
def scratch(s, b, moves, g=1.):
    """A hand on a record: a horn stab pushed back and forth under the needle. moves: (step, steps, from, to) in tenths of a second of the record."""
    src = sum(note("brass", q + 60, .9, .9, 0, 0)[:int(.9 * S)] for q in (0, 3, 7)); src = src if src.ndim == 1 else src.mean(1); src = src[int(.12 * S):]; src = src / abs(src).max(); src = src + .35 * hp(np.random.default_rng(3).standard_normal(len(src)), 2500, 2) * .4
    for a, d, u, v in moves:
        n = int(d * s.U * S); t = np.linspace(0, 1, n); pos = (u + (v - u) * (.5 - .5 * np.cos(np.pi * t))) * .1 * S; sp = abs(np.gradient(pos)); y = np.interp(pos, np.arange(len(src)), src) * np.minimum(1, sp * 1.2); y = hp(np.tanh(2.5 * y), 350, 2); f = min(n // 4, 240); y[:f] *= np.linspace(0, 1, f); y[-f:] *= np.linspace(1, 0, f); s.p["fx"].put(sec(b, a), y.astype("f4"), g, .25)
def more(s):
    """The creepy little clean guitar, half speed, then strings under the quiet part, and the record player."""
    q = AT["quiet"]
    for b, g in [(0, 1.), (2, 1.), (AT["drop"] + 4, .7), (AT["drop"] + 6, .7)] + [(q + i, .85) for i in (0, 2, 4, 6)]:
        for n, (a, r) in enumerate(((0, 57), (4, 64), (6, 65), (12, 64), (16, 57), (20, 63), (22, 64), (28, 60))): s.p["syn"].put(sec(b, a), note("clean", r + 5, .7, .8, 0, n % 5), g, .35 * (-1) ** n)
    for i in range(4): s.p["low"].put(sec(q + 2 * i), note("finger_bass", (38, 38, 34, 33)[i], 28 * s.U, .8, 0, i), .5); s.p["syn"].chord("strings", (q + 2 * i) * 4, ((62, 65, 69), (62, 65, 69), (62, 65, 70), (61, 64, 69))[i], 7.8, .55, .6, 0, wide=.8)
    for b, a, g in ((1, 8, .9), (3, 0, .9), (AT["drop"] + 1, 8, .9), (AT["drop"] + 5, 8, .9), (AT["verse2"] + 3, 8, .7), (AT["verse2"] + 7, 4, .8), (AT["break"] + 5, 8, .9), (q + 7, 0, .5)): scratch(s, b, [(a + z, *w) for z, *w in ((0, 2, 0, 3), (2, 2, 3, 0), (4, 1, 0, 2), (5, 1, 2, 0), (6, 2, 0, 4))], g)

# ---- the words, two bars a line, one word a beat
VERSE = [("ga mu o kan de", L_((0, 4, 8, 12, 20), (65, 65, 67, 69, 65), 8)), ("shi ta o da shi te", L_(S6, (65, 65, 67, 69, 67, 70), 9)), ("ku ro i ma ni kyu a", L_(S7, (69, 69, 67, 65, 67, 69, 65), 6)), ("wa re ta ga men", L_(S5, (65, 67, 69, 72, 69), 9)),
         ("den wa kiq te", L_((0, 4, 8, 16), (69, 69, 70, 67), 8)), ("mi mi o fu sa i de", L_(S7, (65, 67, 69, 70, 69, 67, 69), 6)), ("ya su i pi a su", L_(S6, (70, 70, 69, 72, 70, 69), 9)), ("zen bu no i zu", L_((0, 8, 12, 16, 20), (72, 73, 73, 76, 76), 11))]
VERSE2 = [("ka mi o kiq te", L_((0, 4, 8, 12, 20), (65, 65, 67, 69, 65), 8)), ("a ka i me shi te", L_(S6, (65, 65, 67, 69, 67, 70), 9)), ("fu ru i ra ji o", L_(S6, (69, 69, 67, 65, 67, 69), 9)), ("ki re ta i ya hon", L_(S6, (65, 67, 69, 72, 69, 67), 9)),
          ("do a keq te", L_((0, 4, 8, 16), (69, 69, 72, 67), 8)), ("i ki o to me te", L_(S6, (65, 67, 69, 70, 69, 67), 9)), ("u so mo no i zu", L_(S6, (70, 70, 69, 72, 70, 69), 9)), ("zen bu ke shi te", L_((0, 4, 8, 12, 16), (72, 73, 73, 76, 76), 5))]
SOFT = [("ne e ki ko e ru", L_(S6, (69, 70, 69, 65, 67, 69), 10)), ("i ki no o to", L_((0, 4, 8, 12, 20), (65, 67, 69, 67, 62), 10)), ("ma da naq te ru", L_((0, 4, 8, 14, 20), (69, 70, 72, 74, 72), 10)), ("mi mi no o ku de", L_(S6, (74, 72, 70, 69, 67, 69), 11))]
HOOK = ("u ru sa i u ru sa i", L_(Q, (70, 74, 77, 74, 72, 76, 79, 76), 3.8))
CH = [HOOK, ("a ta ma no na ka", L_(S6, (74, 76, 77, 74, 72, 77), 11)), HOOK, ("moq to na ra se", L_(S5, (73, 73, 76, 79, 76), 11)), HOOK, ("shin zo o ma de", L_(S5, (77, 76, 74, 72, 77), 11)), HOOK, ("ko wa re ru ma de", L_(S6, (76, 76, 77, 76, 73, 76), 11))]
CHORDS = [(65, 70, 74), (67, 72, 76), (65, 69, 74), (65, 69, 72), (65, 70, 74), (67, 72, 76), (64, 69, 73), (64, 69, 73)]
verse(AT["verse"], VERSE); verse(AT["verse2"], VERSE2)
for k in ("chorus", "chorus2", "chorus3"): [chorus(AT[k] + 2 * i, w, e, below(CHORDS, i, e), i > 3 or k == "chorus3") for i, (w, e) in enumerate(CH)]
soft(AT["quiet"], SOFT)
yell("da ma re", ((0, 73, 5.5), (6, 73, 5.5), (12, 77, 16)), AT["pre"] + 2); yell("sa ke be", ((6, 74, 1.7), (8, 74, 3.5), (12, 78, 9)), AT["pre2"] + 3); yell("u ru sa i", ((0, 73, 3.6), (4, 73, 3.6), (8, 74, 3.6), (12, 78, 17)), AT["break"] + 6)

# ---- the two English lines: sung hard, a little of her own voice through a guitar amp, a little shouting at the sides
#     words: (notes, second it starts, loudness, which of the private singer's recordings)
ENGLISH = {"i can't hear you over all this noise": (L_((0, 3, 7, 10, 13, 16, 19, 22, 25), (69, 74, 74, 72, 74, 72, 70, 72, 74), 6), sec(AT["pre"]), 1., 2), "say it louder": (L_((0, 3, 6, 10), (74, 72, 77, 74), 9), sec(AT["drop"] + 3, 8), 1.35, False)}
HARD = dict(head=1.03, glide=.04, scoop=1.5, vib=.15, breath=.8, bright=2.7, flat=.6, alive=.5, talk=0., growl=.2); LAYERS = (("her", 0, 1.), ("her", -1, .2), ("her", 1, .2), ("amp", 0, .2), ("shout", -1, .14), ("shout", 1, .14))
def hush(q, x): e = np.sqrt(lp(x.astype("f8") ** 2, 25, 1).clip(0)); return q * np.clip(e / e.max() / .18, 0, 1) ** 1.5      # no hiss between the words
def layer(j):
    w, how, s = j; e, _, _, bank = ENGLISH[w]; take = TAKES["URUSAI"][f"english|{w}"]; ss = scream.ss; AM = girl.AM; girl.OWN["en"] = dict(sung=bank, flow=True, crisp=0., clear=.9, mouth=girl.MOUTH); line = ("en", w, e, "sing")
    if how == "her": return girl.raw(line, take, **HARD, seed=5 + s, cents=10 * s)
    if how == "amp":
        t, x = girl.raw(line, take, **(HARD | dict(growl=0., breath=.3, bright=2.2, scoop=.4)), seed=5); c = girl.press(x.astype("f8"), .2); q = AM.amp((c / np.percentile(abs(c), 99.5) * .06).astype("f4"), "5152ts").astype("f8"); q = ss.oaconvolve(q, AM.speaker("even"))[:len(x)]; q = np.r_[q, np.zeros(len(x) - len(q))]; return t, hush(lp(peq(q, 2800, .7, -7.), 3600, 2), x).astype("f4")
    t, x = girl.rage(("en", w, tuple((a, q - 5, d) for a, q, d in e), "sing"), take, 7 * abs(s) + s, 1 + .04 * s); return t, hush(lp(peq(peq(x.astype("f8"), 2600, .7, -9.), 4200, .8, -8.), 4200, 2), x).astype("f4")
def english(pool):
    talk = Part(196, N * 4 + 8, "talk", loose=0.); J = [(w, how, s) for w in ENGLISH for how, s, _ in LAYERS]
    for (w, how, s), (t, x) in zip(J, pool.map(layer, J, 1)): _, at, loudness, _ = ENGLISH[w]; g = next(q for a, b, q in LAYERS if (a, b) == (how, s)); talk.put(max(0, at - 1.4 + t + (.012 + .005 * s if s else 0)), level(x), g * loudness, .8 * s)
    was = loud(talk.a, 3); talk.a[int(sec(AT["drop"]) * S):] *= .8; return dict(talk=Track(talk.a, 7. + loud(talk.a, 3) - was, 0, .06, 0, 170, 0.))      # the second line 20% down, the first one stays where it was
if __name__ == "__main__":
    record(RIFFS, BASS, lead, drums, more, stops={"pre2": 3 * 16 + 6.6, "break": 7 * 16 + 14}, gtr={"break": 1.06, "drop": 1.06, "solo": .72, "verse": .92, "verse2": .92}, solo={"solo": 1.45}, crowd=[("u ru sa i", [(0, 72, 1.8), (2, 72, 1.8), (4, 72, 1.8), (6, 70, 3)], [(AT["break"] + 1, 0), (AT["break"] + 3, 0), (AT["break"] + 5, 0), (AT["solo"] - 1, 8)], 6)], crowd_level=4.,
           sets=dict(lead=(7., 2, .12, 0, 200, 0.), syn=(1., 2, .25, 0, 180, 3.), fx=(1., 1, .1, 0, 250)), extra=english)
