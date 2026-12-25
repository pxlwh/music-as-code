"""MUTEKI (nobody can touch me): shoes, poison, a mirror, teeth. 208 BPM speed metal, E minor, up a whole tone at the end. python muteki.py"""
from album import *
FORM = [("in", 2), ("theme", 8), ("verse", 8), ("pre", 4), ("chorus", 16), ("theme4", 4), ("verse2", 8), ("pre2", 4), ("chorus2", 16), ("break", 16), ("solo", 24), ("quiet", 8), ("build", 4), ("chorus3", 16), ("up", 8), ("out", 8), ("end", 2)]
AT, N = song("MUTEKI", 208, 7, FORM, 1200, dirt={"break": .75, "chorus3": .75, "up": .75, "verse": .45}); KEY = 2
V, C8 = (33, 33, 41, 43, 33, 33, 38, 40), (41, 43, 45, 45, 38, 41, 40, 40); SOLO = V + C8 + (41, 43, 45, 45, 38, 41, 40, 40)

# ---- the riffs
chop = lambda r: [ch(0, r, 1.9, "pick >")] + [q for q in gal(r) if q[0] > 2]; op = lambda rs, sh=0: [openc(r + sh, 8) for r in rs]; CHORUS = [ring(r) for r in C8] + op(C8)
BR = [[(0, P5(33), 2.8, "pick >"), *m(3, 4), (6, P5(33), 1.8, "pick >"), *m(9), (10, (45, 46), 5.6, "pick >")], [*m(0, 1), (3, P5(33), 1.8, "pick >"), *m(5, 6), (8, P5(34), 7.6, "pick > slide:2")]]
BR2 = [[(0, P5(33), 5.6, "pick >"), *m(6, 7), (8, P5(36), 3.8, "pick >"), (12, P5(34), 3.8, "pick >")], [(0, P5(33), 3.8, "pick >"), *m(4, 5, 6, 7), (8, 57, 7.4, "pick harm:4 ~ >")]]
def pre(stop): return [[ch(0, 38, 15, "pick >")], [ch(0, 41, 15, "pick >")], trem(43), stop]
STOP = [ch(0, 40, 3.6, "pick >"), ch(4, 40, 2.4, "pick >")]; hits = lambda r, d: [ch(0, r, 3.6, "pick >"), ch(4, r, 3.6, "pick >"), ch(8, r, d, "pick >")]
RIFFS = {"in": [[ch(0, 33, 7.6, "pick >"), ch(8, 40, 7.6, "pick >")], [ch(0, 41, 7.6, "pick >"), ch(8, 40, 3.6, "pick >"), ch(12, 40, 3.6, "pick >")]], "theme": [gal(r) for r in V], "verse": [chop(r) for r in V], "pre": pre(STOP), "chorus": CHORUS, "theme4": [gal(r) for r in V[:4]], "verse2": [saw(r) for r in V], "pre2": pre(hits(40, 7.4)), "chorus2": CHORUS,
         "break": BR * 4 + BR2 * 3 + [BR2[0], [(0, P5(33), 3.6, "pick >")]], "solo": op(SOLO[:8]) + [ring(r) for r in SOLO[8:16]] + [gal(r) for r in SOLO[16:]], "build": pre(STOP), "chorus3": op(C8 + C8[:7]) + [hits(42, 7.4)], "up": op(C8, KEY), "out": [gal(r + KEY) for r in V], "end": [hits(33 + KEY, 23), []]}
pb = lambda k: walk((38, 41, 43), "hold", 40) + same(RIFFS[k][3:]); CB = walk(C8, "hold", 41) + walk(C8, WD, 33)
BASS = {"in": same(RIFFS["in"]), "theme": walk(V, DW, 33), "verse": walk(V[:4], "walk", 33) + walk(V[4:], "drive", 38), "pre": pb("pre"), "chorus": CB, "theme4": walk(V[:4], WD, 33), "verse2": walk(V, "drive", 38), "pre2": pb("pre2"), "chorus2": CB, "break": same(RIFFS["break"]),
        "solo": walk(V, "drive", 41) + walk(C8, "walk", 41) + walk(SOLO[16:], "drive", 36), "build": pb("build"), "chorus3": walk(C8 + C8[:7], WD, 42) + same(RIFFS["chorus3"][15:]), "up": walk(C8, DW, 33, KEY), "out": walk(V, DW, 33, KEY), "end": same(RIFFS["end"])}

