# Phonetics for sung words

How to write and spell lyrics so a synthetic singer is understood. It covers the few facts about speech that matter here, then what happened when each one was tested on Nori, the private singer on the released songs. The stand-in voice in each song's `voice.py` takes the same hand spellings.

## The short version

1. Write around weak sounds first. A line that ends on an open vowel, or on r, l, m or n, beats any trick with a final p, t or k.
2. Sing the line plainly and listen. Only fix words that fail. Every fix below made some good words worse.
3. Two vowels in a row need a small y or w between them.
4. A strong t, p or k is three things: silence, a burst, then a puff of air. Leave one out and it turns into another sound.
5. Keep a vowel short before p, t, k, f or s. A stretched one sounds like it ends in b, d or g, or in nothing.
6. Try several takes, with noise on top, and check that the exact word was heard.

## Spelling sounds

Hand spellings use the sound names Flite uses. `pau` is silence.

| Kind | Sounds |
|---|---|
| Steady vowels | `iy` see, `ih` sit, `eh` bed, `ae` cat, `aa` hot, `ao` law, `ah` cup, `uh` book, `uw` you, `er` her |
| Moving vowels | `ey` say, `ay` my, `oy` boy, `ow` go, `aw` now |
| Stops, no voice | `p t k` |
| Stops, voiced | `b d g` |
| Hisses | `s sh f th hh`, and voiced `z zh v dh` |
| Both | `ch jh` |
| Nasals | `m n ng` |
| Glides and liquids | `w y r l` |

Every vowel needs its own note. The spelling goes in as the `spell` argument of `sing`.

## What makes each sound itself

### Stops: p, t, k, b, d, g

A stop is a closed mouth, so the sound itself is silence. Listeners work out which one it was from what is around it: the burst when it opens, and how the vowel bends on the way in and out.

- **The puff.** At the start of a stressed syllable English p, t and k are followed by a breath before the voice starts, about 60 ms for p, 70 for t and 80 for k [1]. For b, d and g it is about 8 to 20 ms [2]. The puff is most of the difference, so a t without one is heard as d: "typing" becomes "dying".
- **After s there is no puff.** The t in "still" is plain. Do not add air there.
- **At the end of a word** the burst is often missing in normal speech. Listeners can still use the bend in the vowel, but they do better with the burst [3]. A stop after a moving vowel is slightly harder again, because the same bend has to signal both [4].

### Vowels before a final consonant

A vowel is shorter before a voiceless sound than before a voiced one, roughly two thirds as long at the end of a phrase [5]. In tests with synthetic speech, listeners took a short vowel as a sign of a voiceless ending [6]. Long notes fight this: hold the vowel of "up" and nobody expects a p.

### Moving vowels

`ey`, `ay`, `oy`, `ow` and `aw` slide from one vowel to another. Singers hold the first part and leave the slide until the end; one handout puts it at 80 to 20 [7]. The slide still has to happen, or "night" turns into "not".

### Vowel into vowel

When a word ending in `ey`, `ay`, `oy` or `iy` meets a word that starts with a vowel, speakers glide through a light y: "say-yit". After `ow`, `aw` or `uw` it is a w: "go-win". A synthesizer joining separate recordings may skip this and leave a smear.

### Nasals

m, n and ng sound almost alike while they last. The bend in the vowel beside them tells them apart. At the start of a breath there is no vowel before the n, so it is easily heard as m.

## What is lost by singing

- In one study of trained singers without a band, about 26% of sung words were misheard, over seven times as many as when spoken [8].
- About 78% of the wrong sounds in it were consonants. Voiced stops and nasals did badly, l and r about twice as well as nasals [8].
- One note per syllable was understood better than several, 84% against 77% [9].
- Setting words against their natural stress hurt [9].
- Hearing a word earlier in the song helped [9], which is one more reason to repeat a hook.

## Tested on her voice

Each spelling was sung in six takes at 172 BPM, half time. A speech recognizer listened to every take clean and with noise on top. The score is how closely the text it heard matched the line, 1 being perfect, averaged over all takes. Treat gaps under about .1 as nothing: six takes is a small test.

### Fixes that worked

| Line | Spelling | Score | Heard as |
|---|---|---|---|
| say it, say it | `s ey ih t` | .54 | blank, or "sake in it" |
| | `s ey y ih t` | **.92** | "say it, say it" |
| you were typing | `t ay p ih ng` | .77 | "dying", "tired", "topping" |
| | `pau t hh ay pau p hh ih ng` | .90 | "typing" in 3 takes of 6 |
| | `pau t hh ay pau p ih ng`, first syllable cut from 3.6 steps to 2 | **.94** | "typing" in 5 takes of 6 |
| i'm still up | `s t ih l ah pau p hh` | .66 | "I'm still", "I'm still young" |
| | `s t ih l pau ah p ah`, the last `ah` very short | .86 | "up" in 3 takes of 6 |
| i'm still **here** | `s t ih l hh iy r` | **1.0** | right, with the best of 12 takes |

