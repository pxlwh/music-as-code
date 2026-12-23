"""Each line takes two bars. Offsets and lengths in sixteenths."""
from score import *
# A four-note call (G, Bb, F, G) and a falling answer. Start the answer late.
WING=[
 [(0,79,3),(3,82,2),(6,77,4),(10,79,9),(22,75,3),(26,72,5)],
 [(2,74,5),(7,77,3),(10,74,4),(16,72,3),(19,70,8)],
 [(0,79,3),(3,82,2),(6,77,4),(10,79,7),(18,82,3),(21,84,5),(26,82,4)],
 [(0,81,6),(6,77,5),(14,72,7),(23,69,3),(26,72,4)]]
LEAP=[
 [(0,72,5),(6,75,3),(9,79,4),(16,82,5),(21,79,4),(26,75,3)],
 [(0,74,9),(10,70,3),(14,67,7),(23,70,4),(27,72,4)],
 [(0,75,3),(3,77,3),(6,79,5),(13,82,7),(22,79,4),(26,77,4)],
 [(0,78,6),(6,81,3),(10,78,4),(14,74,9),(26,72,3),(29,69,2)]]
BROOK=[
 [(0,67,6),(7,70,2),(10,74,10),(22,77,4),(26,74,4)],
 [(0,72,5),(6,70,6),(16,65,3),(19,70,3),(22,74,5)],
 [(0,75,6),(6,72,3),(9,70,8),(19,67,4),(24,70,7)],
 [(2,69,4),(6,72,4),(13,77,6),(22,72,8)]]
FLAME=[
 [(0,79,3),(3,74,2),(6,77,3),(9,70,4),(14,67,7),(22,70,2),(24,72,2),(27,74,4)],
 [(0,75,8),(10,70,3),(14,67,5),(19,70,3),(22,75,3),(25,77,3),(28,79,4)],
 [(0,82,6),(7,79,2),(10,75,5),(16,72,2),(19,75,2),(22,79,7)],
 [(0,78,5),(6,74,4),(10,72,3),(14,69,7),(22,72,2),(25,74,2),(28,78,4)]]
SKY=[
 [(0,79,3),(3,82,2),(6,77,4),(10,79,6),(19,82,3),(22,84,4),(26,87,5)],
 [(0,84,6),(6,81,4),(10,77,7),(19,81,3),(22,84,7)],
 [(0,86,10),(10,82,4),(14,79,8),(22,77,4),(26,74,5)],
 [(0,70,3),(3,74,3),(6,77,4),(10,79,10),(24,74,3),(27,77,3)]]