# ---- the leads
TUNE = [[69, 72, 76, 81, 79, 76, 72, 74], [76, 72, 69, 72, 76, 77, 76, 72], [77, 81, 84, 81, 77, 76, 77, 81], [79, 83, 86, 83, 79, 77, 76, 74], [76, 81, 84, 88, 86, 84, 81, 84], [83, 81, 79, 81, 83, 84, 86, 84], [81, 77, 74, 77, 81, 84, 81, 77], [80, 83, 88, 86, 84, 83, 80, 76]]
HI = [(84, 81), (83, 86), (88, 84), (81, 84), (86, 81), (84, 89), (88, 80), (83, 88)]; FAST = [TUNE[i] for i in (2, 3, 4, 4, 6, 2, 7, 7)]; O = [[]]
LEFT = [cry(88, 33), flow(76, 1, 33), sweep(41, True), flow(91, -1, 43)] + O * 4 + [pedal(88, (84, 83, 81, 79), 41), sweep(43, True)] + O * 2 + [sweep(38, True), cry(89, 41)] + O * 2
RIGHT = O * 4 + [cry(93, 33), sweep(33, False), flow(74, 1, 38), sweep(40, True)] + O * 2 + [pedal(93, (88, 86, 84, 83), 45), flow(76, 1, 45)] + O * 2 + [sweep(40, False), flow(80, 1, 40)]
def lead(name, hand):
    k = 2 * hand; th = lambda sh=0: tunes(TUNE, V, k, sh); ho = lambda sh=0: longs(HI, C8, k, sh); fast = tunes(FAST, C8, k); both = tunes(TUNE[2:6], SOLO[16:20], k) + [flow(74, 1, 38, k), flow(77, 1, 41, k), long2(88, 86, k, 40, True), bye(92, k)]
    return {"in": [long2(84, 88, k, 33, r2=40), long2(86, 80, k, 41, r2=40)], "theme": th(), "verse": O * 7 + [into((80, 83, 84, 88), k, 40)], "chorus": ho() + fast, "theme4": th()[:4], "verse2": O * 3 + [into((79, 83, 86, 83), k, 43)] + O * 3 + [into((80, 83, 84, 88), k, 40)], "chorus2": ho() + fast,
            "solo": (RIGHT if hand else LEFT) + both, "chorus3": ho() + fast[:7] + O, "up": ho(KEY), "out": th(KEY), "end": [last3(k, 33, 22, "pick bend:2 > ~", KEY), []]}.get(name)

