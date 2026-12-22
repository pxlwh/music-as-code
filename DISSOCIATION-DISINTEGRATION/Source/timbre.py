import numpy as np
from scipy import signal as ss,ndimage as nd
from functools import lru_cache as cache
from math import pi
S=48000
def tm(d):return np.arange(round(d*S))/S
def hz(n):return 440*2**((n-69)/12)
import os
if os.getenv("PIANO_PRECISION")=="double":
 def sin(p):return np.sin(2*pi*p)
else:
 def sin(p):return np.sin(np.asarray(2*pi*p,dtype=np.float32))
def saw(p):return (p-np.floor(p)-.5)*2
def ph(f):return np.cumsum(f)/S
def clip(x):return np.clip(x,0,1)
def sat(x):return np.tanh(x)
def fil(x,f,k='lowpass',n=2):return ss.sosfilt(ss.butter(n,f,k,fs=S,output='sos'),x,axis=0).astype('f')
def hp(x,f,n=2):return fil(x,f,'highpass',n)
def bp(x,l,h,n=2):return fil(x,[l,h],'bandpass',n)
def pk(x):return (x/(1e-7+abs(x).max())).astype('f')
def rms(x):return np.mean(x*x)**.5
def gate(t,a,d,r):return clip(t/a)*clip((d+r-t)/r)**1.7
def pan(x,p):return x[:,None]*np.sqrt([1-p,1+p])
def rn(seed):return np.random.default_rng(seed)
def stereo(x):return np.stack([x,x],1)
def env(t,a,d):return clip(t/a)*np.exp(-t/d)
@cache(None)
def key(n,kind=0):
 R=rn(n+kind*138); f=hz(n)
 t=tm([5.5,4.2,1.8,3.3,1.3][kind]);p=f*t
 if kind==0:
  # felt hammers, inharmonic strings with sympathetic unisons
  x=0
  for i,a in enumerate([1,.47,.29,.153,.088,.064,.021,.027,.014,.011,.008,.005],1):
   if i*f>13000:break
   u=p*i*(1+(.000064+.0000009*f/4)*i*i)**.5
   phase=R.uniform(-.088,.088)
   b=sin(u+phase)+.46*sin(u*1.00145+phase)+.37*sin(u*.99897+phase)
   x+=a*b*(.36*np.exp(-t*(i**.47)*(.38+f/840))+.64*np.exp(-t*(i**.87)*(.84+f/412)))
  x=x*.55*clip(t/.005)**.7+bp(R.normal(size=len(t)),240,4260)*env(t,.001,.017)*.24
  x+=.044*sin(p*.501)*env(t,.005,.067)
  x=fil(x,3600)
 elif kind==1:
  x=(sin(p+.132*sin(p*2.005)*np.exp(-t/.254))+.19*sin(p*2.001)+.12*sin(3.004*p)*np.exp(-t/.223))*(.89+.11*sin(t*4))*env(t,.009,1.28)
 elif kind==2:
  x=(sin(p+.18*sin(3*p)*np.exp(-t/.076))+.34*sin(p*2.003)+.15*sin(p*4.007))*env(t,.003,.32)
 elif kind==3:
  # tape-damaged lead
  q=p+.017*sin(t*5.3)*clip(t/.22)+.12*sin(t*.87)-.32*np.exp(-t/.028)
  x=.68*sin(q)+.27*sin(q*1.996)+.22*saw(q*1.004+.24)+.31*saw(q+.65)
  x=fil(x,2550)*env(t,.055,2.38)
 else:
  x=fil(saw(p)+.46*saw(2.011*p+.07)-saw(p+.32+.031*sin(t*2)),3550)*env(t,.003,.124)
 return (x*clip((t[-1]-t)/.125)).astype('f')
