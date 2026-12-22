"""Lays the chunks on one circular timeline, plays the mix-wide moves and writes build/premaster.raw.

The record is a loop: I's tails run on into II, and II's tail wraps under I's opening.
"""
import numpy as np
from scipy import signal as ss
from timeline import S, LENGTH, sample
import score
from stage import CHUNKS, DRY, PRE, STEMS, flt, glue, mono_low, path

START = (0, LENGTH[0])
TOTAL = sum(LENGTH)
WRAP = 9.0                          # seconds for II's tail to sink away under I's opening
SEAM = 1.5                          # seconds each side of a join over which level curves meet
HANG = (120, 127, 125, 131, 8, .021)   # I's last chords, frozen: read from bar to bar, heard from bar, full at
                                    # bar, gone by this bar of II, level (rms, the carrier is near .04)
DARK = (15000, 420, 90, 260)        # low-pass at amount 0 and 1, high-pass at 0 and 1

# Width of I over its bars: each build closes in, so that the chorus after it opens
WIDE = [(0, 1), (12, 1), (13, .8), (17.95, .52), (18, 1.15), (31, 1.08), (46, 1), (61, 1), (62, .8), (66.95, .52), (67, 1.15),
        (82, 1.05), (88, .95), (92.9, .6), (94, 1.12), (122, 1.05), (126, 1), (136, 1)]


def ramp(n):
    return (.5 - .5 * np.cos(np.pi * (np.arange(n, dtype="f") + .5) / n))[:, None]


def around(x, a, b):
    """x[a:b] on the loop, as a copy."""
    return x[np.arange(a, b) % TOTAL]


