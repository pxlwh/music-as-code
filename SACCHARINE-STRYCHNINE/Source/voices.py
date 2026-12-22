from timbre import *
# Tiny bells, glass rods, PWM lead, eight detuned oscillators and a pitch-diving metal lead.
@cache(196)
def synth(k,n,touch=0):
 R=rn(n*371+ord(k)+touch*281)
 t=tm(dict(p=1.84,q=1.07,l=1.5,m=2.15,s=1.36,d=1.1,a=.56,r=.74,u=1.8,v=1.9)[k])
 f=hz(n);p=t*f
 if k=='p':
  x=0
  for j,(a,b,c) in enumerate([(1,.97,.548),(2.004,.285,.26),(3.989,.174,.19),(5.41,.085,.14),(7.94,.04,.091)]):
   if f*a<13000:x+=b*(sin(p*a)+.41*sin(p*a*1.002))*np.exp(-t/c)
  x=(x*.71+.15*bp(R.normal(size=len(t)),1750,9100)*np.exp(-t/.009))*clip(t/.0018)
 elif k=='m':
  x=0
  for a,b,c in [(1,.87,.49),(1.012,.41,.61),(1.504,.31,.63),(2.751,.42,.24),(4.204,.28,.226),(6.815,.27,.11),(9.311,.14,.063),(12.53,.128,.13)]:
   x+=sin(p*a+R.random())*b*np.exp(-t/c)
  x=sat(1.5*x+.48*bp(R.normal(size=len(t)),315,5600)*np.exp(-t/.038))*clip(t/.001)
 elif k=='q':
  q=ph(hz(n+[-.17,-2,2.5][touch]*np.exp(-t/.023)+.13*sin(6.1*t)*clip((t-.094)/.116)))
  pulse=saw(q)-saw(q+.32+.091*sin(2.58*t))
  x=fil(.52*pulse+.68*sin(q-.45)+.14*sin(2*q+.05)+.17*sin(q*.5),4320,n=3)
  x+=.145*sin(q*3)*np.exp(-t/.037)
  x=x*clip(t/.004)*(.72+.28*np.exp(-t/.094))
 elif k in 'luv':
  q=ph(hz(n+[-.35,-3.3,1.6][touch]*np.exp(-t/.023)+.084*sin(t*5.8)*clip((t-.09)/.095)))
  x=np.zeros((len(t),2),'f')
  for j,c in enumerate([-.194,-.114,-.056,-.018,.023,.061,.122,.189]):
   z=q*2**(c/12)+R.random()
   y=saw(z)+.34*saw(2*z+.12)
   if k=='v':y=.38*y+.88*sin(z+.52)
   x+=pan(y,(-1)**j*[.92,.71,.56,.28][j//2])*.29
  if k=='l':x+=stereo(.4*sin(q+.5)+.37*saw(q)+.16*saw(.5*q))
  x=fil(sat(x*1.52),{'l':3540,'u':2600,'v':1100}[k],n=3)*clip(t[:,None]/(.052 if k=='v' else .005))
 elif k in 'sd':
  q=ph(hz(n+[8,-8,14][touch]*np.exp(-t/(.052 if k=='s' else .018))+.19*sin(t*12)))
  m=(.24+.16*sin(t*2.47))*sin(2*q)+.13*sin(q*4.014)
  x=stereo(saw(q+m)+.48*saw(2*q+.15*sin(3*q)))
  for i in [1,-1]:x+=pan(.85*saw(q*(1+i*.012)+.168*sin(q*3+.26*i)),.82*i)
  y=sat(x*2.8);v=bp(y,640,1145)+bp(y,1850,2410)*.59
  x=fil(sat(y*.65+2.36*v),3050)+.28*bp(y,2800,5900)
  if k=='d':x=fil(x,1720)+.42*bp(x,1860,2800)
  x*=clip(t[:,None]/.003)*(.68+.32*np.exp(-t[:,None]/.082))
 elif k=='a':
  x=sin(p+.133*sin(2*p)*np.exp(-t/.054))+.18*sin(2.02*p)
  x*=env(t,.003,.108)
 elif k=='r':
  q=p-.18*np.exp(-t/.016)
  x=(.86*sin(q)+.43*sin(q*2+.075*sin(q*3))+.37*saw(q+.43))*env(t,.003,.123)
 return x.astype('f')
@cache(None)
def kick(note,mode):
 # 0 soft pitched kick, 1 euphoric, 2 mill, 3 piston, 4 drill, 5 concrete, 6 steel
 t=tm(.409);a=mode;R=rn(9277+a)
 base=hz(note)
 f=base+([150,180,148,141,244,128,235][a])*np.exp(-t/[.015,.016,.021,.026,.012,.028,.014][a])
 f+=1500*np.exp(-t/.00126)+8*np.exp(-t/.056)
 p=ph(f);g=clip((t-.023)/.037)
 tone=sin(p-.074)
 init=(sin(2*p)+.51*sin(3*p)+.38*sin(5*p))*np.exp(-t/.029)
 knock=sat(2.82*tone+init*.66)+.32*bp(R.normal(size=len(t)),1530,8900)*np.exp(-t/.005)
 if mode<2:
  z=sin(p+.12*sin(2*p))+.44*sin(2*p+.05)+.19*saw(3*p)
  y=sat(z*2.14);y=sat(.67*y+2.64*bp(y,220,734)+.94*bp(y,1060,1530))
  body=.78*tone+(.54 if a==0 else .73)*hp(y,133)
  if not a:body*=np.exp(-t/.173)
 else:
  raw=sin(p+.09*sin(3*p)+.036*sin(p*4.004))+.72*sin(p*2+.18*sin(p))+.19*saw(p*3+.33)
  z=sat(4.6*raw)
  l,h=[(380,695),(201,390),(750,1050),(275,612),(458,800)][a-2]
  mid=bp(z,l,h)*2.67+bp(z,l*2,h*2.48)*1.54
  grit=bp(sat(2.8*mid+.59*z+.75*tone),163,3400)
  if a==4:grit+=bp(sat(4*sin(5*p+.17*sin(8*p))),440,4000)*.56
  if a==5:grit+=.47*bp(sat(2.3*saw(p*2+.3*sin(2*p))),202,1440)
  if a==6:grit+=bp(sat(3*sin(p*3+.21*sin(4*p)*sin(8*t))),520,3730)*.56
  y=sat(1.76*grit+1.14*tone)
  body=.89*tone+.81*hp(y,133)+.23*bp(grit,1410,4990)
  if a==3:body*=.54+.46*clip((t-.082)/.039)
 x=(1-g)*knock+g*body
 x=sat(1.24*x)*clip(t/.00031)*clip((.409-t)/.11)
 return hp(x,25)
@cache(None)
def steel(n):
 t=tm(.69);R=rn(n+415);x=0
 for j,f in enumerate([194,337,473,714,1441,2187,3993,5293]):
  x+=sin(t*f*2**(n/12)+R.random())*np.exp(-t/(.05+.113*R.random()))/(1+j*.33)
 x+=bp(R.normal(size=len(t)),690,9100)*np.exp(-t/.084)*.77
 return pk(bp(sat(x*1.85)*clip(t/.00064),167,8120))
@cache(None)
def sweet(n):
 t=tm(.182)
 q=ph(hz(n+12*(1-np.exp(-t/.026))-28*t*t))
 return pk((sin(q)+.16*sin(2*q))*env(t,.007,.032))
