"""Splits build/master.raw at the join into two 24-bit FLACs, and one 320k MP3 with chapters."""
import subprocess as sp
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from timeline import S, LENGTH

ALBUM = "PERIHELION / APHELION"
NAMES = ("PERIHELION", "APHELION")
OUT = Path("..")
FLAC = [OUT / f"{i + 1:02d} - {n}.flac" for i, n in enumerate(NAMES)]
MP3 = OUT / "PERIHELION-APHELION.mp3"
EDGE = (0, LENGTH[0], sum(LENGTH))


def export(i):
    args = ["ffmpeg", "-y", "-loglevel", "error", "-f", "f32le", "-ar", str(S), "-ac", "2", "-i", "build/master.raw", "-i", "../Cover.png"]
    if i < 2:
        args += ["-af", f"atrim=start_sample={EDGE[i]}:end_sample={EDGE[i + 1]},asetpts=PTS-STARTPTS",
                 "-map", "0:a", "-c:a", "flac", "-compression_level", "8", "-sample_fmt", "s32", "-bits_per_raw_sample", "24",
                 "-metadata", f"title={NAMES[i]}", "-metadata", f"track={i + 1}/2"]
    else:
        args += ["-i", "build/chapters.txt", "-map", "0:a", "-map_chapters", "2", "-c:a", "libmp3lame", "-b:a", "320k",
                 "-id3v2_version", "3", "-metadata", f"title={ALBUM}"]
    path = FLAC[i] if i < 2 else MP3
    args += ["-map", "1:v", "-c:v", "copy", "-disposition:v", "attached_pic"]
    sp.run(args + ["-metadata", f"album={ALBUM}", "-fflags", "+bitexact", str(path)], check=True)
    return f"{path}  {path.stat().st_size / 1e6:.1f} MB"


if __name__ == "__main__":
    assert Path("build/master.raw").stat().st_size == EDGE[2] * 8
    Path("build/chapters.txt").write_text(";FFMETADATA1\n" + "".join(
        f"[CHAPTER]\nTIMEBASE=1/{S}\nSTART={EDGE[i]}\nEND={EDGE[i + 1]}\ntitle={NAMES[i]}\n" for i in (0, 1)))
    with ThreadPoolExecutor(3) as pool:
        print(*pool.map(export, range(3)), sep="\n")
