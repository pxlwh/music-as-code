import subprocess as sp, numpy as np,json
from pathlib import Path
def run(*args):return sp.check_output(args)
x=np.fromfile('build/master.raw',dtype='f').reshape(-1,2)
print('master',np.max(abs(x)),np.corrcoef(x.T)[0,1])
for ext,img in [('mp3','build/art.jpg'),('flac','release/HALATION-Cover.png')]:
 f='release/HALATION.'+ext
 r=json.loads(run('ffprobe','-v','error','-show_entries','format_tags:stream=codec_name,bits_per_raw_sample,sample_rate,bit_rate','-of','json',f))
 print(r)
 assert run('ffmpeg','-v','error','-i',f,'-map','0:v','-c','copy','-f','image2pipe','-')==Path(img).read_bytes()
 y=np.frombuffer(run('ffmpeg','-v','error','-i',f,'-map','0:a','-f','f32le','-'),dtype='f').reshape(-1,2)
 print('length',len(y)/48000,'peak',np.max(abs(y)),'error',np.max(abs(x-y)),'corr',np.corrcoef(x.ravel()[::5],y.ravel()[::5])[0,1])
 assert y.shape==x.shape and np.isfinite(y).all() and abs(y).max()<1
 if ext=='flac': assert abs(y-x).max()<=1.3e-7
