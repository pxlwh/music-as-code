import numpy as np, ctypes as ct
from scipy import signal
from functools import lru_cache
S=48000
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
@lru_cache(None)
def drum(k,take=0):
 R=rng(1561+ord(k)*313+take);bias=1+take*.013
 d={'K':.39,'S':.47,'G':.23,'H':.16,'O':.48,'R':1.1,'C':2.8,'T':.65,'W':.24,'B':.38,'L':.37,'J':.28}[k]
 t=time(d);n=R.normal(size=len(t));a=.00035
 if k in 'KBT':
  f={'K':50,'B':67,'T':98*2**(take/4)}[k]*bias
  q=ph(f+97*np.exp(-t/.024)+213*np.exp(-t/.005)+1204*np.exp(-t/.0013))
  m={'K':.104,'B':.068,'T':.148}[k]
  body=sn(q-.071)*np.exp(-t/m)
  for i,(r,g) in enumerate([(1.588,.31),(2.136,.224),(2.296,.13),(3.598,.091)]):
   body+=g*sn(q*r+R.random()*.23)*np.exp(-t/(m*.55/(i+1)))
  x=sat(body*(1.91 if k=='K' else 1.47))+.36*bp(n,963,9770)*np.exp(-t/.0056)
  if k!='K':x+=.36*bp(n,394,3390)*np.exp(-t/.045)
  x=hp(x,26)
 elif k in 'SGJ':
  f={'S':183,'G':257,'J':209}[k]*bias
  q=ph(f+105*np.exp(-t/.014)+417*np.exp(-t/.0023))
  shell=sum(g*sn(r*q+R.uniform(0,.15))*np.exp(-t/(d*h)) for r,g,h in [(1,1,.12),(1.594,.47,.112),(2.138,.28,.103),(2.309,.17,.082),(3.155,.16,.064)])
  wires=bp(n,1040,13780)*.64+bp(n,1570,3310)*.89+bp(n,576,1140)*.84
  buzz=1+.24*sn(t*67)+.19*sn(t*109)
  wires*=buzz*(.83*np.exp(-t/(d*.163))+.31*np.exp(-t/.018))
  x=hp(sat(shell*1.63+wires*1.62),134)
  x+=.136*bp(n,4600,11670)*np.exp(-t/.011)
 elif k in 'HORC':
  i='HORC'.index(k);dec=[.022,.092,.216,.625][i]*bias
  # A cluster of cymbal modes over a diffuse band of noise
  tones=sum(sn(t*R.uniform(3100,14200)+R.random())*R.uniform(.018,.087)*np.exp(-t/(dec*R.uniform(.45,2.65))) for j in range(25))
  metal=bp(n,[7310,6240,5100,3240][i],16300)
  x=metal*np.exp(-t/dec)*.89+tones+.28*bp(n,9130,13400)*np.exp(-t/(dec*1.39))
  x=hp(x,[5880,5000,4330,3600][i]);a=[.00056,.001,.0011,.011][i]
 elif k=='W':
  x=modal(t,433*bias,[(1,.37,.021),(1.806,1,.033),(2.784,.34,.014),(4.3,.17,.019)],R)+.44*bp(n,887,5150)*np.exp(-t/.011)
 elif k=='L':
  x=bp(n,825,6060)+1.13*bp(n,1140,2520)
  x=sat(x)*sum(np.exp(-np.maximum(t-o,0)/g)*(t>=o) for o,g in [(0,.005),(.006,.004),(.014,.007),(.023,.061)])
 return close(peak(x*ramp(t/a)),.025)
@lru_cache(None)
def keys(n,hard):
 # FM tine, damped higher modes and asymmetrically driven pickup
 t=time(4.1);f=hz(n);R=rng(n+550);q=f*t
 a=1.24 if hard else .58
 core=sn(q+.023*sn(t*4.45)+a*(.123*np.exp(-t/.511)*sn(q*2.002)+.046*np.exp(-t/.09)*sn(6.977*q)))
 metal=(.354+a*.11)*sn(2.002*q-.012)*np.exp(-t/.73)+a*.18*sn(3.991*q+.06)*np.exp(-t/.252)+a*.18*sn(7.011*q)*np.exp(-t/.052)
 y=sat((core+metal+.132*core**2)*strike(t,.004,2.8/(1+.0012*f))*1.39)
 y+=a*.17*bp(R.normal(size=len(t)),666,4220)*np.exp(-t/.011)*ramp(t/.001)
 return close(hp(y,74),.51)
@lru_cache(None)
def pad(n):
 # stereo ensemble with detuned, variably filtered saws and soft octaves
 R=rng(n+742);t=time(7.29);f=hz(n);y=0
 for idx,(cent,p) in enumerate([(-7,-.8),(3,-.59),(-2,.58),(8,.83),(0,0)]):
  q=ph(f*2**((cent+2.3*sn(t*.49+R.random())+3.8*sn(t*R.uniform(.107,.241)+R.random()))/1200))+R.random()
  x=sn(q)*.51+(2*(q-np.floor(q)) - 1)*(-.7)+.228*sn(q*.5)
  if idx in (0,3):x+=.19*sn(q*2)
  y+=pan(x,p)*(.76+.22*sn(t*.228+R.random()))[:,None]
 a=(.5+.5*sn(t*.169+R.random()))[:,None]
 y=.44*lp(y,682)+.34*lp(y,1590)*a+.16*bp(y,1160,4910)*a**2
 return close(hp(y,120)*ramp(t[:,None]/.59)**.86,.88)
@lru_cache(None)
def flare(n,o):
 # floating mono lead with a slow lip vibrato and falling grace notes
 t=time(3.26);R=rng(424+n);f=hz(n)
 p=ph(hz(n+o*np.exp(-t/.042)+.126*sn(5.21*t+.75)*ramp((t-.16)/.34)+.026*sn(1.12*t)))
 a=sn(p+.026*sn(p*2))+.22*sn(p*2+.032)+.096*sn(p*3+.02)+.063*sn(p*4)
 a+=.085*bp(R.normal(size=len(t)),820,3840)
 a*=strike(t,.048,2.71)*(.85+.15*sn(.89*t))
 return close(pan(a)+np.stack([sn(p*c)*strike(t,.17,2.8) for c in (.9965,1.0033)],1)*.23,.21)
@lru_cache(None)
def bell(n):
 t=time(2.54);z=t*hz(n)
 x=sn(z+.044*np.exp(-t/.21)*sn(z*2.011))+.22*np.exp(-t/.16)*sn(z*4.104)+.31*sn(z*1.004)
 return close(x*strike(t,.0021,.49),.33)
@lru_cache(None)
def sub(n,fr,mode):
 t=time(3.51);q=ph(hz(n+fr*np.exp(-t/.068)+.031*sn(1.69*t)))
 m=.21+.14*sn(t*.71)+.64*np.exp(-t/.13)
 x=sat(1.28*(sn(q)+.16*sn(2*q)+.088*sn(3*q)*m))
 air=bp(sat(sn(q*2+.17*sn(q*1.008))*2.5),105,655)
 y=pan(x+air*m*(.39 if mode else .21))
 if mode:y+=np.stack([bp(sat(2*sn(q*2*c)),121,718) for c in (.989,1.011)],1)*.128
 return close(y*ramp(t[:,None]/.011),.104)
@lru_cache(None)
def shaker(i):
 R=rng(1903+i);t=time(.159)
 x=bp(R.normal(size=len(t)),5660+i*294,14860)*strike(t,.014,.032)*(.3+sn(t*R.uniform(39,68))**2)
 return close(peak(x))
