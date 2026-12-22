"""B minor and D major. Sixteenth note positions at 175 BPM."""
from engine import *
# Sub root, chord voicing, mid-bass root. X is the dominant F#7.
H={
 'B':(35,[47,54,59,62,66],35), # B minor
 'G':(31,[43,50,55,59,62],31),
 'D':(26,[50,54,57,62,66],26),
 'A':(33,[45,52,57,61,64],33),
 'E':(28,[40,47,52,55,62],28),
 'F':(30,[42,49,54,57,61],30),
 'X':(30,[42,49,54,58,64],30),
 'S':(33,[45,52,57,62,64],33),
 'T':(30,[42,50,54,57,62],30),
 'U':(25,[49,52,57,61,64],25)}
cycles=['BGDAEGSX','GDAAEBGX','GDABGDAS','GDABEGBA','BBBBGGAX','BBDDAAGX',
        'BBGDDUAA','EGBTGDSA','GDABEGSX','GDABGDAS','GDAAEGBX','BBGAEBGX',
        'BAGTEGSX','GDABGDAS','GDABEGBA','GBAXBGAB']
# Key changes in the middle of a measure create pickups between phrases.
song=''.join(cycles)
changes={7:'X',15:'X',23:'A',31:'X',39:'X',47:'X',55:'A',63:'A',71:'X',79:'A',87:'X',95:'X',103:'X',119:'X'}
def chord(b,q=0):
    return changes[b] if b in changes and q>=8 else song[b]
def voicing(b,q=0):
    return H[chord(b,q)]
def spans(b):
    return [(0,8),(8,8)] if chord(b,8)!=chord(b,0) else [(0,16)]
def edge(b):
    return {3:14,7:12,15:8,19:14,23:12,27:12,31:8,35:14,39:12,43:12,47:10,
            55:12,63:14,71:8,75:12,79:12,83:14,87:8,91:14,95:10,99:12,103:8,
            107:14,111:12,115:14,119:12,123:12,127:1}.get(b,16)

# A full phrase spans eight measures. The tonic can arrive late on the
# offbeat, or early as the pickup at the end of the preceding measure.
theme=[
 [(0,71,5.36),(6,69,1.54),(8,66,2.53),(11,67,2.47),(14,69,1.58)],
 [(0,66,5.5),(6,62,1.59),(8,66,2.41),(11,69,4.56)],
 [(0,64,2.35),(3,64,2.2),(6,69,3.28),(10,73,1.61),(12,71,2.34),(15,69,.83)],
 [(0,66,5.24),(6,62,3.5),(10,59,4.26)],
 [(0,71,5.3),(6,69,1.49),(8,66,2.46),(11,67,2.7),(14,69,1.65)],
 [(0,66,4.37),(5,62,1.43),(8,69,3.61),(12,74,3.76)],
 [(0,73,2.64),(3,71,2.37),(6,69,3.6),(10,64,1.8),(12,66,2.97)],
 [(0,64,5.16),(6,66,1.6),(8,69,2.74),(12,69,1.51),(14,70,1.68)]]
reply=[theme[0],
 [(0,66,5.56),(6,62,1.61),(8,69,5.06),(14,66,1.41)],
 [(0,64,3.73),(5,69,2.33),(8,71,3.65),(12,73,3.41)],
 [(0,71,6.52),(7,69,2.41),(10,66,3.81),(14,62,1.37)],
 [(0,64,2.65),(3,67,2.53),(6,71,4.51),(12,69,3.23)],
 [(0,67,4.51),(6,66,1.57),(8,64,1.52),(11,62,3.75)],
 [(0,66,2.5),(3,62,2.34),(6,59,2.29),(9,62,2.45),(12,66,3.27)],
 [(0,64,4.64),(6,61,1.64),(8,58,3.34)]]
flight=[
 [(0,67,2.74),(3,66,2.46),(6,62,4.57),(12,67,1.61),(14,69,1.45)],
 [(0,69,4.24),(5,66,1.87),(8,62,3.08),(12,66,2.61)],
 [(0,64,4.36),(6,69,1.65),(8,73,2.68),(11,71,1.71),(13,69,2.67)],
 [(0,71,6.36),(7,66,1.69),(10,62,4.38)],
 [(0,71,3.78),(4,69,1.34),(6,67,3.73),(10,64,2.34),(13,67,2.46)],
 [(0,69,5.56),(6,66,1.66),(8,62,2.72),(11,66,3.39)],
 [(0,69,2.74),(3,71,2.64),(6,69,3.06),(10,64,2.18),(13,61,2.33)],
 [(0,62,4.19),(6,64,1.41),(8,69,3.01)]]

