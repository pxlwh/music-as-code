"""ARASHI (storm): the storm comes in, passes over with its eye in the middle, and leaves. 192 BPM melodic speed metal, B minor. python arashi.py"""
from album import *
FORM = [("calm", 8), ("in", 2), ("theme", 8), ("verse", 16), ("pre", 4), ("chorus", 16), ("theme2", 8), ("verse2", 16), ("pre2", 4), ("chorus2", 16), ("eye", 24), ("break", 16), ("solo", 32), ("pre3", 4), ("chorus3", 16), ("chorus4", 16), ("out", 16), ("end", 10)]
AT, N = song("ARASHI", 192, 2, FORM, 900, rigs="main in bite", dirt={"break": .75, "chorus4": .75, "verse": .4})
V, C8, R8 = (45, 41, 48, 40), (45, 40, 41, 48, 50, 45, 41, 40), (45, 41, 48, 43, 45, 41, 50, 40); VR = [V[i // 2 % 4] for i in range(16)]

# ---- the riffs
wide = lambda r: [ch(0, r, 11.7, "pick >"), ch(12, r, 3.7, "pick")]; roll8 = lambda r: [(0, P5(r), 3.8, "pick >"), *[(a, r, .9, "mute", .9) for a in (4, 6, 7)], (8, P5(r), 3.8, "pick >"), *[(a, r, .9, "mute", .9) for a in (12, 14, 15)]]
GAL, CHORUS = [gal(r) for r in R8], [ring(r) for r in C8] + [openc(r) for r in C8]; PRE = [wide(50), wide(41), trem(43), [ch(0, 40, 3.6, "pick >"), ch(4, 40, 2.4, "pick >")]]
HEAVY = [[ch(0, 45, 5.8, "pick >"), ch(6, r, 1.8, "pick"), ch(8, z, 7.8, "pick >")] for r, z in ((45, 46), (48, 43), (45, 46))] + [trem(40)]
RIFFS = {"theme": GAL, "verse": [wide(r) for r in VR[:8]] + [roll8(r) for r in VR[8:14]] + [trem(40), trem(40)], "pre": PRE, "chorus": CHORUS, "theme2": GAL, "verse2": [roll8(r) for r in VR[:8]] + [gal(r) for r in VR[8:14]] + [trem(40), trem(40)], "pre2": PRE, "chorus2": CHORUS, "eye": [[]] * 16 + [wide(r) for r in (50, 50, 41, 41, 43, 43)] + [trem(40), [ch(0, 40, 6.4, "pick >")]],
         "break": HEAVY * 4, "solo": GAL + [openc(r) for r in C8] + [wide(r) for r in R8] + [gal(r) for r in C8], "pre3": PRE, "chorus3": [openc(r) for r in C8 * 2], "chorus4": [openc(r) for r in C8 * 2], "out": GAL * 2, "end": [[ch(0, 45, 40, "pick >")]] + [[]] * 9}
line = lambda roots, style, late: hands.line(roots, style, [q - 24 for q in NAT if q < 82], late); HIT = [[(0, 40, 6.4, "pick >")]]; PB = line([50, 41, 43], "hold", 40) + HIT
BASS = {"in": line([45, 40], "walk", 45), "theme": line(R8, DW, 45), "verse": line(VR[:8], "walk", 45) + line(VR[8:], "drive", 50), "pre": PB, "chorus": line(C8, "hold", 45) + line(C8, WD, 45), "theme2": line(R8, WD, 45), "verse2": line(VR, "drive", 50), "pre2": PB, "chorus2": line(C8, "hold", 45) + line(C8, WD, 45), "eye": [[]] * 16 + line([50, 50, 41, 41, 43, 43, 40], "hold", 40) + HIT,
        "break": [[(0, 45, 7.8, "pick >"), (8, 46 if i % 2 == 0 else 43, 7.8, "pick >")] if i % 4 < 3 else [(0, 40, 11.8, "pick >"), (12, 43, 3.8, "pick")] for i in range(16)], "solo": line(R8, "drive", 45) + line(C8, "walk", 45) + line(R8, "hold", 45) + line(C8, "drive", 50), "pre3": PB, "chorus3": line(C8 * 2, WD, 45), "chorus4": line(C8 * 2, DW, 45), "out": line(R8 * 2, DW, 45), "end": [[(0, 45, 40, "pick >")]] + [[]] * 9}

# ---- the leads. The tune: long, short short, a jump that is pushed up to, and a fall
SHAPE = hands.Hook((0, 6, 8, 10, 14), (2, 1, 2, 6, 4)); HOW = ["pick > ~", "", "", "pick bend:2 > ~", ""]; REG = {45: 69, 41: 65, 48: 72, 43: 67, 50: 74, 40: 64}
SAY = [SHAPE, SHAPE.end(5, 2), SHAPE.up(1), SHAPE.leap(3, 2), SHAPE, SHAPE.end(7, 6), SHAPE.up(1), SHAPE.end(8, 7)]; SAY2 = [SHAPE.leap(3, 1), SHAPE.end(7, 9), SHAPE, SHAPE.up(2), SHAPE.leap(3, 2), SHAPE.end(4, 5), SHAPE.up(1), SHAPE.end(8, 9)]
def say(says, roots, k): return [h.notes(REG[r], scale(r), HOW, k) for h, r in zip(says, roots)]
def near(q, r, k=0): z = scale(r); return z[max(0, min(27, min(range(28), key=lambda i: abs(z[i] - q)) + k))]
def move(bars, roots, k): return [[(a, near(q, r, k), *w) for a, q, *w in b] for b, r in zip(bars, roots)]
def fast(q, d, r): return [(a, near(q, r, d * (a - 2 * (a // 4))), .98, "pick >" if a % 4 == 0 else "", .95) for a in range(16)]      # one stroke for every four notes, the fingers do the rest
FIRST = [[(0, 76, 5.9, "pick bend:2 > ~"), (6, 74, 1.9, ""), (8, 72, 1.9, ""), (10, 69, 5.8, "pick ~")], fast(65, 1, 41), [(0, 79, 7.8, "pick bend:2 > ~"), (8, 76, 1.9, ""), (10, 74, 1.9, ""), (12, 72, 3.8, "pick slide:-2 ~")], fast(83, -1, 43), [(0, 81, 11.8, "pick bend:2 > ~"), (12, 79, 1.9, ""), (14, 76, 1.9, "")], fast(72, 1, 41), fast(74, 1, 50), [(0, 88, 15.6, "pick bend:1 > ~ dive:-12")]]
SLOW = [[(0, 76, 7.8, "pick bend:2 > ~"), (8, 72, 5.8, "~"), (14, 74, 1.8, "")], [(0, 72, 11.8, "pick ~"), (12, 69, 3.8, "")], [(0, 79, 7.8, "pick bend:2 > ~"), (8, 76, 7.8, "~")], [(0, 74, 15, "pick > ~")], [(0, 81, 7.8, "pick bend:2 > ~"), (8, 76, 5.8, "~"), (14, 79, 1.8, "")], [(0, 77, 11.8, "pick ~"), (12, 76, 1.9, ""), (14, 77, 1.9, "")], [(0, 86, 7.8, "pick bend:2 > ~"), (8, 81, 7.8, "~")], [(0, 83, 15, "pick bend:1 > ~")]]
FAST = [fast(q, 1, r) for q, r in zip((69, 71, 72, 72, 74, 76, 77), C8)] + [[(0, 80, 15.6, "pick > ~ dive:-12")]]; WAIL = [(0, 84, 7.8, "pick bend:2 > ~"), (8, 81, 1.9, ""), (10, 79, 1.9, ""), (12, 76, 3.8, "~")]
LEFT = [fast(81, -1, 45), fast(71, 1, 40), [], [], fast(74, 1, 50), fast(84, -1, 45), [], []]; RIGHT = [[], [], move([WAIL], [41], 0)[0], fast(84, -1, 48), [], [], fast(77, 1, 41), fast(80, 1, 40)]
PICKUP = [(8, 71, 1.9, "pick >"), (10, 72, 1.9, ""), (12, 74, 1.9, "pick"), (14, 76, 1.9, "")]; HI = ((69, 72), (71, 68), (69, 72), (76, 72), (77, 74), (76, 72), (72, 69), (71, 68))
def lead(name, hand):
    k = 2 * hand; both = [[(0, near(q, 45, k), 7.8, "pick > ~"), (8, near(z, r, k), 7.8, "slide ~")] for (q, z), r in zip(HI, C8)] + say(SAY, C8, k); up1 = [[]] * 7 + move([PICKUP], [40], k) + [[]] * 8
    return {"theme": say(SAY, R8, k), "verse": up1, "chorus": both, "theme2": say(SAY2, R8, k), "verse2": up1, "chorus2": both, "eye": [[]] * 20 + move([SLOW[5], SLOW[3]], [41, 43], k) + [[]] * 2, "solo": FIRST + (RIGHT if hand else LEFT) + move(SLOW, R8, k) + move(FAST, C8, k), "chorus3": both, "chorus4": say(SAY2, C8, k) + say(SAY, C8, k),
            "out": say(SAY, R8, k) + say(SAY2, R8, k), "end": [[(0, 84 if hand else 81, 36, "pick bend:2 > ~")]] + [[]] * 9}.get(name)

# ---- the drums
def drums(s):
    FILL4 = f"K {H4} | S 4 8:.6 9:.7 | tomh 10 11 | tomm 12 13 | toml 14 15"; GAL4 = f"{GALLOP} | S 4 12"
    for k, n in FORM:
        for i in range(n):
            b = AT[k] + i; last = i == n - 1
            if k == "calm": i in (6, 7) and s.drums(b, ("toml 0:.25 8:.3", "toml 0:.35 4:.4 8:.5 10:.55 12:.65 13:.7 14:.8 15:.9")[i - 6])
            elif k == "in": s.drums(b, ("hat 0 2:.4 4 6:.4 8 10:.4 12 14:.4 | K 0 10 | S 8 | g 5 7 11 15", ROLL)[i])
            elif k in ("theme", "theme2"): s.drums(b, (f"{GAL4} | ride {H8}" if not last else FILL4) + crash(i, 4))
            elif k == "out": s.drums(b, (f"{RUN16} | S 4 12 | open {H4}" if i % 8 != 7 else FILL4) + crash(i, 4))
            elif k == "verse": s.drums(b, (f"hat {H8} | K 0 6:.7 8 14:.6 | S 4 12 | g 7 9 15" if i < 7 else "hat 0 2 4 6 | K 0 6 8 | S 4 8:.4 10:.6 12:.8 14 | toml 13:.7 15" if i == 7 else f"K {H8} | S 4 12 | ride {H8} | g 7 15" if i < 14 else ROLL) + crash(i, 8), 1. if i != 14 else .6)
            elif k == "verse2": s.drums(b, (f"K {H8} | S 2 6 10 14 | ride {H4}" if i < 7 else FILL4 if i == 7 else f"{GAL4} | open {H4}" if i < 14 else ROLL) + crash(i, 8), .95 if i != 14 else .6)
            elif k in ("pre", "pre2", "pre3"): s.drums(b, (BOW, "K 0 | crash 0 | bow 4 6:.5 8 10:.5" + TOM4, ROLL, "K 0 4 | S 0 4 | crash 0 4" + (" | S 8:.5 9:.6 10:.7 11:.8 | tomh 12 13 | toml 14 15" if k == "pre2" else ""))[i])
            elif k[:6] == "chorus": s.drums(b, f"{RUN16} | " + (f"S 4 12 | open {H4}" if i % 8 != 7 else "S 4 8:.6 9:.7 10:.8 | tomh 11 12 | tomm 13 | toml 14 15") + crash(i, 2 if k == "chorus4" else 4), .97)
            elif k == "eye":
                if 8 <= i < 16: s.drums(b, "bow 0:.3 8:.25" + (" | K 0:.35" if i % 2 == 0 else ""))
                elif i >= 16: s.drums(b, ("K 0:.6 | bow 0:.4 4:.3 8:.4 12:.3", "K 0:.6 | bow 0:.4 4:.3 8:.4 12:.3 | toml 12:.4 14:.4", "K 0:.7 | S 8:.6 | bow 0:.5 4:.4 8:.5 12:.4", "K 0:.7 | S 8:.6 | bow 0:.5 4:.4 8:.5 | toml 12:.6 14:.6", "K 0 8 | S 8:.8 | bow 0:.7 4 8 12", "K 0 8 | S 8 | bow 0 4 8 | toml 12 13 14 15", ROLL, "K 0 | S 0 | crash 0")[i - 16])
            elif k == "break": s.drums(b, ("K 0 6 10 | S 8 | china 0 8", "K 0 6 | S 8 | china 0 8 | g 3 11", "K 0 6 10 11 | S 8 | china 0 8", f"K {H8} | S 8 12 14:.8 15 | open 0 4 8")[i % 4] + crash(i, 4), 1.04)
            elif k == "solo": s.drums(b, (FILL4 if i % 8 == 7 and i < 31 else ROLL if last else f"{GAL4} | ride {H8}" if i < 8 else f"{RUN16} | S 4 12 | open {H4}" if i < 16 or i > 23 else f"K 0 6 10 | S 8 | bow {H4} | g 3 13") + crash(i, 4), .95)
            elif k == "end": i == 0 and s.drums(b, "K 0 | S 0 | crash 0")
BM, GG, DD, AA, EM, FS = (59, 62, 66, 71), (59, 62, 67, 71), (57, 62, 66, 69), (57, 61, 64, 69), (59, 64, 67, 71), (58, 61, 66, 70); ROOTS = {BM: 35, GG: 31, DD: 38, AA: 33, EM: 40, FS: 30}
def quiet(s):
    for b0, cs, g in ((AT["calm"], (BM, BM, GG, FS), 1.), (AT["eye"], (BM, GG, DD, AA, EM, BM, GG, FS), 1.), (AT["end"] + 2, (BM, EM, GG, BM), .9)):
        for q, c in enumerate(cs):
            for b in (0, 1): [s.p["syn"].put(sec(b0 + 2 * q + b, a), note("clean", c[(0, 2, 1, 3, 2, 1)[n]], .8, .7, 0, n % 5), g, .45 * (-1) ** n) for n, a in enumerate((0, 3, 6, 8, 11, 14))]
            s.p["syn"].chord("strings", (b0 + 2 * q) * 4, c[:3], 7.8, .5, .6, 0, wide=.8); b0 != AT["calm"] and s.p["low"].put(sec(b0 + 2 * q), note("finger_bass", ROOTS[c], 28 * s.U, .8, 0, q % 5), .5)
def wind(s):
    """Rain and wind round the calm parts, and thunder far away before the band comes in."""
    R = np.random.default_rng(55)
    for a, z, g, fade in ((0, AT["in"] + 1, 1., 1.), (AT["eye"], AT["eye"] + 17, .8, 2.), (AT["end"] + 1, N, 1., 4.)):
        n = int(sec(z - a) * S); t = np.arange(n) / S; slow = np.stack([np.interp(t, np.arange(0, t[-1] + 2, .9), R.uniform(.25, 1, len(np.arange(0, t[-1] + 2, .9)))) for _ in "lr"], 1); w = R.standard_normal((n, 2)); low = lp(hp(w, 180, 1), 700, 2) * 2.2 * slow ** 1.6; rain = hp(lp(w, 7500, 1), 2500, 2) * .22; x = (low + rain) * (ease(t / fade) * ease((t[-1] - t) / fade))[:, None]; s.p["fx"].put(sec(a), (x * .10 * g).astype("f4"))
    for b, a, g in ((3, 6, .6), (7, 0, 1.), (AT["eye"], 0, .8), (AT["end"] + 3, 0, .7)): n = int(4.5 * S); t = np.arange(n) / S; x = lp(R.standard_normal((n, 2)), 110, 2) * (np.exp(-t / 1.1) * ease(t / .05) * (1 + .6 * np.sin(2 * np.pi * (3.1 + R.uniform(-.5, .5)) * t) ** 2))[:, None]; s.p["fx"].put(sec(b, a), (x / abs(x).max() * .5 * g * ease((t[-1] - t) / 1.)[:, None]).astype("f4"))
def more(s): quiet(s); wind(s)

# ---- the words, two bars a line. Several notes in brackets: one vowel over all of them
VERSE = [("ku ro i ku mo", L_((0, 4, 8, 12, 20), (66, 66, 69, 71, 66), 8)), ("nu re ta ma tsu ge", L_(S6, (71, 71, 69, 67, 69, 71), 9)), ("ka ze o kan de", L_((0, 4, 8, 12, 16), (69, 69, 66, 69, (74, 73, 69)), 12)), ("ma do ga sa ke bu", L_(S6, (73, 73, 70, 73, 66, 70), 9)),
         ("shi ro i i na zu ma", L_(S7, (74, 73, 71, 74, 73, 71, 66), 6)), ("ka zo e na ga ra", L_(S6, (67, 69, 71, 74, 71, 67), 9)), ("ma chi ga yu re ru", L_(S6, (78, 76, 74, 76, 74, 69), 9)), ("me o a ke te", L_((0, 4, 8, 14, 20), (73, 73, 76, 76, 78), 9))]
#     red moon, over the waves, the smell of iron, shouting herself hoarse / petals fall, call my name, barefoot, no way back
VERSE2 = [("a ka i tsu ki", L_((0, 4, 8, 12, 20), (71, 71, 73, 74, 71), 8)), ("na mi o ko e te", L_(S6, (74, 71, 67, 71, 74, 71), 9)), ("te tsu no ni o i", L_(S6, (69, 74, 73, 74, 69, 66), 9)), ("ko e o ka ra shi", L_(S6, (70, 73, 70, 73, 78, 76), 9)),
          ("ha na ga chi ru no", L_(S6, (74, 73, 71, 66, 71, 74), 9)), ("na ma e o yon de", L_(S6, (67, 71, 74, 71, (74, 76), 74), 9)), ("ha da shi no ma ma", L_(S6, (78, 76, 74, 69, 74, 78), 9)), ("mo o mo do ra na i", L_(S7, (73, 73, 76, 76, 73, 76, 78), 7))]
#     the hook: one open vowel jumping up the storm
HW, HS = "a ra shi a ra shi", (0, 8, 12, 16, 24, 28); HA, HB = (HW, L_(HS, ((66, 74), 74, 71, (69, 78), 76, 73), 3.8)), (HW, L_(HS, ((67, 76), 76, 74, (71, 78), 79, 78), 3.8))
CH = [HA, ("ka mi ga ho do ke ru", L_(S7, (74, 74, 71, 74, 78, 76, 74), 7)), HB, ("ka sa wa i ra na i", L_(S7, (79, 78, 76, 74, 73, 76, 78), 7)), HA, ("ko e ga hi ka ru", L_(S6, (71, 74, 76, 74, 78, (76, 74)), 10)), HB, ("so ra ga wa re ru", L_(S6, (79, 78, 79, 76, 78, (73, 76, 78)), 11))]
CHORDS = [(66, 71, 74), (66, 69, 73), (67, 71, 74), (66, 69, 74), (67, 71, 76), (66, 71, 74), (67, 71, 74), (66, 70, 73)]
#     the eye: the wind stops, sound goes, rain on lashes, still warm / the middle of the sky, nobody here, hold your breath, once more
EYE = [("ka ze ga to ma ru", L_(S6, (66, 69, 71, 74, 73, 71), 10)), ("o to ga ki e ru", L_(S6, (71, 69, 67, 69, 71, 67), 10)), ("ma tsu ge no a me", L_(S6, (66, 69, 74, 73, 69, 66), 10)), ("ma da a ta ta ka i", L_(S7, (69, 69, 73, 73, 71, 69, 64), 7)),
       ("so ra no man na ka", L_(S6, (67, 71, 76, 74, 71, 67), 10)), ("da re mo i na i", L_(S6, (66, 71, 74, 73, 71, 66), 10)), ("i ki o hi so me", L_(S6, (67, 69, 71, 74, 76, 74), 10)), ("mo o i chi do", L_((0, 4, 8, 12, 16), (73, 73, 76, 76, (73, 76, 78)), 14))]
CALLS = [("a ra shi", ((0, (66, 71, 74), 11.5), (12, 73, 7.5), (20, 71, 12))), ("a ra shi", ((0, (67, 71, 76), 11.5), (12, 74, 7.5), (20, 73, 12)))]
OVER = {1: ("a a", ((0, (79, 78), 15), (16, (81, 78), 14))), 3: ("a a", ((0, (79, 81), 15), (16, (78, 76, 78), 14)))}      # the last chorus: a second her, high above
verse(AT["verse"], VERSE); verse(AT["verse2"], VERSE2)
for k in ("chorus", "chorus2", "chorus3", "chorus4"):
    for i, (w, e) in enumerate(CH):
        chorus(AT[k] + 2 * i, w, e, below(CHORDS, i, e), i > 3 or k in ("chorus3", "chorus4"))
        if k == "chorus4" and i % 2: [add("soft", *OVER[i % 4], AT[k] + 2 * i, "song", .34, .5 * q, .01, cents=8 * q, seed=20 + q) for q in (-1, 1)]
soft(AT["eye"], EYE)
for (w, e), b in zip(CALLS * 2, (AT["calm"] + 2, AT["calm"] + 5, AT["end"] + 4, AT["end"] + 7)): three("soft", w, e, b, "song", .35, (.02, .008), .6)
for k in ("pre", "pre3"): yell("ka kaq te ko i", ((7, 74, 1.8), (9, 74, 1.8), (11, 74, 1.8), (13, 76, 1.9), (15, 78, 9)), AT[k] + 3)
yell("a ra shi", ((0, 72, 7.5), (8, 72, 7.5), (16, 77, 24)), AT["break"])
if __name__ == "__main__":
    record(RIFFS, BASS, lead, drums, more, stops={k: 3 * 16 + 7 for k in ("pre", "pre2", "pre3")}, gtr={"verse": .72, "verse2": .92, "solo": .75, "eye": .7, "break": 1.06}, solo={"solo": 1.35, "eye": .7}, sets=dict(lead=(6.5, 2, .12, 0, 200, 0.), syn=(1., 2, .25, 0, 120, 3.), fx=(-8., 3, .1, 0, 30)))
