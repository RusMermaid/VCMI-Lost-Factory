"""Camera-space data for the two luminous arcs.
These coordinates come from the actual illuminated sockets on the moving head.
They allow the reduction to keep a one-pixel specular highlight on very bright
glass. Foreshortening, rendered brightness and occlusion govern every mark.
"""
from pathlib import Path
import sys,bpy,json,hashlib
from mathutils import Vector as V
s=bpy.context.scene
cam=bpy.data.objects['Battle']
unit=s['Unit']
root=Path(sys.argv[sys.argv.index('--')+1])/unit
root.mkdir(parents=True,exist_ok=True)
lens=[o for o in s.objects if o.name.startswith('Searchlight • arc mantle')]
assert len(lens)==1
o=lens[0]
sets=[[v.co.copy() for v in o.data.vertices if sign*v.co.y>0]for sign in [-1,1]]
works=[]
for vs in sets:
    assert len(vs)==56*6,(unit,len(vs))
    a=sum(vs[:56],V())/56
    b=sum(vs[-56:],V())/56
    axis=(b-a).normalized()
    u=(vs[0]-a).normalized()
    v=axis.cross(u)
    c=a.lerp(b,.627)
    works.append([c,c+u*.092,c+v*.092,c+axis])
inv=cam.matrix_world.inverted()
scale=cam.data.ortho_scale
def project(v):
    return [round(.5+v.x/scale,8),round(.5-v.y/scale,8)]
def socket(group):
    a,b,c,d=[inv@o.matrix_world@v for v in group]
    facing=(d-a).normalized().z
    return dict(pos=project(a),u=project(b),v=project(c),face=round(facing,6))
frames={}
selection=sys.argv[sys.argv.index('--')+2:]
indices=[int(x) for x in selection] if selection else range(1,281)
assert all(1<=i<=280 for i in indices)
for i in indices:
    s.frame_set(i)
    bpy.context.view_layer.update()
    frames[i]=[socket(p) for p in works]
record=dict(unit=unit,sha256=hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest(),frames=frames)
(root/'optics.json').write_text(json.dumps(record,indent=1)+'\n')
print(unit,frames[min(frames)],len(frames))
