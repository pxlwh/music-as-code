"""Original spoken parts and the formant envelope of the singing robot."""
from score import *
import subprocess as sp,tempfile

@lru_cache(None)
def say(text):
    with tempfile.TemporaryDirectory() as d:
        path=Path(d)/'line.txt'
        path.write_text(text)
        x=np.frombuffer(sp.check_output(['ffmpeg','-loglevel','error','-f','lavfi','-i',
          f'flite=textfile={path}:voice=slt','-ar',str(R),'-ac','1','-f','f32le','-']),dtype='<f4')
    nz=np.where(abs(x)>np.max(abs(x))*.011)[0]
    x=bw(x[max(0,nz[0]-490):nz[-1]+780],102,7700)
    x=x/(.086+follow(abs(x),.0035,.048))
    return normal(fade(x,.003,.014))

def talk(at,words,rate=1,g=1,span=0,pan=0):
    x=say(words)
    k=max(rate,len(x)/STEP/span) if span else rate
    y=warp(x,np.arange(0,len(x)-1,k))
    y=sat(eq(y,3300,-1.9)*1.75)
    y=output_level(y,-14.2)*g
    add('speech',at,fade(y),1,pan)
    print('bar %5.2f  %s  (%.2fs)'%(at/16,words,len(y)/R))

def sing(at,word,nn,d,v=1,into=0,harm=0):
    x=say(word+'.')
    t=time(d*U)
    pitch=hz(nn)*2**((into*exp(t,.037)+.14*sine(t*5.55)*ramp((t-.098)/.085))/12)
    # Coherent oscillators for the voiced part of a syllable. Pass the
    # unvoiced consonants through a second, noise-driven carrier.
    carrier=stack(pitch,[-12,0,12],.94,focus=2.9)+.59*stack(pitch,[-8,8],.92,pulse=.48)
    if harm: carrier+=.53*stack(pitch*2**(harm/12),[-9,0,9],.88)
    carrier+=chan(.051*white(t))
    opt=dict(fs=R,nperseg=1536,noverlap=1344,nfft=2048)
    f,sec,s=signal.stft(x,**opt)
    m=ndimage.gaussian_filter1d(abs(s)**2,5.82,axis=0)
    m=ndimage.gaussian_filter1d(m,1.36,axis=1)
    out=[]
    for ch in range(2):
        _,dt,h=signal.stft(carrier[:,ch],**opt)
        # Hold the vowel, keep the initial and final consonants short.
        beg=min(.076,sec[-1]*.23,dt[-1]*.23)
        end=min(.123,sec[-1]*.33,dt[-1]*.34)
        idx=curve(dt,0,0,beg,beg,dt[-1]-end,sec[-1]-end,dt[-1],sec[-1])
        amp=warp(m.T,idx/sec[1]).T
        c=ndimage.gaussian_filter1d(abs(h)**2,6.7,axis=0)
        h*=np.sqrt(amp/(c+1.7e-7))
        _,z=signal.istft(h,**opt)
        out.append(z[:len(t)])
    y=np.column_stack(out)
    consonant=bw(warp(x,np.arange(len(t))*len(x)/len(t)),2850,7250)
    y+=chan(consonant*.73)
    y=eq(bw(y,138,7200),2050,1.85)
    y=output_level(sat(y*3.46),-15.2)
    add('lyrics',at,fade(y,.007,.018),v)
    note('Vocoder',at,d,nn,.87*v)
    if harm:note('Vocoder',at,d,nn+harm,.54*v)
def robot():
    talk(6,"You can't just overclock a human heart.",1.018)
    talk(15*16+8.28,'Watch me.',1.115,1.14,6.98)
    talk(31*16+8.4,'Faster!',1.13,1.02,6.76)
    talk(39*16+10.4,'Go!',1.07,.91,4.8)
    talk(71*16+8.2,'Overclock!',1.035,1.16,7.3)
    talk(87*16+8.4,'Uh oh.',1.096,1.01,6.72)
    talk(96*16+2,'Warning.',.98,1.05)
    talk(96*16+12,'Heart rate critical.',1.015,1.02)
    talk(98*16+3,"Do you want to stop?",1.018,1.02)
    talk(103*16+8.19,'Hell no!',1.127,1.12,7.31)
    talk(125*16+1,'Can we do that again?',1.076,.90)
    # Each pair of bars gets a line of its own.
    lines=[
      [(0,'my',59,3.7),(4,'heart',62,5.6),(10,'is',61,2.6),(13,'on',59,3.15),(16,'fire',66,10)],
      [(0,'the',59,1.94),(2,'lights',62,5.8),(8,'go',64,4.53),(14,'out',66,10)],
      [(0,'turn',66,3.7),(4,'up',64,3.32),(8,'the',62,2),(10,'base',66,5.95),(16,'and',64,4.8)],
      [(0,'drown',61,6.8),(7,'me',59,4.67),(12,'out',57,10)],
      [(0,'one',59,4),(4,'more',64,6),(10,'beat',62,5.7),(16,'now',59,9.5)],
      [(0,"don't",62,5.91),(6,'let',64,5.16),(12,'go',66,11)],
      [(0,'I',59,3.52),(4,'want',62,4),(8,'to',64,2.58),(11,'know',66,6.71)],
      [(0,'how',64,3.82),(4,'fast',69,5.8),(10,'we',66,3.33),(14,'can',64,3.74),(18,'go',61,10.5)]]
    for k,line in enumerate(lines):
        pr=line[0][2]-1
        for i,w,n,d in line:
            v=.84 if w in ['is','the','to','and'] else 1
            sing((48+2*k)*16+i,w,n,d,v,np.clip(pr-n,-3,2)*.76,-3 if k in [4,6] and d>6 else -5 if k==5 and d>7 else 0)
            pr=n
    for b,q,n in [(34,12,59),(35,6,59),(35,8,62),(35,10,66),(42,14,62),(43,4,66),(43,8,62),(43,10+2/3,57),
                  (67,12,59),(68,0,59),(69,0,59),(69,4,62),(70,0,64),(70,4,64),(70,8,66),
                  (91,6,59),(91,8,62),(91,10,66)]:
        sing(b*16+q,'go',n,1.88 if b<64 or b>=88 else 3.2,.87 if b<64 or b>=88 else .72,-1.26)
    flush('speech','lyrics')
    midifile('voice')
if __name__=='__main__':seed(4);robot()
