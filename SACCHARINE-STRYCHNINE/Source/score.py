# 32 bars per row. Harmony / kit / bass / layers / motif+instruments / gain / last bar cutoff.
# I. The winder, the carousel, the sugar rush, the cracked tooth.
rows=[
(180,'A - - kl Ap 84 16, B toy b ce Bp 87 16, D skip b eal Dq 90 16, E lift b ckz^ Ep 94 12'),
(192,'A pop r !cav Aq 97 16, B dash r ce Bl 97 16, C cut b eg Cp 98 16, F dash r cvaz^ Fq 96 8'),
(192,'D happy - !ug Dl 98 16, E happy - cv Eql 96 16, A hard - !ua Al 102 16, B hard - uv Bql 100 12'),
(192,'G cut x !chyd Gq 97 16, H dash b ceg Hp 94 16, C pop r !cva Cl 98 16, F cut x tu~ Fq 96 6'),
(180,'I - - !kv Ip 84 16, D toy b el Dp 86 16, B skip b ekg Bq 90 16, J lift r cvaz^ Jl 94 10'),
(200,'A dash b !cye Aq 99 16, G cut x tga Gl 99 16, H happy - uel Hq 98 16, F cut x cgv^ Fp 97 8'),
(200,'C hard - !ua Cl 102 16, D hard - uv Dql 102 16, E speed - !cty Eq 100 16, J cut x uaz^ Jl 99 6'),
(192,'A happy - !uk Apl 101 16, B dash r cga Bq 99 16, D hard - !uv Dl 103 16, E hard - uya~ Eql 102 12'),
(180,'G pop r !cek Gq 94 16, A skip b kv Ap 88 16, K toy s vl Kp 84 16, L grind w mka~ Lm 90 16'),
# II. The press, the foundry, the runaway motor.
(180,'L stomp - !m Lm 96 16, M iron - md Ms 98 16, N iron - !mt Nd 100 16, O crush - msz^ Os 101 6'),
(200,'P crush - !mt Pd 103 16, Q iron - nya Qs 101 16, L speed - !mu Lm 104 16, R crush - mz^ Rd 102 4'),
(210,'S panic x !my Ss 99 16, T iron - !nt Td 101 16, O crush - mu Os 103 16, U speed - myz~ Um 101 8'),
(216,'P speed - !mn Ps 104 16, V crush - tm Vd 104 16, M speed - !mgy Ms 105 16, R panic x nz^ Rm 101 4'),
(200,'K grind s !mk Kp 82 16, L half w mn Lm 91 16, W lift x mksz^ Ws 96 8, P iron - !mu Pd 105 16'),
(225,'U crush - !mt Us 104 16, Q speed - my Qd 103 16, V panic x !nt Vm 101 16, M speed - mgz^ Ms 103 5'),
(240,'P speed - !mt Pd 104 16, O crush - mun Os 103 16, T speed - !my Td 104 16, R speed - mnz^ Rm 103 4'),
(210,'K half w !kma Kmp 91 16, L grind x mng Ls 94 16, N iron - !mu Nl 103 16, W crush - ugz^ Wd 103 6'),
(256,'V speed - !mt Vd 105 16, U speed - my Us 104 16, Q panic x !gn Qs 103 16, P speed - mtz^ Pd 105 4'),
(220,'M crush - !mun Ms 103 16, L iron - mty Ld 102 16, P speed - !mug Pms 105 12, K coda - mk Kp 90 16')]
def plans():
 return [(tempo,[seg.split() for seg in s.split(',')]) for tempo,s in rows]
if __name__=='__main__':
 for part in [rows[:9],rows[9:],rows]:
  n=0
  for b,_ in part:print(round(n,3),end=' ');n+=7680/b
  print('length',n,round(n*48000)%1152)
