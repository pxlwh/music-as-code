"""python render.py SONG_DIR [classic|bright] [SECTION ...]

Plays every section, joins and edits them, and writes build/BANK/premaster.raw in the song folder.
"""
import importlib, sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))


def load(folder):
    sys.path.insert(0, str(Path(folder).resolve()))
    return importlib.import_module("song")


def one(job):
    folder, bank, i = job
    from player import Player
    p = Player(load(folder), importlib.import_module(bank), i)
    x = p.play(); out = Path(folder) / "build" / bank
    np.save(out / f"{i:02d}.npy", x)
    return p.sec.name + "  " + " ".join(f"{k} {np.sqrt(np.mean(v * v)):.3f}" for k, v in p.stems.items())


def join(song, out):
    from edits import Editor, ramp
    form = song.form; a = np.zeros((form.length, 2), "f")
    for i in range(len(form.sections)):
        x = np.load(out / f"{i:02d}.npy"); z = a[form.cue[i]:form.cue[i] + len(x)]; z += x[:len(z)]
    song.edit(Editor(a, form))
    a[:576] *= ramp(576)
    assert np.isfinite(a).all()
    a.tofile(out / "premaster.raw")
    np.savetxt(out / "edges.txt", [0, form.split(), form.length], "%d")


if __name__ == "__main__":
    folder, bank = sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else "bright"
    song = load(folder); out = Path(folder) / "build" / bank; out.mkdir(parents=True, exist_ok=True)
    todo = [song.form.index[n] for n in sys.argv[3:]] or range(len(song.form.sections))
    if bank != "classic": importlib.import_module("voices")          # compiles the kernels once
    with ProcessPoolExecutor(4) as pool:
        for line in pool.map(one, [(folder, bank, i) for i in todo]): print(line, flush=True)
    join(song, out)
