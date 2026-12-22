"""Build two dry funk breaks at lower tempo, then slice the room recordings."""
from engine import *

def jacket(layer,hard):
    # Close mic on a damped kick
    t=time(.49)
    f=(57 if layer==0 else 66)+104*exp(t,.017)+35*exp(t,.079)+398*exp(t,.0022)
    p=freqphase(f*rng.uniform(.984,1.017))
    y=(sine(p)+.27*sine(1.77*p)*exp(t,.043)+.22*sine(2.04*p)*exp(t,.106))*exp(t,.102)
    y+=noise(t,300,1260)*.235*exp(t,.023)+noise(t,1480,6370)*.24*exp(t,.009)
    y+=.26*sine(176*t+.04)*exp(t,.048)
    return fade(bw(sat(y*1.85),33,9800),.00047,.022)

def shell(layer,hard):
    t=time(.60)
    f=(159 if layer==0 else 213)*rng.uniform(.978,1.025)*(.925+.075*hard)
    ph=freqphase(f*(1+.43*exp(t,.019)+1.64*exp(t,.00165)))
    drum=(sine(ph-.097)*exp(t,.071)+.43*sine(ph*1.55)*exp(t,.050)+.30*sine(ph*2.14)*exp(t,.091))
    drum+=.18*sine(ph*3.22)*exp(t,.074)+.19*sine(ph*4.33)*exp(t,.055)
    # Snare wires rattle twice as the head rebounds
    fuzz=noise(t,820,10500)
    wires=.43*fuzz+.47*noise(t,1280,4450)+.21*noise(t,4550,10400)
    wires*=.68+.32*np.square(sine(ph-.12))
    a=exp(t,.092 if layer==0 else .061)*ramp(t/.002)+.53*exp(abs(t-.019),.008)+.39*exp(abs(t-.042),.013)
    crack=.78*noise(t,530,9200)*exp(t,.009)+.47*noise(t,1050,3500)*exp(t,.029)
    knock=1.17*sine(ph*.997)*exp(t,.037)+.46*sine(ph*2.41)*exp(t,.027)+.46*noise(t,775,1740)*exp(t,.022)
    y=1.07*drum+.72*knock+wires*a*(.80+.13*hard)+crack*.96
    return fade(bw(sat(1.33*y),107,13320),.00020,.034)

def metal(layer,accent):
    t=time(.71 if accent!=2 else 1.85)
    # Clusters of inharmonic modes, then a short stick transient
    freqs=[3321,4620,5894,7080,7810,9444,10396,11442,12534]
    c=0
    for f in freqs:
        ph=f*rng.uniform(.993,1.007)*t
        c+=sine(ph+.043*sine(190*t)+rng.random())
    c*=.094
    d=[.059,.17,.47][accent]
    lower=1920 if accent==2 else (3450 if layer==0 else 4370)
    y=(.86*noise(t,lower,14100)+.39*noise(t,7400,15530)+c)*exp(t,d)
    y+=.62*noise(t,2200,9400)*exp(t,.022)
    if layer==0:
        y+=.27*sine(t*2319+.036*sine(379*t))*exp(t,.138)+.21*sine(t*3590)*exp(t,.136)
    return fade(sat(.94*y),.00067,.045)

def tom(n):
    t=time(.41)
    p=freqphase(hz(n)*(1+.35*exp(t,.021)+.088*exp(t,.11)))
    y=sine(p)+.44*sine(1.62*p)+.21*sine(p*2.22)
    y=y*exp(t,.085)+.41*noise(t,530,5900)*exp(t,.011)
    return fade(sat(y*1.39),.00043,.04)

