"""Side-by-side evidence from unscaled 800×600 Linux captures.
This private report is separate from the install and source downloads.
No game data is embedded in this script.
"""
import hashlib,argparse
from pathlib import Path
from PIL import Image
from coppersmith import Card,IVORY,GOLD,WASH,COPPER,SMOKE
def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()
TITLES=['Gantry','Upgraded Gantry','Adventure map']
def compare(off,on,out,trial):
    out.mkdir(exist_ok=True,parents=True)
    record={}
    def read(k,j):
        tag=names[k]
        path=(on if j else off)/(('on-' if j else 'off-')+tag+'.png')
        src=Image.open(path).convert('RGB')
        assert src.size==(800,600),path
        record[path.name]=sha(path)
        return src
    for full in (True,False):
        names=('town-clean','up-clean','map')
        w,h=(800,600) if full else (256*3,182*3)
        center=2*w+184
        pitch=h+83
        sheet=Card(center,200+pitch*3+110)
        sheet.heading('The Gantry in Factory' if full else 'Gantry detail',
            'Native client frames' if full else 'Integer scale, 3×',('STUDY' if trial else 'HOTSEAT')+'    /    LINUX  1.8')
        for k,t in enumerate(TITLES):
            high=200+k*pitch
            for j in (0,1):
                x=68+j*(w+48)
                caption='Stock Factory'if not j else 'Devourer enabled'
                sheet.txt(x,high+39,t,29,IVORY,'Serif',maxw=355)
                sheet.txt(x+w,high+40,caption,23,GOLD if j else SMOKE,'Sans','rm')
                pic=read(k,j)
                if not full:
                    a,b=(383,155) if k<2 else (139,108)
                    pic=pic.crop((a,b,a+256,b+182))
                sheet.art(pic,x+w//2,high+73+h//2,1 if full else 3,True)
        sheet.foot('Same Hotseat map in two profiles. Screenshots preserve the original town and adventure-map layers.')
        sheet.write(out/('Factory-Gantry-'+('1x'if full else'3x')+'.png'))
    names=('recruit','up-recruit','7aup')
    sheet=Card(1632,1650)
    sheet.heading('Recruiting at the Gantry','7B alongside the unchanged 7A branch','LINUX   /   VCMI 1.8')
    titles=('Base','Upgrade','Crimson Couatl')
    for k,t in enumerate(titles):
        top=204+k*449
        for j in (0,1):
            x=68+j*765
            sub='Devourer enabled' if j else 'Stock Factory'
            sheet.txt(x,top+26,t,29,IVORY,'Serif')
            sheet.txt(x+730,top+26,sub,22,GOLD if j else SMOKE,'Sans','rm')
            pic=read(k,j)
            sheet.art(pic.crop((35,0,765,376)),x+365,top+247,1,True)
    sheet.foot('Native recruitment windows. Both Gantry forms share the original stock building slots.')
    sheet.write(out/'Factory-Recruitment-1x.png')
    (out/'Control-images.sha256').write_text(''.join(f'{value}  {key}\n' for key,value in sorted(record.items())))
if __name__=='__main__':
    p=argparse.ArgumentParser()
    for k in ('off','on','out'):p.add_argument(k,type=Path)
    p.add_argument('--trial',action='store_true')
    compare(**vars(p.parse_args()))
