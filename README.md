# music-as-code

Songs written as code. Each folder is one release. `Source` holds the score, the arrangement and the first version's sounds. `Remake/song.py` plays that score on a shared engine, which makes the version released here. Every sound is synthesized, with no recorded samples, except in HENSHIN / MOTTO, 殺生石 and OMGLOLBRBTTYLGTG, which play real guitar strings and drums, and NOT MAD, which plays a real snare (see [Recordings](#recordings)). Some newer instruments are synthesized from measurements of real ones, taken from [VSCO 2 CE](https://github.com/sgossner/VSCO-2-CE) (public domain) and the [University of Iowa Musical Instrument Samples](https://theremin.music.uiowa.edu/MIS.html). The spoken lines in overclock come from a speech synthesizer.

**Listen on SoundCloud:** [pxlwh](https://soundcloud.com/pxlwh) for pax's songs, [noriai](https://soundcloud.com/noriai) for the ones Nori sings.

## Made with AI

These songs were made by AI models writing code, directed by pax, who chose the ideas, listened, and decided what stayed. 

## Releases

| Release | Tracks | Genre |
|---|---|---|
| [DISSOCIATION / DISINTEGRATION](DISSOCIATION-DISINTEGRATION) | 10:40, 11:13 | Atmospheric drum & bass, breakcore |
| [SACCHARINE / STRYCHNINE](SACCHARINE-STRYCHNINE) | 6:05, 5:59 | Happy hardcore, industrial hardcore |
| [UPLINK / DOWNLINK](UPLINK-DOWNLINK) | 2:56, 3:04 | Trance and jungle, liquid drum & bass |
| [PELAGIC / ABYSSAL](PELAGIC-ABYSSAL) | 3:00, 3:00 | Liquid drum & bass, dark ambient jungle |
| [no_carrier](no_carrier) | 2:56 | Atmospheric breakcore |
| [overclock](overclock) | 3:00 | Happy hardcore, hardstyle |
| [PERIHELION / APHELION](PERIHELION-APHELION) | 3:18, 3:22 | Drum & bass, 2-step |
| [HALATION](HALATION) | 3:54 | Drum & bass |
| [SOLSTICE](SOLSTICE) | 3:00 | Jungle |
| [FIREFLY / WILDFIRE](FIREFLY-WILDFIRE) | 3:00, 3:00 | Atmospheric drum & bass, jungle |
| [DIE CAST](DIE%20CAST) | 1:24 | Industrial hardstyle |
| [FIRST LIGHT](FIRST%20LIGHT) | 1:33 | 2-step |
| [LIMINAL / SUBLIMINAL](LIMINAL-SUBLIMINAL) | 3:00, 3:00 | Atmospheric jungle, neurofunk |
| [BABY BLUESCREEN](BABY%20BLUESCREEN) | 1:29 | Hyperpop, plugg, breakcore, happy hardcore |
| [ROOT ACCESS](ROOT%20ACCESS) | 1:25 | Bass house with rap |
| [SAFE MODE](SAFE%20MODE) | 3:00 | Slow ballad into breakcore |
| [CONTINUE?](CONTINUE) | 3:02 | Jumpstyle, hardstyle and breakcore with punk vocals |
| [HOT PINK KNIFE](HOT%20PINK%20KNIFE) | 2:43 | Hardcore, breakcore |
| [BITE](BITE) | 3:55 | Dubstep |
| [TXTING](TXTING) | 3:58 | Atmospheric drum & bass |
| [KITSUNE](KITSUNE) | 3:20, 3:20 | Breakcore with Japanese shrine music, one version in Japanese and one in English |
| [HENSHIN / MOTTO](HENSHIN-MOTTO) | 2:54, 3:04 | Metal in Japanese and English |
| [AFK](AFK) | 2:42 | Hyperpop, trap, club |
| [NOT MAD](NOT%20MAD) | 2:42 | Breakcore, hyperpop |
| [DIZZY](DIZZY) | 2:54 | Dark hyperpop, trap |
| [殺生石](SESSHOSEKI) | 3:02, 3:18, 3:19, 3:02, 4:52 | Japanese speed metal |
| [I, MY, 내 거](I-MY-NAE-KKEO) | 2:43 | K-pop, in Korean and English |
| [OMGLOLBRBTTYLGTG](OMGLOLBRBTTYLGTG) | 2:40 | scene electropop |

Each folder also has a spectrogram of every track.

## Rendering a song

You need Linux, Python 3.12 with NumPy, SciPy and Matplotlib, g++ and FFmpeg. From the top folder:

```
python engine/port.py PELAGIC-ABYSSAL/Remake
python engine/release.py PELAGIC-ABYSSAL/Remake
```

The first command renders the song and the second masters it. The FLACs and spectrograms land in `Remake/build/bright`. This works for every release except these:

- SOLSTICE was written for the engine from the start. Run `python SOLSTICE/Source/song.py`, which does both steps into `SOLSTICE/Source/build`.
- DIE CAST and FIRST LIGHT work the same way, for example `python "DIE CAST/Source/song.py"`.
- So do BABY BLUESCREEN, ROOT ACCESS, SAFE MODE, CONTINUE?, HOT PINK KNIFE, BITE, TXTING, KITSUNE, HENSHIN / MOTTO (`henshin.py` and `motto.py`), AFK, NOT MAD, DIZZY, 殺生石 (`muteki.py`, `urusai.py`, `nisemono.py`, `tomaranai.py` and `arashi.py`), I, MY, 내 거 and OMGLOLBRBTTYLGTG, but the released songs are sung by Nori, whose voice is private and not in this repo. The source sings the same notes and words with a stand-in robot voice made from Flite (see below).
- FIREFLY / WILDFIRE and LIMINAL / SUBLIMINAL render with the `render.sh` in their own folder. `python LIMINAL-SUBLIMINAL/Source/library.py` also turns the five instruments made for that EP into sampler files (SFZ and WAV).
- UPLINK / DOWNLINK was rewritten for the engine, so use `engine/render.py` in place of `engine/port.py`.
- PERIHELION / APHELION has no `Remake`. The engine's synths and drums came from it, so run `render.sh` in its `Source` folder.

The voices in overclock, BABY BLUESCREEN, ROOT ACCESS, SAFE MODE, CONTINUE?, HOT PINK KNIFE, BITE, TXTING, KITSUNE, HENSHIN / MOTTO, AFK, NOT MAD, DIZZY, 殺生石, I, MY, 내 거 and OMGLOLBRBTTYLGTG need Flite. All but overclock use the `flite` command. overclock takes either the `flite` command (for all of them, set `FLITE` to its path if it isn't installed) or an FFmpeg built with libflite.

To render a first version, go into its `Source` folder and run `render.sh` for DISSOCIATION / DISINTEGRATION and HALATION, `finish.sh` for the other EPs, or `make` for no_carrier and overclock. That version of overclock needs the FFmpeg with libflite.

## Recordings

Four releases use recordings. They are not in this repo. `sounds.py` in the release's `Source` folder downloads them from their own pages the first time you render, and checks each file.

HENSHIN / MOTTO (240 MB), 殺生石 (270 MB, the same recordings and more of the drum kit) and OMGLOLBRBTTYLGTG (240 MB):

- Guitar strings: [Electric Guitar FSBS direct](https://github.com/freepats/electric-guitar-FSBS-direct) by FreePats, CC0
- Drums: [MuldjordKit](https://github.com/freepats/muldjordkit) by Lars Muldjord, FreePats version, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/), equalized and driven here. Drum samples provided by [DrumGizmo.org](https://drumgizmo.org)
- Guitar amps: [Neural Amp Modeler captures](https://github.com/pelennor2170/NAM_models) by Helga B and Tim R, GPL 3.0
- Guitar speaker: [cabinet measurements](https://freesound.org/people/jesterdyne/packs/34071/) by jesterdyne, CC0

The bass, the kick and snare layered into the kit, the third pair of guitars and the room are still code.

NOT MAD (13 MB) uses only the snare from the same MuldjordKit, tuned up, cut short and crushed here. Everything else in it is code.

## The shared engine

`engine` holds the player, synths, drums and mastering in one place. For a new song you only write a `song.py`. Edits and fades are written as a section name and a bar.

`pattern.py` writes rhythms and chopped breaks from short text patterns, and `space.py` is a reverb with its own size, decay and drift. SOLSTICE uses both.

The rebuilt releases keep their own notes, arrangement and edits. Their drums, pianos, basses, pads and most of their leads were replaced. Sounds that belong to one song kept their recipe, such as no_carrier's guitar and phone tones, PELAGIC / ABYSSAL's harp and glass, and overclock's voice. Claude wrote the engine and the new sounds. The songs are still ChatGPT's.

The melodies are in plain text in each `Source` folder, mostly in `score.py`. For DISSOCIATION / DISINTEGRATION and SACCHARINE / STRYCHNINE they are in `music.py` and `motifs.py`, and for HALATION in `song.py`.
