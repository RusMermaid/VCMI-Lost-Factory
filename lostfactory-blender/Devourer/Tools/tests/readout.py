"""Read original English VCMI stat cards with the owner's bitmap font.
Only exact foreground matches at 800 × 600 count. No glyph is exported.
Requires Pillow. The source LOD and client screenshots stay outside the kit.
"""
from pathlib import Path
from functools import lru_cache
import struct,zlib
from PIL import Image

def font(source,name_id=b'smalfont.fnt',height=16):
    with Path(source).open('rb')as f:
        assert f.read(3)==b'LOD'
        f.seek(8)
        n=struct.unpack('<I',f.read(4))[0]
        f.seek(92)
        for _ in range(n):
            name,start,size,_,zlen=struct.unpack('<16s4I',f.read(32))
            if name.partition(b'\0')[0].lower()!=name_id:
                continue
            f.seek(start)
            buf=f.read(zlen or size)
            buf=zlib.decompress(buf) if zlen else buf
            assert len(buf)==size and buf[5]==height
            return Bitmap(buf)
    raise ValueError('Bitmap font missing',name_id)

class Bitmap:
    def __init__(self,buf):self.raw=buf;self.height=buf[5]
    @lru_cache(maxsize=6000)
    def mask(self,text):
        # The field is right-aligned. X is relative to its right boundary.
        d=set()
        x=0
        for i in reversed(text.encode('ascii')):
            left,w,right=struct.unpack_from('<3i',self.raw,32+i*12)
            offset=struct.unpack_from('<I',self.raw,3104+4*i)[0]+4128
            x-=left+w+right
            d.update((x+left+j%w,j//w) for j,k in enumerate(self.raw[offset:offset+self.height*w]) if k==255)
        return frozenset(d)
    @lru_cache(maxsize=3)
    def numbers(self,maximum=999):
        table={self.mask(str(v)):v for v in range(maximum+1)}
        assert len(table)==maximum+1
        return table

class Screen:
    def __init__(self,f,bitmap):
        self.source=Path(f)
        self.font=bitmap
        with Image.open(self.source)as im:self.img=im.convert('RGB')
        assert self.img.size==(800,600)
        self.p=self.img.load()
    def marks(self,y,w=26,right=488,height=16):
        return frozenset((i,j) for i in range(-w,0)for j in range(height)
                         if self.p[right+i,y+j]==(255,243,222))
    def row(self,y,maximum=999):
        key=self.marks(y)
        return self.font.numbers(maximum).get(key)
    def hp(self,world=False):
        # Two adjacent value boxes have a constant 19-pixel row pitch.
        # Search through the vertical panel shifts caused by different skills.
        candidates=[]
        for y in range(168,320):
            maximum=self.row(y)
            if maximum and self.marks(y,38,364)==self.font.mask('Health'):
                battle=self.marks(y+19,66,392)==self.font.mask('Health Left')
                if world and not battle:candidates.append((y,maximum,None))
                if battle and not world:
                    remaining=self.row(y+19)
                    if remaining and remaining<=maximum:
                        candidates.append((y,maximum,remaining))
        assert len(candidates)==1,(self.source,candidates)
        return candidates[0]
    def match(self,y,choices,width=60):
        key=self.marks(y,width)
        hit=[s for s in choices if key==self.font.mask(s)]
        assert len(hit)==1,(self.source,y,hit)
        return hit[0]


class Cards:
    """Exact readings for English two-column creature info panels."""
    def __init__(self,lod):
        self.text=font(lod)
        self.medium=font(lod,b'medfont.fnt',20)

    def skill(self,screen,y):
        key=screen.marks(y,60)
        lut=self.text.numbers()
        if key in lut:return [lut[key],lut[key]]
        # '12 (7)' etc. Each decimal digit advances seven pixels.
        # Each bracket takes five pixels. The gap occupies four.
        found=[]
        for width in (7,14,21):
            current=lut.get(screen.marks(y,width,483))
            base=lut.get(screen.marks(y,21,488-width-14))
            if current is None or base is None:continue
            if self.text.mask(f'{base} ({current})')==key:found.append([base,current])
        assert len(found)==1,(screen.source,y,found)
        return found[0]

    def read(self,path,world=False):
        card=Screen(path,self.text)
        y,ceiling,hp=card.hp(world)
        count=self.medium.numbers().get(card.marks(y+43,34,286,20))
        assert count is not None,(card.source,'count')
        a=self.skill(card,y-76)
        d=self.skill(card,y-57)
        shot=self.skill(card,y-38) if card.marks(y-38,32,358)==self.text.mask('Shots')else None
        speed=self.skill(card,y+38)
        return dict(count=count,maxHP=ceiling,frontHP=hp,attack=a,defense=d,shots=shot,speed=speed)

if __name__=='__main__':
    import argparse,json
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('h3bitmap',type=Path)
    p.add_argument('screens',type=Path,nargs='+')
    p.add_argument('--world',action='store_true',help='read an adventure card without the Health Left row')
    a=p.parse_args()
    reader=Cards(a.h3bitmap)
    for src in a.screens:print(src.stem,json.dumps(reader.read(src,a.world)))
