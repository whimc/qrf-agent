"""Read saved MCA files. No server, plugin or source code execution. Modern padded block arrays."""
import io, os, struct, zlib, uuid
from functools import lru_cache
from pathlib import Path
import numpy as np
from collections import Counter
base=Path(__file__).resolve().parents[1]
if not os.environ.get("WHIMC_SERVER_ROOT"):
    raise SystemExit("Set WHIMC_SERVER_ROOT to the saved server root to regenerate the atlas.")
worlds=Path(os.environ["WHIMC_SERVER_ROOT"]).expanduser()/'worlds'
N,W,F,M=names=['NoMoon','TiltedWarm','TiltedFrozen','TiltedMelting']
ids={w:str(uuid.UUID(bytes=(worlds/w/'uid.dat').read_bytes())) for w in names}
def nbt(data):
    f=io.BytesIO(data)
    def num(fmt):return struct.unpack('>'+fmt,f.read(struct.calcsize('>'+fmt)))[0]
    def string():return f.read(num('H')).decode('utf8','replace')
    def tag(t):
        if t==8:return string()
        if 1<=t<=6:return num('bhiqfd'[t-1])
        if t in (7,11,12):return f.read(num('I')*{7:1,11:4,12:8}[t])
        if t==9:
            sub=num('B')
            return [tag(sub) for i in range(num('I'))]
        if t==10:
            val={}
            while (typ:=num('B')):
                key=string()
                val[key]=tag(typ)
            return val
        raise ValueError(t)
    assert num('B')==10
    string()
    return tag(10)

def read(w,cx,cz,kind='region'):
    p=worlds/w/kind/f'r.{cx//32}.{cz//32}.mca'
    if not p.exists():return
    with p.open('rb') as f:
        f.seek(4*((cx%32)+32*(cz%32)))
        entry=int.from_bytes(f.read(4),'big')
        if not entry:return
        f.seek((entry>>8)*4096)
        n,k=struct.unpack('>IB',f.read(5))
        assert k==2 and n<=4096*(entry%256)
        d=nbt(zlib.decompress(f.read(n-1)))
        if kind=='region':
            assert (d['xPos'],d['zPos'])==(cx,cz)
        return d
if __name__=='__main__':
    for w,x,z in [(N,-2,1),(N,0,280),(N,-360,0),(W,123,107),(F,348,-97),(M,-1009,434)]:
        d=read(w,x//16,z//16)
        print(w,x,z,d.keys() if d else None)
        if d:print(d.get('DataVersion'),d.get('Status'),[(s['Y'],len(s.get('block_states',{}).get('palette',[]))) for s in d.get('sections',[])])
blocks=['?','air']
def blockid(s):
    if s not in blocks:blocks.append(s)
    return blocks.index(s)
@lru_cache(maxsize=160)
def chunk(w,cx,cz):
    d=read(w,cx,cz)
    if d is None or d['Status'].split(':')[-1]!='full':return None
    out=np.zeros((384,16,16),np.uint16)
    for s in d['sections']:
        a=s.get('block_states')
        if a is None:continue
        pal=np.array([blockid(i['Name'].split(':')[-1]) for i in a['palette']],np.uint16)
        slab=out[64+16*s['Y']:80+16*s['Y']]
        if len(pal)==1:slab[:]=pal[0]
        else:
            b=max(4,(len(pal)-1).bit_length())
            values=np.frombuffer(a['data'],dtype='>u8')
            indexes=((values[:,None]>>(np.arange(64//b,dtype=np.uint64)*b))&((1<<b)-1)).ravel()[:4096]
            slab[:]=pal[indexes].reshape(16,16,16)
    return out
def block(w,x,y,z):
    arr=chunk(w,x//16,z//16)
    return blocks[arr[64+y,z%16,x%16]] if arr is not None and -64<=y<320 else '?'
def volume(w,x0,z0,x1,z1,y0,y1):
    out=np.zeros((y1-y0+1,z1-z0+1,x1-x0+1),np.uint16)
    for cx in range(x0//16,x1//16+1):
        for cz in range(z0//16,z1//16+1):
            a=chunk(w,cx,cz)
            if a is None:continue
            x,z=cx*16,cz*16
            i,j,k,l=max(x,x0),max(z,z0),min(x+16,x1+1),min(z+16,z1+1)
            out[:,j-z0:l-z0,i-x0:k-x0]=a[64+y0:65+y1,j-z:l-z,i-x:k-x]
    return out
air={'air','cave_air','void_air','light'}
small=air|{'short_grass','grass','tall_grass','fern','large_fern','snow','dead_bush','vine','dandelion','poppy','seagrass','tall_seagrass','sugar_cane','lily_pad','blue_orchid','torch','wall_torch'}
def surface(v,y0,skip=small):
    solid=np.array([b not in skip for b in blocks])[v]
    h=np.where(solid.any(axis=0),len(v)-1-solid[::-1].argmax(axis=0),-1)
    return np.where(h>=0,h+y0,-99),np.where(h>=0,np.take_along_axis(v,h[None],axis=0)[0],0)
def diagram(w,x0,z0,x1,z1,*ys):
    a=volume(w,x0,z0,x1,z1,min(ys),max(ys))
    chars={'air':'.','light':'.','cave_air':' ','grass_block':'g','stone':'#','dirt':'d','water':'~','snow':'s','snow_block':'S','ice':'i','short_grass':',','grass':',','coarse_dirt':'c','sand':'_','tall_grass':';','end_gateway':'@','barrier':'X'}
    pool=iter('ABCEFHJKLMNOPQRTUVWYZ0123456789abcdefghijklmnopqrstuvwxyz+-*/%?&^!$<>')
    for y in ys:
        ar=a[y-min(ys)]
        for i in np.unique(ar):
            b=blocks[i]
            if b not in chars:
                if b.endswith('_door'):chars[b]='D'
                elif 'glass' in b:chars[b]='|'
                else:
                    c=next(pool,'?')
                    while c in chars.values() and c!='?':c=next(pool,'?')
                    chars[b]=c
        print(w,'y',y,'x',x0,x1)
        print('     ',''.join(str(x%10) for x in range(x0,x1+1)))
        for j,r in enumerate(ar):print('%5d'%(j+z0),''.join(chars[blocks[i]] for i in r))
        print(' '.join(f'{chars[blocks[i]]}={blocks[i]}' for i in np.unique(ar) if blocks[i] not in air))
