from light import *
for y in (pad(61),keys(61,1),sub(37,0,0),flare(76,0),bell(76),drum('S'),drum('K'),drum('R')):
 print(y.shape,abs(y).max(),np.mean(y**2)**.5,np.mean(y[:4800]**2)**.5)
