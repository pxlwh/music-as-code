"""Plays one 32-bar section of a song with a given bank of sounds."""
from math import pi
import numpy as np
from classic import S, tm, hz, sin, saw, ph, clip, sat, fil, hp, bp, rms, gate, pan, rn, env

KICKS = {"half": [[0, 6, 11], [0, 3, 10, 14], [0, 7, 11], [0, 3, 6, 13]],
         "liquid": [[0, 10], [0, 10, 13], [0, 7, 10], [0, 3, 10]],
         "two": [[0, 10], [0, 7, 10], [0, 10], [0, 3, 10]],
         "roll": [[0, 10], [0, 7, 10], [0, 10, 13], [0, 3, 10]],
         "wild": [[0, 10, 11.5], [0, 3, 10], [0, 7, 10, 14], [0, 6, 10]]}
BREAKS = ["K.h.S..ghhK.S.h.", "KhhgS.hgghK.S.hg", "K.h.S.hKhhK.Sghg", "K.hgShhgg.KhShhg",
          "KhhgShhKggKhShgg", "KghKSghgghKgSghh", "KhgSSgKggSKgShKg", "KhhgShhKg.KSghSg"]
SLICES = {"K": [0, 10, 16, 26, 34, 48], "S": [4, 12, 20, 28, 36, 44], "g": [3, 7, 8, 15, 27, 35], "h": [1, 2, 6, 9, 13, 21, 24]}
BREAK_LEVEL = {"roll": .39, "half": .18, "ghost": .29, "floor": .18, "two": .24, "liquid": .36, "flight": .55, "scatter": .633}


