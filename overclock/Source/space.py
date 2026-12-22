"""Sweep gestures, impacts, heartbeat, reverb and delay returns."""
from score import *
def sweep(pos,direction,du,g):
    t=time(du*U);progress=t/(du*U)
    z=progress if direction else 1-progress
    envs=(z**1.47)*ramp((1-z)/(.059 if direction else .005))
    ns=np.stack([white(t) for i in (0,1)],axis=1)
    y=filt(ns,340*33**z,.96)
    y=bw(y,394)
    y+=filt(ns,240*36**z,3.5,1)*1.5
    y=bw(y,340,15200)
    add('fx',pos,normal(y*envs[:,None],.247)*g)
def hit(pos,g):
    t=time(3.45)
    x=0
    for f in [424,532,728,877,1012,1151]:
        x+=np.sign(sine(f*t+.04*sine(12*t)+rng.random()))
    x=bw(x,4280,15800)
    mid=noise(t,3900,16200)
    y=[]
    for i in [0,1]:
        side=noise(t,4560,16300)
        out=x*.34+mid*.35+side*.77+noise(t,1900,6900)*.26
        y.append(out*(.73*exp(t,.19)+.65*exp(t,.83))*ramp(t/.002))
    cymbal=sat(np.stack(y,1)*.62)*ramp((t[-1]-t)/.32)[:,None]
    add('fx',pos,cymbal,g*.149)
def boom(pos,n,g):
    t=time(2.4)
    f=hz(n)+82*exp(t,.035)+390*exp(t,.003)
    x=bw(sat(1.48*sine(freqphase(f))*exp(t,.48)),26,300)
    add('fx',pos,x*ramp(t/.001)*ramp((t[-1]-t)/.14),g*.38)
def spin(end,du,g,root):
    t=time(du*U);z=t/t[-1]
    pitch=hz(root)*2**(1.975*z**1.68+.049*sine(t*2.38+7.4*t*z))
    x=stack(pitch,[-29,-10,-2,2,10,29],.97)
    x+=.73*stack(pitch,[-17,-4,4,17],.76,pulse=.359,rate=.5)
    trem=sine(t*2/B+3.5*t*z/B)
    y=sat(filt(x,320+4200*z**2+72*trem,1.48)*1.47)
    a=(.87-.17*trem)*ramp((1-z)*62)*z**1.41
    add('fx',end-du,bw(y,213,5100)*a[:,None],.142*g)
def rev(b,du,v):
    t=time(du*U)
    x=0
    for n in voicing(b)[1][1:]:
        f=hz(n)*(1+.0035*sine(t*4.3))
        x=x+stack(f,[-18,-7,0,7,18],.91)
    a=exp(t,du*U*.175)*ramp(t/.03)*ramp((t[-1]-t)/.17)
    x=bw(filt(x,4200*exp(t,.38)+571),285)
    add('fx',b*16-du,(sat(x)*a[:,None])[::-1],.149*v)
def heart(at,g):
    for off,strength,pitch in [(0,1,55),(.164,.59,69)]:
        t=time(.32)
        y=sat(sine(freqphase(pitch+60*exp(t,.018)))+.21*noise(t,128,327))
        y=bw(y,41,264)*ramp(t/.018)*exp(t,.064)*ramp((t[-1]-t)/.037)
        add('fx',at,y,.74*g*strength,0,off)
def swoop(at,duration,n,v):
    t=time(duration*U)
    z=t/t[-1]
    f=hz(n)*2**(1.99*exp(t,.053)-.93*z+.024*sine(8*t))
    x=stack(f,[-19,-6,0,6,19],.86)
    x+=.58*stack(f,[-11,-2,2,11],.91,pulse=.37,rate=2)
    y=filt(sat(x*1.56),490+2240*exp(t,.148),1.83)
    a=env(t,.005,.125,.44,.033,duration*U-.086)
    add('fx',at,bw(y,140,4300)*a[:,None],.27*v)
def run():
    for b,v in [(4,.57),(8,.53),(16,1),(24,.67),(32,.91),(36,.54),(40,.82),(44,.65),(48,.47),(56,.68),(64,.76),(72,1.1),(80,.79),(88,.88),(92,.58),(96,.26),(100,.53),(104,1),(108,.56),(112,.91),(116,.64),(120,.77),(124,.47),(127,.58)]:
        hit(b*16,v)
        sweep(b*16,False,56 if b in [16,48,72,104,127] else 31,v*.69)
    for b,gap,d,n,v in [(4,0,17,47,.61),(8,0,24,42,.66),(16,8,119,42,1),(24,1,20,43,.56),
                   (32,8,54,42,.8),(40,5,24,42,.65),(48,5,51,42,.78),(56,0,29,40,.65),
                   (64,0,57,45,.73),(72,8,120,42,1),(80,0,28,45,.61),(88,8,52,42,.86),
                   (96,6,24,42,.57),(104,8,54,42,1),(112,0,31,45,.6),(120,3,53,42,.84),(127,0,16,47,.47)]:
        end=b*16-gap
        sweep(end-d,True,d,v)
        if b in (8,16,32,48,64,72,88,104,120):spin(end,d,v,n)
        if not gap:rev(b,16,v)
    for b,v in [(48,.67),(96,.45),(127,.40)]:boom(b*16,35,v)
    for off,g in [(0,.90),(8,.92),(16,.91),(24,.92),(31,.91),(38,.9),(44,.88),(49,.86),(54,.82),(58,.8),(62,.72)]:
        heart(96*16+off,g)
    for b,k,d,n,g in [(7,12,4,54,.69),(23,12,4,57,.82),(35,12,4,59,.78),(43,12,4,62,.81),
                     (47,8,5,54,.78),(55,12,4,57,.55),(79,12,4,57,.76),(91,12,4,59,.9),
                     (111,12,4,57,.87),(119,11,4.88,54,.9)]:
        swoop(b*16+k,d,n,g)
    flush('fx')
    print('sends',flush=True)
    vox=load('lyrics')+load('speech')*.73
    y=ping(vox,B*.75,.206)+room(vox,1.7,.031,265,5350)*.213
    melody=load('lead')+load('answers')*.88
    y+=ping(melody,B*.75,.208)+room(melody,1.79,.031,383,6510)*.172
    y+=ping(load('pulse')+.68*load('acid'),B*.75,.248)
    y+=room(load('saws')*.68+load('pad')+load('keys')+.63*load('pulse'),2.68,.022,266,5870)*.237
    y+=room(load('fx')+.9*load('acid')+.51*load('tail'),1.63,.019,413,5570)*.167
    save('returns',y)
    save('stairwell',room(load('kit')+.35*load('kick')+.61*load('tops'),.81,.013,428,7200)*.144)
if __name__=='__main__':seed(5);run()
