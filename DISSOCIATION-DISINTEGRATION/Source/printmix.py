from music import *
from score import plans
import sys,time
def run(num):
 st=time.time();b=Block(num,plans()[num])
 for i in range(4):b.render8(i)
 N=b.N;R=b.r;u=b.u
 a=b.arr
 kick=np.zeros(N,'f');t=tm(.182)
 for n,v in b.hits:
  curve=clip((t+.001)/.005)*(.5+.5*np.cos(pi*clip((t-.031)/.15)))*min(v*1.15,1.)
  kick[max(0,n-192):max(0,n-192)+len(t)]=np.maximum(kick[max(0,n-192):max(0,n-192)+len(t)],curve)
 kick=kick[:,None]
 def echo(x,k,p):
  y=bp(x,373,4930);z=x.copy()
  for j,w in enumerate([.29,.173,.113,.073,.044]):
   i=round(u*k*(j+1));z[i:]+=y[:-i,::-1]*np.array([w*p,.36*w*p] if j%2==0 else [.36*w*p,w*p])
  return z
 def wet(y,amt,sec=4,lo=340,hi=6200,pre=.022):
  if not np.any(y):return y
  return y+amt*room(y,sec,lo,hi,pre,134+int(sec*100))
 D=wet(sat(a['d']*1.42)*.705,.118,.55,410,8700,.007)
 D+=bp(sat(1.32*a['cut']),99,15100)*.531+bp(a['mist'],224,2460)*.77
 D+=a['hard']*.75
 Sub=hp(a['sub'],24)*.433*(1-.79*kick)
 P=wet(echo(hp(a['piano'],97)*.335,3,.55),.414,4.52,244,6440,.025)
 L=wet(echo(a['lead']*.326,3,1.31),.427,4.01)
 V=wet(hp(a['sky'],144)*.245,.49,5.88,268,6700,.036)
 G=wet(hp(a['gtr'],132)*.294,.312,3.24)
 Y=wet(echo(a['seq']*.278,3,.91),.35,2.81)
 F=wet(a['fx']*.242,.266,3.38)
 # synthesized rain, tape hiss and dust
 hiss=R.normal(size=(N,2)).astype('f')
 rain=bp(hiss,390,1140)*.078+bp(hiss,1900,9800)*.012
 for j in R.integers(0,N-2500,420):
  t=tm(.038)
  rain[j:j+len(t)]+=pan(sin(R.uniform(760,4200)*t)*env(t,.0003,R.uniform(.0009,.004)),R.uniform(-.9,.9))*R.uniform(.004,.056)
 rain*=.95 if num in [0,4,5,9,13,14,30] else .35
 rain[-S:]*=np.linspace(1,0,S)[:,None];rain[:S]*=np.linspace(0,1,S)[:,None]
 mix=D+Sub+(P+L+Y)*(1-.26*kick)+(V+G)*(1-(.39 if num<14 else .52)*kick)+F*(1-.38*kick)+rain
 mix[-2*S:]*=np.linspace(1,0,2*S)[:,None]
 print(num,round(time.time()-st,1),' '.join('%s %.3f'%(k,rms(z)) for k,z in zip('DSPLVGYFRM',[D,Sub,P,L,V,G,Y,F,rain,mix])),flush=True)
 np.save('build/%02d.npy'%num,mix)
if __name__=='__main__':
 for num in sys.argv[1:]:run(int(num))
