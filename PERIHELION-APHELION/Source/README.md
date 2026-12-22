# PERIHELION / APHELION, source

Everything in the record is computed here. There are no samples.

## Rebuild

    bash render.sh          # everything
    bash render.sh mix      # keep the rendered chunks, redo join, master, export and checks

It needs g++, ffmpeg and Python 3.12 or newer with numpy and scipy. Set `PYTHON` to use a virtualenv. A full build
takes about a minute and a half with three processes and writes about 2.2 GB of
stems to `build/`, which can be deleted afterwards. The two FLACs and the MP3 go to the parent folder.

`WORKERS` sets the number of processes. `LUFS1` and `LUFS2` set the loudness of each part.

## Files

| File | What it does |
|---|---|
| `timeline.py` | Tempo and time. Turns a position in sixteenth notes into seconds. The 4:3 changes of beat at both joins come from here. |
| `score.py` | Every note, drum style, transition and level. Run it to check the score and print it bar by bar. |
| `voices.py` | The pitched instruments. `python voices.py NAME` tests one. |
| `strings.cpp` | The inner loops of `voices.py`. Compiled when first needed. |
| `kit.py` | Drum sounds, a synthesized drummer to cut breaks from, and the grooves. |
| `stage.py` | Renders eight-bar chunks into stems with sidechain, echo and reverb. `python stage.py PART BAR0 BAR1` renders a few bars. |
| `join.py` | Puts the chunks on one loop and adds stutters, tape stops, filters, levels and the width of the builds in part one. |
| `master.cpp` | Tone, levelling, loudness per part and the limiter. |
| `deliver.py` | Writes the FLACs and the MP3. |
| `check.py` | Checks length, joins, clicks, peaks, loudness and balance. `python check.py chunks` checks that chunks add up to one long render. |

## After changing something

* A new long lead note that is a semitone from a chord tone stops `score.py` until it is listed in `INTENDED`.
* After changing the tone of a voice, run `python voices.py gains NAME` and paste the line into `GAIN`.
