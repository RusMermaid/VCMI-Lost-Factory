"""Finish the 48 by 36 effect marker on its own native grid.
Only the two or three wisps escaping from the inclined outlet and the glint
on the locknut are drawn by hand. The brass spring, body and iron pipe are
the downsampled orthographic render from regulator.py.
"""
from pathlib import Path
import json,hashlib,argparse,numpy as np
from PIL import Image,ImageFilter
from resolve import u8,graded
from highlights import relief
R=Image.Resampling
def sha(f):return hashlib.sha256(f.read_bytes()).hexdigest()
def build(folder,dst):
    info=json.loads((folder/'valve.json').read_text())
    f=folder/'valve.png'
    assert info['sha256']==sha(f)
    raw=Image.open(f)
    assert raw.mode=='RGBA' and raw.size==(576,432)
    size=(48,36)
    im=raw.resize(size,R.LANCZOS)
    fine=raw.resize((144,108),R.LANCZOS)
    a=np.asarray(im.getchannel('A')).copy()
    data=graded(im,False,.654,.34)
    v=relief(data,None,fine,a>201,False)
    colors=Image.fromarray(u8(v)).filter(ImageFilter.UnsharpMask(.781,35,3))
    pixel=np.array(colors)
    a[a<48]=0
    pixel[a==0]=0
    a[a>190]=255
    # The spokes and the rolled lip are thinner than the diffuse texture
    # grain. Follow their exact coverage and keep a warm midtone on the bow.
    x,y=map(round,info['centre'])
    v,u=np.indices(a.shape)
    r=np.hypot((u-x)*1.023,v-y)
    warm=(pixel[...,0].astype('f')-pixel[...,2])>10
    copper=warm&(r<13.8)&(r>3.6)&(a>60)
    level=pixel@[.24,.62,.14]
    from swatch import COPPER,WEIGHTS
    curve=np.interp(level,[0,27,53,79,134,218,255],[0,32,75,107,158,219,245])
    idx=np.searchsorted((COPPER[:-1]+COPPER[1:].astype('f'))@WEIGHTS*.5,curve)
    pixel[copper]=COPPER[idx][copper]
    for i,j,rgb in [(-1,-1,'fff19f'),(1,1,'462d0d'),(0,0,'fffbd3')]:
        pixel[y+j,x+i]=tuple(bytes.fromhex(rgb))
    x,y=map(round,info['tip'])
    # Tonal wisps break upwards against the recessed battle effect tray.
    for i,j,grey,cover in [(0,0,243,209),(0,-1,219,193),(1,-1,250,226),
             (2,-1,200,110),(1,-2,252,203),(2,-2,211,184),
             (3,-2,207,108),(1,-3,188,103),(2,-3,238,172),(3,-3,242,156),
             (4,-3,223,81),(5,-3,192,55),(4,-2,195,49),(3,-4,243,81),
             (2,-4,238,112),(1,-4,233,49),(6,-2,223,70)]:
        assert 0<x+i<47 and 0<y+j<35,(i,j,x,y)
        c=np.array([grey-3,grey,grey+3],dtype='f')
        old=a[y+j,x+i]/255
        alpha=cover/255+(1-cover/255)*old
        pixel[y+j,x+i]=u8((c*cover/255+pixel[y+j,x+i]*(old*(1-cover/255)))/alpha)
        a[y+j,x+i]=round(alpha*255)
    art=Image.fromarray(pixel);art.putalpha(Image.fromarray(a))
    assert not np.any(a[[0,-1]]) and not np.any(a[:,[0,-1]])
    dst.mkdir(parents=True,exist_ok=True)
    icon=dst/'valve.png'
    assert f.resolve()!=icon.resolve()
    art.save(icon,optimize=True)
    over=Image.new('RGB',(96,36),'#24170f');over.paste('#9c7149',(48,0,96,36))
    for x in (0,48):over.paste(art,(x,0),art)
    over.resize((672,252),R.NEAREST).save(dst/'Valves-7x.png')
    print('PASS',icon,art.getbbox(),sha(icon))
if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('folder',type=Path);parser.add_argument('dst',type=Path)
    build(**vars(parser.parse_args()))
