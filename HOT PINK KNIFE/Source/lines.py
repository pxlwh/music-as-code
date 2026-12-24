"""HOT PINK KNIFE. A yandere love song, 190 BPM. (step, midi) per syllable, 32 steps to a line of two bars.
Every line is sung from sounds, not spelling: SOUNDS holds the words a dictionary gets wrong or a singer says differently."""
import json; from functools import lru_cache; from pathlib import Path
F = Path(__file__).resolve().parent / "takes.json"; TAKES = json.loads(F.read_text()) if F.exists() else {}
BPM = 190; U = 60 / BPM / 4
SOUNDS = {"bow": "b ow", "a": "ah", "the": "dh ah", "every": "eh v r iy"}
SWEET = dict(glide=.06, scoop=1.2, vib=.3, breath=1.6)
BOLD = dict(glide=.05, scoop=1.4, vib=.35, breath=.8, bright=2.3)
MAD = {**BOLD, "growl": .3}
@lru_cache(None)
def sounds(text): from girl import phones; return " ".join(SOUNDS.get(w) or " ".join(phones(w)) for w in text.split())
def W(text, tune, style):
    *n, _, end = tune.split(); n = [tuple(map(int, q.split(":"))) for q in n]; e = [2 * a for a, _ in n[1:]] + [2 * int(end)]
    t = TAKES.get(text, [0, None]); return text, tuple((2 * a, m, z - 2 * a) for (a, m), z in zip(n, e)), t[1], t[0], style
V = [W("i know what time you go to bed", "0:60 2:60 4:63 6:63 8:65 10:63 12:63 14:60 end 15", SWEET), W("she texted you i said you're dead", "0:61 2:61 4:65 6:65 8:68 10:65 12:63 14:61 end 15", SWEET),
     W("i wore your shirt i kept your key", "0:60 2:63 4:65 6:65 8:68 10:68 12:67 14:65 end 15", SWEET), W("nobody loves you more than me", "0:64 2:64 4:64 6:67 8:67 10:70 12:67 14:64 end 16", SWEET)]
V2 = [W("i know the way you take your tea", "0:60 2:60 4:63 6:65 8:68 10:65 12:63 14:60 end 15", SWEET), W("so save your sugar up for me", "0:61 2:65 4:65 6:68 8:68 10:65 12:63 14:65 end 15", SWEET),
      W("i cut her face from every frame", "0:60 2:63 4:65 6:68 8:68 10:68 12:67 14:65 end 15", SWEET), W("and in your door i carved my name", "0:64 2:64 4:67 6:70 8:67 10:70 12:67 14:64 end 15", SWEET),
      W("don't be scared and don't be shy", "0:65 2:65 4:70 7:68 8:65 10:65 12:70 end 15", SWEET), W("i only bite if you say bye", "0:65 2:68 4:68 6:72 8:70 10:68 12:67 14:65 end 15", BOLD),
      W("you can run but take it slow", "0:65 2:65 4:68 7:68 8:72 10:70 12:68 end 15", BOLD), W("i always know which way you go", "0:67 2:67 4:70 6:72 8:70 10:67 12:70 14:72 end 16", BOLD)]
