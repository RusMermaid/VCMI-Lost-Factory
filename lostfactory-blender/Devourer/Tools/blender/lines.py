"""Export the actual edit cage for a hidden-line print. No applied modifiers."""
import bpy,sys,numpy as np,struct,hashlib,json,math
from pathlib import Path
scene=bpy.context.scene
root=Path(sys.argv[sys.argv.index('--')+1])
root.mkdir(exist_ok=True,parents=True)
name=scene['Unit'];cam=bpy.data.objects['Reveal']
scene.frame_set(1);bpy.context.view_layer.update()
m=np.array(cam.matrix_world.inverted(),float)
# Square ortho image plane, depth positive towards the viewer.
m[1]*=-1
vertices=[];triangles=[];shapes=[];offset=0
for o in scene.objects:
    if o.type!='MESH' or o.hide_render or o.parent_bone.startswith('Steam.'):continue
    mesh=o.data
    v=np.empty(len(mesh.vertices)*3,'f');mesh.vertices.foreach_get('co',v)
    mat=m@np.array(o.matrix_world,float)
    v=v.reshape(-1,3)@mat[:3,:3].T+mat[:3,3]
    edges=np.empty(len(mesh.edges)*2,'i');mesh.edges.foreach_get('vertices',edges)
    mesh.calc_loop_triangles()
    ids=np.empty(len(mesh.loop_triangles)*3,'i');mesh.loop_triangles.foreach_get('vertices',ids)
    ids=ids.reshape(-1,3);edges=edges.reshape(-1,2)
    assert len(v)<65536,(o.name,len(v))
    def key(a,b):
        return (np.minimum(a,b)<<16)|np.maximum(a,b)
    real=key(edges[:,0],edges[:,1])
    msk=sum((1<<i)*np.isin(key(ids[:,(i+1)%3],ids[:,(i+2)%3]),real).astype('i') for i in range(3))
    finish=int(o.active_material.name[:2])
    vertices.append(v)
    triangles.append(np.column_stack([ids+offset,msk+(finish<<8)]))
    shapes.append(dict(part=o.name,link=o.parent_bone,finish=finish,position=offset,
                   vertices=len(v),edges=len(edges),polygons=len(mesh.polygons),triangles=len(ids)))
    offset+=len(v)
v=np.concatenate(vertices);tri=np.concatenate(triangles)
a=v.min(0);b=v.max(0)
v-=(a+b)*.5
v*=.865/max((b-a)[:2])
v[:,:2]+=.5
path=root/(name+'-mesh.bin')
with path.open('wb') as f:
    f.write(struct.pack('<ii',len(v),len(tri)))
    v.astype('<f4').tofile(f);tri.astype('<i4').tofile(f)
fields=['vertices','edges','polygons','triangles']
summary={k:sum(a[k] for a in shapes) for k in fields}
print(name,summary,flush=True)
index=dict(unit=name,mesh_count=len(shapes),physical_totals=summary,
           rig_bones=len(next(o for o in scene.objects if o.type=='ARMATURE').data.bones),
           blend_sha256=hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest(),
           meshes=shapes)
(root/(name+'-topology.json')).write_text(json.dumps(index,indent=1,ensure_ascii=False)+'\n')
