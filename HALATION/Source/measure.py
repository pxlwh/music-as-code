import glob,numpy as np
for f in sorted(glob.glob('build/*.npy')+glob.glob('build/*.raw')):
 x=np.load(f,mmap_mode='r') if f.endswith('npy') else np.memmap(f,dtype='f',mode='r').reshape(-1,2)
 print(f,round(abs(x).max(),3),round(np.mean(x**2)**.5,3),'  ',' '.join('%3d'%round(np.mean(y*y)**.5*100) for y in np.array_split(x[:round(len(x)*228.57143/234)],20)))
