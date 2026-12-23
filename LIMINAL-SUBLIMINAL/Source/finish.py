"""Last-pass low-mid shaping after the automatic bass balance, before splitting."""
from pathlib import Path
from scipy.ndimage import maximum_filter1d, uniform_filter1d
from scipy.signal import resample_poly
from map_ep import BUILD,S,np
from voices import peq
import subprocess as sp
f=BUILD/'Suite.flac'
x=np.frombuffer(sp.check_output(['ffmpeg','-v','error','-i',str(f),'-f','f32le','-']),dtype='f').reshape(-1,2).copy()
# Crossfade the filter over four seconds around the transition, then release at the coda.
section=x[178*S:]
blend=np.interp(np.arange(len(section))/S,[0,4,165,176],[0,1,1,0])[:,None]
section+=blend*(peq(section,125,2.1,3.75)*.965-section)
# Shared gain for L/R. Measure at 4x with overlapping windows, preserve image.
pk=[]
for t in range(0,len(x),S*10):
    a=max(0,t-64);b=min(len(x),t+S*10+64)
    s=resample_poly(x[a:b],4,1,axis=0)
    pk.extend(abs(s[(t-a)*4:(t-a+10*S)*4]).reshape(-1,192,2).max(axis=(1,2)))
peak=maximum_filter1d(np.array(pk),19)
g=np.minimum(1.,.844/np.maximum(peak,1e-6))
g=uniform_filter1d(uniform_filter1d(g,7),7)
for i in range(1,len(g)):
    g[i]=min(g[i],g[i-1]+.018*(1-g[i-1]))
for i in range(0,len(x),10*S):
    w=x[i:i+10*S]
    w*=np.interp((np.arange(len(w))+i)/48-.5,np.arange(len(g)),g)[:,None]
print('maximum gain reduction',-20*np.log10(min(g)),flush=True)
sp.run(['ffmpeg','-v','error','-y','-f','f32le','-ar',str(S),'-ac','2','-i','-','-metadata','title=LIMINAL / SUBLIMINAL','-c:a','flac','-sample_fmt','s32','-bits_per_raw_sample','24',str(BUILD/'Master.flac')],input=x.tobytes(),check=True)
