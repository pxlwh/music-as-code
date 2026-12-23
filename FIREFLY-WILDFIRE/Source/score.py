"""FIREFLY / WILDFIRE. One timeline, 30 eight-bar phrases, 160 bpm."""
from pathlib import Path
import sys, json
import numpy as np
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "engine"))
import kit, pattern
from play import Part
from voices import S, bp, ease, tm, sin
from bank import note
BPM, T, BARS = 160, .375, 240
BUILD = HERE / 'build'
BUILD.mkdir(exist_ok=True)

# Each character in the harmony is a bar. The last columns cue the players.
# name, chords, drum figure, bass, tune, keys, air, lights
FORM = [
 ('Firefly','EEBBGGFF','.', '.', 'sparks','h','w','c'),
 ('Lanterns','EEBBGGFF','t','p','whistle','h','w','m'),
 ('Along the ditch','EEBBGGFF','l','f','whistle','e','w','h'),
 ('Skip','CCGGEEDD','j','f','skip','e','s','m'),
 ('Reeds','EEBBGGFF','l','s','call','h','w','m'),
 ('Under leaves','GGBBEEFF','j','f','cross','e','w','h'),
 ('Pool','CCGGEEDD','h','p','still','p','s','c'),
 ('Spiral','EEBBGGFF','t','p','sparks','h','w','a'),
 ('Wings','EEBBGGFF','j','s','call','e','s','h'),
 ('Return','CCGGEEDD','b','f','skip','h','w','m'),
 ('Orchard','GGBBEEFF','j','s','cross','e','s','a'),
 ('Catch','EEBBGGFF','b','f','whistle','h','w','m'),
 ('Dusk','CCGGEEDD','l','p','still','p','s','c'),
 ('Afterimage','EEBBGGFF','t','p','sparks','h','w','h'),
 ('One match','GGGGEEDD','r','r','match','p','b','c'),
 ('Wildfire','GGEECCDD','x','r','ember','x','b','a'),
 ('Headwind','GGEECCDD','y','u','rush','x','s','d'),
 ('Crown','EEFFGGGG','x','r','crown','e','s','a'),
 ('Scatter','CCGGEEDD','z','u','cut','x','b','d'),
 ('Ash','GGEECCDD','h','r','still2','p','b','c'),
 ('Updraft','EEFFGGDD','r','p','lift','h','s','a'),
 ('Firebreak','GGEECCDD','y','u','rush','x','b','d'),
 ('Leap','EEFFGGGG','z','r','crown','x','s','a'),
 ('Eye','CCGGEEDD','.','.','still','p','s','c'),
 ('Rekindle','GGEECCDD','r','r','ember','h','b','h'),
 ('Flashover','EEFFGGGG','x','u','crown','x','s','a'),
 ('Blowback','GGEECCDD','z','u','rush','x','b','d'),
 ('Two lights','EEBBGGFF','y','r','call2','e','s','a'),
 ('Starfall','CCGGEEDD','b','s','skip','h','s','m'),
 ('Cinders','EEBBGGGG','t','p','out','p','w','c')]
# End the rhythm early in selected bars. Sustaining instruments still sound.
STOP={15:12,31:14,47:10,63:8,79:13,95:10,103:12,111:10,119:11,135:13,
      151:8,167:10,183:8,199:8,215:12,223:10,231:9,235:8,236:0,237:0,238:0,239:0}
def player(name,lean=0,loose=3,swing=.526):
    return Part(BPM,BARS*4,name,lean=lean,loose=loose,swing=swing)

def save(p,kicks=None):
    np.save(BUILD/(p.name+'.npy'),p.a)
    (BUILD/(p.name+'.json')).write_text(json.dumps([p.log,kicks or []]))
    print(p.name, len(p.log), round(float(abs(p.a).max()),3),flush=True)

