"""Private steam height check. The dependency's decoded frames are optional reference
inputs for the comparison board. All height measurements use native sprite pixels.
"""
from pathlib import Path
import sys,json,argparse
import numpy as np
from PIL import Image
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'sprites'))
import defio,jet
from resolve import CENTRE
from coppersmith import Card,IVORY,WASH,GOLD,SMOKE,RUST
R=Image.Resampling
def measure(frames,source):
    info=max(frames,key=lambda d:(d['rise'],d['pixels']))
    print(source,'|',len(frames),'poses | tallest',info['rise'],'px, frame',info['index'],'rim',info['rim'],flush=True)
    return dict(source=source,rise=info['rise'],rim=info['rim'],top=info['top'],index=info['index'],samples=frames)
def stock(root,stem,name):
    cfg=json.loads((root/(stem+'.json')).read_text())
    frames=sorted([d for d in cfg['images'] if d['group']==1],key=lambda d:d['frame'])
    assert len(frames)==19
    cells=[]
    for d in frames:
        path=root/stem/d['file']
        ip=Image.open(path)
        assert ip.mode=='P' and ip.size==(450,400)
        cells.append((np.asarray(ip),bytes(ip.getpalette())))
    # In frame 16 the steam has separated. The native rim is the
    # uppermost solid metal of the pipe after the clear interval.
    x=184 if stem=='CDREAD' else 183
    occupied=np.any(cells[16][0][:,x-4:x+8]>7,axis=1)
    candidates=np.nonzero(occupied & (np.arange(len(occupied))>145))[0]
    rim=int(candidates.min())
    assert not any(occupied[rim-8:rim])
    info=[]
    for j,(p,_) in enumerate(cells):
        y=np.nonzero(p[:rim]>7)[0]
        top=int(y.min()) if y.size else rim
        info.append(dict(index=j,top=top,rim=rim,rise=rim-top,pixels=int(len(y))))
    report=measure(info,name)
    c,pal=cells[report['index']]
    return report,defio.rgba(pal,c)

def own(root,game,stem,name):
    info=[]
    if game:pal,cel=defio.read(game/(stem+'.def'))
    for j in range(21):
        i=j+25
        desc=json.loads((root/name/('vent-%03d.json'%i)).read_text())
        fields={'steam':0,'pixels':0}
        mask=np.zeros((400,450),bool)
        jet.apply(root,name,i,np.empty((0,3),'u1'),mask,np.zeros_like(mask),fields,CENTRE)
        shift=round(CENTRE[1]-desc['ground'][1])
        rim=round(min(v[1]for v in desc['vents'])+shift)
        y=np.nonzero(mask[:rim])[0]
        top=int(y.min()) if y.size else rim
        rec=dict(index=j,pose=i,top=top,rim=rim,rise=rim-top,pixels=int(len(y)))
        if game:
            body=cel[1,j][1]>7
            assert np.all(body[:min(rim-36,top+18)][mask[:min(rim-36,top+18)]])
            if rec['rise']>=100:assert np.nonzero(body)[0].min()==top
            rec['indices_sha256']=defio.sha(cel[1,j][1].tobytes())
        info.append(rec)
    report=measure(info,name)
    return report,defio.rgba(pal,cel[1,report['index']][1]) if game else None
def art(data,path):
    b=Card(1920,1296)
    b.heading('Steam above the flue','Tallest release in each inspection cycle','FACTORY   /   PRESSURE')
    top=292
    baseline=1087
    for j,(r,img)in enumerate(data):
        unit=r['source']
        cx=292+j*445
        accent=IVORY if j<2 else GOLD
        b.txt(cx,243,unit,34,accent,'Serif','mm')
        # All four cels stand on the same battle ground line. The short
        # models have lower outlets. Marks indicate the measured span only.
        foot=251 if j<2 else CENTRE[1]
        y0=baseline-3*foot
        crop=img.crop((150,16,287,277))
        frame=crop.resize((crop.width*3,crop.height*3),R.NEAREST)
        b.d.rounded_rectangle((cx-208,top,cx+208,1169),5,fill='#29231F',outline='#4a3a2c')
        b.pic.paste(frame,(cx+(150-218)*3,y0+48),frame)
        edge=cx-180
        y1=y0+3*r['top'];y2=y0+3*r['rim']
        for y in (y1,y2):
            b.d.line((edge-5,y,edge+16,y),fill=accent,width=2)
        b.d.line((edge,y1,edge,y2),fill=accent,width=1)
        b.txt(cx+166,345,str(r['rise'])+' px',22,accent,'SansMono','rm')
        b.txt(cx+165,383,'Group 1   /   %02d'%r['index'],17,WASH,'SansMono','rm')
    b.foot('Native vertical span at 3×. Each mark runs from the higher exhaust rim to the last visible steam pixel.')
    b.write(path)
def run(plates,out,factory=None,sprites=None):
    out.mkdir(exist_ok=True,parents=True)
    controls=[];ours=[]
    if factory:
        for stem,name in [('CDREAD','Dreadnought'),('CJUGGER','Juggernaut')]:
            controls.append(stock(factory,stem,name))
    for stem,name in [('DEVOUR','Devourer'),('COPJAW','Copperjaw')]:
        ours.append(own(plates,sprites,stem,name))
    if controls:
        for (first,_),(second,_) in zip(controls,ours):
            delta=second['rise']-first['rise']
            print(second['source'],'rise difference',delta,flush=True)
            assert 0<delta<=10
            second['difference']=delta
    (out/'Steam-height.json').write_text(json.dumps([rec for rec,_ in controls+ours],indent=1)+'\n')
    if controls and sprites:art(controls+ours,out/'Steam-height.png')
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('plates',type=Path)
    p.add_argument('out',type=Path)
    p.add_argument('--factory',type=Path,help='optional private Factory sprites/hota/factory/creatures/battle')
    p.add_argument('--sprites',type=Path,help='optional game Sprites/devourer directory')
    run(**vars(p.parse_args()))
