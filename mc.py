import sys,re
d=open(sys.argv[1],'rb').read();print(len(d),d[:64])
pg=528 if len(d)%(528*16)==0 and len(d)==8650752 else 512
r=b''.join(d[i:i+512] for i in range(0,len(d),pg));open('dongle/raw.bin','wb').write(r)
import struct
ps,ppc,ppb=struct.unpack('<HHH',r[0x28:0x2e]);cl=ps*ppc;alloc,ae,root=struct.unpack('<III',r[0x34:0x40]);ifc=struct.unpack('<32I',r[0x50:0xd0])
print(ps,ppc,alloc,root)
def C(n):return r[n*cl:n*cl+cl]
def fat(n):
    e=cl//4;a=struct.unpack('<%dI'%e,C(ifc[n//e//e]));b=struct.unpack('<%dI'%e,C(a[n//e%e]));return b[n%e]
def rd(n,size):
    o=b''
    while len(o)<size:
        o+=C(alloc+n);x=fat(n)
        if x==0xffffffff or not x&0x80000000:break
        n=x&0x7fffffff
    return o[:size]
def ent(e):return struct.unpack('<H',e[:2])[0],struct.unpack('<I',e[4:8])[0],struct.unpack('<I',e[16:20])[0],e[64:96].split(b'\0')[0].decode('latin1')
def walk(n,cnt,p):
    D=rd(n,cnt*512)
    for i in range(cnt):
        m,l,c,nm=ent(D[i*512:i*512+512])
        if not m&0x8000 or nm in('.','..'):continue
        print(p+nm,hex(m),l)
        if m&0x20:walk(c,l,p+nm+'/')
        else:open('dongle/'+re.sub(r'[^\w.]','_',nm),'wb').write(rd(c,l))
root_cnt=ent(rd(root,512))[1];walk(root,root_cnt,'')
