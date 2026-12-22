"""Bass and layered industrial kicks. The bottom octave stays in mono."""
from engine import *
from score import song,h,events

def low(at,d,n,initial,bend,v):
    t=time(d*U+.101)
    pitch=initial*exp(t,.073)+.29*exp(t,.045)+bend*ramp((t-d*U+.43)/.45)**2
    f=hz(n)*2**(pitch/12)
    phase=freqphase(f)
    z=sine(phase)+.211*sine(phase*2-.05)+.115*sine(3*phase-.18)
    y=sat(z*1.26)*env(t,.014,.12,.93,.021,d*U-.019)
    add('sub',at,y,.413*v)
    note('Sub',at,d,n,.88*v)
def reese(at,d,n,v,detune,intensity):
    t=time(d*U+.25)
    pitch=detune*exp(t,.091)+.08*sine(t*1.1)
    f=hz(n)*2**(pitch/12.)
    ph=freqphase(f)
    spread=stack(f,[-34,-15,-8,0,8,15,34],.88,rate=2)
    spread+=.47*stack(f,[-22,-5,5,22],.89,pulse=.36)
    spread+=.42*stack(f,[-12,12],.91,rate=3)
    fl=.5+.5*sine(.76*t+.09*at)
    m=chan(sine(ph*2+.167*sine(3*ph+.057*sine(2*ph))*fl))
    x=sat(spread*1.75+m*.82+chan(.49*sine(ph)))
    z=filt(x,450+intensity*1220+fl*475,1.13,1)
    x=filt(x+.43*z,278+intensity*(970+985*fl+1730*exp(t,.09))+290*fl,.97)
    x=bw(sat(x*2.1),97,5500,3)
    a=env(t,.018,.081,.89,.043,d*U)
    add('reese',at,x*a[:,None],.236*v)
    note('Reese',at,d,n+12,v*.85)
def pound(at,d,n,v):
    t=time(d*U+.046)
    f=hz(n)+215*exp(t,.015)+437*exp(t,.0023)+37*exp(t,.052)
    ph=freqphase(f)
    y=sine(ph)+.26*sine(2*ph-.02)+.18*sine(ph*3)
    y+=.31*noise(t,1100,8900)*exp(t,.011)
    z=bw(sat(y*4.3),95,6800)
    z=eq(z,636,6.83,1.2)
    z=bw(sat(z*1.72+.5*y),87,4120)
    x=(.88*sine(ph)+.73*z)*env(t,.00051,.06,.85,.009,d*U-.016)
    add('drive',at,x,.36*v)
    note('Overload',at,d,n,v)
def compose():
    seed(4)
    last=29
    for b,s in enumerate(song):
        at=b*16;p=b//8;j=b%8
        n=h[s][0]
        if b>=126 or b<4 or 56<=b<60:continue
        end={15:13,31:14,47:14,55:12,71:12,79:14,87:11,103:14,119:13}.get(b,16)
        if p in (0,1,7,8,15):
            v={0:.30,1:.58,7:.34,8:.67,15:.56}[p]
            low(at,end,n,last-n,0,v)
            reese(at,end,n,.73*v,last-n,.14)
            if 64<=b<72:
                for i in ([0,3,8] if b>=68 else [0,3]):pound(at+i,1.91,n,.52 if i%4==0 else .32)
        elif p==9 or p==10 and j in [1,3,5,7] or p==6 and j>=4:
            pts=[[0,4,8,12],[0,4,7,10,12],[0,3,6,10,12],[0,4,8,11,14]][j%4]
            if b in [72,76,81]:pts=[0,4,8,12]
            if p==6:pts=[0,6,10]
            pts=[i for i in pts if i<end]+[end]
            for i,dest in zip(pts,pts[1:]):
                d=dest-i
                pound(at+i,d-.04,n,1.04 if i%4==0 else .88)
                reese(at+i+.24,d-.32,n,.69,5 if i%4 else 0,.89)
        else:
            intensity={2:.47,3:.62,4:.87,5:.83,6:.38,10:.92,11:.56,12:.74,13:.92,14:1}[p]
            pts=[[0],[0,10],[0,6,11],[0,12],[0],[0,10,13],[0,6,10],[0,8]][j]
            if p in [2,11] and j in [0,2,4]:pts=[0]
            if p in [5,13,14] and j in [1,3,5]:pts=[0,3,6,10,13]
            pts=[i for i in pts if i<end]+[end]
            for i,z in zip(pts,pts[1:]):
                n0=last-n if not i else 7 if i in (6,13) else 0
                d=z-i-.05
                low(at+i,d,n,n0,-3 if j==7 and z==end else 0,1)
                reese(at+i,d,n,.95,n0,intensity)
        last=n
    flush('sub','reese','drive')
    midifile('pressure')
if __name__=='__main__':compose()
