"""TOMARANAI (can't stop): red light, no brakes, sparks, melting shoes. 205 BPM idol metal, A minor, guitars in normal tuning. python tomaranai.py"""
from album import *
FORM = [("in", 4), ("theme", 8), ("verse", 16), ("pre", 4), ("chorus", 16), ("theme4", 4), ("verse2", 16), ("pre2", 4), ("chorus2", 16), ("chant", 12), ("solo", 16), ("quiet", 8), ("faster", 4), ("chorus3", 16), ("out", 8), ("end", 2)]
AT, N = song("TOMARANAI", 205, 0, FORM, 2100, rigs="main in bite", dirt={"chorus3": .75, "verse": .45})
R8, C8, V, THR = (45, 45, 41, 43, 45, 45, 50, 40), (45, 41, 48, 43, 45, 41, 50, 40), (45, 45, 41, 40), (45, 45, 41, 43, 45, 45, 50, 40)

# ---- the riffs
def hop(r): return [ch(0, r, 1.8, "pick >"), (2, r, .9, "mute", .9), (3, r, .9, "mute", .85), ch(4, r, 1.8, "pick >"), (6, r, .9, "mute", .9), (7, r, .9, "mute", .85), ch(8, r, 1.8, "pick >"), (10, r, .9, "mute", .9), ch(11, r + 3 if r == 45 else r, 1.8, "pick >"), (13, r, .9, "mute", .9), ch(14, r, 1.8, "pick >")]
STOP = [ch(0, 40, 3.6, "pick >"), ch(4, 40, 3.6, "pick >"), ch(8, 40, 7.4, "pick >")]; hits = lambda r: [ch(0, r, 3.7, "pick >"), ch(4, r, 3.7, "pick >"), ch(8, r, 7.6, "pick >")]; PRE = [[ch(0, 50, 15, "pick >")], [ch(0, 41, 15, "pick >")], trem(43), STOP]
RUSH = [0, 8, 16, 22, 28, 32, 36, *range(40, 56, 2)]      # everybody hits together, closer and closer
def rush():
    bars = [[] for _ in range(4)]
    for a, z in zip(RUSH, RUSH[1:] + [56]): bars[a // 16].append(ch(a % 16, (45, 41, 43, 40)[a // 16], z - a - .1, "pick >"))
    bars[3] += [q for q in trem(40) if q[0] >= 8]; return bars
THEME = [hop(r) for r in R8[:7]] + [STOP]; VR = tuple(V[i // 2 % 4] for i in range(14)); CHORUS = [ring(r) for r in C8] + [openc(r) for r in C8]
RIFFS = {"in": [[]] * 2 + [hits(45), STOP], "theme": THEME, "verse": [gal(r) if i < 8 else hop(r) for i, r in enumerate(VR)] + [trem(40), trem(40)], "pre": PRE, "chorus": CHORUS, "theme4": THEME[:3] + [STOP], "verse2": [hop(r) if i < 8 else gal(r) for i, r in enumerate(VR)] + [trem(40), STOP], "pre2": PRE, "chorus2": CHORUS,
         "chant": [f(r) for r in (45, 41, 43, 40) for f in (hits, gal)] + [hop(45), hop(41), hop(43), [ch(0, 40, 3.6, "pick >")]], "solo": [gal(r) for r in R8] + [openc(r) for r in C8], "faster": rush(), "chorus3": [openc(r) for r in C8 * 2], "out": THEME, "end": [[ch(0, 45, 3.6, "pick >"), ch(4, 45, 3.6, "pick >"), ch(8, 45, 7.4, "pick >")], []]}
hit = lambda k, *bars: same([RIFFS[k][i] for i in bars]); E2 = walk((40, 40), "drive", C8[0]); PB = walk((50, 41, 43), "hold", 40) + hit("pre", 3)
BASS = {"in": same(RIFFS["in"]), "theme": walk(THR[:7], WD, 40) + hit("theme", 7), "verse": walk(VR[:8], "walk", 45) + walk(VR[8:], "drive", 40) + E2, "pre": PB, "chorus": walk(C8, "hold", 45) + walk(C8, WD, 45), "theme4": walk(THR[:3], WD, 40) + hit("theme4", 3), "verse2": walk(VR[:8], DW, 45) + walk(VR[8:], "drive", 40) + E2[:1] + hit("verse2", 15),
        "pre2": PB, "chorus2": walk(C8, "hold", 45) + walk(C8, DW, 45), "chant": [q for i, r in enumerate((45, 41, 43, 40)) for q in hit("chant", 2 * i) + walk((r,), "drive", (41, 43, 40, 45)[i])] + walk((45, 41, 43), "drive", 40) + hit("chant", 11), "solo": walk(THR, "drive", 45) + walk(C8, "walk", 45), "faster": same(RIFFS["faster"]),
        "chorus3": walk(C8 * 2, DW, 45), "out": walk(THR[:7], DW, 40) + hit("out", 7), "end": same(RIFFS["end"])}

# ---- the leads
TUNE = [[81, 81, 84, 81, 79, 76, 79, 81], [81, 81, 84, 86, 84, 81, 79, 76], [77, 77, 81, 77, 76, 72, 76, 77], [79, 79, 83, 86, 83, 79, 83, 86]]; TUNE = TUNE + TUNE[:3] + [[80, 83, 88, 86, 84, 83, 80, 76]]; O = [[]]
HI = ((81, 84), (81, 77), (79, 84), (83, 79), (84, 88), (81, 84), (86, 81), (80, 83))
RUN = [[76, 81, 84, 83, 81, 84, 88, 84], [77, 81, 84, 81, 77, 81, 84, 89], [79, 84, 88, 86, 84, 79, 84, 88], [83, 86, 91, 86, 83, 79, 83, 86], [76, 81, 84, 83, 81, 84, 88, 84], [77, 81, 84, 81, 77, 81, 84, 89], [86, 89, 86, 81, 77, 81, 86, 89], [88, 86, 84, 83, 80, 83, 88, 86]]
LEFT = [cry(84, 45), flow(72, 1, 45), [], [], sweep(45, True), pedal(88, (84, 83, 81, 79), 45), [], []]; RIGHT = [[], [], cry(89, 41), flow(74, 1, 43), [], [], sweep(50, True), flow(80, 1, 40)]
def lead(name, hand):
    k = 2 * hand; both = longs(HI, C8, k) + tunes(RUN, C8, k); th = tunes(TUNE, THR, k)
    return {"theme": th, "verse": O * 15 + [into((80, 83, 84, 88), k, 40)], "chorus": both, "theme4": th[:3] + [th[7]], "verse2": O * 7 + [into((80, 83, 86, 83), k, 40)] + O * 8, "chorus2": both, "chorus3": both, "out": th, "end": [last3(k, 45, 7.4, "pick >"), []],
            "solo": (LEFT, RIGHT)[hand] + tunes((TUNE[0], TUNE[2], TUNE[1], TUNE[3]), C8, k) + [flow(72, 1, 45, k), flow(77, 1, 41, k), long2(86, 89, k, 50, True), bye(92 if hand else 88)]}.get(name)

# ---- the drums
def drums(s):
    BOUNCE = f"K {H4} | S 2 6 10 14"; GAL = f"{GALLOP} | S 4 12"
    for k, n in FORM:
        for i in range(n):
            b = AT[k] + i; last = i == n - 1
            if k == "in": s.drums(b, ("toml 0 4 8 12", "toml 0 4 8 12 14 | tomh 10 15", "K 0 4 8 | S 0 4 8 | crash 0 4 8", THREE)[i])
            elif k in ("theme", "theme4"): s.drums(b, THREE if last else f"{BOUNCE} | ride {H8}" + crash(i, 4))
            elif k == "out": s.drums(b, THREE if last else f"{RUN16} | S 2 6 10 14 | open {H4}" + crash(i, 4))
            elif k == "verse": s.drums(b, (f"{GAL} | hat {H8}" if i < 7 else FILL if i == 7 else f"{BOUNCE} | ride {H8}" if i < 14 else ROLL) + ("" if last else crash(i, 8)) + (" | g 7 15" if i < 7 else ""), .9 if i < 14 else .6 if i == 14 else 1.)
            elif k == "verse2": s.drums(b, (f"{BOUNCE} | ride {H8}" if i < 7 else FILL if i == 7 else f"{GAL} | ride {H8}" if i < 14 else ROLL if i == 14 else THREE) + ("" if last else crash(i, 8)), .9 if i < 14 else 1.)
            elif k in ("pre", "pre2"): s.drums(b, (BOW, BOW + TOM4, ROLL, THREE)[i])
            elif k[:6] == "chorus": s.drums(b, f"{RUN16} | {'S 4 12' if i % 8 != 7 else GROW} | open {H4}" + crash(i, 2), .95)
            elif k == "chant": s.drums(b, "K 0 | S 0 | crash 0" if last else f"{BOUNCE} | open {H4}" + crash(i, 4) if i > 7 else "K 0 4 8 | S 0 4 8 | crash 0" + TOM4 if i % 2 == 0 else f"{GAL} | ride {H4}")
            elif k == "solo": s.drums(b, (f"{GAL} | open {H4}" if i < 7 else FILL if i == 7 else f"{RUN16} | S 4 12 | ride {H8}" if not last else THREE) + ("" if last else crash(i, 4)), .92)
            elif k == "quiet": i in (4, 5, 6, 7) and s.drums(b, f"K {H4}", .45 + .08 * (i - 4) + .14)      # a heart that does not stop
            elif k == "faster": t = " ".join(str(a - 16 * i) for a in RUSH + list(range(56, 64)) if a // 16 == i); s.drums(b, f"S {t} | K {t}" + (f" | crash {t}" if i < 2 else ""), (.8, .85, .85, .9)[i])
            elif k == "end": i == 0 and s.drums(b, "K 0 4 8 | S 0 4 8 | crash 0 4 8")
def quiet(s):
    q = AT["quiet"]; C = ((60, 65, 69, 72), (62, 67, 71, 74), (60, 64, 69, 72), (59, 64, 68, 71))
    for b in range(8):
        for n, a in enumerate((0, 3, 6, 8, 11, 14)): s.p["syn"].put(sec(q + b, a), note("clean", C[b // 2][(0, 2, 1, 3, 2, 1)[n]], .8, .7, 0, n % 5), 1., .45 * (-1) ** n)
        if b % 2 == 0: s.p["low"].put(sec(q + b), note("finger_bass", (29, 31, 33, 28)[b // 2], 28 * s.U, .8, 0, b % 5), .5); s.p["syn"].chord("strings", (q + b) * 4, C[b // 2][:3], 7.8, .55, .6, 0, wide=.8)

# ---- the words, two bars a line
VERSE = [("a ka shin go o", L_((0, 4, 8, 12, 20), (64, 64, 65, 67, 64), 8)), ("bu re e ki na i", L_(S6, (64, 67, 67, 65, 64, 62), 9)), ("hi ba na ga chi ru", L_(S6, (65, 65, 67, 69, 72, 69), 9)), ("ku tsu ga to ke ru", L_(S6, (68, 68, 71, 68, 64, 68), 9)),
         ("ma ba ta ki shi na i", L_(S7, (69, 69, 67, 64, 67, 69, 72), 6)), ("yu bi ga o do ru", L_(S6, (72, 69, 72, 69, 67, 64), 9)), ("a sa wa i ra na i", L_(S7, (69, 69, 72, 69, 72, 74, 72), 6)), ("ma da ta ri na i", L_(S6, (71, 71, 74, 71, 76, 76), 9))]
#     blue fireworks, a heart that jumps, ring the bells, nowhere to run / hair on fire, kick the sky, laughing, higher
VERSE2 = [("a o i ha na bi", L_(S6, (69, 67, 64, 67, 69, 72), 9)), ("ko ko ro ga ha ne ru", L_(S7, (72, 72, 71, 69, 67, 69, 64), 6)), ("ka ne o na ra se", L_(S6, (69, 72, 69, 77, 76, 72), 9)), ("ni ge ba wa na i", L_(S6, (71, 71, 68, 71, 74, 71), 9)),
          ("ka mi ga mo e ru", L_(S6, (76, 74, 72, 69, 72, 76), 9)), ("so ra o keq te", L_(S5, (72, 74, 76, 72, 69), 10)), ("wa ra i na ga ra", L_(S6, (72, 74, 77, 76, 74, 72), 9)), ("moq to ta ka ku", L_((0, 6, 12, 16, 20), (71, 74, 76, 76, 80), 9))]
SOFT = [("ho shi ga o chi te", L_(S6, (65, 67, 69, 72, 69, 65), 10)), ("mi mi ga naq te", L_((0, 4, 8, 14, 20), (67, 69, 71, 74, 71), 10)), ("te o ha na shi te", L_(S6, (72, 72, 69, 64, 69, 72), 10)), ("ho ra ma da ha shi ru", L_(S7, (71, 72, 74, 72, 71, 74, 76), 8))]
#     five sounds, 3 3 3 3 4
TH = (0, 3, 6, 9, 12, 16, 19, 22, 25, 28); HOOK, HOOK2 = (("to ma ra na i to ma ra na i", L_(TH, (69, 72, 76, 74, 72, *q), 3.6)) for q in ((69, 72, 77, 76, 72), (72, 77, 79, 77, 76)))
CH = [HOOK, ("yo ru ga ha ya i", L_(S6, (76, 76, 74, 72, 74, 79), 10)), HOOK, ("ka ra da ga hi ka ru", L_(S7, (74, 74, 77, 74, 76, 74, 76), 7)), HOOK2, ("o to ni naq te", L_(S5, (76, 79, 76, 74, 79), 10)), HOOK2, ("ko wa re ta ma ma", L_(S6, (77, 76, 74, 77, 76, 76), 11))]
CHORDS = [(60, 64, 69), (60, 65, 69), (60, 64, 67), (59, 62, 67), (60, 64, 69), (60, 65, 69), (62, 65, 69), (59, 64, 68)]
ANSWER = [("to ma ra na i", L_(TH[:5], q, 4)) for q in ((69, 72, 76, 74, 72), (69, 72, 77, 76, 72), (71, 74, 79, 77, 74), (71, 74, 76, 74, 76))]
verse(AT["verse"], VERSE); verse(AT["verse2"], VERSE2)
for k in ("chorus", "chorus2", "chorus3"): [chorus(AT[k] + 2 * i, w, e, below(CHORDS, i, e), i > 3 or k == "chorus3") for i, (w, e) in enumerate(CH)]
for i, ((w, e), c) in enumerate(zip(ANSWER, ((60, 64, 69), (60, 65, 69), (62, 67, 71), (59, 64, 68)))):
    b = AT["chant"] + 2 * i + 1; three("chorus", w, e, b, "song", .4, (.013, .005)); low = tuple((a, under(c, q), d) for a, q, d in e); [add("chorus", w, low, b, "song", .4, .6 * q, .01, cents=7 * q, seed=11 + q) for q in (-1, 1)]
soft(AT["quiet"], SOFT)
yell("to ma ra na i", ((0, 72, 2.8), (3, 72, 2.8), (6, 72, 2.8), (9, 74, 2.8), (12, 77, 15)), AT["chant"] + 11); yell("to ma re", ((0, 72, 3.6), (4, 72, 3.6), (8, 77, 14)), AT["end"])
C = AT["chant"]; BEATS = (0, 4, 8, 12)
HAI = [(b, a) for b in (0, 1) for a in BEATS] + [(AT[k] + b, a) for k in ("theme", "out") for b, a in [(b, a) for b in (1, 3, 5) for a in (8, 12)] + [(6, a) for a in BEATS]] + [(AT["theme4"] + b, a) for b in (1, 2) for a in (8, 12)] + [(C + b, a) for b in (8, 9, 10) for a in BEATS] + [(AT["faster"] + a // 16, a % 16) for a in RUSH[:7]]
if __name__ == "__main__":
    record(RIFFS, BASS, lead, drums, quiet, stops={"chant": 11 * 16 + 3.8, "end": 15.6}, gtr={"solo": .72, "verse": .92, "verse2": .92}, solo={"solo": 1.45}, crowd=[("ha i", [(0, 72, 1.7), (1.7, 70, 1.5)], HAI, 5), ("to ma re", [(0, 72, 3.4), (4, 72, 3.4), (8, 74, 6)], [(C + b, 0) for b in (0, 2, 4, 6)], 6)],
           sets=dict(lead=(6., 2, .12, 0, 200, 0.), syn=(1., 2, .25, 0, 180, 3.)))
