from reef import *
from currents import drum
from scipy.io.wavfile import write
from pathlib import Path
folder=Path('build/Samples')
folder.mkdir(exist_ok=True)
def save(name,x):
 write(folder/(name+'.wav'),S,np.rint(peak(x)*28800).astype(np.int16))
for name,k,octaves in [('Pearl Piano','p',[3,4,5]),('Coral Harp','k',[3,4,5]),('Glass Rim','g',[4,5]),('Bowed Current','b',[2,3,4]),('Reef Reed','f',[4,5]),('Porcelain','c',[4,5]),('Echo','s',[4,5]),('Undertow','w',[1,2]),('Bent Resonator','r',[2])]:
 for o in octaves:save(name+' C'+str(o),tone(k,12+12*o))
for k,name in zip('KBSGJHORCTWL',['Kick','Break Kick','Snare','Ghost','Rim Snare','Closed Hat','Open Hat','Ride','Crash','Tom','Wood','Clap']):save(name,drum(k))
save('Bubbles',close(bubbles(6,170,False),.24))
save('Floating Grains C4',close(refraction(tone('k',60)[:,0],5,231,False),.24))
save('Suspended Glass C4',close(freeze(tone('g',60)[8100:,0],5,218,2150),.41))
print(len(list(folder.iterdir())))
