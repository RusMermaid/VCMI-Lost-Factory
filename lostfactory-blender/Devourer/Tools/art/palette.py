"""Stable global GIF palette for workshop film. Actual 24-bit rendered
colours are fitted once per shot and mapped through a shared lookup table.
No control colours, image resampling or per-frame palette changes.
"""
from pathlib import Path
import numpy as np
from PIL import Image
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'sprites'))
from defio import fit,perceptual

def sample_index(c):
    return (c[:,:,0].astype('i4')<<16)|(c[:,:,1].astype('i4')<<8)|c[:,:,2]

def reduce(frames):
    hist=np.zeros(1<<24,dtype='i4')
    for f in frames:
        assert f.mode=='RGB'
        np.add.at(hist,sample_index(np.asarray(f)),1)
    occupied=np.flatnonzero(hist)
    colors=np.stack([occupied>>16,occupied>>8,occupied],axis=1).astype('u1')
    freq=hist[occupied].astype('d')
    rng=np.random.default_rng(85573)
    luma=colors.max(1).astype('f')
    spread=luma-colors.min(1)
    weight=(freq**.694)*(.273+np.minimum(luma/75.,1.)+.48*np.minimum(spread/44.,1.))
    training=colors[rng.choice(len(colors),size=434310,p=weight/weight.sum())]
    # The dark halo occupies most of the picture. Reserve a short grey
    # scale for it, so it cannot starve the coloured glass or metal ramps.
    fixed=np.array([(k,k,k) for k in (0,1,3,5,8,11,14,17,20,23,26,29,32,35,38,41,44,48,53,60,67,76,88,103,116,132,147,166,184,207,230,252)],dtype='u1')
    body=training[(training.max(1)>25)&(training.max(1)-training.min(1)>3)]
    p,tree=fit(body,256,fixed)
    table=np.zeros(1<<24,dtype='u1')
    dist=np.zeros(len(colors))
    for j in range(0,len(colors),65536):
        pos=slice(j,j+65536)
        d,ix=tree.query(perceptual(colors[pos]))
        table[occupied[pos]]=ix
        dist[pos]=d
    print('GIF pixels',int(freq.sum()),'RGB',len(occupied),'OKLab RMS',round(np.sqrt(np.average(dist**2,weights=freq)),6),
          'error > .05',int(freq[dist>.05].sum()),flush=True)
    data=p[24:]
    assert len(data)==768
    result=[]
    for f in frames:
        i=Image.fromarray(table[sample_index(np.asarray(f))])
        i.putpalette(data)
        result.append(i)
    return result
