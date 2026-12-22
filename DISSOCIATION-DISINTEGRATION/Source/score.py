# Each row is a 32 bar chapter, each clause 8 bars.
# progression / break / bass / accompaniment / melody / level / gate in last bar
A=[
'A - - k Ap 88 16, B - - pvk - 86 16, C fog s pk Cp 88 16, D fog s pkl Dp 89 14',
'A dust w !pe Ap 89 16, G dust s pvl Gr 89 16, E liquid w pek Ep 91 16, H liquid r pa~ - 91 10',
'A liquid r !pk Ap 98 16, B liquid w pva Br 96 16, C jungle r pgl Cl 96 16, D liquid w pe Dp 92 12',
'F jungle r !gep Fl 95 16, G liquid w gka - 94 16, N jungle r gpk Np 99 16, H jungle r gpv~ Hl 98 8',
'B half s !pel Br 88 16, Q dust w pev - 84 16, F fog s vl Fp 79 16, E - - pk Ep 82 16',
'G - s kpv Gp 82 16, D fog w pva - 87 16, C dust w pl Cr 91 16, H half w pglz^ Hp 95 6',
'N liquid r !gpk Nl 100 16, A jungle r gpa Ap 99 16, F jungle x pg Fpl 98 16, D knife w gpa Dl 95 12',
'G jungle r !gev Gr 96 16, E liquid w gka Ep 96 16, B jungle r pvl Bl 95 16, H jungle x gpv~ Hp 96 8',
'F march o !pej Fp 93 16, C march o pvla Cl 94 16, A liquid w puk Ap 95 16, D liquid r pka Dp 92 16',
'E fog s !vk Ep 86 16, G - - pe Gr 85 16, A - s kpv Ap 90 16, B dust w pl~ - 87 12',
'C liquid r !pe Cl 97 16, N liquid w gka Np 96 16, F jungle r pga Fl 99 16, G jungle x pgz^ Gp 99 8',
'A jungle r !gpk Apl 101 16, B jungle r gpva Bp 99 16, C knife x gpl Cl 99 16, D jungle r gpva Dpl 99 12',
'E liquid r !gpk El 96 16, N liquid w gpel Np 94 16, H half w gpa Hp 91 16, G dust s pvl Gr 90 16',
'A fog s pk Ap 83 16, Q - - pvk - 80 16, E - - e Ep 79 16, P fog s pv~ - 78 16']
B=[]
tempi=[]
def parse(line):
 res=[]
 for s in line.split(','):
  a,b,c,d,e,f,g=s.split();res.append((a,b,c,d,e,int(f)/100,int(g)))
 return res
def plans():return [(bpm,parse(line)) for line,bpm in zip(A+B,[168]*14+tempi)]
B=[
'P fog w pel - 86 16, H half w pke Hp 92 16, J jungle x gt Jx 96 16, K knife x pyz^ Kl 99 6',
'J riot z !gt Jx 101 16, M knife x py - 100 16, K riot x ug Kl 99 16, T riot z taz^ - 99 4',
'N jungle r !pg Nl 98 16, A knife x gu Ap 99 16, H riot z py Hl 101 16, O knife x gtaz~ - 100 8',
'J gabber - !tj Jl 99 16, K gabber - uy - 100 16, U speed - gu Ul 102 16, T speed - tz^ - 100 4',
'M riot z !y - 100 16, L knife x gt - 102 16, J speed - uy Jx 100 16, K riot z gp Kl 100 10',
'B half w !ek Br 86 16, A - - vk Ap 83 16, H fog s pl Hp 83 16, D dust w pk~ Dp 87 12',
'G jungle r !gka Gl 97 16, N knife x gp Np 98 16, C knife r gu Cl 98 16, D riot x puz^ Dp 99 6',
'U gabber - !gu Ul 103 16, J speed - ty Jx 101 16, K gabber - up Kl 102 16, O speed - gyz~ - 101 8',
'T speed - !t - 101 16, M riot z y - 101 16, J speed - gty Jl 103 16, R riot z tz^ - 102 4',
'J riot z !ty Jx 102 16, K speed - gu Kl 104 16, T riot z t - 103 16, M speed - tyz^ - 103 5',
'E half s !pel Ep 87 16, F fog s gk Fr 87 16, A dust w pk Ap 91 16, H jungle x pva~ Hl 94 12',
'N march o !puj Np 96 16, F gabber - gu Fl 98 16, G knife x pgy Gp 99 16, U riot x guaz^ Ul 101 6',
'J speed - !t Jx 103 16, T riot z y - 104 16, K speed - gu Kl 103 16, L riot z gtz^ - 102 8',
'A riot x !gp Apl 102 16, B knife z gya Bp 101 16, C speed - gu Cl 103 16, H riot x pga~ Hl 102 8',
'J speed - !guy Jl 105 16, K speed - gt Kl 103 16, T riot z ty - 103 16, O speed - guz^ - 104 4',
'U gabber - !gp Ul 102 16, N riot x gu Nl 101 16, A speed - gpa Apl 102 16, H knife z pgt~ Hp 98 4',
'A half w !pk Ap 86 16, B fog s pel Br 79 16, A - - vk Ap 75 16, P - - k - 68 16']
tempi=[168,192,192,200,208,168,188,200,216,228,176,192,212,200,230,200,160]
