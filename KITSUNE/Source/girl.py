"""Her voice, evened out. The released version has a private singer; without it a stand in from voice.py sings the same notes and words."""
import os, subprocess as sp, sys; from functools import lru_cache
import numpy as np
from scipy import signal as ss
from scipy.ndimage import maximum_filter1d, uniform_filter1d
from voices import S
if os.environ.get("SINGER"): sys.path.insert(0, os.environ["SINGER"]); from singer import sing, phones
else:
    from voice import FLITE, sing
    @lru_cache(None)
    def phones(word): return tuple(p for p in sp.check_output([FLITE, "-voice", "slt", "-ps", "-t", word, "none"], text=True).split() if p != "pau")
POP = dict(glide=.07, scoop=1.2, vib=.4, breath=1.1, flat=.25, bright=1.9); OWN = dict(sung=2, flow=True, crisp=0., clear=1., mouth=dict(tight=.8, wide=0., sharp=0.))      # OWN only means something to the private singer


def cap(x):
    """Hold back any s or t that jumps out."""
    h = ss.sosfilt(ss.butter(2, 2800, "high", fs=S, output="sos"), x); e = maximum_filter1d(abs(h), 145); v = np.sqrt((x[abs(x) > .02] ** 2).mean()); return (x * uniform_filter1d(np.minimum(1, 2.2 * v / np.maximum(e, 1e-6)), 97)).astype("f4")


def raw(text, notes, take, spell, clear, **k): t, x = sing(text, list(notes), spell=spell, **{**POP, **k, **OWN, "clear": clear, "other": take}); return t, cap(x)
