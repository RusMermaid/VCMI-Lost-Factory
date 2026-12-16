"""Confirm that the hot-side intake occupies the fixed firewall only.
Run on each editable master. Dimensions reported are Blender scene units.
"""
from pathlib import Path
import json,hashlib,sys,bpy
from mathutils.bvhtree import BVHTree
from mathutils import Vector
import numpy as np
scene=bpy.context.scene
file=Path(bpy.data.filepath)
target=Path(sys.argv[sys.argv.index('--')+1])
target.mkdir(exist_ok=True,parents=True)
def triangles(items):
    vertices=[];faces=[];offset=0;names=[]
    for ob in items:
        m=ob.data
        m.calc_loop_triangles()
        indices=np.empty(len(m.loop_triangles)*3,'i')
        m.loop_triangles.foreach_get('vertices',indices)
        a=np.empty(len(m.vertices)*3,'f')
        m.vertices.foreach_get('co',a)
        transform=np.array(ob.matrix_world)
        p=a.reshape(-1,3)@transform[:3,:3].T + transform[:3,3]
        faces.extend((indices.reshape(-1,3)+offset).tolist())
        vertices.append(p)
        names+=[ob.name]*int(len(indices)/3)
        offset+=len(p)
    verts=np.concatenate(vertices)
    return BVHTree.FromPolygons(verts.tolist(),faces,all_triangles=True),names,verts
def sample(t):
    scene.frame_set(1+int(t),subframe=t-int(t))
    bpy.context.view_layer.update()
sample(0)
all_mesh=[o for o in scene.objects if o.type=='MESH' and o.parent_bone and not o.hide_render]
register=[o for o in all_mesh if any('Firebox air register' in q.name for q in o.users_collection)]
assert len(register)>=12 and all(o.parent_bone=='Hull' for o in register)
fixed=[o for o in all_mesh if o.parent_bone=='Hull' and o not in register]
mm,nn,verts=triangles(register)
def contacts(objects):
    tree,names,v=triangles(objects)
    pairs=sorted({(nn[x],names[y]) for x,y in mm.overlap(tree)})
    return pairs,v
pairs,_=contacts(fixed)
print('SEATS',pairs,flush=True)
# Contact with the firebrick body is intentional. The wall is the fixture.
touch={k for _,k in pairs}
assert 'Side firewall' in touch and touch <= {'Side firewall','Bed return','Engine plate'},pairs
def crop(ob):
    return ob.parent_bone.startswith(('Platform ','Chain link ')) or ob.parent_bone in {'Foot sprocket','Head sprocket','Storage • east','Unit lantern','Received lantern'}
active=[o for o in all_mesh if crop(o)]
bands=[o for o in active if o.parent_bone.startswith(('Platform ','Chain link '))]
frames=sorted(set([j/3 for j in range(91)]+[i*1.2 for i in range(25)]+[j*.5 for j in range(61)]))
smallest=10.
for t in frames:
    sample(t)
    # The pin chain rotates in YZ. The actual mesh extents still bound its
    # full excursion in X. Cabinet doors, lamps and sprockets are checked
    # with moving triangles at each sampled position.
    right=max((o.matrix_world@v)[0]for o in bands for v in map(Vector,o.bound_box))
    gap=verts[:,0].min()-right
    smallest=min(smallest,gap)
    assert gap>.035,(t,right,verts[:,0].min())
    collisions,_=contacts([o for o in active if o not in bands])
    assert not collisions,(t,collisions)
result=dict(master=file.name,sha256=hashlib.sha256(file.read_bytes()).hexdigest(),samples=len(frames),new_hardware=len(register),
  static_touch=pairs,chain_clearance_x=float(smallest),moving_contacts=[],moving_objects=len(active))
(target/(file.stem+'-register.json')).write_text(json.dumps(result,indent=2)+'\n')
print('PASS',result,flush=True)
