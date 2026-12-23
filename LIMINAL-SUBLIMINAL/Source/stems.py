"""Export aligned dry parts as floating point audio, before the mixer."""
from pathlib import Path
import numpy as np
from scipy.io import wavfile
out=Path(__file__).resolve().parent/'build'
(out/'stems').mkdir(exist_ok=True)
for part in ('kit','flute','piano','reflections','haze','low','neuro'):
    data=np.load(out/(part+'.npy'),mmap_mode='r')
    wavfile.write(out/'stems'/(part+'.wav'),48000,data[:360*48000])

