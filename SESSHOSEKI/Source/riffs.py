"""What the guitars play. Notes are (sixteenth, midi or chord, sixteenths, how), written as if the lowest string were an A; band.tune() moves them to the real tuning.
Every part of every section is its own performance, kept in build/ so a new mix does not play it all again."""
import hashlib, numpy as np; from pathlib import Path; from band import NOW, real
CACHE = Path(__file__).resolve().parent / "build" / "played"
pc = lambda r: (r, r + 7, r + 12); P5 = lambda r: (r, r + 7); m = lambda *a: [(x, 33, .9, "mute", .95) for x in a]
ch = lambda a, r, d=1.9, how="pick": (a, pc(r), d, how)
trem = lambda r: [(a, P5(r), .95, "pick" + (" >" if a % 4 == 0 else ""), .75 + .012 * a) for a in range(16)]
gal = lambda r: [q for a in (0, 4, 8, 12) for q in ((a, r, .95, "mute", 1.), (a + 2, r, .9, "mute", .85), (a + 3, r, .9, "mute", .85))]      # the gallop
ring = lambda r: [ch(0, r, 5.9, "pick >"), ch(6, r, 1.9), ch(8, r, 3.9, "pick >"), *[(a, r, .9, "mute", .9) for a in (12, 13, 14, 15)]]
def openc(r, lean=4): return [(a, P5(r), 1.9, "pick" + (" >" if a % lean == 0 else "")) for a in range(0, 16, 2)]
def ped(*t): return [q for i, r in enumerate(t) for q in ((4 * i, 33, .92, "mute", 1.), (4 * i + 1, 33, .9, "mute", .85), (4 * i + 2, r, 1.8, "pick >"))]      # a low string that never stops, and a tune picked out between its hits
def saw(r): return [(a, P5(r + 12), 1.8, "pick >") if a in (0, 6, 12) else (a, r, .92, "mute", .9) for a in range(16) if a not in (1, 7, 13)]      # a chug that never stops, stabbed in threes
def stabs(r, hits): return [(a, P5(r + 12) if a else P5(r), 1.8, "pick >") if a in hits else (a, r, .92, "mute", .9) for a in range(16) if a - 1 not in hits]
def up(a, n, *q): u = NOW["up"]; return (a, tuple(z + u for z in n) if isinstance(n, tuple) else (n + u, n + u + 7) if q[1:2] and "mute" in q[1] else n + u, *q)      # a chug is always a chord
def perform(s, bars, what, extra=None):
    """Section number s, one pair of hands. extra: a function that plays something else than the riff."""
    line = [up(b * 16 + a, *z) for b, bar in enumerate(bars) for a, *z in bar]; seed = 100 + 7 * s; f = CACHE / (hashlib.sha1(repr((s, what, line, NOW)).encode()).hexdigest()[:16] + ".npy"); bpm = NOW["bpm"]
    if f.exists(): return np.load(f)
    x = (extra(seed) if extra else real(line, bpm, "main", seed, True, (0, 1)) if what == "main" else real(line, bpm, "main", seed, True, (2, 3)) if what == "in"
         else real(line, bpm, "thick", seed + 1, True, (0, 1)) if what == "thick" else real(line, bpm, "bite", seed + 2, False, (0, 1))).astype("f4")
    CACHE.mkdir(parents=True, exist_ok=True); np.save(f, x); return x
