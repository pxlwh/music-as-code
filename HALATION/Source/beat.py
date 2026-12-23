from light import *
u=S*60/168/4
N=S*234
def put(track,j,x,v=1,p=0,d=None,fade=.01,shift=0):
 i=max(0,round(j*u+shift*S));size=min(len(track)-i,len(x))
 if d is not None:size=min(size,round(d*u))
 if size<=0:return
 y=x[:size]
 if y.ndim==1:y=pan(y,p)
 elif p:y=y*np.sqrt(np.array([1-p,1+p],'f'))
 y=y*v
 if d:close(y,fade)
 track[i:i+size]+=y
def session(kind):
 R=rng(507+kind);z=round(S*60/119/4);x=np.zeros((z*128+S,2),'f')
 for i in range(128):
  j=i%16
  def hit(k,v,p,lag):
   a=round(i*z+lag*S+(.007*S if j%2 else 0))
   y=drum(k,int(R.integers(3)));x[a:a+len(y)]+=pan(y,p)*v
  if j in [0,10] or (j==7 and i//16%2):hit('B',.96,0,0)
  if j in [4,12]:hit('J' if kind else 'S',.93,-.05,.0018)
  if j in [[3,6,9,15],[2,6,8,11,13],[3,7,9,14],[1,5,8,13,15]][i//16%4]:hit('G',R.uniform(.16,.39),-.15,.002)
  if j%2==0:hit('R' if kind else ('O' if j in [6,14] else 'H'),R.uniform(.213,.38),.29,.003)
  else:hit('H',R.uniform(.078,.17),.18,.002)
 x+=space(x,.655,155,9900,791+kind)*.3
 x=lp(sat((1.61 if kind else 2.1)*x),10800)
 return signal.resample_poly(x,119,168,axis=0)
def drums():
 loops=[session(k) for k in [0,1]]
 a,br,mist,fx=[np.zeros((N,2),'f') for j in range(4)];k=np.zeros(N,'f');R=rng(1837)
 sections=['-','m','a','a','b','c','a','c','h','-','m','c','b','x','x','b','c','a','m','-']
 for bar in range(160):
  typ=sections[bar//8];b=bar*16;z=bar%8
  lim={15:8,31:14,47:12,63:10,71:10,87:12,95:8,111:15,127:10,135:14,143:10,151:8}.get(bar,16)
  if bar in (8,16,32,48,64,80,88,96,112,128,144,152):
   put(fx,b,np.stack([drum('C',n) for n in (0,2)],1),.48 if typ in 'hm-' else .82)
  if typ=='-':continue
  def hit(j,t,v,p=0,lag=0,take=0):
   if j<lim:put(a,b+j,drum(t,take),v,p,shift=lag)
  def key(j,v):
   if j>=lim:return
   t=time(.179);i=round((b+j)*u);y=k[i:i+len(t)]
   np.maximum(y,v*(1-ramp((t-.035)/.14))**1.52,out=y)
  if typ=='h':
   for j in [[0,10],[3,6,14],[0,7,10],[0,3,13]][z%4]:
    hit(j,'K',.77);key(j,.85)
   hit(8,'W',.48,.09);hit(8,'G',.23,-.23,.009,1)
   for j in range(2,lim,4):hit(j,'O',.114,.3,.003)
  elif typ!='m':
   kk=[[0,10],[0,7,10],[0,10],[0,3,10],[0,10],[0,7,10,14],[0,10],[0,3,10]][z]
   ss=[4,12]
   if typ=='b' and z%2:ss=[4,11,14];kk=[0,6,9]
   if typ=='c' and z%4==2:ss=[4,12,15];kk=[0,3,10]
   if typ=='x':kk=[[0,6,10],[0,3,10],[0,7,10,13],[0,3,9]][z%4];ss=[4,12] if z%4!=3 else [4,7,11,14]
   for j in kk:
    v=1.06 if j==0 else .94 if j==10 else .65
    hit(j,'K',v);key(j,min(1,v))
   for j in ss:
    v=.87 if j in [4,12,11] else .56
    hit(j,'S',v,-.02,.0013,1);hit(j,'L',v*.19,.21,.009);key(j,.31)
   for j in range(0,lim,2):
    hit(j,'H' if typ=='a' or z in (0,1) else 'R',R.uniform(.142,.19) if j%4 else .105,-.425,.002,int(R.integers(3)))
    if j in [6,14]:hit(j,'O',.175,.29,.005)
    if typ in 'bcx' or bar in range(24,32):
     put(a,b+j+.98,shaker(int(R.integers(4))),.107 if j%4==0 else .162,.52,shift=.0053)
    if typ=='x' and j in (0,4,8,12):hit(j+1,'W',.162,-.36,.005)
   if z in (1,5):hit(15,'G',.23,-.22,.004,2)
  dest=mist if typ in 'mh' else br
  level={'m':(.55+.059*z) if bar<144 else .88-.046*z,'h':.52,'a':.48,'b':.52,'c':.53,'x':.58}[typ]
  src=loops[(bar//4+bar//16)%2]
  def chop(j,start,d,g=1,pitch=0,rev=False,p=0):
   if j>=lim:return
   q=min(lim-j,d);pos=np.arange(0,round(u*q))*2**(pitch/12)+round(start*u);i=pos.astype(int)
   w=(pos-i)[:,None];x=src[i]*(1-w)+src[i+1]*w
   if rev:x=x[::-1]
   x[:44]*=np.linspace(0,1,44)[:,None]
   put(dest,b+j,x,level*g,p,q,.0025)
  i=16*(bar%6)
  if typ in 'ahm' and z%4!=3:
   chop(0,i,8);chop(8,i+8,8)
  else:
   cells=[[0,2,4,6,8,10,12,14],[0,3,4,6,15,10,12,3],[0,14,4,7,6,10,12,6],[0,2,4,14,8,10,12,15]][z%4]
   for j,srcid in enumerate(cells):
    q=j*2
    if q>=lim:break
    if (z in [3,7] and q>=12) or (typ=='x' and j in [1,4] and z%2):
     steps=3 if q==14 or typ=='x' else 2
     for e in range(steps):chop(q+e*2/steps,i+([4,3,6][e] if q>=12 else [6,3,6][e]),2/steps,1-.15*e,-2+e*2,False,(e-1)*.37)
    elif typ in 'bx' and z%2 and j in (5,6,7):
     chop(q,i+[9,6,12][j-5],2,.88,0)
    else:chop(q,i+srcid,2,.96,0 if z%2==0 else .28,typ=='x' and j==3 and z%3==0)
  if bar in [15,47,87,95,127]:
   m=lim
   for n in range(5):put(br,b+m-2+n*.4,drum('G',n%3),.13+n*.063,.2-.09*n,.398,.003)
   put(fx,b+14,drum('O')[::-1],.26,-.5,2,.017)
 a=sat(1.43*a)*.748+bp(br,111,14570)*.757+bp(mist,266,2470)*.67+fx*.41
 a+=space(a,.49,368,7660,660)*.134
 np.save('build/d',a);np.save('build/k',k)
if __name__=='__main__':drums()
