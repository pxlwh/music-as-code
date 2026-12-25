"""Runs a Neural Amp Modeler capture in NumPy: a capture is a small stack of filters and tanh curves, and this plays a clean string through it. Then the speaker."""
import json; from functools import lru_cache; from pathlib import Path
import numpy as np; from scipy import signal as ss
from voices import S; from live import read; from sounds import HERE

@lru_cache(None)
def load(name):
    d = json.loads((HERE / "amps" / f"{name}.nam").read_text()); w = np.array(d["weights"], "f4"); at = 0; out = []
    assert d["architecture"] == "WaveNet"
    def get(*shape): nonlocal at; n = int(np.prod(shape)); x = w[at:at + n].reshape(shape); at += n; return x
    for L in d["config"]["layers"]:
        assert L["activation"] == "Tanh" and not L["gated"] and L["condition_size"] == 1
        c, k = L["channels"], L["kernel_size"]; first = get(c, L["input_size"]); rows = [(q, get(c, c, k), get(c), get(c, 1), get(c, c), get(c)) for q in L["dilations"]]
        out.append((first, rows, get(L["head_size"], c), get(L["head_size"]) if L["head_bias"] else None))
    scale = float(get(1)[0]); assert at == len(w), (at, len(w)); return out, scale

def amp(x, name, block=24000):
    """x: mono, 48 kHz, a guitar's own level (peaks about .3 to .8)."""
    net, scale = load(name); past = 2 * sum(sum(q for q, *_ in rows) for _, rows, *_ in net); x = np.r_[np.zeros(past), x].astype("f4"); out = []
    for i in range(past, len(x), block):
        c = x[i - past:i + block][None]; h = c; head = 0.
        for first, rows, last, bias in net:
            h = first @ h
            for q, W, b, mix, W1, b1 in rows:
                n = h.shape[1] - 2 * q; z = W[:, :, 0] @ h[:, :n] + W[:, :, 1] @ h[:, q:q + n] + W[:, :, 2] @ h[:, 2 * q:] + b[:, None] + mix @ c[:, -n:]
                z = np.tanh(z); head = z if np.isscalar(head) else head[:, -n:] + z; h = h[:, -n:] + W1 @ z + b1[:, None]
            head = last @ head + (0 if bias is None else bias[:, None])
        out.append(head[0] * scale)
    return np.concatenate(out)

@lru_cache(None)
def speaker(name, ms=45):
    """The measured curve with its ripples, as an impulse that starts at once (so two mikes and two sides line up)."""
    x = read(HERE / "speaker" / f"{name}.mp3", 1)[:, 0].astype("f8"); p = int(abs(x).argmax()); x = x[max(0, p - 48):p + int(.12 * S)]; x[-1000:] *= np.linspace(1, 0, 1000); N = 1 << 14
    a = np.abs(np.fft.rfft(x, N)); f = np.fft.rfftfreq(N, 1 / S); a = np.maximum(a, a.max() * 1e-4)
    c = np.fft.irfft(np.log(a), N); c[1:N // 2] *= 2; c[N // 2 + 1:] = 0; h = np.fft.irfft(np.exp(np.fft.rfft(c)), N)[:int(ms * S / 1000)]; m = len(h) // 3; h[-m:] *= np.linspace(1, 0, m) ** 2
    mid = (f > 300) & (f < 4000); return h / np.sqrt(np.mean(np.abs(np.fft.rfft(h, N))[mid] ** 2))
