"""Stereo bus, ambience, tape moves, sidechain and oversampled limiter."""
from engine import *
def fader(name,g):
    return load(name)*F(db(g))
def duck():
    x=np.ones(N,F)
    t=time(.15)
    delta=curve(t,0,0,.002,1,.029,.95,.057,.72,.096,.19,.135,0).astype(F)
    for pos,v in load('kicks'):
        i=round(pos*STEP)-94
        x[i:i+len(t)]=np.minimum(x[i:i+len(t)],1-delta*min(1,v))
    return x[:,None]
def widen(x,width):
    mid=.5*(x[:,0]+x[:,1])
    side=bw(.5*(x[:,0]-x[:,1]),160)*width
    return np.stack([mid+side,mid-side],axis=1)
def edits(x):
    # Stutter only at phrase endings. The hall continues across the gaps.
    for b,i,d,count,slope in [(11,14,.5,4,-.47),(31,12,.5,4,-1.33),(37,14,.5,4,.42),
        (47,12,.375,8,-.43),(55,10,.75,4,-1.7),(71,10,.5,6,1.09),(79,10,.5,8,-1.2),
        (85,14,.25,8,1),(87,8,.25,16,-.45),(103,12,.5,4,-1),(113,12,.5,8,.45),(119,10,.25,16,-.71)]:
        start=b*BAR+i*STEP
        orig=x[start:start+3*STEP].copy()
        for k in range(count):
            p=round(k*d*STEP)
            dur=round((k+1)*d*STEP)-p
            y=warp(orig,np.arange(dur)*2**(slope*k/12))
            x[start+p:start+p+dur]=fade(y,.00053,.0016)
    for b,step in [(16,2),(32,2),(48,1),(56,3),(72,3),(80,2),(88,4),(104,2),(120,2)]:
        i=b*BAR-step*STEP
        n=b*BAR-i
        x[i-243:b*BAR+60]*=curve(np.arange(n+303),0,1,243,.016,n+242,.016,n+302,1)[:,None]
    return x
def premix():
    sc=duck()
    pressure=clock(0,0,51.96,0,52,1,55.93,1,56,0,71.91,0,72,1,80,1,80.1,.69,87.96,.69,88,0)
    breakbus=eq(fader('kit',-4.27),2800,-.89)
    drums=breakbus+fader('knock',-6.53)*(1-.68*pressure)
    bass=fader('sub',-.88)*(.28+.72*sc)
    bass+=fader('reese',-2.32)*(.61+.39*sc)+eq(fader('drive',.34),47,2.44,1.13)
    air=fader('air',-2.64)+fader('stairwell',-1.1)
    background=fader('smear',-.9)+fader('hall',-.7)+fader('ghost',-.91)
    atmosphere=fader('cloud',-3.28)+fader('choir',-2.74)+fader('feedback',-3.7)
    wide=eq(fader('strings',-1.19),840,-1.17)
    wall=sat((wide+atmosphere*.51)*2.11)*.492+atmosphere*.49
    receiver=fader('call',2.21)
    receiver*=clock(0,1,15,1,16,1.22,47,1.22,48,1,71.9,1,72,1.24,87.9,1.24,88,1.61,119,1.61,120,1)
    speech=eq(fader('voice',-.54),1640,2.53,.91)
    theme=speech+receiver
    # Leave the close call exposed in the quietest passages.
    main=widen(wall+theme,1.24)*(.72+.28*sc)
    main*=clock(0,1.14,8,1.14,15,.89,16,1,31.98,1,32,.93,48,.94,55,.98,56,1.15,64,1.08,72,1,87,.96,88,1.03,103.98,1,104,.97,120,.97,122,1.03,127,.72,129,0)
    send=widen(background,1.18)*(.63+.37*sc)
    # Open the stereo image gradually during the final sixteenth-note barrage.
    side=.5*(main[:,0]-main[:,1])
    motion=side*clock(0,0,87.94,0,88,.04,103.8,.07,104,.13,119.89,.26,120,0)[:,0]
    main[:,0]+=motion
    main[:,1]-=motion
    x=edits(drums+bass+main)
    out=x+send+air+fader('radio',-3.7)
    out*=clock(0,0,.012,1,127,1,128,.87,131.7,0)
    out=bw(out,24,18900)
    out=eq(eq(out,331,-1.45,.81),1460,.59)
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
    x*=F(db(-.80))
    print('Stereo master',level(x),'dB RMS',level(abs(x).max()),'dB peak')
    assert np.isfinite(x).all() and np.max(np.abs(x))<1
    return x
def finish():
    y=master(premix())
    wavfile.write('print.wav',R,y)
if __name__=='__main__':
    finish()
