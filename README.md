# music-as-code

Songs written as code. Each folder is one release, and its `Source` folder holds the score, the instruments, the drums and the mix. Running it renders the finished tracks. Every sound is synthesized, with no recorded samples. The spoken lines in overclock come from a speech synthesizer.

## Made with AI

These songs were made by AI models writing code, directed by pax, who chose the ideas, listened, and decided what stayed. ChatGPT wrote the music and code for every release except PERIHELION / APHELION, which was written by Claude. The covers are AI generated too: ChatGPT for the older releases, and Flux 3.1 for no_carrier, overclock and PERIHELION / APHELION.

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
| [HALATION](HALATION) | 3:54 | Drum & bass (cover only, source not included yet) |

## Rendering a song

You need Linux, Python 3.12 with NumPy and SciPy, g++ and FFmpeg. Go into a release's `Source` folder and run its script: `render.sh` for DISSOCIATION / DISINTEGRATION and PERIHELION / APHELION, `finish.sh` for the other EPs, `make` for no_carrier and overclock. The notes in each `Source` folder cover disk space and how to change the music.

The melodies are in plain text, in `score.py` (`music.py` and `motifs.py` for the first two).
