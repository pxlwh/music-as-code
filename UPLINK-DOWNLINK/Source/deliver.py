from pathlib import Path
import subprocess as sp
from concurrent.futures import ThreadPoolExecutor
from score import plans
S=48000
duration=round(sum(7680/b for b,_ in plans())*S)
boundary=round(sum(7680/b for b,_ in plans()[:4])*S)
root=Path('release');root.mkdir(exist_ok=True)
album='UPLINK / DOWNLINK'
names=['UPLINK','DOWNLINK','UPLINK-DOWNLINK']
assert Path('build/master.raw').stat().st_size==duration*8
Path('build/chapters.txt').write_text(f""";FFMETADATA1
[CHAPTER]
TIMEBASE=1/48000
START=0
END={boundary}
title=UPLINK
[CHAPTER]
TIMEBASE=1/48000
START={boundary}
END={duration}
title=DOWNLINK
""")
def export(k):
 i=k%3;flac=k>2;name=names[i]
 audio=['-c:a','flac','-compression_level','6','-sample_fmt','s32'] if flac else ['-c:a','libmp3lame','-b:a','320k','-id3v2_version','3']
 out=root/(name+('.flac' if flac else '.mp3'))
 args=['ffmpeg','-y','-loglevel','error','-f','f32le','-ar','48000','-ac','2','-i','build/master.raw','-i','build/cover.png' if flac else 'build/cover.jpg']
 if i==2:args+=['-i','build/chapters.txt','-map_chapters','2']
 args+=['-map','0:a','-map','1:v','-c:v','copy','-disposition:v','attached_pic','-metadata:s:v','title=Album cover','-metadata:s:v','comment=Cover (front)']
 if i!=2:
  args+=['-metadata',f'track={i+1}/2','-af',('atrim=end_sample='+str(boundary) if i==0 else 'atrim=start_sample='+str(boundary)+',asetpts=PTS-STARTPTS')]
 args+=['-metadata','title='+(name if i!=2 else album),'-metadata','album='+album,'-fflags','+bitexact','-metadata','genre='+['Trance / Atmospheric Jungle','Liquid Drum & Bass / IDM','Electronic'][i]]
 sp.run(args+audio+[str(out)],check=True)
 print(out, out.stat().st_size,flush=True)
if __name__=='__main__':
 with ThreadPoolExecutor(3) as pool:list(pool.map(export,[2,0,1,3,4]))
