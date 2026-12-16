"""Crisp pixel-art plates. The game proof takes unaltered slices from actual
Hotseat windows. Only the artwork sheet belongs in a source download.
"""
import hashlib,argparse,json
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
from functools import lru_cache
F=Path('/usr/share/fonts/truetype/dejavu')
R=Image.Resampling
PARCH='#F7E6C7';IVORY='#FBEEDB';INK='#161413';RUST='#584133';WASH='#C8B29A'
GOLD='#E5B86E';COPPER='#E4945C';SMOKE='#AD9A84'
@lru_cache(maxsize=40)
def font(n,cut):
    return ImageFont.truetype(str(F/('DejaVu'+cut+'.ttf')),size=n)
class Card:
    def __init__(self,w,h):
        self.w=w;self.h=h
        self.pic=Image.new('RGB',(w,h),INK);self.d=ImageDraw.Draw(self.pic)
    def txt(self,x,y,what,n=26,color=PARCH,cut='Sans',anchor='lm',maxw=0):
        ty=font(n,cut)
        if maxw:assert ty.getlength(what)<=maxw,(what,ty.getlength(what))
        self.d.text((x,y),what,font=ty,fill=color,anchor=anchor)
    def rule(self,x,y,r,accent=True):
        self.d.line((x,y,r,y),fill=RUST,width=2)
        if accent:self.d.line((x,y,x+98,y),fill=COPPER,width=3)
    def art(self,image,x,y,scale=1,border=False):
        im=image.convert('RGBA')
        if scale>1:im=im.resize((scale*im.width,scale*im.height),R.NEAREST)
        w,h=im.size
        left=x-w//2;top=y-h//2
        if border:
            self.d.rectangle((left-4,top-4,left+w+3,top+h+3),fill='#37291E',outline='#90704A',width=1)
        self.pic.paste(im,(left,top),im)
        assert left>0 and top>0 and left+w<self.w and top+h<self.h
        if im.getextrema()[-1]==(255,255):
            assert self.pic.crop((left,top,left+w,top+h)).tobytes()==im.convert('RGB').tobytes()
    def heading(self,title,sub,stamp):
        self.txt(68,54,'RUSMERMAID    /    FACTORY     7B',21,GOLD,'Sans-Bold')
        self.txt(self.w-67,54,stamp,21,SMOKE,'SansMono','rm')
        self.rule(68,90,self.w-68)
        self.txt(65,155,title,59,IVORY,'Serif')
        self.txt(self.w-68,160,sub,25,WASH,'Sans','rm')
    def foot(self,what):
        self.rule(68,self.h-73,self.w-68,False)
        self.txt(68,self.h-40,what,21,WASH,'Sans')
        self.txt(self.w-68,self.h-40,'PRIVATE FAN PROJECT',19,SMOKE,'Sans-Bold','rm')
    def write(self,path):
        self.pic.save(path,optimize=True)
        print(path,self.pic.size,hashlib.sha256(path.read_bytes()).hexdigest()[:16],flush=True)
def proof(images,d,record):
    board=Card(1920,1176)
    board.heading('Devour in Hotseat','Creature windows and turn order at 2×','VCMI 1.8   /   LINUX')
    for j,lang in enumerate(('en','ru')):
        for i,unit in enumerate(('devourer','copperjaw')):
            note=json.loads((record/('card-'+lang+'.json')).read_text())[unit]
            src=images/note['screenshot']
            assert hashlib.sha256(src.read_bytes()).hexdigest()==note['sha256']
            im=Image.open(src).convert('RGB')
            checks=note['hits'];assert all(any(p[-1]==1. for p in row)for row in checks.values())
            x0=504+912*i
            if not j:board.txt(x0,240,unit.capitalize(),35,IVORY,'Serif','mm')
            top=min(row[0][1]for k,row in checks.items()if '-' not in k)
            view=im.crop((182,top-5,601,top+115))
            board.txt(x0-419,299+j*312,'ENGLISH' if j==0 else 'РУССКИЙ',20,GOLD,'Sans-Bold')
            board.art(view,x0,449+j*312,2,True)
            if j==0:
                side=im.crop((10,200,70,266))
                board.art(side,x0-357,991,2,True)
                board.txt(x0-268,953,'Stack portrait',27,IVORY,'Serif')
                board.txt(x0-268,1000,'58 × 64 pixels',22,SMOKE,'SansMono')
                first=checks[unit+'-small'][0][0]
                clip=im.crop((first-5,8,first-5+82,59))
                board.art(clip,x0+72,992,2,True)
                board.txt(x0+184,953,'Turn queue',27,IVORY,'Serif')
                board.txt(x0+184,1000,'32 × 32 pixels',22,SMOKE,'SansMono')
    board.foot('Direct crops from 800 × 600 battles in two language settings. The English game data supplies the surrounding interface.')
    board.write(d/'Land-Mine-Panels.png')

def prints(art,d):
    board=Card(1920,1180)
    board.heading('Portraits and emblems','Native art at 5× and 1×','VCMI 1.8   /   PIXEL ART')
    heads=[];badges=[]
    def get(key):return Image.open(art/(key+'.png')).convert('RGBA')
    for i,name in enumerate(('Devourer','Copperjaw')):
        prefix=name.lower()
        sets=[get(prefix+'-large'),get(prefix+'-small'),get('MawGilt' if i else 'MawBase')]
        heads.extend(sets[:2]);badges.append(sets[-1])
        left=68+i*923
        board.txt(left,246,name,34,IVORY,'Serif')
        board.rule(left,287,left+855)
        for j,(cx,box,label) in enumerate(zip((160,460,715),sets,('Recruitment','Queue','Devour'))):
            x=left+cx
            board.art(box,x,474,5,border=j==0)
            board.txt(x,680,label,25,PARCH,'Sans','mm')
    board.rule(68,744,1852,False)
    misc=['Mechanical','MineGuard','Flying','valve']
    for i,(k,label) in enumerate(zip(misc,['Mechanical','Mine immunity','Couatl flight','Release valve'])):
        box=get(k);badges.append(box)
        cx=199+327*i
        board.art(box,cx,908,5)
        board.txt(cx,1070,label,23,PARCH,'Sans','mm')
    def row(ims):
        w=sum(x.width for x in ims)+8*(len(ims)-1)
        h=max(x.height for x in ims)
        blank=Image.new('RGBA',(w,h))
        p=0
        for pic in ims:
            blank.paste(pic,(p,(h-pic.height)//2))
            assert blank.crop((p,(h-pic.height)//2,p+pic.width,(h-pic.height)//2+pic.height)).tobytes()==pic.tobytes()
            p+=pic.width+8
        return blank
    for i,(name,entries) in enumerate([('Recruits',heads),('Emblems',badges)]):
        art=row(entries)
        art.save(d/(name+'.png'),optimize=True)
        board.art(art,1604,913+98*i)
    board.txt(1604,819,'NATIVE SIZE',20,GOLD,'Sans-Bold','mm')
    board.foot('Recruitment 58 × 64    /    Queue 32 × 32    /    Abilities 51 × 51    /    Effect 48 × 36')
    board.write(d/'Portraits-and-Emblems.png')

if __name__=='__main__':
    p=argparse.ArgumentParser()
    for k in ('art','dst'):p.add_argument(k,type=Path)
    for k in ('images','record'):p.add_argument('--'+k,type=Path)
    a=p.parse_args();a.dst.mkdir(parents=True,exist_ok=True)
    prints(a.art,a.dst)
    if a.images and a.record:proof(a.images,a.dst,a.record)
