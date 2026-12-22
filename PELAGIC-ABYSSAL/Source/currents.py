from reef import *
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
# Room-mic performance to slice
@lru_cache(None)
def loop(kit):
 R=rng(450+kit);u=4464;a=np.zeros((64*u+S,2),'f')
 def add(i,k,v,p,offset):
  t=round(i*u+offset*S);x=drum(k,R.integers(3))
  a[t:t+len(x)]+=pan(x,p)*v
 for i,c in enumerate('B.hgJgh.ghBhJ.hgB.hgJ..BghBgJhggB.hBJohgg.BhJgh.Bg.hJhhBh.BgJhgJ'):
  if c=='B':add(i,c,.96,0,0)
  if c=='J':add(i,'S' if kit else 'J',.91,-.107,.001)
  if c=='g':add(i,'G',R.uniform(.21,.42),-.21,.004)
  if i%2==0:add(i,'R' if kit==0 else 'H' if i%8!=6 else 'O',R.uniform(.18,.32),.35,.002)
  else:add(i,'H',R.uniform(.089,.19),.31,.004)
  if kit and i%4==3:add(i,'W',.086,-.4,.001)
 a+=.25*space(a,.48,326,9140,90+kit)
 return bp(sat(a*(1.62+.61*kit)),78,11420)
@lru_cache(375)
def chop(kit,i,pitch,rev):
 z=loop(kit);u=4464;n=i*u
 pos=np.arange(0,u-1,2**(pitch/12));j=pos.astype(int);w=(pos-j)[:,None]
 x=(z[n+j]*(1-w)+z[n+j+1]*w).astype('f')
 if rev:x=x[::-1].copy()
 x[:34]*=np.linspace(0,1,34)[:,None]
 return close(x,.003)
def rhythm(b,p,i,kit,v,lim):
 if kit=='-':return
 R=b.R;dark=b.num>=4
 def hit(j,k,g,a=0,offset=0,take=0):
  if j<lim:b.put('d',p+j,drum(k,take),v*g,a,shift=offset)
 def kick(j,g=.94):
  if j<lim:hit(j,'K',g);b.key(p+j,g)
 def snare(j,g=.84):
  if j<lim:
   hit(j,'S',g,-.03,.001,0 if dark else 1)
   hit(j,'L',g*(.15 if dark else .32),.24,.008,1)
   b.key(p+j,g*.35)
 z=i%4
 if kit=='distant':
  if z in [0,2]:kick(0,.73)
  if z==1:hit(8,'W',.51,.21);hit(14,'G',.14,-.31)
  return
 if kit in ('half','pulse'):
  for j in [[0,6,11],[0,3,10,14],[0,7,11],[0,3,6,14]][z] if kit=='half' else [0,10]:kick(j,.92 if j==0 else .7)
  if kit=='half':snare(8,.83)
  else:hit(8,'W',.59,.14)
  for j in (3,6,10,14):hit(j,'H',.15,.41,.003)
  if kit=='pulse':return
 elif kit!='haze':
  sets=[[0,10],[0,7,10],[0,10,13],[0,3,10]]
  if kit in ('cut','rush'):sets=[[0,6,10],[0,3,10,13],[0,7,10],[0,3,9.5]]
  if kit=='drift':sets=[[0,10],[0,10],[0,7,10],[0,3,10]]
  for j in sets[z]:kick(j,.94 if j==0 else .82 if j==10 else .71)
  for j in [4,11,14] if kit=='cut' and z==1 else [4,12]:snare(j,.84 if j in [4,12] else .63)
  for j in range(0,lim,2):
   hit(j,'R' if i>3 and kit!='drift' else 'H',R.uniform(.12,.183),-.39,.001,R.integers(3))
   if j in (6,14) and kit!='drift':hit(j,'O',.23,.23,.003,1)
   if R.random()<.53:hit(j+1,'H',.102,.33,.005)
  if kit=='rise' and i>=4:
   div=[2,1,.5,.333333][i-4]
   for j in np.arange(0,lim-.01,div):hit(j,'G' if j%2 else 'J',.16+.073*(i-4)+.008*j,.24*sn(j/7),0,i%3)
 levels={'drift':.286,'liquid':.384,'rush':.486,'haze':.38,'half':.225,'cut':.614,'rise':.38}
 amp=levels[kit]*v;wild=kit in ('rush','cut')
 pat=['K.hgS..gg.KhShg.','K.h.S.gKhgKhS..g','KhhgShhgghK.Sghg','KhgKShghhhKgShgh','KghgShKSggKgShgK','KhhSSghggSKhShKg','KhgKShgSghKhSgKg','KghSSKghgKhgShKS'][(i+b.num)%4+(4 if wild else 0)]
 def sl(j,id,rate,w,a=0,d=.98,rev=False):
  b.put('mist' if kit=='haze' else 'br',p+j,chop((b.num+i//4)%2,id,rate,rev),amp*w,a,d,.0017,.003 if j%2==1 else 0)
 j=0
 while j<lim:
  c=pat[j]
  if z==3 and j==12 and lim==16 and kit!='haze':
   count=int(R.choice([6,8,10,12] if wild else [4,5,6]))
   for q in range(count):sl(12+4*q/count,[4,7,12,10][q%4],int(-3+11*q/count),1.03-.29*q/count,.48*sn(q/count),3.95/count)
   break
  if c=='.':j+=1;continue
  if wild and j+2<=lim and R.uniform()<(.28 if kit=='cut' else .121):
   m=int(R.choice([3,4,6]));src=R.choice([4,12,20,10,28])
   for h in range(m):sl(j+2*h/m,src,int(2+h*6/m),.94-.38*h/m,.4*sn(h/m),1.93/m)
   j+=2;continue
  idx=R.choice({'K':[0,10,16,26,32,35],'S':[4,12,20,28,36,44],'h':[2,6,9,13,18,25],'g':[3,5,8,15,19,27,30]}[c])
  sl(j,idx,int(R.choice([-3,0,2,3]) if wild else R.choice([0,1,1,2])),.91 if c in 'KS' else .74,R.uniform(-.24,.24),.99,wild and R.random()<.077)
  j+=1
