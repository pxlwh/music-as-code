"""Bass rests are part of the riff. m = articulated FM, s = moving comb."""
from map_ep import *
from play import bend
# start, length, interval above root, instrument+articulation, optional pitch dive
CALL=[
 [(0,5.85,0,'m0'),(6,2.9,7,'s1'),(9,2.9,3,'m1'),(12,3.7,0,'s0')],
 [(0,2.7,0,'s2'),(3,5.8,0,'m1'),(10,3.8,0,'m0',-5),(14,1.6,12,'s1')],
 [(0,8.9,0,'s2'),(10,2.8,0,'m1'),(13,2.55,7,'m0')],
 [(0,3.6,0,'m0'),(5,1.7,7,'s0'),(7,1.7,0,'s0'),(9,6.8,0,'m2',7)]]
ROLL=[
 [(0,2.8,0,'s1'),(3,2.8,0,'m1'),(6,3.7,7,'s0'),(10,5.9,0,'m2')],
 [(0,6.9,0,'m0'),(7,1.8,12,'s1'),(10,2.7,0,'s1'),(13,2.9,0,'s0')],
 [(0,2.9,0,'m1'),(3,6.8,0,'s2',5),(10,2.8,7,'s0'),(13,2.9,0,'m0')],
 [(0,6.7,0,'s0'),(7,2.9,0,'s1'),(10,1.3,0,'m0'),(11.5,1.3,0,'m0'),(13,2.75,0,'m1',-4)]]
BITE=[
 [(0,9.85,0,'s2'),(10,3.75,0,'m1'),(14,1.75,7,'s0')],
 [(0,2.7,0,'m0'),(3,5.8,0,'m0',7),(10,5.8,0,'s1')],
 [(0,3.7,0,'m1'),(6,9.85,0,'s0',-3)],
 [(0,6.6,0,'m2'),(7,2.9,7,'s1'),(10,5.5,0,'m0')]]
TEAR=[
 [(0,1.7,0,'s0'),(2,1.7,0,'m0'),(4.5,5.3,0,'s2'),(10,5.6,0,'m1',-5)],
 [(0,2.8,0,'m0'),(3,3.7,7,'m0'),(7,2.7,0,'s1'),(10,2.7,0,'s1'),(13,2.8,0,'m0')],
 [(0,5.95,0,'m2',12),(6,1.8,0,'s0'),(8,1.8,0,'s0'),(10,5.8,0,'s2')],
 [(0,3.8,0,'s0'),(5,3.8,0,'m1'),(9,1.8,0,'s0'),(11,1.8,0,'m0'),(13,2.9,0,'s0',7)]]
def render():
    soft=part('low',1,1.8,.528); dirty=part('neuro',0,1,.5)
    for b,g,i,c,r,ns,kitname,kind,*_ in rows():
        lim=CUT.get(b,16)
        if kind=='-' or lim==0:continue
        if kind in ('o','s','p'):
            style={'o':'finger_bass','p':'upright_bass','s':'organ'}[kind]
            seq=[[(0,r,9.73),(10,r,5.55)],[(0,r,6.74),(7,r+7,2.5),(10,r,4.39)],
                 [(0,r,3),(3,r,6.88),(10,r+7,3.67),(14,r,1.6)],[(0,r,6),(7,r+12,2.61),(10,r,5.7)]][i%4]
            if kind=='p':seq=[(0,r,12),(13,r+7,2)] if not i%2 else [(3,r,6),(10,r,5)]
            ev=[(a,min(m,48) if style=='organ' else m,min(d,lim-a)) for a,m,d in seq if a<lim]
            # Drop the octave displacement on D to stay inside the organ's range.
            ev=[(a,r if m==48 and r==38 else m,d) for a,m,d in ev]
            soft.tune(style,at(b,ev),.89,1.,var=0,slide=.35)
            if kind in 'os':soft.tune('sub',at(b,[(0,r,min(lim,9.6)),(10,r,5.47)] if lim>=16 else [(0,r,lim-.1)]),.79,.62)
            continue
        if kind=='warn':
            seq=[(0,14.8,0,'s0')] if not i%2 else [(0,5.8,0,'m1'),(7,8.6,0,'s2')]
        else:
            book={'call':CALL,'roll':ROLL,'bite':BITE,'tear':TEAR}[kind]
            seq=book[i%4]
            if i==5:seq=TEAR[1] if kind!='tear' else CALL[3]
            if i==7 and g in [17,23,28]:seq=BITE[2]
        for a,d,delta,id,*scoop in seq:
            if a>=lim:continue
            m=r+delta
            if m>48:m-=12
            d=min(d,lim-a)
            inst='mandible' if id[0]=='m' else 'shear'
            var=int(id[1]);sec=dirty.when(b*4+a/4)
            x=note(inst,m,d*U,.93,var,(b+int(a))%5)
            if scoop:x=bend(x,scoop[0],min(124,51*d))
            if kind=='warn':
                filt=lp(x,320+118*i if g!=32 else 1650-175*i)
                x=.89*filt+.11*x
            else:
                # Fold the top separately and strobe the last replies.
                x=x+.24*bp(np.tanh(3.2*bp(x,230,5800)),370,7800)
                if d>=4 and i in (3,6) and g in [18,20,23,28,30]:
                    t=np.arange(len(x))/S
                    x*=1-.69*ease((sin(t/U-.17)+.42)/.76)[:,None]*ease(t[:,None]/.081)
            gain=.69 if kind=='warn' else (1.05 if delta==0 else .88)
            dirty.put(sec,x,gain)
            dirty.log.append((b*4+a/4,m,d/4,inst))
    save(soft);save(dirty)
if __name__=='__main__':render()
