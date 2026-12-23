"""The instrument bank. note(name, midi, seconds, vel, var, take) -> stereo at 48 kHz, every instrument equally loud.

vel 0..1 is loudness and brightness together. var 0 plain, 1 and 2 are other ways to play it. take: same note, new performance.
bank.py list | gains | check | clips [NAME ...]
"""
import json, sys, zlib
from functools import lru_cache
from pathlib import Path
HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE)); sys.dont_write_bytecode = True
import instruments, real, voices as V
from instruments import S, np, ss, hz
AIM = -15.                                                            # LUFS of a one second note at full velocity
# name: family, lowest and highest good note, what it is for
BANK = {
 "skylight": ("held",57,88,"breath and jet flute"),
 "directory": ("struck",60,94,"mall bell through ceiling speakers"),
 "concourse": ("keys",36,91,"worn tape upright"),
 "mandible": ("bass",26,48,"dual resonator FM growl"),
 "shear": ("bass",26,48,"folded comb Reese"),
 "lead_sun": ("lead", 55, 91, "bright singing saw, opens on long notes"), "lead_far": ("lead", 50, 88, "reedy, distant, breath in it"), "lean": ("lead", 50, 86, "the EP's growling singer"),
 "pulse_lead": ("lead", 50, 91, "hollow lead that never sits still"), "chop": ("lead", 52, 84, "cut-up vocal syllables, short"), "carrier": ("lead", 48, 91, "short nasal chirp"),
 "felt": ("keys", 33, 96, "soft piano"), "tine": ("keys", 36, 96, "electric piano, barks when hit"), "drawbar": ("keys", 36, 91, "warm organ in a turning speaker"),
 "piano": ("keys", 28, 96, "upright piano, measured"), "nylon": ("plucked", 40, 84, "nylon guitar, measured"), "clean": ("plucked", 40, 86, "clean electric with chorus"), "fuzz_guitar": ("plucked", 33, 76, "no_carrier's guitar; var 2 is a power chord"), "harp": ("plucked", 36, 96, "harp, measured"),
 "dulcimer": ("plucked", 48, 93, "hammered wire"), "blip": ("plucked", 48, 96, "tiny synth pluck for fast notes"),
 "marimba": ("struck", 40, 96, "marimba, measured"), "vibes": ("struck", 48, 91, "vibraphone, measured, with a slow fan"), "kalimba": ("struck", 48, 91, "thumb piano"), "music_box": ("struck", 65, 101, "small and sweet"), "glass": ("struck", 60, 101, "glassy ping"),
 "bell": ("struck", 48, 86, "church bell, far off"), "pipe": ("struck", 45, 84, "struck drain pipe, sags when let go"), "drip": ("struck", 48, 100, "water drops"), "steel": ("struck", 45, 80, "metal hit, more size than pitch"),
 "choir": ("held", 45, 84, "small choir"), "strings": ("held", 40, 91, "string section"), "brass": ("held", 41, 80, "swelling horns"), "bow": ("held", 45, 86, "bowed metal"), "glass_rim": ("held", 55, 91, "wet finger on a glass"),
 "cable": ("held", 45, 84, "wind on steel cable"), "wide_pad": ("held", 45, 84, "wide slow synth pad"), "halo": ("held", 60, 96, "high thin shine"), "saw_chord": ("held", 45, 84, "bright synth chords"), "stab": ("held", 45, 80, "short chord hit"),
 "sub": ("bass", 26, 48, "clean low sine"), "organ": ("bass", 26, 50, "plucky organ bass"), "reese": ("bass", 26, 48, "churning detuned bass"), "finger_bass": ("bass", 28, 55, "bass guitar; var 2 slapped"),
 "upright_bass": ("bass", 28, 55, "plucked double bass, measured"), "acid": ("bass", 28, 55, "squelchy"), "snarl": ("bass", 26, 48, "a mouth in the bass"), "fuzz_bass": ("bass", 26, 48, "blown speaker"), "long_808": ("bass", 26, 48, "long falling boom"),
 "rose": ("shape", 45, 84, "a flower on a scope"), "gear": ("shape", 45, 80, "a cog on a scope"), "knot": ("shape", 45, 84, "two notes tying a knot"), "polygon": ("shape", 45, 84, "square, triangle, star"),
}
STEADY = {"pipe", "acid", "snarl", "rose", "gear", "knot", "polygon"}               # these have no chance in them: each take is a hair off pitch instead
NO_PITCH, ONE = {"steel"}, {"lead_sun", "lead_far", "lean", "pulse_lead", "chop", "carrier"}
G = json.loads((HERE / "bank.json").read_text()) if (HERE / "bank.json").exists() else {}