def melody():
    p=player('tune',4,3.4,.535)
    for g,(_,ch,_,_,which,*_) in enumerate(FORM):
        for j in range(4):
            bar=g*8+2*j
            phrase={'EEBBGGFF':WING,'CCGGEEDD':LEAP,'GGBBEEFF':BROOK,'GGEECCDD':FLAME,
                    'EEFFGGGG':SKY,'EEFFGGDD':SKY,'GGGGEEDD':BROOK,'EEBBGGGG':WING}[ch]
            line=phrase[j]
            inst,vol,gain,octave='lead_far',.85,1,0
            if which=='sparks':
                inst='vibes'; gain=.91
                if g==0 and j in (1,3):line=line[-2:]
                if g==13:line=line[:4]
            if which=='whistle':
                if g==1 and j<2:line=line[:4]
                if g==11 and j==2:line=SKY[2]
                if g==2 and j==1:inst='clean'
            if which=='cross':inst='clean' if j%2 else 'lead_far'
            if which in ('still','still2','out'):
                inst='felt' if j%2 else 'vibes'; vol=.74
                line=[(a,m,min(d+4,10)) for a,m,d in line[::2]]
                if which=='still2' and j==3:line[-1]=(28,78,3.55)
                if which=='out' and j==2:line=[(0,79,3),(3,82,2),(6,77,4),(10,79,12),(24,74,5)]
                if which=='out' and j==3:line=[(0,67,14)]
            if which=='skip':
                inst='lead_far' if j%2==0 else 'clean'
            if which in ('call','call2'):
                inst='lead_far' if which=='call' else 'lead_sun'
                if j==1:line=[(0,77,4),(4,74,4),(8,70,8),(18,72,4),(22,74,9)]
            if which=='match':
                line=[[(0,67,12),(18,70,4),(24,74,6)],[(0,77,7),(10,74,6),(18,70,12)],
                      [(0,67,5),(6,70,5),(12,75,14)],[(0,74,8),(10,72,4),(16,69,4),(22,66,9)]][j]
                inst='lead_far'; vol=.69
            if which in ('ember','rush','cut'):
                inst='pulse_lead' if which!='rush' or j%2 else 'lead_sun'
                octave=-12 if which=='ember' or (which=='rush' and g==21 and j%2) else 0
                if which=='ember':line=line[:4] if j%2==0 else line[2:]
                if which=='cut':line=[(a,m,min(d,1.58)) for a,m,d in line if a<14 or j%2]
            if which=='lift':
                if j==3:line=LEAP[-1]
                if j<2:inst='harp'
            if which=='crown':
                inst='lead_sun' if g!=22 or j%2 else 'lead_far'
                if g==25 and j==3:line=[(0,79,3),(3,82,3),(6,86,6),(13,82,6),(19,79,10)]
            ev=[(bar*4+a/4,m+octave,d/4) for a,m,d in line]
            p.tune(inst,ev,vol,gain,-.035,var=0,slide=.44 if inst=='lead_far' else .23,ring=.24 if inst in ('felt','vibes','clean') else 0)
    # Dotted eighth taps alternate across the stereo field.
    dry=p.a.copy()
    for i in range(0,360,12):
        start=i*S
        z=dry[start:start+12*S]
        for j,(k,g) in enumerate([(3,.255),(6,.164),(9,.092)]):
            n=start+round(k*T*S/4)
            p.a[n:n+len(z)]+=z[:,::-1]*np.array([g*.28,g] if j%2==0 else [g,g*.28])
    save(p)

def air():
    p=player('air')
    R=p.R
    # A field of paired chirps, narrowing and drying out into ember crackle.
    for b in [0,4,12,48,52,96,104,108,116,120,152,184,188,192,228,232,236]:
        for _ in range(42):
            sec=1.5*b+R.uniform(0,5.82)
            t=tm(R.uniform(.022,.08))
            f=R.uniform(3240,7380)
            x=sin(f*t+4*sin(23*t))*np.hanning(len(t))**2
            g=R.uniform(.002,.018)
            pan=R.uniform(-.9,.9)
            if 176<sec<337:
                x=bp(R.normal(size=len(t)),1100,9800)*np.exp(-t*142)*ease(t/.0015)
                g*=3
            p.put(sec,x,g,pan)
            if sec<180:p.put(sec+.09,x,g*.68,pan)
    for b in [8,16,32,48,64,80,96,112,120,136,152,168,184,200,216,224,232]:
        d=5.92 if b in [64,120,168,200] else 2.91
        t=tm(d);r=(t/d)[:,None];x=R.normal(size=(len(t),2))
        y=bp(x,225,1550)*(1-r)*2.2+bp(x,1880,11600)*r**2
        p.put(b*1.5-d,y*r**2*ease((1-r)/.045),.26)
        src=note('harp',79,1.45,.71,0,0)[::-1].copy()
        src[:4500]*=np.linspace(0,1,4500)[:,None]
        p.put(b*1.5-len(src)/S,src,.42,.22)
        if b in [16,64,120,168,200,216]:
            t=tm(2.9);z=sin(np.cumsum(42+66*np.exp(-t/.045))/S)*np.exp(-t/.51)*ease(t/.006)
            p.put(b*1.5,z,.64)
    save(p)
if __name__=='__main__':
    air()
    melody()
