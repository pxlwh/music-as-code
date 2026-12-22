# DISSOCIATION / DISINTEGRATION

The two pieces share a score, an instrument bank and a continuous stereo master. The sounds are synthesized in code, including the drum breaks, piano, rain and guitar textures. No external samples, plug-ins or vocal recordings are needed.

## Rebuild

In this folder, run `bash render.sh` on Linux. Use Python 3.12 with NumPy 2.3.5 and SciPy 1.17, a C++ compiler available as g++, and FFmpeg with FLAC and libmp3lame support. The original render used FFmpeg 7.1.6. Allow about 3 GB free disk space and several minutes. The script replaces generated intermediates under build and audio under release within this source folder. Keep build/cover.jpg in place.

Run `bash render.sh mix` to reuse existing chapter renders after changing splice.py or master.cpp. For a single chapter, use `PIANO_PRECISION=double python3 printmix.py 0` for chapters 0 through 13, or `python3 printmix.py 14` for chapters 14 through 30. The two passes use different oscillator precision. The output may differ slightly on other CPUs and library versions.

## Score

- score.py holds the arrangement. Each line has four eight-bar phrases. Each phrase specifies progression, beat, bass, accompaniment, lead, level and the cutoff within the last bar. The final number counts sixteenths.
- music.py holds chord voicings, the melody lines, articulations and arrangement logic. Melody events use offset.pitch.duration with MIDI pitch numbers and sixteenth-note timing.
- timbre.py synthesizes the instruments and rooms. percussion.py cuts up the virtual kit and schedules break edits and pitched kicks.
- printmix.py prints a stereo chapter with a tail for overlap. splice.py assembles the chapters and applies cut-ups, tape stops and reverse swells.
- master.cpp handles EQ, width and dynamics. deliver.py exports both individual tracks and the continuous edition. Run python3 check.py after a full render to check the decoded exports against the stereo master.
