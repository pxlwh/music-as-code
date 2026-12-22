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
def tape(a,i,b,d,steps):
 y=a[span(i,b,d)];n=len(y)
 f=np.interp(np.linspace(0,1,n),np.linspace(0,1,len(steps)),steps)
 v=np.cumsum(2**(f/12));v=v*(n-2)/v[-1]
 z=v.astype(int);r=(v-z)[:,None]
 xf(y,y[z]*(1-r)+y[z+1]*r,.003)
def gate(a,i,b,d,count):
 y=a[span(i,b,d)]
 r=np.arange(len(y))/len(y)
 p=(r*count)%1
 y*=np.clip(np.minimum(p/.063,(.74-p)/.11),.13,1)[:,None]
def edit(a):
 for i,b in [(0,6),(0,22),(1,14),(2,14),(3,30),(4,14),(5,6),(6,14),(7,14),(8,14),(8,30),(9,14),(11,6),(12,30),(13,22),(15,14),(16,14),(18,26)]:
  wash(a,i,b,2)
 for i,b,d in [(0,23.5,.5),(1,31,.65),(3,22.75,.25),(4,14,1.9),(5,23,.91),(6,30,1.1),(8,29,1.6),(10,22.75,.25),(11,31,.8),(13,22,.8),(15,14.75,.25),(16,7.5,.5),(17,14.5,.5),(18,23,.84)]:
  distant(a,i,b,d)
 for i,b,d in [(3,31,.58),(5,31,.62),(8,15.5,.45),(10,31,.63),(12,30.75,.79),(14,31,.57),(15,31,.66),(17,30.91,.55),(18,23.5,.49)]:
  stop(a,i,b,d)
 for i,b,d in [(0,15.75,.25),(1,10.75,.25),(2,23.75,.25),(3,6.5,.5),(5,13.75,.25),(6,23.75,.25),(7,13.5,.5),(9,15.5,.5),(10,18.5,.5),(11,22.5,.5),(12,11.75,.25),(13,19.75,.25),(14,10.5,.5),(15,12.75,.25),(17,5.5,.5),(18,20.75,.25)]:backwards(a,i,b,d)
 for i,b in [(0,7),(1,22),(3,3),(4,21),(5,5),(6,12),(7,11)]:
  tape(a,i,b+.5,.5,[0,0,3,5,0,-5,0])
 for i,b,d,k,v in [(1,19.5,.5,6,1),(2,14.75,.25,3,0),(3,6.5,.5,5,1),(5,7.5,.5,8,1),(5,28.75,.25,6,1),(6,18.5,.5,8,1),(6,27.5,.5,12,1),(7,6.75,.25,3,0),(8,23.5,.5,5,0)]:glitch(a,i,b,d,k,v)
 R=np.random.default_rng(1503)
 for i in [9,10,11,12,13,14,15,16,17,18]:
  lively=i in (10,12,14,15,17)
  for b in range(3 if i not in (13,16) else 19,31 if i!=18 else 23,4):
   if R.random()>(.84 if lively else .47):continue
   d=R.choice([.25,.5,.75] if lively else [.25,.5])
   k=int(R.choice([3,4,5,6,8] if not lively else [5,6,8,9,12]))
   glitch(a,i,b+1-d,d,k,R.integers(3))
  if lively:
   for b in [9,25]:
    tape(a,i,b,.75,[0,6,0,-8,4,0])
 for i,b in [(10,27),(11,5),(12,19),(14,11),(15,4),(17,18),(18,11)]:
  glitch(a,i,b,1,16,2)
 for i,b,count in [(4,30,8),(7,31,6),(9,22,5),(10,14,8),(11,30,9),(12,13,6),(13,21,10),(14,23,7),(15,15,12),(16,11,6),(17,27,14),(18,22,8)]:gate(a,i,b,1,count)
 # The machine slowly takes the top notes apart over the last two bars before the join.
 y=a[span(8,30,2)]
 original=y.copy()
 for j in range(16):
  q=slice(j*len(y)//16,(j+1)*len(y)//16)
  step=1+j//2;length=len(y[q]);y[q]=np.repeat(original[q][::step],step,0)[:length]
 y[:]=.46*y+.54*original
 y[-960:]=original[-960:]*ramp(960)+y[-960:]*(1-ramp(960))
 a[:220]*=ramp(220)
 n=t(18,30);a[n:]*=(1-ramp(len(a)-n))**1.26
if __name__=='__main__':
 print(mark/S)
 a=np.zeros((mark[-1],2),'f')
 for i,x in enumerate(mark[:-1]):
  chunk=np.load('build/%02d.npy'%i)
  y=a[x:x+len(chunk)];y+=chunk[:len(y)]
 assert np.isfinite(a).all()
 edit(a)
 a.tofile('build/premaster.raw')
