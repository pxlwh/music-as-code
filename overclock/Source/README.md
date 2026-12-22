# overclock

Original 175 BPM happy hardcore / hardstyle track in B minor. The four-beat grid stays fixed for all three minutes, including the triplet section. Each sixteenth is exactly 3,780 samples at 44.1 kHz. The main synth plays mostly between D4 and B4, with a second oscillator group an octave below. A short D5 caps two phrases. The kick follows the root in the harder sections.

| Time | Cue |
| --- | --- |
| 0:00 | You can't just overclock a human heart |
| 0:22 | First drop with offbeat bass |
| 0:44 | Reverse bass and filter riff |
| 0:55 | Triplet switch |
| 1:06 | Piano and vocoder |
| 1:17 | Four-on-the-floor under the voice |
| 1:39 | Pitched hardstyle kicks |
| 2:01 | Reverse bass reprise |
| 2:12 | Heart rate critical |
| 2:23 | Final drop with both kick patterns |
| 2:45 | Outro |

## Render on Linux

The build generates the instrumental sounds from oscillators and noise. FFmpeg's Flite filter provides the synthetic slt speaking voice and the words that drive the vocoder. No samples or remote services are needed during rendering.

Tested with Python 3.12, NumPy, SciPy, g++, GNU Make and FFmpeg with libflite and libmp3lame. Allow about 3 GB of free disk space and several GB of RAM.

On Ubuntu, install the build tools if needed. Run the following in the extracted overclock folder.

```sh
sudo apt install build-essential ffmpeg python3-venv
ffmpeg -hide_banner -f lavfi -i "flite=text=test:voice=slt" -f null -
python3 -m venv .venv
source .venv/bin/activate
python3 -m pip install -r requirements.txt
make -j3 check
```

- `make` renders a stereo 24-bit WAV master, a 320 kbps MP3 and a type 1 MIDI with a conductor track and twelve instrument parts. Use `make -j3` to build in parallel.
- `make check` also validates MIDI event pairing and decodes both masters.
- `make stems` writes seven full-length stereo float WAVs. They use a common gain of 0.5 for headroom. Import at time zero with stretching and normalization off. For an exact rebuild on the same machine, double the sum of the float stems and pass it to the master function in mixdown.py. The downloadable stem pack uses the same levels in 24-bit FLAC.
- `make drums` exports a normalized preview of the kick, tail and kit.
- `make clean` removes cached instrument parts, synth.so, the MIDI file, drum preview and main audio renders. It keeps the stems directory. Use a clean build if you delete a cached array.

The MIDI carries timing, note velocities, drum triggers, sung pitches and section markers. Use the stems for the spoken lines, vocoder sound, pitch slides, processing and effects. The effects stem includes reverb and delay from the other parts. Floating-point details and Flite pronunciation can vary by machine.

## Edit the track

| File | Controls |
| --- | --- |
| score.py | Chord changes, hook variants, slides and low answers |
| bass.py | Pitched kick, reverse bass, sub and offbeat patterns |
| kit.py | Claps, hats, snare rolls and tom fills |
| chords.py | Piano, pads, saw chords and filter riff |
| voice.py | Dialogue, words, sung pitches, consonants and vocoder |
| space.py | Heartbeat, spin-ups, crashes and ambience |
| mixdown.py | Balance, kick distortion, ducking, stems and master |
| engine.py and synth.cpp | Clock, MIDI events, filters and oscillators |
| compile_score.py and verify_midi.py | MIDI assembly and checks |

The score indexes bars from zero. The first drop begins at bar 16 in the code and bar 17 in a DAW that starts at 1. The syllable "base" in the vocoder code supplies the pronunciation for "bass."
