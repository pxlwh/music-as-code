"""Harmonic score and the three-note call, in sixteenth-note time."""
from engine import *

# Sub root, chord voicing, top line for the cloud. U is a flat second over F.
h={
 'F':(29,[41,48,53,56,60,67],68),
 'H':(29,[41,48,53,56,60,63],65),
 'U':(29,[41,49,54,58,61,65],66),
 'D':(25,[41,44,49,53,60,63],65),
 'B':(34,[41,46,49,53,56,60],61),
 'G':(30,[42,49,53,58,61,65],66),
 'E':(27,[39,46,51,55,58,65],67),
 'A':(32,[44,48,51,56,60,67],68),
 'C':(24,[43,48,51,55,60,63],63),
 'R':(29,[41,48,53,60,65],65)}
cycles=['HHHHUUHH','DDDDBBGG','FFFFDDDD','BBBBGGUU','FFFFDDAA','BBBBGGGG',
        'HHGGHHUU','HHHHUUGG','DDDDGGUU','HHHHGGGG','DDDDUUGG','FFFFDDDD',
        'AABBGGHH','FFFFDDDD','BBBBGGUU','HHHHUUHH']
song=''.join(cycles)
def events():
    i=0
    while i<128:
        n=1
        while n<4 and i+n<128 and song[i+n]==song[i] and (i+n)%8:n+=1
        yield i,n,h[song[i]]
        i+=n
def cloud(frequency,duration):
    # Pitched noise bands surround each harmonic. Their bandwidth determines
    # how much the choir drifts against the centered fundamental.
    n=len(duration)
    f=np.fft.rfftfreq(n,1/R)
    profile=np.zeros(len(f))
    for k in range(1,44):
        center=frequency*k
        if center>8200:break
        w=.40+center*(.0054+.00047*k)
        lo,hi=np.searchsorted(f,[center-4*w,center+4*w])
        x=(f[lo:hi]-center)/w
        l=(1.29 if k%2 else .88)*k**(-.87)
        l*=.68+.55*np.exp(-((center-850)/450)**2)+.46*np.exp(-((center-2630)/1000)**2)
        profile[lo:hi]+=l*np.exp(-.5*x*x)/np.sqrt(w)
    phase=rng.uniform(0,TAU,(len(f),3))
    buf=np.fft.irfft(profile[:,None]*np.exp(1j*phase),n=n,axis=0)
    y=buf[:,:2]+buf[:,2:3]*.85
    return (y/rms(y)).astype(F)
def choir(at,d,n,v):
    t=time(d*U+2.9)
    f=hz(n)*(1-.011*exp(t,.29)+.004*sine(.29*t+rng.random())+.0027*sine(5.29*t)*ramp(t/.48))
    tone=stack(f,[-19,-8,-4,0,4,8,19],.96)
    tone+=chan(.071*noise(t,730,8100))
    y=filt(tone,652+181*sine(t*.29),3,1)+.72*filt(tone,1170+325*sine(t*.126),4.6,1)
    y+=.53*filt(tone,2790+150*sine(t*.31),5,1)
    y+=chan(.27*sine(freqphase(f)))
    a=env(t,.71,.5,.85,.62,d*U)
    add('choir',at,bw(sat(1.58*y),198,6400)*a[:,None],v*.167)
    note('Choir',at,d,n,v*.73)
def atmosphere():
    for bar,bars,(bass,ns,upper) in events():
        d=16*bars;at=bar*16
        t=time(d*U+2.6)
        phase=bar//8
        strength=[.48,.7,1,1,.96,1,.73,.34,.66,.85,.85,1,1,1,1,.55][phase]
        y=np.zeros((len(t),2),F)
        for k,n in enumerate(ns):
            a=env(t,.58+.14*k,.64,.82,.59,d*U+.14)
            m=.83+.17*sine(.193*t+rng.random())
            w=cloud(hz(n),t)
            y+=w*(a*m)[:,None]*[.44,.62,.95,.93,.69,.37][k]
            note('Wires',at,d,n,.67*strength)
        y=filt(y,720+2000*strength+368*sine(.24*t+at*.07),.80)
        y=bw(y,138,5000)
        add('cloud',at,sat(y*.71),.158*strength)
        if phase in [0,1,2,3,4,5,7,8,10,11,12,13,14,15]:
            choir(at+.6,d-1.5,upper,.88*strength)
            if bar in (32,40,88,96,104,112):choir(at+8,d-9,ns[3],.63)
    flush('cloud','choir')
