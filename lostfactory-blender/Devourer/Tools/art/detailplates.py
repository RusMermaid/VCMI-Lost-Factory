"""Turn native inspection camera passes into matched photographic plates.

Generate the input with Blender and blender/detail.py. The raw images, the
untouched .blend, and the per-take camera records remain separate inputs.
The output resolution is always the full pixel grid of the input render.
"""
from pathlib import Path
import argparse,hashlib,json
import numpy as np
from PIL import Image,ImageFilter
from studio import image,byte,haze,bloom,smooth

def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()

def make(raw,masters,out,cache,oidn,pilot):
    meta=json.loads(raw.with_suffix('.json').read_text())
    name=meta['unit']
    kind=meta['shot']
    assert name in ['Devourer','Copperjaw'] and name==raw.parent.name
    assert kind in ['Lens','Mouth','Lamp','Valve','Tread','Bridle','MouthA','MouthB','MouthC'] and kind==raw.stem
    assert meta['sha256']==sha(raw)
    assert meta['master']==sha(masters/(name+'.blend'))
    n=meta['size']
    if not pilot:assert n>=1920 and meta['samples']>=48
    # Larger exposure budgets retain more of the actual surface structure.
    weight=.875 if meta['samples']>=48 else .969
    slug=name+'-'+kind
    seed=meta['sha256'][:17]
    clean=image(raw,cache/(slug+'-'+seed+'.png'),oidn,weight)
    assert clean.size==(n,n)
    cut=np.asarray(clean.getchannel('A'),dtype='f')/255
    assert np.mean(cut)>.107 and np.max(cut)==1.
    rgb=np.asarray(clean.convert('RGB'),dtype='f')
    back=haze(n,n)*.62 if cut.min()<1 else np.zeros_like(rgb)
    art=back+(rgb-back)*cut[...,None]
    if kind=='Lamp':
        # Local halation only on a warm lit core. The cage, glass and real
        # lamp emitter are all present in the original photo pass.
        y,x=np.ogrid[:n,:n]
        core=smooth(236,255,rgb[:,:,0])*smooth(159,221,rgb[:,:,1])*smooth(45,115,rgb[:,:,0]-rgb[:,:,2])*cut
        core*=(x>n*.25)&(x<n*.75)&(y>n*.23)&(y<n*.76)
        assert core.sum()>.003*n*n
        cx=(x*core).sum()/core.sum()
        cy=(y*core).sum()/core.sum()
        art=bloom(art,cut,cx,cy,n*.173,18)
    plate=Image.fromarray(byte(art)).filter(ImageFilter.UnsharpMask(.7,13,6))
    out.mkdir(exist_ok=True,parents=True)
    target=out/(slug+'.png')
    plate.save(target,compress_level=5)
    meta.update(plate=sha(target),coverage=round(float(cut.mean()),4),strength=weight)
    (cache/(slug+'.json')).write_text(json.dumps(meta,indent=2)+'\n')
    print(slug,meta['pose'],n,meta['samples'],meta['coverage'],meta['plate'],flush=True)

def main():
    p=argparse.ArgumentParser()
    p.add_argument('masters',type=Path)
    p.add_argument('out',type=Path)
    p.add_argument('cache',type=Path)
    p.add_argument('raw',nargs='+',type=Path)
    p.add_argument('--oidn',required=True)
    p.add_argument('--pilot',action='store_true')
    a=p.parse_args()
    for raw in a.raw:make(raw,a.masters,a.out,a.cache,a.oidn,a.pilot)
if __name__=='__main__':main()
