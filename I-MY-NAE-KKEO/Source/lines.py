"""I, MY, 내 거: the words, half English and half Korean, written straight in phonetics (IPA). A line is one bar at 131 BPM; one (step, midi, steps) per vowel, sixteen steps to a bar.
' before a syllable: lean on it. , a lighter lean. ː hold it. ɾ a quick tapped t or d. takes.json holds the recording and the plain sounds chosen for each line; the stand-in voice sings the plain sounds."""
import json; from pathlib import Path
import numpy as np
from girl import raw
BPM = 131; U = 15 / BPM; TAKES = json.loads((Path(__file__).resolve().parent / "takes.json").read_text())
def ln(t, st, ms, end=2.4): return t, tuple((a, k, round(min((b - a) * .92, 3.2), 3)) for a, b, k in zip(st, [*st[1:], st[-1] + end / .92], ms))
CHANT = ln("/ˈmaɪ ˌmaɪ ˈmaɪ ˌmaɪ ˈmaɪn/", (0, 2, 3, 6, 8), (66, 66, 66, 68, 69)); NAE = ln("/ˈnɛ ˌkʌ/", (0, 2), (69, 66), 2.6)      # 내 거, Korean for mine
V1 = [ln("/ɑɹ jə ˈɪn.tə ˈmi ˌmi/", (0, 2, 4, 6, 8, 12), (66, 66, 66, 64, 66, 64)),                       # are you into me, me?
      ln("/ˈʌl.mɑ.nɑ ˈbeɪ.bi/", (0, 2, 4, 8, 10), (66, 66, 64, 68, 66), 3.),                              # 얼마나, baby?         how much, baby?
      ln("/ə ˌlɪ.ɾəl ˈbɪ.ɾi ˈmeɪ.bi/", (0, 2, 3, 4, 6, 8, 10), (66, 66, 66, 66, 64, 66, 64), 3.),         # a little bitty maybe?
      ln("/ˈɛ.i ˌdʌ ˈmɑ.ni/", (0, 2, 4, 8, 10), (64, 66, 64, 64, 61), 3.),                                # 에이, 더 많이          aw, more than that
      ln("/əm ˈaɪ ɑn jɚ ˈmaɪn ˌmaɪnd/", (0, 2, 4, 6, 8, 12), (66, 66, 66, 64, 66, 62)),                   # am I on your mind, mind?
      ln("/ˈhɑ.ɾu ˌdʒoŋ.il ˈɔl ˈdeɪ/", (0, 2, 4, 6, 8, 12), (66, 66, 66, 68, 68, 66)),                    # 하루 종일, all day?    all day long, all day?
      ln("/du jə ˈwɑ.nə bi ˈmaɪn ˌmaɪn/", (0, 2, 4, 5, 6, 8, 12), (66, 66, 68, 68, 68, 69, 66)),          # do you wanna be mine, mine?
      ln("/ˈnɑ.mɑn ˌbo.mjʌn ˈdwɛ/", (0, 2, 4, 6, 8), (66, 66, 68, 66, 64), 3.)]                           # 나만 보면 돼           just look at me
V2 = [ln("/əm ˈaɪ jɚ ˈnʌm.bɚ ˈwʌn/", (0, 3, 6, 8, 10, 12), (66, 66, 64, 66, 64, 66)),                     # am I your number one?
      ln("/ˈdɛ.dɑ.bən ˈhɑ.nɑ.jɑ/", (0, 2, 4, 8, 10, 12), (66, 66, 64, 68, 66, 64)),                       # 대답은 하나야          there's one answer
      ln("/ˈoʊn.li ˌɹum fɚ ˈwʌn ˌwʌn/", (0, 2, 4, 6, 8, 12), (66, 66, 66, 64, 66, 64)),                   # only room for one, one
      ln("/ˌhɑn.nun ˈpɑl.dʒi ˈmɑ/", (0, 2, 4, 6, 8), (64, 64, 66, 64, 61), 3.),                           # 한눈팔지 마            don't look around
      ln("/aɪm ə ˌlɪ.ɾəl ˈgɹi.di/", (0, 2, 4, 6, 8, 10), (66, 66, 66, 66, 68, 66), 3.),                   # I'm a little greedy
      ln("/ˈlʌv mi ˌdʌ.bəl ˈbeɪ.bi/", (0, 2, 4, 6, 8, 10), (68, 68, 66, 66, 68, 66), 3.),                 # love me double, baby
      ln("/ˈnɑ.do ˌdu ˈbɛ.ɾo/", (0, 2, 4, 8, 10), (66, 66, 68, 69, 66), 3.),                              # 나도 두 배로           me too, times two
      ln("/ˈoʊn.li ˌoʊn.li ˈmi/", (0, 2, 4, 6, 8), (66, 66, 68, 66, 64), 3.)]                             # only, only me
