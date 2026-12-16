"""Build an editable, render-free source kit for the original creature DEFs.

For each included pose store the exact resampling from the 1664-pixel plate
at TWO true precisions. Colour is RGBA at the game sampling grid. Detail is
three times as wide and high, used by the optical and relief code only. Metal
holds independent coverage, R=gold G=rolled copper B=annealed copper. Shadow
and high-pressure steam remain independent and at their raw resolutions.
Use Colour for paint changes and touch Detail and Metal where needed.

The ordinary compiler recognises Press.json under --plates. Only the raw
build path is used for the first release, then the kit must rebuild that
same file byte-for-byte before distribution. No installed game is needed.
"""
from pathlib import Path
import argparse,json,shutil
import numpy as np
from PIL import Image
from defio import sha
R=Image.Resampling
SHOTS={'Battle':(166,184),'Map':(92,99)}

def write(path,im):
    if path.is_file():
        before=Image.open(path)
        assert im.mode==before.mode and im.size==before.size and im.tobytes()==before.tobytes(),path
        return
    path.parent.mkdir(parents=True,exist_ok=True)
    im.save(path,compress_level=4)
def copy(f,b):
    b.mkdir(parents=True,exist_ok=True)
    dst=b/f.name
    if not dst.exists():shutil.copyfile(f,dst)
    assert sha(dst.read_bytes())==sha(f.read_bytes())
def picture(root,unit,frame,onmap,size):
    stem='%03d.png'%frame
    key='Map' if onmap else 'Battle'
    d=root/unit/key
    assert size==SHOTS[key]
    def load(layer,mode,scale):
        im=Image.open(d/layer/stem);im.load()
        assert im.size==(size[0]*scale,size[1]*scale) and im.mode==mode,(d,layer,stem)
        return im
    fg=load('Colour','RGBA',1)
    hi=load('Detail','RGBA',3)
    gold,rolled,hot=(np.asarray(c,dtype='f')/255. for c in load('Metal','RGB',1).split())
    return fg,hi,(gold,np.clip(rolled+hot,0.,1.))

def record(unit,folder,work,shade,i):
    from resolve import getplate
    art,shadow,m=getplate(folder,unit,i)
    name='%03d.png'%i
    here=folder/unit
    copy(here/('%03d.shadow.png'%i),work/unit)
    for shot,size in SHOTS.items():
        if shot=='Map' and not (shade/unit/name).exists():continue
        d=work/unit/shot
        write(d/'Colour'/name,art.resize(size,R.LANCZOS))
        write(d/'Detail'/name,art.resize((3*size[0],3*size[1]),R.LANCZOS))
        layers=[]
        for family in ('gold','copper','annealed'):
            file=here/(family+'-'+name)
            assert sha(file.read_bytes())==m[family+'_sha256']
            src=Image.open(file)
            assert src.size==art.size and src.mode=='L'
            layers.append(src.resize(size,R.LANCZOS))
        write(d/'Metal'/name,Image.merge('RGB',layers))
    # The metadata is the last commit. Incomplete frames are never picked up.
    copy(here/('%03d.json'%i),work/unit)

def make(folder,work,shade,partial=False,verify=False):
    from resolve import part
    assert not (folder/'Press.json').exists()
    assert folder.resolve()!=work.resolve()
    work.mkdir(parents=True,exist_ok=True)
    kit={'format':1,'native':'Colour','detail':'Detail','material':'Metal','channels':['gold','copper','annealed'],
         'master':1664,'map':[92,99],'battle':[166,184]}
    stamp=work/'Press.json'
    if not stamp.exists():stamp.write_text(json.dumps(kit,indent=2)+'\n')
    assert json.loads(stamp.read_text())==kit
    for unit in ('Devourer','Copperjaw'):
        src=folder/unit
        dst=work/unit
        copy(src/'optics.json',dst)
        for i in range(25,46):
            a=src/('vent-%03d.png'%i)
            j=a.with_suffix('.json')
            assert sha(a.read_bytes())==json.loads(j.read_text())['sha256']
            copy(a,dst);copy(j,dst)
        count=maps=fresh=0
        for i in range(1,281):
            index='%03d.json'%i
            if partial and not (src/index).is_file():continue
            if not (dst/index).is_file():
                record(unit,folder,work,shade,i)
                fresh+=1
            assert sha((src/index).read_bytes())==sha((dst/index).read_bytes())
            count+=1
            wide=(shade/unit/('%03d.png'%i)).is_file()
            maps+=int(wide)
            if verify:
                probes=[(None,False)]
                if wide:probes.append((shade,False))
                if i==118:probes.append((shade,True))
                for ground,left in probes:
                    args=dict(unit=unit,f=i,mapdir=ground,mirror=left,attack=i==118)
                    reference=part(folder,**args)
                    candidate=part(work,**args)
                    for a,b in zip(reference[:3],candidate[:3]):
                        assert np.array_equal(a,b),(unit,i,ground,'rendered pixels')
                    assert reference[3]==candidate[3],(unit,i,'metadata')
            if count%24==0:print(unit,count,'poses',maps,'map',fresh,'added',flush=True)
        if not partial:assert count==280 and maps>=38
        print('PASS',unit,count,'poses',maps,'map',fresh,'added',sum(f.stat().st_size for f in dst.rglob('*') if f.is_file()),flush=True)
if __name__=='__main__':
    p=argparse.ArgumentParser()
    for key in ('folder','work','shade'):p.add_argument(key,type=Path)
    p.add_argument('--partial',action='store_true')
    p.add_argument('--verify',action='store_true')
    make(**vars(p.parse_args()))