def drums():
    p=player('drums',0,1.1,.538)
    R=p.R
    kicks=[]
    # Change break kit and slicing, with the room mics alone for the pickups.
    recipes={'t':(4,.23,.9,2),'r':(3,.57,.64,1),'l':(1,.13,.91,2),
             'j':(0,.32,.76,2),'b':(1,.55,.71,1),'x':(0,.56,.79,1),
             'y':(1,.79,.55,1),'z':(0,.98,.39,1),'h':(5,.28,.75,2)}
    for group,(_,_,mode,*_) in enumerate(FORM):
        if mode=='.':continue
        k,w,h,grid=recipes[mode]
        cuts=pattern.breaks(k,seed=100+group,form='ab',bars=4,wild=w,hold=h,step=grid)
        for i in range(8):
            b=8*group+i
            end=STOP.get(b,16)
            if not end: continue
            fire=b>=120
            busy=mode in 'xyz'
            def hit(a,name,g,pan=0,delay=0):
                if a>=end:return
                sec=max(0,p.when(4*b+a/4)+delay)
                p.put(sec,kit.hit(name,int(R.integers(4))),g*R.uniform(.94,1.04),pan)
                if name.startswith('kick'):kicks.append((sec,min(1,g*1.15)))
            if i==0 and group in [2,4,6,8,10,12,15,17,19,21,22,25,27,28]:
                hit(0,'crash',.41 if fire else .28,.31)
            if mode=='t' and i<2 and group!=29:
                for a in (2,6,10,14):hit(a,'hat',.15,-.3)
                continue
            level={'t':.31,'l':.235,'j':.395,'b':.47,'h':.27,'x':.5,'y':.585,'z':.72,'r':.36}[mode]
            if mode=='r':level*=.28+.106*i
            if mode=='t' and group==29:level*=.84-.14*i
            for a,d,v in cuts(i):
                if a>=end:continue
                d=min(d,end-a) if end<16 else d
                pitch=v['pitch'] + (2 if mode=='z' and i%2 and a>=8 else 0)
                x=kit.chop(v['chop'],v['index'],d*T/4,pitch,v['rev'])
                p.put(b*4*T+a*T/4,x,v['v']*level,v.get('pan',0))
            if mode in 'th' or mode=='r' and i<4:
                if mode!='t' or i>=4:
                    for a in ([0,10] if i%2==0 else [0,7,13]):hit(a,'kick2',.71 if not a else .51)
                hit(8 if mode!='t' else 4,'rim',.39,.16)
                if mode=='t':hit(12,'rim',.29,.16)
                for a in (2,6,9,14):hit(a,'shaker',.117,-.38)
                continue
            kicks1=[[0,10],[0,7,10],[0,10,13],[0,3,10]][i%4]
            if mode in 'yz':kicks1=[[0,6,10],[0,3,10,13],[0,7,10],[0,3,9]][i%4]
            for a in kicks1:hit(a,'kick',(.98 if busy else .87)* (1 if not a else .86 if a==10 else .69))
            snares=[4,11,14] if mode in 'byz' and i in [1,5,7] else [4,12]
            for a in snares:
                hit(a,'snare' if busy else 'snare2',(.74 if busy else .69) if a!=14 else .47,-.04,.001)
                if mode in 'jxyr' or i%4==3:hit(a,'clap',.2,.28,.006)
            for a in range(0,end,2):
                if a not in snares:hit(a,'ride' if mode in 'jx' else 'hat',.135 if a%4 else .096,-.37)
                if (a+2*i)%8==6:hit(a,'open',.181,.32,.002)
                if mode in 'jbxy' and a%4==2:hit(a+1,'shaker',.117,.43)
            if mode=='r':
                for a in np.arange(0,end,[2,1,1,.5][i-4]):
                    hit(a,'ghost',(.09+.046*(i-4))*(1+.2*sin(a/7)),.18)
            if i in (3,7) and mode!='r':
                count=6 if busy else 3
                for j in range(count):
                    hit(end-2+2*j/count,'tom' if j%3==2 else 'ghost',.15+.026*j,.4-.8*j/count)
    save(p,kicks)
if __name__=='__main__':drums()
