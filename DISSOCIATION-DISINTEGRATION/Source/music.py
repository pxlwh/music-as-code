from percussion import *
# F# minor. Root, inner voices, and top notes for the arpeggiator
vo={
 'd':(26,[50,57,61,64,66]),'f':(30,[54,57,61,64,68]),'e':(28,[52,56,59,64,66]),
 'a':(33,[52,57,61,64,71]),'b':(35,[50,54,57,61,66]),'c':(25,[52,56,59,61,68]),
 'C':(25,[53,56,59,61,68]),'s':(32,[52,56,59,64,68]),'i':(37,[52,57,61,64,69]),
 'n':(30,[54,57,61,66,69]),'g':(31,[50,55,59,62,66]),'h':(28,[52,57,59,64,69]),
 'm':(26,[50,54,57,62,69]),'x':(25,[53,56,59,62,65]),'q':(30,[54,59,61,66,71])}
seqs={
 'A':'ddaaeeff','B':'ddb bffcc'.replace(' ',''),'C':'ffeeddaa','D':'bbiiddeC',
 'E':'ddffaas s'.replace(' ',''),'F':'aassffdd','G':'bbddffhh','H':'ffee bbdC'.replace(' ',''),
 'I':'ddcffehh','J':'nnngmmCx','K':'ffggddCC','L':'bbggnnCC','M':'nnqnggCx',
 'N':'ffddaaee','O':'ddbbCCxx','P':'qqnnddcc','Q':'ddaa bbcc'.replace(' ',''),'R':'mmggeexC',
 'S':'ffccddbb','T':'nngnmgCx','U':'ffddbbCC','V':'ddhheeff','W':'ddaaeeqq'}
# Piano sentences. Pitches are written in sixteenth-note time, with space for tails.
mel={
 'A':['0.73.5 6.76.2 8.73.3 11.71.4','2.69.9 13.68.2','0.69.8 9.73.4','4.76.5 10.71.4','0.68.5 6.71.2 8.76.6','0.73.6 7.71.4 12.68.2','0.69.10 12.68.3','0.66.10'],
 'B':['0.66.4 4.69.4 10.73.5','0.76.9 12.73.2','0.71.7 8.69.3 11.66.4','6.64.4 10.61.4','0.64.5 6.66.9','4.69.4 9.68.2 12.66.4','0.64.6 8.61.6','6.64.4'],
 'C':['0.78.11 12.76.3','0.73.5 6.69.6 13.73.2','0.71.10 11.68.3','0.64.8 10.68.4','0.69.6 6.73.3 10.76.4','0.78.7 8.81.6','0.80.6 7.76.5','0.73.12'],
 'D':['0.71.6 6.69.4 10.66.3','0.62.9','2.64.3 6.69.4 10.68.3','0.64.11','0.66.5 6.69.2 8.73.5','0.74.7 9.73.3 12.69.3','0.68.5 7.71.5','0.68.6 8.65.5'],
 'E':['0.73.6 6.76.2 8.73.3 11.71.4','0.69.11 12.73.3','0.78.4 6.76.3 10.73.4','2.69.5 8.68.6','0.64.5 6.69.3 10.73.4','0.76.11 12.73.3','0.71.9 10.68.5','0.64.8'],
 'F':['0.76.9 10.73.2 12.71.3','0.69.7 8.73.6','0.68.9 10.71.3','0.76.6 8.80.5','0.81.8 9.80.4','0.76.5 6.73.5 12.69.2','0.66.10 12.64.2','0.62.11'],
 'G':['0.66.4 6.69.3 10.71.4','0.73.6 8.69.6','0.66.4 6.69.3 10.73.4','0.76.6 8.74.5','0.73.7 8.69.6','0.68.4 4.66.9','0.64.8 9.66.5','0.69.9'],
 'H':['0.73.5 6.76.2 8.73.3 11.71.4','2.69.8 12.66.3','0.68.8 9.71.5','0.76.5 6.71.6','0.74.6 6.73.2 8.71.5','0.69.7 10.66.4','0.64.4 5.66.7','0.65.12'],
 'J':['0.66.3 3.73.2 6.76.3 10.73.4','0.71.2 3.69.3 6.66.5 12.61.3','0.66.6 8.69.4 12.73.3','0.74.2 3.71.3 6.67.4 11.62.4','0.66.6 6.69.2 8.74.5','0.73.4 6.69.3 10.66.5','0.65.4 6.68.4 10.73.4','0.74.3 4.71.3 8.68.3 12.65.3'],
 'K':['0.78.7 8.73.6','0.69.4 4.68.3 8.66.7','0.67.7 8.71.6','0.74.6 7.79.6','0.78.8 10.74.5','0.73.6 8.69.5','0.68.4 4.71.3 8.73.4','0.77.11'],
 'N':['0.73.4 6.76.2 8.73.3 11.71.4','2.69.9','0.66.7 8.69.4','0.73.6 8.74.6','0.76.9 10.73.4','0.71.6 8.69.6','0.68.4 6.71.3 10.76.4','0.80.9'],
 'U':['0.78.7 8.76.6','0.73.6 6.69.8','0.66.5 6.69.2 8.73.6','0.74.7 9.73.5','0.71.6 6.69.3 10.66.4','0.62.8 10.66.4','0.65.5 6.68.2 8.73.6','0.77.7 8.80.5']}
