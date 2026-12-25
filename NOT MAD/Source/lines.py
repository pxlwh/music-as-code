"""NOT MAD, the words. A line lasts two bars, so she sings at half the speed of the drums; one (step, midi, steps) per syllable, sixteen steps to a line."""
import json; from functools import lru_cache; from pathlib import Path
from girl import phones, raw
BPM = 176; U = 15 / BPM; EV = (0, 2, 4, 6, 8, 10, 12); FV = (0, 2, 4, 6, 8)
#     F sharp minor: F#m D A E, two bars each
TONES = [(61, 66, 69), (62, 66, 69), (61, 64, 69), (64, 68, 71)]; ROOT = [30, 38, 33, 28]
E_ = lambda steps, ms, last=3.: tuple((a, m, (b - a) * .97 if b else last) for a, b, m in zip(steps, [*steps[1:], 0], ms))
MAD = ("i'm not mad i'm not mad", E_((0, 2, 4, 8, 10, 12), (66, 64, 69, 66, 64, 66), 2.4)); HOOK = [MAD, ("why would i be mad", E_((0, 2, 4, 6, 8), (69, 69, 66, 64, 66))), MAD, ("you're the one who's mad", E_((0, 2, 4, 6, 8), (68, 66, 68, 66, 64)))]
VERSE1 = [("i just closed the door real loud", E_((0, 2, 4, 6, 8, 10, 12), (66, 66, 69, 66, 66, 64, 66))), ("then i closed it one more time", E_((0, 2, 4, 6, 8, 10, 12), (66, 66, 69, 66, 69, 66, 66))),
         ("i said fine period", E_((0, 2, 4, 8, 10, 12), (64, 64, 69, 69, 66, 64))), ("that just means that i'm fine", E_((0, 2, 4, 8, 10, 12), (64, 66, 68, 66, 66, 64)))]
VERSE2 = [("this is just my normal face", E_((0, 3, 4, 6, 8, 10, 12), (69, 69, 69, 69, 71, 69, 66))), ("i just washed one plate ten times", E_((0, 3, 4, 6, 8, 10, 12), (69, 69, 69, 66, 69, 66, 66))),
          ("you said calm down so i did", E_(EV, (64, 64, 69, 64, 66, 66, 64))), ("i'm so chill so chill so chill", E_(EV, (64, 64, 68, 64, 68, 64, 71), 2.4))]
BRIDGE = [("okay maybe just a bit", E_(EV, (66, 66, 69, 66, 66, 66, 66))), ("like one percent of it", E_((0, 4, 6, 8, 10, 12), (64, 69, 66, 69, 66, 64))), ("okay two okay three", E_((0, 2, 4, 8, 10, 12), (64, 64, 68, 64, 68, 71))), ("okay fine i am mad", E_((0, 2, 4, 8, 10, 12), (66, 66, 69, 66, 64, 66), 2.4))]
YEAH = ("yeah i'm mad yeah i'm mad", MAD[1]); MADHOOK = [YEAH, ("okay now i'm mad", E_(FV, (69, 69, 66, 64, 66))), YEAH, ("are you happy now", E_(FV, (68, 66, 68, 66, 64)))]
one = lambda m, d=2.: ((0, m, d),); ADS = {"nah": one(66), "yeah": one(66), "fine": one(69), "really": ((0, 69, .9), (1, 66, 1.6))}
SPELL = {"you're the one who's mad": "y uh r dh ah w ah n hh uw z m ae d", "nah": "n aa"}
TAKES = json.loads((Path(__file__).resolve().parent / "takes.json").read_text())
FLAT = dict(glide=.02, scoop=0., vib=0., breath=.6, flat=.4, bright=2.3, alive=.35, head=1.06, talk=0.)      # hard tuned: no slides, no vibrato


@lru_cache(None)
def voice(text, notes, **k):
    """(t, x): the line's step 0 is at second 1 of its own clock, so put x at bar_start - 1 + t."""
    return raw(text, [(1 + a * 2 * U, m, d * 2 * U) for a, m, d in notes], TAKES[text], SPELL.get(text) or " ".join(phones(text)), **{**FLAT, **k})
