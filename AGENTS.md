# Writing a song with this engine

Read `FIRST LIGHT/Source/song.py` first. It is a whole song: score, players, mix. Copy its shape.

- **Running:** Python 3.12 with NumPy, SciPy and Matplotlib, plus g++ and FFmpeg. `python "FIRST LIGHT/Source/song.py"` writes to `FIRST LIGHT/Source/build`.
- **Released songs:** never change a released song's folder.
- **Sounds:** `python engine/bank.py list` prints all 53 with their range and use. `note(name, midi, seconds, vel, var, take)`; every sound is equally loud at full velocity. Drums are `kit.hit(name, var)` and cut-up breaks are `pattern.breaks`.
- **Playing:** `play.Part` turns `(beat, midi, beats)` into a performance: `tune`, `chord` (strummed), `sing`. `lean` is ms behind the beat, `swing` .5 is straight.
- **Mixing:** `mix.mix` sets levels, clears space for lower `rank` numbers and masters. Its table shows how far each part sits under the whole; a tune under -15 is buried.
- **Bass weight:** give every bass a `body` in its `Track` (3 is thick, 1 is very thick). Without it there is a hole at 90 to 160 Hz between the sub and the buzz. In the loudest parts that band should sit within about 5 dB of 55 to 90 Hz, and lower than that sounds thin.
- **Sung words:** read `PHONETICS.md` before writing lyrics or respelling a word that comes out wrong.
- **Discoveries:** read `EUREKA.md`, and add to it when something small fixes a problem at once.
- **Text patterns:** `pattern.p("k . . k")`. **Reverb:** `space.space`.
- **Engine files:** released songs use `voices.py`, `kit.py`, `bright.py`, `pattern.py`, `space.py` and `master.cpp`. Do not change how they sound. Add new sounds to `instruments.py` and `bank.py`, then run `bank.py gains NAME` and `bank.py check NAME`.

## Before handing a song over

1. `play.clashes(parts)` says none, or every one it lists is meant.
2. True peak under -1 dB, no holes or clicks, and the loudest section is where the song means it to be.
3. No model here can hear. Numbers prove a song is clean, never that it is good. Say so, and do not claim more.
