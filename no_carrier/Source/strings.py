"""Detuned double-tracked guitar and a pitch-bending feedback layer."""
from engine import *
from score import song,h,events

@lru_cache(None)
def pick(n,side):
    # Modes of a string plucked near the bridge, with a moving pickup null.
    t=time(1.879)
    f=hz(n)
    drift=.0042 if side else -.0037
    ph=f*(t*(1+drift)+.00055*(1-exp(t,.064)))
    y=np.zeros(len(t))
    a,b=(.136,.225) if side else (.156,.242)
    for k in range(1,min(44,int(10100/f))):
        mag=np.sin(np.pi*k*a)*np.sin(np.pi*k*b)*k**(-1.12)
        y+=mag*sine(ph*k*np.sqrt(1+.000023*k*k)+.055)*exp(t,2.14/(1+.044*k**1.42))
    y+=noise(t,1050,6800)*.082*exp(t,.016)
    return fade(y,.00078,.029).astype(F)
def cabinet(x,side):
    x=bw(x,94,9100)
    x=eq(x,1170+side*470,4.1,1.31)
    x=sat(4.6*x+.14)-.136
    x=sat(2.51*bw(x,107,7600))
    x=bw(x,124+side*11,4900+side*260,4)
    x=eq(eq(x,321,-3.1),2040+side*490,2.41,1.53)
    return x
def play():
    seed(3)
    hands=[np.zeros(N,F),np.zeros(N,F)]
    for b,s in enumerate(song):
        p=b//8
        if p in [0,7] or b>=124 or b<12 or b==64:continue
        root=h[s][0]+12
        if s=='C':root=36
        if s=='U':root=42
        notes=[root,root+7,root+12]
        if s in 'BA':notes[0]-=12
        if p in (1,6,8,15):strums=[0,8] if b%2==0 else [0]
        elif p in (2,3,11,12):strums=[0,6,12] if b%2==0 else [0,8]
        else:strums=[0,2,4,6,8,10,12,14] if b%4!=3 else [0,3,6,8,11,14]
        for side in [0,1]:
            for j,i in enumerate(strums):
                if b in [15,47,55,71,87,119] and i>=10:break
                length=(strums[j+1] if j+1<len(strums) else 16)-i
                loud=rng.uniform(.82,1.08)*(.84 if i%4 else 1)
                for k,n in enumerate(notes):
                    if j%2 and k==0 and p not in (9,10):continue
                    pos=b*16+i+rng.uniform(-.05,.06)+(.05*k if not side else .065*(2-k))+.023*side
                    t=time(length*U+.19)
                    playback=1+rng.uniform(-.0015,.0015)+.0022*sine(t*4+rng.random())
                    y=warp(pick(n,side),np.cumsum(playback))
                    y*=ramp((t[-1]-t)/.18)*loud
                    m=round(pos*STEP)
                    hands[side][m:m+len(t)]+=y
                    note(['Guitar L','Guitar R'][side],pos,length,n,loud*.81)
    x=np.stack([cabinet(y,k) for k,y in enumerate(hands)],axis=1)
    x*=clock(0,0,12,.04,15.5,.26,16,.53,24,.63,31.8,.69,32,.93,40,1,47.7,.97,48,.51,55.93,.15,56,0,64,0,71,.57,72,.86,88,.82,96,.76,104,1,119.92,.99,120,.38,124,0)
    save('strings',x*.139)
    for b,bars,(_,ns,n) in events():
        if b in [0,2,56,64,124]:continue
        if b in [32,40,88,96,104,112]:n+=12
        d=bars*16
        t=time(d*U+1.79)
        bent=-.46*exp(t,.32)+.077*sine(t*4.9)*ramp(t/.71)+.12*sine(t*.26)
        if b in [12,28,44,52,68,84,100,116]:bent+=.83*ramp((t-d*U*.52)/(d*U*.48))
        f=hz(n)*2**(bent/12)
        ph=freqphase(f)
        y=stack(f,[-8,0,8],.98)*.36+chan(sine(ph+.081*sine(2*ph)))
        y+=.48*chan(sine(2.001*ph))*ramp(t/(d*U))[:,None]
        y=eq(bw(sat(y*1.37),320,3720),1810,-3.1)
        a=env(t,d*.028,.4,.91,.385,d*U)
        a*=.87+.13*sine(.87*t)
        add('feedback',b*16,y*a[:,None],.077,rng.uniform(-.41,.41))
        note('Feedback',b*16,d,n,.67)
    flush('feedback')
    midifile('strings')
if __name__=='__main__':play()
