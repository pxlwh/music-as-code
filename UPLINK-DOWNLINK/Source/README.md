# UPLINK / DOWNLINK

The two instrumentals share a stereo master, split at exactly 176 seconds. All instruments, percussion and ambience are synthesized. The cover files are supplied for embedding.

## Rebuild

From this folder run `bash finish.sh` on Linux with Python 3.12, NumPy, SciPy, g++ and FFmpeg with libmp3lame and FLAC support. The render uses two processes. Allow 1.5 GB of disk space and a few minutes. The script regenerates the audio inside this folder's build and release directories, overwriting prior renders there. It leaves the two masters in the parent folder alone.

## Edit

- score.py contains the chords, tunes, durations and arrangement. A row covers eight bars. Its entries give the chord sequence, rhythm, bass, backing, tune and lead, cut point for the last bar and gain.
- For the tunes, one character is a sixteenth note. Lowercase and uppercase letters mark different octaves. A dash holds a note and a dot leaves space.
- sound.py defines the instruments and a virtual drum room. play.py arranges the sounds, cuts the breaks and applies the effects.
- join.py overlaps the sections and carries the echoes through the transition. master.cpp shapes the final sound. deliver.py splits the master, writes the metadata and embeds the covers. check.py decodes the exports and compares them to the master.

To change one section, run `python3 play.py 3` after a full render. Use section numbers 0–3 for the first piece and 4–7 for the second. Run `bash finish.sh mix` to reassemble, master, export and check the files.
