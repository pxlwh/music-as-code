import numpy as np, ctypes as ct
from scipy import signal
from functools import lru_cache
S=48000
lib=ct.CDLL('./build/strings.so')
lib.wire.argtypes=[ct.c_void_p,ct.c_int,ct.c_double,ct.c_double,ct.c_double,ct.c_double,ct.c_int,ct.c_int]
lib.wire.restype=None
def rng(n):return np.random.default_rng(int(n))
def time(d):return np.arange(round(S*d))/S
def hz(n):return 440*2**((n-69)/12)
def sn(x):return np.sin(np.asarray(x*6.28318530718,'f'))
def ph(f):return np.cumsum(f)/S
def sat(x):return np.tanh(x)
def lp(x,f,n=2):return signal.sosfilt(signal.butter(n,f,fs=S,output='sos'),x,axis=0).astype('f')
def hp(x,f,n=2):return signal.sosfilt(signal.butter(n,f,'highpass',fs=S,output='sos'),x,axis=0).astype('f')
def bp(x,l,h,n=2):return signal.sosfilt(signal.butter(n,[l,h],'bandpass',fs=S,output='sos'),x,axis=0).astype('f')
def peak(x):return (x/(np.max(abs(x))+1e-10)).astype('f')
def ramp(a):return np.clip(a,0,1)
def strike(t,atk,decay):return ramp(t/atk)*np.exp(-t/decay)
def pan(x,a=0):return x[:,None]*np.sqrt(np.array([1-a,1+a],'f'))
def close(x,sec=.027):
 w=min(round(S*sec),len(x)//2);x[-w:]*=np.linspace(1,0,w).reshape((w,)+(1,)*(x.ndim-1))**1.45
 return x.astype('f')
def modal(t,f,modes,R):
 out=np.zeros(len(t),'f')
 for ratio,level,rt in modes:
  if ratio*f<16800:out+=sn(t*f*ratio+R.random())*level*np.exp(-t/rt)
 return out
@lru_cache(170)
def tone(k,n,v=0):
 R=rng(423*ord(k)+91*n+v);f=hz(n)
 if k in 'pk':
  # Felt hammers and a bridge pickup on a plucked string
  pluck=int(k=='k');t=time(2.43 if pluck else 4.36)
  y=np.zeros((len(t),2),'f')
  for c,g,a in ([(-2.5,.78,-.49),(2,.79,.51)] if pluck else [(0,.94,0),(-1.93,.48,-.57),(2.58,.5,.61)]):
   x=np.zeros(len(t),'f')
   lib.wire(x.ctypes.data,len(x),f*2**(c/1200),[5.62,2.68][pluck]/(1+f*.00072),.53+.17*v,.137+.025*v,pluck,int(R.integers(123,34354)))
   # soundboard and string unisons
   x=lp(x,4890 if pluck else 3630)+.23*bp(x,238,530)+.31*bp(x,990,1610)
   y+=pan(hp(x,67),a)*g
  y=peak(y)
  a=bp(R.normal(size=len(t)),390,6200)*strike(t,.001,.019)
  y+=pan(a,.14)*.124
  p=t*f
  y+=pan((sn(p)+.23*sn(2.001*p)+.136*sn(3.002*p))*strike(t,.004,.36 if pluck else .91),-.05)*(.51 if pluck else .69)
  if not pluck:y+=pan(.1*sn(1.997*p)*strike(t,.21,1.44),.45)
  y=sat(y*1.36)*ramp(t[:,None]/.0027)
  return close(y,.25)
 if k=='g':
  # Glass rim, a bowed fundamental with a few nearly inharmonic partials
  t=time(2.65);p=f*t-.045*np.exp(-t/.048)+.012*sn(5.1*t)+.043*sn(.93*t)
  air=bp(R.normal(size=len(t)),f*.94,f*1.058,1)*.13
  y=(sn(p)+.24*sn(2.003*p)*np.exp(-t/.43)+.088*sn(2.761*p)*np.exp(-t/.178)+air)*strike(t,.031,1.47)
  return close(pan(y)+np.stack([.23*sn(p*q)*strike(t,.137,1.04) for q in [.997,1.004]],1),.36)
 if k=='c':
  # Tuned ceramic bowls
  t=time(1.52)
  x=modal(t,f,[(1,1,.434),(2.003,.296,.21),(3.79,.111,.124),(5.515,.074,.064),(8.97,.032,.041)],R)
  x+=.093*bp(R.normal(size=len(t)),1613,7220)*np.exp(-t/.009)
  return close(x*ramp(t/.0017),.22)
 if k=='b':
  # bow friction, fluctuating pressure and instrument resonances
  t=time(3.52);y=np.zeros((len(t),2),'f')
  for a in [-.87,-.33,.43,.88]:
   p=ph(hz(n+R.uniform(-.089,.089)+R.uniform(.047,.117)*sn(t*R.uniform(4.4,5.55)+R.random())*ramp(t/.41)+.051*sn(.55*t+R.random())-.206*np.exp(-t/.058)))+R.random()
   x=(p-np.floor(p)-.5)*1.5+.28*sn(p+.49)+.08*sn(p*3)
   x*=.85+.15*sn(.53*t+R.random())
   y+=pan(x,a)*.58
  y=lp(y,1177)+bp(y,326,526)*.286+bp(y,1140,2950)*.284
  y+=bp(R.normal(size=y.shape),1430,4640)*(.026+.062*np.exp(-t[:,None]/.109))
  return close(y*ramp(t[:,None]/.178),.269)
 if k=='f':
  # Breath-driven reed with embouchure scoop
  t=time(2.1);w=R.random()
  p=ph(hz(n+[-.53,-1.8,.64][v]*np.exp(-t/.037)+.137*sn(t*5.77+w)*ramp((t-.08)/.27)))
  x=sn(p+.05*sn(2*p))+.24*sn(2*p-.06)+.12*sn(3*p+.09)
  y=bp(R.normal(size=len(t)),f*1.78,f*3.29)*(.14+.19*np.exp(-t/.095))
  return close((x+y)*strike(t,.037,1.72),.122)
 if k=='s':
  # Hydrophone pings with a moving reflection
  t=time(2.32);p=ph(hz(n+1.47*np.exp(-t/.018)-t*.42))
  x=(sn(p)+.18*sn(2.018*p))*strike(t,.0024,.29)
  y=pan(x,.17)
  for delay,level,a in [(.098,.22,.65),(.191,.25,-.72),(.272,.103,.15),(.46,.108,-.57),(.78,.076,.7)]:
   h=round(delay*S);y[h:]+=pan(x[:-h],a)*level
  return close(y)
 if k=='w':
  # Bass table interpolates between sine, rounded pulse and bowed pressure
  t=time(3.4);p=f*t-.032*np.exp(-t/.031)+.015*sn(t*.71)
  z=sn(p)+.113*sn(2*p)
  a=np.linspace(0,1,2048,endpoint=False)
  tabs=np.stack([sn(a),sat(2.32*(sn(a)+.47*sn(2*a)+.31*sn(3*a))),sum(((-1)**h)*sn(h*a)/h**1.21 for h in range(1,14))])
  tables=np.vstack([tabs,tabs[:,:] * 0])[:3]
  u=np.mod(p*4096,2048);i=u.astype(int);w=u-i
  blend=.32+.57*(.5+.5*sn(.58*t-.18))
  def read(z):return tables[z,i]*(1-w)+tables[z,(i+1)%2048]*w
  mid=read(0)*(1-blend)+read(1)*blend
  if v:mid=mid*(1-.61*blend)-read(2)*.61*blend
  mid=hp(sat(mid*1.63),111)
  stereo=np.stack([bp(sat(1.6*sn(p*2*q+.153*sn(3*p))),151,632) for q in (.994,1.006)],1)
  y=pan(sat(z*1.32)+mid*(.25 if not v else .56))+stereo*(.046 if not v else .174)
  return close(y*ramp(t[:,None]/.009),.075)
 if k=='r':
  # Dragged resonator with a slow downward bend
  t=time(4.6);p=ph(hz(n-3.4*ramp(t/3.65)+.15*sn(t*.75)))
  x=sn(p+.24*sn(1.505*p))+.56*sn(2.009*p+.16*sn(3*p))+.35*sn(3.04*p)
  x=bp(sat(1.74*x),81,526)
  return close(x*(.43+.57*sn(t*.16)**2)*strike(t,.33,4.09),1.4)
 raise KeyError(k)
def bubbles(sec,seed,dark):
 R=rng(seed);y=np.zeros((round(S*sec),2),'f')
 for _ in range(round(sec*(8 if not dark else 4))):
  i=R.integers(0,len(y)-S//2);t=time(.23)
  f=R.uniform(680,3280)*(.48 if dark else 1);d=R.uniform(.005,.034)
  q=ph(f*(1+.29*(1-np.exp(-t/.034))))
  x=sn(q)*strike(t,.0014,d)+.103*sn(1.64*q)*strike(t,.0008,.013)
  y[i:i+len(t)]+=pan(x,R.uniform(-.94,.94))*R.uniform(.012,.123)
 return y
def refraction(x,sec,seed,dark):
 # Granular stereo playback with overlap, reversed windows and octave shadows
 R=rng(seed);N=round(sec*S);y=np.zeros((N,2),'f')
 for _ in range(round(sec*24)):
  d=R.uniform(.052,.244);n=round(S*d);i=R.integers(0,N-n)
  pitch=R.choice([.5,.5,.5,1,1,2] if dark else [.5,1,1,1,2,2])*R.uniform(.976,1.025)
  j=int((i*.81+R.uniform(-.52,.52)*S)%len(x))
  pos=np.mod(j+np.arange(n)*pitch*(-1 if R.random()<.57 else 1),len(x))
  a=pos.astype(int);f=pos-a;sample=x[a]*(1-f)+x[(a+1)%len(x)]*f
  y[i:i+n]+=pan(sample*np.hanning(n),R.uniform(-.98,.98))*.54
 return bp(y,128 if dark else 383,2180 if dark else 6850)
def freeze(x,seconds,seed,shade):
 R=rng(seed);n=round(S*seconds);m=16384;out=np.zeros((n+m,2),'f');win=np.hanning(m)
 F=abs(np.fft.rfft(x[:m]*win));F[0:19]=0
 for j in range(0,n,m//4):
  z=np.fft.irfft(F[:,None]*np.exp(2j*np.pi*R.random((len(F),2))),axis=0)
  out[j:j+m]+=z*win[:,None]
 return bp(out[:n],84,shade)
def space(x,d,low,high,seed):
 t=time(d);out=[]
 for i in [0,1]:
  R=rng(seed+i)
  ir=bp(R.normal(size=len(t)),low,high)
  ir*=strike(t,.042,d/6.51)
  ir/=np.sqrt(np.sum(ir**2))
  for j in range(13):ir[round(R.uniform(.002,.084)*S)]+=R.uniform(-.134,.134)
  w=signal.oaconvolve(x[:,i]*.67+x[:,1-i]*.33,ir)
  out.append(np.pad(w[:len(x)-1248],(1248,0)))
 return np.stack(out,1)
