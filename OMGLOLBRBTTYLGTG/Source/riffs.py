"""What the guitars play. Notes are (sixteenth, midi or chord, sixteenths, how), written as if the lowest string were an A; band.tune() moves them to the real tuning.
Every part of every section is its own performance, kept in build/ so a new mix does not play it all again."""
import hashlib, numpy as np; from pathlib import Path; from band import NOW, bass, real
CACHE = Path(__file__).resolve().parent / "build" / "played"
pc = lambda r: (r, r + 7, r + 12); P5 = lambda r: (r, r + 7); m = lambda *a: [(x, 33, .9, "mute", .95) for x in a]
ch = lambda a, r, d=1.9, how="pick": (a, pc(r), d, how)
def up(a, n, *q): u = NOW["up"]; return (a, tuple(z + u for z in n) if isinstance(n, tuple) else (n + u, n + u + 7) if q[1:2] and "mute" in q[1] else n + u, *q)      # a chug is always a chord
def perform(s, bars, what):
    """Section number s, one pair of hands."""
    line = [up(b * 16 + a, *z) for b, bar in enumerate(bars) for a, *z in bar]; seed = 100 + 7 * s; f = CACHE / (hashlib.sha1(repr((s, what, line, NOW)).encode()).hexdigest()[:16] + ".npy"); bpm = NOW["bpm"]
    if f.exists(): return np.load(f)
    x = (bass(line, bpm, seed) if what == "bass" else real(line, bpm, "main", seed, True, (0, 1)) if what == "main" else real(line, bpm, "main", seed, True, (2, 3)) if what == "in"
         else real(line, bpm, "thick", seed + 1, True, (0, 1)) if what == "thick" else real(line, bpm, "bite", seed + 2, False, (0, 1))).astype("f4")
    CACHE.mkdir(parents=True, exist_ok=True); np.save(f, x); return x
