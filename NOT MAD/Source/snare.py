"""Every snare in the engine, inside the chopped breaks too, played by a real recorded one (MuldjordKit by Lars Muldjord, CC BY 4.0),
tuned up, cut short, then squashed through a cheap sampler."""
import subprocess as sp, numpy as np, kit; from pathlib import Path; from functools import lru_cache; from voices import S, hp, lp, peq
from sounds import HERE, fetch; OLD = kit.snare_hit; UP, FADE = 3., .10
@lru_cache(None)
def hits():
    fetch(); out = []
    for p in (HERE / "kit").glob("Snare1_*.flac"):
        x = np.frombuffer(sp.run(["ffmpeg", "-v", "error", "-i", str(p), "-ac", "2", "-ar", str(S), "-f", "f32le", "-"], capture_output=True, check=True).stdout, "f4").reshape(-1, 2); a = abs(x).max(1); x = x[max(0, int(np.argmax(a > .3 * a.max())) - 40):][:S]; out.append((float(np.sqrt((x[:4800] ** 2).mean())), p.name, x))
    return [x for *_, x in sorted(out, key=lambda q: q[:2])]
def use():
    def snare_hit(R, f=196, vel=1., **kw):
        H = hits(); i = int(np.clip(round((len(H) - 1) * min(1., .15 + .8 * vel) + R.normal(0, 1.3)), 0, len(H) - 1)); x = H[i]; r = 2 ** ((UP + 1.5 * np.log2(f / 210) + R.normal(0, .12)) / 12); n = int(.42 * S); q = np.arange(n) * r
        y = np.stack([np.interp(q, np.arange(len(x)), x[:, c], right=0.) for c in (0, 1)], 1); t = np.arange(n) / S; y *= np.where(t < .03, 1, np.exp(-(t - .03) / FADE))[:, None]; y = peq(peq(hp(y, 110, 2), 520, 1., -3.), 4500, .8, 2.5)
        y = y / abs(y).max(); y = np.tanh(3. * y) / 1.6; k = 2; y = np.repeat(y[::k], k, 0)[:n]; y = np.round(y * 200) / 200; y = lp(y, 9500, 3)
        ref = OLD(np.random.default_rng(1), f=f, vel=vel, **kw); y *= np.sqrt((ref[:4800] ** 2).mean() / (y[:4800] ** 2).mean()); y[-900:] *= np.linspace(1, 0, 900)[:, None]; return y.astype("f4")
    kit.snare_hit = snare_hit; [f.cache_clear() for f in (kit.tapes, kit.hit, kit.chop) if hasattr(f, "cache_clear")]
