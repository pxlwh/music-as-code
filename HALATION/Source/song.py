from beat import *
# Dmaj9, C#m7, F#m9, E6/G#, Amaj9, Bm9, Eadd9, C#7b9, F#m11/A, B13sus
h={
'D':(26,[50,57,61,64,66]),'C':(25,[49,56,59,64,68]),'F':(30,[52,57,61,66,68]),
'G':(32,[52,56,59,64,66]),'A':(33,[52,56,59,61,64]),'B':(35,[50,54,57,61,66]),
'E':(28,[52,59,64,66,68]),'X':(25,[49,56,59,62,65]),'I':(33,[52,57,59,61,66]),'U':(35,[52,57,61,64,68]),
'H':(28,[50,57,61,64,68]),'M':(30,[52,57,61,68,71])}
song=['DDCCFFGA','DDCCFFGA','DDCCFFGA','DDCCFFEX','BBCCDDEE','DDCCFFGA','FFIIBBEX','DDCCFFGA','BBCCDDEE','DDCCFFGA','BBCCDDEX','FFIIBBHH','DDCCFFGA','DDCCFFEX','BBCCDDEE','FFIIBBEX','DDCCFFGA','DDCCFFGH','BBCCDDEE','DDCCFFMM']
# 16th-note positions, pitch and duration. Phrases overlap the downbeat.
A=[(0,76,5.8),(6,73,3.34),(10,71,4.5),(18,69,8.1),(29,68,2.69),
   (32,64,6.4),(39,68,2.5),(42,71,9.7),(55,73,3.5),(59,76,3.6),
   (64,78,9.6),(74,76,3.93),(78,73,9),(90,69,3.7),(96,71,6.85),(103,68,4.27),(112,64,8)]
B=[(3,73,6.9),(10,69,4),(16,66,6.4),(26,69,5),(32,68,8.96),(42,64,8.51),(55,68,2.6),(58,71,4.8),
   (64,73,11.4),(76,76,4.55),(81,81,6.6),(88,80,5),(94,76,5),(100,71,5),(106,68,7),(116,66,10)]
