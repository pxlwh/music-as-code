"""python check.py                          the release against the master and the targets
python check.py chunks [PART B0 CUT B1]   two chunks overlap-added against one long render
"""
import json, re, subprocess as sp, sys
from concurrent.futures import ThreadPoolExecutor
import numpy as np
from scipy import ndimage as nd, signal as ss
from timeline import S, LENGTH, sample

# targets, for I and II; the bands are share of energy in dB
LUFS = ((-12, -10), (-13, -11))
CREST = (10, 12)
BANDS = {"sub": (25, 60, -5.5, -3.5), "bass": (60, 150, -8.5, -6.5), "lowmid": (150, 400, -8, -6),
         "mid": (400, 1500, -9, -6), "himid": (1500, 4000, -16, -13), "pres": (4000, 9000, -21, -18),
         "air": (9000, 17000, -22, -18)}
SIDE = {"sub": (-99, -40), "lowmid": (-8, -5), "mid": (-6, -4)}
CLICK = 35                                 # a lone jump this many times rougher than both its sides
FAIL, OFF = [], []


def must(ok, text):
    print(("ok    " if ok else "FAIL  ") + text, flush=True)
    if not ok:
        FAIL.append(text)


def aim(value, lo, hi, text):
    """Mix targets: reported, not fatal."""
    ok = lo <= value <= hi
    print(f"{'ok   ' if ok else 'OFF  '} {text} {value:.1f}  (aim {lo} to {hi})", flush=True)
    if not ok:
        OFF.append(text)


def decode(path):
    b = sp.check_output(["ffmpeg", "-v", "error", "-i", str(path), "-map", "0:a", "-f", "f32le", "-"])
    return np.frombuffer(b, "f").reshape(-1, 2)


def ebur128(path):
    t = sp.run(["ffmpeg", "-nostats", "-i", str(path), "-map", "0:a", "-af", "ebur128=peak=true:framelog=quiet", "-f", "null", "-"],
               capture_output=True, text=True).stderr
    t = t[t.rindex("Summary:"):]
    get = lambda k: float(re.search(k + r":\s+(-?[\d.]+|-inf)", t)[1])
    return get("I"), get("LRA"), get("Peak")


def clicks(x):
    """Jumps in the third difference that stand alone: quiet just before and just after.
    Real attacks start as sharply but stay rough afterwards."""
    found = []
    for c in range(2):
        d = abs(np.diff(x[:, c], 3))
        hot = np.where(d > .012)[0]
        if not len(hot):
            continue
        lead = nd.uniform_filter1d(d, 96, origin=0)
        hot = hot[(hot > 200) & (hot < len(d) - 200)]
        side = np.maximum(lead[hot - 60], lead[hot + 60]) + 2e-5
        found += [(float(r), int(i) + 1) for r, i in zip(d[hot] / side, hot) if r > CLICK]
    out = []
    for r, i in sorted(found, key=lambda f: f[1]):
        if not out or i - out[-1][1] > 480:
            out.append((round(r), i))
    return out


