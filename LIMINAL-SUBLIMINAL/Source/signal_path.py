"""The directory chime returns in the flute, and four octaves lower in the bass."""
from map_ep import *
# A row covers two bars. Time and length are in sixteenths.
CALL=[
 [(0,76,5.4),(6,83,2.8),(9,79,3),(12,76,8),(22,74,3),(25,71,6)],
 [(1,69,2),(3,71,4),(7,74,7),(16,67,11),(28,69,3)],
 [(0,71,5),(6,76,4),(10,79,3),(13,78,2),(15,76,4),(19,74,4),(25,71,6)],
 [(0,69,6),(6,66,4),(11,69,3),(14,74,11),(27,76,4)]]
POST=[
 [(2,72,4),(6,76,5),(12,79,5),(17,76,7),(27,72,4)],
 [(0,71,9),(10,67,4),(14,64,8),(23,67,3),(26,71,5)],
 [(0,74,3),(3,76,3),(6,79,8),(16,83,5),(22,79,3),(25,76,4)],
 [(0,75,9),(10,71,4),(15,69,5),(22,66,4),(26,63,5)]]
RIVER=[
 [(0,71,3),(3,74,3),(6,76,8),(17,71,3),(20,67,5),(26,64,4)],
 [(2,66,3),(5,71,6),(13,74,9),(24,78,7)],
 [(0,79,8),(9,76,3),(12,74,4),(16,71,6),(22,67,3),(26,69,6)],
 [(0,66,3),(3,69,3),(6,74,6),(14,78,4),(18,76,3),(21,74,9)]]
SKY=[
 CALL[0][:4]+[(21,79,3),(24,83,4),(28,84,2.6)],
 [(0,86,9),(10,83,3),(14,79,7),(22,76,5),(28,74,3)],
 [(0,76,3),(3,79,3),(6,83,6),(14,79,11),(26,76,4)],
 [(0,78,9),(10,74,3),(14,76,11),(26,69,3),(29,71,2)]]
def paint():
    p=part('flute',6,3.6,.532)
    for g,(label,s,_,__,mode,*_) in enumerate(FORM):
        for j in range(0,len(s),2):
            b=START[g]+j; i=j//2; c=s[j]
            if mode in ['gate','teeth','clip','shadow']:
                # Leave long gaps around the close-miked bass and breaks.
                if mode=='teeth' and i in (0,2):continue
                if mode=='clip' and i not in (0,2):continue
                if mode=='shadow' and i==1:continue
                pitches={'E':[76,83,79,76],'G':[79,83,74,71],'H':[75,78,71,66],'F':[77,84,81,77]}[c]
                if mode=='gate':
                    line=list(zip([0,6,9,12],pitches,[4.6,2.75,2.6,10]))
                    if g==16 and j==6:line=[(0,75,8),(10,71,7),(18,66,4),(23,63,8)]
                    if g==32 and j==6:line=[(0,76,5),(6,83,3),(9,79,3),(12,76,11)]
                    inst='directory' if j%4==0 or g==32 else 'skylight'
                elif mode=='clip':
                    line=list(zip([3,6,10,14],pitches,[1.15,1.3,1.3,1.12]))
                    inst='pulse_lead'
                elif mode=='teeth':
                    line=[(6,pitches[2],2.4),(10,pitches[1],2.8),(16,pitches[0],4)]
                    inst='directory' if g==17 else 'pulse_lead'
                else:
                    line=[(0,pitches[0],6.8),(10,pitches[2],4.9),(16,pitches[3],8)]
                    inst='skylight' if i==3 else 'lead_far'
                p.tune(inst,at(b,line,-12 if inst=='pulse_lead' else 0),.72,.76 if mode=='gate' else .57,-.15,var=0,slide=.28)
                continue
            phrase=POST if s==B else RIVER if s==C else SKY if mode=='high' else CALL
            line=phrase[i]
            inst='skylight';vol=.89;gain=1;var=0
            if mode=='sign':
                line=CALL[i][:4] if not i%2 else CALL[i][-2:]
                inst='directory' if not i%2 else 'concourse'
                if g==0:line=CALL[i][:4] if i==0 else [(0,74,4),(6,71,4),(12,67,12)]
            if mode=='end': 
                if j:continue
                inst='directory';line=[(0,76,5),(6,83,2.8),(9,79,3),(12,76,12)]
            if mode=='a':
                if g==1 and i>1:inst='concourse'
                if g==13 and i==2:line=SKY[2]
            if mode=='b' and i in (1,3):inst='concourse' if g==3 else 'clean'
            if mode=='c' and not i%2:inst='tine' if g==4 else 'concourse'
            if mode=='high' and g==10 and i==1:var=2
            if mode=='rise':
                if i==1:line=[(0,76,7),(7,79,3),(10,83,8),(20,79,5),(26,76,5)]
                if i==3:line=[(0,75,6),(6,78,4),(10,81,9),(20,78,6),(26,75,5)]
            if mode=='wide' and i in (0,2):inst='lead_sun' if g==31 else 'clean'
            if mode in ('box','ghost'):
                line=[(a,m,min(31.7-a,d+2)) for a,m,d in line[::2]]
                inst='concourse' if i%2 else 'directory'
                if mode=='ghost':inst='skylight' if i%2==0 else 'directory'
                vol=.73
            if inst=='skylight' and g in (1,7,13,26):var=1
            p.tune(inst,at(b,line),vol,gain,-.036,var=var,slide=.46 if inst=='skylight' else .18,ring=.31 if inst in ('concourse','directory') else 0)
            if g in (5,10,12,31) and i in (0,2):
                p.tune('concourse',at(b,line[:4],-12),.66,.54,.25,ring=.19)
    # Throw the ends of phrases to the far side of the atrium.
    for block in reversed(range(0,360,6)):
        i=block*S;x=p.a[i:i+6*S].copy()
        for k,amt in [(3,[.09,.29]),(6,[.198,.052]),(12,[.035,.114])]:
            n=i+round(k*U*S)
            p.a[n:n+len(x)]+=x[:,::-1]*np.array(amt,'f')
    save(p)
if __name__=='__main__':paint()