@lru_cache(256)
def raw(name, midi, ms5, v20, var, take):
    R = np.random.default_rng(zlib.crc32(f"{name} {midi} {ms5} {v20} {var} {take}".encode()))
    if name in STEADY: midi += R.normal(0, .02)
    x = getattr(next(q for q in (real, instruments, V) if hasattr(q, name)), name)(midi, ms5 / 200, v20 / 20, var, R); return np.asarray(x, "f4")


def note(name, midi, seconds, vel=1., var=0, take=0):
    x = raw(name, float(midi), max(6, round(seconds * 200)), int(np.clip(round(vel * 20), 1, 20)), var, take); return (x * vel * 10 ** (np.interp(midi, G[name][0], G[name][1][var]) / 20)).astype("f4")


def gains(name):
    _, lo, hi, _ = BANK[name]; grid = [*range(lo, hi, 2), hi]
    return name, [grid, [[round(float(AIM - np.mean([V.loud(raw(name, float(m), 200, 20, k, q)) for q in (0, 1)])), 2) for m in grid] for k in (0, 1, 2)]]


def cents(x, m, d):
    """How far off the strongest of the first six partials is, or None if none of them stands out."""
    a = int(min(.12, d * .3) * S); y = x[a:int(d * S)].mean(1); y = y - y.mean(); N = 1 << 18; F = abs(np.fft.rfft(y * np.hanning(len(y)), N)); best = None
    for h in range(1, 7):
        f = float(hz(m)) * h; i, j = (int(f * 2 ** (c / 1200) * N / S) for c in (-90, 90)); k = i + F[i:j + 1].argmax()
        if best is None or F[k] > best[0] * 1.5: best = (F[k], 1200 * np.log2(k * S / N / f))
    return float(best[1])


