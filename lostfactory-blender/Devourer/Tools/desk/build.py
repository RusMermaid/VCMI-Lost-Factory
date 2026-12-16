"""Compose one offline bilingual study from a private installation.
Input is the root containing mod.json. Only the exact named mod assets
are embedded. The terrain is the original landscape in mesa.py.
"""
from pathlib import Path
import base64, json, hashlib, sys, argparse, struct, wave, re
from PIL import Image
BASE=Path(__file__).resolve().parent
sys.path.insert(0,str(BASE.parent/'sprites'))
import defio
import numpy as np
from io import BytesIO

def enc(data):return base64.b64encode(data).decode('ascii')
def sha(data):return hashlib.sha256(data).hexdigest()
def get(f):return json.loads(f.read_text('utf8'))
def put(path,data):
    if path:
        path.parent.mkdir(parents=True,exist_ok=True)
        path.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
def assemble(mod,out,terrain,receipt=None,frame_audit=None,study=False):
    package=get(mod/'mod.json')
    assert package['name']=='Lost Factory' and 'hota.factory' in package['depends']
    root=mod/'Content'
    sprites=root/'Sprites'
    art=sprites/'devourer'
    mapdir=sprites/'hota/factory/mapObjects/dwellings'
    cfg=get(root/'config/devourer/creatures.json')
    units=[cfg[k] for k in ('hota.factory:hotaDreadnought','hota.factory:hotaJuggernaut')]
    assert units[0]['name']['singular']=='Devourer'
    assert units[1]['name']['singular']=='Copperjaw'
    records=[]
    def load(f):
        f=f.resolve()
        assert f.is_relative_to(root.resolve())
        data=f.read_bytes()
        record=dict(name=f.name,sha=sha(data),size=len(data))
        records.append(dict(path=str(f.relative_to(mod.resolve())),**record))
        return dict(**record,data=enc(data))
    def picture(file):
        v=load(file)
        with Image.open(file) as im:v.update(w=im.width,h=im.height)
        return v
    def sound(file):
        data=load(file)
        with wave.open(str(file),'rb')as a:
            assert (a.getsampwidth(),a.getnchannels(),a.getframerate())==(2,1,22050)
            data.update(seconds=a.getnframes()/a.getframerate())
        return data
    panels={}
    russian=get(root/'config/devourer/russian.json')
    names=[russian[f'creatures.hota.factory.{old}.name.singular'] for old in ('hotaDreadnought','hotaJuggernaut')]
    for i,unit in enumerate(units):
        g=unit['graphics']
        panels[i]={key:unit[key]for key in ('attack','defense','hitPoints','speed','cost','damage','growth')}
        panels[i].update(name=unit['name']['singular'],ru=names[i],rate=unit['abilities']['devouring']['val'])
    assert [panels[i]['rate']for i in [0,1]]==[20,30]
    defs={}
    checks={}
    sizes={}
    for unit in units:
        for item in ('animation','map'):
            f=sprites/unit['graphics'][item]
            sizes[f]=((66,450,400),288) if item=='animation' else ((67,96,64),37)
    sizes.update({art/'works/Gantry.def':((71,153,150),30),
                  art/'works/Gantry-Up.def':((71,182,169),30),
                  mapdir/'AVGdread.def':((67,96,96),25),
                  mapdir/'flagport/flagfac8.def':((71,50,50),1)})
    for f,(size,count) in sizes.items():
        d=load(f)
        palette,frames=defio.read(f,size)
        assert len(frames)==count or study,(f,len(frames),count)
        defs[f.stem]=d
        data=[]
        mask=[0,0,0,0]
        for (group,seq),(name,a) in frames.items():
            raw=a.tobytes()
            im=defio.rgba(palette,a)
            if f.stem=='AVGdread':
                assert int((a==5).sum())==42
            data.append([group,seq,name,sha(raw),sha(im.tobytes())])
        checks[f.stem]=data
        print(f.name,len(data),size,flush=True)
    sounds={}
    for unit in ('devourer','copperjaw'):
        for cue in ('startMoving','move','endMoving','attack','wince','defend','killed','cast'):
            sounds[unit+'.'+cue]=sound(root/'Sounds/devourer'/unit/(cue+'.wav'))
    for cue in ['latch','release']:
        sounds[cue]=sound(root/'Sounds/devourer'/(cue+'.wav'))
    imgs={}
    for f in [*(art/(n+'.png') for n in ('devourer-large','devourer-small','copperjaw-large','copperjaw-small','MawBase','MawGilt',
                'Mechanical','MineGuard','Flying','valve','ADEVOURL','ADEVOURR','ACOPJAWL','ACOPJAWR')),
                *(art/'works'/(n+'.png')for n in ('Gantry-bonus','Gantry-hall','Gantry-Up-bonus','Gantry-Up-hall')),
                *(root/'Data/devourer/works'/(n+'.png')for n in ('Gantry-edge','Gantry-Up-edge'))]:
        imgs[f.stem]=picture(f)
    # PNGs live beside the two battle DEFs. The cast effect is never an
    # additional creature animation group and does not replace a source frame.
    sheet=get(art/'Purge.json')
    assert sheet['basepath']=='devourer/Purge/'
    names=sheet['sequences'][0]['frames']
    assert len(names)==29 and names[0]==names[-1]=='pause.png'
    steam=[]
    for filename in names:
        assert re.fullmatch(r'(pause|[0-9]{2})\.png',filename)
        id='relief-'+Path(filename).stem
        steam.append(id)
        if id in imgs:continue
        imgs[id]=picture(art/'Purge'/filename)
        assert imgs[id]['w']==128 and imgs[id]['h']==72
    assert len(set(steam))==19
    assert len({r['path']for r in records})==len(records)
    with Image.open(terrain)as im:assert im.size==(416,302)
    value=dict(version=package['version'],study=study,units=list(panels.values()),
               terrain=enc(terrain.read_bytes()),steam=steam,defs=defs,sounds=sounds,images=imgs)
    raw=json.dumps(value,separators=(',',':'),ensure_ascii=False).replace('<',r'\u003c')
    html=(BASE/'page.html').read_text('utf8')
    for s,k in [('STYLE','skin.css'),('READER','reader.js'),('ASSAY','sampler.js'),('LOGIC','main.js')]:
        assert html.count('@@'+s+'@@')==1
        html=html.replace('@@'+s+'@@',(BASE/k).read_text('utf8'))
    assert html.count('@@PACK@@')==1
    html=html.replace('@@PACK@@',raw)
    assert '@@' not in html and 'http:' not in html and 'https:' not in html
    out.parent.mkdir(parents=True,exist_ok=True)
    out.write_text(html,encoding='utf8')
    put(receipt,dict(name=out.name,version=package['version'],sha=sha(out.read_bytes()),
         bytes=out.stat().st_size,files=records,study=study,terrain=sha(terrain.read_bytes())))
    put(frame_audit,checks)
    print(out,out.stat().st_size,'bytes',len(records),'assets',sum(map(len,checks.values())),'cels')
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('mod',type=Path);p.add_argument('out',type=Path)
    p.add_argument('terrain',type=Path)
    p.add_argument('--receipt',type=Path)
    p.add_argument('--frame-audit',type=Path)
    p.add_argument('--study',action='store_true',help='Accept draft cels for testing and label the page accordingly')
    assemble(**vars(p.parse_args()))
