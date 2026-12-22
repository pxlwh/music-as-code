"""UPLINK / DOWNLINK for the shared engine. Same notes, beats and arrangement as ../Source.

A section is 32 bars. Its rows are 8 bars each: harmony, beat, bass, layers, tune+voices, last-bar cut, level.
Every edit below is placed by section name and bar.
"""
from form import Form, Section

SEED = 10173
ALBUM = "UPLINK / DOWNLINK"
TITLES = ("UPLINK", "DOWNLINK")
# a value for each track; tone is Hz, Q, then dB for each
MASTER = {"lufs": (-10.7, -10.9), "levelling": (.28, .26), "width": 1.15, "tone": []}
form = Form([
    Section("signal", 0, 44, [
        ('ffccggaa', 'air', '-', 'wv', 'Ap', 16, 0.9),
        ('ffccggaa', 'ghost', 's', 'wrj', 'Be', 16, 0.85),
        ('ddaaFFgg', 'two', 'l', 'ar!', 'Cp', 16, 0.94),
        ('ffggeexx', 'build', 'o', 'wja+', 'Dv', 10, 0.94),
    ], thin=((8, 8),), air=0.76,
       ride=[(0, 0.74), (6, 0.83), (8, 0.86), (15.75, 0.81), (16, 0.97), (31.6, 0.9), (31.9, 0.63), (32, 1)]),
    Section("pulse", 0, 44, [
        ('ffccggaa', 'floor', 'o', 'uaw!', 'Al', 16, 1),
        ('ffccggaa', 'roll', 'o', 'ujh', 'Bl', 14, 0.96),
        ('aacFddgg', 'roll', 'r', 'wka!', 'El', 16, 1),
        ('ddffGGxx', 'flight', 'r', 'uaj+', 'Fv', 8, 0.97),
    ], thin=(), air=0.24,
       ride=[(0, 1), (16, 1.04), (24, 1), (31.44, 0.91), (31.76, 0.59), (32, 0.82)]),
    Section("halftime", 0, 44, [
        ('aaffccgg', 'half', 's', 'wkr!', 'Gm', 16, 0.86),
        ('ddffaaee', 'air', '-', 'wvh', 'He', 16, 0.85),
        ('ffcceegg', 'ghost', 's', 'krj', 'Ap', 16, 0.88),
        ('ddaaffgx', 'build', 'o', 'wua+', 'Cl', 9, 0.99),
    ], thin=((16, 8),), air=0.76,
       ride=[(0, 0.9), (8, 0.81), (16, 0.74), (23, 0.87), (24, 0.94), (31.55, 0.92), (31.73, 0.51), (32, 1)]),
    Section("ascent", 0, 44, [
        ('ffccggaa', 'flight', 'r', 'uaw!', 'Alp', 16, 1),
        ('ffccggaa', 'floor', 'o', 'ujh', 'Bl', 16, 1),
        ('aacFddgg', 'flight', 'r', 'wuj!', 'El', 12, 1),
        ('ddffggaa', 'roll', 'l', 'wrv', 'Iv', 16, 0.91),
    ], thin=(), air=0.24,
       ride=[(0, 1.06), (16, 1), (24, 0.96), (32, 0.89)]),
    Section("reply", 1, 44, [
        ('aaffddgg', 'two', 's', 'wr', 'Je', 16, 0.88),
        ('aaffddgg', 'liquid', 'l', 'wrh!', 'Km', 16, 0.96),
        ('fccGddaa', 'liquid', 'l', 'vra', 'Le', 14, 0.97),
        ('ddffaaxx', 'scatter', 'r', 'wkj+', 'Hv', 10, 0.93),
    ], thin=(), air=0.76,
       ride=[(0, 0.89), (6, 0.86), (8, 1), (24, 0.98), (31.65, 0.73), (32, 1)]),
    Section("fragments", 1, 46, [
        ('ffggaaee', 'liquid', 'l', 'wra!', 'Mv', 16, 0.96),
        ('ddffggee', 'scatter', 'l', 'vkh', 'Np', 16, 0.92),
        ('aaffddgg', 'flight', 'r', 'wj!', 'Jm', 14, 0.98),
        ('ffccggaa', 'scatter', 'r', 'urh+', 'Bp', 6, 0.94),
    ], thin=(), air=0.24,
       ride=[(0, 1), (16, 1.03), (28, 1), (31.33, 0.89), (31.61, 0.54), (32, 0.78)]),
    Section("clearing", 1, 46, [
        ('ddffaaxx', 'air', '-', 'wkv', 'He', 16, 0.84),
        ('aaggffdd', 'half', 's', 'rw', 'Ov', 16, 0.87),
        ('ffccggaa', 'liquid', 'l', 'wra!', 'Am', 16, 0.98),
        ('aaffddgg', 'flight', 'r', 'wuh+', 'Jv', 10, 0.99),
    ], thin=(), air=0.76,
       ride=[(0, 0.78), (6, 0.77), (8, 0.86), (15.8, 0.86), (16, 0.999), (31.55, 0.99), (31.7, 0.61), (32, 1)]),
    Section("return", 1, 48, [
        ('ffccggaa', 'flight', 'r', 'awuk!', 'Al', 16, 0.98),
        ('aaffddgg', 'liquid', 'l', 'wkr', 'Jp', 16, 0.97),
        ('ddffGGaa', 'two', 's', 'wv', 'Qm', 16, 0.86),
        ('ffccggaa', 'out', '-', 'kr', 'Re', 16, 0.81),
    ], thin=(), air=0.76,
       ride=[(0, 1.03), (8, 0.975), (16, 0.91), (24, 0.84), (28, 0.78), (31, 0.44), (32, 0)]),
])