def seam(x, i):
    """Roughness across i on the loop, against the 99.9th percentile of the 200 ms around it."""
    z = x[np.arange(i - S // 10, i + S // 10) % len(x)]
    d = abs(np.diff(z, 2, axis=0)).max(1)
    m = len(d) // 2
    return d[m - 3:m + 3].max() / (np.percentile(d, 99.9) + 1e-7), abs(z[m + 1] - z[m]).max()


def shares(x):
    def power(y):
        f, p = ss.welch(y, S, nperseg=4096)
        return {k: p[(f >= a) & (f < b)].sum() for k, (a, b, *_) in BANDS.items()}
    m, s = power(x.mean(1)), power((x[:, 0] - x[:, 1]) / 2)
    total = sum(m.values())
    return {k: 10 * np.log10(v / total + 1e-12) for k, v in m.items()}, \
           {k: 10 * np.log10((s[k] + 1e-15) / (m[k] + 1e-15)) for k in m}


def release():
    from deliver import FLAC, MP3, NAMES
    x = np.fromfile("build/master.raw", "f").reshape(-1, 2)
    n = LENGTH[0]
    must(len(x) == sum(LENGTH), f"master length {len(x)} samples, {len(x) / S:.3f} s")
    must(bool(np.isfinite(x).all()), "no NaN or infinity")
    must(abs(x).max() < 1, f"sample peak {20 * np.log10(abs(x).max()):.2f} dB")
    with ThreadPoolExecutor(3) as pool:
        files = [*FLAC, MP3]
        sound, loud = list(pool.map(decode, files)), list(pool.map(ebur128, files))
    parts = (x[:n], x[n:])
    for path, y, z in zip(FLAC, sound, parts):
        must(len(y) == len(z) and abs(y - z).max() < 2.5e-7, f"{path.name}: {len(y)} samples, same as the master to 24 bits")
    y = sound[2]
    must(len(y) == len(x) and np.sqrt(np.mean((y - x) ** 2)) < .02, f"{MP3.name}: {len(y)} samples, rms error {np.sqrt(np.mean((y - x) ** 2)):.4f}")
    must(abs(y).max() < 1, f"{MP3.name}: decoded peak {20 * np.log10(abs(y).max()):.2f} dB")
    for name, i in (("split", n), ("loop point", 0)):
        rough, jump = seam(x, i)
        must(rough < 1.5, f"{name}: roughness {rough:.2f} of its surroundings, step {jump:.4f}")
    bad = clicks(x)
    must(not bad, f"{len(bad)} lone clicks " + " ".join(
        f"{'I' if i < n else 'II'}@{(i if i < n else i - n) / S:.3f}s(x{r})" for r, i in bad[:12]))
    for p, z in enumerate(parts):
        lufs, lra, peak = loud[p]
        must(peak <= -1, f"{NAMES[p]}: true peak {peak:.1f} dBFS")
        aim(lufs, *LUFS[p], f"{NAMES[p]}: LUFS")
        aim(20 * np.log10(abs(z).max()) - 10 * np.log10(np.mean(z ** 2)), *CREST, f"{NAMES[p]}: crest")
        print(f"      {NAMES[p]}: loudness range {lra:.1f} LU")
        band, side = shares(z)
        for k, (_, _, lo, hi) in BANDS.items():
            aim(band[k], lo, hi, f"{NAMES[p]}: {k} share")
        for k, (lo, hi) in SIDE.items():
            aim(side[k], lo, hi, f"{NAMES[p]}: {k} side minus mid")
    if loud[1][1] <= loud[0][1]:
        OFF.append("II should have more dynamic range than I")
        print("OFF   II should have more dynamic range than I")


def chunks(p, b0, cut, b1):
    from stage import STEMS, render
    whole, o = render(p, b0, b1)
    peak = abs(whole).max((1, 2))
    for a, b in ((b0, cut), (cut, b1)):
        y, at = render(p, a, b)
        i = at - o
        must(i + y.shape[1] <= whole.shape[1] or not y[:, whole.shape[1] - i:].any(), f"bars {a}-{b} fit inside the long render")
        n = min(y.shape[1], whole.shape[1] - i)
        whole[:, i:i + n] -= y[:, :n]
    left = 20 * np.log10(abs(whole).max((1, 2)) + 1e-12)
    for k, name in enumerate(STEMS):
        must(left[k] < -100, f"part {p} bars {b0}-{cut}-{b1} {name}: peak {20 * np.log10(peak[k] + 1e-12):.1f} dB, largest difference {left[k]:.1f} dB")


if __name__ == "__main__":
    if sys.argv[1:2] == ["chunks"]:
        for c in [tuple(map(int, sys.argv[2:6]))] if len(sys.argv) > 2 else [(0, 15, 18, 20), (1, 25, 27, 29)]:
            chunks(*c)
    else:
        release()
    print(f"{len(FAIL)} failures" + (f", {len(OFF)} mix targets off" if OFF else ""))
    sys.exit(bool(FAIL))
