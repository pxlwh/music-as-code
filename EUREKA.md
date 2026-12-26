# Eureka

Small discoveries that fixed something at once. One entry each: what was wrong, what worked, and why. Newest first. Only things that were heard or measured go in here.

## Words

**A last "p" should not be shut first.** 2026_12_24, dark beat sketches. The gap that helps a final "k" pop turned "one trip" into "one tree" and "get a cup" into "get a car". Leaving the gap out (`t r ih p`) gave the right words again.

**Two vowels in a row need a glide.** 2026_12_24, IDOL sketch. "Blow a kiss" was heard as "block is" with every recording. Writing the small "w" that people say between "blow" and "a" (`b l ow w ah k ih s s`) made it read correctly at all three timings tried.

**Spelled out letters need a gap before each one.** 2026_12_24, AFK sketch. "A F K" was heard as "ask" and "okay". Longer notes alone didn't fix it. A moment of silence before each letter, and one more between the "e" and the "f" of F, gave a take heard as "A F K" at three of the four tempos tried.

**An English voice can sing Japanese.** 2026_12_23, KITSUNE. Japanese has five vowels and mostly one consonant before each, and English already has nearly all of those sounds. Spelling romaji with them (`ts` as `t s`, `f` as `hh`, `o` as `ow`) gave lines a Japanese speech recognizer wrote down correctly, with no new recordings. The particle written "wo" has to be spelled "o".

**Echoes blur short calls.** 2026_12_23, KITSUNE. The hide and seek lines were lost under their own repeats six steps later. Two quiet copies, very close behind, kept the space and gave the words back.

**Cut "it" short or it becomes "sing".** 2026_12_23, TXTING. Over the full mix "say it, say it" was heard as "sing it, sing in it". Holding "say" longer and "it" for half as long, with a moment of silence before each t, made it right in all five places it was tried. The gap is what the ear hears as a t.

**Choose takes over the music, not over noise.** 2026_12_23, TXTING. Takes that were perfect alone and under noise still vanished in the mix. Listening to each take over the drums and bass of its own bar picked different ones, and they held up.

**A small word can start before the bar.** 2026_12_23, TXTING. "My three little dots" was mush with "my" on the beat. Moving "my" just ahead of it put "three" on the beat, and the whole line came through.

**"You're" is "yuhr".** 2026_12_23, TXTING. "You're still here" kept losing its last word. Spelled `y uh r` instead of the dictionary's `y ao r`, every word was heard, even under noise. The way people say a word beats the way it is written.

**Change the word, not the singer.** 2026_12_23, TXTING. "I'm still up" was heard as "I'm still", "still young" and "still a pup" through dozens of spellings. "I'm still here" was right straight away. It ends on an open sound, so she can hold it.

**"Say it" is "say-yit".** 2026_12_23, TXTING. One tiny y between the two vowels took the line from .54 to .92. More on this in `PHONETICS.md`.

**A strong t needs a short vowel after it.** 2026_12_23, TXTING. "Typing" came out as "dying" and "tired" until the t got its puff of air, the p got a moment of silence before it, and "ty" was sung short. Holding the "ty" undid all of it.

**An n at the start of a breath sounds like m.** 2026_12_23, BITE. "Nigh nigh" worked once she sang "a nigh nigh" and the "a" was cut off.

**Listen for the exact word.** 2026_12_23, TXTING. Picking takes by how close the whole line was kept choosing "I'm still uh". Requiring the last word to be there fixed the choice.

## Sound

**A scream needs somewhere to go at the end.** 2026_12_25, OMGLOLBRBTTYLGTG. Screams stopped like a switch, because the distortion flattens a voice's own fade. Dropping the pitch five semitones over the last moment, dulling it and fading it over .7 seconds, then a few quiet echoes, made it sound like running out of air. See `let_go` in its `song.py`.

**In sub heavy trap, the sub is most of the song.** 2026_12_24, AFK sketch. Measured on 9 finished songs in the style: 25 to 60 Hz sits only 1.5 dB under the whole mix, and the next band up is 7 dB lower. Our first try had the sub 8 dB down. Boosting around 42 Hz, turning the bass up and dropping the added buzz put it in the same place.

**Drop the beat, keep the singer.** 2026_12_24, AFK sketch. The same songs often take out the drums or the bass for a few bars while the voice carries on, so the return lands harder with nothing new added.

**Metal guitars need real takes and soft endings.** 2026_12_24, HENSHIN / MOTTO. Coded strings through a good amp still sounded like a handheld game. What fixed it: real strings that never repeat a take twice in a row, notes that sink away over 45 to 110 ms where they used to stop in 10, a gate that closes slowly, and one small room around the whole band.

**A chug is a chord, not a note.** 2026_12_24, HENSHIN. Single low notes in drop A sounded like a bass playing the riff. Power chords, a higher tuning, guitars cut below 100 Hz and a quieter bass made it a guitar.

**Stop the band before the breakdown.** 2026_12_24, MOTTO. Two bars of almost nothing with one sweet line in them make the next hit feel twice as heavy.

**A pipe needs one breath for the whole phrase.** 2026_12_23, KITSUNE. A reed pipe sounded electronic because every note started again and then stood still. Making the phrase in one go fixed it: the pitch slides between notes, each overtone wavers by itself, and the air is heard. See `breath` in `KITSUNE/Source/shrine.py`.

**Thin bass is a hole at 90 to 160 Hz.** 2026_12_22, DIE CAST. The sub was loud and the buzz was loud, with nothing between them. Filling that band is what makes a bass meaty. It is the `body` setting on a mixer `Track`.

**Two songs can share one clock.** 2026_12_23, TXTING. Drums at 172 and a slow piano at 86 are the same grid, so a fast song can have a slow one inside it. She sings with the slow one.

**Quiet lines need their own fader.** 2026_12_23, TXTING. The mixer sets each part by its loudest three seconds. Turn down some lines inside a part and the whole part comes back up, so nothing seems to change. Change the part's level in `SET`, or give those lines their own part.

**Play the sound instead of singing its name.** 2026_12_24, DIZZY. "Bling" and "flash" sound awkward sung. A shutter, a cork, three tiny bells or a ringing phone in the same gap says it better, and it can be tuned to the chord.

**A mushy line needs new words.** 2026_12_24, DIZZY. "Smile so bright it's blinding" stayed unclear through every spelling and take. "Baby now I'm flying" was clear on the first try. Open vowels and single consonants beat any amount of fixing.

**A weak ending needs a short note.** 2026_12_24, DIZZY. "Lashes" held on its last note became "lasheys". Cut to a third of the length, with a duller vowel, it was right.

## Rendering

**Time it before speeding it up.** 2026_12_23. The instruments looked like the slow part of a render and took 30 seconds. The mixer was doing its parts one at a time. Three at a time cut a full render from 3:50 to 2:00, with an identical file.
