"""DISSOCIATION / DISINTEGRATION on the shared engine. Score, arrangement and edits come from ../Source."""
from pathlib import Path
import numpy as np
from port import *

SRC = Path(__file__).resolve().parent.parent / "Source"
ALBUM = "DISSOCIATION / DISINTEGRATION"
TITLES = ("DISSOCIATION", "DISINTEGRATION")
MASTER = {"lufs": (-11.7, -10.1), "levelling": (.28, .26), "width": 1.15, "floor": -8, "tone": []}

(show, score), every = source(SRC, "printmix", "score")
own = clean(SRC, "timbre")
old = source(SRC, "timbre")[0][0]


def key(n, kind=0):
    if kind < 2: return bright.key(n, kind)
    if kind == 2: return bright.light(n, "p")
    if kind == 4: return bright.light(n, "s")
    x = bright.light(n, "v", 0, 3.3); t = voices.tm(3.3)          # the tape lead, fading as it always did
    return x * (voices.ease(t / .05) * np.exp(-t / 2.38) * np.minimum(1, (3.3 - t) / .1))[:, None]


def wash(n, mode, variant):
    if mode == 1: return own("timbre", "wash")(n, 1, variant)     # feedback guitar, same recipe without the aliasing
    x = bright.light(n, "wauh"[mode] if mode else "w", 0, 3.95)
    return x * np.exp(voices.tm(3.95) / 1.7)[:, None] if mode == 3 else x


swap(every, key=match(key, old.key), wash=match(wash, old.wash, 1.2), low=bright.low, drum=matched(drum, old.drum),
     piece=bright.piece, hammer=match(own("timbre", "hammer"), old.hammer, .15))
PARTS = [list(range(31))]
part = show.run


def finish():
    cut = source(SRC, "splice")[0][0]; mark = cut.mark; a = np.zeros((mark[-1], 2), "f4")
    for i, x in enumerate(mark[:-1]):
        y = np.load(f"build/{i:02d}.npy"); z = a[x:x + len(y)]; z += y[:len(z)]
    cut.edit(a)
    return a, [0, mark[14], mark[-1]]
