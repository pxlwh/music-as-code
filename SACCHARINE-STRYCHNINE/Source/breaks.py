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
from voices import kick,steel,sweet
def kit(b,idx,mode,r,V,limit):
 R=b.r;start=idx*16;i=idx%8;num=b.num
 if mode=='-':return
 if mode=='coda' and i>3:return
 if mode=='coda':mode='iron'
 def add(t,x,v,p=0,k='kit',d=None,sh=0):
  if t<limit:b.put(k,start+t,x,V*v,p,d,sh=sh)
 def dk(t,v=.92):
  if t>=limit:return
  add(t,drum('k'),v);b.trig(start+t,v)
 def sn(t,v=.85):
  if t>=limit:return
  add(t,drum('s',1),v,-.05,sh=.001);add(t,drum('l',2),v*.38,.19,sh=.009)
  b.trig(start+t,v*.42)
 def pound(t,m,d=3.82,shift=0,v=1):
  if t>=limit:return
  pitch=r+shift
  while pitch<27:pitch+=12
  while pitch>39:pitch-=12
  add(t,kick(pitch,m),v,0,'boot',min(d,limit-t))
  b.trig(start+t,1)
 heavy=mode in ['iron','crush','speed','stomp','hard','happy']
 if heavy:
  harsh=mode not in ['happy','hard']
  style=0 if mode=='happy' else 1 if not harsh else [2,3,5,4,2,6,5,2,4,6][(num+idx//4)%10]
  if b.num<9:style=min(style,2)
  for j in range(0,limit,4):
   div=1
   if mode=='stomp' and j in (4,12) and i%2==0:continue
   if i%4==3 and j==12:div=R.choice([2,3,4] if harsh else [1,2])
   if mode in ('crush','speed') and (j+i*2)%8==6:div=2
   if mode=='speed' and (i in (2,6) and j==8 or i==5 and j==4):div=3
   if mode=='speed' and i in (1,5) and j==12:continue
   for h in range(div):
    m=style if div==1 or h==0 or not harsh else 2+(style+h)%5
    pound(j+4*h/div,m,3.92/div,0 if h==0 else [0,3,7,-1][h],.98 if h==0 else .8)
   if j in (4,12):sn(j,.56 if harsh else .74)
   if mode!='stomp':add(j+2,drum('o',1),.31,.22)
   if harsh and (j==0 or i%2==1):add(j,steel((i+j)%7),.24,-.44,'iron')
  if mode=='speed' and i in (1,5):
   for k in range(8):add(12+k/2,piece(1,4,k-2),.52-.032*k,.4*sin(k/8),'cut',.49)
 elif mode in ('half','grind','toy'):
  for t in [[0,11],[0,6,13],[0,3,10],[0,6,11,14]][i%4]:dk(t,.73 if mode=='toy' else .93)
  if mode!='toy' or i%2:sn(8,.58 if mode=='toy' else .87)
  for t in (2,6,10,14):add(t,drum('h'),.16,.28)
  for t in (3,7,13):add(t,drum('m',1) if mode=='toy' else steel(i),.117,-.35)
  if mode=='toy':add(15,sweet(67+i%2*5),.19,.46,'fx')
  return
 elif mode=='lift':
  for j in range(0,limit,4):dk(j,.94-.04*i)
  if i<6:sn(4);sn(12)
  return
 elif mode in ('dash','skip','cut','panic'):
  for t in [[0,10],[0,7,10],[0,3,10,13],[0,6,10]][i%4]:dk(t,.94 if not t else .73)
  for t in ([4,11,14] if i==5 else [4,12]):sn(t)
 elif mode=='pop':
  for j in range(0,limit,4):
   dk(j);add(j+2,drum('o',2),.31,.18)
  sn(4);sn(12)
 for j in range(0,limit,2):
  add(j,drum('w' if i>=4 else 'h',i%3),.15 if j%4==0 else .11,-.37)
  if i%2 and mode!='stomp':add(j+1,drum('h',2),.104,.34,sh=.004)
 power={'happy':.21,'hard':.18,'pop':.21,'cut':.62,'dash':.46,'skip':.29,'speed':.44,'panic':.76,'crush':.31}.get(mode,0)
 if not power:return
 kt=(idx//8+num)%3;wild=mode in ('cut','panic','speed');multiple=mode=='panic'
 line=loops[(12 if multiple else 8 if wild else 4 if mode=='dash' else 0)+i%4]
 j=0
 while j<limit:
  c=line[j]
  if c=='.':j+=1;continue
  if j==12 and i%4==3 and limit==16:
   count=R.choice([6,8,10,12,16]) if wild else 6
   for z in range(count):
    x=piece(kt,[4,7,20,10][z%4],round(-3+13*z/count))
    add(j+4*z/count,x,power*(1-z/count*.28),.45*sin(z/count),'cut',3.97/count)
   break
  if wild and j+2<=limit and R.random()<(.31 if multiple else .16):
   count=int(R.choice([3,4,6,8]));id=R.choice([4,10,12,36,44])
   for z in range(count):
    x=piece(kt,id,int(2+z*9/count),z==count-1 and i%2==1)
    add(j+2*z/count,x,power*(.94-z/count*.32),.45*sin(z/count),'cut',1.98/count)
   j+=2;continue
  ids={'K':[0,10,16,26,34,48],'S':[4,12,20,28,36,44],'g':[3,7,8,15,27,35],'h':[1,2,6,9,13,21,24]}
  x=piece(kt,R.choice(ids[c]),round(12*np.log2(b.bpm/160))+int(R.choice([-3,0,0,0,2]) if wild else 0),wild and R.random()<.058)
  add(j,x,power*(.91 if c in 'KS' else .67),R.uniform(-.21,.21),'cut',.984)
  j+=1
