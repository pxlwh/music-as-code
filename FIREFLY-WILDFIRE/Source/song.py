"""Run from any directory. Use --mix to reuse a previous instrumental render."""
from score import *
from play import clashes
from mix import Track, mix
import subprocess as sp
from types import SimpleNamespace
# Relative level, priority, room send, kick ducking, high-pass, maximum cut.
MIX = {
    'drums': ( 0,1,.051,0,29,0),
    'tune':(-2.65,1,.225,.12,149,0),
    'bass':(-2.42,2,.014,.52,26,2.2),
    'keys':(-5.6,3,.235,.17,106,3.2),
    'canopy':(-8.1,4,.335,.28,156,3.9),
    'lights':(-8.0,3,.29,.19,225,3.2),
    'air':(-10,2,.37,.1,29,1.8)}
def main():
    if '--mix' not in sys.argv:
        for file in ['score.py','parts.py','melody.py']:
            sp.run([sys.executable,str(HERE/file)],check=True)
    ps=[];tracks={}
    for name,cfg in MIX.items():
        log,side=json.loads((BUILD/(name+'.json')).read_text())
        if name=='drums':kicks=side
        ps.append(SimpleNamespace(name=name,log=log))
        a=np.load(BUILD/(name+'.npy'),mmap_mode='c')
        # Slow arc into each refrain. Pull back before the last two drops.
        shape=[(0,-3.1),(7,-1.7),(15,-1.1),(16,0),(45,0),(49,-1.7),(55,-1.8),(63,-.4),
               (64,1.05),(79,.65),(93,0),(102,-1.8),(109,-2.1),(113,-2),(119,-.85),
               (120,.08),(133,.1),(137,.64),(151,0),(153,-2.5),(161,-1.8),(167,-.8),
               (168,.28),(182,.55),(184,-2.5),(191,-2.9),(198,-.8),(200,1.6),(215,1.15),
               (216,.52),(223,0),(229,-.74),(234,-2.5),(237,-3.4),(240,-17)]
        for (b0,g0),(b1,g1) in zip(shape,shape[1:]):
            part=a[b0*72000:b1*72000]
            part*=np.linspace(10**(g0/20),10**(g1/20),len(part),dtype='f')[:,None]
        tracks[name]=Track(a,*cfg)
    warnings=clashes(ps,.2)
    print('clashes',len(warnings),warnings[:24],flush=True)
    if '--score' in sys.argv:return
    sections=[(row[0],i*12,(i+1)*12) for i,row in enumerate(FORM)]
    mix(tracks,BUILD/'Suite',kicks,-11.65,
        dict(seconds=2.61,size=.95,bass=.78,air=.52,lo=230,hi=8800,drift=13),
        glue=.1,seconds=360,title='FIREFLY / WILDFIRE',tail=0,sections=sections)
if __name__=='__main__':main()