def source(layer):
    # 137 and 158 BPM. There is a two-bar run-in on the tape.
    samples=R*15/(137 if layer==0 else 158)
    buffer=np.zeros((round(samples*136),2),F)
    def mic(y,pos,v,p=0,off=0):
        start=round(pos*samples+off*R)
        buffer[start:start+len(y)]+=chan(y,p)*v
    for b in range(6):
        for i in range(16):
            at=b*16+i
            if i in [0,2,10] or (i==11 and b%2==1):
                mic(jacket(layer,1),at,1.06 if i in (0,10) else .82,0,.001)
            if i in [4,12,7,9,15]:
                v=1. if i in [4,12] else (.32 if i==9 else .49)
                mic(shell(layer,v),at,v,.045,rng.uniform(.0005,.0021))
            if i%2==0:
                op=(2 if i==0 and b in [1,4] else 1 if i in [2,6,14] else 0)
                v=(.66 if op==2 else .407 if i%4==2 else .32)*rng.uniform(.91,1.07)
                mic(metal(layer,op),at,v,-.16 if not layer else .16,rng.uniform(.0001,.0046))
            elif layer and i%4==1:
                mic(metal(layer,0),at,.133,.16,.005)
    for i,n in enumerate([51,47,43,40]):
        mic(tom(n),96+i*3,.94,.22*(i-1.5),.0004)
    mic(metal(0,2),108,.73,.25)
    mic(shell(layer,1),112,1,-.04,.001)
    mic(jacket(layer,1),116,1.12,0,.001)
    # A shared room and compressor leave audible tails inside the chopped slices.
    wet=room(buffer,.57,.006,157,9700)
    y=buffer+.196*wet
    y=eq(y,488,-2.1,1.04)
    y=eq(y,3650,1.65)
    y=bw(y,35,11850 if layer else 9980,3)
    v=ndimage.maximum_filter1d(np.max(np.abs(y),axis=1),round(.022*R))
    gain=follow(np.minimum(1.51,(.49/(v+.001))**.59),.006,.106)
    y=sat(1.41*y*gain[:,None])
    return y,samples

# Each letter points at a position on one of the two tapes.
# A new letter retriggers. Dots let the sample play. A dash cuts it short.
clips={'K':(36,0),'k':(36,2),'B':(36,10),'S':(38,4),'s':(40,12),
       'g':(38,7),'j':(38,9),'r':(38,15),'h':(42,8),'H':(46,6),'o':(46,14),
       'a':(50,96),'b':(47,99),'c':(45,102),'d':(41,105),'C':(49,108),'X':(40,112),'Q':(36,116)}
