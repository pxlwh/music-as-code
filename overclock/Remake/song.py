"""overclock on the shared engine. Score, arrangement and edits come from ../Source, which runs at 44.1 kHz.

The voices need Flite: either an FFmpeg built with it, or the flite command (set FLITE to its path).
"""
import os, re, subprocess as sp
from pathlib import Path
import numpy as np
from port import *
from voices import tm, sin, ease, phase, synth, hp, bp, lp, move, width, clip, noise, pan

SRC = Path(__file__).resolve().parent.parent / "Source"
ALBUM = "overclock"
TITLES = ("overclock",)
MASTER = {"lufs": (-9.9, -9.9), "levelling": (.28, .28), "width": 1.05, "floor": -8, "tone": [(1400, 1.2, -.7, -.7), (2800, 1.4, -1.3, -1.3)]}
PARTS = [("voice", "chords", "score", "bass", "kit"), ("space",)]
R = np.random.default_rng(175)


def setup():
    if not Path("synth.so").exists():
        sp.check_call(["g++", "-std=c++17", "-fPIC", "-shared", "-O3", "-ffast-math", str(SRC / "synth.cpp"), "-o", "synth.so"])


class Speech:
    """Stands in for subprocess inside voice.py when FFmpeg cannot speak."""
    def check_output(self, cmd):
        if b" flite " in sp.run(["ffmpeg", "-hide_banner", "-filters"], capture_output=True).stdout: return sp.check_output(cmd)
        text = Path(re.search(r"textfile=(.*?):voice", " ".join(cmd))[1]); wav = text.with_suffix(".wav")
        sp.check_call([os.environ.get("FLITE", "flite"), "-voice", "slt", "-f", str(text), "-o", str(wav)])
        return sp.check_output(["ffmpeg", "-v", "error", "-i", str(wav), "-ar", "44100", "-ac", "1", "-f", "f32le", "-"])


def like(new, old, win=.08):
    memo = {}
    def f(*a):
        x = rate(new(*a), 44100)
        if a not in memo: memo[a] = loud(two(old(*a)), win)
        return x * 10 ** ((memo[a] - loud(x, win)) / 20)
    return f


def drums(m):
    def top(k):
        return (kit.hat_hit(R, .9, R.uniform(0, .04)), kit.hat_hit(R, .9, R.uniform(.45, .8)), kit.hit("shaker", int(R.integers(4))),
                kit.ride_hit(R, .85, 0, 1.0))[k]
    m.snare = like(lambda k: kit.hit("snare", k), m.snare); m.clap = like(lambda k: kit.hit("clap", k), m.clap)
    m.top = like(top, m.top); m.tom = like(lambda n: kit.hit("tom", 3 if n > 53 else 2 if n > 51 else 1 if n > 48 else 0), m.tom)


def lead(m):
    def f(at, n, d, velocity, slide, openness, flavor):
        t = tm(d * m.U + .26); g = np.random.default_rng(int(at * 100)); hold = d * m.U
        vib = ease((t - .10) / .17) * sin(5.56 * t + .17)
        h = voices.hz(n) * 2 ** ((slide * np.exp(-t / .03) + .093 * vib + .14 * np.exp(-t / .011)) / 12); level = 1 - .016 * max(n - 67, 0)
        fc = (890 + openness * (2220 + 5320 * np.exp(-t / .121) + 540 * sin(3.33 * t))) * level
        core = synth(h, flat([0, 0, -1200, -1204], len(t)), [0, 0, -.2, .2], [.6, .45, .4, .35], np.array([.5, .1, 0, .3]), fc, .9, .8, [0, 1, 1, 0], .4 + .06 * sin(.6 * t))
        c = [-9, 9, -16, 16, -26, 26, 1204, 1195]
        side = synth(h, flat(c, len(t)), [-.5, .5, .8, -.8, .97, -.97, .6, -.6], [.36, .36, .33, .33, .28, .28, .1, .1], g, fc * 1.2, .9, .8)
        p = phase(h)
        x = core + (1.25, 1.0, 1.15)[flavor] * hp(side, 260) + pan(.5 * sin(p) + .3 * sin(.5 * p), 0)
        x += (.3, .55, .4)[flavor] * move(x, 850 + 500 * openness + 200 * vib, 2.2, 1)
        x += bp(noise(g, len(t), 2), 3400, 9500) * (.05 * np.exp(-t / .057))[:, None]
        e = ease(t / .005) * (.79 + .21 * np.exp(-t / .083)) * np.exp(-np.maximum(t - hold, 0) / .045) * clip((t[-1] - t) / .01)
        return width(hp(x, 145), 1.2, 220) * e[:, None]
    stand_in(m, "play_lead", "lead", f, .2)


def stacks(m):
    def f(at, d, ns, v, opening, spread, soft=False):
        t = tm(d * m.U + (.74 if soft else .235)); g = np.random.default_rng(int(at * 100) + soft); hold = d * m.U; x = np.zeros((len(t), 2))
        fc = 640 + opening * 1430 + 324 * sin(.41 * t) if soft else 936 + opening * (2870 + 4610 * np.exp(-t / .128))
        for k, n in enumerate(ns):
            h = voices.hz(n) * (1 + .0025 * sin(.56 * t + g.random()) + .011 * np.exp(-t / .014))
            c = [0, -8, 8, -15, 15, -24, 24, 1203]
            x += (.65 if k == 0 else .92) * synth(h, flat(c, len(t)), [0, -.6, .6, .85, -.85, -.98, .98, 0], [.45, .4, .4, .36, .36, .3 * spread + .1, .3 * spread + .1, .14], g, fc, .9, .7)
        a, r = (.127, .147) if soft else (.0076, .041)
        return width(hp(x, 155 if soft else 191), 1.15, 220) * (ease(t / a) * (.75 + .25 * np.exp(-t / .15)) * np.exp(-np.maximum(t - hold, 0) / r) * clip((t[-1] - t) / .01))[:, None]
    for bus in ("saws", "pad"): stand_in(m, "chordstack", bus, f)


def part(name):
    setup(); (m,), every = source(SRC, name)
    swap(every, sat=drive)
    if name == "voice": m.sp = Speech(); m.seed(4); m.robot()
    if name == "chords": stacks(m); m.seed(3); m.rave()
    if name == "score": lead(m); m.seed(1); m.leads()
    if name == "bass": m.run()
    if name == "kit": drums(m); m.main()
    if name == "space": m.seed(5); m.run()


def finish():
    (m,), every = source(SRC, "mixdown"); swap(every, sat=drive)
    x = rate(m.premix(), S, 44100)[:180 * S]
    return x, [0, len(x)]
