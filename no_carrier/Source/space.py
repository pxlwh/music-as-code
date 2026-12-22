"""Granular ghosts, radio interference and long ambient tails."""
from engine import *
def weather(bar,d,v):
    t=time(d*16*U)
    low=noise(t,47,145)
    air=np.stack([noise(t,411,9800),noise(t,344,11900)],1)
    squalls=np.stack([noise(t,270,1500),noise(t,235,1600)],1)
    gusts=.63+.21*sine(.137*t+.07)+.16*sine(.41*t)
    x=air*.39+squalls*.74+chan(low)*.68
    x*=gusts[:,None]
    for _ in range(d*33):
        i=rng.integers(0,len(x)-1000)
        frames=rng.integers(99,711)
        samp=white(np.arange(frames))*exp(np.arange(frames),frames*.21)
        x[i:i+frames]+=chan(samp,rng.uniform(-.99,.99))*rng.uniform(.42,4.76)
    add('radio',bar*16,fade(x,.19,1.02),v*.022)
def scrape(bar,d,up,v):
    t=time(d*U)
    z=t/t[-1]
    if not up:z=1-z
    x=np.stack([white(t),white(t)],1)+chan(white(t))*.69
    y=filt(x,178*52**z,.85)
    y+=filt(x,243*21**z,4.8,1)*1.16
    y=bw(y,370,14200)
    y*=(z**1.21)[:,None]
    add('air',bar*16-d if up else bar*16,fade(y,.03 if up else .002,.008 if up else .19),v*.113)
def crash(bar,g):
    t=time(2.68)
    y=.72*noise(t,3020,16650)+.37*noise(t,1720,12710)
    for n in (2227,3714,3877,4263,4999,7511,8024,8647):
        y+=.18*sine(n*t+.103*sine(146*t)+rng.random())
    pair=np.stack([noise(t,5120,16000) for i in (0,1)],axis=1)
    x=sat(.75*chan(y)+.81*pair)
    a=.81*exp(t,.098)+.56*exp(t,.53)
    add('air',bar*16,fade(x*a[:,None],.001,.14),g*.216)
def granulate(src,where,start,d,v,base=1):
    # Overlapping reversed Hann grains pull fragments of the melody backwards.
    for k in range(d*2):
        length=rng.uniform(.107,.41)
        t=time(length)
        rate=base*rng.choice([.5,1.,1.,2.])*rng.uniform(.984,1.018)
        from_sample=where*STEP+rng.uniform(.02,.55)*R
        x=warp(src,from_sample+t*R*rate)[::-1]
        x*=np.hanning(len(t))[:,None]
        add('ghost',start+.5*k,x,v*(.2+.8*k/(d*2)),rng.uniform(-.91,.91))
def ringoff(at,d,v,f=439):
    t=time(d*U)
    phase=f*t+.19*sine(.61*t)
    y=.62*sine(phase)+.36*sine(phase*1.059)
    y+=.09*noise(t,520,6830)
    z=bw(sat(2.17*y),339,1700)
    add('radio',at,fade(z,.008,.014),v*.076,-.071)
def fx():
    seed(5)
    for b,d,v in [(0,22,1),(42,33,.92),(114,18,1.19)]:weather(b,d,v)
    for b in [8,16,24,32,40,48,56,64,72,80,88,96,104,112,120]:
        large=b in [16,32,72,88,104]
        gap={16:2,32:2,48:1,56:3,72:3,80:2,88:4,104:2,120:2}.get(b,0)
        scrape(b-gap/16,23 if large else 12,True,.78 if large else .47)
        scrape(b,38 if large else 24,False,.72 if large else .42)
        if b not in [8,56,64,120]:
            crash(b,1.1 if large else .74)
    for b in [20,28,36,44,76,84,92,100,108,116]:
        crash(b,.66)
    ringoff(0,1.17,.78,392)
    for i in [0,5,10]:ringoff(127*16+i,2.06,.68,418)
    voices=load('voice')
    guitar=load('strings')
    call=load('call')
    for b in [4,8,14,20,28,36,46,52,56,60,64,70,78,84,88,92,100,108,116,120,124]:
        granulate(call,b*16,b*16-16,16,.68)
    for b in [16,24,32,40,56,64,80,88,96,104,112,120]:
        granulate(voices,b*16+(6 if b==56 else 0),b*16-20,20,.51)
    for b in [16,32,72,88,104]:
        granulate(guitar,b*16,b*16-8,8,.38,.5)
    flush('radio','air','ghost')
def returns():
    seed(6)
    melodic=load('voice')*.84+load('choir')*.73+load('feedback')*.51
    echo=ping(melodic,1.5*B,.29)+ping(load('call'),1.5*B,.49,7)
    source=melodic*.29+load('call')*.41+load('ghost')*.34+echo*.28
    wet=room(source,6.6,.041,325,5900)
    save('hall',wet+echo)
    haze=load('strings')*.179+load('cloud')*.173
    reverb=room(haze,5.18,.017,263,6100)
    save('smear',reverb)
    # The break drives just a little of the same space.
    save('stairwell',room(load('kit'),1.63,.011,573,7510)*.091)
if __name__=='__main__':fx();returns()
