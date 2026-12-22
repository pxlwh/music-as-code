# Each 32 bar scene uses four eight-bar phrases.
# Harmony, kit, bass, textures, melody, intensity, sixteenths in the final bar
times=[45,45,45,45,45,44,44,47]
rows=[
('ddggBBAA','-','-','cuh','Ap',.87,16),
('ddggBBAA','haze','hold','ku','Bg',.91,16),
('ggffBBaa','drift','flow','cku!','Cf',.95,16),
('eeBBggAa','rise','flow','ukbz+','Dg',.94,10),
('ddggBBAA','liquid','flow','kuh!','Afg',1.01,16),
('ddggBBAA','rush','flow','kcb','Bp',.98,16),
('ggffBBaa','rush','dive','uzp!','Cf',1,16),
('eeBBggAa','cut','flow','ckb+','Dg',.99,8),
('BBggeeaa','half','hold','puh!','Eg',.88,16),
('ggddAAff','-','-','cbh','Fp',.87,16),
('eeBBggAa','haze','hold','khu','Dk',.91,16),
('ggffBBaa','rise','flow','uzbk+','Cf',.97,8),
('ddggBBAA','rush','flow','ukb!','Apg',1.04,16),
('ggddAAff','liquid','flow','zpk','Ff',1.01,16),
('BBggeeaa','cut','dive','buc!','Eg',.98,12),
('ddggffqq','drift','hold','ukh','Hs',.88,16),
# Below the thermocline
('qqffXXff','distant','deep','rhu','Is',.86,16),
('ffggXXff','pulse','deep','rbtc','Jm',.91,16),
('BBggffXX','half','deep','rhu!','Ks',.96,16),
('ffXXggxx','haze','hold','rtb+','Lg',.92,8),
('ffggXXff','liquid','dive','rub!','Jm',1,16),
('ffXXggxx','cut','dive','rkc','Ls',1.02,16),
('BBggffXX','rush','dive','rht!','Kf',1,16),
('qqffXXff','cut','deep','tub+','Im',.98,6),
('XXffqqff','-','-','rht','Ms',.82,16),
('ggffeeXX','distant','deep','rub','Nm',.89,16),
('BBggffXX','half','dive','brh!','Kg',.98,16),
('ffggXXff','rush','deep','rut+','Jm',1,10),
('ffXXggxx','cut','dive','rbt!','Ls',1.02,16),
('ddggffqq','liquid','deep','rku','Hm',.98,16),
('qqffXXff','half','deep','rht','Ig',.89,16),
('ffXXqqff','-','-','r','Os',.76,16)]
def plans():return [(7680/s,rows[i*4:i*4+4]) for i,s in enumerate(times)]
# D major, shifting to F sharp Phrygian over an F sharp pedal
vo={
'd':(26,[50,57,61,64,66]),'g':(31,[55,59,62,66,69]),'B':(35,[54,57,61,62,66]),
'A':(33,[52,57,59,62,64]),'a':(33,[52,57,61,64,71]),'f':(30,[54,57,61,64,69]),
'e':(28,[52,55,59,62,66]),'q':(30,[49,54,59,61,64]),'X':(30,[49,55,59,62,67]),
'x':(25,[49,56,59,62,65])}
scale=dict(zip("abcdefgABCDEFGLMNQRi",[57,59,61,62,64,66,67,69,71,73,74,76,78,79,81,83,85,54,55,52,65]))
# Each dot is a sixteenth-note rest. Hyphens extend the last pitch.
lines={
'A':'''d--.e-A---f--e-- ----..a-c---d--- b---.d--f----.g- A---..f-e---.d-- c---d-f-A---B--- D-----C-B---.A-- e--.f-B---A--e-- ----..c-d-e-f-A-''',
'B':'''D-----E-A--.F-E- ----..C-A---f--- g---.b--D---E-F- G---F-D-B---A--- f--.A-C-D---C-B- A---..e-f---d--- e---A---B--.D-C- A-------....e-f-''',
'C':'''B---.A--g--.f-e- d-------.b--d--- e--.f-A-C------- ..A-F---E---C--- D---..C-B--.A-f- d-e-f-A-B---C-D- E-------..C-A--- e---.c--a-------''',
'D':'''e--.g-b-D---B-A- f---.e--d---b--- Q--.a-b-d--.f-A- B-------..A-f--- g---..d-B---A-g- f-------d---b--- e-f-A-B-D---B-A- e---c---........''',
'E':'''f------.d---b--- ..d-e---f---A--- g---f---d---b--- ----..g-A---B--- e---b---d-e-f-g- b-------....d-e- c---e---A---C--- B---A---e-------''',
'F':'''d---e---A---f-e- b-----..g---f--- e-.a-.c-d---.e-- f-------..d-f-A- C---B---A---e--- ..c-d---e---a--- Q---a---c---e--- f-----..e---c---''',
'H':'''d--.e-A---f--e-- ----....c---a--- b---d---g---f--- ....e---d------- c---..a-Q------- ........Q---a--- b------.Q------- ................''',
'I':'''Q-------....c--- ....b-------.... a---Q----------- ............R--- d---c-------g--- ....Q----------- ....a-------c--- Q-------........''',
'J':'''d--.c-g---f--c-- ----....a---Q--- b---.d--g------- f---d---..b----- ....R---c---d--- b-------....g--- f-------c---a--- Q-----..R---Q---''',
'K':'''b------.a---Q--- ..a-c---d------- g---f---d---b--- ....R---Q------- ....a---c---e--- f-------..c-a--- g---..f-d---c--- R-------........''',
'L':'''Q---a---c--.d-c- ....a-------Q--- R---b---d---g--- ....f-d-c------- b---..d-g---.b-- R-------..d-b--- c---i---g---i--- c-------........''',
'M':'''g--------...R--- ........d---c--- Q--------------- ........a------- b-------....e--- ....c-------.... Q-------....a--- ................''',
'N':'''d-----b-R------- ........g---f--- c---a---Q------- ....e-----..c--- b---g---e---d--- ----....b------- R---..Q--------- ................''',
'O':'''d--.c-g---f--c-- ----....a------- R-------....b--- ....Q----------- ....c-------.... b-------Q------- ................ ................'''}
def melody(k,i):
 s=lines[k].split()[i];out=[]
 assert len(s)==16,(k,i,s,len(s))
 for j,v in enumerate(s):
  if v in scale:out.append([j,scale[v],1])
  elif v=='-':
   if out:out[-1][2]+=1
  else:assert v=='.'
 if out and i<7:
  z=lines[k].split()[i+1];out[-1][2]+=len(z)-len(z.lstrip('-'))
 return out
if __name__=='__main__':
 for k in lines:
  for i in range(8):melody(k,i)
