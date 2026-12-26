"""Everything she says, in the phonetic alphabet, with its notes: (sixteenth, midi, sixteenths). One bar a line.
ˈ before a syllable: lean on it. ˌ a lighter lean. takes.json holds the recording and the plain sounds chosen for each line; the stand-in voice sings the plain sounds."""
import json; from pathlib import Path
BPM = 152; U = 15 / BPM; TAKES = json.loads((Path(__file__).resolve().parent / "takes.json").read_text())
def ln(t, st, ms, end=2.6): return t, tuple((a, k, round(min((b - a) * .93, 4.2), 3)) for a, b, k in zip(st, [*st[1:], st[-1] + end / .93], ms))
def under(ev): return tuple((a, {74: 71, 72: 67, 71: 67, 69: 66, 67: 64, 66: 62}[m], d) for a, m, d in ev)      # the second voice in the hook

# ---- the verses: one small tune in steps, every word held right up to the next one
RHYTHM = ((0, 3, 8, 11), (0, 2, 4, 8)); TUNE = ((71, 71, 69, 67), (67, 67, 69, 72), (71, 71, 69, 67), (69, 69, 67, 69))
def verse(*ts): return [(t, tuple((a, m, (b - a) * .99 if b else 4.6) for a, b, m in zip(st, (*st[1:], 0), TUNE[i % 4]))) for i, t in enumerate(ts) for st in (RHYTHM[i % 2],)]
V1 = verse("/ˈbɪg ˈboʊ ˈbæd ˈmud/",         # big bow, bad mood
           "/ˈwʌts ɪt tə ˈju/",             # what's it to you
           "/ˈtu ˈlaʊd ˈtu ˈkjut/",         # too loud, too cute
           "/ˈgɛt ɪn ðə ˈkju/",             # get in the queue
           "/ˈlɪp ˈglɔs ˈlɑk ˈdʒɔ/",        # lip gloss, lock jaw
           "/ˈbɹeɪk ˌɛv.ɹi ˈlɔ/",           # break every law
           "/ju ˈstɛɹ aɪ ˈjɔn/",            # you stare, i yawn
           "/ˈtaɪ.pɪŋ ðɛn ˈgɔn/")           # typing, then gone
V2 = verse("/ˈɹɪŋ ˈɹɪŋ ˈhuz ˈðɪs/",         # ring ring, who's this
           "/ˈbloʊ mi ə ˈkɪs/",             # blow me a kiss
           "/ju ˈwɪʃ ju ˈwɪʃ/",             # you wish, you wish
           "/ˈnɑt ɑn ðə ˈlɪst/",            # not on the list
           "/ˈblæk ˈhɑɹt ˈbɹaɪt ˈɹɛd/",     # black heart, bright red
           "/ˈstʌk ɪn jɚ ˈhɛd/",            # stuck in your head
           "/ˈswit ˈdɹimz ˈdɹɑp ˈdɛd/",     # sweet dreams, drop dead
           "/ˈlɛft ju ɑn ˈɹɛd/")            # left you on read

# ---- before the hook
E5 = (0, 2, 4, 6, 8)
PRE = [ln("/ˈseɪ.jɪt tə maɪ ˈfeɪs/", E5, (64, 64, 64, 66, 67), 3.),                      # say it to my face
       ln("/ˈseɪ.jɪt ɪn ˈɔl ˈkæps/", E5, (66, 66, 66, 67, 69), 3.),                      # say it in all caps
       ln("/ˈtaɪp ɪt ɪ.ˈɹeɪs ɪt/", (0, 2, 4, 8, 10), (67, 67, 67, 71, 69), 3.),          # type it, erase it
       ln("/ˈnɛv.ɚ ˌteɪk ɪt ˈbæk/", E5, (69, 69, 69, 71, 74), 3.)]                       # never take it back

# ---- the hook
OMG = ln("/ˈoʊ ˈɛm ˈdʒi ˈsoʊ ˈɪn.tə ˌmi/", (0, 2, 4, 8, 10, 12, 14), (67, 67, 71, 69, 71, 69, 67), 1.8)                      # o-m-g, so into me
LOL = ln("/ˈɛl ˈoʊ ˈɛl ˈkjut əz ˈhɛl/", (0, 2, 4, 8, 10, 12), (67, 67, 72, 71, 69, 67), 3.)                                  # l-o-l, cute as hell
BRB = ln("/ˈbi ˈɑɹ ˈbi ˈdoʊnt ˈweɪt fɚ ˌmi/", (0, 2, 4, 8, 10, 12, 14), (67, 67, 71, 71, 72, 71, 71), 1.8)                   # b-r-b, don't wait for me
TTYL = ln("/ˈti ˈti ˈwaɪ ˈɛl ˈdoʊnt ˈkɪs ən ˈtɛl/", (0, 1, 2, 4, 8, 10, 12, 14), (69, 69, 69, 74, 69, 74, 71, 69), 1.8)      # t-t-y-l, don't kiss and tell
BOTH = ln("/ˈɛl ˈoʊ ˈɛl ˈbi ˈɑɹ ˈbi/", (0, 2, 4, 8, 10, 12), (67, 67, 72, 67, 67, 72), 3.)                                   # l-o-l, b-r-b
BYE = ln("/ˈti ˈti ˈwaɪ ˈɛl/", (0, 4, 8, 12), (67, 67, 71, 74), 3.4)                                                         # t-t-y-l
GTG = ln("/ˈdʒi ˈti ˈdʒi/", (0, 2, 4), (69, 69, 74), 3.)                                                                     # g-t-g
HOOK = [OMG, LOL, BRB, TTYL, OMG, BOTH, BYE, GTG]
BREAK = ("go o", ((8, 74, 1.8), (10, 77, 8.6))); GO = ("go o", ((0, 72, 2.8), (3, 76, 10.)))      # the screams

# ---- the quiet part, two bars a line
XO, W4 = "/ˈɛks ˈoʊ ˈɛks ˈoʊ/", (0, 4, 12, 16)
QUIET = [ln(XO, W4, (71, 67, 71, 64), 6.), ln("/ˈdoʊnt ˈgoʊ ˈdoʊnt ˈgoʊ/", W4, (69, 66, 69, 62), 6.),      # x-o x-o / don't go, don't go
         ln(XO, W4, (71, 67, 74, 71), 6.), ln("/oʊ.ˈkeɪ ˈnaʊ ˈgoʊ/", W4, (69, 71, 66, 69), 6.)]            # x-o x-o / okay, now go

# ---- the whole title, twice, a letter on every eighth
E8, (ONE, TWO) = tuple(range(0, 16, 2)), ("/ˈoʊ ˈɛm ˈdʒi ˈɛl ˈoʊ ˈɛl ˈbi ˈɑɹ/", "/ˈbi ˈti ˈti ˈwaɪ ˈɛl ˈdʒi ˈti ˈdʒi/")
CHANT = [ln(ONE, E8, (64,) * 8, 1.8), ln(TWO, E8, (64,) * 8, 1.8), ln(ONE, E8, (67,) * 8, 1.8), ln(TWO, E8, (69, 69, 69, 71, 71, 72, 72, 74), 1.8)]
OUT = ln("/ˈdʒi ˈti ˈdʒi/", (0, 2, 4), (67, 67, 64), 3.)
GEE, OH = ("/dʒi/", ((0, 71, 4.),)), ("/oʊ/", ((0, 71, 4.),))      # two sounds to cut up in the breaks
def chosen(q): return TAKES[f"{q[0]} {' '.join(str(m) for _, m, _ in q[1])}"]
