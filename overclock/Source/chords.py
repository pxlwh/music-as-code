"""Pumping saw chords, piano and rolling bass responses."""
from score import *
def chordstack(at,d,ns,v,opening,spread,soft=False):
    t=time(d*U+(.74 if soft else .235));x=np.zeros((len(t),2),F)
    for k,n in enumerate(ns):
        pitch=.0027*sine(.56*t+rng.random())+.00183*sine(4.92*t+rng.random())+.011*exp(t,.014)
        f=hz(n)*(1+pitch)
        y=stack(f,[-24,-15,-8,-3,0,3,8,15,24] if spread else [-15,-5,0,5,15],.996)
        if k in [0,2,4]:
            y+=.48*stack(f,[-17,-3,3,17],.97,pulse=.37,rate=2)
        x+=y*(.65 if k==0 else .92)
        note('Pad' if soft else 'Rave chords',at,d,n,.69*v)
    if soft:
        x=filt(x,640+opening*1430+324*sine(t*.41),.74)
        a=env(t,.127,.21,.87,.147,d*U)
    else:
        x=filt(x,936+opening*(2870+4610*exp(t,.128)),.79)
        a=env(t,.0076,.117,.71,.041,d*U-.005)
    y=eq(bw(sat(x*.84),155 if soft else 191,10500),2800,-1.81)
    add('pad' if soft else 'saws',at,y*a[:,None],v*(.161 if soft else .215))
def piano(at,n,d,v,off=0):
    t=time(d*U+.99);f=hz(n)
    y=np.zeros((len(t),2),F)
    for k,a in enumerate([1,.59,.34,.195,.162,.106,.087,.077,.059,.05,.037,.03],1):
        freq=f*k*np.sqrt(1+.000114*k*k)
        ph=freq*t-.000091*freq*exp(t,.043)
        life=(1.62*(332/f)**.39)/(1+.121*(k-1)**1.45)
        det=(.00156*freq+.084*k)*t+.006*k
        y+=chan((.67*sine(ph)+.33*sine(ph+det))*a*exp(t,life),.22*sine(.215*k))
    y+=chan(.118*noise(t,860,6240)*exp(t,.014))
    y=bw(sat(y*.94),95,6730)
    a=env(t,.002,.12,.71,.195,d*U)
    add('keys',at,y*a[:,None],.176*v,.22*np.clip((n-60)/12,-1,1),off)
    note('Piano',at+off/U,d,n,.89*v)
def pulse(at,d,n,g,p):
    t=time(d*U+.16);f=hz(n)*(1+.009*exp(t,.008))
    ph=freqphase(f)
    x=.63*stack(f,[-12,-5,0,5,12],.87)+.43*stack(f,[-8,8],.92,.48)
    x+=chan(.60*sine(ph+.12*exp(t,.049)*sine(2*ph)))
    y=filt(sat(x*1.22),925+4050*exp(t,.061),1.03)
    a=env(t,.0027,.067,.25,.033,d*U)
    add('pulse',at,bw(y,231,6170)*a[:,None],.153*g,p)
    note('Pulse',at,d,n,g*.78)
def acid(at,d,n,v,move,shape):
    # Low brass and acid layers change the vowel on each answer.
    t=time(d*U+.149);z=ramp(t/(d*U))
    f=hz(n)*2**((move*exp(t,.040)+1.87*exp(t,.006)-shape*1.53*ramp((z-.64)/.36))/12)
    ph=freqphase(f)
    carrier=sine(ph+.13*sine(ph*2+.13*sine(3*ph)))
    x=stack(f,[-15,-4,0,4,15],.84)+.46*stack(f,[-9,9],.9,.37,rate=.5)
    x=sat(x*1.84+chan(carrier*.79))
    v1=351+(1760 if shape>0 else 1210)*(.5+.5*sine(.91*z-.22 if shape else .24+.65*z))
    v2=810+825*(.5+.5*sine(z+.07))
    a=env(t,.003,.074,.72,.025,d*U-.007)
    x=sat(1.79*filt(x,v1,3.81,1)+.72*filt(x,v2*1.52,4.2,1)+.29*x)
    x=bw(filt(x,1470+1560*exp(t,.163)),162,5210)
    add('acid',at,x*a[:,None],v*.276)
    note('Resonance',at,d,n,v*.93)