# ---- the drums
def drums(s):
    for k, n in FORM:
        for i in range(n):
            b = AT[k] + i; last = i == n - 1
            if k == "in": s.drums(b, "K 0 8 | S 0 8 | crash 0 8" if i == 0 else "K 0 8 12 | S 0 8 10:.5 12:.65 13:.75 14:.85 15 | crash 0 8")
            elif k in ("theme", "theme4", "out"): s.drums(b, (f"{GALLOP if k != 'out' else RUN16} | S 4 12 | open {H4}" if not last else FILL) + crash(i, 4))
            elif k == "verse": s.drums(b, (f"{GALLOP} | S 4 12 | hat {H8} | g 7 15" if i < 4 else f"{RUN16} | S 4 12 | ride {H8}" if not last else f"{RUN16} | {GROW}") + crash(i, 4), .92)
            elif k == "verse2": s.drums(b, (f"K {H8} | S 2 6 10 14 | ride {H4}" if i < 4 else f"{RUN16} | S 4 12 | china 0 6 12" if not last else FILL) + crash(i, 4), .92)
            elif k in ("pre", "pre2", "build"): s.drums(b, (BOW, "K 0 | crash 0 | bow 4 6:.5 8 10:.5" + TOM4, ROLL, "K 0 4 | S 0 4 | crash 0 4" if k != "pre2" else "K 0 4 8 | S 0 4 8 10:.7 | crash 0 4 | tomh 11 12 | tomm 13 | toml 14 15")[i])
            elif k == "chorus3" and last: s.drums(b, "K 0 4 8 | S 0 4 8 | crash 0 4 8 | tomh 12 | tomm 13 | toml 14 15")
            elif k in ("chorus", "chorus2", "chorus3", "up"): s.drums(b, f"{RUN16} | " + ("S 4 12" if i % 8 != 7 else GROW if i == 7 else "S 4 8:.6 9:.7 10:.8 | tomh 11 12 | tomm 13 | toml 14 15") + (f" | ride {H4}" if i < 8 and k in ("chorus", "chorus2") else f" | open {H4}" if i % 8 != 7 else "") + crash(i, 2), .97)
            elif k == "break": s.drums(b, (("K 0 3 4 6 9 10 | S 8 | g 7 14" if i % 2 == 0 else "K 0 1 3 5 6 8 | S 8 | g 11 13") + f" | china {H4}" + crash(i, 8)) if not last else "K 0 | S 0 6:.5 8:.6 10:.7 12:.8 13:.85 14:.9 15 | crash 0", 1.05)
            elif k == "solo": s.drums(b, (f"{GALLOP} | S 4 12 | open {H4}" if i < 7 else FILL if i in (7, 15) or last else f"{RUN16} | S 4 12 | ride {H8}" if i < 16 else f"K {H8} | S 1 3 5 7 9 11 13 15 | ride {H4}" if i in (20, 21) else f"{RUN16} | S 4 12 | open {H4}") + crash(i, 4), .94)
            elif k == "quiet": i == 0 and s.drums(b, "K 0 | crash 0"); i in (4, 5, 6) and s.drums(b, "bow 0:.4 8:.35"); last and s.drums(b, "toml 8:.35 10:.45 12:.55 13:.65 | tomm 14:.75 15:.85")
            elif k == "end": i == 0 and s.drums(b, "K 0 4 8 | S 0 4 8 | crash 0 4 8")
def quiet(s):
    """One clean guitar, and a bass holding its breath."""
    T = ((60, 64, 67, 72), (62, 66, 69, 74), (64, 67, 71, 76), (64, 67, 71, 76), (60, 64, 67, 72), (62, 66, 69, 74), (59, 63, 66, 71), (59, 63, 66, 71)); q = AT["quiet"]
    for b in range(8):
        for n, a in enumerate(range(0, 16, 2)): s.p["syn"].put(sec(q + b, a), note("clean", T[b][(0, 2, 1, 3, 2, 1, 3, 2)[n]], .8, .7, 0, n % 5), 1., .45 * (-1) ** n)
        s.p["low"].put(sec(q + b), note("finger_bass", (36, 38, 40, 40, 36, 38, 35, 35)[b], 14 * s.U, .8, 0, b % 5), .5)
        b % 2 == 0 and s.p["syn"].chord("strings", (q + b) * 4, T[b][:3], 7.8, .6, .6, 0, wide=.8)

