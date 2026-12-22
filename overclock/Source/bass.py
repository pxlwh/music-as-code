"""Four-on-the-floor kick machine, offbeat bass and reverse bass.
Kick stages share the same oscillator so the tail can take over smoothly."""
from score import *
def style(b):
    if b<4 or 48<=b<56 or 96<=b<100:return 'rest'
    if 32<=b<40 or 88<=b<96:return 'switch'
    if 40<=b<48:return 'triplet'
    if 72<=b<88:return 'hard'
    if 104<=b<120:return 'fusion'
    if 16<=b<32:return 'bounce'
    if b==127:return 'out'
    return 'warm'

@lru_cache(None)
def bassdrum(n,patch,variant=0,duration=4):
    # Oversampled nonlinear kick. The initial snap falls through the midrange
    # into a fixed punch before the tuned resonance takes the bass note.
    sr=R*2
    t=np.arange(int(round(duration*U*sr)))/sr
    root=hz(n)
    bite=(variant==2)
    reverse=patch in ('switch','triplet')
    full=patch in ('hard','fusion','out')
    base=52.6+3.45*bite
    f0=base+161*exp(t,.0127)+554*exp(t,.00196)+21.8*exp(t,.044)
    age=ramp((t-.045)/.071);blend=age**2*(3-2*age)
    f=(1-blend)*f0+blend*(root+(5 if not reverse else 12)*exp(np.maximum(t-.062,0),.039))
    ph=np.cumsum(f)/sr-.053
    def band(x,lo,hi,ord=2):
        return signal.sosfilt(signal.butter(ord,[lo,hi],fs=sr,btype='bandpass',output='sos'),x)
    def bell_eq(x,center,boost,q):
        w=TAU*center/sr;alpha=np.sin(w)/(2*q);C=-2*np.cos(w);A=10**(boost/40)
        return signal.lfilter([1+alpha*A,C,1-alpha*A],[1+alpha/A,C,1-alpha/A],x)
    rs=np.random.default_rng(324+variant)
    grit=band(rs.normal(size=len(t)),1750,14300)*exp(t,.006)
    click=band(rs.normal(size=len(t)),620,5100)*exp(t,.015)
    transient=.52*grit+.39*click
    tok=(.91*sine(ph*2.6+.03)+.63*sine(ph*3.62))*exp(t,.0187)
    tok+=.42*sine(ph*5.84+.132)*exp(t,.01)
    wall=sine(ph)+.18*sine(ph*2-.101)+.075*sine(ph*3-.018)
    punch=sat(1.86*wall+.57*tok+transient)
    top=band(sat(wall*3.1+tok+transient),320,11300)
    top=bell_eq(top,944+180*variant,6.44,1.08)
    punch+=top*exp(t,.024)*(.45 if patch in ('warm','bounce') else .76)
    punch+=transient*.56
    end=.116 if full or reverse else .165
    a=curve(t,0,0,.00039,1,.026,.99,.054,.86,.084,.69,end*.91,.37,end+.019,.03,end+.049,0)
    if reverse or full:a=curve(t,0,0,.00038,1,.029,1,.058,.91,.085,.63,.101,.31,.135,0)
    punch=band(punch,21,15100)*a
    # Multiple saturation stages between broad boosts produce the pitched growl.
    z=1.57*sine(ph)+.46*sine(2*ph+.08)+.149*sine(ph*3+.18)
    z+=.075*sine(ph*7-.047)*(.73+.27*sine(t*4))
    z=sat(2.32*z)
    z=bell_eq(z,[424,573,758,356][variant],12.6,1.5)
    z=bell_eq(z,1080+variant*226,6.2,1.0)
    z=sat(2.23*z-.22)
    z=band(z,91,4410)
    z=sat(z*1.76+.62*sine(ph))
    z=band(z,105,5650,3)
    # Keep the very bottom clean beneath the clipped tail.
    bottom=sat(1.29*sine(ph)+.162*sine(2*ph-.02))
    l=t[-1]
    decay=curve(t,0,0,.059,.01,.083,.28,.112,.92,.138,1,.218,.96,.31,.84,.352,.58)
    if reverse:
        decay=curve(t,0,0,.073,.018,.108,.21,.147,.48,.181,.95,.249,1,.317,.89,.35,.54)
        z=z*(.54+.57*ramp((t-.086)/.201))
    if patch=='out':decay=decay*exp(np.maximum(t-.26,0),.245)
    tail=(.78*bottom+z*(.57 if patch=='fusion' else .73))*decay
    if not (reverse or full):tail*=0
    convert=lambda x:fade(signal.resample_poly(x,1,2,window=('kaiser',8.1)),.0002,.024).astype(F)
    return convert(punch),convert(tail)