CHORDS = {
'f':(29,[53,57,60,64,67]), 'a':(33,[52,57,60,64,71]),'c':(36,[52,55,59,62,67]),
'g':(31,[50,55,59,62,69]),'d':(26,[53,57,60,62,64]),'e':(28,[52,55,59,62,67]),
'x':(28,[52,56,59,62,64]),'F':(33,[53,57,60,65,69]),'G':(35,[50,55,59,62,67])}
KEYS = dict(zip('cdefgabCDEFGABXYZW#',[60,62,64,65,67,69,71,72,74,76,77,79,81,83,84,86,88,55,68]))
# pitch letters run from middle C to the high E. A dash ties the preceding step.
# pitch letters run from middle C to the high E. A dash ties the preceding step.
TUNES = {
'A':'''e--g--a-b--g--C- ----..g-a--.e--- g---.e--d--.c--- ..e-g---b---.C-- D--b--g-a--g--d- ----..b-g--.d--- e--g--a-b--g--C- ------b-a---....''',
'B':'''E-----C-.a--g--- ..a-C--.E---G--- D--E--D-b---g--- e---....d-e-g--- b-----D-.G--E--- D--b--a-g---..b- C---..E-b--.a--- ----..e-g-a-C---''',
'C':'''d--f--a-C--a--e- ----..d-f---a--- e--a--C-E--C--a- g-------..e-a--- f---a---C---E--- G--E--C-a---g--- D--b--g-d--g--b- D---.E--b---....''',
'D':'''a--C--E-a---.g-- a-C-E-G-A---E-C- b--D--G-b---.a-- b-D-G-A-B---G-D- g--b--E-g---.e-- g-b-D-E-G-E-D-b- #--b--D-E--D--b- #---b---E-......''',
'E':'''A------.G---E--- C--E--C-b---a--- G-----E-D--.C--- a---C---E---G--- F--E--D-C---a--- d---f---a---C--- b-----D-G---D--- b--a--g-d---....''',
'F':'''D--a--D-F---E-D- a--C--D-f---a--- C--a--C-E---G-E- C--a--g-f---e--- g-b-D-G-b-D-G-B- A---G---D---b--- #--b--D-E--D--b- #---e---........''',
'G':'''e---..a-b---C--- ....b---g---e--- a------.C---E--- G---E---..C--a-- g---..e-d---c--- ....d-e-g---b--- a---..g-d---W--- ....W---d-------''',
'H':'''a---..f-.d--e--- ----..a-C---D--- C---..a-g---f--- e---....g---a--- C--b--a-e---.c-- ....e-g-a---C--- b-----g-d---e--- ----..e-b---....''',
'I':'''D---..C-a---f--- d---a---C---a--- g--a--C-E---C--- a-------.e--g--- b---D---G---D--- b---..g-a---b--- C-----b-a---e--- ----............''',
'J':'''C--g--b-a--g--e- ----..g-b---a--- C---.e--g--.a--- ....e---c---d--- f--a--C-e--d--a- ----..d-f---e--- d---.W--b--.a--- g---..e-d---....''',
'K':'''E---C---b---a--- g---..e-a---b--- C-----a-e---f--- ..g-a---C---E--- D---a---f---d--- e---..f-a---C--- b-----g-e---d--- W---..b-g---....''',
'L':'''a--.e-g-C---a--- e--g--b-D---E--- g---..e-d---c--- ..d-g---a---b--- C-----a-f---e--- d---.e--f---a--- e---a---C---b--- a-------........''',
'M':'''a--g--e-C----.a- f---.g--a--.e--- d---..g-b---D--- G--E--D-b---g--- e--g--a-b--g--C- ----..a-g--.e--- b-----g-e---d--- W---..e-g--.b---''',
'N':'''f--a--C-e--d--a- ----..f-e---d--- c---.e--g--.a--- ....g---e---c--- d---.g--b--.D--- ..C-b---g---e--- d--.W---e--.g--- b-------....g---''',
'O':'''C-----b-a---e--- ....e---g---a--- b--g--d-W---d--- ....g---a---b--- a--e--C-g--a--e- ----..a-g---e--- d---f---a---C--- D-------....a---''',
'Q':'''f---..a-C---D--- e---....d------- a---..e-c---a--- C---.a--g---e--- d---W---b---g--- e---....d------- c---e---a------- ....b---a-------''',
'R':'''e--g--a-b--g--C- ----....a---g--- e-------....d--- c-------........ d---..g-b---a--- g-------..d----- e---a----------- ................'''}


