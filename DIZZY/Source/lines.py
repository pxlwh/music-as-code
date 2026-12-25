"""DIZZY, the words. A line is one bar at 150 BPM; one (step, midi, steps) per syllable, sixteen steps to a bar. takes.json holds the recording and the sounds chosen for each line, and a line sung from two notes can have one for each."""
import json; from functools import lru_cache; from pathlib import Path
from girl import raw
BPM = 150; U = 15 / BPM
E = lambda st, ms, last=2.6: tuple((a, m, min((b - a) * .95, 4) if b else last) for a, b, m in zip(st, (*st[1:], 0), ms))
I, Y, W, L = (0, 2, 4, 6, 8, 10), (0, 3, 6, 8, 11, 14), (2, 4, 6, 8, 11, 13), (0, 2, 4, 7, 10, 12)      # four ways to walk through a bar, so no two lines in a row move the same
V1 = [("sugar on my lip gloss", E(I, (64, 64, 64, 64, 67, 64), 1.4)), ("bubblegum heartbeat pop", E((2, 4, 6, 8, 10, 12), (64, 64, 67, 64, 71, 67), 1.8)), ("city upside down", E((2, 4, 6, 8, 11), (65, 65, 69, 69, 65), 3.)), ("wear it like a crown", E((0, 3, 4.5, 6, 8), (64, 64, 67, 67, 71), 3.4)),
      ("diamonds on my lashes", E((2, 4, 6, 8, 10, 12), (64, 64, 64, 64, 67, 64), .9)), ("camera go", E((0, 3, 6, 8), (67, 67, 64, 71), 2.2)), ("bass up in my ribcage", E(W, (65, 65, 65, 65, 69, 65))), ("walk in on a rampage", E(L, (66, 66, 63, 63, 66, 71), 1.5))]
V2 = [("everybody's spinning", E(I, (64, 64, 64, 64, 71, 67), 2.4)), ("bubbles in my bloodstream", E(I, (64, 67, 64, 64, 71, 67), 1.8)), ("strobe light on the ceiling", E((2, 4, 6, 8, 10, 12), (65, 65, 69, 65, 69, 65), 2.4)), ("lost another earring", E((0, 2, 4, 6, 9, 11), (64, 64, 67, 64, 62, 59), 1.5)),
      ("glitter on my eyelids", E((2, 4, 6, 8, 10, 11.5), (64, 64, 64, 64, 67, 64), 1.2)), ("my phone go", E((2, 4, 6), (67, 71, 67), 1.7)), ("bassline hit like lightning", E((2, 4, 6, 8, 10, 13), (65, 65, 69, 65, 69, 65), 2.)), ("baby now i'm flying", E(L, (66, 66, 71, 66, 63, 66), 1.5))]
BR = [("round and round", E((0, 6, 10), (64, 69, 72), 14.)), ("nice and slow", E((0, 6, 10), (65, 69, 67), 14.)), ("upside down", E((0, 5, 10), (64, 67, 64), 14.)), ("don't let go", E((0, 6, 10), (63, 66, 71), 14.))]      # a line for two bars, held
HOOK = [("got me dizzy dizzy", E(I, (64, 64, 71, 67, 71, 67), 3.)), ("spin it spin it back", E((0, 2, 4, 6, 8), (64, 64, 67, 64, 67), 2.6)), ("got me dizzy dizzy", E(I, (65, 65, 69, 65, 69, 65), 3.)), ("never coming down", E((0, 2, 4, 6, 8), (64, 62, 64, 62, 59), 4.))]
ADS = {"mwah": ((0, 64, 2.6),), "ha": ((0, 64, 1.6),), "spin it": ((0, 64, 1.), (1.2, 64, 1.4)), "woah": ((0, 65, 5.),)}
HOW = dict(woah=(("head", 1.06), ("scoop", 3.), ("talk", 5.), ("vib", .3)))      # one long slide, up then down
PLACE = {"hook": [(2, 12.5, "woah")], "verse 1": [(0, 13, "mwah"), (3, 13.5, "ha"), (7, 14, "woah")], "verse 2": [(3, 13.7, "ha"), (7, 14, "woah")]}
ST = dict(glide=.02, scoop=.1, vib=0., breath=.7, flat=.4, bright=2.4, alive=.4, head=1.08)      # hard tuned: no slides, no vibrato
TAKES = json.loads((Path(__file__).resolve().parent / "takes.json").read_text())


@lru_cache(None)
def sing(text, ev, k=()):
    """(t, x): the line's step 0 is at second 1 of its own clock, so put x at bar_start - 1 + t."""
    take, sounds = TAKES.get(f"{text} {ev[0][1]}") or TAKES[text]; return raw(text, [(1 + a * U, m, d * U) for a, m, d in ev], take, sounds, **{**ST, **dict(k)})