class Player:
    def __init__(self, song, bank, num):
        self.song, self.bank, self.num = song, bank, num
        bank.fresh()
        self.sec = song.form.sections[num]; self.r = rn(song.SEED + num)
        self.u = self.sec.seconds * S / 512; self.N = round(S * (self.sec.seconds + 6))
        self.a = {k: np.zeros((self.N, 2), "f") for k in "kit break sub top chord arp sky fx".split()}
        self.pump = np.zeros(self.N, "f")

    def put(self, k, j, x, v=1, p=0, d=None, fade=.009, shift=0):
        n = max(0, round(j * self.u + shift * S)); L = min(len(x), self.N - n)
        if d is not None: L = min(L, round(d * self.u))
        if L < 2: return
        z = x[:L]
        if z.ndim == 1: z = pan(z, p)
        elif p: z = z * np.sqrt([1 - p, 1 + p])
        z = (z * v).astype("f")
        if d is not None:
            w = min(L // 2, round(fade * S)); z[-w:] *= np.linspace(1, 0, w)[:, None]
        self.a[k][n:n + L] += z

    def trig(self, j, v):
        t = tm(.178); y = clip(t / .004) * (.5 + .5 * np.cos(pi * clip((t - .035) / .143))) * min(v * 1.22, 1)
        n = max(0, round(j * self.u) - 192); a = self.pump[n:n + len(y)]; np.maximum(a, y[:len(a)], out=a)

    def sweep(self, j, d, V, down=False):
        t = tm(self.u * d / S); a = t / t[-1]; z = self.r.normal(size=(len(t), 2))
        x = bp(z, 530, 2360) * 1.2 * (1 - a[:, None]) + bp(z, 3100, 14300) * a[:, None] ** 2
        x *= ((.047 + .95 * a ** 2) * clip(a / .11) * clip((1 - a) / .026))[:, None]
        self.put("fx", j, x[::-1] if down else x, V)

    def rhythm(self, j, i, mode, lim, v):
        R, n, z, bank = self.r, self.num, i % 4, self.bank
        if mode in ("air", "out"): return
        wild = mode in ("flight", "scatter")

        def hit(h, k, w, p=0, ix=0, dt=0):
            if h < lim: self.put("kit", j + h, bank.drum(k, ix), w * v, p, shift=dt)

        def kick(h, w):
            if h < lim: hit(h, "k", w); self.trig(j + h, w)

        def snare(h, w):
            if h >= lim: return
            hit(h, "r" if self.sec.part else "s", w, -.064, 1, .0012)
            hit(h, "l", w * .33, .12, 2, .007)
            self.trig(j + h, w * .41)

        if mode == "half":
            for h in KICKS["half"][z]: kick(h, .94 if h == 0 else .74)
            snare(8, .92); hit(8, "o", .19, .21, 1, .002)
        elif mode in ("floor", "build"):
            for h in (0, 4, 8, 12):
                kick(h, .94 if mode == "floor" else .81)
                hit(h + 2, "o", .296, .21, 1, .002)
            if mode == "floor" or i < 6: snare(4, .68); snare(12, .72)
        elif mode != "ghost":
            for h in KICKS["wild" if wild else mode][z]: kick(h, .95 if h == 0 else .84 if h == 10 else .72)
            for h in [4, 11, 14] if wild and z == 1 else [4, 12]: snare(h, .807 if h in (4, 12) else .62)
        if mode != "ghost":
            for h in range(0, lim, 2):
                hit(h, "w" if i >= 4 and mode not in ("half", "two") else "h", R.uniform(.123, .179), -.37, R.integers(3), .001)
                if h % 4 == 2 and mode in ("flight", "liquid", "roll"): hit(h, "o", .17, .31, 0, .003)
                if mode not in ("half", "two") and R.random() < .62: hit(h + 1, "h", R.uniform(.052, .115), .37, R.integers(3), .005)
        if mode == "build":
            if i >= 3:
                step = [4, 2, 1, .5, .33333333][i - 3]
                for h in np.arange(0, lim - .01, step):
                    self.put("break", j + h, bank.piece(1, 4, int((i - 3) * 2 + h * .2 - 6)), v * (.22 + .077 * (i - 3) + .005 * h),
                             .37 * sin(h / 4), step * .98, .002)
            return
        take = (n + i // 4) % 3; pat = BREAKS[(4 if wild else 0) + (z + n) % 4]; gain = BREAK_LEVEL[mode]

        def cut(h, k, pitch, amp, d, p, rev=False):
            self.put("break", j + h, bank.piece(take, int(k), pitch, rev), gain * v * amp, p, d, .0015, .003 if h % 2 == 1 else 0)
        h = 0
        while h < lim:
            c = pat[h]
            if c == ".": h += 1; continue
            if z == 3 and h == 12 and lim == 16 and mode not in ("half", "ghost"):
                m = R.choice([5, 6, 8, 12] if wild else [3, 4, 6])
                for l in range(m): cut(12 + 4 * l / m, [4, 7, 20, 10][l % 4], int(-2 + 11 * l / m), 1.09 - .28 * l / m, 3.93 / m, .45 * sin(l / m))
                break
            if wild and h + 2 <= lim and R.random() < (.263 if mode == "scatter" else .126):
                m = int(R.choice([3, 4, 6])); src = R.choice([4, 7, 12, 36, 44])
                for l in range(m): cut(h + 2 * l / m, src, int(1 + l * 7 / m), .99 - .47 * l / m, 1.97 / m, .49 * sin(l / m), l == m - 1 and i % 3 == 0)
                h += 2; continue
            cut(h, R.choice(SLICES[c]), int(R.choice([0, 1, 2, 2, 3]) if not wild else R.choice([-3, 0, 2, 3, 4])), .83 if c in "KS" else .71,
                .985, R.uniform(-.21, .22), wild and R.random() < .07)
            h += 1

    def bass(self, j, r, typ, i, V):
        if typ == "-": return
        if typ == "o":
            for h in (2, 6, 10, 14): self.put("sub", j + h, self.bank.pulse(r, 1.92 * self.u / S), V * 1.26)
            return
        pat = [(0, 15.98, 0)] if typ == "s" else [[(0, 9.84, 0), (10, 5.91, 0)], [(0, 6.76, 0), (7, 2.77, 12), (10, 3.61, 0), (14, 1.92, 7)],
                                                 [(0, 2.84, 0), (3, 6.77, 0), (10, 5.88, 0)], [(0, 5.75, 0), (6, 3.74, 7), (10, 2.7, 0), (13, 2.86, 12)]][i % 4]
        if typ == "l" and i % 2 == 0: pat = [(0, 14.71, 0)]
        for h, d, off in pat:
            self.put("sub", j + h, self.bank.low(r + off, {"s": 0, "l": 1, "r": 1 + (i % 4 == 3)}[typ]), V * (.79 if off else 1), 0, d, .019)

    def group(self, g):
        seq, dr, ba, inst, line, end, V = self.sec.rows[g]; P = g * 128; R = self.r; bank = self.bank
        if "!" in inst:
            t = tm(1.6); self.put("fx", P, sin(ph(44 + 136 * np.exp(-t / .049))) * env(t, .002, .301), 1.21 * V)
            self.put("fx", P, bank.crash(), V)
            self.sweep(P, 18, .612 * V, True)
        if "+" in inst: self.sweep(P + 96, 16 + end - .21, .91 * V)
        for i, name in enumerate(seq):
            j = P + i * 16; lim = 16 if i < 7 else end; r, notes = self.song.CHORDS[name]
            self.rhythm(j, i, dr, lim, V)
            self.bass(j, r, ba, i, V)
            for style in inst:
                if style in "wuhkr":
                    strikes = {"w": [(0, 16.05)], "u": [(0, 5.67), (6, 3.68), (10, 5.74)] if i % 2 == 0 else [(0, 9.68), (10, 3.64)], "h": [(0, 15.46)],
                               "k": [(0, 13.71)], "r": [(0, 5.6), (10, 4.6)] if i % 2 == 0 else [(3, 6.21), (12, 3.22)]}[style]
                    for h, d in strikes:
                        if h >= lim: continue
                        for idx, n in enumerate(notes[0:4] if style != "h" else notes[1:]):
                            sound = bank.key(n, int(style == "r")) if style in "kr" else bank.light(n + 12 * (style == "h"), style)
                            release = {"w": 5.6, "k": 8, "r": 3, "h": 5, "u": .34}[style]
                            level = {"w": .395, "u": .431, "k": .446, "r": .433, "h": .244}[style]
                            self.put("sky" if style in "wh" else "chord", j + h + idx * (.133 if style in "kr" else .001), sound,
                                     level * V * R.uniform(.91, 1.04), (-1) ** idx * .43, d + release, min(.31, .063 * release))
                if style in "ajv":
                    step = {"v": 4, "a": 1, "j": 2}[style]
                    for h in range(0, lim, step):
                        k = (j + h) // step; u = [0, 2, 4, 3, 1, 2, 0, 4, 3, 2, 0, 1, 4, 2, 3, 1][(k + g * 3) % 16]
                        n = notes[u] + (12 if style != "a" or k % 6 == 2 else 0)
                        y = bank.ping(n) if style == "v" else bank.light(n, "s" if style == "a" else "p")
                        self.put("arp", j + h, y, V * (.61 if h % 4 == 0 else .41), .7 * sin(k / 13), step + 1.5, .039)
            for z, (off, n, d) in enumerate(self.song.phrase(line[0], i)):
                if off >= lim: continue
                for l, voice in enumerate(line[1:]):
                    touch = 1 if z == 0 and i % 2 == 0 else 2 if z == 1 and d >= 5 else 0
                    x = bank.key(n, 0 if voice == "m" else 1) if voice in "me" else bank.light(n, voice, touch if voice in "lv" else 0)
                    rel = {"m": 9, "e": 6, "p": 3.4, "v": .83, "l": .64}[voice]; gain = {"m": 1.17, "e": 1.06, "p": 1.03, "v": 1.08, "l": 1.088}[voice]
                    self.put("top", j + off, x, V * gain * (.78 if len(line) > 2 else 1) * R.uniform(.93, 1.045) * (.87 if d <= 2 else 1),
                             -.066 + l * .27, d * .95 + rel, min(.34, .069 * rel), .003 * R.random())
            if i == 7 and end < 16:
                n = round((j + end) * self.u); L = round(.028 * S)
                for bus in ("kit", "sub", "break", "chord", "arp"):
                    self.a[bus][n:n + L] *= np.linspace(1, 0, L)[:, None]; self.a[bus][n + L:] = 0
                for l, note in enumerate([84, 79, 83, 81, 79, 76] if self.sec.part else [76, 79, 81, 83, 79, 84]):
                    self.put("fx", j + end + l * (16 - end) / 7, bank.ping(note), .53, .53 * sin(l / 6))

    def echo(self, y, d, g):
        z = bp(y, 425, 5250); out = y.copy()
        for j, w in enumerate([.241, .161, .098, .056]):
            n = round(self.u * d * (j + 1))
            out[n:] += z[:-n, ::-1] * np.array([w * g, .28 * w * g] if j % 2 == 0 else [.28 * w * g, w * g], dtype="f")
        return out

    def mix(self):
        a, R, duck, room = self.a, self.r, self.pump[:, None], self.bank.room
        D = sat(1.39 * a["kit"]) * .765 + bp(sat(1.32 * a["break"]), 91, 14200) * .583
        for bar, bars in self.sec.thin:
            q = slice(round(bar * 16 * self.u), round(bar * 16 * self.u) + round(bars * 16 * self.u))
            D[q] = bp(D[q], 337, 3700)
        D += .113 * room(D, .522, 440, 8210, .007, 202)
        B = hp(a["sub"], 22) * .482 * (1 - .82 * duck)
        L = self.echo(hp(sat(a["top"] * 1.28), 138) * .331, 3, 1.08)
        C = hp(sat(a["chord"] * 1.156), 130) * .353
        A = self.echo(a["arp"] * .258, 3, .82)
        H = hp(a["sky"], 194) * .277
        F = a["fx"] * .229
        W = room(.41 * L + .237 * C + .353 * A + .5 * H + .247 * F, 4.52, 319, 6500, .028, 307)
        mix = D + B + L * (1 - .245 * duck) + C * (1 - .51 * duck) + (H + A + W + F) * (1 - .34 * duck)
        noise = R.normal(size=mix.shape).astype("f")
        air = bp(noise, 380, 1150) * .061 + bp(noise, 2400, 7200) * .011
        for j in R.integers(0, self.N - 11520, 134):
            t = tm(.042); x = sin(t * R.uniform(850, 4280)) * env(t, .0003, R.uniform(.0014, .01))
            air[j:j + len(t)] += pan(x, R.uniform(-.98, .98)) * R.uniform(.007, .048)
        air[:S] *= np.linspace(0, 1, S)[:, None]
        mix += air * self.sec.air
        mix[-2 * S:] *= np.linspace(1, 0, 2 * S)[:, None]
        self.stems = dict(drums=D, bass=B, lead=L, chords=C, arp=A, sky=H, wet=W)
        return mix

    def play(self):
        for g in range(4): self.group(g)
        return self.mix()