class Block:
 def __init__(self,num,params):
  self.num=num;self.bpm,self.plan=params;self.u=S*15/self.bpm
  self.r=rn(5121+num);self.N=round(self.u*512)+S*7
  self.arr={k:np.zeros((self.N,2),'f') for k in 'd cut mist hard sub piano sky gtr lead seq fx'.split()}
  self.hits=[]
  self.seq=''.join(seqs[s[0]] for s in self.plan)
  self.roots=[vo[k][0] for k in self.seq]
  assert len(self.seq)==32
 def put(self,k,j,x,v=1,p=0,shift=0,dur=None,fade=.011):
  n=max(0,round(j*self.u+S*shift));L=min(len(x),self.N-n)
  if dur!=None:L=min(L,round(dur*self.u))
  if L<=0:return
  z=x[:L]
  if z.ndim==1:z=pan(z,p)
  elif p:z=z*np.sqrt([1-p,1+p])
  y=(z*v).astype('f')
  if dur!=None:
   w=min(round(fade*S),L//2);y[-w:]*=np.linspace(1,0,w)[:,None]
  self.arr[k][n:n+L]+=y
 def trig(self,j,v):self.hits.append((round(j*self.u),v))
 def note(self,j,n,d,v,kind,p=0):
  self.put(['piano','piano','seq','lead','seq'][kind],j,key(n,kind),v*self.r.uniform(.89,1.04),p,self.r.uniform(0,.008),d+[9,7,2,1.6,1][kind],[.59,.42,.17,.115,.069][kind])
 def chord(self,j,ms,d,vol,mode=0):
  a=[.43,.113,.038,.66][mode];rel=[.78,.47,.21,.91][mode]
  dur=self.u*d/S;t=tm(dur+rel)
  for l,n in enumerate(ms):
   x=wash(n,mode,int((j//16+self.num+l)%2))[:len(t)]
   g=gate(t,min(a,dur*.43),dur,rel)*(.87+.13*sin(t*.58+l*.237))
   self.put('gtr' if mode in (1,2) else 'sky',j,x*g[:,None],vol/len(ms)**.5,(-1)**l*.31)
 def bass(self,j,n,d,v,mode):
  t=tm(self.u*d/S);g=gate(t,.007,t[-1]-.04,.04)
  self.put('sub',j,low(n,mode)[:len(t)]*g[:,None],v)
 def sweep(self,j,d,v,rev=False):
  t=tm(self.u*d/S);q=t/t[-1];z=self.r.normal(size=(len(t),2))
  x=(bp(z,510,1610)*1.45*(1-q[:,None])+bp(z,1960,13700)*q[:,None]**2)
  x*=((.045+.95*q**2)*clip(q/.11)*clip((1-q)/.024))[:,None]
  self.put('fx',j,x[::-1] if rev else x,v)
 def boom(self,j,v):
  t=tm(2.84);x=sin(ph(43+124*np.exp(-t/.068)))*env(t,.003,.47)
  self.put('fx',j,x,v*1.67)
  self.put('fx',j,np.stack([drum('c',0),drum('c',1)],1),v)
  self.sweep(j,21,.58*v,True)
 def bassline(self,j,r,b,m,v):
  if m=='-':return
  if m in 'sw':
   self.bass(j,r,15.98,v,0 if m=='s' else 1);return
  if m=='o':
   for i in range(2,16,4):self.bass(j+i,r,1.89,v,2)
   return
  idx=b%4
  pats=[[(0,5.88,0),(6,3.68,12),(10,5.87,0)],[(0,6.74,0),(7,2.68,7),(10,3.4,0),(13.5,2.39,12)],[(0,9.83,0),(10,2.8,0),(13,2.8,7)],[(0,2.81,0),(3,4.81,0),(8,1.84,12),(10,3.6,0)]]
  if m=='z':
   pats=[[(0,2.69,0),(3,2.64,0),(6,1.7,12),(8,2.59,0),(11,2.7,7),(14,1.81,0)],[(0,1.78,0),(2,1.65,12),(4,3.65,0),(8,1.7,0),(10,3.72,0),(14,1.79,7)]]*2
  for k,d,n in pats[idx]:
   self.bass(j+k,r+n,d,v*(.76 if n else 1),{'r':1,'x':2,'z':3}[m])
 def render8(self,part):
  # chord sequence, drum performance, bass articulation, layers, lead, energy, ending
  seq,dr,ba,inst,line,V,end=self.plan[part]
  P=part*128;R=self.r
  if '!' in inst:self.boom(P,.91*V)
  if '~' in inst:self.sweep(P+98,29.79,.75*V)
  if '^' in inst:self.sweep(P+112,14.67,1.18*V)
  for i in range(8):
   b=part*8+i;j=b*16;r,ms=vo[self.seq[b]]
   limit=16 if i<7 else end
   if dr!='-':beat(self,dr,V,b,limit)
   if i==7 and end<=8 and dr in ('knife','riot','speed','gabber'):
    for h in range(12):self.put('cut',j+end-2+h*.25,piece(2,4,h-4),.64*V*(1-h/13),.53*sin(h/8),dur=.225,fade=.0012)
   if limit>=12 or ba in 'sw':self.bassline(j,r,b,ba,V*.97)
   elif ba!='-':self.bass(j,r,max(1,limit),V,1)
   if 'p' in inst:self.chord(j,ms,15.91,V*.88)
   if 'v' in inst:self.chord(j,[ms[1]+12,ms[2]+12,ms[3]+12],15.8,V*.55,3)
   if 'g' in inst:
    self.chord(j,[ms[0]-12,ms[0],ms[1],ms[2],ms[-1]],15.72,V*.95,1)
   if 'u' in inst:
    for off,du in ([(0,5.56),(6,3.68),(10,5.32)] if i%2==0 else [(0,9.65),(10,3.62)]):
     if off<limit:self.chord(j+off,ms,du,V,2)
   if 't' in inst:
    for off in [0,3,6,10,13] if i%2==0 else [0,3,7,10,14]:
     if off<limit:self.chord(j+off,ms[:4],1.34,V*.84,2)
   if 'k' in inst or 'e' in inst:
    kind=1 if 'e' in inst else 0
    if i%2==0 or self.seq[b]!=self.seq[b-1]:
     self.note(j,r+12,23,.77*V,kind,-.21)
     for h,n in enumerate(ms[:4]):self.note(j+h*.24,n,17+h,.49*V,kind,(h-2)*.17)
    else:
     for k in (0,6,11) if i in (3,7) else (4,10):
      self.note(j+k,ms[R.choice([1,2,3,4])],6,.43*V,kind,.24)
   if 'a' in inst or 'l' in inst or 'y' in inst:
    st=1 if 'y' in inst else 2 if 'a' in inst else 4
    for h in range(0,limit,st):
     w=(j+h)//st;z=[0,2,4,3,1,2,3,2,0,3,4,2,1,3,2,4][(w+self.num//3)%16]
     self.note(j+h,ms[z]+(12 if 'y' not in inst or w%3 else 0),st,.51*V*(1 if w%4==0 else .68),4 if 'y' in inst else 2,.65*sin(w/11))
   if line!='-':
    for idx,event in enumerate(mel[line[0]][i].split()):
     off,n,d=map(int,event.split('.'));q=j+off
     if i==7 and off>=end:continue
     for char in line[1:]:
      kk='prblx'.index(char)
      self.note(q,n-(12 if char=='x' else 0),d,[.98,.81,.66,.92,.73][kk]*V*(.83 if d<=3 else 1),kk,.13 if char in 'bl' else -.13)
   if 'j' in inst:
    for h in (2,6,10,14):
     if h<limit:self.put('d',j+h,drum('o',2),.22*V,-.28)
   if 'z' in inst and i>3:
    div=[2,1,.5,.25][i-4]
    for h in np.arange(0,limit,div):
     self.put('cut',j+h,piece(2,4,int((i-4)*3+h/5-5)),V*(.19+.09*(i-4)+h*.008),.44*sin(h/4),dur=div*.95,fade=.002)
  if end<16:
   n=round((P+112+end)*self.u)
   for k in ('sub','hard','gtr','d','cut') if end>=8 else ('sub','hard','gtr','d','cut','piano','lead','sky','seq'):
    a=self.arr[k];L=round(S*.035);a[n:n+L]*=np.linspace(1,0,L)[:,None];a[n+L:]=0