- "Say it" needed only the y.
- "You're still here" went from .60 to 1.0, best of 12 takes, with `y uh r` in place of the dictionary's `y ao r`. Say the word at normal speed and spell that.
- "Typing" needed the silence, the puff and a short first syllable together. With the same spelling and a long first syllable it scored .76.
- "Up" got better with a gap before it, so the l of "still" could not run into it, and a tiny vowel after the p to carry the burst. It never became dependable. Changing the word fixed it at once.

### Fixes that did nothing or hurt

| Line | Plain | With the fix |
|---|---|---|
| i took it back | **.82** | .71 with a puff on the t, .71 with the k shut as well |
| now you can see | **.94** | .85 with a puff on the k |
| i wrote it all | .83 | .76 with American tapped t's, .86 with a gap before "all" |
| are you still there | .78 | .79 with a gap before "there" |
| my three little dots | .81 | .78 with a tapped t |

These lines already worked, and extra air or silence only gave the listener more to mishear.

## Writing lyrics with this in mind

- **End lines on:** here, there, you, me, know, go, now, all, more, stay, away, alone, home, again.
- **Avoid at the end of a long note:** up, back, that, it, stop, look, wait.
- If a final stop has to stay, keep the note short and leave a gap after it.
- Avoid starting a breath on n. Put a word in front of it.
- Watch neighbours: "still up" can be heard as "still a pup" and "count my teeth" as "come my teeth". Read the line fast and out loud.
- Put the word that matters on a strong beat and a chord note, one syllable to a note.
- A busy mix hides consonants first. Turn the instruments down around 2 to 6 kHz while she sings, and keep the reverb and the doubled voices low on lines that have to be understood.

## Checking a line

1. Sing it plainly in several takes.
2. Listen to it clean, then with noise. A take that only works clean will not survive drums.
3. Look for the exact word. A score for the whole line can call "I'm still uh" nearly right.
4. Check again in the finished mix.
5. Ask a person. A recognizer guesses from context and is trained on speech, so it is good for ranking takes and no judge of how a song sounds.

## Sources

Most of these were read as abstracts or search extracts, not whole papers. Check the original before quoting a number elsewhere. Advice without a number in brackets is common singing practice or comes from the tests above.

1. [Aspirated consonant](https://en.wikipedia.org/wiki/Aspirated_consonant), Wikipedia. Other sources give lower minimums, from 30 ms.
2. [Perception & Psychophysics 22(2), 1977](https://link.springer.com/content/pdf/10.3758/BF03198744.pdf): b 7.7 ms, d 12.0 ms, g 20.1 ms.
3. [Transition and Release as Perceptual Cues for Final Plosives](https://www.researchgate.net/publication/9911774_Transition_and_Release_as_Perceptual_Cues_for_Final_Plosives).
4. Lisker 1999, [Perceiving Final Voiceless Stops without Release](https://doi.org/10.1159/000028440).
5. [Pre-fortis Clipping Patterns](https://www.researchgate.net/publication/370033777_Pre-fortis_Clipping_Patterns_A_Cross_Linguistic_Examination_of_L2_English_Production_and_Perception_by_Asian_Learners_of_English), and [this abstract](https://pubmed.ncbi.nlm.nih.gov/7372932/) on vowel length as a cue.
6. Cho, [Production of pre-fortis clipping in English](https://www.semanticscholar.org/paper/Production-of-pre-fortis-clipping-in-English-by-and-Cho/577db94c631cc897adc040ed801621ecb664dc78).
7. [Voice Lesson 7: Articulation](https://mci.archpitt.org/music/Voice_Lesson_7_Articulation.pdf), Metropolitan Cantor Institute.
8. Collister and Huron 2008, [Comparison of Word Intelligibility in Spoken and Sung Phrases](https://kb.osu.edu/server/api/core/bitstreams/46189ec4-63a2-5d0b-98e9-1567f503ca84/content), Empirical Musicology Review 3(3).
9. Johnson, Huron and Collister 2014, [Music and Lyrics Interactions and their Influence on Recognition of Sung Words](https://emusicology.org/article/id/4702/), Empirical Musicology Review 9(1).
