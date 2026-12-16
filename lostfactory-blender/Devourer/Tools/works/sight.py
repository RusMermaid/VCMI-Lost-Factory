"""Audit the position and visibility of the cargo along the two viewing axes."""
from pathlib import Path
import bpy,sys,json,math
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'blender'))
sys.path.insert(0,str(Path(__file__).resolve().parent))
from elevator import *
s=bpy.context.scene
root=Path(sys.argv[sys.argv.index('--')+1]);root.mkdir(exist_ok=True,parents=True)
name=Path(bpy.data.filepath).stem
rig=next(o for o in s.objects if o.type=='ARMATURE')
b=rig.pose.bones['Unit lantern']
Y=V((0,1,0))
def tree(selected):
    verts=[];faces=[];labels=[]
    for obj in selected:
        bias=len(verts)
        verts.extend(obj.matrix_world@v.co for v in obj.data.vertices)
        fs=[(bias+i,bias+j,bias+k) for i,j,k in (t.vertices for t in obj.data.loop_triangles)]
        faces.extend(fs);labels.extend([obj.name]*len(fs))
    return BVHTree.FromPolygons(verts,faces,all_triangles=True),labels
def make(which):
    meshes=[o for o in s.objects if o.type=='MESH' and not o.hide_render]
    return tree([o for o in meshes if which(o.parent_bone or 'Hull')])
static,names=make(lambda k:k=='Hull')
data=[]
for stage in [False,True]:
  b=rig.pose.bones['Received lantern' if stage else 'Unit lantern']
  for lens,n in [('Town • 7B',CLOCK),('Wasteland • entrance',MAP_COUNT)]:
    if name.endswith('Up') and lens.startswith('Wasteland'):continue
    camera=bpy.data.objects[lens]
    mm=camera.matrix_world.to_quaternion()
    eye=mm@Z;right=mm@X;high=mm@Y
    ppu=float(camera['pixels per metre'])
    w,h=camera['window']
    for i in range(n):
        step=CLOCK*i/n
        s.frame_set(1+int(step),subframe=step-int(step));bpy.context.view_layer.update()
        c=b.head.copy()
        p=camera.matrix_world.inverted()@c
        centre=[round(w*.5+p.x*ppu,3),round(h*.5-p.y*ppu,3)]
        exact=carriage(step) if stage else load(step)
        assert (c-exact).length<.0001,(c,exact)
        doors,leaves=make(lambda k: k.startswith(('Storage ','Pressure ','Platform ')) or k in ('Exhaust','Crosshead','Winding engine','Pitman','Drawing gate','Rotary rack','Index pinion'))
        near={}
        for dy in range(-2,3):
            for dx in range(-2,3):
                x=c+right*dx*.141+high*dy*.171
                origin=x+eye*27.
                collisions=[]
                for tree0,lab in [(static,names),(doors,leaves)]:
                    loc,norm,ix,t=tree0.ray_cast(origin,-eye,26.73)
                    if ix is not None:collisions.append((t,lab[ix].split('.')[0]))
                key=min(collisions)[1] if collisions else 'clear'
                near[key]=near.get(key,0)+1
        print(('Rack-' if stage else '')+lens.split(' ')[0],str(i).rjust(2),centre,'clear',near.get('clear',0),near,flush=True)
        data.append(dict(lens=lens,stage='rack' if stage else 'ride',frame=i,centre=centre,witness=near))
(root/(name+'-rays.json')).write_text(json.dumps(data,indent=1)+'\n')
