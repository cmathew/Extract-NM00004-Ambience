import struct,collections,zlib,sys
sys.path.insert(0,'.')
exec(open('gif.py').read().split("if __name__")[0])
def png(fn,w,h,rows):
    raw=b''.join(b'\0'+bytes(r) for r in rows)
    ch=lambda t,b:struct.pack('>I',len(b))+t+b+struct.pack('>I',zlib.crc32(t+b))
    open(fn,'wb').write(b'\x89PNG\r\n\x1a\n'+ch(b'IHDR',struct.pack('>IIBBBBB',w,h,8,2,0,0,0))+ch(b'IDAT',zlib.compress(raw,6))+ch(b'IEND',b''))
def stage(n):
    d=open('stage/%d.tex'%n,'rb').read();m=open('stage/%d.map'%n,'rb').read();x=xfers(d)
    clut={}
    for a,b,c,p,X,Y,w,h in x:
        if p==0:
            col=[tuple(d[a+4*i:a+4*i+3]) for i in range(w*h)]
            if w==16 and h==16:
                col=[col[(i&~0x18)|((i&8)<<1)|((i&16)>>1)] for i in range(256)]
            clut.setdefault(b,col)
    T=collections.defaultdict(collections.Counter)
    for i in range(0,len(m)-8,4):
        t=struct.unpack('<Q',m[i:i+8])[0];ps=t>>20&63
        if ps in(0x13,0x14) and (t>>14&63) in(2,4,8) and (t>>51&15)==0 and (t>>37&0x3fff) in clut and t>>61 in(0,1,2,4):T[(ps,t&0x3fff)][t>>37&0x3fff]+=1
    pan=[]
    for a,b,c,p,X,Y,w,h in x:
        if p==0 or w*h<128*128:continue
        ph=128 if p==0x14 else 64;pc=max(1,c*64//128)
        keys=sorted(k[1] for k in T if k[0]==p)
        pal={}
        im=[]
        st=2
        for y in range(0,h-1,st):
            row=bytearray()
            for xx in range(0,w,st):
                pg=b+32*((y//ph)*pc+xx//128)
                if pg not in pal:
                    ks=[k for k in keys if b<=k<=pg and ((k-b)//32)%pc<=xx//128]
                    want=16 if p==0x14 else 256;pal[pg]=None
                    for k in reversed(ks):
                        cc=[q for q,_ in T[(p,k)].most_common() if len(clut[q])==want]
                        if cc:pal[pg]=clut[cc[0]];break
                o=y*w+xx
                v=(d[a+o//2]>>(4*(o&1)))&15 if p==0x14 else d[a+o]
                q=pal[pg]
                row+=bytes(q[v]) if q else bytes([v*17 if p==0x14 else v]*3)
            im.append(row)
        pan.append((w//st,len(im),im))
    # split into columns of height 512
    cols=[]
    for w,h,im in pan:
        for s in range(0,h,512):cols.append((w,im[s:s+512]))
    # shelf pack to rows width<=1400
    rows=[];cur=[];cw=0
    for w,im in cols:
        if cw+w+4>1500:rows.append(cur);cur=[];cw=0
        cur.append((w,im));cw+=w+4
    rows.append(cur);out=[];W=1500
    for r in rows:
        H=max(len(im) for w,im in r)
        for y in range(H):
            l=bytearray()
            for w,im in r:l+=(im[y] if y<len(im) else bytes(3*w))+bytes(12)
            out.append(l[:W*3]+bytes(max(0,W*3-len(l))))
    png('pics/%d.png'%n,W,len(out),out);print(n,W,len(out))
for n in map(int,sys.argv[1:]):stage(n)