def patch(x, a, y, fade_in, fade_out):
    """Replace x from a on with y, crossfading at both ends (seconds)."""
    i, o = (min(int(f * S), len(y) // 2) for f in (fade_in, fade_out))
    w = np.concatenate([ramp(i), np.ones((len(y) - i - o, 1), "f"), ramp(o)[::-1]])
    at = np.arange(a, a + len(y)) % TOTAL
    x[at] = x[at] * (1 - w) + y * w


def lay(i):
    out = np.zeros((TOTAL, 2), "f")
    for p, b0, b1 in CHUNKS:
        x = np.array(np.load(path(p, b0, b1, "_stems"), mmap_mode="r")[i])
        a = START[p] + int(sample(p, b0 * 16)) - PRE
        t = (np.arange(a, a + len(x)) - TOTAL) / S
        if p == 1 and t[-1] > 0:
            x *= (.5 + .5 * np.cos(np.pi * np.clip(t / WRAP, 0, 1)))[:, None] ** 2
        if a < 0:
            out[a:] += x[:-a]
            x, a = x[-a:], 0
        n = min(len(x), TOTAL - a)
        out[a:a + n] += x[:n]
        out[:len(x) - n] += x[n:]
    return out


def moves(*kinds):
    for p in (0, 1):
        for kind, step, steps, amount in sorted(score.moves(p), key=lambda m: m[1]):
            if kind in kinds:
                yield kind, START[p] + int(sample(p, step)), lambda s, p=p, step=step: START[p] + int(sample(p, step + s)), steps, amount


def stutter(x, a, at, steps, amount):
    """The first slice again and again; the slices halve towards the end. Amount sets how fine."""
    first = min(steps / 2, 2 if amount < .4 else 1 if amount < .75 else .5)
    cuts, s = [0], 0
    while s < steps - 1e-6:
        s = min(steps, s + (first if s < steps / 2 - 1e-6 else max(first / 2, .25)))
        cuts.append(s)
    src, y = around(x, a, at(first)), np.zeros((at(steps) - a, 2), "f")
    for j, (u, v) in enumerate(zip(cuts, cuts[1:])):
        i, n = at(u) - a, at(v) - at(u)
        z = src[:n].copy()
        n = len(z)
        k = min(240, n // 3)
        z[-k:] *= ramp(k)[::-1]
        if j:
            z[:72] *= ramp(72)
        z *= 1 - .22 * (j % 2) - .1 * amount * j / len(cuts)
        y[i:i + n] = z * (np.array([1, .8]) if j % 2 else np.array([.8, 1]) if j else 1)
    patch(x, a, y, .0015, .003)


def tape(x, a, at, steps, amount):
    """Motor off: speed falls to nothing, then the record is simply back."""
    src = around(x, a, at(steps) + 2)
    n = len(src) - 2
    r = np.arange(n) / n
    pos = n * (r - r ** (1 + 1 / max(amount, .2)) / (1 + 1 / max(amount, .2)))
    i = pos.astype(int)
    f = (pos - i)[:, None]
    y = (src[i] * (1 - f) + src[i + 1] * f) * (1 - r[:, None] ** 4)
    patch(x, a, y.astype("f"), .004, .003)


def swell(source, a, at, steps, amount):
    """What comes next, reversed through a reverb, so it grows into its own first note."""
    n = a - at(-steps)
    x = flt(around(source, a, a + min(n, int(1.6 * S))), [240, 6500], "bandpass", 1)
    rng = np.random.default_rng(a)
    t = np.arange(n) / S
    ir = flt(rng.normal(size=(n, 2)), 5200, "lowpass", 1) * np.exp(-2.7 * t / t[-1])[:, None]
    y = ss.oaconvolve(x[:, ::-1] * .3 + x * .7, ir[::-1], axes=0)[:n]
    peak = np.sqrt(np.mean(y[-n // 5:] ** 2)) + 1e-9
    y *= 1.5 * amount * np.sqrt(np.mean(x ** 2)) / peak
    edge = np.clip(np.minimum(np.arange(n) / (n * .3), (n - np.arange(n)) / 576), 0, 1)[:, None]
    return (y * edge).astype("f")


def hang(source):
    """The last music of I held in its own reverb: random-phase grains read very slowly."""
    b0, b1, start, full, gone, gain = HANG
    src = flt(around(source, *(int(sample(0, b * 16)) for b in (b0, b1))), [230, 3600], "bandpass", 1)
    a, top, z = int(sample(0, start * 16)), int(sample(0, full * 16)), START[1] + int(sample(1, gone * 16))
    n, W = z - a, 24576
    y, win, rng = np.zeros((n + W, 2), "f"), np.hanning(W)[:, None], np.random.default_rng(8)
    for i in range(0, n, W // 4):
        at = int(i / n * (len(src) - W))
        f = abs(np.fft.rfft(src[at:at + W] * win, axis=0))
        turn = np.exp(2j * np.pi * rng.random((len(f), 1))) * np.exp(.9j * rng.normal(size=f.shape))
        y[i:i + W] += np.fft.irfft(f * turn, W, axis=0) * win
    y = y[:n] * gain / np.sqrt(np.mean(y ** 2))
    y[:top - a] *= ramp(top - a)
    y[top - a:] *= ramp(z - top)[::-1]
    return a, y


def dark(x, a, at, steps, amount):
    """Band-limit the whole mix: closes over up to a bar, opens as gently, or at once on an impact."""
    pad = S // 2
    src = around(x, a - pad, at(steps) + pad)
    lo, hi = DARK[2] * (DARK[3] / DARK[2]) ** amount, DARK[0] * (DARK[1] / DARK[0]) ** amount
    y = ss.sosfiltfilt(ss.butter(2, hi, fs=S, output="sos"), src, axis=0)
    low = ss.sosfiltfilt(ss.butter(1, lo, fs=S, output="sos"), y, axis=0)
    y = (y - low * .7 * amount)[pad:-pad].astype("f")
    snap = any(k == "impact" and abs(b - at(steps)) < S // 10 for k, b, *_ in moves("impact"))
    soft = (at(min(16, steps / 3)) - a) / S
    patch(x, a, y, soft, .025 if snap else soft)


def level():
    """Both parts' dynamics as one curve that meets itself at the two joins."""
    curve = []
    for p in (0, 1):
        bars, gain = zip(*score.levels(p))
        curve.append(np.interp(np.arange(LENGTH[p]), sample(p, np.array(bars) * 16), gain).astype("f"))
    n = int(SEAM * S)
    w = ramp(n)[:, 0]
    ends = [(c[0], c[-1]) for c in curve]
    for p in (0, 1):
        gap = ends[1 - p][0] - ends[p][1]
        curve[p][-n:] += gap / 2 * w
        curve[1 - p][:n] -= gap / 2 * w[::-1]
    c = np.concatenate(curve)
    k = np.hanning(1442)[1:-1].astype("f")
    c = ss.oaconvolve(np.concatenate([c[-720:], c, c[:720]]), k / k.sum(), "same")[720:-720]
    return c.astype("f")[:, None]


def width():
    bars, gain = zip(*WIDE)
    w = np.ones(TOTAL, "f")
    w[:LENGTH[0]] = np.interp(np.arange(LENGTH[0]), sample(0, np.array(bars) * 16), gain)
    return w


def main():
    mix, source = np.zeros((TOTAL, 2), "f"), np.zeros((TOTAL, 2), "f")
    for i, name in enumerate(STEMS):
        x = lay(i)
        if name in ("lead", "music", "wet"):
            source += x
        if name in DRY:
            for kind, a, at, steps, amount in moves("stutter", "tape"):
                (stutter if kind == "stutter" else tape)(x, a, at, steps, amount)
        mix += glue(name, x)
        print(name, "%.1f dB" % (10 * np.log10(np.mean(x ** 2) + 1e-12)), flush=True)
    for _, a, at, steps, amount in moves("swell"):
        y = swell(source, a, at, steps, amount)
        mix[np.arange(a - len(y), a) % TOTAL] += y
    a, y = hang(source)
    mix[np.arange(a, a + len(y)) % TOTAL] += y
    del source
    for _, a, at, steps, amount in moves("dark"):
        dark(mix, a, at, steps, amount)
    mix *= level()
    side = (mix[:, 0] - mix[:, 1]) / 2 * (width() - 1)
    mix += np.stack([side, -side], 1)
    mix = mono_low(np.concatenate([mix[-S:], mix]))[S:]
    assert np.isfinite(mix).all()
    mix.tofile("build/premaster.raw")
    print("premaster peak %.2f, rms %.1f dB" % (abs(mix).max(), 10 * np.log10(np.mean(mix ** 2))))


if __name__ == "__main__":
    main()
