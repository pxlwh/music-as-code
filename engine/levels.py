"""Measures every sound in bright.py against its counterpart in classic.py and writes bright_levels.py."""
import numpy as np
import bright, classic
from voices import S, loud

bright.LEVEL.clear()
G = bright.GRID; two = lambda x: x if x.ndim == 2 else np.stack([x, x], 1) * 1.0


def gap(new, old, n, win=.4):
    a, b = [np.concatenate([two(x)[:n], np.zeros((S // 2, 2))]) for x in (new, old)]
    return loud(b, win) - loud(a, win)


def curve(f, g, lo, hi, n):
    v = np.array([np.mean([gap(f(m), g(m), n) for _ in range(3)]) if lo <= m <= hi else np.nan for m in G])
    ok = ~np.isnan(v); return np.interp(G, G[ok], v[ok])


# length: about how long the player lets each one sound
L = {m: curve(lambda n: bright.light(n, m), lambda n: classic.light(n, m), 48, 96, round(sec * S)) for m, sec in
     dict(l=.6, v=.6, u=.5, w=2., h=1.6, p=.5, s=.2).items()}
L["m"] = curve(lambda n: bright.key(n, 0), lambda n: classic.key(n, 0), 48, 90, S)
L["e"] = curve(lambda n: bright.key(n, 1), lambda n: classic.key(n, 1), 48, 90, S)
L["ping"] = curve(bright.ping, classic.ping, 60, 102, S // 3)
for s in range(4): L[f"low{s}"] = curve(lambda n: bright.low(n, s), lambda n: classic.low(n, s), 24, 54, S)
L["pulse"] = curve(lambda n: bright.pulse(n, .165), lambda n: classic.pulse(n, .165), 24, 48, S // 5)
flat = lambda v: np.full(len(G), v)
for k in bright.HITS: L["drum_" + k] = flat(np.mean([gap(bright.drum(k, v), classic.drum(k, v), S // 2, .1) for v in range(3)]))
for t in range(3): L[f"take{t}"] = flat(np.mean([gap(bright.piece(t, i, 0), classic.piece(t, i, 0), S // 2, .08) for i in (0, 4, 10, 12, 16, 20, 26, 28, 34, 36)]))
with open("bright_levels.py", "w") as f:
    f.write('"""Written by levels.py: dB per sound, one value for each note in bright.GRID."""\nLEVEL = {\n')
    for k, v in L.items(): f.write(f'    "{k}": {[round(float(x), 1) for x in v]},\n'); print(k.ljust(8), *[f"{x:6.1f}" for x in v])
    f.write("}\n")
