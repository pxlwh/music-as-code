"""Snare and clap stacks, a bouncing top groove, rolls and tom flourishes."""
from score import *
from bass import style
def snare(k):
    t=time(.306)
    ph=freqphase((194+4.71*k)+149*exp(t,.011)+390*exp(t,.0021))
    y=(sine(ph)+.32*sine(1.76*ph+.03))*exp(t,.059)
    ring=.24*sine(ph*2.317)*exp(t,.083)
    skin=.68*noise(t,783,6811)*exp(t,.021)+.38*noise(t,1840,10680)*exp(t,.074)
    return fade(bw(sat(1.84*y+skin+ring),120,14300),.00031,.014)
def clap(k):
    t=time(.398)
    src=noise(t,865,6420)
    pair=[]
    for side in range(2):
        amp=0
        for i in range(4):
            x=t-i*.009-rng.uniform(.00013,.0016)
            amp+=ramp(x/.00049)*exp(np.maximum(x,0),.0041 if i<3 else .053)
        band=src*.58+noise(t,1153,11820)*.81
        y=filt(band,1250+380*exp(t,.056),1.42,1)+.41*band
        pair.append(sat(1.58*amp*y+noise(t,2960,10400)*.071*exp(t,.101)))
    return fade(np.stack(pair,axis=1),.0005,.021)
def top(k):
    t=time([.178,.325,.167,1.01][k])
    c=0
    for f in [413,609,771,905,1143,1328]:
        c+=np.sign(sine(f*t*rng.uniform(.96,1.04)+rng.random()))
    y=bw(c,6400,15700,4)*.31
    y+=noise(t,5750,15600)*.77+.36*noise(t,4780,9250)
    if k==2:y=noise(t,7260,16400)
    if k==3:y+=.46*noise(t,3310,12740)+.29*sine(5431*t+.03*sine(361*t))
    a=exp(t,[.024,.092,.029,.22][k])
    if k==1:a*=ramp((.176-t)/.032)
    if k==3:a+=.32*exp(t,.052)
    return fade(sat(y*1.22)*a,.006 if k==2 else .0006,.013)
def tom(n):
    t=time(.36)
    p=freqphase(hz(n)*(1+.57*exp(t,.029)+.11*exp(t,.063)))
    y=(sine(p)+.31*sine(1.44*p)+.24*sine(2.19*p))*exp(t,.093)
    return fade(sat(y*1.67+.23*noise(t,2490,8200)*exp(t,.011)),.00038,.026)
def main():
    seed(2)
    sna=[snare(i) for i in range(7)]
    clp=[clap(i) for i in range(6)]
    hats=[[top(k) for i in range(7)] for k in range(4)]
    def hat(at,kind,g,p):
        off=rng.uniform(-.002,.002)+(.006 if kind==2 else .001)
        y=hats[kind][rng.integers(7)]
        add('tops',at,y,g*[.168,.221,.125,.154][kind],p,off)
        note('Kit',at+off/U,.47,[42,46,82,51][kind],.86*g)
    def snap(at,g,layer):
        off=rng.uniform(-.001,.0025)
        if layer:
            add('kit',at,clp[rng.integers(6)],.387*g,.012,-.019)
            note('Kit',at-.215,.7,39,.91*g)
        add('kit',at,sna[rng.integers(7)],.533*g,0,off)
        note('Kit',at,.69,38,g)
    for b in range(128):
        u=b*16;j=b%8;part=style(b)
        if b in (0,1,48,49,50,51,96,97,127):continue
        if part=='rest':
            if b in [2,3,98]:snap(u+8,.53,True)
            if b in [52,53,54,55,99]:
                snap(u+8,.78,True)
                for i in [1,3,6,10,13,15]:hat(u+i,2,.63 if i%2 else .39,.34*sine(i*.2))
            continue
        big=part not in ['warm','rest']
        roll=b in [14,15,69,70,71,101,102,103]
        n=edge(b)
        for i in range(0,n,4):
            if i%8==4 and not roll:
                snap(u+i,.95 if big else .77,True)
            if roll and j==7:continue
            swing=part=='triplet'
            if i+2<=n:
                hat(u+i+(8/3 if swing else 2),1 if (big or b>=6) else 0,(.97 if big else .77)*rng.uniform(.94,1.03),.137)
            if swing:
                hat(u+i+4/3,0,.77,-.36)
            elif big and not roll:
                hat(u+i,0,.53,-.13)
                if (b>=24 and not 72<=b<76) or j>3:
                    hat(u+i+1,2,.66,-.48)
                    hat(u+i+3,2,.82,.39)
            if b in range(24,31) or b in range(80,87) or b in range(112,119):
                hat(u+i,3,.47,-.29)
        if big and j in [2,5]:snap(u+10.94,.30,False)
        if b in [19,27,35,75,83,91,107,115]:
            snap(u+13,.43,False);snap(u+15,.62,False)
        if b in [7,23,39,43,55,63,79,99,111,119,123]:
            seq=[(0,55,50),(1.5,52,48),(2,50,47),(3,47,45)] if b%2 else [(0,54,50),(2,50,47),(3,47,45)]
            for i,p,nm in seq:
                v=.59 if i==1.5 else .86
                add('kit',u+12+i,tom(p),v*.479,-.46+.30*i)
                note('Kit',u+12+i,.89,nm,v)
    for start,count in [(8,8),(28,4),(44,4),(60,12),(84,4),(100,4),(116,4)]:
        size=count*16-(8 if start in [8,28,60,84,100] else 5)
        i=0
        while i<size:
            z=i/size
            stride=4 if z<.31 else 2 if z<.64 else 1 if z<.85 else .5
            u=start*16+i
            gain=(.265+.6*z)*(.78 if i%2 else 1)
            if start in (28,44,84,116):gain*=.76
            src=sna[int(i*2)%7]
            y=warp(src,np.arange(int(len(src)/(1+.73*z*z)))*(1+.73*z*z))
            y=fade(bw(y,185+460*z*z,4160+8470*z),.00036,.005)
            add('kit',u,y,gain*.56,.38*sine(3.4*z))
            note('Kit',u,.41,40,gain)
            i+=stride
    flush('kit','tops')
    midifile('kit')
if __name__=='__main__':main()
