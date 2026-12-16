"""Two registers of metal colours for the indexed DEF palettes.

Independent shader coverage passes separate yellow gold, copper, lamp glass,
fire, slime and steel. Only fully covered metal is locked to the corresponding
register. At boundaries the optical contribution of both surfaces is retained.
The editable scenes and films use continuous curves in gilding.py.
"""
import numpy as np, json,hashlib
from PIL import Image
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]/'blender'
GOLD=np.array([tuple(bytes.fromhex(k['srgb']))for k in
    json.loads((ROOT/'gold.json').read_text())],dtype='u1')
COPPER=np.array([tuple(bytes.fromhex(k))for k in
    json.loads((ROOT/'copper.json').read_text())],dtype='u1')
METALS=np.vstack((GOLD,COPPER))
WEIGHTS=np.array([.28,.58,.14],dtype='f')
assert len(GOLD)==32 and len(COPPER)==27 and len(np.unique(METALS,axis=0))==59
assert min(np.diff(COPPER@WEIGHTS))>0 and min(np.diff(GOLD@WEIGHTS))>0

def readpass(root,name,frame,meta,size,color):
    p=root/name/('%s-%03d.png'%(color,frame))
    assert meta[color+'_sha256']==hashlib.sha256(p.read_bytes()).hexdigest()
    im=Image.open(p);assert im.mode=='L' and im.size==(meta['size'],)*2
    return np.asarray(im.resize(size,Image.Resampling.LANCZOS),dtype='f')/255.

def cover(root,name,frame,meta,size):
    read=lambda k:readpass(root,name,frame,meta,size,k)
    gold=read('gold')
    copper=np.clip(read('copper')+read('annealed'),0.,1.)
    return gold,copper

def match(rgb,masks,surface,up,portrait=False):
    # A high-frequency edge can cause slight coverage overshoot at a seam
    # during filtering. Give the greatest coverage the tie-breaking vote.
    q=rgb.astype('f');light=q@WEIGHTS
    gold,copper=masks
    totals=[]
    for i,(mask,other,register) in enumerate(((gold,copper,GOLD),(copper,gold,COPPER))):
        winner=mask>other if i else mask>=other
        hit=(mask>.502)&winner&surface
        weights=np.clip((mask-.195)/.307,0.,1.)*winner
        if i:
            # A darker response preserves the distinction between the
            # polished high points and the fire-bronzed outer plates.
            axis_c=[6,28,55,89,137,191,226,248]
            if portrait and up:axis_c=[6,30,61,99,150,201,233,251]
            value=np.interp(light,[0,35,71,115,166,212,245,255],axis_c)
        else:
            axis_g=[4,25,59,101,154,192,229,255] if up else [5,33,86,143,187,221,244,255]
            if portrait and up:axis_g=[4,36,85,133,171,211,237,255]
            value=np.interp(light,[0,41,92,144,182,218,241,255],axis_g)
        axis=register@WEIGHTS
        idx=np.searchsorted(.5*(axis[1:]+axis[:-1]),value)
        shade=register[idx]
        rgb[:]=np.uint8(np.rint(rgb+(shade-q)*weights[...,None]))
        rgb[hit]=shade[hit]
        totals.append(int(hit.sum()))
    return tuple(totals)

def embedded(bytestring):
    assert bytestring[8*3:67*3]==METALS.tobytes()
