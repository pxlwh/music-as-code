"""TXTING. The words. A line lasts two bars; (step, midi, steps) per syllable, sixteen steps to a line, so she sings at half the speed of the drums."""
import json; from pathlib import Path
BPM = 172; U = 15 / BPM; BARS = 168
FORM = [("intro", 0, 16), ("verse 1", 16, 32), ("hook 1", 32, 48), ("break 1", 48, 80), ("verse 2", 80, 96), ("hook 2", 96, 112), ("quiet", 112, 128), ("heavy", 128, 144), ("last hook", 144, 160), ("end", 160, 168)]
SONG = "GGBAGDBA" "GDBAGDBA" "GDBAGDBA" "GDBAGDBAGDEAGDEA" "GDBAGDBA" "GDBAGDBA" "GGBBEEAA" "GDBAGDEA" "GDBAGDBA" "GGGG"      # a letter for two bars
assert len(SONG) * 2 == BARS
#     sounds by hand where the dictionary failed: a y joins say to it, t gets a puff of air, p is shut first, and "it" is cut short or it turns into "sing"
SPELL = {"you were typing": "y uw w er pau t hh ay pau p ih ng", "typing": "pau t hh ay pau p ih ng", "say it say it": "s ey y ih pau t s ey y ih pau t hh", "say it": "s ey y ih t", "i'm still here": "ay m s t ih l hh iy r", "you're still here": "y uh r s t ih l hh iy r",
         "here's my answer": "hh iy r z m ay ae n s er", "are you still there": "aa r y uw s t ih l pau dh eh r", "hey": "hh ey", "still here": "s t ih l hh iy r"}
SAY = ((0, 71, 2.6), (2.6, 69, 1.2), (6, 71, 2.6), (8.6, 66, 1.4)); HERE = lambda z: ((0, 69, 2), (2, 69, 2), (4, z, 7))
V1 = [("you were typing", ((0, 62, 2), (2, 62, 2), (4, 66, 2), (6, 64, 4))), ("then you stopped", ((0, 66, 2), (2, 64, 2), (4, 62, 6))), ("three little dots", ((0, 66, 3.6), (4, 66, 2), (6, 64, 2), (8, 62, 5))), ("three little dots", ((0, 64, 3.6), (4, 64, 2), (6, 62, 2), (8, 61, 5)))]
V2 = [("here's my answer", ((0, 62, 2), (2, 62, 2), (4, 66, 2), (6, 64, 4))), ("i took it back", ((0, 66, 2), (2, 66, 2), (4, 64, 2), (6, 62, 4))), ("now you can see", ((0, 66, 3), (3, 66, 1.6), (5, 64, 1.6), (7, 62, 5))), ("my three little dots", ((-2, 64, 1.8), (0, 64, 3.6), (4, 64, 2), (6, 62, 2), (8, 61, 5)))]
HOOK = [("say it say it", SAY), ("i'm still here", HERE(66)), ("say it say it", SAY), ("i'm still here", HERE(64))]; LAST = [*HOOK[:3], ("you're still here", HERE(64))]
ASK = lambda z: ("are you still there", ((0, 66, 3), (3, 64, 2.6), (6, 62, 3), (9, z, 9)))
#       bar, line, how loud, doubles, second voice
PLAN = [*[(16 + 2 * i, l, .95, .12, 0) for i, l in enumerate(V1)], *[(80 + 2 * i, l, .95 if i else 1.1, .1, 0) for i, l in enumerate(V2)], *[(s + 2 * i, l, .8, w, h) for s, w, h, L in ((32, .1, 0, HOOK), (40, .12, 0, HOOK), (96, .12, .1, HOOK), (104, .14, .13, HOOK), (144, .14, .13, HOOK), (152, .16, .16, LAST)) for i, l in enumerate(L)]]
WHISPER = [(116, ASK(62), .8), (124, ASK(61), .8), (166, ("hey", ((0, 59, 4),)), 1.)]
#       bar, step of the line, words, notes
TY, SI = ((0, 69, 1.6), (1.8, 66, 2)), ((0, 66, 1.6), (1.8, 62, 2))
ADS = [(16, 12, "typing", TY), (18, 11, "oh", ((0, 69, 3),)), (26, 4, "typing", TY), (82, 11, "oh", ((0, 69, 3),)), *[(b, 12, "say it", SI) for b in (32, 36, 40, 44, 96, 100, 104, 108, 144, 148, 152, 156)], *[(b, 12, "still here", ((0, 66, 1.6), (1.8, 62, 3))) for b in (46, 110)]]
KEY = lambda l: f"{l[0]}|{l[1][2][1] if len(l[1]) > 2 else 0}"
F = Path(__file__).resolve().parent / "takes.json"; TAKES = json.loads(F.read_text()) if F.exists() else {}
