"""AFK, the words. One line to a bar over Em C G D; one (sixteenth, midi, sixteenths) per syllable."""
import json; from functools import lru_cache; from pathlib import Path
import numpy as np; from girl import phones, raw; from voices import S
STEP = 15 / 140                                                        # seconds in a sixteenth; sixteen make a bar
TONES = [(64, 67, 71), (60, 64, 67), (62, 67, 71), (62, 66, 69)]; ROOT = [28, 36, 31, 26]
E_ = lambda steps, ms, last=2.6: tuple((a, m, (b - a) * .97 if b else last) for a, b, m in zip(steps, [*steps[1:], 0], ms))
AFK = "a f k a f k"; HOOK = [(AFK, E_((0, 3, 6, 8, 11, 14), (67, 67, 64, 67, 67, 69), 1.8)), ("i'm outside might be late", E_((0, 2, 4, 8, 10, 12), (67, 67, 64, 64, 62, 64))),
        (AFK, E_((0, 3, 6, 8, 11, 14), (67, 67, 62, 67, 69, 71), 1.8)), ("leave a message you can wait", E_((0, 2, 4, 6, 8, 10, 12), (69, 69, 71, 69, 69, 66, 62)))]
A = (0, 2, 4, 8, 10, 12); I4, I6 = (2, 4, 6, 8), (2, 4, 6, 8, 10, 12); B = (0, 2, 4, 8, 11, 12)      # verse 1: three and three. verse 2: starts late, steady, short. bridge: a skip in the second half
#     one line per bar over Em C G D; one midi note per syllable
VERSE1 = [("grass so green it looks fake", E_((0, 2, 4, 7, 9, 12), (64, 64, 67, 64, 62, 64), 1.8)), ("too much sun need some shade", E_(A, (64, 64, 67, 67, 64, 64))),
          ("bird said hi what's your name", E_(A, (67, 67, 71, 67, 67, 62))), ("i forgot so i say", E_(A, (66, 66, 69, 69, 71, 69))),
          ("met a duck by the lake", E_(A, (67, 67, 71, 67, 67, 64), 1.8)), ("he just quacked walked away", E_(A, (67, 64, 64, 67, 64, 64))),
          ("one new text not today", E_(A, (67, 67, 62, 67, 69, 67))), ("this one cloud looks like cake", E_(A, (69, 69, 66, 66, 64, 66), 1.8))]
VERSE2 = [("you said hello", E_(I4, (62, 64, 64, 67))), ("then where'd you go", E_(I4, (62, 64, 64, 64))),
          ("just dot dot dot oh no", E_(I6, (64, 62, 64, 67, 66, 62))), ("i saw it though", E_(I4, (64, 66, 64, 62))),
          ("i'm walking slow", E_(I4, (62, 64, 64, 67))), ("two scoops one cone", E_(I4, (64, 67, 66, 64))),
          ("and now it's on my nose", E_(I6, (64, 62, 64, 67, 69, 67))), ("my hands are cold", E_(I4, (67, 66, 64, 62)))]
BRIDGE = [("okay fine i miss you", E_((0, 2, 4, 6, 8, 11), (71, 69, 67, 66, 67, 71))), ("i wrote back just for you", E_(B, (67, 66, 64, 67, 66, 64))),
          ("one percent please go through", E_(A, (67, 69, 71, 71, 69, 71))), ("and it's gone boo hoo", E_((0, 2, 4, 8, 12), (69, 69, 66, 66, 62)))]
one = lambda m, d=2.4: ((0, m, d),)
ADLIBS = [("bye", one(71)), ("hey", one(69)), ("hi", one(69)), ("quack", one(66)), ("yum", one(66)), ("hello", ((0, 64, 1.4), (2, 67, 2.2))), ("seen", one(66)), ("oops", one(67)), ("boop", one(66)), ("okay bye", ((0, 66, 1.8), (2, 69, 1.8), (4, 66, 2.4)))]
#     where adlibs go: section -> (bar in the section, sixteenth, which adlib)
PLACE = dict(HOOK=[(1, 14.2, "bye"), (3, 14.2, "hey")], VERSE1=[(2, 14.2, "hi"), (5, 14.2, "quack"), (7, 14.2, "yum")], VERSE2=[(0, 13, "hello"), (3, 13, "seen"), (5, 14, "yum"), (7, 13, "oops")], BRIDGE=[(3, 14.2, "boop")], LAST=[(1, 14.2, "bye"), (3, 14.2, "okay bye")])
#     sounds by hand. pau is a moment of silence: spelled out letters need one before each, or they turn into a word
SPELL = {AFK: "ey pau eh f pau k ey pau ey pau eh f pau k ey", "bye": "b ay", "hey": "hh ey", "hi": "hh ay",
         "bird said hi what's your name": "b er pau d pau s eh d hh ay w ah t s y ao r n ey m", "met a duck by the lake": "m eh t ah pau d ah k pau b ay dh ah l ey pau k hh", "he just quacked walked away": "hh iy jh ah s k w ae pau k t pau w ao k t ah w ey",
         "then where'd you go": "dh eh n w eh r d y uw g ow", "just dot dot dot oh no": "jh ah s t d aa t pau d aa t pau d aa t pau ow n ow", "two scoops one cone": "t uw s k uw p s w ah n k ow n n"}
TAKES = json.loads((Path(__file__).resolve().parent / "takes.json").read_text()); SMALL = {a for a, _ in ADLIBS}
FLAT = dict(glide=.02, scoop=0., vib=0., breath=.6, flat=.4, bright=2.3, alive=.35, head=1.06, talk=0.)      # hard tuned: no slides, no vibrato


def shut(text): p = list(phones(text)); return " ".join(p[:-1] + ["pau", p[-1], "hh"] if p[-1] in "ptk" else p)      # a last p, t or k closes, then pops
@lru_cache(None)
def voice(text, notes):
    """(t, x): the line's sixteenth 0 is at second 1 of its own clock, so put x at bar_start - 1 + t. Adlibs have a slightly smaller throat."""
    return raw(text, [(1 + a * STEP, m, d * STEP) for a, m, d in notes], TAKES.get(text, 0), SPELL.get(text) or shut(text), **{**FLAT, **(dict(head=1.12) if text in SMALL else {})})
def chop(k, long, shift=0., rev=False):
    """Letter k (0 to 5: a f k a f k) cut from the hook, `long` sixteenths, moved by `shift` semitones tape style. Starts right on the letter: put it at the exact time."""
    text, ev = HOOK[0]; t, x = voice(text, ev); i = max(0, int((1 + ev[k][0] * STEP - t) * S) - 500); n = int(long * STEP * S); y = np.interp(np.arange(n) * 2 ** (shift / 12), np.arange(len(x) - i), x[i:], right=0.); e = min(n // 3, 400); y[:60] *= np.linspace(0, 1, 60); y[-e:] *= np.linspace(1, 0, e)
    return y[::-1].copy() if rev else y