# ---- the words, two bars a line
Z8 = (0, 3, 6, 8, 12, 16, 20, 24)
VERSE = [("maq ka na ku tsu de", L_((0, 6, 8, 12, 16, 20), (71, 71, 69, 67, 69, 71), 9)), ("a ma i do ku da ke", L_(S7, (72, 72, 71, 67, 69, 71, 74))), ("ka ga mi no na ka", L_((0, 6, 8, 12, 16, 20), (71, 74, 76, 74, 71, 74), 9)), ("ki ra ki ra no ki ba", L_(S7, (72, 76, 72, 76, 75, 75, 78)))]
VERSE2 = [("na i te mo da me", L_(S6, (76, 74, 72, 71, 72, 74), 9)), ("kin i ro no ha ne", L_(S6, (72, 74, 76, 74, 71, 74), 10)), ("yo ru o ta be te", L_((0, 6, 8, 12, 16, 20), (71, 74, 76, 74, 76, 71), 9)), ("ho shi mo ka mi ku da ku", L_(Z8, (72, 72, 74, 76, 75, 75, 76, 78)))]
HOOK = ("mu te ki mu te ki", L_((0, 4, 8, 16, 20, 24), (76, 76, 79, 74, 74, 78)))
CH2 = [HOOK, ("da re mo to me ra re na i", L_((0, 3, 6, 8, 11, 14, 16, 20, 24), (79, 78, 76, 74, 74, 74, 76, 74, 76))), ("na mi da yo ri ha ya ku", L_(Z8, (72, 74, 76, 72, 76, 79, 78, 79))), ("mi se te a ge ru", L_(S6, (78, 78, 79, 78, 76, 75), 11))]
CH = [HOOK, ("da re mo i na i so ra", L_(Z8, (79, 78, 76, 74, 76, 71, 74, 76))), ("hi ka ri yo ri ha ya ku", L_(Z8, (72, 74, 76, 72, 76, 79, 78, 79))), ("wa raq te a ge ru", L_(S6, (78, 78, 75, 76, 78, 78), 10))] + CH2
SOFT = [("shi zu ka da ne", L_((0, 4, 8, 14, 20), (67, 69, 72, 71, 67), 11)), ("ko wa i no", L_((0, 6, 12, 18), (71, 72, 71, 67), 12)), ("da i jo bu", L_((0, 4, 8, 16), (67, 69, 72, 74), 14)), ("su gu o wa ru", L_((0, 4, 8, 14, 20), (75, 74, 71, 69, 71), 11))]
CHORDS = ((60, 64, 67), (62, 66, 69), (64, 67, 71), (64, 67, 71), (57, 60, 64), (60, 64, 67), (59, 63, 66), (59, 63, 66))
verse(AT["verse"], VERSE); verse(AT["verse2"], VERSE2)
for k, lines, sh, big in (("chorus", CH, 0, 0), ("chorus2", CH, 0, 0), ("chorus3", CH, 0, 1), ("up", CH2, KEY, 1)):
    for i, (w, e) in enumerate(lines):
        turn = k == "chorus3" and i == 7; e = tuple((a, {16: 77, 20: 80}.get(a, q) if turn else q, d) for a, q, d in e)      # the bar that opens the door to the new key
        low = tuple((a, {77: 73, 80: 77}[q] if turn and a >= 16 else z, d) for (a, q, d), (_, z, _) in zip(e, below(CHORDS, i % 4, e))); high = lambda e: tuple((a, q + sh, d) for a, q, d in e); chorus(AT[k] + 2 * i, w, high(e), high(low), i > 3 or big)
soft(AT["quiet"], SOFT)
yell("i ku zo", ((8, 74, 1.7), (10, 74, 1.7), (12, 78, 9)), AT["pre"] + 3); yell("ko wa se", ((0, 74, 7), (8, 74, 7), (16, 78, 22)), AT["break"] + 8); yell("mu te ki", ((6, 74, 1.7), (8, 74, 3.5), (12, 79, 9)), AT["build"] + 3); yell("mu te ki", ((0, 73 + KEY, 3.6), (4, 73 + KEY, 3.6), (8, 78 + KEY, 20)), AT["end"])
if __name__ == "__main__":
    record(RIFFS, BASS, lead, drums, quiet, stops={"pre": 3 * 16 + 6.6, "build": 3 * 16 + 6.6, "break": 15 * 16 + 4}, gtr={"break": 1.06, "solo": .72, "verse": .92, "verse2": .92}, solo={"solo": 1.45, "up": .5},
           crowd=[("ha i", [(0, 72, 1.7), (1.7, 70, 1.5)], [(AT["break"] + i, a) for i in (12, 13, 14) for a in (0, 4, 8, 12)] + [(AT["solo"] - 1, a) for a in (8, 12)], 5)], sets=dict(lead=(7.5, 2, .12, 0, 200, 0.), syn=(0., 2, .3, 0, 160, 3.)))
