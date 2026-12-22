from voices import *
from breaks import kit,piece
from motifs import *
from score import plans
import sys,time
class Song:
 def __init__(self,num):
  self.num=num;self.bpm,self.plan=plans()[num];self.u=15*S/self.bpm
  self.r=rn(7655+num);self.N=round(512*self.u+5*S)
  self.a={k:np.zeros((self.N,2),'f') for k in 'kit boot cut sub iron top bed side fx'.split()}
  self.duck=np.zeros(self.N,'f')
 def trig(self,j,v):
  t=tm(.17);c=clip(t/.004)*(.5+.5*np.cos(pi*clip((t-.034)/.136)))*min(v*1.15,1)
  n=max(0,round(j*self.u)-192);a=self.duck[n:n+len(c)];np.maximum(a,c,out=a)
 def put(self,bus,j,x,v=1,p=0,d=None,fade=.008,sh=0):
  n=max(0,round(self.u*j+sh*S));L=min(len(x),self.N-n)
  if d is not None:L=min(L,round(d*self.u))
  if L<2:return
  z=x[:L]
  if z.ndim==1:z=pan(z,p)
  elif p:z=z*np.sqrt([1-p,1+p])
  z=(z*v).astype('f')
  if d is not None:
   a=min(L//2,round(fade*S));z[-a:]*=np.linspace(1,0,a)[:,None]
  self.a[bus][n:n+L]+=z
 def sweep(self,j,d,v,reverse=False):
  t=tm(self.u*d/S);a=t/t[-1]
  z=self.r.normal(size=(len(t),2))
  x=bp(z,530,2720)*(1-a[:,None])*1.22+bp(z,2360,13700)*(a[:,None]**2)
  f=ph(hz(48+24*a**2))
  if not reverse:x+=.26*fil(np.stack([saw(f),saw(1.013*f)],axis=1),2680)
  x*=((.05+.95*a**2)*clip(a/.124)*clip((1-a)/.025))[:,None]
  self.put('fx',j,x[::-1] if reverse else x,v)
 def lead(self,j,k,n,d,v,touch,p=0):
  if k in 'msd':n-=12
  if k=='d':n-=12
  x=synth(k,n,touch if k in 'qlsd' else 0)
  volume={'p':1.12,'q':1.14,'l':1.03,'s':.99,'d':1.18,'m':1.13}[k]
  release={'p':6.3,'m':5.7,'l':.36,'q':.21,'s':.39,'d':.23}[k]
  self.put('top',j,x,volume*v,p,d*.94+release,.215 if k in 'pm' else .021)
 def bass(self,j,n,k,i,V):
  if k=='-':return
  if k=='b':
   for h in [0,3,6,8,11,14]:
    pitch=n+[0,12,7,0,12,7][[0,3,6,8,11,14].index(h)]
    t=tm(.216);q=hz(pitch)*t-.054*np.exp(-t/.012)
    z=sin(q)+.26*sin(2*q)+.34*sin(q*3)*np.exp(-t/.063)
    self.put('sub',j+h,sat(z*1.65)*env(t,.002,.115),V*1.16,0,1.91)
  elif k=='r':
   for h in (0,4,8,12):
    t=tm(3.98*self.u/S);q=hz(n)*t
    gain=clip(t/t[-1]*1.81)**1.84*(.91+.09*sin(t/t[-1]))
    z=sin(q)+.76*sat(1.73*(saw(2*q+.14)+.55*saw(3*q)))
    self.put('sub',j+h,fil(sat(z*1.82),930)*gain,V*1.21,0,3.94)
  else:
   pat=[(0,15.99,0)] if k in 'ws' else ([(0,2.62,0),(3,2.78,0),(6,1.63,12),(8,2.77,0),(11,2.56,7),(14,1.82,0)] if i%2==0 else [(0,6.82,0),(7,2.7,7),(10,2.71,0),(13,2.72,0)])
   for h,d,off in pat:
    x=low(n+off,{'s':0,'w':1,'x':2+(i%2)}[k])
    self.put('sub',j+h,x,V*(.85 if off else 1),0,d,.014)
 def group(self,group):
  k,dr,ba,inst,line,V,end=self.plan[group]
  V=int(V)/100;end=int(end);P=128*group;R=self.r
  if '!' in inst:
   t=tm(1.55);x=sin(ph(42+127*np.exp(-t/.051)))*env(t,.002,.28)
   self.put('fx',P,x,V*1.15)
   self.put('fx',P,np.stack([drum('c'),drum('c',1)],axis=1),V*1.1)
   self.sweep(P,13,.57*V,True)
  if '~' in inst:self.sweep(P+98,29,.75*V)
  if '^' in inst:self.sweep(P+96,16+end-.32,1.05*V)
  if 'm' in inst or 'n' in inst:
   t=tm(128*self.u/S);q=ph(31.9+3*sin(t*.26))
   a=R.normal(size=(len(t),2));noise=bp(a,341,1340)+bp(a,2400,4700)*.33
   pulse=.31+.69*clip(sin(t*S/self.u/3+.18)*1.6)
   y=bp(sat(np.stack([saw(q*4)+saw(q*5.98),saw(q*4.01)+saw(q*6.02)],1)*2.65),116,1850)
   self.put('iron',P,(.32*y+.41*noise)*(pulse*gate(t,.11,t[-1]-.15,.15))[:,None],.78*V)
  for i,keyname in enumerate(changes[k]):
   j=P+i*16;r,ms=ch[keyname];lim=16 if i<7 else end
   kit(self,i+group*8,dr,r,V,lim)
   self.bass(j,r,ba,i,V)
   for char in inst:
    if char in 'kuvec t' and char!=' ':
     strikes={'k':[(0,15.5)],'e':[(0,2.83),(6,2.41),(10,3.64)],'v':[(0,15.81)],'u':[(0,5.55),(6,3.64),(10,5.71)],'c':[(2,1.62),(6,1.65),(10,1.73),(14,1.65)],'t':[(0,1.58),(3,1.42),(6,1.36),(10,1.67),(13,1.67)]}[char]
     for off,d in strikes:
      if off>=lim:continue
      for l,n in enumerate(ms[:4]):
       if char in 'ke':
        x=key(n,1);release=2.4;vol=.365
       else:
        x=synth('v' if char=='v' else 'u',n);release=.66 if char=='v' else .2
        vol={'v':.34,'u':.46,'c':.48,'t':.56}[char]
       self.put('bed',j+off+l*(.113 if char=='k' else 0),x,V*vol,(-1)**l*.44,d+release,.082 if char in 'kev' else .018)
    elif char in 'lay':
     step={'l':4,'a':2,'y':1}[char]
     for h in range(0,lim,step):
      w=(j+h)//step;ix=[0,2,4,3,1,2,3,1,0,3,1,4,2,1,3,2][(w+self.num)%16]
      n=ms[ix]+(12 if char!='y' else 0)
      self.put('side',j+h,synth('a' if char!='y' else 'r',n),V*(.65 if h%4==0 else .43),.65*sin(w/9),step+1,.034)
    elif char=='g':
     for h in [3,7,11,15]:self.put('side',j+h,sweet(ms[(h//4)%4]+7),V*.33,(-1)**(h//4)*.59)
    elif char in 'mn':
     for h in ([0,3,6,9,12,14] if char=='m' else [2,5,7,10,13,15]):
      self.put('iron',j+h,steel((i*3+h)%10),V*(.64 if h%3==0 else .44),.66*sin((j+h)/13),3.47,.048)
    elif char=='s':
     for h in [2,6,10,14]:self.put('iron',j+h,synth('s',r+19,1),V*.43,.18,1.8,.025)
   if self.num<9 and i in (3,7) and k in 'ABDEFG':
    for z in range(6):
     self.put('side',j+12+z*.58,synth('a',ms[z%4]+12+12*(z//4)),V*.44,(z-2.5)*.25)
   if 'z' in inst and i>=4:
    div=[2,1,.5,.25][i-4]
    for h in np.arange(0,lim,div):
     self.put('cut',j+h,piece(1,4,int((i-4)*2+h/5-4)),V*(.23+.088*(i-4)+h*.006),.37*sin(h/4),div*.97,.002)
   for z,(off,n,d) in enumerate(melody(line[0],i)):
    if off>=lim:continue
    for l,typ in enumerate(line[1:]):
     v=V*R.uniform(.92,1.04)*(.84 if d<2 else 1)*(.76 if len(line)>2 else 1)
     if dr=='coda' and i>=4:v*=.71
     self.lead(j+off,typ,n,d,v,1 if z==0 and i%2==0 else 2 if z>0 and d>=4 else 0,-.092+l*.26)
   if i==7 and end<16:
    t=round((j+end)*self.u);L=round(.025*S)
    for name in ('bed','kit','boot','sub','cut','iron','side')+ (('top',) if end<8 else ()):
     self.a[name][t:t+L]*=np.linspace(1,0,L)[:,None];self.a[name][t+L:]=0
    if self.num<9:
     for q in range(3):self.put('fx',j+end+q*.69,sweet(59+q*5),.33*V,.4*(q-1))
    else:
     self.put('fx',j+end,steel(1),V*1.06,-.32)
 def mix(self):
  a=self.a;k=self.duck[:,None];bad=self.num>=9
  def echo(x):
   y=bp(x,411,5330);z=x.copy()
   for j,w in enumerate([.196,.139,.078,.042]):
    n=round(self.u*(j+1)*3);z[n:]+=y[:-n,::-1]*np.array([w,.28*w] if j%2==0 else [.28*w,w],dtype='f')
   return z
  def wet(y,amt,sec,lo=345,hi=6420,pre=.018):
   if not np.any(y):return y
   return y+amt*room(y,sec,lo,hi,pre,654+int(sec*100))
  D=sat(a['kit']*1.44)*.746+bp(sat(1.26*a['cut']),108,15500)*.61
  D+=a['boot']*(.739 if bad else .694)
  B=hp(a['sub'],23)*.466*(1-.83*k)
  M=hp(sat(a['iron']*1.16),147)*.317
  L=echo(hp(sat(1.22*a['top']),156)*(.286 if bad else .343))
  H=hp(sat(a['bed']*1.21),145)*.341
  Y=echo(hp(a['side'],312)*.281)
  F=a['fx']*.25
  dry=D+B+(M*(1-.39*k))+(Y+L)*(1-.29*k)+H*(1-.66*k)+F*(1-.51*k)
  early=wet(M+D,.121,.64,480,8270,.006)-(M+D)
  space=L+.77*H+Y+F
  tail=wet(space,.302 if bad else .37,2.57 if bad else 3.12)-space
  mix=dry+early+tail*(1-.22*k)
  mix[-S:]*=np.linspace(1,0,S)[:,None]
  print(self.num,' '.join('%s %.3f'%(k,rms(z)) for k,z in zip('DBMLHYFX',[D,B,M,L,H,Y,F,mix])),flush=True)
  np.save('build/%02d.npy'%self.num,mix)
if __name__=='__main__':
 for s in sys.argv[1:]:
  b=Song(int(s))
  for part in range(4):b.group(part)
  b.mix();del b
