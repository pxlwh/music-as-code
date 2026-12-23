"""PELAGIC / ABYSSAL on the shared engine. Score, arrangement and edits come from ../Source."""
import subprocess as sp
from pathlib import Path
import numpy as np
from port import *

SRC = Path(__file__).resolve().parent.parent / "Source"
ALBUM = "PELAGIC / ABYSSAL"
TITLES = ("PELAGIC", "ABYSSAL")
MASTER = {"lufs": (-10.7, -11.7), "levelling": (.28, .26), "width": 1.15, "floor": -8, "tone": [(85, 1.4, .8, 1.8), (1400, 1.2, -.7, -1.8), (5600, 1.2, -1.6, -3)]}
OLD = "B.hgJgh.ghBhJ.hgB.hgJ..BghBgJhggB.hBJohgg.BhJgh.Bg.hJhhBh.BgJhgJ".replace("J", "R").replace(".", "h").replace("o", "h")


def setup():
    if not Path("build/strings.so").exists():
        sp.check_call(["g++", "-O3", "-fPIC", "-shared", str(SRC / "strings.cpp"), "-o", "build/strings.so"])


setup()
(show,), every = source(SRC, "sea")
(old, hits), _ = source(SRC, "reef", "currents")
turn = {}


def tone(k, n, v=0):
    """The harp, glass, bowls, pings and bent resonator are already physical models or plain sines. They stay."""
    if k == "p": return bright.key(n, 0)
    if k == "b": return voices.note("strings", n, 3.0, .8, 0)
    if k == "f": return voices.note("lead_far", n, 1.75, .85, v)
    if k == "w": return bright.low(n, 1 + v)
    if k == "k":
        turn[n] = turn.get(n, 0) + 1
        return old.tone("k", n, v + (0, .25, -.2)[turn[n] % 3])
    return old.tone(k, n, v)


NAMES = dict(K="k", B="b", S="s", G="g", H="h", O="o", R="w", C="c", T="t", L="l", J="r")
def beat(k, v=0): return hits.drum(k, v) if k == "W" else drum(NAMES[k], v)
def chop(take, i, pitch, rev): return bright.piece(take, i, pitch, rev, OLD)


tone = match(tone, old.tone)
swap(every, tone=lambda k, n, v=0: tone(k, n, v), drum=matched(beat, hits.drum), chop=match(chop, hits.chop, .08))
PARTS = [list(range(8))]


def part(i):
    s = show.Sea(i)
    for g in range(4): s.section(g)
    s.mix()


def finish():
    (cut,), _ = source(SRC, "join")                               # join.py does its work as it is imported
    a = np.fromfile("build/premaster.raw", "f4").reshape(-1, 2); Path("build/premaster.raw").unlink()
    return a, [0, cut.cue[4], cut.cue[-1]]
