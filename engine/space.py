"""space(x, seconds) is a room for any stereo sound. The loop at the bottom of a song's mix sends to it."""
import ctypes as ct, os, subprocess as sp
from functools import lru_cache
from pathlib import Path
import numpy as np
from voices import S, hp, lp

HERE = Path(__file__).resolve().parent


@lru_cache(None)
def _lib():
    src, lib = HERE / "space.cpp", HERE / "build/space.so"
    if not lib.exists() or lib.stat().st_mtime < src.stat().st_mtime:
        lib.parent.mkdir(exist_ok=True); tmp = lib.with_suffix(f".{os.getpid()}")
        sp.check_call(["g++", "-O3", "-march=native", "-ffast-math", "-shared", "-fPIC", str(src), "-o", str(tmp)]); os.replace(tmp, lib)
    f = ct.CDLL(str(lib)).space; F = np.ctypeslib.ndpointer("f4", flags="C"); n, r = ct.c_int, ct.c_float
    f.argtypes = [F, F, n, n, r, F, r, r, n]; f.restype = None
    return f


def _run(x, size, times, early, drift, seed):
    x = np.ascontiguousarray(x, "f4"); y = np.empty_like(x)
    _lib()(x, y, len(x), S, size, np.array(times, "f4"), early, drift, seed); return y


@lru_cache(None)
def _level(*a):
    """Gain that gives a click a tail of energy 1, so rooms can be swapped without touching the fader."""
    x = np.zeros((int(S * (a[1][1] * 1.2 + .5)), 2), "f4"); x[0] = 1
    y = _run(x, *a); return 1 / np.sqrt((y ** 2).sum() / 2)


def space(x, seconds, size=1., bass=1.15, air=.45, lo=200, hi=9000, pre=.02, early=.5, drift=9., seed=1):
    """seconds: time to fall 60 dB in the mids. bass and air multiply it for the lows and highs."""
    a = (size, (seconds * bass, seconds, seconds * air), early, drift, seed); n = int(pre * S)
    y = _run(np.pad(hp(lp(x, hi), lo).astype("f4"), ((n, 0), (0, 0)))[:len(x)], *a)
    return y * _level(*a)
