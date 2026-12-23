"""python release.py SONG_DIR [BANK]    masters build/BANK/premaster.raw and writes the tracks beside it."""
import os, subprocess as sp, sys
from pathlib import Path
import numpy as np
from render import load
from form import S

HERE = Path(__file__).resolve().parent


def master(song, out):
    exe = HERE / "build/master"; exe.parent.mkdir(exist_ok=True)
    if not exe.exists() or exe.stat().st_mtime < (HERE / "master.cpp").stat().st_mtime:
        sp.run(["g++", "-O3", "-march=native", "-ffast-math", str(HERE / "master.cpp"), "-o", str(exe)], check=True)
    edges = np.loadtxt(out / "edges.txt", int)
    lines = [f"split {edges[1]}"]
    for k, v in song.MASTER.items():
        if k == "tone": lines += ["tone " + " ".join(map(str, t)) for t in v]
        else: lines.append(k + " " + " ".join(map(str, np.atleast_1d(v))))
    (out / "master.txt").write_text("\n".join(lines) + "\n")
    print(sp.run([exe, out / "premaster.raw", out / "master.raw", out / "master.txt"], check=True, capture_output=True, text=True).stdout.strip())


def export(song, out):
    top = Path(song.__file__).resolve().parent.parent; art = next(p for p in (top / "Source/build/cover.jpg", top / "Cover.png") if p.exists())
    edges = np.loadtxt(out / "edges.txt", int)
    x = np.fromfile(out / "master.raw", "f").reshape(-1, 2)
    assert len(x) == edges[-1] and np.isfinite(x).all() and abs(x).max() < 1
    for i, title in enumerate(song.TITLES):
        f = out / f"{i + 1:02d} - {title}.flac"
        sp.run(["ffmpeg", "-y", "-v", "error", "-f", "f32le", "-ar", str(S), "-ac", "2", "-i", out / "master.raw", "-i", art, "-map", "0:a", "-map", "1:v", "-c:v", "copy", "-disposition:v", "attached_pic", "-af",
                f"atrim=start_sample={edges[i]}:end_sample={edges[i + 1]},asetpts=PTS-STARTPTS", "-c:a", "flac", "-sample_fmt", "s32",
                "-bits_per_raw_sample", "24", "-metadata", f"title={title}", "-metadata", f"album={song.ALBUM}", "-metadata", f"track={i + 1}/{len(song.TITLES)}", f], check=True)
        back = np.frombuffer(sp.check_output(["ffmpeg", "-v", "error", "-i", f, "-f", "f32le", "-"]), "f").reshape(-1, 2)
        assert len(back) == edges[i + 1] - edges[i] and abs(back - x[edges[i]:edges[i + 1]]).max() < 3e-7, f
        sp.run([sys.executable, HERE / "listen.py", f, "--out", out, "--name", f"Spectrogram - {title}"], check=True, stdout=sp.DEVNULL)
        print(f)


if __name__ == "__main__":
    folder = Path(sys.argv[1]).resolve(); out = folder / "build" / (sys.argv[2] if len(sys.argv) > 2 else "bright")
    os.chdir(out); song = load(folder)
    master(song, out); export(song, out)
