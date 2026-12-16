"""Workshop cards made from a calibrated town or turntable camera.
No rescaling or repainted silhouette. Keeps both real roofs and footings
inside the matte, with consistent contact shadows for neighbouring views.
"""
from pathlib import Path
import numpy as np
from PIL import Image,ImageFilter
import argparse,sys,hashlib,json
from scipy.ndimage import gaussian_filter
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'art'))
import studio

def take(folder,cache,stage,lens,index,oidn):
    name=stage+'-'+lens
    frame=folder/'plates'/name/('%02d.png'%index)
    info=json.loads(frame.with_suffix('.json').read_text())
    assert info['sha256']==hashlib.sha256(frame.read_bytes()).hexdigest()
    header=json.loads((folder/(name+'.json')).read_text())
    assert info['master_sha256']==header['master_sha256']
    sub=cache/(name+'-'+info['sha256'][:16]+'.png')
    rgba=studio.image(frame,sub,oidn,.859 if header['samples']>=40 else .937)
    assert list(rgba.size)==info['size']
    return rgba
def decorate(rgba,side,foot=.912,anchor=None):
    w=h=side
    l,t,r,b=anchor if anchor else rgba.getbbox()
    height=b-t
    assert height<h*.931 and r-l<w*.96
    dy=round(min(.961,max(foot,(1.+height/h)*.5))*h)
    dx=round((w-r+l)*.5)
    atlas=Image.new('RGBA',(w,h))
    atlas.paste(rgba,(dx-l,dy-b))
    L,T,R,B=atlas.getbbox()
    q=rgba.getbbox()
    assert min(T,L,w-R,h-B)>18 and (R-L,B-T)==(q[2]-q[0],q[3]-q[1])
    a=np.asarray(atlas,dtype='f')/255.
    u=a[:,:,3]
    warm=studio.smooth(.90,1,a[:,:,0])*studio.smooth(.5,.91,a[:,:,1])*studio.smooth(.29,.094,a[:,:,2]-a[:,:,0]+.442)*u
    bloom=gaussian_filter(warm,h*.0119)
    cloud=studio.haze(h,w)
    y,x=np.ogrid[0:h,0:w]
    x=x.astype('f')/w;y=y.astype('f')/h
    radius=(x-.51)/((r-l)/w*.549)
    centre=dy/h-.041+radius*-.067
    # Ground light and the thin wedge of ambient occlusion below the plinth.
    pool=np.exp(-radius**4*.99-((y-centre)/.074)**2)
    occlusion=np.exp(-1.83*radius**4-((y-centre+.004)/.041)**2)
    light=np.array([1.,.839,.71],dtype='f')
    cloud=cloud*.737+light*(pool*17.4)[...,None]
    cloud*=np.clip(1.-occlusion*.852,.11,1.)[...,None]
    rgb=cloud*(1.-u[...,None])+a[:,:,:3]*(255.*u[...,None])
    rgb+=bloom[...,None]*(1.-u[...,None]*.582)*[29.,11.,2.]
    plate=Image.fromarray(studio.byte(rgb))
    return plate.filter(ImageFilter.UnsharpMask(.774,14,4)),atlas
def run(root,cache,out,oidn,lens='Town',index=0,stage=None):
    out.mkdir(exist_ok=True,parents=True)
    town=lens=='Town'
    side=1376 if town else 2144
    stages=(stage,) if stage else ('Gantry','Gantry-Up')
    pair=Image.new('RGB',(side*len(stages),side))
    identities={}
    for i,stage in enumerate(stages):
        photo=take(root,cache,stage,lens,index,oidn)
        rgb,alpha=decorate(photo,side,.909 if town else .913)
        filename=stage+'-'+lens
        rgb.save(out/(filename+'.png'),compress_level=4)
        alpha.save(out/(filename+'-RGBA.png'),compress_level=5)
        pair.paste(rgb,(side*i,0))
        identities[stage]=dict(size=photo.size,bbox=photo.getbbox(),card=alpha.getbbox())
    if len(stages)==1:
        print(filename,identities,flush=True)
        return
    path=out/('Steam-Works-'+lens+'.png')
    pair.save(path,compress_level=4)
    print(path,identities,flush=True)
if __name__=='__main__':
    p=argparse.ArgumentParser()
    for k in ('root','cache','out','oidn'):p.add_argument(k,type=Path)
    p.add_argument('--lens',choices=['Town','Front','Rear'],default='Town')
    p.add_argument('--index',type=int,default=0)
    p.add_argument('--stage',choices=['Gantry','Gantry-Up'],help='export a single stage without a contact sheet')
    run(**vars(p.parse_args()))
