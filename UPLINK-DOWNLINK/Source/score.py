# UPLINK / DOWNLINK
durations=[44,44,44,44,44,46,46,48]
def plans():return [(7680/t,rows[4*k:4*k+4]) for k,t in enumerate(durations)]
# Each entry lists harmony, beat, bass, accompaniment, melody, end of last bar, level.
rows=[
('ffccggaa','air','-','wv','Ap',16,.90),
('ffccggaa','ghost','s','wrj','Be',16,.85),
('ddaaFFgg','two','l','ar!','Cp',16,.94),
('ffggeexx','build','o','wja+','Dv',10,.94),
('ffccggaa','floor','o','uaw!','Al',16,1),
('ffccggaa','roll','o','ujh','Bl',14,.96),
('aacFddgg','roll','r','wka!','El',16,1),
('ddffGGxx','flight','r','uaj+','Fv',8,.97),
('aaffccgg','half','s','wkr!','Gm',16,.86),
('ddffaaee','air','-','wvh','He',16,.85),
('ffcceegg','ghost','s','krj','Ap',16,.88),
('ddaaffgx','build','o','wua+','Cl',9,.99),
('ffccggaa','flight','r','uaw!','Alp',16,1),
('ffccggaa','floor','o','ujh','Bl',16,1),
('aacFddgg','flight','r','wuj!','El',12,1),
('ddffggaa','roll','l','wrv','Iv',16,.91),
# A reply, heard first on electric piano
('aaffddgg','two','s','wr','Je',16,.88),
('aaffddgg','liquid','l','wrh!','Km',16,.96),
('fccGddaa','liquid','l','vra','Le',14,.97),
('ddffaaxx','scatter','r','wkj+','Hv',10,.93),
('ffggaaee','liquid','l','wra!','Mv',16,.96),
('ddffggee','scatter','l','vkh','Np',16,.92),
('aaffddgg','flight','r','wj!','Jm',14,.98),
('ffccggaa','scatter','r','urh+','Bp',6,.94),
('ddffaaxx','air','-','wkv','He',16,.84),
('aaggffdd','half','s','rw','Ov',16,.87),
('ffccggaa','liquid','l','wra!','Am',16,.98),
('aaffddgg','flight','r','wuh+','Jv',10,.99),
('ffccggaa','flight','r','awuk!','Al',16,.98),
('aaffddgg','liquid','l','wkr','Jp',16,.97),
('ddffGGaa','two','s','wv','Qm',16,.86),
('ffccggaa','out','-','kr','Re',16,.81)]
ch={
'f':(29,[53,57,60,64,67]), 'a':(33,[52,57,60,64,71]),'c':(36,[52,55,59,62,67]),
'g':(31,[50,55,59,62,69]),'d':(26,[53,57,60,62,64]),'e':(28,[52,55,59,62,67]),
'x':(28,[52,56,59,62,64]),'F':(33,[53,57,60,65,69]),'G':(35,[50,55,59,62,67])}
notes=dict(zip('cdefgabCDEFGABXYZW#',[60,62,64,65,67,69,71,72,74,76,77,79,81,83,84,86,88,55,68]))
# pitch letters run from middle C to the high E. A dash ties the preceding step.
tunes={
'A':'''e--g--a-b--g--C- ----..g-a--.e--- g---.e--d--.c--- ..e-g---b---.C-- D--b--g-a--g--d- ----..b-g--.d--- e--g--a-b--g--C- ------b-a---....''',
'B':'''E-----C-.a--g--- ..a-C--.E---G--- D--E--D-b---g--- e---....d-e-g--- b-----D-.G--E--- D--b--a-g---..b- C---..E-b--.a--- ----..e-g-a-C---''',
'C':'''d--f--a-C--a--e- ----..d-f---a--- e--a--C-E--C--a- g-------..e-a--- f---a---C---E--- G--E--C-a---g--- D--b--g-d--g--b- D---.E--b---....''',
'D':'''a--C--E-a---.g-- a-C-E-G-A---E-C- b--D--G-b---.a-- b-D-G-A-B---G-D- g--b--E-g---.e-- g-b-D-E-G-E-D-b- #--b--D-E--D--b- #---b---E-......''',
'E':'''A------.G---E--- C--E--C-b---a--- G-----E-D--.C--- a---C---E---G--- F--E--D-C---a--- d---f---a---C--- b-----D-G---D--- b--a--g-d---....''',
'F':'''D--a--D-F---E-D- a--C--D-f---a--- C--a--C-E---G-E- C--a--g-f---e--- g-b-D-G-b-D-G-B- A---G---D---b--- #--b--D-E--D--b- #---e---........''',
'G':'''e---..a-b---C--- ....b---g---e--- a------.C---E--- G---E---..C--a-- g---..e-d---c--- ....d-e-g---b--- a---..g-d---W--- ....W---d-------''',
'H':'''a---..f-.d--e--- ----..a-C---D--- C---..a-g---f--- e---....g---a--- C--b--a-e---.c-- ....e-g-a---C--- b-----g-d---e--- ----..e-b---....''',
'I':'''D---..C-a---f--- d---a---C---a--- g--a--C-E---C--- a-------.e--g--- b---D---G---D--- b---..g-a---b--- C-----b-a---e--- ----............''',
'J':'''C--g--b-a--g--e- ----..g-b---a--- C---.e--g--.a--- ....e---c---d--- f--a--C-e--d--a- ----..d-f---e--- d---.W--b--.a--- g---..e-d---....''',
'K':'''E---C---b---a--- g---..e-a---b--- C-----a-e---f--- ..g-a---C---E--- D---a---f---d--- e---..f-a---C--- b-----g-e---d--- W---..b-g---....''',
'L':'''a--.e-g-C---a--- e--g--b-D---E--- g---..e-d---c--- ..d-g---a---b--- C-----a-f---e--- d---.e--f---a--- e---a---C---b--- a-------........''',
'M':'''a--g--e-C----.a- f---.g--a--.e--- d---..g-b---D--- G--E--D-b---g--- e--g--a-b--g--C- ----..a-g--.e--- b-----g-e---d--- W---..e-g--.b---''',
'N':'''f--a--C-e--d--a- ----..f-e---d--- c---.e--g--.a--- ....g---e---c--- d---.g--b--.D--- ..C-b---g---e--- d--.W---e--.g--- b-------....g---''',
'O':'''C-----b-a---e--- ....e---g---a--- b--g--d-W---d--- ....g---a---b--- a--e--C-g--a--e- ----..a-g---e--- d---f---a---C--- D-------....a---''',
'Q':'''f---..a-C---D--- e---....d------- a---..e-c---a--- C---.a--g---e--- d---W---b---g--- e---....d------- c---e---a------- ....b---a-------''',
'R':'''e--g--a-b--g--C- ----....a---g--- e-------....d--- c-------........ d---..g-b---a--- g-------..d----- e---a----------- ................'''}
def phrase(k,i):
 s=tunes[k].split()[i];out=[]
 assert len(s)==16,(k,i,s,len(s))
 for j,n in enumerate(s):
  if n in notes:out.append([j,notes[n],1])
  elif n=='-':
   if out:out[-1][2]+=1
  else:assert n=='.'
 if out and i<7:
  z=tunes[k].split()[i+1];out[-1][2]+=len(z)-len(z.lstrip('-'))
 return out
if __name__=='__main__':
 for name in tunes:
  for i in range(8):phrase(name,i)
 for line in rows:
  assert len(line[0])==8
  for c in line[0]:assert c in ch
