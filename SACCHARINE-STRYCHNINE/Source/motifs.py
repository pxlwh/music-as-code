# Scale keyboard, flats at E A B. H is B natural, i is D flat, z is G flat.
keys=dict(zip('cdefgabCDEFGABXYZoHhIiTz',[60,62,63,65,67,68,70,72,74,75,77,79,80,82,84,86,87,58,83,71,73,61,78,66]))
ch={
 'a':(32,[51,56,60,63,67]),'b':(34,[53,58,62,65,68]),'g':(31,[50,55,58,62,65]),
 'c':(36,[51,55,58,60,63]),'e':(27,[51,55,58,63,65]),'f':(29,[53,56,60,63,68]),
 'h':(31,[50,55,59,62,65]),'s':(34,[53,58,60,63,65]),'d':(26,[50,53,58,62,65]),
 'm':(32,[51,56,59,63,68]),'k':(36,[48,55,60,63,67]),'i':(25,[49,56,61,65,68]),
 'x':(30,[54,57,60,66,69]),'t':(36,[48,54,60,63,66]),'u':(31,[50,55,60,62,67])}
changes={
 'A':'abgcfbee','B':'abgcfghc','C':'edcabbee','D':'ceabgcfs','E':'aagcffsb','F':'abgcfaub',
 'G':'faegfabg','H':'gccafbbe','I':'eefgaabe','J':'abcgabsh','K':'abgcfahk','L':'kkiktaik',
 'M':'kkxkitih','N':'ckabfgih','O':'ttkkixih','P':'kkixkkih','Q':'kiftakih','R':'kktxiihh',
 'S':'ikiktxkh','T':'kakikxih','U':'xkikitkh','V':'ktkixtkh','W':'cbaafiih'}
