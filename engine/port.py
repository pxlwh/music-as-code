"""Plays an older release's own score and arrangement with the engine's sounds underneath.

python port.py SONG_DIR [PART ...]     renders the parts, joins them, writes build/bright/premaster.raw

A song.py names the modules in ../Source, swaps their sound functions for new ones, and lists its parts.
Notes, drum patterns and edits all still come from ../Source.
"""
import importlib, os, sys, time
from multiprocessing import get_context
from fractions import Fraction
from pathlib import Path
import numpy as np
from scipy import signal as ss

sys.path.insert(0, str(Path(__file__).resolve().parent)); sys.dont_write_bytecode = True
import voices, kit, bright, classic
from voices import S, loud

two = lambda x: x if x.ndim == 2 else np.stack([x, x], 1)


def source(folder, *names):
    """Import modules from a release's Source folder without disturbing engine modules of the same name."""
    folder = Path(folder); own = {p.stem for p in folder.glob("*.py")}
    kept = {k: sys.modules.pop(k) for k in own if k in sys.modules}
    sys.path.insert(0, str(folder))
    try: mods = [importlib.import_module(n) for n in names]; every = [sys.modules[k] for k in own if k in sys.modules]
    finally:
        sys.path.remove(str(folder))
        for k in own: sys.modules.pop(k, None)
        sys.modules.update(kept)
    return mods, every


def swap(every, **new):
    """Replace a function in every module that imported it."""
    for name, f in new.items():
        hits = [m for m in every if hasattr(m, name)]
        assert hits, name
        for m in hits: setattr(m, name, f)


def match(new, old, win=.4):
    """new(...) brought to the loudness of old(...). Measured once for each set of arguments."""
    gain = {}
    def f(*a):
        x = two(new(*a))
        if a not in gain: gain[a] = 10 ** ((loud(two(old(*a)), win) - loud(x, win)) / 20)
        return (x * gain[a]).astype("f4")
    return f


def matched(new, old, win=.1):
    """The same for drums: one gain for each sound, averaged over its takes."""
    gain = {}
    def f(k, v=0):
        x = new(k, v)
        if k not in gain:
            gain[k] = 10 ** (np.mean([loud(two(old(k, i)), win) - loud(two(new(k, i)), win) for i in range(3)]) / 20)
        return (x * gain[k]).astype("f4")
    return f


class _Loud:
    """Noise keeps its level per hertz at a higher sample rate."""
    def __init__(self, R, g): self.R, self.g = R, g
    def __getattr__(self, k): return getattr(self.R, k)
    def normal(self, *a, size=None): return self.R.normal(*a, size=size) * self.g


def clean(folder, *names, over=4):
    """A second copy of a Source module that runs at 4x the sample rate, so its distortion cannot alias."""
    mods, every = source(folder, *names)
    for m in every:
        if hasattr(m, "S"): m.S = over * S
        if hasattr(m, "sin"): m.sin = lambda p: np.sin(2 * np.pi * p)
        if hasattr(m, "rn"): m.rn = lambda seed: _Loud(np.random.default_rng(int(round(seed))), over ** .5)
    def at(module, name):
        f = getattr(mods[names.index(module)], name); memo = {}
        def g(*a):
            if a not in memo: memo[a] = ss.resample_poly(np.asarray(f(*a), "f8"), 1, over, axis=0).astype("f4")
            return memo[a]
        return g
    return at


def drive(x, over=4):
    """tanh at 4x the sample rate."""
    x = np.asarray(x)
    if x.ndim == 0 or len(x) < 64: return np.tanh(x)
    return ss.resample_poly(np.tanh(ss.resample_poly(x, over, 1, axis=0)), 1, over, axis=0)[:len(x)].astype(x.dtype)


def flat(cents, n): return np.repeat(np.asarray(cents, float)[:, None], n // voices.HOP + 2, 1)


def rate(x, to, frm=S):
    q = Fraction(int(to), int(frm))
    return ss.resample_poly(x, q.numerator, q.denominator, axis=0).astype("f4")


def stand_in(m, name, bus, new, win=.3):
    """Let m.name play as before, but when it adds a sound to `bus`, add new(...) there at the same loudness."""
    old = getattr(m, name)
    def f(*a, **k):
        put = m.add
        def add(b, at, x, *rest, **kw):
            if b == bus:
                y = two(rate(new(*a, **k), m.R)); n = min(len(y), len(x)); y = y[:n].copy()
                e = min(n // 2, 300); y[-e:] *= np.linspace(1, 0, e)[:, None]
                x = y * 10 ** ((loud(two(np.asarray(x)), win) - loud(y, win)) / 20)
            put(b, at, x, *rest, **kw)
        m.add = add
        try: old(*a, **k)
        finally: m.add = put
    setattr(m, name, f)


# kit letters used by the older releases
def drum(k, v=0):
    if k in bright.HITS: x = bright.drum(k, v)
    else:
        name = {"t": "tom", "m": "rim", "g": "ghost", "b": "kick"}[k]; x = kit.hit(name, v)
    return x[:, v % 2] if k == "c" else x          # the players stack two mono crashes into a stereo one


def _go(job):
    folder, part = job
    os.chdir(folder); sys.path.insert(0, str(Path(folder).parents[1])); t = time.time()
    import song
    bright.fresh(); song.part(part)
    return f"{part}  {time.time() - t:.0f} s"


def build(where, only=()):
    where = Path(where).resolve(); out = where / "build/bright"
    for d in ("build", "render"): (out / d).mkdir(parents=True, exist_ok=True)
    os.chdir(out); sys.path.insert(0, str(where)); import song
    if hasattr(song, "setup"): song.setup()
    with get_context("spawn").Pool(int(os.environ.get("WORKERS", 4)), maxtasksperchild=6) as pool:
        for stage in song.PARTS:
            for line in pool.imap_unordered(_go, [(out, p) for p in stage if not only or str(p) in only]): print(line, flush=True)
    x, edges = song.finish()
    assert np.isfinite(x).all() and len(x) == edges[-1]
    x.astype("f4").tofile("premaster.raw"); np.savetxt("edges.txt", edges, "%d")


if __name__ == "__main__":
    build(sys.argv[1], sys.argv[2:])
