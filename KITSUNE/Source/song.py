"""KITSUNE. A children's song at a fox shrine that turns into breakcore, 190 BPM, D in the miyako-bushi scale.
song.py renders both versions; song.py ja or song.py en renders one."""
import sys, json; from pathlib import Path; H = Path(__file__).resolve().parent; sys.path[:0] = [str(H), str(H.parents[1] / "engine")]; sys.dont_write_bytecode = True
import numpy as np, kit, shrine as Z; from functools import lru_cache; from girl import phones, raw; from romaji import spell
from bank import note; from mix import Track, mix; from pattern import breaks, rng; from play import Part, bend, clashes
from voices import S, ease, hp, move, noise, peq, tm
BPM = 190; U = 15 / BPM; sec = lambda b, a=0.: (b * 16 + a) * U
# ---- the map, in bars
V1, HU1, D1, H1, SOLO, REST, V2, HU2, H2, D2, SHRINE, SEEK, HU3, H3, D3, OUT, BARS = 8, 16, 18, 34, 42, 50, 54, 62, 64, 72, 88, 104, 112, 114, 130, 146, 156
MAP = [("shrine", 0), ("verse 1", V1), ("clappers", HU1), ("drop 1", D1), ("hook 1", H1), ("bass solo", SOLO), ("rest", REST), ("verse 2", V2), ("clappers", HU2), ("hook 2", H2), ("drop 2", D2), ("flute duet", SHRINE), ("hide and seek", SEEK), ("clappers", HU3), ("last hook", H3), ("drop 3", D3), ("outro", OUT)]
DROPS = [(D1, H1), (SOLO, REST), (D2, SHRINE), (D3, OUT)]; HOOKS = [(H1, SOLO), (H2, D2), (H3, D3)]; HUSH = (HU1, HU2, HU3)
# ---- the words: same notes for both languages
NAME = dict(ja="KITSUNE - JAPANESE", en="KITSUNE - ENGLISH")
N = dict(cry=(62, 62, 63, 62, 67, 63, 62), kon=(63, 62, 57), gate=(62, 67, 69, 67, 69), go=(67, 67, 63, 62, 62), home=(69, 69, 67, 69, 70, 69), gone=(69, 67, 63, 62, 62), play=(62, 63, 67, 69, 67), dawn=(69, 67, 63, 62),
         name=(62, 62, 63, 62, 67, 63, 62), lost=(62, 67, 69, 67, 69), hand=(67, 67, 63, 62, 62), ready=(62, 67, 69, 67), notyet=(69, 67, 63, 62), come=(67, 69, 70, 69), back=(69, 69, 67, 69, 70, 69), fox=(69, 67, 63, 62, 62), ever=(69, 67, 63, 62, 62))
even = lambda n, last: tuple((4 * i, 3.8 if i < n - 1 else last) for i in range(n)); up = lambda n, last: tuple((4 * i - 4, 3.8 if i < n - 1 else last) for i in range(n))
KON = ((0, 5), (8, 5), (16, 8)); CALL = ((0, 7), (8, 7), (16, 3.8), (20, 8))
W = dict(ja=dict(cry=("ki tsu ne ga na i ta", even(7, 6)), kon=("kon kon kon", KON), gate=("sen bon to ri i", ((0, 7), (8, 7), (16, 3.8), (20, 3.8), (24, 6))), go=("ku gu ri ma sho", even(5, 10)), home=("ka e ri mi chi wa", even(6, 8)), gone=("mo o na i yo", even(5, 10)), play=("a so bi ma sho", even(5, 10)), dawn=("a sa ma de", even(4, 14)),
                 name=("ki mi no na ma e o", even(7, 6)), lost=("wa su re cha ta", even(5, 10)), hand=("te o tsu na go", even(5, 10)), ready=("moq i ka i", CALL), notyet=("ma da da yo", ((0, 11), (12, 3.6), (16, 3.6), (20, 8))), come=("moq i i yo", CALL), back=("fu ri mu i ta ra", even(6, 8)), fox=("mo o ki tsu ne", even(5, 10)), ever=("i tsu ma de mo", even(5, 12))),
         en=dict(cry=("a little fox is crying", up(7, 6)), kon=("kon kon kon", KON), gate=("a thousand red gates", ((-4, 3.8), (0, 3.8), (4, 3.8), (8, 7), (16, 10))), go=("come on walk with me", even(5, 10)), home=("the way back home my dear", up(6, 10)), gone=("is gone gone away", ((-4, 3.8), (0, 7), (8, 3.8), (12, 3.8), (16, 10))), play=("stay and play with me", even(5, 10)), dawn=("till the morning", even(4, 14)),
                 name=("i think i lost your name dear", up(7, 6)), lost=("you forgot it too", even(5, 10)), hand=("come and hold my hand", even(5, 10)), ready=("are you ready", CALL), notyet=("wait a little", CALL), come=("come and find me", CALL), back=("if you look back my dear", up(6, 10)), fox=("you're a fox like me", even(5, 10)), ever=("stay with me for good", even(5, 12))))
