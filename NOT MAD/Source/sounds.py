"""The one recording this song plays with, a real snare drum hit 56 times. It is not in this repo: this gets it from where it lives and checks each file. python sounds.py

kit      MuldjordKit by Lars Muldjord, FreePats version. CC BY 4.0. Drum samples provided by DrumGizmo.org
"""
import hashlib, json, urllib.request as U; from concurrent.futures import ThreadPoolExecutor; from pathlib import Path
H = Path(__file__).resolve().parent; HERE = H / "build" / "sounds"; LIST = json.loads((H / "sounds.json").read_text())

def get(q):
    name, (url, want) = q; f = HERE / name
    if f.exists(): return
    x = U.urlopen(U.Request(url, headers={"User-Agent": "Mozilla/5.0"}), timeout=60).read()
    if hashlib.sha256(x).hexdigest() != want: raise SystemExit(f"{name} is not the file this song was made with")
    f.parent.mkdir(parents=True, exist_ok=True); t = f.with_suffix(".part"); t.write_bytes(x); t.rename(f)
def fetch():
    with ThreadPoolExecutor(12) as p: list(p.map(get, LIST.items()))
if __name__ == "__main__": fetch(); print(len(LIST), "files in", HERE)
