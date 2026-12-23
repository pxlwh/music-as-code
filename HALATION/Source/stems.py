"""Export aligned pre-mix instruments after running render.sh."""
from pathlib import Path
import numpy as np
from scipy.io import wavfile

root = Path(__file__).resolve().parent
dest = root / "stems"
dest.mkdir(exist_ok=True)
names = {
    "d": "01 Drums",
    "bass": "02 Bass",
    "el": "03 Electric piano",
    "pad": "04 Pads",
    "lead": "05 Melody",
    "top": "06 Upper voices",
    "fx": "07 Reverses",
    "street": "08 Rain and traffic",
}
for bus, title in names.items():
    samples = np.load(root / "build" / (bus + ".npy"), mmap_mode="r")
    output = dest / (title + ".wav")
    wavfile.write(output, 48000, np.asarray(samples, dtype=np.float32))
    rate, check = wavfile.read(output, mmap=True)
    assert rate == 48000 and np.array_equal(check, samples)
    print(output.name, len(check) / rate, "seconds")
