"""A mixer that sets its own faders.

    mix({"lead": Track(audio, level=-2, rank=1, send=.2, duck=.2), ...}, kicks=[(sec, amount)], lufs=-11, out="path/name", title="...")
level: how loud the part is at its loudest, in dB against the others. rank: 1 is what you should hear first; every part steps
aside, only in the bands and moments where something of a lower number is sounding, by at most `give` dB. duck: how far it dips
under each kick. send: how much goes to the room. body: for a bass, how many dB its 90 to 300 Hz should sit under its own
bottom octave; 3 is thick, None leaves it alone. clip: (a, b) mixes only those seconds, at the faders of the whole song.
"""
import os, subprocess as sp, sys
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass
from pathlib import Path
import numpy as np
from scipy import signal as ss
from space import space
from voices import S, bp, ease, hp, loud, lp, tm

HERE = Path(__file__).resolve().parent; W, H = 2048, 512; AT_ONCE = int(os.environ.get("AT_ONCE", 3))      # parts worked on at a time; more is faster and takes more memory
EDGE = np.r_[0, np.geomspace(90, 16000, 22), 24001]


@dataclass
class Track:
    a: np.ndarray; level: float = 0.; rank: int = 2; send: float = .15; duck: float = 0.; low: float = 0.; give: float = 5.; body: float | None = None


def meat(x, gap=3.):
    """Fill the hole between a sub and its buzz. The low note alone is driven hard, so it grows the second to seventh overtones
    you hear as weight, and they follow its loudness exactly. Only ever adds, and keeps everything it adds in the middle."""
    m = lp(hp(x.mean(1), 28, 2), 105, 4); e = np.sqrt(lp(m ** 2, 14, 1).clip(0)) + 1e-9; on = e / (e + .02 * e.max())
    y = ss.resample_poly(np.tanh(3.4 * ss.resample_poly(m / e * on, 2, 1) / 1.4 + .9), 1, 2)[:len(m)]; y = lp(hp(y, 82, 3), 330, 2) * e
    have = bp(x.mean(1), 90, 300, 2); loudest = e > .3 * e.max(); r = lambda z: float((z[loudest] ** 2).mean()); want = r(lp(x.mean(1), 90, 4)) * 10 ** (-gap / 10)
    return (x + y[:, None] * np.sqrt(max(0., want - r(have)) / (r(bp(y, 90, 300, 2)) + 1e-12))).astype("f4")


def _bands(P): f = np.arange(P.shape[0]) * S / W; return np.stack([P[(f >= a) & (f < b)].sum(0) for a, b in zip(EDGE, EDGE[1:])])