# Sixteenths. A dash holds a note. The central figure skips a third, then walks back to C.
tunes={
'A':'''E-.G-.F-E-.C---. D-.F-.E-D-.b-.b. g--.b-.D--.G-.F- E---..C-.b-.g--- a-.C-.E-F---.E-. D---b-.f-.b-D--- E--.G-.b-.g-b--- e-----..g.b.C.D.''',
'B':'''C-.E-.G-A---.G-. F-.D-.b-D---b.D. G---..F-D-b--.g. b.C.E--.G---.E-. C---.a-.C-.E-.F. D--.b-D-G-F-D--- h-.D-.F-D-.h-.g. C------.g.b.C.D.''',
'C':'''G---.F-.E---.b-. D--.F-.B--.A-.F- G-F-E-C-E---.G-. A-----..G-.E-.C. D-.F-.B-.A-.G-.F D---.b-.f-b-D--- E---G---B---.G-. E-------....b.D.''',
'D':'''g.C.E--.C-.g-.b. b-.g-.e-g---.b-. a-.C-.E-C--.a-.g f---.b-.D---.F-. G--.F-.D--.b-.g. E---.C-.g---.b-. a-C-E-F-.C-.a-.f b---..D-F--.D---''',
'E':'''E--.G-.A--.G-.E. C---.E-.G-A-G-E- D---.b-.D-.F-.G. E-----..C---.g-. a-.C-.F-A---.G-. F-.E-.C-a---.C-. b-.C-.E-F---.G-. F---D---b---D---''',
'F':'''a.C.E.G.A---.E-. b.D.F.A.B---.F-. g.b.D.F.G---.D-. g.C.E.G.X---.G-. F-.C-.a-F-.E-.C. E-.C-.a-g---.C-. D-.C-.g-b---.g-. f.b.D.F.B---....''',
'G':'''C-.a-.f-a.C.E.F. E-.C-.a-C---.a-. b-.g-.e-g.b.E.G. F-.D-.b-D---.g-. a.f.a.C.E---.F-. E.C.a.C.E---.G-. F-.b-.D-F-.D-.b. g------.b-D-F-G-''',
'H':'''D-.g-.b-D-.F-.D. E-.C-.g-C---..g. C.E.G.X.G-E-C-g- a---..C-E-.G-.E. F-.E-.C-a---..C. D-.F-.b-f---..f. b-D-F-B-F-D-b-f- e-------....g.b.''',
'I':'''b---.g-.e------- ..g-b---E---D--- C-----a-.f--..a. b-------..D-.b-. C---.E-.G---.A-. G---.E-.C---.a-. b-----D-.F--..D. E-------........''',
'J':'''C---E---G---A--- F---D---b---D--- E---G---X---G--- F---D---b---g--- a-C-E-G-A-G-E-C- b-D-F-A-B-A-F-D- C-E-F-G-b-D-E-F- D-D-h-h-g-g-....''',
'K':'''E-.G-.F-E-.C---. D-.F-.E-D-.b-.b. g--.b-.D--.G-.F- E---..C-.b-.g--- a-.C-.E-F---.E-. E-.C-.a-g---.a-. h---D---F---D--- C-------........''',
'L':'''E-.G-.F-E-.C---. g..C..g.C..g.C.. I----.C-.a--.f-. C--.C-.g-.C----- T-.G-.T-E-.C---. a..C..a.E..C.a.. I--.I-.a-.f-I--- C------.....C.C.''',
'M':'''C..C..g.C--.E-C- g---..C-.g-.C--- T--.T-.E--.C-.z. g.C..g.C..E.C... I---..a-f---..I- T-.E-.C-T-.E-.C- I-I-a-a-f-f-i-i- h-------....g.h.''',
'N':'''G---.E-.C---.g-. C--.C-.g-.C-.E-. A---.G-.E---.C-. F---.D-.b---.D-. C-.a-.f-a-.C-.F. D-.b-.g-D---.g-. I-.a-.f-i-.f-.a. h---D---g-------''',
'O':'''C-.T-.C-T--.C-T- E-.T-.C-E--.T-C- C..g..C.g..C.g.. C---..g-C---.... I..i..I.a..f.i.. z..C..T.C..z.C.. I----.a-.f--.i-. h-h-g-g-h-h-D-D-''',
'P':'''E-.G-.F-E-.C---. C..C.E.C..g.C... I-.a-.I-f-.a-.I. T---.E-.C---..z. C--.g-.C--.E-.g. C.g.C.g.E.C.g.C. I---.C-.a-.f-.i. h-------..g.h...''',
'Q':'''C--.E-.g--.C-.g. I--.f-.a--.I-.a. F-.C-.a-f---..C. T-.E-.C-z---..C. a--.C-.E--.C-.a. g--.C-.E--.C-.g. I-a-f-i-I-a-f-i- h---g---D---h---''',
'R':'''C..g..C.g..C.g.. E..C..g.C..g.C.. T..E..T.C..z.C.. z--.C-.T--.E-.C. i--.f-.a--.I-.a. I-I-I-I-a-a-f-f- h-h-D-D-h-h-g-g- h.h.h.h.........''',
'S':'''I---..a-I---..a- C--.C-.g-.C---.. I-a-I-a-f-a-I-f- C.g.C.g.E.C.g.C. T----.C-.z--.C-. z-C-T-C-z-C-T-C- C..C..g.C..C.g.. h--.D-.h--.D-.h.''',
'T':'''E-.G-.F-E-.C---. a.C..E.C..a.E... C..g..C.g..g.C.. I---a---f---i--- C-C-g-C-E-C-g-C- T-T-z-C-E-C-z-C- I--.a-.I--.f-.a. h--.g-.h--.D-.h.''',
'U':'''z..T..C.T..z.C.. C-.g-.E-C---..g. I..a..I.f..a.I.. C..g..C.E..g.C.. I--.f-.I--.f-.I. T-.E-.C-z---.C-. C-g-C-g-E-C-g-C- h-g-h-g-D-h-g-h-''',
'V':'''C..C..C.g..E.C.. T-.C-.T-E-.C-.z. C-C-C-g-C-E-C-g- I-.I-.a-f-.i-.f. z--.C-.T--.C-.z. T-.C-.z-E-.C-.z. C..g..C.g..E.C.. h-------..g-h-D-''',
'W':'''E---G---C---E--- D---F---b---D--- C---E---a---C--- a---C---f---a--- f-a-C-E-F-E-C-a- i-f-a-I-a-f-i-f- I-I-a-a-f-f-i-i- g.h.D.h.g.h.....'''}
def melody(name,i):
 s=tunes[name].split()[i]
 out=[]
 for j,c in enumerate(s):
  if c in keys:out.append([j,keys[c],1])
  elif c=='-':out[-1][2]+=1
  else:assert c=='.'
 return out
if __name__=='__main__':
 for n,z in tunes.items():
  for i,s in enumerate(z.split()):
   if len(s)!=16:print(n,i,len(s),s)
   melody(n,i)
