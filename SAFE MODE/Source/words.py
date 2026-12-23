"""SAFE MODE. One line is two bars. Each syllable is step:pitch, 32 steps to a line, and the last number is where the line lets go."""
VOICING = dict(D=(38, [57, 60, 62, 65]), B=(34, [58, 62, 65, 67]), F=(29, [57, 60, 65, 67]), C=(36, [55, 60, 64, 67]), G=(31, [58, 62, 65, 67]), A=(33, [57, 61, 64, 67]))
def L(text, tune, end, spell=None):
    on = [tuple(map(int, s.split(":"))) for s in tune.split()]; stop = [a for a, _ in on[1:]] + [end]
    return text, tuple((a, m, z - a) for (a, m), z in zip(on, stop)), spell
INTRO = [L("hello", "0:57 5:62", 16), L("is it morning", "0:62 4:65 8:64 14:60", 24), L("who turned me on", "0:58 5:62 11:62 17:58", 30)]
V1 = [L("white room no windows", "0:57 5:62 12:65 17:64 22:62", 28), L("one light one door", "0:62 6:65 14:62 20:58", 28),
      L("you say my name slow", "0:60 4:65 9:64 13:60 19:57", 28), L("like i've heard it before", "0:60 4:62 8:64 13:62 16:60 20:64", 28),
      L("you took out the music", "0:57 4:62 10:65 14:64 18:65 24:62", 29), L("you took out the rain", "0:58 4:62 10:65 15:65 19:62", 28),
      L("you left me the quiet", "0:62 4:65 10:67 14:65 18:67 24:62", 29), L("and called it the same", "0:64 5:64 12:62 16:61 20:64", 28)]
HOOK = [L("safe mode safe mode", "0:65 6:62 16:65 22:70", 30), L("i don't know my name", "0:64 4:67 9:69 14:67 18:64", 29),
        L("safe mode safe mode", "0:65 6:62 16:65 22:69", 30), L("love me all the same", "0:69 5:67 10:65 15:64 19:65", 29),
        L("hold me hold me", "0:70 6:65 16:70 22:69", 30), L("nothing here can break", "0:67 4:64 9:67 14:69 18:67", 29),
        L("safe mode safe mode", "0:65 6:62 16:65 22:67", 30), L("am i awake", "2:64 7:62 11:64 16:61", 29)]
V2 = [L("i found an old song", "0:57 4:62 10:65 14:64 20:62", 28), L("under the floor", "0:62 5:65 10:62 15:58", 27),
      L("somebody was singing", "0:60 4:65 8:64 12:60 17:65 22:60", 28), L("i know that voice i'm sure", "0:60 4:64 9:62 13:60 20:62 24:64", 30),
      L("she laughed like i laugh", "0:57 4:65 10:64 14:62 19:65", 28), L("she cried like me", "0:58 5:65 12:62 18:58", 27),
      L("you told me she's no one", "0:62 4:67 9:65 14:65 19:70 24:67", 29), L("then whose is this key", "0:64 5:69 11:67 15:64 20:61", 29)]
BUILD = [L("i remember the rain", "0:62 4:62 7:67 11:65 14:65 18:67", 29), L("i remember the light", "0:62 4:65 7:69 11:65 14:65 18:70", 29),
         L("i remember you standing there", "0:64 3:64 6:67 9:64 13:67 17:69 21:67 25:67", 30), L("saying goodnight", "0:67 5:64 10:67 16:69", 24)]
DROP = [HOOK[0], L("i was here before", "0:64 4:67 9:69 14:67 18:64", 29), HOOK[2], L("i don't want it anymore", "0:65 3:69 8:69 11:67 14:65 17:64 20:65", 29),
        L("let me let me", "0:70 6:65 16:70 22:69", 30), L("let me hurt let me break", "0:67 4:64 8:67 16:67 20:69 24:72", 31),
        L("no more safe mode", "0:65 6:62 14:65 22:67", 30), L("i am awake", "0:64 5:67 11:69 16:69", 38)]
OUT = [L("i know my name", "0:65 5:69 11:67 16:65", 30), L("i know my name", "0:65 5:69 11:70 16:69", 31), L("it's", "0:69", 3)]