def rave():
    for b in range(128):
        u=b*16;j=b%8
        big=(16<=b<32 or 72<=b<88 or 104<=b<120)
        build=8<=b<16 or 64<=b<72 or 100<=b<104
        brk=b<8 or 48<=b<64 or 96<=b<100 or b>=120
        for st,d in spans(b):
            n,ns,_=voicing(b,st)
            if b==127:d=15
            elif b!=3:d=min(d,edge(b)-st)
            if d<=0:continue
            at=u+st
            if big:
                if b<24:
                    pts=[(0,5.32),(6,2.33),(9.8,1.75),(13,2.68)]
                elif 72<=b<80 or b>=112:
                    pts=[(0,5.76),(6,5.63),(12,3.71)]
                else:pts=[(0,3.62),(4,3.78),(8,4.68),(13,2.73)] if j%2==0 else [(0,5.67),(6,3.43),(10,5.48)]
                for i,dur in pts:
                    if i<d:chordstack(at+i,min(dur,d-i),ns,.96 if b<72 else 1.05,.87 if b<72 else 1,True)
                if b in range(24,32) or b>=80:chordstack(at,d,ns,.49,.52,False,True)
            elif brk or build:
                chordstack(at,d,ns,.81 if build else .87,.27+j*.07,False,True)
                if build or (56<=b<64 or 4<=b<8 or 120<=b<124):
                    stride=2 if build and j>=6 else 4
                    for i in range(0,d,stride):
                        skip=2 if not build else 0
                        if i+skip>=d:continue
                        a=.53+.048*j if build else .63
                        chordstack(at+i+skip,min(stride*.83,d-i-skip,1.77 if skip else 4),ns,a,.25+.086*j if build else .44,False)
                if brk and (b<=5 or 48<=b<64 or b>=124 or 96<=b<100):
                    for k,num in enumerate(ns):
                        piano(at,num,d-.42,.73 if k<3 else .58,k*.006)
                    if n+12<ns[0]:piano(at,n+12,d-.47,.69)
                    if b in [0,2,48,50,52,54,56,58,60,62,96,98,124,126]:
                        for step,k in [(3,1),(6,3),(10,2),(13,3)]:
                            if step<d:piano(at+step,ns[k]+(12 if k<=2 else 0),min(4,d-step),.76,rng.uniform(-.007,.008))
            elif 32<=b<48 or 88<=b<96:
                for i in ([0,6,12] if j%2==0 else [2,10]):
                    if i<d:chordstack(at+i,min(1.43,d-i),ns,.81,.62,False)
        if b in list(range(4,15))+list(range(24,31))+list(range(56,71))+list(range(80,87))+list(range(98,103))+list(range(108,119))+[120,121]:
            stride=1 if b in (13,14,69,70,102,114,118) else 2
            seq=[2,1,3,2,4,1,3,2] if j%2 else [1,3,2,4,2,3,1,2]
            for i in range(0,edge(b),stride):
                k=seq[(i//stride)%8]
                n=voicing(b,i)[1][k]
                n+=12 if (n<55 or n<=59 and i%8 in [0,4]) else 0
                pulse(u+i,min(stride-.09,1.56),n,(.71 if i%4==0 else .54)*(.86 if big else 1.06),.69*sine(b*.29+i*.161))
    for b in list(range(32,48))+list(range(88,96)):
        u=b*16;j=b%8;n,ns,_=voicing(b,0)
        g0,g1,g2=ns[2:5]
        if 40<=b<48:
            line=[(0,2.52,g0),(8/3,1.20,g0),(4,1.16,g1),(4+8/3,1.18,g0),(8,2.44,g2),
                   (8+8/3,1.22,g1),(12,2.41,g0),(12+8/3,1.16,g1)]
            if j%2:line=[(0,3.66,g0),(4+4/3,1.19,g0),(4+8/3,1.18,g1),(8,2.46,g2),(8+8/3,1.15,g1),(12,3.68,g0)]
        else:
            options=[[(0,2.4,g0),(3,1.61,g0),(6,3.2,g1),(10,1.73,g0),(13,2.51,g2)],
              [(1,1.4,g1),(3,2.1,g0),(6,1.47,g0),(8,3.77,g2),(14,1.54,g1)],
              [(0,3.25,g0),(5,1.66,g1),(7,2.48,g2),(11,1.82,g1),(14,1.47,g0)],
              [(0,1.66,g2),(2,1.69,g1),(5,3.49,g0),(10,2.09,g0),(13,2.62,g0)]]
            line=options[(j+int(b>=88))%4]
        if b in [35,47,91,95]:line=line[:2]
        for k,(i,d,n) in enumerate(line):
            if i<edge(b):acid(u+i,min(d,edge(b)-i),n,.93 if b<88 else 1.03,[0,7,-3,12][(j+k)%4],(k+j)%2)
    flush('keys','pad','saws','pulse','acid')
    midifile('chords')
if __name__=='__main__':seed(3);rave()
