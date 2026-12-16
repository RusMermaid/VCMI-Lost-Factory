"""Validate the actual constrained assembly after reopening with auto-execution off."""
import bpy,sys,csv,math
from collections import defaultdict
from mathutils.bvhtree import BVHTree
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from steamwork import *
scene=bpy.context.scene
rig=next(o for o in scene.objects if o.type=='ARMATURE')
args=sys.argv[sys.argv.index('--')+1:]
assert scene['Unit']=='Copperjaw'
dst=Path(args[0]);dst.mkdir(parents=True,exist_ok=True)
assert len(rig.animation_data.drivers)==4
b=rig.pose.bones
records=[]
# Check at normal frames and at interleaved samples. The rod should
# maintain the correct length and direction throughout the whole action.
def check(f,sub):
    scene.frame_set(f,subframe=sub)
    bpy.context.view_layer.update()
    for drv in rig.animation_data.drivers:assert drv.driver.is_valid and drv.driver.is_simple_expression,(drv.driver.expression,drv.driver.is_valid,drv.driver.is_simple_expression)
    row=[f+sub]
    for k in ['L','R']:
        axle=b['Gauge.'+k]
        slide=b['Slide.'+k]
        rod=b['Connecting rod.'+k]
        theta=axle.rotation_euler.y
        n=slide.vector.normalized()
        clearance=(slide.head-axle.head).dot(n)
        measured=(slide.head-rod.head).length
        residual=(slide.head-rod.tail).length
        assert abs(measured-ROD)<.00002,(f,k,measured)
        assert residual<.00002,(f,k,residual,theta,slide.location[:])
        assert abs(clearance-(sqrt(ROD*ROD-STROKE*STROKE*cos(theta)**2)-STROKE*sin(theta)))<.00002
        assert .251<clearance<.563,(f,k,clearance)
        row.extend([math.degrees(theta),clearance,residual])
    records.append(row)
for frame in range(1,281):
    check(frame,0.)
    if frame<280:check(frame,.5)
with (dst/'Copperjaw-slider.csv').open('w')as fp:
    w=csv.writer(fp)
    w.writerow(['Pose','Left degrees','Left travel','Left error','Right degrees','Right travel','Right error'])
    w.writerows(records)
print('PASS',len(records),'evaluated moments',[(k,max(z[i+1] for z in records),min(z[i+1] for z in records),max(z[i+2] for z in records)) for i,k in [(1,'L'),(4,'R')]],flush=True)
if '--geometry' in args:
    # Interference test. Separate intended press fits from open running clearances.
    for k in ['L','R']:
        parts=defaultdict(list)
        for obj in scene.objects:
            if obj.type!='MESH':continue
            g=obj.parent_bone
            if g=='Hull':
                if not any(c.name.startswith('04') and c.name.endswith('• '+k) for c in obj.users_collection):continue
                g='Case'
            elif not g.endswith('.'+k):continue
            else:g=g[:-2]
            if g not in ('Gauge','Case','Connecting rod','Slide','Pilot slide'):continue
            parts[g].append((obj,[v.co.copy() for v in obj.data.vertices],[tuple(p.vertices)for p in obj.data.polygons]))
        def tree(objs):
            v=[];p=[];names=[]
            for obj,verts,polys in objs:
                m=obj.matrix_world
                offset=len(v);v.extend([m@q for q in verts])
                p.extend([tuple(i+offset for i in poly)for poly in polys])
                names.extend([obj.name.split('.')[0]]*len(polys))
            return BVHTree.FromPolygons(v,p),names
        hits=defaultdict(list)
        for frame in range(1,25):
            scene.frame_set(frame);bpy.context.view_layer.update()
            alltrees={n:tree(z)for n,z in parts.items()}
            for a,b in [('Gauge','Case'),('Connecting rod','Case'),('Slide','Case'),('Gauge','Slide'),('Connecting rod','Slide'),('Pilot slide','Gauge'),('Pilot slide','Connecting rod'),('Pilot slide','Slide')]:
                aa,an=alltrees[a];bb,bn=alltrees[b]
                for l,r in set((an[l],bn[r]) for l,r in aa.overlap(bb)):hits[(a,l,b,r)].append(frame)
        for h,f in sorted(hits.items()):print('RUN',k,*h,len(f),f[:3],flush=True)
