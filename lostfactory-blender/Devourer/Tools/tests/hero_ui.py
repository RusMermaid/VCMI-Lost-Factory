"""Assemble original UI panels and integer magnifications. No simulated HUD."""
import argparse, re
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
p=argparse.ArgumentParser()
p.add_argument('images',type=Path)
p.add_argument('traces',type=Path)
p.add_argument('save',type=Path)
a=p.parse_args()
root=Path('/usr/share/fonts/truetype/dejavu')
def font(s,m='Sans'):
    return ImageFont.truetype(str(root/('DejaVu'+m+'.ttf')),s)
c=Image.new('RGB',(2688,1692),'#141415')
d=ImageDraw.Draw(c)
ivory='#f6ead4';copper='#e19b64';grey='#bbb9b0';gold='#efc775'
def text(x,y,t,z=36,col=ivory,face='Sans'):
    d.text((x,y),t,font=font(z,face),fill=col,anchor='lt')
def rule(y): d.line((66,y,c.width-66,y),fill='#73553b',width=2)
text(66,49,'Devour keeps the hero’s bonuses intact',58,ivory,'Serif')
text(2057,60,'RUSMERMAID   /   FACTORY   7B',30,copper,'Sans-Bold')
text(68,132,'Controlled Hotseat test     •     20 Attack and 15 Defense on the test creature     •     Hero adds 20 Attack and 17 Defense',34,grey)
rule(206)
for r,(k,unit) in enumerate([('invoice','Devourer'),('receipt','Copperjaw')]):
    lines=(a.traces/(k+'-trace.txt')).read_text().splitlines()
    ret=[]
    for ln in lines:
        if '  BEFORE ' not in ln and '  RETURN ' not in ln:continue
        row=dict(re.findall(r'(\w+)=([^ ]+)',ln))
        assert tuple(row[t] for t in ['id','side','slot','count','hp','top','shots','hex','ghost','valid'])==('1','1','0','37','1110','30','12','99','false','true')
        ret.append((int(row['attack']),int(row['defense'])))
    assert ret==[(40,32),(30,25),(30,25),(25,21),(25,21),(25,21)]
    y=237+670*r
    text(68,y,unit,36,gold,'Sans-Bold')
    text(461,y+6,'Original unit panel at 1×     /     Attack, Defense and Shots at 3×',27,grey)
    text(1999,y+6,'37 Monks    •    1,110 HP    •    12 shots',29,ivory)
    for j,(tag,label) in enumerate(zip(['before','first','second','third'],['Before capture','First release','Second release','Third release'])):
        im=Image.open(a.images/(k+'-'+tag+'.png')).convert('RGB')
        assert im.size==(800,600)
        x=68+645*j
        field=im.crop((167,141,633,459))
        assert field.size==(466,318)
        detail=im.crop((294,185,493,244)).resize((597,177),Image.Resampling.NEAREST)
        score=ret[2*j-1 if j else 0]
        if r==0:
            text(x,y+64,label,29,ivory)
            text(x+408,y+62,'%d / %d'%score,31,copper,'SansMono-Bold')
        off=108 if r==0 else 60
        c.paste(field,(x+65,y+off))
        c.paste(detail,(x,y+off+330))
    if r==0: rule(y+off+521)
rule(1515)
text(68,1550,'The hero’s full bonus stays in place. The creature retains half its points after one release and a quarter after two, rounded up.',30)
text(68,1618,'VCMI 1.8   ·   4255aa3   ·   Linux   ·   Isolated 100% test copy   ·   Normal chances are 20% and 30%   ·   Private verification only',27,grey)
a.save.parent.mkdir(exist_ok=True,parents=True)
c.save(a.save)