BUILD = [ln("/ə ˌlɪ.ɾəl ˈmɔɹ/", (0, 3, 5, 8), (66, 68, 68, 69), 3.), ln("/ˈdʒo.gəm ˌdʌ ˈdʌ/", (0, 3, 8, 11), (68, 68, 69, 71), 3.),      # a little more / 조금 더, 더: a little more, more
         ln("/ˈlin ə ˌlɪ.ɾəl ˈnɪɹ.ɚ/", (0, 2, 4, 6, 8, 12), (69, 69, 69, 69, 71, 69)), ln("/ˈbeɪ.bi əm ˈaɪ/", (0, 2, 4, 6), (71, 71, 71, 73), 3.)]      # lean a little nearer / baby, am I
MINE = ln("/ˈaɪ ˌmaɪ ˈmaɪn/", (0, 3, 6), (69, 71, 73), 3.); CALL = ln("/ˈwɑ.nə ˌkɔl jə ˈmaɪn/", (0, 2, 4, 6, 8), (71, 71, 71, 69, 71), 3.)      # I, my, mine / wanna call you mine
HOOK = [MINE, CALL, MINE, ln("/ˌnʌn ˈnɛ.kʌ.jɑ/", (0, 4, 6, 8), (71, 73, 71, 68), 3.),                     # 넌 내 거야             you're mine
        ("/ˈaɪ ˌmaɪ ˈnɛː ˌkʌː/", ((0, 69, 2.76), (3, 71, 2.76), (6, 73, 3.7), (10, 71, 4.))), CALL,      # I, my, 내 거: the title, once
        ln("/ˈju.hu ˈju.hu/", (0, 3, 8, 11), (69, 73, 69, 73), 3.), ln("/ˈnɑ.do ˌni ˈkʌ.jɑ/", (0, 2, 4, 8, 10), (71, 71, 71, 69, 68), 3.)]      # 나도 네 거야    and I'm yours
BRIDGE = [("/ˌoʊn.li ˈjuː/", ((0, 66, 3.6), (4, 68, 3.6), (8, 69, 12.))), ("/ˈnʌ.mɑːn/", ((0, 71, 5.6), (6, 69, 11.))),      # only you / 너만: only you
          ("/ˌoʊn.li ˈmiː/", ((0, 66, 3.6), (4, 68, 3.6), (8, 71, 12.))), ("/ˈnɑ.mɑːn/", ((0, 73, 5.6), (6, 71, 8.)))]      # only me / 나만: only me
YOOHOO = ln("/ˈju.hu/", (0, 3), (71, 76), 3.); CUT = {"my": ("/maɪ/", ((0, 69, 5.),)), "you": ("/ju/", ((0, 69, 5.),))}      # cut up and played as an instrument in the dance break
STYLE = dict(glide=.03, scoop=.25, vib=.05, breath=1.1, flat=.45, bright=2.3, alive=.45, head=1.08, talk=.4)
SIDE = {s: tuple(sorted(dict(cents=11 * s, seed=5 + s, head=1.09 + .03 * s).items())) for s in (-1, 1)}; SMALL = tuple(sorted(dict(head=1.17, seed=9, breath=1.6).items()))      # two more of her at the sides, and a smaller one
def under(ev): return tuple((a, {73: 69, 71: 68, 69: 66, 68: 64}[m], d) for a, m, d in ev)


def sing(j):
    """(t, x): the line's step 0 is at second 1 of its own clock."""
    text, ev, k = j; take, sounds = TAKES[f"{text} {ev[0][1]}"]; t, x = raw(text, [(1 + a * U, m, d * U) for a, m, d in ev], take, sounds, **{**STYLE, **dict(k)}); return t, x * (.13 / np.sqrt((x[abs(x) > .02 * abs(x).max()] ** 2).mean()))
