"""CONTINUE? Each syllable is step:pitch, in sixteenths from the start of the line's first bar; the last number is where the line lets go."""
VOICING = dict(C=("C", [55, 60, 64, 67]), G=("G", [55, 59, 62, 71]), D=("D", [57, 62, 66, 69]), E=("E", [55, 59, 64, 67]))
POWER = dict(C=(36, 43, 48), G=(31, 38, 43), D=(38, 45, 50), E=(28, 35, 40))
def L(text, tune, end):
    on = [tuple(map(int, s.split(":"))) for s in tune.split()]; stop = [a for a, _ in on[1:]] + [end]
    return text, tuple((a, m, z - a) for (a, m), z in zip(on, stop))
A = [L("player one", "0:64 6:62 8:67", 13), L("try again", "0:67 6:66 8:71", 13), L("not so fast", "-2:59 0:66 6:69", 14), L("not the end", "0:64 6:62 8:67", 14)]
B = [L("get back up", "0:64 6:67 8:72", 13), L("hit the floor", "0:71 6:69 8:67", 13), L("you want out", "-2:62 0:66 6:69", 14), L("you want more", "0:67 6:69 8:71", 15)]
B2 = [*B[:2], L("please don't go", "-2:62 0:66 6:69", 14), L("just once more", "0:67 6:69 8:71", 15)]
FAST = ("player one try again not so fast not the end", ((0, 64, 2.6), (3, 62, 1), (4, 67, 3.6), (8, 67, 2.6), (11, 66, 1), (12, 71, 2), (14, 59, 2), (16, 66, 3), (19, 69, 4), (24, 64, 3), (27, 62, 1), (28, 67, 3.6)))
FAST2 = ("get back up hit the floor you want out you want more", ((0, 64, 2.6), (3, 67, 1), (4, 72, 3.6), (8, 71, 2.6), (11, 69, 1), (12, 67, 2), (14, 62, 2), (16, 66, 3), (19, 69, 4), (24, 67, 3), (27, 69, 1), (28, 71, 3.6)))
FAST3 = ("get back up hit the floor please don't go just once more", FAST2[1])
COUNT = L("five four three two one", "0:62 4:62 8:66 10:66 12:69", 15)
V1 = [L("you came in with a big sword", "0:64 4:64 6:67 12:66 14:64 16:67 22:64", 28), L("and a brand new name", "0:62 5:67 10:66 13:64 16:66", 28),
      L("i've seen plenty before you", "0:64 3:64 6:71 12:69 14:67 16:67 22:64", 28), L("they all go down the same", "0:67 4:67 6:71 12:69 16:66 19:69", 29),
      L("you can dodge to the left side", "0:64 4:64 6:67 12:66 14:64 16:67 22:64", 28), L("you can block the rest", "0:62 3:62 6:67 12:69 16:66", 28),
      L("but i know all your patterns", "0:64 3:64 6:71 12:69 14:67 16:71 22:67", 28), L("and you're not the best", "0:67 3:67 6:71 12:69 16:69", 29)]
PRE1 = [L("one more round one more round", "0:64 4:64 8:67 16:66 20:66 24:69", 31), L("and the screen goes red", "0:67 3:67 6:69 10:67 12:71", 15)]
V2 = [L("you came back with a new plan", "0:64 3:64 6:67 11:66 14:64 16:67 22:64", 28), L("and a scratch on your face", "0:62 3:62 6:67 11:66 13:64 16:66", 28),
      L("no one else ever comes back", "0:64 3:64 6:71 12:69 14:67 16:67 22:64", 28), L("to this lonely old place", "0:67 3:67 6:71 11:69 14:67 16:69", 29),
      L("so i left the door open", "0:64 3:64 6:71 12:69 14:67 16:71 22:67", 28), L("you know just in case", "0:67 4:71 11:69 13:66 16:69", 29)]
PRE2 = [L("when you win then it's over", "0:64 3:64 6:67 11:66 14:64 16:67 22:64", 28), L("when you win i go dark", "0:62 3:62 6:66 10:64 13:66 16:69", 29),
        L("so please take a bit longer", "0:64 3:64 6:71 11:69 14:67 16:71 22:67", 29), L("let me keep this spark", "0:66 3:66 6:69 10:66 12:69", 15)]
SONG = "C G D E CG DE CG DE " + "E C G D " * 4 + "C D E D " + "C G D E " * 3 + "CG DE CG DE " + "E E C D " * 2 + "E G C D " * 2 + "E C G D " * 3 + "C C D D E E D D " + "C G D E " * 3 + "CG DE CG DE " + "E E C D " + "C G D E " * 2 + "C G D E G"
SONG = SONG.split(); BARS = len(SONG)
FORM = [("intro", 0, 4), ("answer", 4, 8), ("verse 1", 8, 24), ("build 1", 24, 28), ("drop 1", 28, 36), ("solo 1", 36, 40), ("together 1", 40, 44), ("break low", 44, 52), ("break high", 52, 60),
        ("verse 2", 60, 72), ("build 2", 72, 80), ("drop 2", 80, 88), ("solo 2", 88, 92), ("together 2", 92, 96), ("smash", 96, 100), ("everything", 100, 108), ("out", 108, 113)]
