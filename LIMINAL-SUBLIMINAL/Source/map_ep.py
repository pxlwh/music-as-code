"""The two sides share one clock. All pattern offsets are sixteenths."""
import sys,json
from pathlib import Path
import numpy as np
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parents[1]/'engine'))
from play import Part
from voices import S, bp, lp, ease, tm, sin, phase
from bank import note
import kit, pattern
BPM=176
T=60/BPM
U=T/4
BUILD=HERE/'build'
BUILD.mkdir(exist_ok=True)
# Chord symbols describe a root and the right hand. H is B7, X is Bb.
CH={'C':(36,[52,55,59,62]),'G':(31,[50,55,59,64]),'E':(28,[52,55,59,62]),
    'D':(38,[50,54,57,64]),'A':(33,[48,55,60,64]),'H':(35,[51,54,57,63]),
    'F':(29,[53,57,60,65]),'X':(34,[53,58,62,65]),'B':(35,[54,59,62,66])}
A='CCGGEEDD'; B='AACCGGHH'; C='EEBBCCDD'; Z='EEEEFFEE'; X='EEGGFFHH'; Y='EEEXEEFF'
# Title, bars, drum take, bass sequence, main phrase, comping, air, mix trim.
FORM=[
 ('You are here','CCGG','-','-','sign','p','v',-2),
 ('Skylight',A,'f','-','a','p','p',-1.5),
 ('Fountain',A,'l','o','a','e','p',-.7),
 ('Postcard',B,'l','o','b','g','s',0),
 ('Glass lift',C,'j','s','c','e','v',0),
 ('Escalators',A,'j','s','high','p','s',.45),
 ('Moving walk',B,'k','o','b','g','p',.2),
 ('Photobooth',C,'h','p','c','p','v',-1.15),
 ('Vanishing',A,'-','-','box','p','s',-2.4),
 ('Daylight',B,'r','p','rise','g','p',-.65),
 ('Familiar',A,'j','o','high','e','s',.72),
 ('Home video',C,'k','s','wide','g','p',.45),
 ('Late summer',B,'j','s','rise','e','s',.75),
 ('Closing time',A,'l','o','a','p','v',-.24),
 ('Empty lot',C,'h','p','box','g','p',-1.25),
 ('Blue hour',A,'f','-','sign','p','v',-1.8),
 ('Exit','EEEEFFHH','r','warn','gate','p','d',-1),
 ('Subliminal',Z,'n','call','teeth','x','b',.44),
 ('Rolling shutter',Y,'y','roll','clip','z','d',.64),
 ('Pressure',X,'n','bite','shadow','x','s',.82),
 ('Cut glass',Z,'z','tear','teeth','z','d',.65),
 ('Back corridor',C,'h','warn','ghost','e','d',-.95),
 ('Relay',X,'r','bite','shadow','x','b',-.1),
 ('Phantom floor',Y,'y','tear','clip','z','d',.83),
 ('Downshaft',Z,'n','roll','teeth','x','b',.81),
 ('Flashback',A,'-','-','box','p','v',-2.65),
 ('Fluorescent',C,'f','p','ghost','p','s',-1.46),
 ('Override',X,'r','warn','shadow','z','b',-.26),
 ('Black light',Z,'z','call','teeth','x','d',1.33),
 ('Impossible room',Y,'y','roll','clip','z','b',1.25),
 ('After hours',X,'z','tear','shadow','x','s',1.12),
 ('Blackout',C,'n','bite','wide','e','b',.45),
 ('Recall','EEGGFFEE','h','warn','gate','p','d',-1.18),
 ('Directory','EEEE','-','-','end','p','v',-2.6)]
START=np.cumsum([0]+[len(q[1]) for q in FORM]).tolist()
assert START[17]==132 and START[-1]==264
CUT={11:13,27:14,51:10,59:8,75:10,91:14,99:10,115:10,131:10,147:11,
     163:8,179:10,195:9,219:9,235:13,243:9,251:9,257:12,258:0,259:0}
def rows():
    for g,(_,ch,*styles) in enumerate(FORM):
        for i,c in enumerate(ch):
            b=START[g]+i
            yield b,g,i,c,*CH[c],*styles
def part(n,lean=0,loose=3,swing=.52):
    return Part(BPM,264*4,n,lean,loose,swing)
def at(b,line,octave=0):
    return [(b*4+t/4,m+octave,l/4) for t,m,l in line]
def save(p,kicks=None):
    np.save(BUILD/(p.name+'.npy'),p.a)
    (BUILD/(p.name+'.json')).write_text(json.dumps([p.log,kicks or []]))
    print(p.name,len(p.log),round(float(abs(p.a).max()),3),flush=True)

