"""Her voice, evened out. The released version has a private singer; without it a stand in from voice.py sings the same notes and words."""
import os, sys
import numpy as np
from scipy import signal as ss
from scipy.ndimage import maximum_filter1d, uniform_filter1d
from band import NOW; from romaji import spell as romaji; from voices import S
if os.environ.get("SINGER"): sys.path.insert(0, os.environ["SINGER"]); from singer import sing
else: from voice import sing
SCREAM = dict(sung=2, flow=True, crisp=0., clear=1.7, mouth=dict(tight=.8, wide=0., sharp=0.)); OWN = dict(sung=2, flow=True, crisp=0., clear=.9, quick=.7, ipa2=True)      # these only mean something to the private singer


def cap(x):
    """Hold back any s or t that jumps out."""
    h = ss.sosfilt(ss.butter(2, 2800, "high", fs=S, output="sos"), x); e = maximum_filter1d(abs(h), 145); v = np.sqrt((x[abs(x) > .02] ** 2).mean()); return (x * uniform_filter1d(np.minimum(1, 2.2 * v / np.maximum(e, 1e-6)), 97)).astype("f4")


def raw(line, take, **st):
    """What scream.py tears up. line: ("ja", words, [(sixteenth, midi, sixteenths)], "sing"). Its first beat lands 1.4 s after second 0."""
    _, w, ns, _ = line; u = 15 / NOW["bpm"]; t, x = sing(w, [(1.4 + a * u, m, d * u * .97) for a, m, d in ns], spell=romaji(w), **{**st, **SCREAM, "other": take}); return t, cap(x)


def line(text, notes, take, sounds, **st):
    """One sung line. Its first beat lands 1 s after second 0."""
    t, x = sing(text, notes, spell=sounds, **{**OWN, **st, "other": take}); return t, cap(x)
