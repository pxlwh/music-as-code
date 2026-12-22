import numpy as np, ctypes as ct, os, sys, struct
from scipy import signal,ndimage
from scipy.io import wavfile
from functools import lru_cache
from pathlib import Path
from collections import defaultdict
R=44100
B=60/175
U=B/4
N=R*180
F=np.float32
TAU=np.pi*2
rng=np.random.default_rng(100719)
eng=ct.CDLL('./synth.so')
pt=np.ctypeslib.ndpointer(F,flags='C_CONTIGUOUS')
eng.svf.argtypes=[pt,pt,ct.c_int,ct.c_int,ct.c_float,ct.c_int]
eng.detune.argtypes=[pt,pt,ct.c_int,ct.c_double,ct.c_double,ct.c_float,ct.c_float,ct.c_double]
eng.follower.argtypes=[pt,ct.c_int,ct.c_float,ct.c_float]
def time(s):return np.arange(int(round(R*s)))/R
def white(t):return rng.standard_normal(len(t),dtype=F)
def hz(n):return 440*2.**((n-69)/12.)
def db(x):return 10**(x/20)
def rms(x):return np.sqrt(np.mean(np.square(x)))
def exp(t,k):return np.exp(-t/k)
def sat(x):return np.tanh(x)
def ramp(x):return np.clip(x,0,1)
def sine(p):return np.sin(TAU*p)
def curve(t,*a):return np.interp(t,a[::2],a[1::2])
def env(t,a,d,s,r,hold):return ramp(t/a)*(s+(1-s)*exp(t,d))*exp(np.maximum(t-hold,0),r)*ramp((t[-1]-t)/.006)
def normal(x,l=1):return x*float(l/max(1e-8,np.max(np.abs(x))))
def chan(x,p=0):
    if np.ndim(x)==1:x=x[:,None]
    return x*np.sqrt(np.array([1-p,1+p],F))
def filt(x,cutoff,q=.72,mode=0):
    y=np.array(x,F,order='C',copy=True)
    cutoff=np.broadcast_to(cutoff,(len(y),))
    eng.svf(y,np.ascontiguousarray(cutoff,F),len(y),1 if y.ndim<2 else 2,q,mode)
    return y
def bw(x,hp=0,lp=0,order=2):
    if not hp and not lp:return x
    f=[hp,lp] if (hp and lp) else hp or lp
    typ='bandpass' if hp and lp else 'highpass' if hp else 'lowpass'
    return signal.sosfilt(signal.butter(order,f,typ,fs=R,output='sos').astype(F),np.asarray(x,F),axis=0)
def noise(t,hp,lp=0):
    x=bw(white(t),hp,lp)
    return x/(rms(x)+1e-8)
def freqphase(f):return np.cumsum(f)/R
def stack(freq,cents,width=.8,pulse=0,phase=None,focus=1,rate=1):
    x=np.zeros((len(freq),2),F); freq=np.ascontiguousarray(freq,F)
    for i,c in enumerate(cents):
        p=0 if c==0 else np.sign(c)*width*(.56+.44*(abs(c)/max(map(abs,cents))))
        a=(focus if c==0 else 1)/np.sqrt(len(cents))
        eng.detune(x,freq,len(x),rate*2**(c/1200),rng.random() if phase is None else phase, a*np.sqrt(1-p),a*np.sqrt(1+p),pulse)
    return x
def room(x,sec,pred,hp,lp,width=1):
    t=time(sec)
    send=bw(x,hp,lp)
    wet=np.zeros(x.shape,F)
    for k in [0,1]:
        h=np.zeros(len(t),F)
        for lo,hi,dec,gain in [(120,1200,.165,.73),(1200,4300,.116,.7),(4300,13000,.078,.38)]:
            h+=noise(t,lo,hi)*exp(t,dec*sec)*gain
        h*=ramp(t/.022)
        h/=np.linalg.norm(h)
        for lag,level in [(.009,.13),(.023,.12),(.047,.102),(.063,.10)]:
            h[int((lag+rng.uniform(-.003,.003))*R)]+=level
        delay=round(R*pred)
        wet[delay:,k]=signal.oaconvolve(send[:,k]*.75+send[:,1-k]*.25,h)[:len(x)-delay]
    return wet
def ping(x,delta,level=.32,repeats=5):
    y=np.zeros_like(x)
    j=bw(x,360,6300)
    for k in range(repeats):
        lag=round((k+1)*delta*R)
        y[lag:]+=j[:-lag,::-1]*np.array([.47,1.18][::(-1)**k])*level*.57**k
    return y
