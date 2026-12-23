"""Create the 15 playable versions of the five instruments, with relative WAV paths."""
from map_ep import *
from scipy.io import wavfile
from bank import BANK
from zipfile import ZipFile,ZIP_DEFLATED
from concurrent.futures import ProcessPoolExecutor
PATH=BUILD/'Instruments'
spec={
 'concourse':(5,2.65,.22,['Felt','Worn','Bright']),
 'skylight':(4,3.4,.105,['Air','Scoop','Overblown']),
 'directory':(4,1.7,.24,['Atrium','Long','Short']),
 'mandible':(3,1.09,.037,['Growl','Open','Double']),
 'shear':(3,1.09,.037,['Tear','Rise','Comb'])}
def kitfile(inst):
    step,d,release,settings=spec[inst]
    lo,hi=BANK[inst][1:3]
    root=list(range(lo,hi+1,step))
    if hi-root[-1]>=step/2:root.append(hi)
    dest=PATH/inst.title(); (dest/'WAV').mkdir(exist_ok=True,parents=True)
    for var,label in enumerate(settings):
        lines=['<group> loop_mode=no_loop ampeg_attack=0.001 ampeg_release='+str(release)+' volume=-4']
        for i,m in enumerate(root):
            low=lo if i==0 else 1+(root[i-1]+m)//2
            high=hi if i==len(root)-1 else (m+root[i+1])//2
            src=f'WAV/{inst}_{var}_{m}.wav'
            x=note(inst,m,d,.92,var,0)
            pcm=np.rint(np.clip(x*1.24,-1,1)*32767).astype('int16')
            wavfile.write(dest/src,S,pcm)
            lines.append(f'<region> sample={src} pitch_keycenter={m} lokey={low} hikey={high}')
        (dest/(inst.title()+' '+label+'.sfz')).write_text('\n'.join(lines)+'\n')
    return inst,len(root)*3
if __name__=='__main__':
    with ProcessPoolExecutor(3) as pool:print(list(pool.map(kitfile,spec)))
    (PATH/'README.txt').write_text("""LIMINAL / SUBLIMINAL   |   Instrument bank

Open an SFZ file in a compatible sampler. Keep the WAV folder next to its
three presets. The WAVs can also be dropped into a DAW on their own.
Stereo, 48 kHz, 16-bit. The final number is the root MIDI note. C4 is 60.

Concourse   36-91   Wavering upright, three levels of tape colour
Skylight    57-88   Side-blown flute with breath and a delayed vibrato
Directory   60-94   Chime reflected between ceiling speakers
Mandible    26-48   FM bass with a moving pair of resonances
Shear       26-48   Reese bass with a moving comb filter and wavefolding

These are finite samples. The bass gestures are timed for short phrases.
The source version of each instrument adapts to note duration, touch and
take number. Run library.py in the source package to recreate this bank.
""")
    with ZipFile(BUILD/'LIMINAL-SUBLIMINAL-Instruments.zip','w',ZIP_DEFLATED) as z:
        for f in sorted(PATH.rglob('*')):
            if f.is_file(): z.write(f,Path('LIMINAL-SUBLIMINAL-Instruments')/f.relative_to(PATH))