@cache(110)
def wash(n,mode,variant):
 R=rn(470+n+mode*102+variant*880);t=tm(3.95);f=hz(n);y=np.zeros((len(t),2))
 # orchestral pad, feedback guitars, trance, and detuned glass
 for i in range([6,4,7,3][mode]):
  p=ph(f*2**((R.uniform(-.12,.12)+.068*sin(t*R.uniform(.22,.88)+R.random())+.026*sin(5.3*t+R.random()))/12))+R.random()
  if mode==0:x=.38*saw(p)+.74*sin(p+.5)+.26*sin(p*2+.51)+.09*saw(2*p)
  if mode==1:
   x=sin(p)+.53*sin(p*2.001)+.33*sin(p*3.002)+.17*sin(p*4.001)+.16*saw(p*2+.13)
   x=sat(3.8*x+.27*sin(p*.501))*(.83+.17*sin(t*.64+R.random()))
  if mode==2:x=saw(p)+.33*saw(2*p+.1)+.29*saw(p*.5)
  if mode==3:x=sin(p+.07*sin(p*2.007))+.38*sin(p*2.001)+.17*sin(p*4.002)
  y+=pan(x,(-1)**i*R.uniform(.36,.91))
 if mode==0:y=fil(y,1130)+.33*bp(y,1260,3410)
 if mode==1:y=fil(y,1830)+.55*bp(y,1820,3500)+.18*bp(y,3500,5200)
 if mode==2:y=fil(y,3670,n=3)
 return (y*[.36,.35,.45,.36][mode]).astype('f')
@cache(96)
def low(n,style):
 t=tm(3.3); f=hz(n);p=f*t+.016*sin(1.9*t)-.023*np.exp(-t/.033)
 sub=sat(1.34*(sin(p)+.111*sin(2*p)))
 if style==0:return stereo(sub+.082*sin(p*3)).astype('f')
 mids=[]
 for i in [-1,1]:
  q=p*(1+.005*i)
  y=sat(2.6*(saw(2*q+.022*i)+.68*saw(2*p*(1-.008*i)+.19)+.43*sin(p*3)+.46*sin(p)))
  if style==1:z=fil(y,364)+bp(y,370,1160)*(.21+.14*sin(t*1.1))
  if style==2:z=fil(y,651)+bp(y,660,2800)*(.52+.31*sin(t*2.4))
  if style==3:
   z=sat(2.6*(sin(2*q+.26*sin(3*p)+.13*sin(p*2)*sin(t*2.9))+.6*saw(3*q)))
   z=fil(z,1090)+.43*bp(z,1130,3260)
  mids.append(hp(z,119,3))
 return (stereo(sub)+np.stack(mids,1)*[0,.58,.83,.83][style]).astype('f')
