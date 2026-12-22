"""Assemble part files into a standard type 1 MIDI sequence."""
import json
from engine import Path,midi,saveMidi
for part in ['breaks','strings','score','pressure']:
    tracks=json.loads(Path('render/'+part+'.json').read_text())
    for k,v in tracks.items():midi[k].extend(v)
saveMidi()
