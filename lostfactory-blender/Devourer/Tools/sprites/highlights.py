"""Resolve a few subpixel metal glints and the actual illuminated lens.
Anything occluded, unlit, or behind a cheek is left to the main render.
"""
from pathlib import Path
import json,numpy as np
from scipy.ndimage import gaussian_filter,maximum_filter,minimum_filter
from functools import lru_cache

def smooth(a,b,q):
    t=np.clip((q-a)/(b-a),0.,1.)
    return t*t*(3-2*t)
def encode(x):return np.uint8(np.clip(np.rint(x),0.,255.))
Y=np.array([.28,.58,.14],dtype='f')
def relief(color,metal,sample,art,up):
    h,w=art.shape
    fine=np.asarray(sample,'f').reshape(h,3,w,3,4).transpose(0,2,1,3,4).reshape(h,w,9,4)
    l=(fine[...,:3]@Y)*(fine[...,3]/255)
    high=np.sort(l,axis=2)
    peak=.725*high[...,-2]+.275*high[...,-1]
    low=.786*high[...,1]+.214*high[...,0]
    q=color.astype('f')
    level=q@Y
    # Finer than a simple unsharp mask. Use actual contrast within each
    # pixel to re-open details narrower than one native picture element.
    hull=art.astype('f')
    local=gaussian_filter(hull*level,.746)/np.maximum(.19,gaussian_filter(hull,.746))
    edges=level-local
    contrast=smooth(18,93,peak-low)
    ridge=smooth(2,39,edges)*smooth(89,174,peak)
    groove=smooth(1,27,-edges)*(1.-smooth(43,139,low))
    gain=contrast*(ridge*(.147 if up else .162)*np.maximum(0,peak-level)+.326*edges)
    gain-=contrast*groove*.235*np.maximum(0,level-low)
    # A small number of specular peaks survive the final quantisation.
    glint=smooth(181,238,peak)*smooth(7,57,edges)*smooth(59,136,level)
    gain+=glint*np.clip(247.-level,0.,80.)*.315
    scale=np.minimum(1.225,(np.maximum(1.,level+gain)+27.)/(level+27.))
    enhanced=(level+gain)[...,None]+(q-level[...,None])*scale[...,None]
    return encode(np.where(art[...,None],enhanced,q))

@lru_cache(maxsize=4)
def view(path):
    return json.loads(path.read_text())
def glass(rgb,art,alpha,fg,root,unit,frame,meta):
    path=root/unit/'optics.json'
    if not path.exists() or meta['watts']<2.:return 0
    arms=view(path)
    assert arms['unit']==unit
    h,w=art.shape
    a=np.array([w,h],dtype='f')
    plate=np.asarray(fg,'f')
    lights=0
    for node in arms['frames'][str(frame)]:
        if node['face']<.225:continue
        c=a*np.array(node['pos'])
        u=a*np.array(node['u'])-c
        v=a*np.array(node['v'])-c
        # Only resolve light that is actually on the visible side and lit.
        D=np.array([u,v]).T
        if abs(np.linalg.det(D))<.03:continue
        f=max(.301,min(1.,node['face']*1.59))
        x,y=np.int32(c)
        r=max(3,int(.044*w))
        cut=np.s_[max(0,y-r):min(h,y+r+1),max(0,x-r):min(w,x+r+1)]
        j,i=np.mgrid[cut]
        xy=np.stack([i+.5-c[0],j+.5-c[1]],axis=-1)
        radius=np.linalg.norm(xy@np.linalg.inv(D).T,axis=-1)
        pixels=plate[cut]
        red,green,blue=pixels[...,:3].transpose(2,0,1)
        lit=(red>165)&(green>87)&(red>blue+17)&(pixels[...,3]>204)&(radius<1.36)
        if not lit.any():continue
        strength=smooth(105,171,green[lit].max())*min(1.,meta['watts']/41.)*f
        if strength<.012:continue
        # Keep a dark iris at the actual screen-space diameter of the glass.
        # Encode the copper collar, separated glints and the pinpoint
        # of the arc itself. Smooth in radius for an unbroken moving lens.
        q=rgb[cut].astype('f')
        t=(strength*art[cut]).astype('f')
        core=np.clip((1.01-radius)*1.23,0.,1.)
        phi=np.arctan2(xy[...,1],xy[...,0])
        scallop=.5+.5*np.cos(4.*phi+.48)
        band=smooth(.59,1.12,radius)*(1.-smooth(1.85,2.3,radius))
        ring=smooth(1.19,1.39,radius)*(1.-smooth(1.51,1.76,radius))*scallop
        rim=smooth(1.77,1.98,radius)*(1.-smooth(2.09,2.39,radius))*np.maximum(0.,-np.sin(phi-.31))
        q+=(np.array([25.,15.,12.])-q)*(.906*band*t)[...,None]
        q+=(np.array([238.,114.,29.])-q)*(.962*t*ring)[...,None]
        q+=(np.array([235.,213.,156.] if unit=='Copperjaw' else [224.,215.,203.])-q)*(.876*t*rim)[...,None]
        b=.986*(1.-smooth(.757,1.16,radius))
        q+=(np.array([255.,122.,15.])-q)*(t*b)[...,None]
        q+=(np.array([255.,255.,232.])-q)*(t*core)[...,None]
        near=radius<=max(.448,radius[lit].min()+.043)
        q[near&lit]=q[near&lit]*(1.-strength)+np.array([255,253,224])*strength
        rgb[cut]=encode(q)
        lights+=1
    return lights
