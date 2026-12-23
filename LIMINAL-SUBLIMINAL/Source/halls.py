from map_ep import *

def keys():
    p=part("piano",7,4,.54)
    for b,g,i,c,r,ns,dr,ba,mel,key,*_ in rows():
        if b>260 or g==0 and i==0:continue
        t=b*4
        if key=='p':
            if g==16 and i<4 and i%2:continue
            chord=([r+12] if r+12<ns[0] else [])+ns
            if not i%2:
                p.chord('concourse',t,chord,6 if b==260 else 4.91,.73,1.07,68,wide=.58,var=1 if g in (8,25) else 0)
                if b<260:
                    p.tune('concourse',at(b,[(7,ns[1]+12,3),(11,ns[3],4)]),.52,.81,.36,ring=.58)
            else:
                p.chord('concourse',t+.77,ns[1:],2.35,.55,.83,34,True,-.19,ring=.34)
                if g in (1,5,8,13,25):p.tune('concourse',at(b,[(10,ns[1],2),(13,ns[2],2.8)]),.61,.77,-.21,ring=.48)
        elif key=='e':
            for a,d in ([(0,6.3),(10,4)] if not i%2 else [(2,4),(7,2.1),(11,3)]):
                p.chord('tine',t+a/4,ns,d/4,.76 if not a else .65,.9,14,pan=-.15,wide=.53,ring=.13)
        elif key=='g':
            for a in ([0,6,10] if not i%2 else [3,7,12]):
                p.chord('clean',t+a/4,ns[1:],.64,.7,1,19,up=a==6,pan=.24,wide=.44,var=int(a==7))
            p.tune('concourse',at(b,[(0,r+12,6),(10,ns[1],3)]),.65,.92,-.28)
        elif key=='x':
            for a in ([6,14] if not i%2 else [2,10,13]):
                p.chord('stab',t+a/4,ns,.33,.79,.84,5,pan=.21 if i%2 else -.2,wide=.44,var=2)
        elif key=='z':
            for a in ([0,7] if not i%2 else [3,10,14]):
                p.tune('fuzz_guitar',at(b,[(a,r+12 if r<33 else r,2.63)]),.71,.81,(-1)**i*.18,var=1)
    save(p)

def ceiling():
    p=part('haze',-6,4)
    for b,g,i,c,r,ns,dr,ba,mel,key,mode,_ in rows():
        if i and FORM[g][1][i-1]==c and i%2:continue
        if b==0 or b>260:continue
        count=2 if i+1<len(FORM[g][1]) and FORM[g][1][i+1]==c and i%2==0 else 1
        d=count*4-.23
        if mode in ('s','p','v'):
            inst='strings' if mode=='s' else 'wide_pad'
            p.chord(inst,b*4,ns,d,.66,1.13,32,wide=.84,var=int(g in [12,8,26]))
            if mode=='v':
                p.chord('halo',b*4+.31,[ns[0]+12,ns[2]+12],d-.34,.42,.77,58,wide=.72)
        else:
            inst='brass' if mode=='b' else 'cable'
            p.chord(inst,b*4,ns[:3],d,.61,.82,27,wide=.75)
            if i%4==0:p.tune('bow',[(b*4,ns[1],d)],.59,.59,.29)
    # Long stereo wash from a reversed piano chord leads through the join.
    for b in [12,28,36,60,76,100,124,132,164,180,196,220,244,260]:
        end=round(b*4*T*S)
        x=note('concourse',64,2.65,.83,0,1)[::-1].copy()
        x*=np.linspace(0,1,len(x))[:,None]**1.1
        p.a[end-len(x):end]+=x*.7
    save(p)

def detail():
    p=part('reflections',9,5,.535)
    for b,g,i,c,r,ns,dr,ba,mel,key,mode,_ in rows():
        if b>=259 or g==0:continue
        if mode in 'psv' and not g in [7,15,25]:
            hh=([3,6,11,14] if i%2 else [0,6,10]) if g in (4,5,9,10,11,12) else ([6,10,14] if i%2 else [])
            ev=[(a,ns[[1,2,3,2][k]]+12,2.4) for k,a in enumerate(hh)]
            p.tune('vibes' if g in [1,3,4,11] else 'blip',at(b,ev),.69,.85,(-1)**i*.41,ring=.48)
        elif g>=17 and g not in (25,26):
            if i in (1,3,5,7):
                for j in [1,2,3]:
                    p.tune('glass',at(b,[(9+1.5*j,ns[4-j]+12,1.1)]),.56,.68,.75-j*.3)
            if i%4==0:p.chord('glass_rim',b*4,[ns[1]+12,ns[2]+12],3.61,.37,.73,30)
    # Escalator motor and soft cassette hiss. Sterile, uneven whirring on the lower floor.
    R=p.R
    for b in range(0,264,4):
        t=tm(16*T+.2);y=R.normal(size=(len(t),2))
        motor=sin(123.47*t+.07*sin(.79*t))+.25*sin(246.94*t)
        x=bp(y,311,1412)*.046+bp(y,3000,10350)*.009+motor[:,None]*.0056
        x*=((.8+.2*sin(.36*t))*ease(t/.2)*ease((t[-1]-t)/.2))[:,None]
        p.put(b*4*T,x,1.7 if b<12 or 100<=b<132 or b>=252 else .48)
    for b in [12,28,52,76,100,116,132,148,164,180,196,220,236,252,260]:
        t=tm(T*(12 if b in [132,220] else 6));u=t[:,None]/t[-1]
        z=R.normal(size=(len(t),2))
        y=(bp(z,480,1900)*(1-u)*2+bp(z,2100,9300)*u)*u**2*ease((1-u)/.068)
        p.put(b*4*T-len(t)/S,y,.18 if b<132 else .24)
        p.put(b*4*T,y[::-1],.106)
    save(p)
if __name__=='__main__':
    from concurrent.futures import ProcessPoolExecutor
    with ProcessPoolExecutor(3) as ex:
        jobs=[ex.submit(f) for f in (keys,ceiling,detail)]
        for j in jobs:j.result()
