# FIREFLY / WILDFIRE

Two three-minute instrumentals at 160 BPM. Both are written as one continuous 240-bar score. The split comes at stereo frame 8,640,000, counted from zero, halfway through a single master.

## Render the EP

Allow about 3 GB of disk space and 8 GB of RAM. From the top folder of the repo:

```bash
bash FIREFLY-WILDFIRE/render.sh
```

The combined FLAC and spectrogram appear in FIREFLY-WILDFIRE/Source/build. Its release folder contains two lossless tracks, two individual 320 kbps MP3s and the continuous MP3 with chapters. MP3 encoding uses 0.85 dB of extra headroom.

## Change the music

- Source/score.py defines the thirty eight-bar sections, the drum kit, the rhythm of the kick and the edits to the breaks. Each character in a chord sequence represents a bar. E means E-flat and B means B-flat. D is the dominant seventh of G minor.
- Source/parts.py voices the chords, bass and counterpoint. The rows in the form select a different player or phrasing for each section.
- Source/melody.py contains the five themes and variations. Each note is a start position in sixteenths, MIDI pitch, and length in sixteenths. The firefly call begins on G, B-flat, F, G. The second half turns it downwards to G, D, F, B-flat.
- Source/song.py controls the mix, section levels, sidechain, room and mastering. After the first full build, run `bash FIREFLY-WILDFIRE/render.sh --mix` to change the mix while reusing the recorded parts.
- Source/publish.py handles the split, cover images, chapters and tags. To open the individual parts in a DAW, run `python3 FIREFLY-WILDFIRE/Source/stems.py` after a build. Import all seven float WAVs from build/stems at the same start time with time stretching disabled. These are pre-mix parts. Start with your faders down.