def phrase(k, i):
    """Notes of bar i as [step, pitch, length]; a last note ties into the next bar."""
    bars = TUNES[k].split(); out = []
    assert len(bars[i]) == 16, (k, i)
    for j, n in enumerate(bars[i]):
        if n in KEYS: out.append([j, KEYS[n], 1])
        elif n == "-":
            if out: out[-1][2] += 1
        else: assert n == "."
    if out and i < 7: out[-1][2] += len(bars[i + 1]) - len(bars[i + 1].lstrip("-"))
    return out


LIFTS = [("signal", 8), ("signal", 16), ("pulse", 0), ("pulse", 16), ("halftime", 0), ("halftime", 16), ("ascent", 0), ("ascent", 16), ("reply", 0), ("reply", 8), ("fragments", 0), ("clearing", 0), ("clearing", 16), ("return", 0), ("return", 24)]
SKIPS = [("signal", 22.75, 0.25, 4), ("pulse", 15.5, 0.35, 4), ("pulse", 30.5, 0.5, 7), ("halftime", 19.75, 0.25, 3), ("ascent", 14.75, 0.25, 4), ("ascent", 23.5, 0.28, 4), ("reply", 6.5, 0.5, 5), ("reply", 19.75, 0.25, 5), ("reply", 27.5, 0.5, 7), ("fragments", 6.5, 0.5, 5), ("fragments", 12.25, 0.75, 9), ("fragments", 23.75, 0.25, 5), ("fragments", 28, 0.5, 6), ("clearing", 22.5, 0.5, 5), ("clearing", 30.75, 0.25, 5), ("return", 7.5, 0.5, 6), ("return", 13.75, 0.25, 4)]
HALOS = [("signal", 14.75, 1.2), ("pulse", 14.75, 1.16), ("halftime", 22.5, 1.41), ("ascent", 30.75, 1.13), ("reply", 6.75, 1.11), ("fragments", 14.5, 1.3), ("clearing", 13.5, 2.37), ("return", 22.5, 1.42)]


def edit(e):
    for place in LIFTS: e.lift(*place)
    for place in SKIPS: e.skip(*place)
    for place in HALOS: e.halo(*place)
    e.carry("ascent", 31, 1)
    e.rides()
