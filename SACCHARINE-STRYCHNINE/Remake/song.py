"""SACCHARINE / STRYCHNINE on the shared engine. Score, arrangement and edits come from ../Source."""
from pathlib import Path
import numpy as np
from port import *

SRC = Path(__file__).resolve().parent.parent / "Source"
ALBUM = "SACCHARINE / STRYCHNINE"
TITLES = ("SACCHARINE", "STRYCHNINE")
MASTER = {"lufs": (-10.5, -9.5), "levelling": (.28, .26), "width": 1.15, "floor": -8, "tone": [(5600, 1.2, -1.5, -1.0), (2800, 1.4, -1.2, 0)]}

(show,), every = source(SRC, "engine")
own = clean(SRC, "voices")
(old, timbre), _ = source(SRC, "voices", "timbre")


def synth(k, n, touch=0):
    if k == "q": return voices.note("lead_sun", n, 1.0, 1, touch)
    if k == "l": return bright.light(n, "l", touch, 1.5)
    if k == "u": return bright.light(n, "u", 0, 1.8)
    if k == "v": return bright.light(n, "w", 0, 1.9)
    if k == "a": return bright.ping(n)
    if k == "r": return bright.light(n, "s")
    f = own("voices", "synth")
    if k in "sd": return f(k, n, touch)                           # diving metal lead, same recipe without the aliasing
    a, b = f(k, n - .035), f(k, n + .035)                         # music box and metal bells: two of each, beating
    return np.stack([a + .45 * b, b + .45 * a], 1)


swap(every, synth=match(synth, old.synth, .25), key=match(lambda n, kind=0: bright.key(n, kind), timbre.key), low=bright.low,
     drum=matched(drum, timbre.drum), piece=bright.piece, kick=match(own("voices", "kick"), old.kick, .15),
     steel=match(own("voices", "steel"), old.steel, .15))
PARTS = [list(range(19))]


def part(i):
    s = show.Song(i)
    for g in range(4): s.group(g)
    s.mix()


def finish():
    cut = source(SRC, "splice")[0][0]; mark = cut.mark; a = np.zeros((mark[-1], 2), "f4")
    for i, x in enumerate(mark[:-1]):
        y = np.load(f"build/{i:02d}.npy"); z = a[x:x + len(y)]; z += y[:len(z)]
    cut.edit(a)
    return a, [0, mark[9], mark[-1]]
