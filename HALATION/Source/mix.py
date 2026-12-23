from beat import *
def load(n):return np.load('build/'+n+'.npy')
def echo(x,g):
 z=bp(x,325,4700);a=x.copy()
 for i,j in enumerate([3,6,9,12,15,21]):
  n=round(j*u)
  a[n:]+=z[:-n,::-1]*np.array(([.34,.088] if i%2 else [.1,.34]),'f')*(g*.713**i)
 return a
def render():
 pump=load('k')[:,None]
 D=load('d')*.77
 D+=bp(D,5200,12510)*.134
 B=hp(load('bass'),18)*.39*(1-.79*pump)
 P=hp(sat(load('pad')*.78),148)*.235
 t=np.arange(N)/S
 E=hp(sat(load('el')*.736),84)*.193
 E*=1+sn(t[:,None]*2.8)*np.array([.27,-.27],'f')
 E=echo(E,.44)
 L=echo(hp(sat(load('lead')*1.18),139)*.227,1.12)
 T=echo(hp(load('top'),296)*.179,1.19)
 F=hp(load('fx'),163)*.198
 W=space(E*.296+L*.39+T*.56+P*.51+F*.62,4.76,275,6750,6821)
 R=load('street')*.79
 out=D+B+(P+E+F+W)*(1-.33*pump)+(T+L)*(1-.21*pump)+R
 out[:21000]*=np.linspace(0,1,21000)[:,None]**.55
 out[-S*8:]*=np.linspace(1,0,S*8)[:,None]**1.49
 for n,x in zip('DBPELTFWRX',[D,B,P,E,L,T,F,W,R,out]):
  print(n,round(float(np.mean(x**2)**.5),4),round(float(np.max(abs(x))),4),flush=True)
 out.astype('f').tofile('build/premaster.raw')
render()
