from score import durations
import numpy as np
from scipy.signal import butter,sosfilt,oaconvolve
S=48000
cue=np.rint(np.cumsum([0]+durations)*S).astype(int)
def at(i,b):return cue[i]+round(durations[i]*b*S/32)
def ramp(n):return np.linspace(0,1,n,dtype='f')[:,None]
def span(i,b,d):return audio[at(i,b):at(i,b+d)]
def fade(y,z,ms):
 n=min(len(y)//2,ms*48)
 z[:n]=z[:n]*ramp(n)+y[:n]*(1-ramp(n))
 z[-n:]=z[-n:]*(1-ramp(n))+y[-n:]*ramp(n)
 y[:]=z
def forward(i,b,d):
 start=at(i,b);x=audio[start:at(i,b+d)];z=audio[start-len(x):start]
 y=sosfilt(butter(2,[420,5690],'bandpass',fs=S,output='sos'),x[::-1],axis=0).astype('f')
 a=oaconvolve(y[:,::-1],np.random.default_rng(i+int(b)).normal(size=(S,2)).astype('f')*.00368,axes=0)[:len(z)]
 fade(z,z+a*ramp(len(z))**1.34,25)
def skip(i,b,d,k):
 x=span(i,b,d);a=x.copy();size=len(x)//k
 for j in range(k):
  orig=(j//3)*3
  w=x[orig*size:(orig+1)*size];s=a[j*size:(j+1)*size]
  s[:]=(w[::-1] if j%3==2 else w)*(.99-.13*(j%3))*(1-ramp(size)**4)
  s[:,j%2]*=.72
  s[:54]*=ramp(54)
 fade(x,a,3)
def halo(i,b,d):
 x=span(i,b,d)
 w=sosfilt(butter(2,[253,2120],'bandpass',fs=S,output='sos'),x,axis=0)
 w=.61*w+.61*w.mean(axis=1)[:,None]
 fade(x,w,75)
audio=np.zeros((cue[-1],2),'f')
for n in range(8):
 a=np.load('build/%02d.npy'%n)
 z=audio[cue[n]:cue[n]+len(a)]
 z+=a[:len(z)]
for i,b in [(0,8),(0,16),(1,0),(1,16),(2,0),(2,16),(3,0),(3,16),(4,0),(4,8),(5,0),(6,0),(6,16),(7,0),(7,24)]:forward(i,b,1.55)
for i,b,d,k in [(0,22.75,.25,4),(1,15.5,.35,4),(1,30.5,.5,7),(2,19.75,.25,3),(3,14.75,.25,4),(3,23.5,.28,4),(4,6.5,.5,5),(4,19.75,.25,5),(4,27.5,.5,7),(5,6.5,.5,5),(5,12.25,.75,9),(5,23.75,.25,5),(5,28,.5,6),(6,22.5,.5,5),(6,30.75,.25,5),(7,7.5,.5,6),(7,13.75,.25,4)]:skip(i,b,d,k)
for i,b,d in [(0,14.75,1.2),(1,14.75,1.16),(2,22.5,1.41),(3,30.75,1.13),(4,6.75,1.11),(5,14.5,1.3),(6,13.5,2.37),(7,22.5,1.42)]:halo(i,b,d)
# A stereo delay carries the last notes across the split.
x=span(3,31,1);h=at(4,0)
w=sosfilt(butter(2,[589,4950],'bandpass',fs=S,output='sos'),x,axis=0)
for i in range(3):
 j=h+i*len(x)
 audio[j:j+len(x)]+=(w[:,::-1] if i%2==0 else w)*(.44*.49**i)*np.maximum(0,np.sin(ramp(len(x))*np.pi))**.46
# Gain rides for wide breaks and gentle arrivals
for i,shape in enumerate([
[(0,.74),(6,.83),(8,.86),(15.75,.81),(16,.97),(31.6,.9),(31.9,.63),(32,1)],
[(0,1),(16,1.04),(24,1),(31.44,.91),(31.76,.59),(32,.82)],
[(0,.9),(8,.81),(16,.74),(23,.87),(24,.94),(31.55,.92),(31.73,.51),(32,1)],
[(0,1.06),(16,1),(24,.96),(32,.89)],
[(0,.89),(6,.86),(8,1),(24,.98),(31.65,.73),(32,1)],
[(0,1),(16,1.03),(28,1),(31.33,.89),(31.61,.54),(32,.78)],
[(0,.78),(6,.77),(8,.86),(15.8,.86),(16,.999),(31.55,.99),(31.7,.61),(32,1)],
[(0,1.03),(8,.975),(16,.91),(24,.84),(28,.78),(31,.44),(32,0)]]):
 x=audio[cue[i]:cue[i+1]];x*=np.interp(np.linspace(0,32,len(x)),*zip(*shape))[:,None]
audio[:576]*=ramp(576)
assert np.isfinite(audio).all()
audio.tofile('build/premaster.raw')
