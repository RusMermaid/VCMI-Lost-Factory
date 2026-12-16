"""Projection-matched GIFs of the moving platforms and the open-sided works.
The two original town exposures appear at the same model scale as one another.
A film cache avoids compositing the same exposures twice.
"""
from pathlib import Path
import sys,json,hashlib,argparse,numpy as np
from PIL import Image,ImageFilter
from scipy.ndimage import gaussian_filter
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'art'))
import flywheel,game,photograph,palette
R=Image.Resampling
def deliver_gif(f,frames,tick=150):
    f.parent.mkdir(exist_ok=True,parents=True)
    frames=palette.reduce(frames)
    frames[0].save(f,save_all=True,append_images=frames[1:],duration=tick,loop=0,disposal=1,optimize=False)
    proof=Image.open(f)
    assert proof.n_frames==len(frames) and proof.info['loop']==0
    views=set()
    for i in range(proof.n_frames):
        proof.seek(i);assert proof.info['duration']==tick
        views.add(hashlib.sha256(proof.convert('RGB').tobytes()).digest())
    assert len(views)==len(frames)
    print('PASS',f,len(views),proof.size,tick*len(views),'ms',flush=True)
def town(a,key,i):
    src=flywheel.fetch(a.src,None,key,3*i)
    info=src[-1]
    side=a.scale*172
    assert side<=flywheel.WIDTH
    if a.film:
        image=a.film/key/('%02d.png'%(3*i))
        meta=flywheel.read(image.with_suffix('.json'))
        assert meta['entry']==info and meta['sha256']==flywheel.sha(image)
        full=Image.open(image)
    else:full=flywheel.expose(src,a.oidn)
    assert full.size==(flywheel.WIDTH,)*2
    return full.resize((side,side),R.LANCZOS)
def field(a,i):
    # The game supplies the team flag. This sheet shows only the source
    # architecture and motion, before a player's flag is applied.
    key='Gantry-Map'
    hdr=flywheel.read(a.src/(key+'.json'))
    anchor=flywheel.read(a.src/'plates'/key/'00.json')['bounds']
    info=flywheel.read(a.src/'plates'/key/('%02d.json'%i))
    assert tuple(info['size'])==(768,768) and info['frame']==i and hdr['scale']==8
    assert info['master_sha256']==hdr['master_sha256']
    art=photograph.take(a.src,a.cache,'Gantry','Map',i,a.oidn)
    assert art.mode=='RGBA' and tuple(info['bounds'])==art.getbbox()
    # Sample the same little chimney eddies as in the map DEF. The translucent
    # plate goes behind the machinery, with no synthetic light over the foot.
    vents=[(x*2,y*2)for x,y in hdr['vents']]
    op,shine=game.vapour((192,192),vents,i,25,.73*2)
    hot=78.+131.*np.clip(shine,.18,.88)
    mask=np.clip(1.-np.exp(-op*.88),0.,.92)
    surface=np.array([1.033,1.01,.987],dtype='f')*hot[...,None]
    smoke=Image.fromarray(photograph.studio.byte(np.dstack([surface,mask*255]))).resize(art.size,R.BICUBIC)
    rgba=Image.alpha_composite(smoke,art)
    rgb,alpha=photograph.decorate(rgba,816,.903,anchor)
    side=a.scale*102
    print('Map exposure',i,'bounds',alpha.getbbox(),flush=True)
    return rgb.resize((side,side),R.LANCZOS)
def pair(left,right):
    assert left.size==right.size
    board=Image.new('RGB',(left.width*2,left.height))
    board.paste(left,(0,0));board.paste(right,(left.width,0))
    return board
def main(a):
    a.dst.mkdir(exist_ok=True,parents=True)
    a.cache.mkdir(exist_ok=True,parents=True)
    if a.inspect:
        q=field(a,0) if a.inspect=='map' else pair(town(a,'Gantry',0),town(a,'Gantry-Up',0))
        q.save(a.dst/('Test-'+a.inspect+'.png'))
        return
    if not a.map_only:
        frames=[town(a,'Gantry',i)for i in range(30)]
        deliver_gif(a.dst/'Lantern-Escalator.gif',frames)
        if a.one:return
        for i,first in enumerate(frames):frames[i]=pair(first,town(a,'Gantry-Up',i))
        deliver_gif(a.dst/'Steam-Works.gif',frames)
    if a.overland or a.map_only:
        scenes=[field(a,i)for i in range(25)]
        deliver_gif(a.dst/'Wasteland-Escalator.gif',scenes,180)
if __name__=='__main__':
    p=argparse.ArgumentParser()
    for name in ('src','dst','cache','oidn'):p.add_argument(name,type=Path)
    p.add_argument('--one',action='store_true')
    p.add_argument('--overland',action='store_true')
    p.add_argument('--map-only',action='store_true')
    p.add_argument('--film',type=Path)
    p.add_argument('--inspect',choices=['map','town'])
    p.add_argument('--scale',type=int,default=5,choices=[2,3,4,5,6])
    main(p.parse_args())