tracks={'Main':(0,81),'Answer':(1,87),'Piano':(2,1),'Rave chords':(3,90),'Pad':(4,89),'Pulse':(5,80),'Sub':(6,38),'Donk':(7,39),'Kick pitch':(8,38),'Kit':(9,0),'Resonance':(10,87),'Vocoder':(11,54)}
sections=[(0,'Wake up'),(4,'Ignition'),(8,'Lift'),(16,'Rush'),(32,'Switch'),(40,'Triplets'),(48,'After hours'),(56,'Hands up'),(64,'Ramp'),(72,'Overclock'),(88,'Voltage'),(96,'Restart'),(104,'Wide open'),(120,'Coast'),(128,'Tail')]
midi=defaultdict(list)
def note(name,pos,dur,n,v):
    st=round(pos*120);en=max(st+5,round((pos+dur)*120)-2)
    midi[name].append((max(0,st),en,n,min(127,max(1,round(v*110)))))
def saveMidi():
    def vl(a):
        b=[a&127]
        while a>127:
            a=a>>7;b.insert(0,128|(a&127))
        return bytes(b)
    def chunk(name,data):return name+struct.pack('>I',len(data))+data
    def trk(events):
        last=0;out=b''
        for tick,ev in sorted(events):
            out+=vl(tick-last)+ev; last=tick
        return chunk(b'MTrk',out+b'\x00\xff\x2f\x00')
    def meta(evt,s):return bytes([255,evt])+vl(len(s))+s.encode()
    control=[(0,meta(3,'overclock')),(0,b'\xff\x51\x03'+int(round(B*1e6)).to_bytes(3,'big')),(0,b'\xff\x59\x02\x02\x01')]
    control.append((0,bytes([255,88,4,4,2,24,8])))
    for bar,name in sections:
        control.append((bar*1920,meta(6,name)))
    out=chunk(b'MThd',struct.pack('>HHH',1,len(tracks)+1,480))+trk(control)
    for name,(ch,pc) in tracks.items():
        events=[(0,meta(3,name)),(0,bytes([192+ch,pc]))]
        prev={}
        for st,en,n,v in sorted(midi[name],reverse=True):
            if n in prev:en=min(en,prev[n]-1)
            if en<=st:continue
            prev[n]=st
            events.extend([(st,bytes([144+ch,n,v])),(en,bytes([128+ch,n,0]))])
        out+=trk(events)
    Path('overclock.mid').write_bytes(out)
buses={}
def bus(name):
    if name not in buses:buses[name]=np.zeros((N,2),F)
    return buses[name]
def add(name,u,x,g=1,p=0,off=0):
    pos=round((u*U+off)*R)
    if pos>=N:return
    n=min(N-pos,len(x))
    if pos+n<=0:return
    y=x[max(-pos,0):n]
    if y.ndim<2 or p:y=chan(y,p)
    bus(name)[max(pos,0):pos+n]+=y*g

BAR=60480
STEP=BAR//16
def clock(*a,length=N):
    return curve(np.arange(length,dtype=F)/BAR,*a).astype(F)[:,None]
def eq(x,frequency,gain,q=.81):
    w=TAU*frequency/R
    a=np.sin(w)/(2*q)
    A=10**(gain/40.)
    c=-2*np.cos(w)
    co=np.array([1+a*A,c,1-a*A,1+a/A,c,1-a/A])
    return signal.sosfilt(np.atleast_2d(co/co[3]),x,axis=0).astype(F)
def level(x):return round(float(20*np.log10(1e-10+rms(x))),2)
def save(name,x):
    print('%16s  %6.2f dB rms   %6.2f dB peak'%(name,level(x),level(abs(x).max())),flush=True)
    Path('render').mkdir(exist_ok=True)
    np.save('render/'+name,x.astype(F))
def load(name):return np.load('render/'+name+'.npy',mmap_mode='r')
def warp(x,idx):
    i=np.floor(idx).astype(int).clip(0,len(x)-2)
    a=(idx-i).astype(F).clip(0,1)
    if x.ndim==2:a=a[:,None]
    return x[i]+(x[i+1]-x[i])*a
def fade(x,a=.002,d=.004):
    t=np.arange(len(x))/R
    y=ramp(t/a)*ramp((t[-1]-t)/d)
    return x*(y[:,None] if x.ndim>1 else y)
def follow(x,attack,release,sr=R):
    y=np.array(x,dtype=F,order='C',copy=True)
    eng.follower(y,len(x),1-np.exp(-1/(attack*sr)),1-np.exp(-1/(release*sr)))
    return y
def discard(*names):
    for name in names:buses.pop(name,None)

def seed(index):
    rng.bit_generator.state=np.random.default_rng(100719+index).bit_generator.state
def flush(*names):
    for n in names:
        save(n,bus(n))
        discard(n)
def midifile(stage):
    import json
    Path('render').mkdir(exist_ok=True)
    Path('render/'+stage+'.json').write_text(json.dumps(midi))

def delay_beat(at):
    return round(at*STEP)

def output_level(x,target):
    return x*(db(target)/max(1.e-7,rms(x)))

def write_preview(name,arr):
    wavfile.write(name,R,normal(arr,.87).astype(F))