scpoints=[]
def sliceIt(alltapes,at,code,length,layer=0,pitch=0.,v=1.,pan=0.,mode=''):
    tape,unit=alltapes[layer]
    midi_num,index=clips[code]
    if index<16:
        # Select a take of the same hit. Downbeat K can include a crash.
        options=[4] if code=='K' and at%128==0 else [2,3,5]
        index+=16*rng.choice(options)
    t=time(length*U+.001)
    target=t/U
    semis=pitch
    if mode=='brake':semis=pitch-16*ramp(t/t[-1])**1.73
    speed=2**(semis/12)
    if mode=='reverse':
        positions=index+np.maximum((.93-target/length)*min(1.42,length),.005)
    elif mode=='brake':
        positions=index+np.cumsum(speed)/(U*R)
    else:positions=index+target*speed
    y=warp(tape,positions*unit)
    if mode=='crush':
        y=np.round(y[4*(np.arange(len(y))//4)]*25)/25
        y=bw(y,180,11300)
    y=fade(y,.00039,min(.005,length*U*.16))
    if mode=='reverse':v*=.82
    add('break',at,y,v,pan)
    if code in 'SsX' and length>=.95 and mode not in ('reverse','brake'):
        add('shell',at,ring,v*.42,pan*.6)
    note('Breaks',at,min(length,.93),midi_num,v*({'g':.42,'j':.28,'r':.48,'h':.65,'H':.75,'k':.85}.get(code,1)))
    if code in 'KkQB' and mode!='reverse' and length>.4 and at>=16*16 and at<124*16:
        scpoints.append((at,v))
        add('knock',at,knock,(.62 if code=='k' else .84)*v)
def knockLayer():
    t=time(.198)
    ph=freqphase(51+191*exp(t,.012)+420*exp(t,.0018)+18*exp(t,.041))
    y=(sine(ph)+.18*sine(2*ph))*exp(t,.092)
    return fade(sat(1.67*y),.00042,.041)
knock=knockLayer()
def rim():
    t=time(.31)
    ph=freqphase(209+94*exp(t,.007)+463*exp(t,.0014))
    y=(sine(ph)+.46*sine(1.76*ph))*exp(t,.044)
    n=noise(t,760,8100)*.75*exp(t,.065)+noise(t,1980,12100)*.76*exp(t,.021)
    return fade(bw(sat(1.74*y+n),111,12700),.00027,.018)
ring=rim()
main=[
'K.k. S.Hg hjB. s.og','K.k. S.Hg B.jk s.Hj','K.hg S.K. o.gB sHjg','K.k. S.Hg hB.s .gok',
'K.Hg S..r k.B. s.Kg','K.k. S.hg HjB. S.hg','K.hg S.hj B.Ks gBr.','K.k. S.Hg k.Bg s.Hg',
'K.k. S.Hg hjB. s.Hk','K.hg S.gK hB.s .HgB','K.kS gHBg S.Hj B.sr','K.k. S.oh B.gB sKjg',
'K.k. S.Hg K.Hg s.B.','K.SH kgSh B.gK s.oK','K.k. S.Hg hBs. .gSH','K.hg S.Kr BgK. SBgs']
smashed=[
'K.Hg SKgs BgK. sXog','K.sK X.gk B.Kg S.Ks','KhgB s.Bs .gKS BgKs','K.k. S.Hg K.sB .gsX',
'K.gS KgBh S.HB s.hg','K.gB S.Kk XsBg S.gK','K.SH kBS. H.gk S.sk','K.kS gsBh KgKs s.Hg',
'Q.sr K.Kg S.kX gBss','QK.k S.Hg gKs. B.sK','K.Kg S.KB s.Hg B.SX','KB.s .ghS K.bs S.Hg',
'K.hg sKSB hBK. s.kS','K.sB Kjgs H.Bg SgkH','K.Bg S.Kk SBs. Kgsh','K.k. S.hg K.SH sgBX']
slower=['Q... .h.j S... H.g.', 'K..h k..g s..j ..Ho','Q..g ..Hk X..g B..s','K.B. g..h s... Hgsk']
# Overrides start at the given sixteenth. The material is spread uniformly
# over the interval, including triplets and rolls down to 64th-note hits.
fills={
 11:(12,16,'SgsK','down'),15:(8,14,'SgsXggSsSSss','up'),
 19:(12,16,'sSKgsK','trip'),23:(8,16,'BSgkXgBgsSss','sweep'),
 27:(12,16,'BgSsgsXK','wide'),30:(12,16,'ggSsSSss','up'),31:(8,14,'BgggSsXsSsssssss','stop'),
 33:(12,16,'KSggsg','trip'),35:(10,16,'SKsgSX','down'),37:(12,16,'SSKsSgSS','sweep'),
 39:(8,16,'KgBgsSsgXXXs','wide'),42:(12,16,'sSggsssS','down'),43:(8,16,'ggsSBkkgSSss','sweep'),
 45:(12,16,'KssSKs','trip'),46:(12,16,'ggsSgsss','up'),47:(4,15,'SgggsSsssssSssss','stop'),
 51:(10,16,'ggsSss','down'),55:(8,13,'XssSsS','stop'),67:(12,16,'gssgsK','trip'),
 70:(8,16,'ggsSSgggsSss','up'),71:(0,13,'KsXgSgsSgSsSssssssssssss','stop'),
 73:(12,16,'BgsXss','trip'),75:(8,16,'BkSsKgsgsSss','sweep'),77:(12,16,'gKsgSXgg','wide'),
 79:(6,14,'KsgKsgXSgSssssss','stop'),81:(12,16,'sSggSS','trip'),83:(8,16,'KgsKsXkSsggsssXg','sweep'),
 85:(10,16,'sssKgsssXsgg','wide'),86:(8,16,'sKsgBsSsXgss','trip'),87:(4,12,'ssSsXSSSssssssss','stop'),
 91:(12,16,'gkSsss','trip'),95:(10,16,'KsXsggBss','sweep'),97:(12,16,'kSKsgs','trip'),
 99:(8,16,'KgSKgBssggSS','wide'),102:(12,16,'SSssgsss','up'),103:(8,14,'XsgggsssSSssssss','stop'),
 105:(12,16,'SgsXss','trip'),107:(6,16,'BsksgKBgssXgsSSs','sweep'),109:(12,16,'sSsssSSX','down'),
 111:(8,16,'ggBsXXggsssS','wide'),113:(12,16,'sSggSs','trip'),115:(8,16,'KsgkSgsSgsss','up'),
 117:(8,16,'KsgKsgXsXgss','sweep'),118:(8,16,'KSsKBgsgXXggssss','wide'),
 119:(4,14,'XssgsSSsggssSSssssssssss','stop'),123:(8,16,'SsSsss','stop')}
def ride():
    t=time(1.16)
    m=noise(t,4310,16440)*.56+noise(t,2540,13700)*.22
    for f in (2709,4306,5410,6513,9360,10006):m+=.102*sine(t*f+.052*sine(368*t))
    sides=np.stack([noise(t,5240,14600) for _ in (0,1)],1)
    return fade(sat(m[:,None]*.85+sides*.62)*(.62*exp(t,.032)+.68*exp(t,.193))[:,None],.00068,.053)
def layer_two(b,tape,pattern):
    # Offset the second recording by a few milliseconds to widen the ghost notes.
    for i,code in enumerate(pattern):
        if code=='.' or code not in clips:continue
        if b in fills and i>=fills[b][1]:break
        t=time(U*1.41)
        k=clips[code][1]+16*rng.choice([2,3,5])
        x=warp(tape[0],(k+t/U*1.11)*tape[1])
        x=bw(sat(x*1.97),740,12100)
        add('rattle',b*16+i,fade(x,.00042,.02),.58 if i%2 else .65,.46*sine(b*.31+i*.12),.0037)
def play():
    seed(2)
    tapes=[source(0),source(1)]
    cymbals=[ride() for i in range(5)]
    for b in range(8,124):
        if 56<=b<64:continue
        at=b*16;j=b%8
        dense=32<=b<48 or 72<=b<88 or 104<=b<120
        dragged=48<=b<56 or 64<=b<68
        if dragged:pattern=slower[j%4]
        elif dense:pattern=smashed[(b+3*(b//16))%16]
        else:pattern=main[(b+int(b>=88)*5)%16]
        if b in [16,24,32,72,88,104,112]:pattern=main[0]
        if b>=120:pattern=slower[j%4]
        pattern=pattern.replace(' ','')
        assert len(pattern)==16
        layer=1 if (j==5 or (dense and j in [2,6])) else 0
        base=-4.9 if dragged else -2.1 if b<16 else -2.85 if 72<=b<80 else -.36 if b>=88 else 0
        if b>=120:base=-2-(b-120)*1.75
        stop=fills[b][0] if b in fills else 16
        for i,code in enumerate(pattern[:stop]):
            if code in '.-':continue
            end=i+1
            while end<stop and pattern[end]=='.':end+=1
            mode=''
            pitch=base
            if i in [6,14] and j in [2,6] and code in 'Hhog':mode='reverse';code='S'
            if dense and i>=8 and b in [34,45,77,82,111,114]:mode='crush'
            if b in [14,22,36,49,52,69,74,84,90,100,106,116,122] and i in [4,12]:mode='brake'
            if dense and j==4 and i in [6,10,14]:
                for m in range(2):sliceIt(tapes,at+i+(end-i)*m/2,code,(end-i)/2,layer,base-1.6*m,.91,.23*(-1)**m)
                continue
            sliceIt(tapes,at+i,code,end-i,layer,pitch,rng.uniform(.947,1.04),0,mode)
        if b in fills:
            start,end,seq,style=fills[b];step=(end-start)/len(seq)
            for k,c in enumerate(seq.replace('x','X')):
                z=k/(len(seq)-1)
                pitch={'down':1-6*z,'up':-2+8*z,'trip':(-1,2.35,0)[k%3],'stop':2-15*z*z,'wide':1.05*sine(.26*k),'sweep':5*sine(.84*z)}[style]
                pan=(.68 if style=='wide' else .26)*sine(.19*k)
                sliceIt(tapes,at+start+step*k,c,step,layer,base+pitch,.71+.25*(k%2==0),pan,'crush' if b in [47,87,119] and z>.47 else '')
        if dense or 24<=b<31 or 96<=b<103:
            layer_two(b,tapes[1-layer],main[(b+7)%16].replace(' ',''))
        if b>=16 and b<120 and not dragged and b!=71:
            for i in range(0,16,2 if dense or b>=88 else 4):
                if b in fills and i>=fills[b][1]:break
                add('ride',at+i,cymbals[rng.integers(5)],.98 if i%4==0 else .58,.18*(-1)**(i//2))
    br=bus('break')+bus('shell')*.82
    y=bw(br,67,15700)
    y=eq(eq(y,216,1.87),3690,-1.73)
    dirt=bw(sat(bw(y,222,7200)*4.6),355,10100)
    y=.87*y+.212*dirt+bus('rattle')*.272+bus('ride')*.193
    y+=room(y,.69,.006,480,9900)*.10
    cut=clock(0,420,8,580,11,1510,14,3920,15.7,10500,16,16500,47.7,16200,48,7300,55.86,2430,64,570,68,3400,71.7,15900,119.94,15400,120,3710,124,255)
    y=filt(y,cut[:,0],.76)
    y*=clock(0,0,8,.41,13,.62,15.88,.84,16,1,47.84,1,48,.81,55.91,.63,64,.47,71.85,.91,72,1,119.95,1,120,.71,124,.06)
    save('kit',y)
    save('knock',bus('knock'))
    np.save('render/kicks',scpoints)
    midifile('breaks')
if __name__=='__main__':play()