def play_lead(at,n,d,velocity,slide,openness,flavor):
    # Three layers in the same register and an asymmetric lower octave.
    # The pitch never crosses D5. Top partials are attenuated as pitch rises.
    t=time(d*U+.26)
    vibrato=.093*sine(5.56*t+.17)*ramp((t-.103)/.166)
    f=hz(n)*2**((slide*exp(t,.030)+vibrato+.14*exp(t,.011))/12)
    ph=freqphase(f)
    body=.78*chan(sine(ph-.09+.043*sine(2*ph)))
    weight=stack(f,[-13,-4,0,4,13],.73,pulse=.40,rate=.5,focus=1.36)
    wide=stack(f,[-26,-16,-9,-4,0,4,9,16,26],.97,focus=1.58)
    horn=stack(f,[-14,-5,0,5,14],.84,pulse=.36,focus=1.36)
    if flavor==0:
        y=1.03*wide+.36*horn+body+.70*weight
    elif flavor==1:
        y=.73*wide+.84*horn+.74*body+.79*weight
    else:
        y=.88*wide+.41*horn+body*1.07+.86*weight
    y+=.37*chan(sine(.5*ph+.027))+.056*chan(noise(t,3400,11300)*exp(t,.057))
    y=sat(y*.98)
    level=1-.016*max(n-67,0)
    freq=890+openness*(2220+5320*exp(t,.121)+540*sine(t*3.33))
    y=filt(y,freq*level,.76)
    y=bw(y,145,8750)
    y=eq(eq(y,3220,-2.45,.93),1890,-.91,1.33)
    a=env(t,.0045,.083,.79,.045,d*U)
    a*=.98+.02*sine(t*8)
    add('lead',at,y*a[:,None],.282*velocity*level)
    note('Main',at,d,n,velocity*.97)
def answer(at,n,d,v,legato=False):
    t=time(d*U+.34)
    f=hz(n)*2**(((-1.54 if legato else .14)*exp(t,.039)+.064*sine(5.2*t))/12)
    ph=freqphase(f)
    y=stack(f,[-18,-6,0,6,18],.95,pulse=.49)
    y+=.64*stack(f,[-7,7],.93)+chan(.63*sine(ph+.06))
    y=bw(filt(sat(.97*y),1070+3184*exp(t,.076),.87),171)
    a=env(t,.012,.077,.39,.056,d*U)
    add('answers',at,y*a[:,None],.224*v,.16*sine(at*.19))
    note('Answer',at,d,n,.8*v)

def leads():
    for b in list(range(8,32))+list(range(64,88))+list(range(100,120)):
        u=b*16
        base=8 if b<16 else 16 if b<32 else 64 if b<72 else 72 if b<88 else 96 if b<104 else 104
        j=(b-base)%8
        build=base in [8,64,96]
        second=b-base>=8
        row=theme[j] if not second else reply[j]
        if base==72 and j in [1,2,3] and not second:row=flight[j]
        if base==104 and (j>0 and j<7) and not second:row=flight[j]
        if b in (29,85,117):row=flight[4]
        if b in (30,86,118):row=reply[6]
        if b in (31,87):row=[(0,66,3.57),(4,64,1.6),(6,61,1.65)]
        if b==119:row=[(0,64,2.42),(3,61,2.31),(6,58,4.6)]
        if b==80:row=theme[0]
        if b==81:row=reply[1]
        if b==83:row=[(0,69,6.6),(7,64,2.56),(10,61,3.7)]
        if b==87:row=[(0,66,1.8),(2,64,1.88),(4,61,1.77),(6,58,1.53)]
        if build and j<4 and b<16:continue
        if build and j==7:row=[(0,66,3.74),(4,64,1.71),(6,61,1.59)]
        if build and j==5:row=flight[5]
        if b in [67,102]:row=[(0,69,4.7),(6,64,1.48),(8,61,3.4),(12,64,2.34)] if b==67 else theme[6]
        pre=row[0][1]-1.05
        for k,(i,n,d) in enumerate(row):
            if i>=edge(b):continue
            if b in (19,23,76,83,107,115) and i>=8:continue
            if b in (25,29,75,85,113,117) and i>=11:continue
            if b in (108,116) and i<6:continue
            d=min(d,edge(b)-i)
            slide=pre-n if (n>pre and (d>2.5 or i>=10)) else (-.47 if k==0 else -.11)
            v=(.99 if k==0 or d>=3.6 else .85 if d<2 else .925)
            if build:v*=.65+j*.021
            op=.14+j*.087 if build else .94
            play_lead(u+i,n,d,v,slide,op,0 if b<64 else 1 if b<96 else 2)
            if b in range(80,88) or (b>=108 and j%2==0):
                if d>3.4 or k==0:
                    options=[q for q in voicing(b,i)[1] if n-10<=q<=n-3]
                    if options:answer(u+i,max(options),d*.85,.74,True)
            pre=n
        fills={
            19:[(8,62),(10,59),(12,62)],23:[(8,64),(10,61)],
            25:[(11,66),(13,62),(15,57)],29:[(11,62),(13,59)],
            75:[(11,62),(13,66)],76:[(8,62),(11,59),(13,55)],
            83:[(8,61),(10,64),(12,57)],85:[(12,62),(14,59)],
            107:[(8,66),(10,62),(12,59)],108:[(0,62),(3,66)],
            113:[(11,69),(13,66),(15,62)],115:[(8,62),(10,66),(12,59)],116:[(0,64),(3,67)],117:[(11,62),(14,59)]}
        for i,n in fills.get(b,[]):answer(u+i,n,1.78,1.19,True)
    flush('lead','answers')
    midifile('score')
if __name__=='__main__':seed(1);leads()
