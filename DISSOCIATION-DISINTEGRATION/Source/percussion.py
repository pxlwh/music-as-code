from timbre import *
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
loops=[
 'K.hhS..ghhK.S.hg','K.h.S.gK.hhKS.g.','K..gS.hgK.KhS.hK','K.gKS.hgg.K.Sghg',
 'KhhgShhgg.KhShhg','KhgKShghh.KgShgh','KhKghhSghgKhShhg','KhghShhKghSgShKg',
 'KggKS.hKggKhSghg','K.SggKSgKhghSgKS','KghSSgKhgSKgShgK','KSgKgSghSSKgSKgh',
 'KghKSgSSgKgKShSK','KSSgKghKSSKgSgSK','KSgKSghSSKSKgSSK','KgSSSKgSSgKSKgSK']
def beat(b,mode,vol,ix,lim=16):
 # fog, dust, liquid, jungle, knife, riot, march, half, gabber, speed
 R=b.r; base=ix*16; strength={'fog':0,'dust':1,'liquid':2,'jungle':3,'knife':4,'riot':5,'march':3,'half':2,'gabber':4,'speed':5}[mode]
 hard=mode in ('gabber','speed'); wild=strength>=4
 fill=ix%8==7 or (ix%4==3 and strength>1)
 def strike(j,k,v=1,p=0,shift=0,var=None):
  if j>=lim:return
  b.put('d',base+j,drum(k,int(R.integers(3)) if var==None else var),v*vol,p,shift)
 def kick(j,v):
  if j>=lim:return
  strike(j,'k',v,0,0,0)
  b.trig(base+j,v)
 def sn(j,v):
  if j>=lim:return
  strike(j,'s',v,-.038,.00085,0 if not wild else 1)
  if strength>1:strike(j,'l',v*.28,.14,.007)
  b.trig(base+j,v*.4)
 if mode=='half':
  for j in [[0,6,11],[0,3,10,14],[0,7,11],[0,3,6,13]][ix%4]:kick(j,.91 if j==0 else .73)
  sn(8,.92)
  for j in [2,4,6,9,10,11,14]:strike(j,'h',.19 if j%2==0 else .085,.23,.002)
  for j in [3,7,13]:strike(j,'m',.107,-.46)
  if not fill:return
 if hard:
  pitches=b.roots[ix]
  if pitches<29:pitches+=12
  for j in range(0,lim,4):
   if fill and j>=12:break
   if mode=='speed' and ix%4 in (1,2) and j==8:continue
   for start in ([j,j+2] if mode=='speed' and (ix+j//4)%4==3 else [j]):
    if start>=lim:continue
    d=1.86 if j!=start or (mode=='speed' and (ix+j//4)%4==3) else 3.83
    b.put('hard',base+start,hammer(pitches,((ix//4)+b.num)%3),.92*vol,dur=d,fade=.02)
    b.trig(base+start,1)
    strike(start,'k',.41,0,0,1)
   strike(j+2,'o',.26,.19)
   if j%8==4:sn(j,.62)
 if mode=='march':
  for j in range(0,lim,4):
   kick(j,.91);strike(j+2,'o',.29,.22)
   if j%8==4:sn(j,.77)
 if mode in ['liquid','jungle','knife','riot']:
  kicks=[[0,10],[0,7,10],[0,10,13],[0,3,10]][ix%4]
  if wild:kicks=[[0,6,10],[0,3,10,14],[0,7,9.5],[0,3,6,10]][ix%4]
  for j in kicks:kick(j,.87 if j==0 else .7)
  for j in ([4,11,14] if wild and ix%4==1 else [4,12]):
   if not(wild and fill and j==12):sn(j,.74 if j in [4,12] else .56)
 if strength>1:
  for j in range(0,lim,2):strike(j,'w' if ix%8>=4 else 'h',R.uniform(.105,.176),-.37,.001)
  if ix%2==1:
   for j in [3,7,11,15]:strike(j,'h',.11,.42,.005)
 kit=(b.num+ix//8)%3
 pat=loops[(0 if strength<3 else 4 if strength==3 else 8 if strength==4 else 12)+(ix+ix//8)%4]
 prob=[.17,.36,.35,.55,.66,.73][strength]
 if hard:prob*=.75 if mode=='speed' else .54
 if mode=='march':prob*=.54
 def sliceit(j,letter,gain,trans=0,rev=False,p=0,d=.985,idx=None):
  if j>=lim:return
  id=R.choice({'K':[0,10,16,26,34,48],'S':[4,12,20,28,36,44,52,62],'h':[1,2,6,8+1,13,21,24,38+2],'g':[3,7,8,15,22,27,35,47,51]}[letter]) if idx==None else idx
  pitch=round(12*np.log2(b.bpm/160))+trans
  x=piece(kit,id,pitch,rev)
  b.put('mist' if strength==0 else 'cut',base+j,x,prob*gain*vol,p,.003 if j%2==1 and not wild else 0,dur=d,fade=.0014)
 j=0
 while j<lim:
  if fill and j>=12:break
  ch=pat[j]
  if ch=='.':j+=1;continue
  if wild and j+2<=lim and R.random()<(.18 if strength==4 else .31):
   m=int(R.choice([3,4,6,8] if strength==5 else [3,4,4,6]))
   tr=R.choice([-1,1]);src=R.choice([4,12,27,36,10,44])
   for k in range(m):
    sliceit(j+k*2/m,'S',(.88-.43*k/m),int(tr*k*6/m),False,.47*sin(k/m),1.92/m,src)
   j+=2;continue
  if strength==0 and j%3==1:j+=1;continue
  g=(.91 if ch in 'KS' else R.uniform(.65,.92))
  sliceit(j,ch,g,int(R.choice([-4,-2,0,2,4])) if wild and R.random()<.28 else 0, wild and R.random()<.074,R.uniform(-.16,.16))
  j+=1
 if fill and lim>12:
  v=(ix//4+b.num)%5
  if strength<=2:
   for j in [12,13.5,14,15]:sliceit(j,'S' if j==12 else 'g',.83,0,j==15)
   if ix%16==15:strike(14,'t',.39,.16)
  else:
   count=([6,8,10,12,16] if wild else [4,5,6,6,8])[v]
   for k in range(count):
    at=12+4*k/count
    sliceit(at,'K' if k%5==2 else 'S',1.12-.22*k/count,int((k/count-.5)*[6,12,-13,-7,15][v]),k==count-1,.54*sin(k/count),3.86/count)
   if v in (0,2,4):
    for j in range(4):strike(12+j,'t',.54,.51-.33*j,var=3-j)
   else:
    sn(12,.64);kick(14,.6)
