import numpy as np
x=np.fromfile('build/master.raw',dtype='f').reshape(-1,48000,2)
for start in [0,23,56,100,126,143,190,214]:
 y=x[start:start+14]
 z=np.mean(abs(np.fft.rfft(y*np.hanning(48000)[None,:,None],axis=1)/48000)**2,axis=(0,2))
 hz=[20,35,60,100,180,320,600,1200,2400,4800,9500,14500,20000]
 print(start,' '.join(f'{10*np.log10(z[a:b].sum()*5.33):.1f}' for a,b in zip(hz,hz[1:])))
