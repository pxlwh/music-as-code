"""One orbit. Tempo is continuous inside each part and pivots 4:3 at both joins.

Position is counted in sixteenth-note steps from the start of a part (16 per bar).
At the join an eighth-note triplet at 174 BPM lasts exactly as long as a sixteenth at
130.5, and at the end a sixteenth at 117 equals an eighth-note triplet at 156, so the
pulse survives both changes of beat and the record loops.
"""
import numpy as np

S = 48000
TRIPLET = 4 / 3                      # eighth-note triplet, in steps
BARS = (136, 104)
_BPM = ((156.0, 174.0), (130.5, 117.0))
_HOLD = ((8, 16), (16, 12))          # bars held at the starting and at the final tempo


def bpm(part, step):
    a, b = _BPM[part]
    h0, h1 = _HOLD[part]
    x = np.clip((np.asarray(step, float) / 16 - h0) / (BARS[part] - h0 - h1), 0, 1)
    return a + (b - a) * x * x * (3 - 2 * x)


def _table(part):
    fine = np.arange(BARS[part] * 16 * 16 + 1) / 16
    mid = (fine[1:] + fine[:-1]) / 2
    return fine, np.concatenate([[0], np.cumsum(15 / bpm(part, mid) / 16)])


_T = [_table(0), _table(1)]
LENGTH = tuple(int(round(t[1][-1] * S)) for t in _T)   # samples per part


def when(part, step):
    """Seconds from the start of the part. Extrapolates past the end at the final tempo."""
    fine, sec = _T[part]
    step = np.asarray(step, float)
    over = np.maximum(step - fine[-1], 0) * 15 / _BPM[part][1]
    under = np.minimum(step, 0) * 15 / _BPM[part][0]
    return np.interp(step, fine, sec) + over + under


def sample(part, step):
    return np.rint(when(part, step) * S).astype(int)


def secs(part, step, dur):
    """Length in seconds of dur steps starting at step."""
    return float(when(part, step + dur) - when(part, step))


if __name__ == "__main__":
    for p, name in enumerate(("PERIHELION", "APHELION")):
        print(name, BARS[p], "bars", round(LENGTH[p] / S, 3), "s")
    a = secs(0, 136 * 16 - 16, TRIPLET); b = secs(1, 0, 1)
    c = secs(1, 104 * 16 - 16, 1); d = secs(0, 0, TRIPLET)
    print("pivot", a, b, "loop", c, d)
    assert abs(a - b) < 1e-9 and abs(c - d) < 1e-9