SINGS = [(V1, ("cry", "kon", "gate", "go"), "verse"), (H1, ("home", "gone", "play", "dawn"), "hook"), (V2, ("name", "kon", "lost", "hand"), "verse"), (H2, ("home", "gone", "play", "dawn"), "hook"), (SEEK, ("ready", "notyet", "ready", "come"), "call"), (H3, ("home", "gone", "play", "dawn", "back", "fox", "play", "ever"), "hook")]
TAKES = json.loads((H / "takes.json").read_text())      # which recording of each sound to use, chosen by ear for the private singer
def ev(l, k): return tuple((a, m, d) for (a, d), m in zip(W[l][k][1], N[k]))
def notes(l, k): return [(1.4 + a * U, m, d * U * .97) for a, m, d in ev(l, k)]
@lru_cache(None)
def sing(l, k, take, st=()):
    st = {**dict(glide=.03, scoop=.5, vib=.25, breath=1., bright=2.1, flat=.3), **dict(st)}; text = W[l][k][0]
    return raw(text, notes(l, k), take, spell(text) if l == "ja" or k == "kon" else " ".join(phones(text)), 1.7, **st)
# ---- the tunes
RIFF = [[((0, 69, 6), (6, 70, 2), (8, 69, 6), (14, 67, 2), (16, 63, 4), (20, 62, 11)), ((0, 62, 4), (4, 63, 4), (8, 67, 6), (14, 69, 2), (16, 74, 8), (24, 75, 2), (26, 74, 6))],
        [((0, 74, 3), (3, 75, 1), (4, 74, 4), (8, 69, 6), (14, 67, 2), (16, 69, 8), (24, 70, 2), (26, 69, 5)), ((0, 67, 4), (4, 69, 2), (6, 67, 2), (8, 63, 6), (14, 62, 2), (16, 58, 6), (22, 57, 2), (24, 62, 7))]]
SLOW = [((0, 62, 10), (10, 63, 4), (14, 67, 16)), ((0, 69, 12), (12, 70, 4), (16, 69, 14)), ((0, 74, 12), (12, 75, 4), (16, 74, 6), (22, 70, 8)), ((0, 69, 8), (8, 67, 6), (14, 63, 4), (18, 62, 12))]
OPEN = [((0, 69, 14), (16, 70, 5), (22, 69, 9)), ((0, 67, 8), (8, 63, 6), (14, 62, 15)), ((0, 62, 6), (6, 63, 4), (10, 67, 8), (18, 69, 12)), ((0, 74, 10), (10, 70, 4), (14, 69, 16))]
SHAM = [[(0, 50), (2, 62), (3, 62), (5, 63), (6, 62), (8, 57), (10, 58), (11, 57), (13, 62), (14, 63), (15, 67)], [(0, 50), (1, 69), (3, 67), (4, 63), (6, 62), (7, 62), (9, 58), (10, 57), (12, 62), (13, 63), (14, 62)]]
KOTO = [((0, 62), (3, 67), (6, 69), (8, 74), (11, 69), (14, 67)), ((0, 63), (3, 67), (6, 69), (8, 75), (10, 74), (14, 69)), ((0, 62), (3, 67), (6, 70), (8, 74), (11, 70), (14, 69)), ((0, 62), (2, 63), (4, 67), (8, 69), (11, 67), (14, 63))]
ROOTS = dict(a=(38, 38, 31, 38), b=(34, 31, 39, 38))


