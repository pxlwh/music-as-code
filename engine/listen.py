"""Measure and draw a stereo mix so it can be judged without ears.

listen.py FILE [--out DIR] [--start S] [--dur S] [--name N]
FILE is any audio file, or a .npy / .raw (float32 stereo 48 kHz).
Prints JSON metrics and writes NAME.png: log spectrogram, band levels, loudness, width.
"""
import argparse, json, subprocess as sp
from pathlib import Path
import numpy as np
from scipy import signal
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

S = 48000
BANDS = [("sub", 25, 60), ("bass", 60, 150), ("lowmid", 150, 400), ("mid", 400, 1500),
         ("himid", 1500, 4000), ("pres", 4000, 9000), ("air", 9000, 17000)]


def load(path):
    if path.endswith(".npy"):
        return np.load(path).astype("f")
    if path.endswith(".raw"):
        return np.fromfile(path, "f").reshape(-1, 2)
    b = sp.check_output(["ffmpeg", "-v", "error", "-i", path, "-map", "0:a", "-ar", str(S),
                         "-ac", "2", "-f", "f32le", "-"])
    return np.frombuffer(b, "f").reshape(-1, 2)


def db(x):
    return 20 * np.log10(np.maximum(x, 1e-6))


def main():
    a = argparse.ArgumentParser()
    a.add_argument("file")
    a.add_argument("--out", default=".")
    a.add_argument("--start", type=float, default=0)
    a.add_argument("--dur", type=float)
    a.add_argument("--name")
    o = a.parse_args()
    x = load(o.file)[int(o.start * S):]
    if o.dur:
        x = x[:int(o.dur * S)]
    name = o.name or Path(o.file).stem
    mid, side = x.mean(1), (x[:, 0] - x[:, 1]) / 2

    f, t, Z = signal.stft(mid, S, nperseg=4096, noverlap=2048)
    P = abs(Z) ** 2
    _, _, Zs = signal.stft(side, S, nperseg=4096, noverlap=2048)
    Ps = abs(Zs) ** 2
    band = {n: P[(f >= l) & (f < h)].sum(0) for n, l, h in BANDS}
    sband = {n: Ps[(f >= l) & (f < h)].sum(0) for n, l, h in BANDS}
    total = sum(v.mean() for v in band.values())

    # onset density from spectral flux
    f2, t2, Y = signal.stft(mid, S, nperseg=1024, noverlap=768)
    L = np.log1p(200 * abs(Y))
    flux = np.maximum(np.diff(L, axis=1), 0).mean(0)
    base = signal.medfilt(flux, 61)
    pk, _ = signal.find_peaks(flux, height=base * 1.7 + 0.004, distance=8)

    sec = np.array([np.sqrt(np.mean(x[i:i + S] ** 2)) for i in range(0, len(x) - S + 1, S)])
    peak = float(abs(x).max())
    rms = float(np.sqrt(np.mean(x ** 2)))
    m = {
        "file": o.file, "seconds": round(len(x) / S, 2),
        "peak_db": round(float(db(peak)), 2), "rms_db": round(float(db(rms)), 2),
        "crest_db": round(float(db(peak) - db(rms)), 2),
        "clip_samples": int((abs(x) >= 0.999).sum()), "finite": bool(np.isfinite(x).all()),
        "dc": round(float(abs(x.mean(0)).max()), 5),
        "band_share_db": {n: round(float(10 * np.log10(v.mean() / total + 1e-9)), 1) for n, v in band.items()},
        "side_minus_mid_db": {n: round(float(10 * np.log10((sband[n].mean() + 1e-12) / (band[n].mean() + 1e-12))), 1)
                              for n in band},
        "onsets_per_sec": round(len(pk) / (len(x) / S), 2),
        "loudness_range_1s_db_p5_p95": [round(float(v), 1) for v in np.percentile(db(sec), [5, 95])] if len(sec) else None,
        "quiet_seconds": [int(i) for i in np.where(db(sec) < -45)[0]],
    }
    print(json.dumps(m, indent=1))

    fig, ax = plt.subplots(4, 1, figsize=(18, 13), sharex=True, height_ratios=[3, 1.6, 1, .8])
    k = max(1, P.shape[1] // 2400)
    ax[0].pcolormesh(t[::k], f[1:], 10 * np.log10(P[1:, ::k] + 1e-12), vmin=-95, vmax=-28, cmap="magma", rasterized=True)
    ax[0].set_yscale("log"); ax[0].set_ylim(28, 18000); ax[0].set_title(name)
    w = max(1, int(S / 2048 * .5))
    for n, v in band.items():
        ax[1].plot(t, 10 * np.log10(np.convolve(v, np.ones(w) / w, "same") + 1e-12), label=n, lw=.9)
    ax[1].set_ylim(-75, -10); ax[1].legend(ncol=7, fontsize=8); ax[1].set_ylabel("band dB")
    ax[2].plot(np.arange(len(sec)) + .5, db(sec)); ax[2].set_ylabel("RMS dB"); ax[2].grid(alpha=.3)
    if len(pk):
        h = np.histogram(t2[pk], bins=np.arange(0, len(x) / S + 1, 1))
        ax[3].step(h[1][:-1], h[0], where="post")
    ax[3].set_ylabel("onsets/s"); ax[3].set_xlabel("seconds"); ax[3].grid(alpha=.3)
    Path(o.out).mkdir(parents=True, exist_ok=True)
    fig.tight_layout(); fig.savefig(f"{o.out}/{name}.png", dpi=70); plt.close(fig)


if __name__ == "__main__":
    main()
