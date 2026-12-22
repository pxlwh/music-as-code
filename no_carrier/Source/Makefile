.DEFAULT_GOAL := all
PYTHON ?= python3
CXX ?= g++
export OPENBLAS_NUM_THREADS=1
export OMP_NUM_THREADS=1
tags = -metadata title=no_carrier -metadata genre=Breakcore -metadata TBPM=180 -metadata TKEY=Fm -metadata comment="180 BPM | F minor"

.PHONY: all clean drop check drums
all: no_carrier.mp3 no_carrier.wav no_carrier.mid
drop: all

synth.so: synth.cpp
	$(CXX) -std=c++17 -fPIC -shared -O3 -ffast-math -o $@ $<

render/score.json: score.py engine.py synth.so
	$(PYTHON) -u score.py

render/strings.json: strings.py score.py engine.py synth.so
	$(PYTHON) -u strings.py

render/pressure.json: pressure.py score.py engine.py synth.so
	$(PYTHON) -u pressure.py

render/breaks.json: breaks.py engine.py synth.so
	$(PYTHON) -u breaks.py

parts = render/score.json render/strings.json render/pressure.json render/breaks.json

no_carrier.mid: compile_score.py $(parts)
	$(PYTHON) compile_score.py

render/stairwell.npy: space.py $(parts)
	$(PYTHON) -u space.py

print.wav: mixdown.py render/stairwell.npy
	$(PYTHON) -u mixdown.py

no_carrier.mp3: print.wav
	ffmpeg -v error -y -i $< $(tags) -c:a libmp3lame -b:a 320k -id3v2_version 3 $@

no_carrier.wav: print.wav
	ffmpeg -v error -y -i $< $(tags) -af aresample=osf=s32:output_sample_bits=24:dither_method=triangular -c:a pcm_s24le $@

drums: render/breaks.json
	$(PYTHON) -c "from engine import *; wavfile.write('no_carrier_drums.wav',R,normal(load('kit')*.57+load('knock')*.44,.92).astype(F))"

check: all
	$(PYTHON) verify_midi.py
	ffmpeg -v error -i no_carrier.wav -f null -
	ffmpeg -v error -i no_carrier.mp3 -f null -

clean:
	rm -f synth.so print.wav no_carrier.mp3 no_carrier.wav no_carrier.mid no_carrier_drums.wav render/*.npy render/*.json
