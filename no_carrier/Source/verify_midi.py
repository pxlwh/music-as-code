import io,struct
def get(x):return int.from_bytes(x,'big')
def vl(buf):
    v=0
    while True:
        x=buf.read(1)[0];v=(v<<7)+(x&127)
        if x<128:return v
f=io.BytesIO(open('no_carrier.mid','rb').read())
assert f.read(4)==b'MThd' and get(f.read(4))==6
form,nt,ppq=struct.unpack('>HHH',f.read(6))
assert form==1 and nt==12 and ppq==480
allnotes=0
for i in range(nt):
    assert f.read(4)==b'MTrk'
    length=get(f.read(4))
    b=io.BytesIO(f.read(length));t=0;active=set();notes=0;name='?'
    while b.tell()<length:
        t+=vl(b);q=b.read(1)[0]
        if q==255:
            m=b.read(1)[0];data=b.read(vl(b))
            if m==3:name=data.decode()
            if m==81:print('bpm',60e6/get(data))
            if m==6:print('marker',t/1920,data.decode())
            if m==47:break
        elif q>>4==12:
            assert get(b.read(1))<128
        elif q>>4 in (8,9):
            k,v=b.read(2);assert k<128 and v<=127
            if q>>4==9:
                assert k not in active and v>0
                active.add(k);notes+=1
            else:active.remove(k)
        else:raise RuntimeError(q)
    assert b.tell()==length and not active
    allnotes+=notes
    print(name,notes,round(t/1920,3))
assert f.read()==b''
print(allnotes, 'notes')
