from pathlib import Path
import re,wave
folder=Path('build/Samples')
wavs=list(sorted(folder.glob('*.wav')))
assert len(wavs)==35
tuned={};used=set()
for p in wavs:
 with wave.open(str(p)) as w:
  assert w.getframerate()==48000 and w.getnchannels() in (1,2) and w.getsampwidth()==2 and w.getnframes()>0
 m=re.fullmatch('(.+) C([1-5])',p.stem)
 if m:tuned.setdefault(m[1],[]).append((int(m[2])*12+12,p.name))
for inst,ranges in tuned.items():
 patch=['<group> loop_mode=no_loop volume=-11 ampeg_attack=0.002 ampeg_release=0.33']
 for j,(note,file) in enumerate(ranges):
  lo=note-(6 if j else 12)
  hi=note+(5 if j<len(ranges)-1 else 12)
  patch.append(f'<region> lokey={lo} hikey={hi} pitch_keycenter={note} sample={file}')
  used.add(file)
 (folder/(inst+'.sfz')).write_text('\n'.join(patch)+'\n')
kit=['Kick','Break Kick','Snare','Clap','Rim Snare','Tom','Closed Hat','Wood','Open Hat','Ghost','Ride','Crash','Bubbles']
patch=['<group> loop_mode=one_shot volume=-7']
for i,key in enumerate(kit,36):
 file=key+'.wav';used.add(file)
 patch.append(f'<region> key={i} sample={file}')
(folder/'Current Kit.sfz').write_text('\n'.join(patch)+'\n')
assert used=={p.name for p in wavs}
print(len(tuned)+1,'SFZ presets,',len(used),'unique WAVs')
