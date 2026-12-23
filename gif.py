import struct,collections
R=lambda r:bytes([r])+bytes(7)
def xfers(d):
    out=[];q=0
    while True:
        q=d.find(R(0x50),q)
        if q<0:break
        if d[q+16:q+24]==R(0x51) and d[q+32:q+40]==R(0x52):
            U=lambda o:struct.unpack('<Q',d[o:o+8])[0]
            bb=U(q-8);xy=U(q+8);wh=U(q+24)
            out.append((q+72,bb>>32&0x3fff,bb>>48&63,bb>>56&63,xy>>32&0x7ff,xy>>48&0x7ff,wh&0xfff,wh>>32&0xfff));q+=72
        else:q+=8
    return out
if __name__=='__main__':
    for n in range(13):
        d=open('stage/%d.tex'%n,'rb').read();x=xfers(d);print(n,len(d),len(x));[print('   ',hex(a),'dbp',hex(b),'dbw',c,'psm',hex(p),X,Y,w,h) for a,b,c,p,X,Y,w,h in x[:9]]
    m=open('stage/0.map','rb').read()
    # guess tex0: tbp page aligned, tbw 4, psm 0x14
    c=collections.Counter()
    for i in range(0,len(m)-8,4):
        t=struct.unpack('<Q',m[i:i+8])[0]
        if (t>>20&63) in(0x13,0x14) and (t>>14&63) in (1,2,4,8) and (t>>26&15) in range(4,11) and (t>>30&15) in range(4,11) and (t>>51&15) in(0,2) and (t>>61) in(0,1,2,4):c[t]+=1
    print(len(c))
    for t,k in c.most_common(25):print('   ',k,'tbp',hex(t&0x3fff),'tbw',t>>14&63,'psm',hex(t>>20&63),'tw',1<<(t>>26&15),'th',1<<(t>>30&15),'cbp',hex(t>>37&0x3fff),'cpsm',hex(t>>51&15),'csa',t>>56&31)
