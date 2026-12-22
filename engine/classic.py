import numpy as np
from scipy import signal as ss,ndimage as nd
from functools import lru_cache as cache
from math import pi
S=48000
def tm(d):return np.arange(round(d*S))/S
def hz(n):return 440*2**((n-69)/12)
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
# Loose, close-mic kit recorded to a room, then cut back into hits
@cache(None)
def chops(kit):
 R=rn(1201+kit);L=4500;N=64*L
 a=np.zeros((N+3*S,2),'f')
 def at(j,s,v,p=0,dt=0):
  x=drum(s,R.integers(3));t=round(L*j+S*dt)
  a[t:t+len(x)]+=pan(x,p)*v
 for j,s in enumerate('BhhgRhhgghBhRhhgBhhBRhghhhBgRhghBhBgRhgghhBhRBhhBhhgRhhBghBgrhRg'):
  if s=='B':at(j,'b',.96,.015)
  if s in 'Rr':at(j,'r' if kit!=2 else 's',.93 if s=='R' else .71,-.08,.001)
  if s=='g':at(j,'g',R.uniform(.21,.46),-.17,.004)
  if j%2==0:at(j,'w' if kit==0 else ('o' if j%8==6 else 'h'),R.uniform(.19,.35),.36,.0002)
  if j%2:at(j,'h',R.uniform(.091,.21),.43,.004)
  if kit==1 and j%4==3:at(j,'m',.097,-.4,.0014)
  if kit==2 and s=='R':at(j,'l',.24,.36,.007)
 a+=room(a,.46,319,8230,.004,188+kit)*.22
 a=bp(sat(a*(1.57+.45*kit)),[68,101,131][kit],[13200,10600,8800][kit])
 a+=.22*hp(a,3610)
 return a
@cache(512)
def piece(kit,index,pitch,back=False):
 a=chops(kit);n=index*4500
 r=2**(pitch/12);z=np.arange(0,4499,r);i=z.astype(int);f=(z-i)[:,None]
 x=(a[n+i]*(1-f)+a[n+i+1]*f).astype('f')
 if back:x=x[::-1].copy()
 x[:32]*=np.linspace(0,1,32)[:,None];x[-150:]*=np.linspace(1,0,150)[:,None]
 return x
@cache(150)
def light(n,mode,touch=0):
 # FM glass, refracted pluck, ribbon lead, liquid lead, cloud and trance chord
 R=rn(233+n*3+ord(mode)*121+touch)
 t=tm({'p':1.6,'s':.72,'l':1.52,'v':1.56,'w':2.33,'u':1.62,'h':2.2}[mode])
 q=hz(n)*t
 if mode=='p':
  x=(sin(q+.101*sin(q*2.005)*np.exp(-t/.093))+.28*sin(q*2.004)+.17*sin(q*3.011)*np.exp(-t/.188)+.094*sin(q*5.03)*np.exp(-t/.083))
  x*=env(t,.003,.427)
 elif mode=='s':
  w=saw(q)-saw(q+.27+.14*np.exp(-t/.052))
  x=fil(.61*w+.54*sin(q+.52)+.23*saw(q*2.004),2210)
  x+=.37*bp(w,2300,6100)*np.exp(-t/.029)
  x*=env(t,.002,.113)
 elif mode in 'lv':
  p=ph(hz(n+[-.18,-2,1.14][touch]*np.exp(-t/.031)+.113*sin(t*5.89)*clip((t-.081)/.152)))
  x=stereo(.51*sin(p+.5)+.32*saw(p)+.16*sin(2*p+.49)+.14*saw(p*.5))
  for j,c in enumerate([.017,-.034,-.092,.084,.171,-.164]):
   z=p*2**(c/12)+R.random()
   x+=pan(.246*saw(z)+.071*saw(2*z),[.32,-.43,.63,-.74,-.89,.93][j])
  x=sat(x*1.68)
  if mode=='v':
   x=fil(x,1630)+stereo(.33*sin(p+.5+.05*sin(p*2)))
  else:x=fil(x,3510,n=3)+bp(x,3640,6200)*(.46*np.exp(-t/.068))[:,None]
  x*=clip(t[:,None]/.008)*(.74+.26*np.exp(-t[:,None]/.124))
 elif mode=='h':
  x=np.stack([sin(q*2**(c/12)+.041*sin(q*2.008)+.032*sin(t*.72))+.33*sin(q*2.004) for c in (-.051,.051)],1)*.65
  x*=env(t[:,None],.321,1.63)
 else:
  x=np.zeros((len(t),2),'f')
  for j in range(6):
   z=q*2**(R.uniform(-.13,.13)/12)+R.random()+.044*sin(R.uniform(.17,.87)*t+R.random())
   a=saw(z)+.28*saw(2.002*z+.11)
   if mode=='w':a=.44*a+.63*sin(z+.54)+.25*sin(z*2.001+.5)
   x+=pan(a,(-1)**j*R.uniform(.48,.92))*.372
  if mode=='w':x=(fil(x,1040)+.25*bp(x,1190,3980))*clip(t[:,None]/.19)
  else:x=fil(sat(x*1.42),2890,n=3)*clip(t[:,None]/.008)
 return x.astype('f')
@cache(40)
def ping(n):
 t=tm(.29);p=hz(n)*t-.066*np.exp(-t/.014)
 x=(sin(p)+.12*sin(3*p))*env(t,.0015,.069)
 return x.astype('f')


# the two sounds play.py used to build in place
def pulse(r, sec):
 t=tm(sec);q=hz(r)*t-.044*np.exp(-t/.019)
 x=sat(1.27*sin(q)+.38*sin(q*2)+.48*saw(2*q+.43))*gate(t,.014,t[-1]-.017,.017)
 return fil(x,760)
def fresh():pass
def crash():return np.stack([drum('c'),drum('c',1)],1)
