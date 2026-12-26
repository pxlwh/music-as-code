"""The recordings this song plays with. None are in this repo: this gets them from where they live and checks each one. python sounds.py

guitar   FreePats FSBS direct, a real electric guitar straight off its bridge pickup. CC0
kit      MuldjordKit by Lars Muldjord, FreePats version. CC BY 4.0. Drum samples provided by DrumGizmo.org
amps     captures of real guitar amps by the Neural Amp Modeler community, from pelennor2170/NAM_models. GPL 3.0
speaker  a 4x12 guitar cabinet measured by jesterdyne on Freesound. CC0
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
