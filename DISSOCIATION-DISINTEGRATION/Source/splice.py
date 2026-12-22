from score import plans
import numpy as np
from scipy import signal as ss
from pathlib import Path
S=48000
p=plans()
mark=np.rint(np.cumsum([0]+[S*7680/b for b,_ in p])).astype(int)
def t(i,b=0):return mark[i]+round(b*240*S/p[i][0])
def at(i,b):return t(i,b)
def span(i,b,d):return slice(t(i,b),t(i,b+d))
def ramp(n):return np.linspace(0,1,n,dtype='f')[:,None]
def xf(y,v,k=.018):
 n=min(round(k*S),len(y)//2)
 v[:n]=v[:n]*ramp(n)+y[:n]*(1-ramp(n))
 v[-n:]=v[-n:]*(1-ramp(n))+y[-n:]*ramp(n)
 y[:]=v
def stop(a,i,b,d):
 y=a[span(i,b,d)];n=len(y);r=ramp(n).ravel()
 pos=(r-.5*r*r)*n
 q=pos.astype(int);f=(pos-q)[:,None]
 xf(y,((1-f)*y[q]+f*y[q+1])*(1-ramp(n)**3),.004)
def glitch(a,i,b,d,k,mode):
 y=a[span(i,b,d)];m=len(y);l=m//k
 out=y.copy()
 for j in range(k):
  v=out[j*l:(j+1)*l]
  x=y[:l] if mode==0 else y[l*((j//3)*3):l*((j//3)*3+1)]
  if (j%3==2 and mode>0) or (mode==2 and j%4==3):x=x[::-1]
  v[:]=x*(1-.26*(j%3))*(1-ramp(l)**5)
  if mode==2:
   v[:]=np.round(v*19)/19
   v[:,j%2]*=.43
  v[:64]*=ramp(64)
 xf(y,out,.0016)
def backwards(a,i,b,d):
 y=a[span(i,b,d)];xf(y,y[::-1].copy(),.006)
def distant(a,i,b,d):
 y=a[span(i,b,d)]
 w=(ss.sosfilt(ss.butter(2,[273,2640],fs=S,btype='bandpass',output='sos'),y,axis=0)*1.13).astype('f')
 w+=w.mean(axis=1)[:,None]*.32
 xf(y,w,.045)
def wash(a,i,b,d):
 y=a[span(i,b,d)]
 z=a[t(i,b+d):t(i,b+d)+len(y)]
 w=ss.sosfilt(ss.butter(2,[386,6120],fs=S,btype='bandpass',output='sos'),z[::-1],axis=0)
 v=ss.oaconvolve(w[:,::-1],np.random.default_rng(i+int(b)).normal(size=(S,2)).astype('f')*.0045,axes=0)[:len(y)]
 xf(y,y+v*(ramp(len(y))**1.47),.033)
def edit(a):
 # Reverse reverb carries future phrases backwards into the acoustic sections
 for i,b in [(0,13),(1,13),(2,29),(4,13),(5,29),(6,13),(8,29),(9,13),(10,29),(12,13),(13,29),(14,13),(18,29),(19,13),(24,13),(26,29),(29,29)]:
  wash(a,i,b,3)
 for i,b,d in [(1,6,1.86),(3,31,.69),(5,15,.82),(7,14,1.79),(8,31,.79),(10,31,.65),(12,30,1.83),(14,22,1.82),(17,30,1.5),(20,30,1.64),(22,23,1),(25,15,1),(27,30,1.6),(30,7,.82)]:
  distant(a,i,b,d)
 for i,b,d in [(3,31,.54),(6,15.75,.25),(8,31.4,.56),(12,31,.9),(14,23.4,.55),(18,31,.89),(21,31,.9),(23,31.15,.79),(26,31.25,.7),(28,30.75,.9),(29,31,.78)]:
  stop(a,i,b,d)
 for i,b,d in [(1,23.75,.25),(2,30.5,.25),(6,22.75,.25),(7,23.5,.25),(11,14.5,.5),(13,31,.5),(14,29.75,.25),(16,14.75,.25),(17,6.5,.5),(18,27,.5),(20,23,.5),(21,21.5,.5),(23,19,.75),(25,27,.5),(26,11,.5),(27,7.5,.5),(28,7.25,.75),(29,14.25,.75)]:backwards(a,i,b,d)
 for i,b,d,k,v in [(3,14.75,.25,3,0),(6,29.5,.5,5,1),(10,23.75,.25,4,1),(11,22.5,.5,6,1),(14,15.5,.48,7,1)]:glitch(a,i,b,d,k,v)
 R=np.random.default_rng(959)
 for i in [15,16,17,18,20,21,22,23,25,26,27,28,29]:
  hard=i in [15,18,22,23,26,28]
  for b in range(3,32,4):
   if R.random()>(.9 if hard else .5):continue
   d=R.choice([.25,.5,.75] if hard else [.25,.5])
   k=int(R.choice([3,4,5,6,8] if not hard else [5,6,8,9,12]))
   glitch(a,i,b if b%8==7 else b+1-d,d,k,R.integers(3))
 for i,b in [(15,18),(17,14),(22,26),(23,10),(26,18),(28,14),(29,18)]:
  glitch(a,i,b,1,16,2)
 for i,b in [(15,30),(17,29),(22,13),(23,28),(26,29),(28,22)]:
  y=a[span(i,b,1)]
  w=y.copy();l=len(y)
  for j in range(8):
   q=slice(j*l//8,(j+1)*l//8);rate=1+j
   w[q]=np.repeat(y[q][::rate],rate,0)[:len(w[q])]
  xf(y,.8*w+.2*y)
 # final 4 bars gradually lose definition
 a[:int(S*.027)]*=ramp(int(S*.027))
 n=t(30,26);a[n:]*=(1-ramp(len(a)-n))**1.56
if __name__=='__main__':
 print(mark/S,flush=True)
 a=np.zeros((mark[-1],2),'f')
 for i,x in enumerate(mark[:-1]):
  chunk=np.load('build/%02d.npy'%i)
  y=a[x:x+len(chunk)];y+=chunk[:len(y)]
 assert np.isfinite(a).all()
 edit(a)
 a.tofile('build/premaster.raw')
