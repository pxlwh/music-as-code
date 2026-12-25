"""NISEMONO (fake): plastic, a price tag, strings, a dead battery. A fake girl who sings better than you. 200 BPM speed metal, C minor, with metalcore riffs, one ugly breakdown and a music box. python nisemono.py"""
from album import *
FORM = [("in", 2), ("theme", 8), ("verse", 16), ("pre", 4), ("chorus", 16), ("theme4", 4), ("verse2", 16), ("pre2", 4), ("chorus2", 16), ("break", 18), ("box", 6), ("soft", 8), ("build", 4), ("solo", 16), ("chorus3", 16), ("out", 8), ("end", 2)]
AT, N = song("NISEMONO", 200, 3, FORM, 1800, (36, 43, 48, 53, 57, 62), dirt={"break": .75, "chorus3": .75, "verse": .45})
C8, V, THR = (41, 36, 43, 33, 41, 43, 40, 40), (33, 41, 36, 40), (33, 33, 41, 43, 33, 33, 41, 40)

# ---- the riffs
hits = lambda r, d: [ch(0, r, 3.6, "pick >"), ch(4, r, 3.6, "pick >"), ch(8, r, d, "pick >")]; STOPS = hits(40, 7.4); PRE = [[ch(0, 38, 15, "pick >")], [ch(0, 41, 15, "pick >")], trem(43), STOPS]; op = lambda rs: [openc(r) for r in rs]; RI = [ring(r) for r in C8]
THEME = [ped(57, 60, 59, 57), ped(57, 64, 62, 60), ped(53, 57, 60, 59), ped(55, 59, 62, 59), ped(57, 60, 59, 57), ped(57, 65, 64, 60), ped(53, 57, 60, 62)]; PEDS = [ped(*q) for q in ((57, 60, 59, 57), (53, 57, 60, 59), (55, 60, 64, 60), (56, 59, 62, 64))]
#     the ugly one: half speed, lots of nothing
UGLY = [[(0, P5(33), 2.8, "pick >"), *m(3), (6, P5(33), 1.6, "pick >"), *m(10, 11), (12, P5(34), 3.6, "pick >")], [*m(2, 3), (4, P5(33), 1.8, "pick >"), (8, P5(33), 1.6, "pick >"), (11, P5(33), 1.6, "pick >"), (14, 57, 1.8, "pick harm:4 ~ >")],
        [(0, P5(33), 2.8, "pick >"), *m(3), (6, P5(33), 1.6, "pick >"), *m(10, 11), (12, P5(36), 3.6, "pick >")], [*m(0, 1), (3, P5(33), 1.6, "pick >"), (6, P5(33), 1.6, "pick >"), (8, P5(34), 7.6, "pick > slide:-5")]]
