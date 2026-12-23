"""Render both tracks on one timeline, then split at sample 8,640,000."""
from map_ep import *
from mix import mix,Track
from types import SimpleNamespace
from play import clashes
from voices import peq
import subprocess as sp
# level, priority, room, kick duck, low cut, maximum cut, bass body
MIX={
 'kit':(0,1,.06,0,30,0),
 'neuro':(.24,1,.026,.42,26,0,1.0),
 'low':(-3.56,2,.026,.50,26,2.35,2.65),
 'flute':(-3.56,1,.26,.13,142,0),
 'piano':(-6.13,3,.248,.19,95,3.1),
 'haze':(-9.4,4,.36,.29,171,4.1),
 'reflections':(-9.75,3,.32,.16,96,3.6)}
def main():
    if '--mix' not in sys.argv and '--score' not in sys.argv:
        for name in ['breaks','low','halls','signal_path']:
            sp.run([sys.executable,str(HERE/(name+'.py'))],check=True)
    ps=[]
    for name in MIX:
        log,sc=json.loads((BUILD/(name+'.json')).read_text())
        if name=='kit':kicks=sc
        ps.append(SimpleNamespace(name=name,log=log))
    q=clashes(ps,.2)
    print('clashes:',len(q),q[:60],flush=True)
    if '--score' in sys.argv:return
    tracks={}
    for name,cfg in MIX.items():
        a=np.load(BUILD/(name+'.npy'),mmap_mode='c')
        for g,row in enumerate(FORM):
            bar=START[g]; t=round(bar*4*T*S); end=round(START[g+1]*4*T*S)
            new=row[-1]; prev=FORM[g-1][-1] if g else new
            db0=10**(prev/20); db1=10**(new/20)
            n=round(.62*S)
            a[t:t+n]*=np.linspace(db0,db1,n,dtype='f')[:,None]
            a[t+n:end]*=db1
        a[:500]*=np.linspace(0,1,500)[:,None]
        a[356*S:360*S]*=np.linspace(1,0,4*S)[:,None]**.9
        # Weight the second and third partials before setting the bass body.
        if name in ('low','neuro'):
            a=peq(a,123,2.48,2.4 if name=='low' else 5.3).astype('f')
        if name=='neuro':
            a=lp(a,8200,3).astype('f')
        tracks[name]=Track(a,*cfg)
    spans=[(row[0],START[g]*T*4,START[g+1]*T*4) for g,row in enumerate(FORM)]
    mix(tracks,BUILD/'Suite',kicks,-11.32,
        dict(seconds=2.8,size=1.15,lo=258,hi=7730,bass=.83,air=.49,pre=.031,drift=15),
        glue=.12,seconds=360,tail=0,title='LIMINAL / SUBLIMINAL',sections=spans)
if __name__=='__main__':main()
