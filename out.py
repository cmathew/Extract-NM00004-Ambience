import struct,array,os,math,csv,wave,zipfile
g=open('game.bin','rb').read();f=open('iso/tk4.iso','rb');B=285*2048
print('jungle entry',g[0x41c898-0x180180:][:8].hex(' '))
O=r'C:\Users\chris\Music\Tekken 4 stage ambience';os.makedirs(O,exist_ok=True)
F0=(0,60,115,98,122);F1=(0,0,-52,-55,-60)
def dec(off):
    f.seek(B+off);d=f.read(400000);h1=h2=0;o=array.array('h');ls=None;k=0;again=False
    while 1:
        b=d[k*16:k*16+16];s=b[0]&15;q=b[0]>>4;fl=b[1]
        assert q<5 and s<13,hex(off+k*16)
        if fl&4 and ls is None and fl!=7:ls=k*28
        for i in range(28):
            n=(b[2+i//2]>>((i&1)*4))&15
            if n>7:n-=16
            x=((n<<12)>>s)+((h1*F0[q]+h2*F1[q]+32)>>6);x=max(-32768,min(32767,x));h2=h1;h1=x;o.append(x)
        k+=1
        if fl&1:
            if fl!=3:return o,None
            if again:return o,0,again
            again=(ls or 0)+1;o=array.array('h');k=(ls or 0)//28
idx=[]
def wr(stage,name,offs,rate,note=''):
    P=[dec(o) for o in offs];L=min(len(p[0]) for p in P);assert all(len(p[0])==L and p[1:]==P[0][1:] for p in P)
    lp=P[0][1];ch=len(P)
    if lp is not None and P[0][2]>1:note='%.2f s lead-in before the loop left out'%((P[0][2]-1)/rate)
    pcm=array.array('h',(p[0][i] for i in range(L) for p in P)).tobytes()
    c=b'fmt '+struct.pack('<IHHIIHH',16,1,ch,rate,rate*2*ch,2*ch,16)
    if lp is not None:c+=b'smpl'+struct.pack('<I9I6I',60,0,0,10**9//rate,60,0,0,0,1,0,0,0,lp,L-1,0,0)
    c+=b'data'+struct.pack('<I',len(pcm))+pcm
    os.makedirs(os.path.join(O,stage),exist_ok=True);fn=os.path.join(stage,name+'.wav')
    open(os.path.join(O,fn),'wb').write(b'RIFF'+struct.pack('<I',4+len(c))+b'WAVE'+c)
    pk=max(max(map(abs,p[0])) for p in P)
    idx.append([fn,'loop' if lp is not None else 'one-shot',ch,rate,'%.2f'%(L/rate),'' if lp is None else lp,'' if lp is None else L-1,' + '.join(hex(o) for o in offs),note]);print(idx[-1],pk)
R=lambda p:round(p*48000/4096)
a=0x18df6800;S='01 Airport'
wr(S,'airport_loop_1',[a],R(0x759));wr(S,'airport_loop_2',[a+0x1c50],R(0x355));wr(S,'airport_loop_3',[a+0x19470],R(0x759));wr(S,'airport_oneshot_1',[a+0x1a310],R(0x355))
a=0x19323800;S='02 Building'
for n,o in enumerate((0,0x153f0,0x21640,0x2a5c0),1):wr(S,'building_loop_%d'%n,[a+o],R(0x555),'game assigns this one to 4 voices' if n==4 else '')
wr('03 Mall','mall_loop_stereo',[0x19850800,0x19850800+0x16660],R(0x555))
j=struct.unpack('<IH',g[0x41c898-0x180180:][:6]);assert j[0]==0
wr('04 Jungle','jungle_loop',[0x19bfe000],R(j[1]))
a=0x1a162800;S='05 Shinjuku';wr(S,'shinjuku_loop_1_stereo',[a,a+0x9040],R(0x555));wr(S,'shinjuku_loop_2_stereo',[a+0x12080,a+0x1e420],R(0x555))
a=0x1a495000;wr('06 Beach','beach_loop_stereo',[a,a+0x16520],R(0x555))
a=0x1a63b800;wr('07 Laboratory','laboratory_loop_stereo',[a,a+0x18870],R(0x555))
a=0x1ad7c000;S='09 Underground';wr(S,'underground_loop',[a],R(0x555));wr(S,'underground_oneshot_1',[a+0x129b0],R(0x555));wr(S,'underground_oneshot_2',[a+0x227c0],R(0x555))
a=0x1b116800;S='10 Arena';wr(S,'arena_loop_1',[a+0x11070],R(0x555));wr(S,'arena_loop_2',[a+0x32ef0],R(0x555))
wr(S,'arena_oneshot_1',[a+0x20f50],R(0x555));wr(S,'arena_oneshot_2',[a+0x2c1d0],R(0x555))
for n,o in enumerate((0,0x5580,0x79b0,0x9270,0xa260),3):wr(S,'arena_oneshot_%d'%n,[a+o],R(0x755))
with open(os.path.join(O,'index.csv'),'w',newline='',encoding='utf-8-sig') as h:
    w=csv.writer(h);w.writerow(['file','type','channels','sample_rate_hz','seconds','loop_start_sample','loop_end_sample','offset_in_DATA.BIN','note']);w.writerows(idx)
z=zipfile.ZipFile('Tekken 4 stage ambience.zip','w',zipfile.ZIP_DEFLATED)
for r,_,fs in os.walk(O):
    for n in fs:z.write(os.path.join(r,n),os.path.join('Tekken 4 stage ambience',os.path.relpath(os.path.join(r,n),O)))
z.close()
for r in idx:
    w=wave.open(os.path.join(O,r[0]));assert w.getnchannels()==r[2] and w.getframerate()==r[3] and abs(w.getnframes()/r[3]-float(r[4]))<.01
print(len(idx),'files ok')
