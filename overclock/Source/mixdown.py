"""Stereo bus, ambience, vocal breaks, sidechain and oversampled limiter."""
from engine import *
def fader(name,g):
    return load(name)*F(db(g))
def duck():
    x=np.ones(N,F)
    t=time(.181)
    delta=curve(t,0,0,.002,1,.037,.98,.081,.77,.124,.29,.169,0).astype(F)
    for pos,v in load('kicks'):
        i=round(pos*STEP)-94
        x[i:i+len(t)]=np.minimum(x[i:i+len(t)],1-delta*min(1,v))
    return x[:,None]
def widen(x,width):
    mid=.5*(x[:,0]+x[:,1])
    side=bw(.5*(x[:,0]-x[:,1]),160)*width
    return np.stack([mid+side,mid-side],axis=1)
def gaps():
    out=np.ones((N,1),F)
    for b,beats,amt in [(16,8,.023),(32,8,.031),(40,4,.12),(48,4,.14),(72,8,.028),(88,8,.029),(96,5,.048),(104,8,.019),(120,4,.19)]:
        go=b*BAR-beats*STEP
        i=np.arange(beats*STEP+330)
        out[go-330:b*BAR,0]=curve(i,0,1,805,amt,len(i)-142,amt,len(i)-1,1)
    return out
def harder(tail):
    # Parallel distortion for the pitched kick, isolated above the sub.
    edge=eq(bw(tail,184,3560),617,7.5,1.62)
    edge=sat(6.37*edge)
    edge=eq(bw(edge,317,5250),1140,5.5,1.13)
    edge=sat(1.56*edge)
    edge=eq(bw(edge,236,4740),2590,-1.91)
    wt=clock(0,.051,31.98,.051,32,.129,47.78,.146,48,0,71.9,0,72,.179,80,.192,88,.166,95.93,.17,96,0,103.97,0,104,.143,112,.159,120,.148,126,.063)
    return tail+wt*edge
def buses_for_mix():
    sc=duck()
    gate=gaps()
    backing=clock(0,.70,1.94,.75,2.23,1,47.96,1,48,.80,55.84,.80,56,.75,63.72,.78,64,1,95.95,1,96,.64,99.07,.72,99.76,1,124.8,1,125,.71,126.16,.71,126.68,1)
    force=clock(0,.89,4,.83,7.95,.89,8,.85,14,.74,15.97,.73,16,1,47.95,1,48,.85,56,.78,63.97,.81,64,.86,71,.71,71.98,.71,72,1,95.95,1,96,.87,100,.84,103.9,.75,104,1,119.98,1,120,.89,124,.82,127,.86)
    k=(fader('kick',-1.42)+harder(fader('tail',-.35)))*force
    yield 'kick',k*gate
    perc=eq(fader('kit',-3.85),2760,-.95)+fader('tops',-2.3)
    yield 'drums',perc*gate*(.11+.89*force)
    bass=fader('sub',-.86)*(.21+.79*sc)+fader('donk',1.19)*(.74+.26*sc)
    bass+=eq(fader('acid',1.87),1720,-1.17)*(.78+.22*sc)
    yield 'bass',bass*gate*backing*(.42+.58*force)
    lead=fader('lead',1.46)+fader('answers',2.61)
    yield 'lead',widen(lead,1.26)*(.64+.36*sc)*gate*force
    music=fader('keys',-1.83)+fader('saws',-.67)+fader('pulse',-.79)+fader('pad',-1.46)
    yield 'chords',widen(music,1.31)*(.26+.74*sc)*gate*backing*(.61+.39*force)
    lyrics=eq(eq(fader('lyrics',1.85),391,-2.62),2050,2.09)
    lyrics*=clock(0,1,47.9,1,48,.97,55.88,.97,56,1.10,63.95,1.14,64,.93)
    v=lyrics+fader('speech',.69)
    yield 'voice',v*(.96+.04*sc)
    fx=fader('fx',-.68)+widen(fader('returns',-1.69),1.19)*(.58+.42*sc)+fader('stairwell',-.84)
    yield 'effects',fx*(.093+.907*gate)
def premix(stems=False):
    out=np.zeros((N,2),F)
    fadeout=clock(0,0,.002,1,128,1,129.15,.68,131.10,0)
    if stems:Path('stems').mkdir(exist_ok=True)
    for i,(name,part) in enumerate(buses_for_mix(),1):
        part=eq(bw(part*fadeout,23,18800),353,-1.28)
        part=eq(part,1620,.38)
        print(name,level(part),level(abs(part).max()),flush=True)
        out+=part
        if stems:wavfile.write('stems/%02d_%s.wav'%(i,name),R,(part*.50).astype(F))
    return out
def master(x,amount=1.17):
    rmswin=np.maximum(1e-6,ndimage.uniform_filter1d(np.mean(x*x,axis=1),round(.058*R)))
    comp=follow(np.minimum(1,(rmswin/.084)**(-.14)),.022,.148)
    x=x*comp[:,None]*amount
    y=signal.resample_poly(x,2,1,axis=0,window=('kaiser',8.4))
    knee=.732
    y=np.sign(y)*(np.minimum(abs(y),knee)+.34*np.tanh(np.maximum(abs(y)-knee,0)/.34))
    maxes=ndimage.maximum_filter1d(np.max(np.abs(y),axis=1),808,origin=-213)
    limiter=follow(np.minimum(1,db(-1.10)/np.maximum(maxes,1e-6)),.00072,.053,R*2)
    y*=limiter[:,None]
    x=signal.resample_poly(y,1,2,axis=0,window=('kaiser',9.0)).astype(F)
    x*=F(db(-.75))
    print('Stereo master',level(x),'dB RMS',level(abs(x).max()),'dB peak')
    assert np.isfinite(x).all() and np.max(np.abs(x))<1
    return x
if __name__=='__main__':
    if '--stems' in sys.argv:premix(True)
    else:wavfile.write('print.wav',R,master(premix()))