def call(at,d,n,v,p):
    t=time(d*U+1.93)
    f=hz(n)*(1+.0013*sine(.93*t+.13*at)+.0009*sine(4.26*t)+.004*exp(t,.087))
    ph=freqphase(f)
    x=.74*sine(ph)+.38*sine(ph*1.0024)+.37*sine(ph*1.5+.029)
    x+=.196*sine(2.024*ph)*exp(t,.34)+.085*sine(3.103*ph+.07)*exp(t,.17)
    x+=noise(t,1030,5300)*.019
    a=env(t,.018,.68,.33,.39,d*U)*(.92+.08*sine(t*17.1))
    x=eq(bw(sat(x*1.49),330,2440),720,-2.61)
    add('call',at,x*a,.17*v,p)
    note('Receiver',at,d,n,.65*v)
def far(at,d,n,v,sl=0):
    t=time(d*U+1.84)
    f=hz(n)*2**((sl*exp(t,.135)+.085*sine(t*5.46)*ramp(t/.39)+.052*sine(t*.427)-.38*ramp((t-d*U+.16)/.63))/12)
    ph=freqphase(f)
    x=stack(f,[-18,-8,0,8,18],.95,focus=1.65)
    breath=chan(noise(t,1070,9600))*(.13+.33*exp(t,.089))[:,None]
    x=filt(x,1490)+breath
    morph=curve(t,0,0,.35,.46,d*U*.75,1,d*U+1,.24)
    y=filt(x,520+320*morph,3.25,1)+.77*filt(x,1830-595*morph,3.9,1)
    y+=.48*filt(x,3310-423*morph,5,1)+.27*chan(sine(ph))
    a=env(t,.105,.31,.69,.367,d*U)
    y=bw(sat(y*1.68),323,7220)*a[:,None]
    add('voice',at,y,.213*v,.135*sine(at*.1))
    note('Far voice',at,d,n,.73*v)
def melody():
    # Flat second, tonic, fifth. The call shifts in and out of time with the beat.
    for b in [0,4,8,14,20,28,36,46,52,56,60,64,70,78,84,88,92,100,108,116,120,124]:
        v=1 if b in [0,4,56,60,120,124] else .74
        phrase=[(0,6.9,66),(8,7.5,65),(16,13.8,60)]
        if b in [8,20,36,64,92,108]:phrase=[(0,7,68),(8,7,65),(16,13.8,63)]
        if b in [14,46,70,78]:phrase=[(0,5,66),(6,5.2,65),(12,6,61)]
        if b in [28,84,100,116]:phrase=[(0,7,70),(8,6.8,66),(16,12.5,65)]
        for i,l,n in phrase:
            call(b*16+i+(1.4 if b in [0,56] else 0),l,n,v*(.94 if i else 1.0),.22*sine(b*.09+i*.035))
    lament=[(0,22,72),(24,6,68),(32,22,67),(56,7,65),(64,31,65),(99,23,63)]
    second=[(0,14,65),(16,14,61),(32,23,60),(60,18,66),(80,16,65),(98,19,61)]
    summit=[(0,22,77),(24,7,75),(32,25,72),(61,14,68),(76,18,72),(96,21,65)]
    end=[(0,29,68),(32,15,70),(48,15,65),(64,22,66),(88,7,61),(96,21,65)]
    section={1:second,2:lament,3:second,4:summit,5:end,7:[(6,19,65),(31,15,60),(63,12,66),(79,20,65),(103,15,61)],8:second,
             10:second,11:lament,12:end,13:summit,14:end,15:[(4,24,65),(36,18,60)]}
    for part,mel in section.items():
        for j,(i,d,n) in enumerate(mel):
            v={1:.61,2:.73,7:.86,8:.82,11:1.07,13:1.06,15:.61}.get(part,.92)
            if part==1 and i<60:continue
            far(part*128+i,d,n,v,(-1.04 if j==0 else .35 if j%2 else -.57))
    flush('call','voice')
if __name__=='__main__':
    seed(1);atmosphere();melody();midifile('score')
