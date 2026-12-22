from reef import *
from score import times
cue=np.cumsum([0]+times)*S
def pos(i,b):return cue[i]+round(S*times[i]*b/32)
def lin(n):return np.linspace(0,1,n,dtype='f')[:,None]
def fade(y,v,ms):
 n=min(len(y)//2,round(ms*48));q=lin(n)
 v[:n]=v[:n]*q+y[:n]*(1-q);v[-n:]=v[-n:]*(1-q)+y[-n:]*q
 y[:]=v
def pressure(i,b,d,cut):
 x=master[pos(i,b):pos(i,b+d)]
 v=lp(x,cut,3)
 fade(x,v,147)
def lift(i,b):
 k=pos(i,b);n=S*2
 x=master[k:k+n]
 v=space(bp(x[::-1],438,6650),1.2,523,6200,654)
 z=master[k-n:k]
 fade(z,z+v*.71*(lin(n)**1.26),62)
def triplet(i,b,d,k):
 a=master[pos(i,b):pos(i,b+d)];v=a.copy();l=len(a)//k
 for j in range(k):
  start=(j//3)*3*l
  y=a[start:start+l]
  w=v[l*j:l*j+l]
  w[:]=(y[::-1] if j%3==2 else y)*(.99-.16*(j%3))*(1-lin(l)**4)
  w[:,j%2]*=.61;w[:62]*=lin(62)
 fade(a,v,4)
master=np.zeros((cue[-1],2),'f')
for i in range(8):
 block=np.load(f'build/{i:02d}.npy')
 y=master[cue[i]:cue[i]+len(block)];y+=block[:len(y)]
for i,b in [(0,8),(0,16),(1,0),(1,16),(2,8),(3,0),(3,16),(4,16),(5,0),(6,16),(7,8)]:lift(i,b)
for i,b,d,n in [(0,22.75,.25,3),(1,14.75,.25,4),(1,22.5,.5,6),(1,27.75,.25,5),(2,23.75,.25,3),(3,5.5,.5,6),(3,19.75,.25,4),(4,22.75,.25,4),(5,6.5,.5,6),(5,11.5,.5,9),(5,19.75,.25,4),(5,29,.5,6),(6,30.5,.5,6),(7,3.5,.5,8),(7,7.75,.25,4)]:triplet(i,b,d,n)
for i,b,d,cut in [(0,14.7,1.25,1700),(1,22.9,1.01,2150),(2,14,2,2040),(3,15,1,3090),(4,0,7,1270),(4,29,2.7,950),(5,14.48,1.44,1550),(6,12,3.75,816),(7,14,2,1270)]:pressure(i,b,d,cut)
# The last surface note becomes a spectral shadow in the dark water.
boundary=cue[4]
fragment=master[boundary-S*9:boundary-S*6].mean(axis=1)
h=freeze(fragment[1600:],22,156,1550)
h*=.065/(np.sqrt(np.mean(h*h))+.00001)
master[boundary-S*7:boundary+S*15]+=h*sn(.5*lin(len(h)))**2
# A bell and its receding down-pitched reflections cross the track index
bell=tone('g',66)
for j,ratio in enumerate((1,.754,.499,.485,.251)):
 p=np.arange(0,len(bell)-1,ratio);q=p.astype(int);w=(p-q)[:,None]
 x=bell[q]*(1-w)+bell[q+1]*w
 k=boundary+round(S*[-1.84,-.69,.44,1.36,2.91][j])
 master[k:k+len(x)]+=x*[.137,.112,.104,.081,.068][j]*np.sqrt([1+(-1)**j*.63,1-(-1)**j*.63])
x=master[boundary-10*S:boundary+12*S]
v=lp(x,812,3)
mix=np.interp(np.arange(len(x))/S,[0,4,9.9,12,19,22],[0,.12,.85,.91,.46,0])[:,None]
x+=mix*(v-x)
# The slowest passages descend to a pressure drone.
for i in [4,6,7]:
 p=cue[i]+[0,0,0,0,0,0,0,31][i]*S
 dur=[0,0,0,0,19,0,22,15][i]
 t=time(dur)
 q=ph(46.249*(1+.003*sn(.72*t))-.31*t)
 z=bp(sat(sn(q)+.3*sn(q*1.511)+.46*sn(q*2.005+.21*sn(t*.51))),49,292)
 master[p:p+len(t)]+=pan(z*sn(.5*t/dur)**2,.08)*.203
for i,levels in enumerate([
[(0,.74),(8,.83),(15.7,.89),(16,.99),(28,.966),(31.64,.88),(31.8,.52),(32,1)],
[(0,1),(16,1.02),(27,.98),(31.5,.96),(31.68,.54),(32,.88)],
[(0,.88),(8,.76),(15.9,.78),(16,.83),(24,.95),(31.43,.91),(31.71,.58),(32,1.033)],
[(0,1.033),(12,1),(23.7,.98),(24,.91),(30,.844),(32,.76)],
[(0,.76),(7,.73),(8,.86),(16,.94),(23.8,.949),(24,.84),(31.62,.76),(31.84,.44),(32,.985)],
[(0,.985),(12,.94),(16,1),(29,.964),(31.35,.818),(31.58,.29),(32,.53)],
[(0,.53),(4,.64),(8,.73),(15.78,.833),(16,.92),(24,.952),(31.5,.88),(31.78,.46),(32,1)],
[(0,1),(8,.97),(15.78,.89),(16,.823),(24,.71),(28,.593),(30,.43),(32,0)]]):
 x=master[cue[i]:cue[i+1]]
 x*=np.interp(np.linspace(0.,32.,len(x)),*zip(*levels))[:,None]
master[:720]*=lin(720)
assert np.isfinite(master).all()
master.tofile('build/premaster.raw')
