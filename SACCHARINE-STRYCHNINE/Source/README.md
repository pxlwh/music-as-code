# SACCHARINE / STRYCHNINE

The source folder contains the instrumental score and the tools to rebuild both tracks. No sound libraries or recorded samples are required.

## Render on Linux

Run `bash finish.sh` in this directory with Python 3, NumPy, SciPy, g++ and FFmpeg with libmp3lame and FLAC support available. The original versions were Python 3.12, NumPy 2.3.5, SciPy 1.17.0 and FFmpeg 7.1.6. Keep the supplied JPEG in build for embedding. Allow 2 GB of free disk space, about 4 GB of available RAM and several minutes. Rebuilding overwrites generated audio in Source/build and Source/release. The two FLAC masters above this folder are left alone.

The render script prints the chapters in three processes, assembles a single floating-point mix, masters it, encodes the audio, and checks the decoded files against the master. To render with less memory, replace the call to arrange.sh with `python3 engine.py $(seq 0 18)`. After a first pass, run `python3 engine.py 8 9` to print only the two chapters surrounding the handoff, then `bash finish.sh mix` to reassemble all chapters.

## Change the music

- score.py lists 19 chapters. The first nine belong to SACCHARINE. Each row holds a BPM value and four eight-bar phrases. Each phrase sets harmony, beat, bass, accompaniment, lead, level and the cutoff in sixteenths for its last bar.
- motifs.py holds chords and tunes. Each character is a sixteenth note. A dot is a rest and a dash extends a note. The keys table maps symbols to MIDI pitch numbers. The first figure in A returns with different harmony in L and P.
- voices.py synthesizes the music box, pulse lead, detuned saws, struck metal, sweeps and kick variants. timbre.py supplies common oscillators, filters, drums and room responses.
- breaks.py plays a virtual kit into a room and chops the result. engine.py schedules the arrangement, ducking, echo and reverb.
- splice.py adds the tape effects and rhythmic cuts. master.cpp runs the continuous stereo master. deliver.py writes both tracks and the continuous edition. check.py checks decoded lengths, levels and differences from the master.

The mastering automation and edits follow this arrangement. If you change the chapter count or order, update the chapter indexes and fade timings in splice.py, master.cpp and deliver.py.
