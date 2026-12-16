"""Measure physical bite contact in projected battle pixels without rendering.
The origin is under the rig, not the front hex centre of the two-cell stack.
"""
import bpy,sys,json,csv
from pathlib import Path
from mathutils import Vector as V
s=bpy.context.scene
rig=next(o for o in s.objects if o.type=='ARMATURE')
b=rig.pose.bones
proj=bpy.data.objects['Battle'].matrix_world.inverted()
def pixel(p):
    q=(proj@p)-(proj@V((0,0,0)))
    return q.x*166/(208/17.5),-q.y*184/(208/17.5)
def measure():
    key=('Maxilla','Mandible')
    teeth={k:[] for k in key}
    objects=[m for m in s.objects if m.type=='MESH' and m.name.startswith(('Gold tooth ','Forged tooth ','Gilded tip '))]
    assert len(objects)==20
    for o in objects:
        teeth[o.parent_bone].append((o,[v.co.copy() for v in o.data.vertices]))
    for f in [1,*range(99,144),*range(165,185),*range(241,281)]:
        s.frame_set(f)
        plant={leg: (b['Tibia.'+leg].tail-b['Foot.'+leg].head).length for leg in ['F.L','F.R','B.L','B.R']}
        rods=[(b[n.name].head-b[n.name[:-7]+'.Ram'].head).length/rig.data.bones[n.name].length for n in b if n.name.endswith('.Barrel')]
        jaw=[]
        for k in key:
            pp=[pixel(o.matrix_world@p) for o,verts in teeth[k] for p in verts]
            jaw.append(max(pp,key=lambda v:v[0]))
        yield [f,*jaw[0],*jaw[1],max(plant.values()),min(rods),max(rods)]
out=Path(sys.argv[sys.argv.index('--')+1]);out.mkdir(exist_ok=True,parents=True)
with open(out/(s['Unit']+'-reach.csv'),'w') as f:
    w=csv.writer(f)
    w.writerow(['frame','top dx','top dy','base dx','base dy','worst ankle error','shortest ram','longest ram'])
    for row in measure():
        w.writerow([round(r,5) for r in row])
