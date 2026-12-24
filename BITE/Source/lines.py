"""BITE. The words. (step, midi, steps) per syllable, sixteen steps to a bar; ad-libs are a second, looser voice at the sides."""
import json; from pathlib import Path
BPM = 140; U = 15 / BPM; BARS = 136
FORM = [("intro", 0, 8), ("verse 1", 8, 24), ("build 1", 24, 32), ("drop 1", 32, 48), ("break 1", 48, 64), ("verse 2", 64, 72), ("build 2", 72, 80), ("drop 2", 80, 96), ("break 2 quiet", 96, 104), ("break 2 heavy", 104, 112), ("build 3", 112, 116), ("last drop", 116, 132), ("end", 132, 136)]
AT = {n: a for n, a, _ in FORM}
SONG = "FFDDFFCC" "FFDDEECCFFDDEECC" "CCCCCCCC" "FFDEFFDCFFDEFFDC" "FFDDEECCFFDDEECC" "FFDDEECC" "CCCCCCCC" "FFDEFFDCFFDEFFDC" "FFDDFFCC" "FFDDEECC" "CCCC" "FFDEFFDCFFDEFFDC" "FFFF"; assert len(SONG) == BARS
def L(text, tune, end, sp=None): n = [tuple(map(int, q.split(":"))) for q in tune.split()]; return text, sp, tuple((a, m, z - a) for (a, m), z in zip(n, [a for a, _ in n[1:]] + [end]))
T3, T2 = " ".join(["b ay pau t"] * 3), " ".join(["b ay pau t"] * 2)      # shut, then bite
V1 = [L("come here", "0:65 2:65", 7), L("closer now", "0:65 2:63 4:60", 8), L("you look sweet", "0:61 2:61 4:65", 8), L("i don't know how", "0:65 2:65 4:63 6:61", 10),
      L("show me your hand", "0:67 2:67 4:70 6:67", 10), L("give me your sleeve", "0:67 2:67 4:65 6:63", 10), L("one for you and", "0:64 2:64 4:67 6:64", 9), L("two for me", "0:67 4:70 8:72", 12)]
V2 = [L("did it hurt you", "0:67 2:67 4:70 6:67", 10), L("do you want more", "0:67 2:67 4:65 6:63", 10), L("you came back", "0:64 2:64 4:67", 8), L("what's that for", "0:67 2:70 4:72", 9)]
CLOSE = L("closer closer", "0:72 2:70 4:72 6:70", 9, "k l ow s er k l ow s er"); WIDE = L("open wide", "0:67 2:67 4:70", 9)
COUNT = [L("how many teeth", "0:67 2:67 4:67 8:70", 14), L("one two three four", "0:67 4:67 8:70 12:67", 15), L("five six seven eight", "0:70 4:70 8:72 10:70 12:72", 15)]
HOOK = [L("bite bite bite", "0:65 4:65 8:68", 12, T3), L("bite bite", "0:72 4:68", 8, T2), L("pretty little teeth", "0:65 2:65 4:68 6:68 8:65", 12), L("say good night", "0:67 4:67 6:70", 10),
        L("bite bite bite", "0:65 4:65 8:68", 12, T3), L("do it twice", "0:68 2:68 4:72", 9), L("you said you won't", "0:65 2:68 4:65 6:65", 10), L("bet you will", "0:67 2:67 4:64", 9)]
LAST = [*HOOK[:6], L("you said you won't", "0:65 2:68 4:65 6:65", 10), L("bet you did", "0:67 2:67 4:72", 9)]
#       bar, words, how loud, wide, octave
PLAN = [*[(8 + i, V1[i], .7, .12, 0) for i in range(4)], *[(12 + i, V1[4 + i], .74, .16, 0) for i in range(4)], *[(68 + i, V2[i], .95, .2, 0) for i in range(4)],
        (24, COUNT[0], .8, .15, 0), (26, COUNT[1], .85, .2, 0), (28, COUNT[2], .92, .25, .05), (74, WIDE, .9, .25, 0), (76, WIDE, .95, .28, 0), (112, COUNT[1], .95, .28, .06),
        *[(s_ + i, l, 1.1 if i < 6 else 1.25, w * (1 if i < 6 else .5), h) for s_, w, h, L_, keep in ((32, .24, .03, HOOK, range(8)), (40, .32, .1, HOOK, (0, 4)), (80, .3, .08, HOOK, range(4)), (88, .36, .12, HOOK, (0, 4)), (116, .32, .1, HOOK, (0, 4)), (124, .38, .15, LAST, range(8))) for i, l in enumerate(L_) if i in keep]]
SPLIT = []
#       ad-libs: sounds and default notes
WORD = dict(ow="aw", hey="hh ey", ting="t ih ng", nini="ah n ay n ay", huh="hh ah", hehe="hh iy hh iy", more="m ao r", bye="b ay b ay", yeah="y ae", what="w ah t", mm="m ah m", nope="n ow p", nah="n aa", mine="m ay n", aw="ao", ears="ih r z", rawr="r ao r", blah="b l aa", now="n aw", there="dh eh r", yup="y ah p", mwah="m w aa", closer="k l ow s er", one="w ah n", bite="b ay pau t", again="ah g eh n", hehehe="hh iy hh iy hh iy", me="m iy")
AD = lambda b, s: [(b + int(q.split(":")[0]), float(q.split(":")[1]), q.split(":")[2], tuple(map(int, q.split(":")[3].split("/")))) for q in s.split()]
ADS = [*AD(8, "0:8:closer:68/65 2:10:mm:65 3:12:huh:65 5:12:mine:70 6:11:one:67 7:13:hehe:72/67"), *AD(68, "0:12:ow:70 1:12:more:70 2:10:huh:67 3:11:hehehe:72/72/67"),
       *AD(32, "0:12:ow:72 1:10:hey:70 2:13:ting:73 3:11:nini:70/67 6:11:huh:68 7:10:hehe:72/67"), *AD(40, "0:12:ow:68 4:12:yeah:72"), *AD(80, "0:13:rawr:65 1:9:again:68/72 2:13:ting:73 3:11:nini:70/67"), *AD(88, "0:12:ow:68 4:12:more:72"),
       *AD(116, "0:12:rawr:65 4:12:yeah:72"), *AD(124, "0:12:ow:68 1:10:hey:70 2:13:ting:73 3:11:nini:70/67 6:11:nope:68 7:11:hehe:72/67"),
       *AD(4, "0:0:bite:65 2:0:bite:65 2:8:bite:68"), *AD(31, "0:4:bite:65"), *AD(79, "0:4:bite:65"), *AD(115, "0:4:bite:65"), *AD(97, "0:0:bite:65 2:8:hehe:72/68 4:0:nini:68/65"), *AD(132, "1:0:again:68/72 2:8:nini:68/65 3:4:hehe:72/68")]
F = Path(__file__).resolve().parent / "takes.json"; TAKES = json.loads(F.read_text()) if F.exists() else {}
