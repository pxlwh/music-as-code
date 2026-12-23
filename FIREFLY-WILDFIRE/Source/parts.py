"""Harmony, bass phrasing, counterpoint and scene changes."""
from score import *
CH = {'E':(27,(51,55,58,65)), 'B':(34,(50,53,58,60)),
      'G':(31,(50,55,58,65)), 'F':(29,(48,53,57,60)),
      'C':(36,(51,55,58,60)), 'D':(26,(50,54,57,60))}
def rows():
    for g,(_,ch,dr,ba,tune,key,pad,glint) in enumerate(FORM):
        for i,c in enumerate(ch):
            b=8*g+i
            yield g,i,b,c,*CH[c],ba,key,pad,glint

def events(b,seq):
    return [(b*4+a/4,m,d/4) for a,m,d in seq]

def bass():
    p=player('bass',1,1.8,.518)
    for g,i,b,c,r,ns,k,*_ in rows():
        if k=='.' or not STOP.get(b,16):continue
        lim=STOP.get(b,16)
        n=r+12 if r<28 else r
        a=r+7
        if k=='p':
            inst='upright_bass'
            seq=[(0,n,12),(13,a,2)] if not i%2 else [(0,n,6),(7,a,3),(10,n,5)]
            if g==29:seq=[(0,n,12)] if not i%2 else []
        if k=='f':
            inst='finger_bass'
            seq=[[(0,n,5),(6,n+12,2),(10,n,4),(14,a,1.5)],
                 [(0,n,3),(3,a,3),(7,n,2),(10,n,4)],
                 [(0,n,8),(10,n,3),(13,a,2.5)],
                 [(0,n,4),(6,a,2),(10,n,2),(13,n+12,2)]][i%4]
        if k=='s':
            inst='organ'
            seq=[(0,r,5.8),(6,r+12,2),(10,r,5)] if not i%2 else [(0,r,2.8),(3,r,6),(10,a,2),(13,r,2.8)]
        if k=='r':
            inst='reese'
            seq=[(0,r,14.9)] if i%2==0 else [(0,r,6.8),(7,a,2.8),(10,r,5.7)]
            if g in (14,24) and i<4:seq=[(0,r,15.8)]
        if k=='u':
            inst='reese' if not i%2 else 'snarl'
            seq=[[(0,r,5.7),(6,r,2.7),(10,r+12,1.7),(12,r,3.4)],
                 [(0,r,2.8),(3,a,3),(7,r,2.7),(10,r,5)],
                 [(0,r,9.5),(10,r,5.7)],[(0,r,2.8),(3,r,5.7),(9,a,3),(13,r,2.7)]][i%4]
        if g in [7,20] and i in (0,1):continue
        ev=[(t,m,min(d,lim-t)) for t,m,d in seq if t<lim]
        p.tune(inst,events(b,ev),.87,{'p':.82,'s':1.14,'f':1.14,'u':1.01,'r':.92}[k],var=(g+i//2)%2,slide=.25)
        if k in 'fs' and (r<30 or k=='f'):
            p.tune('sub',events(b,[(t,r,min(d,lim-t)) for t,m,d in seq if t<lim and t in [0,10]]),.82,.51)
    save(p)

def harmony():
    p=player('keys',7,4,.54)
    for g,i,b,c,r,ns,ba,k,pad,glow in rows():
        if b>236:break
        base=b*4
        if k=='h':
            pattern1=[(0,r+24,5),(3,ns[2],3),(6,ns[3],4),(10,ns[1]+12,3),(14,ns[2],2)]
            pattern2=[(0,ns[1],4),(5,ns[2]+12,2),(8,ns[3],4),(11,ns[2],2),(14,ns[0],2)]
            if g in [0,13] and i in (0,4):p.chord('harp',base,(r+12,*ns),5,.68,1.17,107,wide=.65)
            p.tune('harp',events(b,pattern2 if i%2 else pattern1),.86,1.04,-.14,var=0,ring=.4,wide=.34)
        elif k=='e':
            for a,d in ([(0,6),(10,3)] if not i%2 else [(3,4),(9,2),(12,3)]):
                p.chord('tine',base+a/4,ns,d/4,.72 if a==0 else .62,1.02,23,a%2==1,pan=-.14,wide=.54,ring=.16)
        elif k=='x':
            for a in ([2,6,11] if i%2==0 else [0,7,10,14]):
                if a>=STOP.get(b,16):continue
                p.chord('stab',base+a/4,ns[1:],.44 if a!=0 else .71,.74,.82,7,pan=-.19,wide=.62,var=g%2)
        elif k=='p':
            p.chord('piano',base,(r+12,*ns),6 if b==236 else 3.4,.6 if i%2 else .75,1.15,60 if i%2==0 else 28,i%2==1,ring=.46)
            if i in (1,5) and b<235:p.tune('piano',events(b,[(9,ns[3]+12,3),(13,ns[2]+12,3)]),.65,.86,.15,ring=.47)
    save(p)

def canopy():
    p=player('canopy',-4,3)
    for g,i,b,c,r,ns,ba,k,kind,glow in rows():
        if i%2 or b>236 or g in (0,7,23) and i==0:continue
        inst={'w':'wide_pad','s':'strings','b':'brass'}[kind]
        p.chord(inst,b*4,ns,7.83 if b<236 else 8.8,.64,1 if kind!='b' else .92,21,wide=.77,var=g%2)
        if kind=='b':
            p.tune('strings',events(b,[(0,ns[0],9),(10,ns[1],6),(16,ns[2],9),(26,ns[3],6)]),.65,.54,.26)
        elif g in [0,6,13,20,23,29]:
            p.tune('halo',[(b*4+.78,ns[1]+12,6)],.43,.58,-.29)
    save(p)

def lights():
    p=player('lights',4,3,.53)
    for g,i,b,c,r,ns,ba,k,kind,v in rows():
        if b>236:break
        inst={'m':'marimba','c':'music_box','h':'vibes','d':'dulcimer','a':'blip'}[v]
        notes=[ns[1]+12,ns[2]+12,ns[3]+12,ns[0]+24,ns[1]+24]
        places={'m':[(2,1),(5,2),(7,0),(11,1),(14,3)],'c':[(3,3),(10,2)],'h':[(6,0),(11,2),(14,1)],
                'd':[(0,0),(3,0),(6,2),(9,1),(11,2),(14,3)],'a':[(0,0),(2,1),(4,2),(6,1),(8,3),(10,1),(12,2),(14,4)]}[v]
        if v in 'hm' and i%2==0:places=places[-2:]
        if i%4==3:places=[(a,k) for a,k in places if a<10]+[(11,2),(12,3),(14,4)]
        if v=='c' and i%2==0:places=[(0,1)] if i else []
        if b==236:places=[(0,0),(3,1),(6,2)]
        ev=[(a,notes[z]-(12 if v in 'md' else 0),1.65 if v in 'ad' else 2.7) for a,z in places if a<STOP.get(b,16) or b==236]
        p.tune(inst,events(b,ev),.76,1 if v!='a' else .74,.34 if i%2 else -.24,ring=.46 if v in 'hc' else .08,wide=.27)
    save(p)
if __name__=='__main__':
    from concurrent.futures import ProcessPoolExecutor
    with ProcessPoolExecutor(4) as pool:
        tasks=[pool.submit(f) for f in (harmony,bass,canopy,lights)]
        for job in tasks: job.result()
