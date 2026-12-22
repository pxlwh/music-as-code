# no_carrier

An original atmospheric breakcore track in F minor at 180 BPM. Running time 2:56. The three-note phone motif descends from G-flat to F to C. As the track progresses, the same semitone appears in the sustained chords and the wordless vocal line.

The two drum breaks, bowed textures, double-tracked guitar, bass, voices and environmental sounds are generated locally. The renderer reads no external audio samples.

## Render on Linux

Tested with Python 3.12, NumPy, SciPy, GNU Make, g++ and FFmpeg with libmp3lame. Allow about 1.5 GB of scratch space and several GB of RAM. On Ubuntu 24.04 the system tools can be installed with the following command.

```sh
sudo apt install build-essential ffmpeg python3-venv
```

Open a terminal in the extracted project directory.

```sh
python3 -m venv .venv
source .venv/bin/activate
python3 -m pip install -r requirements.txt
make drop
```

For a parallel render on a machine with enough free RAM, use `make -j3 drop`. The build creates a 24-bit stereo WAV at 44.1 kHz, a 320 kbps MP3, and an 11-part type 1 MIDI sequence with section markers. MIDI carries pitch, timing and velocity. The synthesizers, drum slicing, time edits and distortion live in the source code. Floating-point behavior can vary across platforms.

- `make drums` exports the chopped kit and kick layer to a separate normalized float WAV. The full mix also includes bass distortion, ambience and global edits.
- `make check` validates the MIDI note pairs and checks that both audio masters decode.
- `make clean` removes compiled code, renders, MIDI and temporary arrays in this project. Copy any renders you want to keep before cleaning.

## Arrangement

| Bar from zero | Time | Cue |
| --- | --- | --- |
| 0 | 0:00 | Telephone motif, static and detuned chords |
| 16 | 0:21 | First break and sustained sub |
| 32 | 0:43 | Two chopped breaks overlap |
| 48 | 1:04 | Half-time section |
| 56 | 1:15 | Exposed wordless voice |
| 72 | 1:36 | Distorted kick pattern |
| 88 | 1:57 | Main theme returns |
| 104 | 2:19 | Final crescendo |
| 120 | 2:40 | Drum tape winds down |

## Editing

Time is in sixteenth notes, 3,675 samples per step. Edit the score and run `make drop` again. The Makefile reuses unchanged parts. Keep the generated render directory together or run a clean build if you remove an intermediate file.

| Source | Role |
| --- | --- |
| score.py | Chord cycles, tuned noise, choir and telephone motif |
| strings.py | String modes, picking, amp models and feedback |
| pressure.py | Sub, detuned bass and distorted kick |
| breaks.py | Drum synthesis, two virtual recordings and slice patterns. A letter triggers a slice, a dot lets it play and a dash closes it. |
| space.py | Reversed grains, noise and convolution rooms |
| mixdown.py | Stereo movement, beat edits, dynamics and limiting |
| engine.py and synth.cpp | Timing, note recording, oscillators, filters and audio helpers |
| compile_score.py and verify_midi.py | Assemble the MIDI sequence and check it |
