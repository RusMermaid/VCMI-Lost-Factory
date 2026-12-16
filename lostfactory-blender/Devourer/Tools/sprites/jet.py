"""Quantise the second steam pass to a sparse, rising plume in the native DEF.

The 3-D relief camera projects to exactly twice the battle-camera plate. Steam
is rendered separately so it can rise naturally above an otherwise tight frame.
It is composited behind the actor and does not change its shadow or outline.
"""
import numpy as np,json,hashlib
from scipy.ndimage import gaussian_filter
from functools import lru_cache
from PIL import Image

@lru_cache
def breakup_tile():
    # Blue-noise threshold structure avoids a visible regular grille at 1x.
    u=np.random.default_rng(812864).random((64,64))
    hi=u-gaussian_filter(u,.82,mode='wrap')
    return (np.argsort(np.argsort(hi.ravel())).astype('f').reshape(hi.shape)+.5)*16./hi.size+.5

def apply(root,unit,f,palette,body,mask,stats,anchor):
    png=root/unit/('vent-%03d.png'%f)
    rec=json.loads(png.with_suffix('.json').read_text())
    assert rec['unit']==unit and rec['frame']==f
    assert rec['sha256']==hashlib.sha256(png.read_bytes()).hexdigest()
    im=Image.open(png)
    assert im.size==(rec['size'],)*2 and im.mode=='RGBA'
    assert list(im.getbbox() or [])==(rec['box'] or [])
    stats['relief_pass']=rec['sha256']
    if not rec['box']:return palette
    wh=(332,368)
    plate=np.asarray(im.resize(wh,Image.Resampling.LANCZOS)).astype('f')
    x,y=np.rint(np.array(anchor)-rec['ground']).astype(int)
    value=plate[...,:3]@np.array([.28,.58,.14],'f')
    a=plate[...,3]
    # Keep a structured white core and progressively broken-up grey edges.
    # Ordered dither at the rim is locked to the camera to prevent flicker.
    j,i=np.indices(a.shape)
    threshold=breakup_tile()[j%64,i%64]
    turbulence=np.sin(.448*i+.427*j-f*1.77)*np.cos(.734*i-.411*j+.729*f)
    crosswind=np.sin(.114*i-.268*j+f*.697)*np.cos(.249*i+.228*j-f*.817)
    # The two volumes break up in the air. This taper thins the actual
    # Cycles pass where the vapour spreads and loses pressure.
    height=min(v[1] for v in rec['vents'])-j
    drift=np.clip((height-34)/88.,0.,1.)
    drift=drift*drift*(3.-2.*drift)
    alpha=a*(1.-.483*drift)
    breakup=14.+threshold*(7.6+drift*3.3)+29*turbulence+36*crosswind
    live=(a>16)&(alpha>np.maximum(11.,breakup))
    full=np.zeros((*body.shape,3),dtype='u1')
    full[body]=palette
    jj,ii=np.nonzero(live)
    if jj.size==0:return palette
    cy,cx=jj+y,ii+x
    assert cy.min()>1 and cy.max()<body.shape[0]-1 and cx.min()>1 and cx.max()<body.shape[1]-1
    valid=(~body[cy,cx])&(mask[cy,cx]==0)
    idx=cy[valid],cx[valid]
    trans=alpha[jj[valid],ii[valid]]
    tint=value[jj[valid],ii[valid]]
    # Preserve the volume gradients. Bright glints are only possible in
    # dense, brightly lit sections of the expanding column.
    gray=60.+.664*trans+.27*np.clip(tint-186,-60,70)+28*turbulence[jj[valid],ii[valid]]+21*crosswind[jj[valid],ii[valid]]
    full[idx]=np.clip(np.rint(gray[:,None]*[1.02,.996,.982]),63,251).astype('u1')
    body[idx]=True
    stats['relief_pixels']=int(valid.sum())
    stats['steam']+=int(valid.sum())
    stats['pixels']+=int(valid.sum())
    if valid.any():
        stats['plume_bounds']=[int(cx[valid].min()),int(cy[valid].min()),int(cx[valid].max()+1),int(cy[valid].max()+1)]
    return full[body].copy()