def carve(tracks):
    """Turn each part down where something more important is using the same band at the same time."""
    power = lambda t: _bands(sum(abs(ss.stft(t.a[:, c], S, nperseg=W, noverlap=W - H)[2]) ** 2 for c in (0, 1)))
    with ThreadPoolExecutor(AT_ONCE) as pool: P = dict(zip(tracks, pool.map(power, tracks.values())))
    f = np.arange(W // 2 + 1) * S / W; mid = np.sqrt(np.maximum(EDGE[:-1], 45) * np.minimum(EDGE[1:], 20000)); worst = {}
    def one(k):
        t = tracks[k]; over = sum((P[q] for q, u in tracks.items() if u.rank < t.rank), np.zeros_like(P[k]))
        if not over.any(): return
        share = over / (over + P[k] + 1e-9 * P[k].max() + 1e-12); quiet = P[k] < P[k].max() * 1e-6; dip = t.give * np.clip(share * 1.3 - .3, 0, 1) * ~quiet; dip[0] *= .5
        y = np.empty_like(dip); e = np.zeros(len(dip))                 # down in about 30 ms, back in about 200
        for i in range(dip.shape[1]): r = np.where(dip[:, i] > e, .35, .055); e = e + r * (dip[:, i] - e); y[:, i] = e
        y = (y + np.pad(y, ((1, 0), (0, 0)), "edge")[:-1] + np.pad(y, ((0, 1), (0, 0)), "edge")[1:]) / 3; worst[k] = float(np.percentile(y, 95))
        g = 10 ** (-np.stack([np.interp(np.log(np.maximum(f, 20)), np.log(mid), y[:, i]) for i in range(y.shape[1])], 1) / 20)
        t.a = np.stack([ss.istft(ss.stft(t.a[:, c], S, nperseg=W, noverlap=W - H)[2] * g, S, nperseg=W, noverlap=W - H)[1][:len(t.a)] for c in (0, 1)], 1).astype("f4")
    with ThreadPoolExecutor(AT_ONCE) as pool: list(pool.map(one, tracks))
    return {k: worst[k] for k in tracks if k in worst}


def mix(tracks, out, kicks=(), lufs=-11., room=None, glue=.12, seconds=None, title="", width=1.05, tail=3., sections=(), clip=None):
    n = round(seconds * S); N = n + round(tail * S); pump = np.zeros(N + S, "f4"); t = tm(.19); dip = ease(t / .004) * (.5 + .5 * np.cos(np.pi * np.clip((t - .035) / .155, 0, 1)))
    for sec, g in kicks: i = max(0, round(sec * S) - 150); w = pump[i:i + len(t)]; np.maximum(w, dip[:len(w)] * g, out=w)
    def ready(u):
        a = np.zeros((N, 2), "f4"); m = min(N, len(u.a)); a[:m] = u.a[:m]; a = hp(a, u.low or 25, 2); a = a if u.body is None else meat(a, u.body); u.a = (a * 10 ** ((u.level - 18 - loud(a, 3)) / 20)).astype("f4")
    with ThreadPoolExecutor(AT_ONCE) as pool: list(pool.map(ready, tracks.values()))
    if clip:
        i, j = max(0, round((clip[0] - 4) * S)), min(N, round((clip[1] + 1) * S)); lead = clip[0] - i / S; N = j - i; pump = pump[i:]
        for u in tracks.values(): u.a = u.a[i:j].copy()
    gave = carve(tracks); dry = np.zeros((N, 2)); wet = np.zeros((N, 2)); cut = 1 - pump[:N, None]
    for k, u in tracks.items(): u.a = u.a * (1 - u.duck * (1 - cut)); dry += u.a; wet += u.send * u.a
    wet = space(wet.astype("f4"), **{**dict(seconds=1.9, size=.8, pre=.018), **(room or {})})[:N]; x = dry + wet * (1 - .35 * pump[:N, None]); x[-S:] *= np.linspace(1, 0, S)[:, None] ** 2
    assert np.isfinite(x).all(); out = Path(out); out.parent.mkdir(parents=True, exist_ok=True); raw, done, conf = (out.with_suffix(e) for e in (".pre.raw", ".raw", ".txt")); x.astype("f4").tofile(raw)
    conf.write_text(f"split {N}\nlufs {lufs} {lufs}\nlevelling {glue} {glue}\nfloor -9\nwidth {width}\n"); exe = HERE / "build/master"
    if not exe.exists() or exe.stat().st_mtime < (HERE / "master.cpp").stat().st_mtime: exe.parent.mkdir(exist_ok=True); sp.check_call(["g++", "-O3", "-march=native", "-ffast-math", str(HERE / "master.cpp"), "-o", str(exe)])
    print(sp.check_output([str(exe), str(raw), str(done), str(conf)], text=True).strip())
    sp.check_call(["ffmpeg", "-y", "-v", "error", "-f", "f32le", "-ar", str(S), "-ac", "2", "-i", str(done), *(["-ss", str(lead)] if clip else []), "-metadata", f"title={title}", "-c:a", "flac", "-sample_fmt", "s32", "-bits_per_raw_sample", "24", f"{out}.flac"])
    draw = None if clip else sp.Popen([sys.executable, str(HERE / "listen.py"), f"{out}.flac", "--out", str(out.parent), "--name", f"Spectrogram - {out.name}"], stdout=sp.DEVNULL)
    y = np.fromfile(done, "f4").reshape(-1, 2); print("gave way, dB:", {k: round(v, 1) for k, v in gave.items()})
    for name, a, b in () if clip else sections:
        i, j = round(a * S), round(b * S); q = lambda z: 10 * np.log10((z[i:j] ** 2).mean() + 1e-12); s = {k: round(q(u.a) - q(dry)) for k, u in tracks.items() if q(u.a) - q(dry) > -45}
        print(f"  {int(a // 60)}:{a % 60:04.1f} {name:10} {loud(y[i:j], (b - a) * .98):6.1f} LUFS  under the whole: {s}")
    for f in (raw, done, conf): f.unlink()
    if draw and draw.wait(): raise RuntimeError("listen.py failed")
    return x, y