def make(l):
    hits = []; R = rng("kitsune"); P = lambda n: Part(BPM, BARS * 4 + 8, n, loose=0.)
    girl, chops, drums, kicks, taiko, bass, reed, bamboo, strings, organ, bells = ps = [P(q) for q in "girl chops drums kicks taiko bass reed bamboo strings organ bells".split()]
    where = lambda b, L: next((z for z, e in L if z <= b < e), None)
    # ---- her
    for z, L, kind in SINGS:
        for i, k in enumerate(L):
            b = z + 2 * i; V = lambda **st: sing(l, k, TAKES[l].get(k, 0), tuple(sorted(st.items()))); at = sec(b) - 1.4; g = dict(verse=.74, hook=1., call=.7)[kind]; last = z == H3
            t, x = V(); girl.put(at + t, x, g); girl.log.extend((b * 4 + a / 4, m, d / 4 * .9, "girl") for a, m, d in ev(l, k))
            for s in (-1, 1): t, y = V(cents=11 * s, seed=5 + s, head=1 + .03 * s); girl.put(at + t + .012 + .005 * s, y, g * (.38 if last else .3 if kind == "hook" else .15), .85 * s)
            if kind == "hook": t, y = V(octave=1, head=1.06, seed=9); girl.put(at + t, y, .16 if last else .10)
            if kind != "hook": t, y = V(octave=-1, head=.92, seed=9, breath=2.); girl.put(at + t, y, .3 if kind == "call" and i % 2 else .15)      # something low answers with the child
            if kind == "call": girl.put(at + t + 1.5 * U, hp(x, 900), .07, -.7), girl.put(at + t + 3 * U, hp(x, 900), .05, .7)
    t, x_ = sing(l, "kon", TAKES[l].get("kon", 0)); t0 = int((1.4 - t) * S)
    @lru_cache(None)
    def kon(steps, shift=0., rev=False): n = int(steps * U * S); r = 2 ** (shift / 12); i = max(0, t0 - 2200); y = np.interp(np.arange(n) * r, np.arange(len(x_) - i), x_[i:], right=0.); y[int(5.2 * U * S / r):] = 0; e = min(n // 3, 400); y[:60] *= np.linspace(0, 1, 60); y[-e:] *= np.linspace(1, 0, e); y = np.tanh(y * 3) / 3; return y[::-1].copy() if rev else y
    CH = [((0, 2.6, 0), (3, 2.6, 0), (6, 1.8, 5)), ((8, 1.8, 7), (10, 1.8, 7), (12, .95, 12), (13, .95, 12), (14, .95, 7), (15, .95, 5)), ((0, 3.5, 0), (4, 1.8, 1), (6, 1.8, 0)), ((4, .5, 0), (4.5, .5, 1), (5, .5, 2), (5.5, .5, 3), (6, .5, 5), (6.5, .5, 7), (7, .5, 8), (7.5, .5, 12), (12, 3.6, 0)),
          ((2, 1.8, 0), (6, 1.8, 0), (10, .95, 7), (11, .95, 8), (12, 1.8, 7)), (), ((0, 1.2, 12), (1.33, 1.2, 8), (2.67, 1.2, 7), (4, 1.2, 5), (5.33, 1.2, 1), (6.67, 1.2, 0)), ((8, 7.5, -12),)]
    for z, e in DROPS:
        for b in range(z, e): [chops.put(sec(b, a), kon(d, s, b % 4 == 2 and a == 6), .85 if z != SOLO else 1., .45 * (-1) ** i) for i, (a, d, s) in enumerate(CH[(b - z + (4 if z == SOLO else 0)) % (8 if z != D1 else 4)])]
    for h in HUSH:
        [chops.put(sec(b, a), kon(d, s), .8, (-.5, .5)[i % 2]) for b, L in ((h, ((0, 3.5, 0), (8, 3.5, 0))), (h + 1, ((0, 1.8, 0), (4, 1.8, 1), (8, 1.8, 5), (10, 1.8, 5), (12, .95, 7), (13, .95, 7), (14, .95, 12), (15, .95, 12)))) for i, (a, d, s) in enumerate(L)]
        s, gap = 0., 7.
        while s < 31.5: bells.put(sec(h, s), Z.clapper(int(s) % 4), .35 + .02 * s); s += gap; gap = max(.7, gap * .8)
        taiko.put(sec(h), Z.odaiko(9, 52.), 1.); t = tm(16 * U); u = t / t[-1]; bells.put(sec(h + 1), move(noise(R, len(t), 2), 500 + 8000 * u ** 2, 1.5, 1) * (u ** 2.5 * np.minimum(1, (1 - u) / .02))[:, None], .5)
    for i, a in enumerate((0, 16, 40)): bamboo.put(0, np.zeros(9)); chops.put(sec(OUT + 5, a), kon(5, -.0), .4 - .1 * i, (0, -.5, .5)[i])      # three last calls, further away
    # ---- pipes: one breath each
    def blow(z, L, kind, g=.9, p=0., take=0, late=0., up=0): part = reed if kind == "reed" else bamboo; x = Z.breath(tuple((.05 + a * U, m + up, d * U) for a, m, d in L), kind, take); part.put(max(0, sec(z) - .05 + late), x, g, p); part.log.extend((z * 4 + a / 4, m + up, d / 4 * .9, kind) for a, m, d in L)
    for j in range(4): blow(2 * j, OPEN[j], "bamboo", .75, -.1, j)
    blow(REST, OPEN[2], "bamboo", .7, -.1, 5); blow(REST + 2, OPEN[1], "bamboo", .7, -.1, 6)
    for j in range(8):                                                     # drop 1: bamboo asks, reed answers
        k = "bamboo" if j % 4 < 2 else "reed"; blow(D1 + 2 * j, RIFF[j // 4][j % 2], k, .9, -.15 if k == "bamboo" else .15, 10 + j)
    for j in range(8):                                                     # drop 2: the reed takes over, bamboo above it in the second half
        blow(D2 + 2 * j, RIFF[(j // 2) % 2][j % 2], "reed", .95, .12, 20 + j)
        if j >= 4: blow(D2 + 2 * j, RIFF[(j // 2) % 2][j % 2], "bamboo", .6, -.4, 30 + j, .012, 12 if j % 2 == 0 and (j // 2) % 2 == 0 else 0)
    for j in range(8):                                                     # the duet: bamboo alone, then both on one melody, never quite together, the way shrine players do it
        blow(SHRINE + 2 * j, SLOW[j % 4], "bamboo", .85, -.3, 40 + j)
        if j >= 4: blow(SHRINE + 2 * j, SLOW[j % 4], "reed", .55, .35, 50 + j, .11)
    for j in range(8):                                                     # drop 3: both, all the way
        blow(D3 + 2 * j, RIFF[(j // 2) % 2][j % 2], "reed", .9, .3, 60 + j); blow(D3 + 2 * j, RIFF[(j // 2) % 2][j % 2], "bamboo", .8, -.3, 70 + j, .02)
    blow(OUT, OPEN[0], "bamboo", .7, -.1, 80); blow(OUT + 2, OPEN[1], "bamboo", .65, -.1, 81)
    # ---- the shrine
    quiet = [*range(0, D1), *range(REST, H2), *range(SHRINE, H3), *range(OUT, OUT + 6)]
    for b in range(0, OUT + 6, 2): [organ.put(sec(b), Z.sho(m, 32 * U * 1.02, b % 6), .5, p) for m, p in (((69, -.5), (74, .3), (79, -.2), (81, .5), (86, 0)) if b in quiet else ((74, -.5), (79, .5), (81, 0)))]
    for b in range(0, V1, 2): bells.put(sec(b), Z.suzu(b), .9); taiko.put(sec(b, 8), Z.odaiko(b), .8)
    for z, e in ((V1, HU1), (V2, HU2)):
        for b in range(z, e): taiko.put(sec(b), Z.odaiko(b % 4), .8 if b % 2 == 0 else .5); b % 2 and taiko.put(sec(b, 12), Z.odaiko(5, 72.), .45); b % 2 and bells.put(sec(b, 8), Z.suzu(b), .8)
    for b in [*range(V1, HU1), *range(REST, HU2), *range(SEEK, HU3), *range(OUT + 2, OUT + 5)]:
        soft = .55 if b >= SEEK else .8
        for i, (a, m) in enumerate(KOTO[(b % 2) if b < V2 else b % 4]): strings.put(sec(b, a), Z.koto(m, 1.4, i, 1. if m == 67 and b % 2 else 0.), soft * R.uniform(.85, 1), .35 * (-1) ** i); strings.log.append((b * 4 + a / 4, m, .15, "koto"))
    for b in range(V2, HU2):                                               # verse 2 has a heartbeat under it
        for a, d, v in breaks(seed=5, kit=0, wild=.3, hold=.6, bars=4)(b - V2): drums.put(sec(b, a), hp(kit.chop(v["chop"], v["index"], round(d * U, 5), v["pitch"], v["rev"]), 700, 2), v["v"] * .3, v.get("pan", 0))
        low = 38 if b % 4 != 3 else 34; bass.put(sec(b), note("sub", low, round(14 * U, 5), .8, 0, b % 5), .6)
    TK = [((0, 1., 54), (3, .5, 78), (6, .6, 78), (8, .9, 62), (11, .5, 78), (14, .6, 88)), ((0, 1., 54), (4, .6, 78), (6, .6, 78), (8, .8, 62), (10, .5, 88), (12, .7, 78), (14, .7, 70), (15, .5, 70))]
    for b in range(SHRINE, SEEK):
        for i, (a, g, f) in enumerate(TK[b % 2]): taiko.put(sec(b, a), Z.odaiko((i + b) % 5, float(f), 1.8 if f < 60 else .7), g * (.6 if b < SHRINE + 8 else .85), .3 * (-1) ** i * (f > 60))
        [drums.put(sec(b, a), kit.hit("rim", int(a) % 4), .25 if a % 4 else .4, .35) for a in (range(0, 16, 2) if b >= SHRINE + 8 else ())]; b % 2 == 0 and bells.put(sec(b), Z.suzu(b % 7), .7); bass.put(sec(b), note("sub", 38, round(15 * U, 5), .8, 0, b % 5), .6)
    for b in range(SEEK, HU3, 2): taiko.put(sec(b), Z.odaiko(b % 5, 50.), .9); taiko.put(sec(b, 24), Z.odaiko(3, 50.), .5); bells.put(sec(b, 16), Z.suzu(b % 7), .5)
    bells.put(sec(OUT), Z.suzu(3), .8); taiko.put(sec(OUT), Z.odaiko(9, 50.), 1.); taiko.put(sec(OUT + 4), Z.odaiko(2, 50.), .6); taiko.put(sec(BARS - 2, 8), Z.clapper(1), .5)
    # ---- the breakcore
    CUT = {D1: breaks(seed=31, kit=1, wild=1., hold=.35, bars=4, step=1), SOLO: breaks(seed=44, kit=0, wild=.9, hold=.4, bars=4, step=1), D2: breaks(seed=71, kit=1, wild=1., hold=.3, bars=4, step=1), D3: breaks(seed=93, kit=1, wild=1., hold=.25, bars=4, step=1), **{h: breaks(seed=12 + i, kit=1, wild=.65, hold=.55, bars=4, step=1) for i, h in enumerate((H1, H2, H3))}}
    for b in range(D1, OUT):
        z = where(b, DROPS + HOOKS)
        if z is None: continue
        hook = z in (H1, H2, H3); n = b - z; bare = hook and n % 8 < 2; thin = hook and n % 8 < 4 and not (z == H3 and n >= 8)          # the hook opens with room for her
        m = ROOTS["b" if hook or n // 8 % 2 else "a"][n // 2 % 4]; end = b + 1 in (H1, SOLO, REST, D2, SHRINE, OUT) or n % 8 == 7
        n % 2 == 0 and taiko.put(sec(b), Z.odaiko(b % 4), .9); n % 4 == 3 and [taiko.put(sec(b, a), Z.odaiko(int(a) % 4, f, .7), .6) for a, f in ((10, 88.), (12, 74.), (14, 62.))]
        n % 2 and bells.put(sec(b, 8), Z.suzu(b % 9), .5); n % 8 == (4 if hook else 0) and drums.put(sec(b), kit.hit("crash", 0), .5, .2)
        for a, d, v in CUT[z](n): bare or drums.put(sec(b, a), hp(kit.chop(v["chop"], v["index"], round(d * U, 5), v["pitch"], v["rev"]), 240, 2), v["v"] * (.4 if thin else .65 if hook else 1.), v.get("pan", 0))
        S4 = (0,) if bare else (0, 8) if thin else (0, 4, 8, 12)
        if not thin:
            if end: S4 = (0, 4, 8, 10, 12, 13, 14, 15)
            elif z == SOLO: S4 = ((0, 3, 6, 10, 12), (0, 4, 7, 10, 14))[n % 2]
            elif z in (D2, D3) and n >= 8: S4 = ((0, 4, 8, 12), (0, 4, 6, 8, 12, 14), (0, 4, 8, 12), (0, 4 / 3, 8 / 3, 4, 8, 12))[n % 4]
            if z in (D2, D3) and b + 1 in (SHRINE, OUT): S4 = (0, 4, 6, 8, 9, 10, 11, *np.arange(12, 16, .5))
        for i, a in enumerate(S4): d = (S4[i + 1] if i + 1 < len(S4) else 16) - a; kicks.put(sec(b, a), Z.gabber(m + (12 if m < 36 else 0), round(min(d, 4) * U * .97, 5), i % 3, .45 if thin else 1.), 1.); hits.append((sec(b, a), .9 if d > 2 else .4))
        if not bare: [drums.put(sec(b, a), kit.hit("clap", 0), .5) for a in (4, 12)]
        if not thin: [drums.put(sec(b, a), kit.hit("open", 1), .3, -.2) for a in (2, 6, 10, 14)]
        if z == D3 or (z == H3 and n >= 8): [drums.put(sec(b, a), kit.hit("ride", 0), .2, .35) for a in range(0, 16, 2)]
        bass.put(sec(b), note("sub" if thin else "fuzz_bass", m, round(15.5 * U, 5), .9, 0, b % 5), .8 if z != SOLO else .4); bass.log.append((b * 4, m, 2., "bass"))
        if z == SOLO: J = (((0, 2.8, 0, 0), (3, 2.8, 0, 0), (6, 3.8, 12, -12), (10, 1.8, 0, 0), (12, 3.8, 0, 7)), ((0, 3.8, 0, 0), (4, 2.8, 1, 0), (7, 2.8, 0, 0), (10, 1.2, 12, 0), (11.33, 1.2, 12, 0), (12.67, 1.2, 7, 0), (14, 1.9, 0, 12)))[n % 2]
        else: J = (((2, 1.9, 0, 0), (6, 1.9, 0, 0), (10, 1.9, 12, 0), (14, 1.9, 0, 7)), ((2, 1.9, 0, 0), (5, 2.9, 0, -5), (10, 1.9, 0, 0), (13, 2.9, 12, -12)))[n % 2]
        for i, (a, d, o, v) in enumerate(() if bare else J): x = note("mandible", m + o, round(d * U, 5), .95, (i + b) % 3, i); bass.put(sec(b, a), bend(x, v, 70) if v else x, .6 if thin else 1.5 if z != SOLO else 1.7)
        if bare or (z == SOLO and n % 4 < 2): continue
        g = .5 if hook else .85
        for i, (a, q) in enumerate(SHAM[(n // 4) % 2]):
            q = q + (0 if m in (38, 31) else {34: -4, 39: 1}[m] if q == 50 else 0)
            if (hook and i % 2) or (n % 4 == 3 and a > 9): continue
            strings.put(sec(b, a), Z.shamisen(q, round(2.4 * U + .05, 4), (i + b) % 4), g * R.uniform(.85, 1), .3 * (-1) ** i); strings.log.append((b * 4 + a / 4, q, .15, "sham"))
        if n % 4 == 3: [strings.put(sec(b, 10 + i * .5), Z.shamisen(69 if i % 2 else 70, .1, i % 4), g * (.4 + .05 * i), .4 * np.sin(i)) for i in range(12)]
    bass.a = peq(bass.a, 125, .8, 4.).astype("f4"); q = hp(girl.a, 5000, 2); girl.a = (girl.a - q + .3 * np.tanh(q / .3)).astype("f4")
    #             level rank send duck low give body
    SET = dict(girl=(6.6, 1, .07, 0, 170), chops=(1., 2, .08, .1, 220, 8.), drums=(4.5, 2, .03, .1, 120, 5.), kicks=(3.5, 2, .01, 0, 27, 5.), taiko=(-2.5, 3, .22, .3, 32, 6.), bass=(4., 2, .01, .45, 26, 6., -2.), reed=(3., 2, .2, .1, 300, 8.), bamboo=(3.5, 2, .24, .1, 260, 7.), strings=(4., 2, .14, .1, 180, 8.), organ=(-4., 4, .3, .3, 400, 9.), bells=(-4., 4, .25, 0, 700, 6.))
    print(l, "clashes", clashes([girl, bass, reed, bamboo], .3)[:12]); ends = [b for _, b in MAP[1:]] + [BARS]; T = {p.name: Track(p.a, *SET[p.name]) for p in ps}; del ps
    mix(T, H / "build" / NAME[l], hits, -8.5, dict(seconds=2.2, size=.9, bass=.7, air=.8, lo=250, hi=9500), glue=.08, seconds=sec(BARS), title=NAME[l], tail=3.5, sections=[(n, sec(b), sec(e)) for (n, b), e in zip(MAP, ends)])


if __name__ == "__main__": [make(l) for l in sys.argv[1:] or W]
