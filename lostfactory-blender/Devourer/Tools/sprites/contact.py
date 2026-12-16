"""Full native grids and a separate group index. Optional private controls use
the owner's already-decoded Factory sprites only in a comparison image.
No written labels enter a raw cel or game graphic.
"""
from pathlib import Path
import argparse,csv,json
from PIL import Image
import numpy as np
import defio
from compile_art import STEM
CROP=(148,120,316,288)
JET=(CROP[0],4,CROP[2],CROP[3])
TILE=CROP[2]-CROP[0]
F=Image.Transpose.FLIP_LEFT_RIGHT
R=Image.Resampling
def book(opts,stem):
    m=json.loads((opts.guide/(stem+'.json')).read_text())
    assert opts.preview or not m['draft']
    path=opts.sprites/m['definition']
    assert defio.sha(path.read_bytes())==m['def_sha256']
    pal,cels=defio.read(path,tuple(m['signature']))
    data={}
    tall={line['group'] for line in m['frames'] if 'relief_pass' in line}
    for rec in m['frames']:
        g,j=rec['group'],rec['cel']
        n,q=cels[g,j]
        assert n==rec['name'] and rec['indices_sha256']==defio.sha(q.tobytes())
        u=defio.rgba(pal,q)
        if u.width==450:
            l,t,r,b=u.getbbox()
            box=JET if g in tall else CROP
            assert box[0]<l and box[1]<t and box[2]>r and box[3]>b,(stem,g,j,(l,t,r,b),box)
            u=u.crop(box)
        data.setdefault(g,[]).append((u,rec))
    return data
def sequence(values):
    if len(values)==1:return str(values[0])
    steps=np.diff(values)
    if np.all(steps==steps[0]) and steps[0]!=0:
        return f'{values[0]}–{values[-1]}'+(f' (step {int(steps[0])})' if abs(steps[0])>1 else '')
    return ' '.join(map(str,values))
def sheets(opts,unit,frames,adv):
    (opts.out/'battle').mkdir(exist_ok=True,parents=True)
    (opts.out/'adventure').mkdir(exist_ok=True)
    sheet=Image.new('RGBA',(TILE*24,sum(line[0][0].height for line in frames.values())))
    prev=0
    index=[]
    for row,(k,clips) in enumerate(frames.items(),1):
        f=[r['frame'] for _,r in clips]
        n=clips[0][1]['clip']
        label={0:'Travel',1:'Mouseover and fidget',2:'Standing idle',3:'Hit',4:'Guard',5:'Collapse',
            7:'Turn towards centre',8:'Turn out',11:'High bite',12:'Straight bite',13:'Low bite',
            18:'Swallow, special slot',20:'Beginning of move',21:'End of move',22:'Stationary wreck',
            24:'Restart, engine recovery slot',25:'Motionless',30:'High bite and vent',31:'Front bite and vent or automatic release',32:'Low bite and vent'}[k]
        h=clips[0][0].height
        index.append([row,k,len(clips),label,sequence(f),prev,TILE,h,CROP[0],CROP[3]-h])
        for j,(u,rec) in enumerate(clips):
            assert j==rec['cel']
            assert u.width==TILE and u.height==h
            sheet.paste(u,(j*TILE,prev))
        prev+=h
        if opts.cels:
            folder=opts.cels/unit/('%02d-%s'%(k,n.replace(' ','-')))
            folder.mkdir(exist_ok=True,parents=True)
            for im,rec in clips:im.save(folder/('%03d.png'%rec['cel']))
    sheet.save(opts.out/'battle'/(unit+'-Battle.png'))
    columns=10;grid=Image.new('RGBA',(96*columns,64*4))
    for j,(im,rec) in enumerate(adv[0]):
        grid.paste(im,(96*(j%columns),64*(j//columns)))
        if opts.cels:
            folder=opts.cels/unit/'Map'
            folder.mkdir(exist_ok=True,parents=True);im.save(folder/('%03d.png'%j))
    for j,side in enumerate('LR',start=38):
        im=Image.open(opts.sprites/('A'+STEM[unit]+side+'.png'))
        assert im.size==(96,64)
        grid.paste(im,(96*(j%columns),64*(j//columns)))
    grid.save(opts.out/'adventure'/(unit+'-Adventure.png'))
    return index
def frieze(opts,table):
    # Eight actors in first-frame idle, no resampling or colour matching.
    # Repeat the same line at the bottom so both facings can be inspected.
    ref=opts.reference
    bg=Image.open(ref/'waste/data/hota/wasteland/battleBackground.png').convert('RGB')
    bg=bg.crop((0,159,800,439))
    for y,mirror in enumerate((False,True)):
        for i,key in enumerate(('CAUTO','CHAUTO','CDREAD','CJUGGER','Devourer','Copperjaw','COUATL','COUATR')):
            x=50+i*100
            if key in table:
                art=table[key][2][0][0];ax=218-CROP[0];ay=252-CROP[1]
            else:
                art=Image.open(ref/'bench'/(key+'.png'));ax=218;ay=251
            if mirror:art=art.transpose(F);ax=art.width-ax
            bg.paste(art,(x-ax,117+y*140-ay),art)
    folder=opts.out/'comparison';folder.mkdir(exist_ok=True)
    bg.save(folder/'Factory-Wasteland-1x.png')
    bg.resize((2400,840),R.NEAREST).save(folder/'Factory-Wasteland-3x.png')
def main(o):
    table={};idx=[]
    for unit,stem in STEM.items():
        table[unit]=book(o,stem)
        records=sheets(o,unit,table[unit],book(o,'A'+stem))
        if idx and not o.preview:assert records==idx
        idx=records
    with (o.out/'Group-index.csv').open('w',encoding='utf-8-sig',newline='') as f:
        writer=csv.writer(f);writer.writerow(['Sheet row','VCMI group','Cels','Use','Blender frames','Top in sheet','Cel width','Cel height','Left in DEF','Top in DEF'])
        writer.writerows(idx)
    if o.reference:frieze(o,table)
if __name__=='__main__':
    p=argparse.ArgumentParser()
    for k in ('sprites','guide','out','cels','reference'):p.add_argument('--'+k,type=Path,required=k in ('sprites','guide','out'))
    p.add_argument('--preview',action='store_true')
    main(p.parse_args())