C=[(0,69,4),(6,68,3),(10,66,10),(26,61,5.8),(32,64,11),(46,66,6),(55,69,6),(62,73,13),(76,71,3),(80,69,8),(90,66,8),(103,68,7),(114,65,9)]
D=[(0,81,7),(10,80,4),(14,76,7.25),(26,73,4.6),(32,71,5.8),(39,68,4),(46,64,6),(58,68,3),(61,69,6),(68,73,8),(80,78,10),(94,76,4),(100,71,5),(106,68,4),(112,69,13)]
def instruments():
 R=rng(11287)
 padbus,el,bass,lead,top,fx=[np.zeros((N,2),'f') for _ in range(6)]
 for g,s in enumerate(song):
  P=g*128
  for i,c in enumerate(s):
   b=P+i*16;root,notes=h[c];bar=g*8+i
   at=i==0 or s[i-1]!=c
   l=32 if i<7 and c==s[i+1] else 16
   if at:
    wide=[1,.88,.71,.86,1,.84,.96,.86,1.04,1,.86,.86,.93,.77,.98,.87,1,.9,.85,.73][g]
    for q,n in enumerate(notes):
     put(padbus,b,pad(n),wide*[.59,.54,.52,.53,.423][q],(-1)**q*.17,l+8 if bar!=158 else 62,.72)
    if g in (4,8,9,11,14,16,19):
     put(padbus,b+3,pad(notes[-2]+12),.235,-.31,l+5,.62)
   if g in [0,8,9,19]:
    hits=[(0,27.9,.89),(23,6.11,.43)] if at else []
    if l==16:hits=[(0,15,.81)]
    if bar==158:hits=[(0,43.4,.95)]
   elif g in (3,6,7,12,13,15):
    hits=[[(0,5.8,.91),(10,4.4,.68)],[(2,5.6,.68),(11,3.65,.77)],[(0,8.77,.83),(13,2.7,.51)],[(6,6,.69)]][i%4]
   elif g in [1,5,10,16,18]:hits=[(0,l-.4,.65)] if at else [(7,7,.47)]
   else:hits=[(0,12,.8)] if at else [(3,5,.52),(10,4.9,.61)]
   for j,d,v in hits:
    for q,n in enumerate(notes):
     off=(q*.016 if g in (0,9,19) else q*.006)+R.uniform(0,.007)
     put(el,b+j,keys(n,int(j==0 and q>1)),v*R.uniform(.775,1.02),(n-58)*.027,d,.144,off)
    if g in [0,9,19]:put(el,b+j,keys(root+12 if root<33 else root,0),v*.79,0,d,.21)
   if g not in (0,9,19):
    v=.65 if g==1 else .72 if g in [8,18] else .94
    if g in [1,8,10,18]:seq=[(0,l-.2,root,0)] if at else []
    else:
     upper=root+12 if root<=30 else root+7
     seq=[[(0,9.8,root,0),(10,5.83,root,0)],[(0,6.77,root,0),(7,2.7,upper,-.36),(10,5.7,root,1)],
          [(0,15.8,root,-.23)],[(0,3,root,0),(3,6.6,root,0),(10,4.28,root,0),(14.5,1.42,upper,0)]][(i+(g%2)*2)%4]
     if g in [3,7,12,13,15] and i%2==1:seq=[(0,5.83,root,0),(6,3.68,root+7,-1.2),(10,3.89,root,2),(14,1.92,root+12,0)]
     if g==11 and i<4:seq=[(0,15.94,root,0)]
    for j,d,n,o in seq:
     if bar in [15,47,63,87,95,127,143,151]:d=min(d,8-j)
     if d>0:put(bass,b+j,sub(n,o,int(g in [6,7,11,12,13,14,15])),v*(.775 if n!=root else 1),0,d,.031)
   if g in [1,3,6,11,13,15,17] and i%4!=3:
    for q,j in enumerate(([0,3,6,10,13] if i%2==0 else [2,6,9,12])):
     idx=([1,3,4,2,3] if i%2==0 else [2,1,3,4])[q]
     n=notes[idx]+12
     put(top,b+j,bell(n),R.uniform(.224,.41),.58*sn((b+j)/17),5.62,.178)
   if bar in (7,15,31,47,63,71,79,87,95,111,127,143,151):
    nextnotes=h[song[g+1][0]][1]
    for q,n in enumerate(nextnotes[1:]):
     x=keys(n,1)[:round(27*u)][::-1].copy()
     x*=np.linspace(0,1,len(x))**1.4
     put(fx,b-11,x,.41,(-1)**q*.41,27,.013)
  phrase=[A,None,A,None,B,D,C,A,B,A,B,None,A,D,B,C,D,A,B,A][g]
  if phrase is None:continue
  for q,(j,n,d) in enumerate(phrase):
   if g==0 and j>=52 or g==10 and j<55 or g==17 and j<63 or g==19 and j>82:continue
   if g in [0,9,19,8,17]:
    put(lead,P+j,keys(n,1),.98 if g!=17 else .84,-.135,d+5,.23,.006)
    put(top,P+j,bell(n+12),.23,.492,d+5,.13)
   else:
    o=-1.55 if q in (0,8) else .72 if q%4==2 else -.22
    if g in [4,6,10,15]:n-=12 if g==10 else 0
    if g in [10,13] and j>=112:n-=1
    put(lead,P+j,flare(n,o),(.78 if g not in [12,16] else .91)*R.uniform(.91,1.09),-.09,d+.42,.098)
    if g in [5,12,14,16] or d>9:put(top,P+j+.08,keys(n-12,1),.69,.33,d+4.2,.175)
    if g in [12,16] and q%3==0:put(top,P+j,bell(n+12),.19,-.48)
 for j,n,d in [(128*19+90,69,6),(128*19+96,68,9),(128*19+102,64,12),(128*19+112,66,33)]:
  put(lead,j,keys(n,0),1.17,0,d,.42);put(top,j,bell(n+12),.185,.23)
 for name,y in zip(['pad','el','bass','lead','top','fx'],[padbus,el,bass,lead,top,fx]):
  np.save('build/'+name,y)
if __name__=='__main__':instruments()