@cache(None)
def drum(k,v=0):
 R=rn(37001+v+sum(ord(c)*i for i,c in enumerate(k,1)))
 d=dict(k=.35,b=.31,s=.37,r=.28,h=.16,o=.45,c=2.6,w=.89,g=.22,t=.43,l=.44,m=.29)[k]
 t=tm(d);noise=lambda:R.normal(size=len(t));z=noise()
 def ring(f,d):return sin(t*f+R.random())*np.exp(-t/d)
 if k in 'kb':
  f=(51 if k=='k' else 68)+v*2
  p=ph(f+138*np.exp(-t/.016)+995*np.exp(-t/.00124)+17*np.exp(-t/.048))
  x=sin(p)+.27*sin(2.06*p+.03)*np.exp(-t/.045)+.13*sin(3.42*p)*np.exp(-t/.029)
  x=sat(1.94*x*np.exp(-t/(.092 if k=='k' else .063)))+.33*bp(z,1500,8500)*np.exp(-t/.008)
  if k=='b':x+=.3*bp(z,230,2300)*np.exp(-t/.054)+.25*ring(132,.046)
  x=hp(x,30)
 elif k in 'srg':
  w='srg'.index(k);f=[183,212,246][w]+v*8
  p=ph(f+143*np.exp(-t/.012)+463*np.exp(-t/.0014))
  body=(sin(p)+.44*sin(p*1.59)+.29*sin(p*2.13)+.17*sin(p*3.31))*np.exp(-t/[.056,.043,.032][w])
  wires=bp(z,910,13200)*.57+bp(z,1350,3380)*1.16+bp(noise(),476,1230)*.95
  wires*=np.exp(-t/[.083,.069,.045][w])*(.95+.13*sin(t*73))
  x=hp(sat(1.46*body+1.46*wires)+.16*bp(z,2680,9200)*np.exp(-t/.01),121)
 elif k in 'howc':
  w='howc'.index(k);dec=[.023,.086,.182,.51][w]*(1+v*.085)
  x=hp(fil(z,15500),[6760,6100,4350,3690][w],3)
  metal=sum(np.sign(sin(t*f*(1+.017*v)+R.random())) for f in [408,816,1283,1658,2131,2617])
  x+=.39*bp(metal**2/10,4910,15700)
  x+=sum(.067*ring(f*(1+.017*v),dec*3) for f in [3614,5047,7171,8711,10231])
  x=sat(x)*env(t,.00012 if w!=3 else .012,dec)
 elif k=='l':
  x=bp(z,798,8870)+1.22*bp(z,958,2300)
  x=sat(x)*sum(np.exp(-np.maximum(t-a,0)/b)*(t>=a) for a,b in [(0,.005),(.008,.004),(.016,.006),(.025,.088)])
 elif k=='t':
  p=ph([93,118,142,174][v]+91*np.exp(-t/.018))
  x=sat((sin(p)+.4*sin(p*1.58)+.22*sin(p*2.1))*np.exp(-t/.093)+bp(z,1700,5800)*np.exp(-t/.014))
 else:
  x=sum(ring(f*2**(v/8),d)*a for f,a,d in [(590,1,.046),(1098,.68,.032),(2431,.38,.03),(3917,.24,.026)])+.33*bp(z,1130,7660)*np.exp(-t/.024)
 return pk(x*clip(t/.00028)*clip((d-t)/.019))
@cache(None)
def hammer(n,mode):
 # distortion before and after pitched decay, independent click
 t=tm(.45);f=hz(n)
 p=ph(f+142*np.exp(-t/.023)+1110*np.exp(-t/.00148)+17*np.exp(-t/.081))
 u=sin(p-.05)
 e=clip(t/.00025)*clip((.42-t)/.13)
 a=sat(3.8*(u+.34*sin(2.03*p)+.23*sin(3*p+.06*sin(4*p))))
 b=bp(a,349,[1530,2510,3450][mode])
 c=sat(4.6*(hp(a,135)+1.52*b+.92*u))
 g=clip((t-.022)/.051)
 y=fil(u,590)*.73+(.38+.44*g)*hp(c,154)+b*.38+.18*hp(c,3200)
 if mode==1:y+=.49*hp(sat(3*sin(3*p+.27*sin(5*p))),390)*g
 if mode==2:y+=.46*bp(sat(saw(p*3+.15*sin(p))*5),446,3000)*g
 y+=.32*bp(rn(n).normal(size=len(t)),1800,11200)*np.exp(-t/.009)
 return pk(sat(1.65*y)*e)
def room(x,sec,lo,hi,pre,seed):
 t=tm(sec);out=[]
 for i in [0,1]:
  R=rn(seed+i);h=bp(R.normal(size=len(t)),lo,hi)
  h*=env(t,min(.031,sec*.045),sec/6.8)
  h/=np.linalg.norm(h)+1e-8
  for j in range(8):h[int(R.uniform(.001,.052)*S)]+=R.uniform(-.214,.214)
  y=ss.oaconvolve(.78*x[:,i]+.22*x[:,1-i],h)
  out.append(np.pad(y[:len(x)-int(pre*S)],(int(pre*S),0)))
 return np.stack(out,1)