def bounce(at,n,d,v,patch,slide,attack=.004):
    t=time(d*U+.035)
    # Short, rubbery offbeat with a sharp front, rounded middle and no top fizz.
    f=hz(n)*2**((slide*exp(t,.04)+1.83*exp(t,.008))/12)
    ph=freqphase(f)
    fm=.062+.19*exp(t,.048)
    core=sine(ph+fm*sine(2*ph+.134))+.32*sine(2*ph-.037)
    rubber=stack(f,[-9,0,9],.55,.39,phase=.08,rate=2)+.63*stack(f,[-11,11],.68,phase=0)
    x=sat(1.33*rubber+chan(1.37*core))
    x=filt(x,529+2080*exp(t,.078)+357*exp(t,.22),.97)
    x=bw(sat(1.5*x),104,4460,3)
    a=env(t,attack,.078,.77,.009,d*U-.009)
    add('donk',at,x*a[:,None],v*.278)
    sub=sat(1.26*sine(ph)+.18*sine(2*ph-.11))*a
    add('sub',at,sub,.51*v)
    note('Sub',at,d,n,v*.98)
    note('Donk',at,d,n+12,v*.84)

def lowpad(at,n,d,v):
    t=time(d*U+.19)
    f=hz(n)*(1+.00105*sine(.74*t))
    p=freqphase(f)
    a=env(t,.024,.13,.94,.038,d*U-.024)
    x=stack(f,[-18,-7,0,7,18],.81,rate=2)
    x=bw(filt(sat(x*1.37),361+193*sine(.64*t)),106)
    add('sub',at,sat(sine(p)*1.39+.177*sine(2*p))*a,.315*v)
    add('donk',at,x*a[:,None],.146*v)
    note('Sub',at,d,n,.69*v)
    note('Donk',at,d,n+12,.54*v)
def run():
    seed(33)
    points=[]
    for b in range(128):
        u=b*16;part=style(b);j=b%8;end=edge(b)
        if part=='rest':
            if b in [0,1,48,96]:continue
            for start,dur in spans(b):
                lowpad(u+start,voicing(b,start)[0],min(dur,end-start),.80 if b>=48 else .57)
            continue
        beats=list(range(0,end,4))
        if b in [19,27,35,75,83,91,107,115]:beats=[0,4,8,12,14];end=16
        if b in [23,39,43,79,111,123]:beats=[0,4,8,10]
        if b in [31,71,87,95,119]:beats=[0,4,6]+([8,10] if end>=11 else [])
        if b in [36,92]:beats=[0,4,8,11,14]
        if b in [15,103]:beats=[0,4]
        if b in [14,70,102]:beats=[0,4,8]
        if b in [47]:beats=[0,4,6,8]
        for index,i in enumerate(beats):
            at=u+i
            d=beats[index+1]-i if index+1<len(beats) else min(end-i,4)
            n=voicing(b,i)[0]
            spot=part
            if part=='fusion' and j in [0,1,4,5]:spot='bounce'
            if b in [76,77,85,116,117]:spot='hard'
            if b in [82,83,112]:spot='fusion'
            if b in [23,39,79,111,119] and i>=8:
                spot='hard';n+=5 if i==10 else 0
            if b in [35,75,91,115] and i>=12:n+=5 if i==12 else 7
            if b==127:d=12
            vv=.89 if spot=='warm' else 1
            if b in [14,15,69,70,71,102,103]:vv*=1-i/30
            if i%4:vv*=.89
            variant=0 if spot in ['warm','bounce'] else (1 if b<40 else 2 if 88<=b<96 else [0,1,0,3][j//2])
            if d<4:variant=2
            punch,tail=bassdrum(n,spot,variant,d)
            add('kick',at,punch,.674*vv)
            add('tail',at,tail,.555*vv)
            points.append((at,vv))
            note('Kit',at,.67,36,vv)
            if spot not in ['warm','bounce']:note('Kick pitch',at,d,n,.96*vv)
            if spot in ['bounce','warm'] and d>=3:
                if b in [14,15,70,71,102,103]:continue
                extra=j in [2,6] and i in [4,12] and spot=='bounce'
                onset=1.79 if spot=='bounce' else 1.93
                if extra:
                    bounce(at+1.62,n,1.18,.97,spot,0)
                    bounce(at+2.92,n,1,.86,spot,7)
                else:
                    slide=7 if (i==12 and j in [1,3,5]) else .47
                    bounce(at+onset,n,d-onset-.035,vv*1.06,spot,slide)
            if spot in ['switch','triplet','hard','fusion'] and d>=4:
                st=2.61 if spot=='triplet' else 2
                bend=7 if j%2 and i in (4,12) else 1.62
                t=time((4-st)*U)
                f=hz(n)*2**((bend*exp(t,.053))/12)
                w=stack(f,[-14,-4,4,14],.92,rate=2)
                w+=.55*stack(f,[-17,17],.75,rate=3)
                mod=470+1800*(.5-.5*np.cos(TAU*t/(t[-1]*1.5)))
                z=bw(sat(1.69*filt(w,mod,1.04)),142,4650,3)
                add('donk',at+st,fade(z,.011,.021),.159 if spot!='hard' else .099)
                note('Donk',at+st,4-st,n+12,.74)
    flush('kick','tail','sub','donk')
    np.save('render/kicks',points)
    midifile('bass')
if __name__=='__main__':run()
