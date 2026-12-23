"""HALATION on the shared engine. Score, arrangement and mix come from ../Source."""
from pathlib import Path
import numpy as np
from port import *

SRC = Path(__file__).resolve().parent.parent / "Source"
ALBUM = "HALATION"
TITLES = ("HALATION",)
MASTER = {"lufs": (-12.8, -12.8), "levelling": (.24, .24), "width": 1.1, "floor": -8, "tone": [(45, 1, 1.1, 1.1), (380, 1.2, -.8, -.8), (11000, .9, 2.2, 2.2)]}
PARTS = [("song", "beat", "air")]
(old,), _ = source(SRC, "light")


class Stereo(np.ndarray):
    """The score fades a reversed key with a mono curve; let that work on a stereo sound."""
    def __imul__(self, g): return np.multiply(self, g[:, None] if np.ndim(g) == 1 else g, out=self)


def flare(n, o): return voices.note("lead_far", n, 3.0, .8, 1 if o < -1 else 2 if o > 0 else 0)


NAMES = dict(K="k", B="b", S="s", G="g", H="h", O="o", R="w", C="c", T="t", L="l", J="r")
def beat(k, v=0):
    x = old.drum(k, v) if k == "W" else drum(NAMES[k], v); n = int(1.1 * S)
    if k == "C" or len(x) <= n: return x
    x = x[:n].copy(); x[-9600:] = (x[-9600:].T * np.linspace(1, 0, 9600) ** 2).T          # the street loop leaves no more room
    return x
def pan(x, a=0): return (x if x.ndim == 2 else x[:, None]) * np.sqrt(np.array([1 - a, 1 + a], "f"))


def part(name):
    (m,), every = source(SRC, name)
    tine = match(lambda n, hard: voices.note("tine", n, 3.8, .95 if hard else .6, 0), old.keys)
    swap(every, drum=matched(beat, old.drum), pan=pan, shaker=match(lambda i: kit.hit("shaker", i), old.shaker, .08))
    if name == "song":
        swap(every, keys=lambda n, hard: tine(n, hard).view(Stereo), pad=match(lambda n: bright.light(n, "w", 0, 7.29), old.pad, 1.5),
             flare=match(flare, old.flare), bell=match(lambda n: bright.light(n, "p", 0, 2.5), old.bell),
             sub=match(lambda n, fr, mode: bright.low(n, 1 + mode), old.sub))
    getattr(m, {"song": "instruments", "beat": "drums", "air": "night"}[name])()


def finish():
    source(SRC, "mix")                                            # mix.py does its work as it is imported
    x = np.fromfile("build/premaster.raw", "f4").reshape(-1, 2); Path("build/premaster.raw").unlink()
    b = np.arange(len(x)) / S * .7                                # bars; its master eased the quiet passages down here
    dip = lambda a, c, d, e: .5 - .5 * np.cos(np.pi * np.minimum(np.clip((b - a) / (c - a), 0, 1), np.clip((e - b) / (e - d), 0, 1)))
    x = x * (1 - .21 * dip(-1, 0, 5, 16) - .247 * dip(63, 72, 77, 88) - .193 * dip(143, 152, 162, 165))[:, None].astype("f4")
    return x, [0, len(x)]
