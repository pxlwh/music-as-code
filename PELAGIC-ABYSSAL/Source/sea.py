from reef import *
from currents import drum,rhythm
from score import *
from scipy.io import wavfile
import sys
class Sea:
 def __init__(self,num):
  self.num=num;self.R=rng(num*230+910);self.dark=num>=4;self.u=S*times[num]/512
  self.N=(times[num]+9)*S
  self.a={k:np.zeros((self.N,2),'f') for k in 'd br mist low bed dust melody chords fx'.split()}
  self.pump=np.zeros(self.N,'f')
 def key(self,j,v):
  t=time(.179);x=ramp(t/.004)*(.5+.5*np.cos(np.pi*ramp((t-.036)/.143)))*min(1,v*1.23)
  n=max(0,round(j*self.u)-192);a=self.pump[n:n+len(t)];np.maximum(a,x,out=a)
 def put(self,k,j,x,v=1,p=0,d=None,fade=.009,shift=0):
  n=max(0,round(j*self.u+shift*S));L=min(len(x),self.N-n)
  if d!=None:L=min(L,round(d*self.u))
  if L<=0:return
  y=x[:L]
  if y.ndim==1:y=pan(y,p)
  elif p:y=y*np.sqrt([1-p,1+p])
  y=(y*v).astype('f')
  if d!=None:close(y,fade)
  self.a[k][n:n+L]+=y
 def swell(self,j,d,v,rev=False):
  t=time(self.u*d/S);a=t/t[-1];z=self.R.normal(size=(len(t),2))
  x=bp(z,261,1190)*(1-a[:,None])*1.7+bp(z,1170,6240 if self.dark else 11180)*(a[:,None]**2)
  x*=((.08+.92*a**1.73)*ramp(a/.18)*ramp((1-a)/.045))[:,None]
  self.put('fx',j,x[::-1] if rev else x,v)
 def bass(self,j,r,i,pattern,V):
  if pattern=='-':return
  if pattern=='hold':seq=[(0,15.98,0)]
  elif pattern=='deep':seq=[(0,14.84,0)] if i%2==0 else [(0,9.7,0),(10,5.18,0)]
  else:
   seq=[[(0,9.81,0),(10,5.98,0)],[(0,6.71,0),(7,2.73,12),(10,3.7,0),(14,1.91,7)],[(0,2.74,0),(3,6.77,0),(10,5.83,0)],[(0,6.67,0),(7,2.76,7),(10,2.66,0),(13,2.69,12)]][i%4]
   if pattern=='flow' and i%2==0:seq=[(0,15.64,0)]
  for h,d,off in seq:
   self.put('low',j+h,tone('w',r+off,int(self.dark or pattern=='dive')),V*(.74 if off else 1),0,d,.03)
 def section(self,g):
  keys,dr,ba,bed,line,V,end=rows[self.num*4+g];P=g*128;R=self.R
  if '!' in bed:
   t=time(2.9);q=ph(39+48*np.exp(-t/.102))
   self.put('fx',P,sn(q)*strike(t,.003,.418),1.38*V)
   self.put('fx',P,np.stack([drum('C'),drum('C',2)],1),(.57 if self.dark else 1.14)*V)
   self.swell(P,19,.79*V,True)
  if '+' in bed:self.swell(P+91,21+end-.11,.843*V)
  for i,c in enumerate(keys):
   j=P+16*i;r,notes=vo[c];lim=end if i==7 else 16
   rhythm(self,j,i,dr,V,lim)
   self.bass(j,r,i,ba,V)
   for l,(h,n,d) in enumerate(melody(line[0],i)):
    if h>=lim:continue
    for a,k in enumerate(line[1:]):
     inst='p' if k=='m' else k
     pitch=n-(12 if k=='m' else 0)+(12 if k=='s' else 0)
     x=tone(inst,pitch,(1 if i%2==0 and l==0 else 0) if k in 'pkmf' else 0)
     v={'p':1.07,'m':1.18,'k':1,'g':.97,'f':1.02,'s':1.04}[k]*V
     if self.num==7 and g==3:v*=.68
     release={'p':10,'m':12,'k':6,'g':2,'f':.92,'s':18}[k]
     self.put('melody',j+h,x,v*(.73 if len(line)>2 else 1)*R.uniform(.91,1.03)*(.84 if d<3 else 1),(.17 if a else -.086),d*.98+release,min(release*.059,.38),R.uniform(-.002,.007))
   if 'k' in bed:
    for l,h in enumerate([0,3,6,10,14] if i%2==0 else [0,5,8,11,14]):
     ix=([0,2,3,1,4] if i%2==0 else [2,1,3,4,2])[l]
     self.put('chords',j+h,tone('k',notes[ix],int(h in (0,10))),V*(.76 if not self.dark else .52),.36*(-1)**l,5.33,.139,.002*l)
   if 'p' in bed and i%2==0:
    for h,n in enumerate([r+12]+notes[:4]):
     self.put('chords',j+h*.235,tone('p',n),V*[.61,.44,.49,.43,.38][h],(h-2)*.17,21,.41)
   if 'u' in bed:
    for h in range(1 if self.dark else 3,16,4 if self.dark else 6):
     for l in range(3 if h!=15 else 1):
      ix=(i+l+h)%4
      self.put('dust',j+h+l*.74,tone('c',notes[ix]+12),V*R.uniform(.24,.54),.71*sn((j+h+l*2)/15),3,.071)
   if 'z' in bed:
    for h in range(0,lim,2 if i%4!=3 else 1):
     ix=[0,2,4,3,1,3,2,4,0,1,3,2,4,3,2,1][h]
     self.put('dust',j+h,tone('c',notes[ix]+12),(.68 if h%4==0 else .425)*V,.61*sn((j+h)/11),1.73,.052)
   if 'b' in bed:
    for h,n in enumerate(notes[:4]):
     self.put('bed',j,tone('b',n-(12 if self.dark and h<2 else 0)),V*(.52 if h<2 else .37),(-1)**h*.41,18.6,.26)
   if 'r' in bed and i%2==0:
    self.put('bed',j,tone('r',r+12),V*.74,(-1)**(i//2)*.45,34,.619)
    self.put('bed',j+6,tone('r',r+19),V*.37,-.29,25,.66)
   if 't' in bed:
    for h in [0,6,11] if i%2==0 else [3,10]:
     self.put('dust',j+h,tone('s',notes[(i+h)%4]),V*.36,.58*sn((j+h)/20),9,.236)
   if i%2==0 and ('h' in bed or 'c' in bed):
    dur=33*self.u/S
    if 'h' in bed:
     src=sum(tone('g',n)[:,0] for n in notes[1:4])
     m=freeze(src[7200:],dur,R.integers(678000),1010 if self.dark else 2980)
     self.put('bed',j,m*ramp(time(dur)[:,None]/.37),.28*V,0,33,.42)
    if 'c' in bed:
     src=sum(tone('k',n)[:,0] for n in notes[:4])
     grains=refraction(src,dur,R.integers(789123),self.dark)
     self.put('bed',j,grains,.78*V,0,33,.21)
   if i==7 and end<16:
    n=round((j+end)*self.u);L=round(S*.036)
    for k in ['d','br','low','chords','dust']:
     self.a[k][n:n+L]*=np.linspace(1,0,L)[:,None];self.a[k][n+L:]=0
 def mix(self):
  R=self.R;dark=self.dark;a=self.a;k=self.pump[:,None]
  def echo(x):
   z=bp(x,316,2630 if dark else 5210);y=x.copy()
   for c,h in enumerate([3,6,9,12,18]):
    t=round(self.u*h);v=[.3,.21,.168,.114,.074][c]*(1.13 if dark else 1)
    y[t:]+=z[:-t,::-1]*np.array([v,.23*v] if c%2==0 else [.23*v,v],'f')
   return y
  D=sat(1.33*a['d'])*.781+bp(sat(1.47*a['br']),89,13800)*.616+bp(a['mist'],251,1780)*.735
  if dark:D=lp(D,10700)+.076*bp(D,2100,5200)
  D+=space(D,.636 if dark else .41,387,7410,312)*(.186 if dark else .121)
  B=hp(a['low'],22)*(.462 if dark else .457)*(1-.84*k)
  H=hp(sat(a['bed']*1.17),89 if dark else 163)*.342
  M=echo(hp(sat(a['melody']*1.18),82 if dark else 136)*(.285 if dark else .337))
  C=hp(sat(a['chords']*1.39),133)*.314
  A=echo(hp(a['dust'],267)*.263)
  F=a['fx']*.241
  W=space(M*.465+H*.515+C*.315+A*.43+F*.278,7.12 if dark else 4.11,145 if dark else 281,3410 if dark else 7490,113)
  # Underwater ambience, a diffuse current and moving stochastically tuned bubbles.
  y=R.normal(size=(self.N,2));t=time(self.N/S)
  sea=(bp(y,58,278)*.247+bp(y,295,1020)*.055+bp(y,1310,6160)*(.003 if dark else .016))
  sea*=((.767+.233*sn(t*.114))*ramp(t/.513))[:,None]
  sea+=bubbles(self.N/S,6012+self.num,dark)*(.84 if dark else 1.31)
  sea[-9*S:]*=np.linspace(1,0,9*S)[:,None]
  mix=D+B+M*(1-.28*k)+C*(1-.47*k)+(A+F+W)*(1-.31*k)+H*(1-.36*k)+sea
  mix[-2*S:]*=np.linspace(1,0,2*S)[:,None]
  print(self.num,' '.join('%s %.3f'%(n,rms) for n,rms in zip('DBHMCAWSX',[np.mean(z*z)**.5 for z in [D,B,H,M,C,A,W,sea,mix]])),flush=True)
  np.save('build/%02d.npy'%self.num,mix)
if __name__=='__main__':
 for num in sys.argv[1:]:
  b=Sea(int(num))
  for i in range(4):b.section(i)
  b.mix();del b