TICK = W("tick tock tick tock hear me hum", "0:67 2:64 4:67 6:64 8:67 10:70 12:67 end 15", SWEET); TICK2 = W("tick tock tick tock are you home", "0:67 2:64 4:67 6:64 8:67 10:70 12:67 end 15", SWEET)
KNOCK = W("knock knock baby you're not alone", "0:70 2:70 4:67 6:67 8:70 10:70 12:72 14:72 end 16", BOLD); READY = W("ready or not", "0:70 2:67 4:67 6:72 end 12", BOLD); COME = W("here i come", "8:70 10:70 12:72 end 16", BOLD)
NIGHT = "-1:67 0:70 2:67 4:70 6:70 7:67 9:67 10:72 12:70 14:67 end 17"
H = [W("hot pink knife and a cute little bow", "0:65 2:68 4:72 7:70 8:70 10:70 12:68 13:67 14:65 end 16", BOLD), W("cut the lights and away we go", "0:65 2:68 4:70 7:68 8:68 10:70 12:68 14:70 end 16", BOLD),
     W("hot pink knife blow you a kiss", "0:65 2:68 4:72 8:72 10:70 11:70 12:68 end 15", BOLD), W("i bet you've never had a night like this", NIGHT, BOLD),
     W("cross your heart you can never go", "0:65 2:68 4:70 7:68 8:68 10:70 12:68 14:70 end 16", BOLD), W("i bet you've never had a night like this", NIGHT, MAD),
     W("say my name and say it slow", "0:65 2:68 4:70 8:68 10:68 12:68 14:70 end 16", BOLD), W("hot pink heart and your name on the blade", "0:65 2:68 4:72 7:70 8:70 10:70 12:68 13:67 14:65 end 16", MAD),
     W("you're the best mistake i've made", "0:65 2:68 4:70 7:68 8:70 10:68 12:70 end 15", MAD)]
LA = "la la la la la la la"
BR = [W(LA, "0:72 4:68 6:65 8:68 10:72 12:70 14:68 end 16", SWEET), W("she won't call you anymore", "0:61 2:65 4:68 6:65 8:65 10:63 12:61 end 15", SWEET), W(LA, "0:70 4:65 6:61 8:65 10:70 12:68 14:65 end 16", SWEET),
      W("that was me behind the door", "0:64 2:64 4:67 6:67 8:70 10:67 12:64 end 15", SWEET), W("hold my hand and come with me", "0:65 2:65 4:68 7:68 8:72 10:70 12:68 end 15", SWEET), W("you're the only one i see", "0:67 2:67 4:70 6:70 8:72 10:70 12:67 end 15", SWEET)]
TAG = W("hot pink knife", "0:65 2:68 4:65 end 9", SWEET)
#       which line starts at which bar, how loud, wide doubles, harmony, octave
PLAN = [*[(4 + 2 * i, l, .62 + .04 * i, .05 + .05 * i, 0, 0) for i, l in enumerate(V)], (12, TICK, .78, .16, 0, 0), (14, READY, .9, .22, .14, 0), (16, COME, 1.05, .22, 0, 0),
        *[(18 + 2 * i, l, 1.25, .24, .16 if i > 1 else 0, 0) for i, l in enumerate(H[:4])], *[(34 + 2 * i, l, 1.28, .28, .2, .07) for i, l in enumerate((H[0], H[4], H[2], H[5]))],
        *[(42 + 2 * i, l, .8 + .02 * i, .08 + .02 * i, .12 if i in (3, 7) else 0, 0) for i, l in enumerate(V2)], (58, TICK2, .8, .16, 0, 0), (60, KNOCK, .9, .2, .12, 0), (62, READY, .95, .22, .16, 0), (64, COME, 1.08, .24, 0, 0),
        *[(66 + 2 * i, l, 1.28, .26, .18, .05) for i, l in enumerate((H[0], H[6], H[2], H[5]))], *[(86 + 2 * i, l, .6 + .02 * i, .1 + .02 * i, .14 if i in (0, 2, 5) else 0, 0) for i, l in enumerate(BR)],
        (98, TICK, .75, .18, 0, 0), (100, KNOCK, .88, .22, .14, 0), (102, READY, .98, .26, .18, .05), (104, COME, 1.12, .28, .1, 0),
        *[(106 + 2 * i, l, 1.32, .3, .22, .09) for i, l in enumerate((H[0], H[1], H[2], H[3], H[7], H[8], H[2], H[5]))], (124, V[3], .6, .1, 0, 0), (126, TAG, .7, 0, 0, 0)]
notes = lambda ev, up=0: tuple((a * U + 1., m + up, d * U * .96) for a, m, d in ev)
