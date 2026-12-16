"""Measure vertex clearance against the unmodified stock building hit mask.
No mask image is saved or copied into the game overlay by this diagnostic.
"""
from pathlib import Path
import numpy as np,sys,json,bpy
from PIL import Image
from mathutils import Vector as V
from scipy.ndimage import distance_transform_edt
s=bpy.context.scene
up=s['Works']=='Upgraded Gantry'
dest=Path(sys.argv[sys.argv.index('--')+1])
mask=Path(sys.argv[sys.argv.index('--')+2])
cam=bpy.data.objects['Town • 7B']
kind='Up' if up else 'Dw'
name='Gantry-Up' if up else 'Gantry'
hit=np.array(Image.open(mask/('TZFa'+kind+'_7.png')))>0
distance=distance_transform_edt(hit)-distance_transform_edt(~hit)
ppm=cam['pixels per metre']
w,h=cam['window']
assert (h,w)==hit.shape
result={}
parts=[]
for o in s.objects:
    if o.type!='MESH' or o.hide_render:continue
    v=np.empty(len(o.data.vertices)*3,'f')
    o.data.vertices.foreach_get('co',v)
    parts.append((o,v.reshape(-1,3)))
M=np.array(cam.matrix_world.inverted())[:2,:]
M[0,:]*=ppm;M[1,:]*=-ppm;M[:,3]+=[w*.5,h*.5]
for i in [1,6,11,16,21,26]:
    s.frame_set(i);bpy.context.view_layer.update()
    for o,v in parts:
        if i!=1 and o.parent_bone in ('Hull',None,''):continue
        mat=M@np.array(o.matrix_world)
        pts=(v@mat[:,:3].T)+mat[:,3]
        ix,iy=np.floor(pts.T).astype(int)
        assert ix.min()>=0 and ix.max()<w and iy.min()>=0 and iy.max()<h
        q=distance[iy,ix]
        if q.min()>0:continue
        low=pts[q<0].min(axis=0);high=pts[q<0].max(axis=0)
        if o.name not in result or result[o.name][0]>q.min():
            result[o.name]=[float(q.min()),i,str(o.parent_bone),low.round(2).tolist(),high.round(2).tolist()]
(dest/(name+'-margin.json')).write_text(json.dumps(result,indent=2,ensure_ascii=False)+'\n')
for k,v in sorted(result.items(),key=lambda z:z[1][0])[:20]:print('EDGE',k,v[1],v[2],v[3],v[4],flush=True)
print('BAD',name,len(result),flush=True)