def check(name):
    fam, lo, hi, _ = BANK[name]; bad = []; off = []; lv = []; pk = 0; mid = (lo + hi) // 2; hard = []
    for m in (lo, (lo + mid) // 2, mid, (mid + hi) // 2, hi):
        for d in (.08, .4, 1.6):
            for k in (0, 1, 2):
                x = note(name, m, d, 1., k); q = abs(x)
                if not np.isfinite(x).all(): bad.append(f"nan {m} {d} v{k}"); continue
                if q[0].max() > .02 or q[-1].max() > .002: bad.append(f"edge {m} {d} v{k} {q[0].max():.3f} {q[-1].max():.3f}")
                if d == 1.6 and abs(x.mean()) > .01: bad.append(f"dc {m} {d} v{k}")
                pk = max(pk, q.max()); hard.append(q.max())
                if d == 1.6: lv.append(V.loud(x))
                if d == 1.6 and name not in NO_PITCH and name != "drip" and k == 0: off.append((round(cents(x, m, d)), m))
                if d == .4 and name == "drip" and k == 0: off.append((round(cents(x, m, .3)), m))
    soft = V.loud(note(name, mid, 1., .35)) - V.loud(note(name, mid, 1., 1.)); hot = note(name, hi, 1., 1.).mean(1); P = abs(np.fft.rfft(hot)) ** 2; f = np.fft.rfftfreq(len(hot), 1 / S); f0 = float(hz(hi))
    same = any(np.abs(note(name, mid, .4, .8, 0, 0)[:4000] - note(name, mid, .4, .8, 0, q)[:4000]).max() > 1e-4 for q in (1, 2, 3))
    w = max(off, key=lambda z: abs(z[0])) if off else ("-", ""); below = 10 * np.log10(P[(f > 25) & (f < .45 * f0)].sum() / P.sum() + 1e-12)
    return f"{name:12} level {np.mean(lv):6.1f} +-{np.ptp(lv) / 2:3.1f}  peak {pk:4.2f}  soft {soft:6.1f}  worst pitch {w[0]!s:>4} at {w[1]!s:3}  under the top note {below:6.1f} dB  takes {'differ' if same else 'SAME'}  {bad[:4] or 'ok'}"


def clip(item):
    """Eight to ten seconds: a phrase that gets louder, the two other ways to play it, then a chord or a long note. Same small room for all."""
    from space import space
    import subprocess as sp
    i, name = item; fam, lo, hi, _ = BANK[name]; c = int(np.clip((lo + hi) // 2, lo + 7, hi - 12)); root = c - (c - 57) % 12 if fam != "bass" else 33
    while root < lo: root += 12
    while root + 14 > hi and root - 12 >= lo: root -= 12
    P = [(.0, 0, .3, .45), (.375, 3, .3, .5), (.75, 7, .3, .6), (1.125, 10, .3, .7), (1.5, 12, .65, .9), (2.25, 10, .3, .8), (2.625, 7, .3, .7)] if fam != "bass" else [(.0, 0, .35, .8), (.5625, 0, .15, .6), (.75, 3, .35, .8), (1.3125, 7, .15, .7), (1.5, -5 if root - 5 >= lo else 7, .6, 1), (2.25, -2 if root - 2 >= lo else 10, .6, .9)]
    E = [(t, n, d, v, 0) for t, n, d, v in P] + [(3 + .375 * k, n, .34, .8, 1) for k, n in enumerate((0, 3, 7))] + [(4.5 + .375 * k, n, .34, .95, 2) for k, n in enumerate((0, 3, 7))]
    E += [(6, 0, 2.4, .9, 0)] if fam == "bass" or name in ONE else [(6, n, 2.4, .7, 0) for n in ((0, 7) if name in ("fuzz_guitar", "gear") else (0, 3, 7, 10))]
    y = np.zeros((11 * S, 2), "f4")
    for q, (t, n, d, v, k) in enumerate(E): x = note(name, min(hi, root + n), d, v, k, q); a = int((t + .05) * S); x = x[:len(y) - a]; y[a:a + len(x)] += x
    y += (.05 if fam == "bass" else .18) * space(y, seconds=1.4, size=.6)[:len(y)]; y *= 10 ** ((-21 - V.loud(y, 3)) / 20); y *= min(1, .89 / abs(y).max()); y[-S:] *= np.linspace(1, 0, S)[:, None] ** 2
    p = HERE / "build/clips" / f"{i:02} {fam} - {name}.flac"; p.parent.mkdir(exist_ok=True); sp.run(["ffmpeg", "-y", "-v", "error", "-f", "f32le", "-ar", "48000", "-ac", "2", "-i", "-", "-sample_fmt", "s32", str(p)], input=y.astype("f4").tobytes(), check=True)
    return f"{p.name:32} {V.loud(y, 3):6.1f} LUFS  peak {abs(y).max():.2f}"


if __name__ == "__main__":
    from multiprocessing import Pool
    what, names = sys.argv[1], sys.argv[2:] or list(BANK)
    if what == "list": print(*(f"{f:8}{n:13}{lo}-{hi}  {w}" for n, (f, lo, hi, w) in BANK.items()), sep="\n"); sys.exit()
    job = {"gains": gains, "check": check, "clips": clip}[what]
    with Pool(4) as p: got = p.map(job, [(list(BANK).index(n) + 1, n) for n in names] if what == "clips" else names, 1)
    if what == "gains": G.update(got); (HERE / "bank.json").write_text(json.dumps(G)); print(len(got), "measured")
    else: print(*got, sep="\n")
