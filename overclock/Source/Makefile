.DEFAULT_GOAL := all
PYTHON ?= python3
CXX ?= g++
export OPENBLAS_NUM_THREADS=1
export OMP_NUM_THREADS=1
tags = -metadata title=overclock -metadata genre="Happy Hardcore" -metadata TBPM=175 -metadata TKEY=Bm -metadata comment="175 BPM | B minor"

.PHONY: all clean drop check drums
all: overclock.mp3 overclock.wav overclock.mid
drop: all

synth.so: synth.cpp
	$(CXX) -std=c++17 -fPIC -shared -O3 -ffast-math -o $@ $<

render/score.json: score.py engine.py synth.so
	$(PYTHON) -u score.py

render/voice.json: voice.py score.py engine.py synth.so
	$(PYTHON) -u voice.py

render/bass.json: bass.py score.py engine.py synth.so
	$(PYTHON) -u bass.py

render/kit.json: kit.py bass.py score.py engine.py synth.so
	$(PYTHON) -u kit.py

render/chords.json: chords.py score.py engine.py synth.so
	$(PYTHON) -u chords.py

parts = render/chords.json render/score.json render/voice.json render/bass.json render/kit.json

overclock.mid: compile_score.py $(parts)
	$(PYTHON) compile_score.py

render/stairwell.npy: space.py $(parts)
	$(PYTHON) -u space.py

print.wav: mixdown.py render/stairwell.npy
	$(PYTHON) -u mixdown.py

overclock.mp3: print.wav
	ffmpeg -v error -y -i $< $(tags) -c:a libmp3lame -b:a 320k -id3v2_version 3 $@

overclock.wav: print.wav
	ffmpeg -v error -y -i $< $(tags) -af aresample=osf=s32:output_sample_bits=24:dither_method=triangular -c:a pcm_s24le $@

drums: render/kit.json
	$(PYTHON) -c "from engine import *; wavfile.write('overclock_drums.wav',R,normal(load('kit')*.62+load('kick')*.57+load('tail')*.53,.92).astype(F))"

check: all
	$(PYTHON) verify_midi.py
	ffmpeg -v error -i overclock.wav -f null -
	ffmpeg -v error -i overclock.mp3 -f null -

clean:
	rm -f synth.so print.wav overclock.mp3 overclock.wav overclock.mid overclock_drums.wav render/*.npy render/*.json

.PHONY: stems
stems: mixdown.py render/stairwell.npy
	$(PYTHON) -u mixdown.py --stems
