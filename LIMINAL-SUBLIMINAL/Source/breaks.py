from map_ep import *

def render():
    p=part('kit',0,1,.51); R=p.R; keys=[]
    # Airy cymbal break, dry break, room-only copies. Leave spaces for bass answers.
    recipes={'f':(3,.17,.85,2,.4),'l':(0,.29,.84,2,.46),'j':(0,.45,.81,1,.56),
             'k':(1,.63,.7,1,.61),'h':(5,.37,.67,2,.35),'r':(4,.69,.62,1,.57),
             'n':(1,.28,.9,2,.23),'y':(0,.6,.68,1,.35),'z':(1,.88,.5,1,.43)}
    for b,g,i,c,r,ns,mode,*_ in rows():
        if mode=='-' or CUT.get(b,16)==0:continue
        dark=b>=132
        p.swing=.505 if dark else .543
        stop=CUT.get(b,16); t0=b*4*T
        def hit(a,s,v,pan=0,delay=0):
            if a>=stop:return
            t=max(0,p.when(b*4+a/4)+delay)
            p.put(t,kit.hit(s,int(R.integers(4))),v*R.uniform(.94,1.06),pan)
            if s.startswith('kick'):keys.append((t,min(1,v)))
        if i==0 and mode in 'ljknzyh':
            hit(0,'crash',.35 if dark else .26,(-1)**g*.26)
        k,w,h,step,v=recipes[mode]
        if mode in 'fr':v*=.3+.10*i
        if mode=='f' and i<3:continue
        cuts=pattern.breaks(k,seed=494+g,form='abac',bars=2,wild=w,hold=h,step=step)
        for a,d,x in cuts(i):
            if a>=stop:continue
            if stop<16:d=min(d,stop-a)
            z=kit.chop(k,x['index'],U*d,x['pitch']+(3 if mode=='z' and i==5 else 0),x['rev'])
            p.put(t0+a*U,z,x['v']*v,x.get('pan',0))
        if mode=='f':
            for a in [6,10,14]:hit(a,'hat',.115,-.33)
            hit(12,'rim',.25,.21)
            continue
        if mode=='h' or mode=='r' and i<4:
            for a in ([0,7,11] if i%2 else [0,10]):hit(a,'kick2',.79 if a==0 else .58)
            hit(8,'snare' if dark else 'rim',.65,-.09)
            hit(8,'clap',.24,.22,.008)
            for a in [2,6,10,14]:hit(a,'open' if a==6 else 'hat',.168,-.32)
            continue
        ks=[[0,10],[0,7,10],[0,10],[0,3,10]][i%4]
        if mode in 'yz':ks=[[0,10],[0,6,10],[0,3,10,14],[0,7,10]][i%4]
        if mode=='n' and i in (3,7):ks=[0,9,14]
        for a in ks:hit(a,'kick',(.86 if not dark else 1.22)*(1 if a==0 else .92 if a in (9,10) else .68))
        for a in ([4,11,14] if mode in 'kz' and i in (1,5) else [4,12]):
            hit(a,'snare' if dark else 'snare2',(.985 if dark else .68)*(.63 if a==14 else 1),-.04,.0008)
            hit(a,'clap',.245 if dark else .128,.23,.007)
            if dark:hit(a,'snare2',.276,.03,.0017)
        for a in range(0,stop,2):
            if a%4==2:hit(a,'open' if (a+i*4)%8==6 else 'hat',.233 if dark else .18,-.28)
            else:hit(a,'ride' if mode in 'jky' else 'hat',.15 if dark else .104,.24)
            if mode in 'jkyz' or a%4==2:hit(a+1,'shaker' if not dark or i%2 else 'hat',.112 if dark else .095,.47)
        if i%4 in (1,2):
            for a in [3,7,9,15]: 
                if a not in ks:hit(a,'ghost',.166,-.17,.003)
        if mode=='r':
            for a in np.arange(0,stop,[2,1,1,.5][i-4]):hit(a,'ghost',.111+.052*(i-4),-.17)
        if i in (3,7) and mode in 'jknyz':
            m=6 if i==7 else 3
            for j in range(m):
                d=2/m
                x=kit.chop(1,4,d*U,-3+8*j/m,j==1 and mode=='z')
                p.put(t0+(stop-2+j*d)*U,x,.38+.21*j/m,.38-.76*j/m)
    save(p,keys)
if __name__=='__main__':render()