#     then slower still, and her shouting in the holes
SLOW = lambda a, b: [(0, P5(33), 5.6, "pick >"), (6, P5(a), 1.8, "pick >"), (8, P5(b), 7.6, "pick > slide:-3")]; HOLE = [*m(10, 11), (12, (45, 46), 3.6, "pick >")]; VR = tuple(V[i // 2 % 4] for i in range(14))
RIFFS = {"in": [[ch(0, 33, 15, "pick >")], STOPS], "theme": THEME + [STOPS], "verse": [gal(r) if i < 8 else PEDS[i // 2 % 4] for i, r in enumerate(VR)] + [trem(40), trem(40)], "pre": PRE, "chorus": RI + op(C8), "theme4": THEME[:3] + [STOPS], "verse2": [saw(r) if i < 8 else PEDS[i // 2 % 4] for i, r in enumerate(VR)] + [trem(40), STOPS], "pre2": PRE,
         "chorus2": op(C8 * 2), "break": [[], []] + UGLY * 2 + [SLOW(34, 33), HOLE, SLOW(36, 34), HOLE] * 2, "build": PRE[:2] + [trem(40), [ch(0, 40, 3.6, "pick >"), ch(4, 40, 2.4, "pick >")]], "solo": THEME + [trem(40)] + op(C8), "chorus3": RI + op(C8), "out": THEME + [STOPS], "end": [hits(33, 23), []]}
hit = lambda k, *bars: same([RIFFS[k][i] for i in bars]); E2 = walk((40, 40), "drive", C8[0]); PB = walk((38, 41, 43), "hold", 40) + hit("pre", 3); LOWA = walk((33,) * 7, "drive", 33)
BASS = {"in": same(RIFFS["in"]), "theme": LOWA + hit("theme", 7), "verse": walk(VR[:8], WD, 33) + LOWA[:6] + E2, "pre": PB, "chorus": walk(C8, "hold", 41) + walk(C8, WD, 33), "theme4": LOWA[:3] + hit("theme4", 3), "verse2": walk(VR[:8], "drive", 33) + LOWA[:6] + E2[:1] + hit("verse2", 15), "pre2": PB, "chorus2": walk(C8 * 2, WD, 33),
        "break": same(RIFFS["break"]), "build": walk((38, 41, 40), "hold", 40) + hit("build", 3), "solo": LOWA + E2[:1] + walk(C8, "walk", 41), "chorus3": walk(C8, "hold", 41) + walk(C8, DW, 33), "out": LOWA + hit("out", 7), "end": same(RIFFS["end"])}

# ---- the leads
TUNE = [[76, 81, 84, 83, 81, 84, 88, 86], [84, 83, 81, 79, 76, 79, 84, 83], [81, 84, 89, 88, 84, 81, 84, 89], [83, 86, 91, 89, 86, 83, 79, 83]]; RUN = [TUNE[i] for i in (2, 1, 3, 0, 2, 3, 3, 3)]; O = [[]]
HI = ((84, 81), (79, 84), (86, 83), (84, 88), (81, 84), (83, 86), (80, 83), (88, 80)); SING = ((88, 84), (86, 81), (84, 89), (83, 86), (88, 84), (86, 81), (84, 81), (80, 83))
LEFT = [cry(88, 33), pedal(88, (84, 83, 81, 79), 33), [], [], sweep(33, True), flow(76, 1, 33), [], [], sweep(41, True), sweep(36, False), [], []]; RIGHT = [[], [], cry(93, 41), pedal(93, (89, 88, 84, 83), 43), [], [], sweep(41, False), flow(80, 1, 40), [], [], sweep(43, True), sweep(33, False)]
def lead(name, hand):
    k = 2 * hand; ho, ru = longs(HI, C8, k), tunes(RUN, C8, k)
    return {"theme": longs(SING, THR, k), "verse": O * 15 + [into((80, 83, 86, 88), k, 40)], "chorus": ho + ru, "theme4": tunes(TUNE, (33, 33, 41, 40), k), "verse2": O * 7 + [into((79, 83, 86, 83), k, 40)] + O * 8, "chorus2": ru[:4] + ho[4:] + ru, "chorus3": ho + ru, "out": tunes(TUNE * 2, THR, k), "end": [last3(k, 33, 22, "pick bend:2 > ~"), []],
            "solo": (LEFT, RIGHT)[hand] + [flow(72, 1, 41, k), flow(76, 1, 43, k), long2(88, 92, k, 40, True), bye(92 if hand else 88)]}.get(name)

# ---- the drums
def drums(s):
    for k, n in FORM:
        for i in range(n):
            b = AT[k] + i; last = i == n - 1
            if k == "in": s.drums(b, ("K 0 | crash 0 | " + TOMS, THREE)[i])
            elif k in ("theme", "theme4"): s.drums(b, THREE if last else f"K 0 1 4 5 8 9 12 13 | S 4 12 | open {H4}" + crash(i, 4))
            elif k == "out": s.drums(b, THREE if last else f"{RUN16} | S 4 12 | open {H4}" + crash(i, 4))
            elif k == "verse": s.drums(b, (f"{GALLOP} | S 4 12 | {'hat' if i < 7 else 'ride'} {H8}" if i < 8 else f"K 0 1 4 5 8 9 12 13 | S 2 6 10 14 | ride {H8}" if i < 14 else ROLL) + crash(i, 8) + (" | g 7 15" if i < 7 else ""), .9 if i < 14 else .6 if i == 14 else 1.)
            elif k == "verse2": s.drums(b, (f"K {H8} | S 2 6 10 14 | open {H4}" if i < 7 else FILL if i == 7 else f"{RUN16} | S 4 12 | china 0 6 12" if i < 14 else ROLL if i == 14 else THREE) + ("" if last else crash(i, 8)), .6 if i == 14 else .92)
            elif k in ("pre", "pre2", "build"): s.drums(b, (BOW, BOW + TOM4, ROLL, THREE if k != "build" else "K 0 4 | S 0 4 | crash 0 4")[i])
            elif k == "chorus3" and i < 8: s.drums(b, "K 0 3 6 10 11 14 | S 8 | crash 0 8" if i < 7 else f"K 0 4 | {GROW} | crash 0", 1.03)      # half speed first, then all of it
            elif k[:6] == "chorus": s.drums(b, f"{RUN16} | {'S 4 12' if i % 8 != 7 else GROW} | " + (f"ride {H4}" if k == "chorus2" and i < 8 else f"open {H4}") + crash(i, 2), .95)
            elif k == "break":
                z = i - 2
                if i < 2: s.drums(b, ("K 0 | S 0 | crash 0", "S 12:.6 13:.75 14:.9 15 | toml 8:.6 10:.8")[i])
                elif z < 8: s.drums(b, ("K 0 3 6 10 11 12 | S 8", "K 2 3 4 11 14 | S 8", "K 0 3 6 10 11 12 | S 8", "K 0 1 3 6 8 | S 8 12 14 15")[z % 4] + f" | china {H4}" + crash(z, 4), 1.08)
                else: s.drums(b, "K 0 6 8 | china 0 8" + crash(z, 4) if z % 2 == 0 else "S 0 | K 0 10 11 12 | china 0 8" if not last else "S 0 | K 0 | crash 0", 1.1)
            elif k == "soft": i in (4, 5, 6) and s.drums(b, "bow 0:.4 8:.35"); last and s.drums(b, TOMS)
            elif k == "solo": s.drums(b, (f"{GALLOP} | S 4 12 | open {H4}" if i < 7 else FILL if i == 7 else f"{RUN16} | S 4 12 | ride {H8}" if not last else THREE) + ("" if last else crash(i, 4)), .92)
            elif k == "end": i == 0 and s.drums(b, "K 0 4 8 | S 0 4 8 | crash 0 4 8")
def music_box(s):
    """The chorus tune on a music box whose battery is dying: later and later, lower and lower, then nothing."""
    tune = (72, 75, 72, 75, 75, 79, 77, 75, 77, 77, 74, 75, 79, 74, 72, 75, 72, 75); t, end = sec(AT["box"]), sec(AT["soft"]) - .3; gap = 4 * s.U
    for i, q in enumerate(tune):
        z = max(0, i - 9) / 10; drop = 3.2 * z ** 2; x = note("music_box", q, 1.6, .85 - .25 * z, 0, i % 5)
        if t > end: break
        x = x if drop < .01 else np.stack([np.interp(np.arange(0, len(x) - 1, 2 ** (-drop / 12)), np.arange(len(x)), c) for c in x.reshape(len(x), -1).T], 1); s.p["fx"].put(t, (x if x.shape[-1] == 2 else np.repeat(x.reshape(-1, 1), 2, 1)).astype("f4"), 1., .15 * (-1) ** i)
        t += gap * (1 + 1.6 * z ** 1.5)
    i = int((end + .3) * S); n = int(.35 * S); g = s.p["fx"].a; g[i - n:i] *= (np.linspace(1, 0, n)[:, None] ** 1.5).astype("f4"); g[i:] = 0      # its last sour note does not hang over her
def more(s):
    music_box(s); q = AT["soft"]; C = ((60, 63, 68, 72), (62, 65, 70, 74), (60, 63, 67, 72), (59, 62, 67, 71))
    for b in range(8):
        for n, a in enumerate((0, 3, 6, 8, 11, 14)): s.p["syn"].put(sec(q + b, a), note("clean", C[b // 2][(0, 2, 1, 3, 2, 1)[n]], .8, .7, 0, n % 5), 1., .45 * (-1) ** n)
        if b % 2 == 0: s.p["low"].put(sec(q + b), note("finger_bass", (32, 34, 36, 31)[b // 2], 28 * s.U, .8, 0, b % 5), .5); s.p["syn"].chord("strings", (q + b) * 4, C[b // 2][:3], 7.8, .55, .6, 0, wide=.8)

# ---- the words, two bars a line
VERSE = [("pu ra su chiq ku", L_((0, 4, 8, 12, 20), (63, 63, 65, 67, 63), 8)), ("hi ka ru ma tsu ge", L_(S6, (67, 67, 65, 63, 65, 67), 9)), ("ne fu da no ma ma", L_(S6, (63, 63, 65, 67, 68, 67), 9)), ("ya su i ten shi", L_(S5, (67, 68, 70, 67, 72), 9)),
         ("i to o kiq te", L_((0, 4, 8, 12, 20), (67, 67, 65, 63, 67), 8)), ("den chi gi re", L_((0, 6, 12, 16), (68, 67, 65, 70), 10)), ("u so no shin zo o", L_(S6, (67, 68, 70, 72, 70, 68), 9)), ("i i o to de sho", L_(S6, (71, 71, 74, 71, 74, 74), 9))]
#     glass eyes, fresh paint, no shadow, wind the key, once more, a copied heart, which one is real
VERSE2 = [("ga ra su no me", L_((0, 4, 8, 12, 20), (67, 67, 68, 67, 63), 8)), ("nu ri ta te no ho o", L_(S7, (68, 70, 68, 67, 65, 67, 68), 6)), ("yo ru mo ki e na i", L_(S7, (67, 70, 67, 70, 72, 70, 67), 6)), ("ka ge ga na i no", L_(S6, (71, 71, 74, 72, 71, 67), 9)),
          ("ne ji o ma i te", L_(S6, (72, 72, 70, 67, 70, 72), 9)), ("mo o iq ka i", L_((0, 4, 8, 14, 18), (75, 72, 72, 75, 72), 10)), ("ko ko ro ko pi i", L_(S6, (70, 72, 74, 70, 75, 74), 9)), ("da re ga hon mo no", L_(S6, (71, 74, 71, 74, 74, 77), 9))]
SOFT = [("i ki o shi na i", L_(S6, (63, 65, 67, 68, 67, 63), 10)), ("yu me mo mi na i", L_(S6, (65, 67, 68, 70, 68, 65), 10)), ("na no ni do o shi te", L_(S7, (67, 68, 70, 72, 72, 70, 67), 7)), ("na ke ru no ka na", L_(S6, (71, 72, 74, 72, 71, 74), 11))]
HOOK, HOOK2 = ("ni se mo no ni se mo no", L_(Q, (72, 75, 72, 75, 75, 79, 77, 75), 3.8)), ("ni se mo no ni se mo no", L_(Q, (72, 75, 72, 75, 74, 77, 79, 77), 3.8))
CH = [HOOK, ("ki re i de sho", L_(S5, (77, 77, 74, 75, 79), 11)), HOOK2, ("hon mo no yo ri", L_(S5, (74, 74, 77, 74, 79), 11)), HOOK, ("chi mo na i ke do", L_(S6, (77, 74, 77, 74, 75, 72), 11)), HOOK2, ("u ta e ru wa", L_(S5, (74, 77, 79, 77, 79), 11))]
CHORDS = [(60, 63, 68), (63, 67, 70), (62, 65, 70), (60, 63, 67), (60, 63, 68), (62, 65, 70), (59, 62, 67), (59, 62, 67)]
verse(AT["verse"], VERSE); verse(AT["verse2"], VERSE2)
for k in ("chorus", "chorus2", "chorus3"): [chorus(AT[k] + 2 * i, w, e, below(CHORDS, i, e), i > 3 or k == "chorus3") for i, (w, e) in enumerate(CH)]
soft(AT["soft"], SOFT)
yell("ni se mo no", ((0, 72, 3.6), (4, 72, 3.6), (8, 74, 5.6), (14, 77, 18)), AT["break"]); yell("u go ke", ((8, 74, 1.7), (10, 74, 1.7), (12, 78, 9)), AT["build"] + 3); yell("ni se mo no", ((0, 72, 3.6), (4, 72, 3.6), (8, 74, 3.6), (12, 79, 18)), AT["end"])
if __name__ == "__main__":
    record(RIFFS, BASS, lead, drums, more, stops={"build": 3 * 16 + 6.6, "break": 17 * 16 + 15.8}, gtr={"break": 1.06, "solo": .72, "verse": .92, "verse2": .92}, solo={"solo": 1.45}, crowd=[("ni se mo no", [(0, 72, 1.8), (2, 72, 1.8), (4, 72, 1.8), (6, 70, 3)], [(AT["break"] + 10 + i, 0) for i in (1, 3, 5, 7)], 7)], crowd_level=4.,
           sets=dict(lead=(6.5, 2, .12, 0, 200, 0.), syn=(1., 2, .25, 0, 180, 3.), fx=(2., 2, .3, 0, 250)))
