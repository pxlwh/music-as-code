# LIMINAL / SUBLIMINAL

Two continuous 3-minute tracks at 176 BPM. The first half is atmospheric jungle built around a school-holiday memory of an empty mall. The second half moves the same four bell notes down four octaves and plays them on a pair of neurofunk bass synths. All audio is synthesized.

## Running the score

Run `bash LIMINAL-SUBLIMINAL/render.sh` from the top of the project. The script uses the adjacent engine folder, Python 3.12 with NumPy, SciPy and Matplotlib, g++ and FFmpeg. The five instruments below are in the engine's bank.

The continuous FLAC is in Source/build/Master.flac. The two gapless FLACs, two MP3s and chaptered MP3 appear in Source/build/release. The audio renders as one performance and splits on sample 8,640,000.

To reuse the performances while changing levels, run `bash LIMINAL-SUBLIMINAL/render.sh --mix`. Run `python3 LIMINAL-SUBLIMINAL/Source/stems.py` to export seven stereo float WAVs before mixing. To build a sampler bank from the five new instruments, run `python3 LIMINAL-SUBLIMINAL/Source/library.py`.

## Instrument design

| Bank name | Articulations | Design |
| --- | --- | --- |
| concourse | Felt, Worn, Bright | Three detuned strings per key with velocity-sensitive hammer noise, soundboard resonances and tape drift |
| skylight | Air, Scoop, Overblown | Flute with a noisy air jet, a delayed vibrato and pressure-dependent harmonics |
| directory | Atrium, Long, Short | An FM bell with a second pitch beating against it, reflected between ceiling speakers |
| mandible | Growl, Open, Double | FM oscillators through a pair of moving filters and two stages of oversampled saturation |
| shear | Tear, Rise, Comb | Detuned saws through a wavefolder, moving comb filter and an independently synthesized low fundamental |

## Score landmarks

Times refer to the continuous master.

| Time | Cue |
| --- | --- |
| 0:00 | Four notes over the mall speakers |
| 0:16 | First full jungle groove |
| 1:22 | The room empties and the piano answers the chime |
| 2:49 | Filtered bass rises under the last flute phrase |
| 3:00 | The chime becomes the bass riff |
| 4:27 | A brief return to the piano from the first track |
| 5:00 | The two bass synths trade the closing run |
| 5:54 | The mall speakers return |

