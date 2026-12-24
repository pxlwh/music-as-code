"""What the guitars play. Notes are (sixteenth, midi or chord, sixteenths, how), written as if the lowest string were an A; band.tune() moves them to the real tuning.
Every part of every section is its own performance, kept in build/ so a new mix does not play it all again."""
import hashlib, numpy as np; from pathlib import Path; from band import NOW, G, bass, real, sec
CACHE = Path(__file__).resolve().parent / "build" / "played"
pc = lambda r: (r, r + 7, r + 12); P5 = lambda r: (r, r + 7); m = lambda *a: [(x, 33, .9, "mute", .95) for x in a]
R1 = [[(0, pc(33), 1.9, "pick >"), *m(2, 3, 4, 6, 7, 8), (10, pc(36), 1.9), (12, pc(38), 1.9), *m(14, 15)], [(0, pc(33), 1.9, "pick >"), *m(2, 3, 4, 6, 7, 8), (10, pc(39), 1.9), (12, pc(38), 3.8)],
      [(0, pc(33), 1.9, "pick >"), *m(2, 3, 4, 6, 7, 8), (10, pc(36), 1.9), (12, pc(38), 1.9), *m(14, 15)], [(0, pc(41), 3.8), (4, pc(43), 3.8), (8, pc(40), 3.6), (12, 52, 3.8, "pick harm:4 ~ >")]]
RH = [[(0, pc(33), 1.9, "pick >"), *m(2), (3, (45, 52), 1.8, "pick"), *m(5), (6, (48, 55), 1.8, "pick"), *m(8), (9, (50, 57), 1.8, "pick"), *m(11), (12, (48, 55), 1.8, "pick"), (14, (45, 52), 1.8, "pick")],
      [(0, pc(33), 1.9, "pick >"), *m(2), (3, (45, 52), 1.8, "pick"), *m(5), (6, (48, 55), 1.8, "pick"), *m(8), (9, (52, 59), 1.8, "pick"), *m(11), (12, (53, 60), 1.8, "pick >"), (14, (52, 59), 1.8, "pick")]]
RH = [RH[0], RH[1], RH[0], R1[3]]                                          # H: the riff climbs the neck between chugs
CUTE = [41, 43, 45, 48, 41, 43, 45, 45]                                    # the sweet part: F G Am C, F G Am
def sweet(r): return [(0, pc(r), 5.8, "pick >"), (6, pc(r), 1.8), (8, pc(r), 3.8), *[(a, r, .9, "mute", .9) for a in (12, 13, 14, 15)]]
BD = [[(0, 33, 2.6, "pick >"), *m(3, 4), (6, 33, 1.8), *m(9, 10), (12, (45, 46), 3.6, "pick >")], [*m(0, 1), (3, 33, 2.8, "pick >"), *m(6, 7, 8), (10, 34, 5.6, "pick > slide:2")]]
c = lambda a, r, d, how="pick": (a, (r, r + 7), d, how)
CLIMB = [[(0, pc(33), 3.6, "pick >"), c(4, 45, 3.6), c(8, 48, 3.6), c(12, 50, 1.8), c(14, 48, 1.8)], [(0, pc(33), 3.6, "pick >"), c(4, 45, 3.6), c(8, 52, 3.6, "pick >"), c(12, 50, 3.6)],
         [(0, pc(33), 3.6, "pick >"), c(4, 45, 3.6), c(8, 48, 3.6), c(12, 50, 1.8), c(14, 52, 1.8)], R1[3]]                         # climbs on the eighths, every chord rings
trem = lambda r: [(a, P5(r), .95, "pick" + (" >" if a % 4 == 0 else ""), .75 + .012 * a) for a in range(16)]
def up(a, n, *q): u = NOW["up"]; return (a, tuple(z + u for z in n) if isinstance(n, tuple) else (n + u, n + u + 7) if q[1:2] and "mute" in q[1] else n + u, *q)      # a chug is always a chord
def perform(s, bars, what, extra=None):
    """Section number s, one pair of hands. extra: a function that plays something else than the riff."""
    line = [up(b * 16 + a, *z) for b, bar in enumerate(bars) for a, *z in bar]; seed = 100 + 7 * s; f = CACHE / (hashlib.sha1(repr((s, what, line, NOW)).encode()).hexdigest()[:16] + ".npy"); bpm = NOW["bpm"]
    if f.exists(): return np.load(f)
    x = (extra(seed) if extra else bass(line, bpm, seed) if what == "bass" else real(line, bpm, "main", seed, True, (0, 1)) if what == "main" else real(line, bpm, "main", seed, True, (2, 3)) if what == "in"
         else real(line, bpm, "thick", seed + 1, True, (0, 1)) if what == "thick" else real(line, bpm, "bite", seed + 2, False, (0, 1))).astype("f4")
    CACHE.mkdir(parents=True, exist_ok=True); np.save(f, x); return x
