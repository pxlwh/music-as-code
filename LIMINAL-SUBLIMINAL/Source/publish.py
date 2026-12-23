"""Split a single 48 kHz render at an exact sample boundary and tag all files."""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import subprocess as sp
HERE = Path(__file__).resolve().parent
OUT = HERE / "build" / "release"
OUT.mkdir(exist_ok=True,parents=True)
cut = 180 * 48000
names = ["LIMINAL", "SUBLIMINAL", "LIMINAL-SUBLIMINAL"]
album = "LIMINAL / SUBLIMINAL"
meta = HERE / "build" / "chapters.txt"
meta.write_text(";FFMETADATA1\n"+"".join(
    f"[CHAPTER]\nTIMEBASE=1/48000\nSTART={cut*i}\nEND={cut*(i+1)}\ntitle={name}\n"
    for i,name in enumerate(names[:2])))
def export(j):
    i=j%3
    flac=j>2
    path = OUT / (names[i]+(".flac" if flac else ".mp3"))
    args = ["ffmpeg","-nostdin","-v","error","-y","-i",str(HERE/"build"/"Master.flac"),
            "-i",str(HERE.parent/"Cover.png" if flac else HERE/"cover.jpg")]
    if i==2:args+=["-i",str(meta),"-map_chapters","2"]
    args+=["-map","0:a","-map","1:v","-map_metadata","-1","-c:v","copy",
           "-disposition:v","attached_pic","-metadata:s:v","title=Front cover",
           "-metadata:s:v","comment=Cover (front)","-metadata","album="+album,
           "-metadata","title="+(album if i==2 else names[i]),"-metadata","genre="+
           ["Atmospheric Drum and Bass","Neurofunk","Drum and Bass"][i],
           "-metadata",("BPM" if flac else "TBPM")+"=176","-fflags","+bitexact"]
    filt=[]
    if i!=2:
        args+=["-metadata",f"track={i+1}/2"]
        filt+=[f"atrim=start_sample={i*cut}:end_sample={(i+1)*cut}","asetpts=PTS-STARTPTS"]
    if not flac:filt+=["volume=-0.85dB"]
    if filt:args+=["-af",",".join(filt)]
    args+=(["-c:a","flac","-compression_level","6","-sample_fmt","s32","-bits_per_raw_sample","24"]
           if flac else ["-c:a","libmp3lame","-b:a","320k","-id3v2_version","3"])
    sp.run(args+[str(path)],check=True)
    print(path.name,path.stat().st_size,flush=True)
with ThreadPoolExecutor(3) as pool:
    list(pool.map(export,[2,3,4,0,1]))

