import numpy as np,subprocess as sp,json,sys
from deliver import boundary,duration,root,names,S
from concurrent.futures import ThreadPoolExecutor
x=np.memmap('build/master.raw','f','r').reshape(-1,2)
assert np.isfinite(x).all()
for start,end in [(0,boundary),(boundary,duration)]:
 z=x[start:end];print('Peak',abs(z).max(),'RMS',np.mean(z*z)**.5)
 levels=np.array([np.mean(z[j:j+S]**2)**.5 for j in range(0,len(z)-S,S)])
 print('RMS percentiles',np.percentile(levels,[0,5,50,90,100]))
 print('Quiet seconds',np.where(levels<.025)[0])
print('Boundary',x[boundary-2:boundary+2])
def verify(args):
 i,ext=args
 path=root/(names[i]+'.'+ext)
 meta=json.loads(sp.check_output(['ffprobe','-loglevel','error','-of','json','-show_streams','-show_format','-show_chapters',str(path)]))
 assert any(v['disposition']['attached_pic'] for v in meta['streams'])
 if i==2:assert len(meta['chapters'])==2
 p=sp.Popen(['ffmpeg','-loglevel','error','-i',str(path),'-map','0:a','-f','f32le','pipe:1'],stdout=sp.PIPE)
 n=0;pk=0;maxerr=0;energy=0;start=boundary if i==1 else 0
 while True:
  buf=p.stdout.read(8*480000)
  if not buf:break
  z=np.frombuffer(buf,np.float32).reshape(-1,2)
  assert np.isfinite(z).all()
  # Some MP3 decoders discard at most one frame of terminal padding.
  # Verify the 20 trailing samples separately if they appear after part II.
  left=duration-start-n
  if len(z)>left:
   assert i==1 and ext=='mp3' and len(z)-left==20 and abs(z[left:]).max()<1e-6
   print('Terminal padding verified',len(z)-left,flush=True)
   z=z[:left]
   if not len(z): continue
  err=z-x[start+n:start+n+len(z)];maxerr=max(abs(err).max(),maxerr);energy+=float(np.mean(err**2))*len(err)
  n+=len(z);pk=max(pk,abs(z).max())
 assert p.wait()==0
 print(path,n,n/S,'peak',pk,'maxerr',maxerr,'rmserr',(energy/n)**.5,flush=True)
 assert n==[boundary,duration-boundary,duration][i]
 assert pk<1.0
 if ext=='flac':assert maxerr<.000001
 else:assert (energy/n)**.5<.04
with ThreadPoolExecutor(3) as pool:list(pool.map(verify,[(2,'mp3'),(0,'mp3'),(1,'mp3'),(0,'flac'),(1,'flac')]))
