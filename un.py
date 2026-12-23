def u(data):
    s=4;D=bytearray(0x800)
    while s<len(data):
        c=data[s];s+=1
        if c==0:break
        while c>1:
            if c&1:D.append(data[s]);s+=1
            else:
                w=data[s]<<8|data[s+1];s+=2;o=w&0x7ff or 0x800;l=w>>11&31 or 32
                for _ in range(l):D.append(D[-o])
            c>>=1
    return bytes(D[0x800:]),s
d=open('dongle/TK4GAME','rb').read();g,s=u(d);print(len(g),s,len(d));open('game.bin','wb').write(g)
import re,struct
for x in re.finditer(rb'[ -~]{5,}',g):
    t=x.group().lower()
    if re.search(rb'stage|airport|mall|beach|parking|jungle|statue|arena|building|lab|shinto|honmaru|under|hon|bgm|amb|env|crowd|wave|stream|adpcm|\.bin|rate',t):print(hex(x.start()),x.group()[:90].decode())
