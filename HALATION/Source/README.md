# HALATION

Instrumental intelligent drum and bass, 168 BPM, 4/4, 48 kHz stereo, 3 minutes 54 seconds.

This is the original Python and C++ production project. It generates the audio from code, including the drum performance that gets resampled and sliced. The two cover images in `assets/` are the only external media required. No sample libraries, plug-ins or DAW are needed.

## Render on Linux

Use Bash, Python 3.12 with venv, g++ with C++17 support, and FFmpeg with ffprobe and libmp3lame. The original render used g++ 14.2 and FFmpeg 7.1.6. Allow about 2 GB of free disk for a build and 8 GB RAM for comfortable rendering.

From the extracted HALATION directory, run

```bash
python3 -m venv .venv
source .venv/bin/activate
python3 -m pip install -r requirements.txt
bash render.sh
```

The script writes the 320 kbps MP3, 24-bit FLAC and cover to `release/`. It regenerates the intermediate files in `build/` and replaces previous renders inside this project. Keep edits to artwork in `assets/`. After your first render, use `bash render.sh mix` to reuse the instrument recordings when editing only the mix or mastering.

## Edit the music

- `song.py` holds the voicings in h, the 20 eight-bar sections in song, and melodic phrases A through D. Each chord symbol spans one bar. Melody triples give the start in sixteenths within the section, MIDI pitch and length in sixteenths. Middle C is 60.
- `light.py` builds the instruments, drum voices, filters and stereo room responses. Start with keys for the electric piano, flare for the lead and sub for the bass.
- `beat.py` sets the timing, builds the kit performance at 119 BPM and slices it at 168 BPM. The k array controls ducking. Changing the tempo also requires adjusting the fixed render length N, gain automation in master.cpp and the tempo tags in export.sh.
- `air.py` synthesizes rain and passing traffic.
- `mix.py` handles levels, EQ, delays, reverb, ducking and fades. `master.cpp` processes the stereo mix. `levels.sh` measures loudness and `export.sh` encodes both audio files with artwork.
- `check.py` verifies decoded audio and embedded artwork. The optional diagnostics are `bands.py`, `measure.py` and `test.py`.

## Bring parts into a DAW

After rendering, run `python3 stems.py` to write eight stereo 32-bit floating-point WAVs into `stems/`. Allow another 720 MB. Line them up at the start of bar one at 168 BPM with time stretching off. These tracks come before the mix effects and mastering. Some peaks exceed 0 dBFS, so lower channel gains before playback. Use the rendered FLAC as your mix reference.

## Compare with the original

Run `sha256sum -c reference.sha256` after an unmodified build. The hashes cover the raw float master and both original releases. Compiler, CPU, numerical library and encoder differences can affect exact hashes. The audio and cover checks run independently of those hashes.
