# PELAGIC / ABYSSAL

## Instruments

The Instruments folder has 35 WAVs and 12 SFZ presets. Open a preset with an SFZ sampler, keeping the WAVs beside it, or drag individual sounds into a DAW. The samples are 16-bit PCM at 48 kHz. The numbered FLAC masters are 24-bit.

Pitched presets use C4 for MIDI 60. The keys and strings are finite notes with natural tails. Bent Resonator starts at the designated pitch and slides down. Echo includes reflected pings. Floating Grains and Suspended Glass are textures built from a single pitch. Current Kit maps MIDI notes 36 through 48 in this order.

Kick, break kick, snare, clap, rim snare, tom, closed hat, wood, open hat, ghost, ride, crash, bubbles.

## Rebuild

In the Source folder run `bash finish.sh` on Linux with Python 3.12, NumPy, SciPy, g++ and FFmpeg with FLAC and libmp3lame support. Allow 1.5 GB of disk space and a few minutes. The build writes fresh audio to Source/build and Source/release, replacing any previous renders there and leaving the masters in the parent directory untouched. The two cover files under build are used for embedding.

- score.py holds the notes and scene order. Each row represents eight bars with a chord sequence, rhythm, bass, accompaniment, melody, gain and final cutoff in sixteenths. A dash holds a note and a dot marks a rest.
- strings.cpp runs the fractional-delay waveguides. reef.py builds the instrument voices, grain clouds, spectral freezes and reverberation. currents.py makes the drum membranes, snare wires and cymbal modes, plays them into a virtual room and slices the recorded break.
- sea.py writes eight sections with overlapping tails. join.py blends them, freezes the last surface phrase across the join and submerges the bright frequencies. master.cpp processes the shared stereo master. deliver.py writes the tracks, chaptered continuous MP3 and covers. check.py compares the decoded releases to the master.
- samples.py and patches.py generate the WAV bank and the SFZ mappings in Source/build/Samples.

After the first render, edit one section with `python3 sea.py 3` and reassemble using `bash finish.sh mix`. The first four sections are numbered 0 through 3, the last four 4 through 7.
