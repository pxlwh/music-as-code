"""Cuts and transitions on the assembled mix. Places are (section, bar[, length in bars])."""
import numpy as np
from scipy.signal import butter, sosfilt, oaconvolve
from form import S


def ramp(n): return np.linspace(0, 1, n, dtype="f")[:, None]
def band(x, lo, hi): return sosfilt(butter(2, [lo, hi], "bandpass", fs=S, output="sos"), x, axis=0)


class Editor:
    def __init__(self, audio, form):
        self.a, self.form = audio, form

    def span(self, name, bar, bars): return self.a[self.form.at(name, bar):self.form.at(name, bar + bars)]

    def fade(self, y, z, ms):
        n = min(len(y) // 2, ms * 48)
        z[:n] = z[:n] * ramp(n) + y[:n] * (1 - ramp(n))
        z[-n:] = z[-n:] * (1 - ramp(n)) + y[-n:] * ramp(n)
        y[:] = z

    def lift(self, name, bar, bars=1.55):
        """Reversed reverb of what comes next, swelling into it."""
        start = self.form.at(name, bar); x = self.a[start:self.form.at(name, bar + bars)]; z = self.a[start - len(x):start]
        y = band(x[::-1], 420, 5690).astype("f")
        ir = np.random.default_rng(self.form.index[name] + int(bar)).normal(size=(S, 2)).astype("f") * .00368
        self.fade(z, z + oaconvolve(y[:, ::-1], ir, axes=0)[:len(z)] * ramp(len(z)) ** 1.34, 25)

    def skip(self, name, bar, bars, k):
        """Stutter: k slices, every third one reversed."""
        x = self.span(name, bar, bars); a = x.copy(); size = len(x) // k
        for j in range(k):
            w = x[j // 3 * 3 * size:(j // 3 * 3 + 1) * size]; s = a[j * size:(j + 1) * size]
            s[:] = (w[::-1] if j % 3 == 2 else w) * (.99 - .13 * (j % 3)) * (1 - ramp(size) ** 4)
            s[:, j % 2] *= .72
            s[:54] *= ramp(54)
        self.fade(x, a, 3)

    def halo(self, name, bar, bars):
        """Band limited and pulled toward mono."""
        x = self.span(name, bar, bars); w = band(x, 253, 2120)
        self.fade(x, .61 * w + .61 * w.mean(axis=1)[:, None], 75)

    def carry(self, name, bar, bars, times=3):
        """Echo the end of one section over the start of the next."""
        x = self.span(name, bar, bars); h = self.form.at(name, bar + bars); w = band(x, 589, 4950)
        for i in range(times):
            j = h + i * len(x)
            self.a[j:j + len(x)] += (w[:, ::-1] if i % 2 == 0 else w) * (.44 * .49 ** i) * np.maximum(0, np.sin(ramp(len(x)) * np.pi)) ** .46

    def rides(self):
        for i, s in enumerate(self.form.sections):
            x = self.a[self.form.cue[i]:self.form.cue[i + 1]]
            x *= np.interp(np.linspace(0, 32, len(x)), *zip(*s.ride))[:, None]
