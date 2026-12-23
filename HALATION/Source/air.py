from beat import *
def night():
 R=rng(7428999);street=np.zeros((N,2),'f')
 for j in range(0,N,10*S):
  n=min(N-j,10*S);t=np.arange(n)/S;z=R.normal(size=(n,2))
  y=bp(z,124,390)*.109+bp(z,381,1810)*.045+bp(z,2700,8900)*.015
  street[j:j+n]=y*(.77+.23*sn(.52*t))[:,None]
 for i in range(3100):
  j=R.uniform(0,2556);f=R.uniform(888,6930);t=time(.066)
  x=(sn(f*t-f*.00034*np.exp(-t/.005))*.73+R.normal(size=len(t))*.31)*strike(t,.00071,R.uniform(.001,.009))
  put(street,j,x,R.random()**4*.036,R.uniform(-1,1))
 for i,bar in enumerate([.43,7,15.9,31.7,47.8,64.2,71,75.8,81,87.82,96,112.1,127.9,143.8,150.5,154.5,159]):
  t=time(R.uniform(4.7,8));t-=t[-1]/2
  travel=(-1)**i*np.tanh(t*1.67);env=np.exp(-abs(t)*1.13);z=R.normal(size=len(t))
  y=(bp(z,384,1500)*.28+bp(z,1700,7370)*.137+bp(z,94,339)*1.23)*env
  y+=.041*sn(ph(207-31*travel))*env
  x=y[:,None]*np.stack([1-.69*travel,1+.69*travel],1)
  put(street,bar*16+t[0]*S/u,x,.83 if i%3 else .63)
 np.save('build/street',street)
if __name__=='__main__':night()
