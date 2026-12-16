"""Read-only Blender inspection of the delivered machines.

Use Blender with --disable-autoexec followed by -P, this script, --, then an
output directory. Use --sample for a brief inspection. The full pass tests
the animated exterior parts at every render pose and midway between poses.
It tests surface crossings between named assemblies, with intended bearing
fits, hose joints and soft gel excluded. Neither a solid-body simulation nor
a claim of clearance at infinitely many points in time is implied.
"""
from pathlib import Path
from collections import Counter,defaultdict
from mathutils.bvhtree import BVHTree
import bpy, hashlib, json, math, sys, time
import numpy as np
src=Path(bpy.data.filepath)
opts=sys.argv[sys.argv.index('--')+1:]
dest=Path(opts[0])
dest.mkdir(exist_ok=True,parents=True)
s=bpy.context.scene
unit=s['Unit']
assert unit in ('Devourer','Copperjaw') and s.frame_end==280
s.frame_set(1)
rig=next(o for o in s.objects if o.type=='ARMATURE')
bones=rig.pose.bones
faces=('Upper','Lower')
sides='LR'
legs=['F.L','F.R','B.L','B.R']
joints=['Femur.','Tibia.','Foot.']
def group(o):
    if o.type!='MESH':return
    k=o.parent_bone
    # These form the common axis and nest by design.
    if k in ('Maxilla','Mandible'):
        if o.name.startswith(('Outer pivot','Pivot','Recessed stud','Centre pin','Oiled','Locking')):return
        return faces[k=='Mandible']
    if k.startswith(tuple(joints)):return k
    if k=='Pendulum':return 'Lamp'
    if k=='Derrick':return 'Boom'
    if k=='Hull' and o.name.startswith(('Suspension','Sump','Crankcase')):return 'Belly'
    if any(c.name.startswith('04')for c in o.users_collection):return 'Chest'
def metal(o):
    return o.get('finish') not in ('slime','bubble') and o.data.shape_keys is None
meshes=[o for o in s.objects if group(o) and metal(o) and not o.hide_render]
dg=bpy.context.evaluated_depsgraph_get()
indices=defaultdict(list)
pts=[];tri=[]
low=[];high=[];mods=Counter()
for i,o in enumerate(meshes):
    indices[group(o)].append(i)
    for m in o.modifiers:
        assert m.type in ('BEVEL','WEIGHTED_NORMAL'),(o.name,m.type)
        assert m.show_viewport==m.show_render,(o.name,m.type,m.show_render)
        mods[m.type]+=1
    ev=o.evaluated_get(dg);me=ev.to_mesh()
    vertices=np.empty(len(me.vertices)*3,'f')
    me.vertices.foreach_get('co',vertices)
    vertices=vertices.reshape(-1,3)
    me.calc_loop_triangles()
    triangles=np.empty(len(me.loop_triangles)*3,'i')
    me.loop_triangles.foreach_get('vertices',triangles)
    ev.to_mesh_clear()
    assert len(vertices)>0 and len(triangles)>0
    pts.append(vertices);tri.append(triangles.reshape(-1,3).tolist())
    low.append(vertices.min(0));high.append(vertices.max(0))
lo=np.array(low);hi=np.array(high)
centres=(hi+lo)*.5
radii=(hi-lo)*.5
pairs=[('Upper','Lower'),('Upper','Boom'),('Lamp','Upper'),('Lamp','Lower')]
for side in sides:
    for a in joints:
        for b in faces:pairs.append((b,a+'F.'+side))
        for shell in ['Belly','Chest']:
            for end in ['F.','B.']:pairs.append((a+end+side,shell))
        for b in joints:pairs.append((a+'F.'+side,b+'B.'+side))
for part in joints:
    for other in joints:
        for a in ['F.','B.']:
            for b in ['F.','B.']:pairs.append((part+a+'L',other+b+'R'))
assert all(indices[a] and indices[b] for a,b in pairs)
assert len(pairs)==len(set(pairs))
print(unit,'assemblies',{k:len(v) for k,v in indices.items()},flush=True)
grouplist=list(indices)
idsets=[np.asarray(indices[k],dtype='i') for k in grouplist]
slots=np.asarray([(grouplist.index(i),grouplist.index(j)) for i,j in pairs])
A,B=slots.T
lens=bpy.data.objects['Working lantern • local light']
def dimensions(i):
    m=meshes[i].matrix_world
    return np.asarray(m,dtype='f')[:3]
class World:
    def __init__(self):
        self.trans=np.asarray([dimensions(i)for i in range(len(meshes))])
        rot=self.trans[:,:,:3]
        self.trees={};self.points={}
        c=np.einsum('nij,nj->ni',rot,centres)+self.trans[:,:,3]
        r=np.einsum('nij,nj->ni',np.abs(rot),radii)
        self.low=c-r-1e-5;self.high=c+r+1e-5
    def world(self,i):
        if i not in self.points:
            m=self.trans[i]
            self.points[i]=pts[i]@m[:,:3].T+m[:,3]
        return self.points[i]
    def tree(self,i):
        if i not in self.trees:
            self.trees[i]=BVHTree.FromPolygons(self.world(i).tolist(),tri[i],all_triangles=True)
        return self.trees[i]
    def candidates(self):
        al=np.asarray([self.low[g].min(0) for g in idsets])
        ah=np.asarray([self.high[g].max(0) for g in idsets])
        for j in np.flatnonzero(np.all((al[A]<=ah[B])&(ah[A]>=al[B]),axis=1)):
            a,b=idsets[A[j]],idsets[B[j]]
            ok=np.all((self.low[a,None,:]<=self.high[b,:])&(self.high[a,None,:]>=self.low[b,:]),axis=-1)
            ix,iy=np.nonzero(ok)
            yield from zip(a[ix].tolist(),b[iy].tolist())
    def sole(self,k):
        return min(float((pts[i]@self.trans[i][2,:3]).min()+self.trans[i][2,3])for i in indices['Foot.'+k])
def angle(x):
    return math.degrees(bones[x].rotation_euler.y)
narrow=0;checked=0;rows=[];events=defaultdict(list)
readings='--readings' in opts
sample='--sample' in opts
assert not(readings and sample)
times=[1,7,24,46,51,55,59.5,62,75,80.5,84,91,108,117,122.5,135,150,177,196,207,218,230,240,252,272]if sample else [i/2 for i in range(2,561)]
if readings:times=range(1,281)
t0=time.time()
for f in times:
    s.frame_set(int(f),subframe=f%1)
    w=World()
    sub=0
    for a,b in (() if readings else w.candidates()):
        crossing=w.tree(a).overlap(w.tree(b))
        narrow+=1;sub+=1
        if crossing:
            key=(meshes[a].name,meshes[b].name)
            events[key].append(f)
            if len(events[key])==1:
                print('Crossing',key,'at',f,flush=True)
    if not readings:checked+=len(pairs)
    feet=[w.sole(k)for k in legs]
    light=lens.matrix_world.translation
    pivot=rig.matrix_world@bones['Pendulum'].head
    along=light-pivot
    # Signed tilt in the machine's fore-aft plane, relative to the world vertical.
    heading=bones['Ground'].rotation_euler.z
    dx=along.x*math.cos(heading)+along.y*math.sin(heading)
    tilt=math.degrees(math.atan2(dx,-along.z))
    row=[f,bones['Hull'].head.z,*feet,26.5-angle('Maxilla'),28+angle('Mandible'),*light[:],lens.data.energy,tilt]
    rows.append([round(float(x),6) for x in row])
    if len(rows)%30==0 or f==1 or f==times[-1]:
        print('Done',len(rows),'of',len(times),'through',f,'pairs',sub,'trees',len(w.trees),'elapsed',round(time.time()-t0,3),flush=True)
record={'unit':unit,'master':hashlib.sha256(src.read_bytes()).hexdigest(),
        'sample':sample,'readingsOnly':readings,'parts':{k:len(v) for k,v in indices.items()},'modifiers':dict(mods),
        'meshes':len(meshes),'vertices':sum(len(x) for x in pts),'triangles':sum(len(t)for t in tri),
        'pairs':pairs,'assemblyTests':checked,'narrowTests':narrow,
        'crossings':[[list(keys),frames]for keys,frames in sorted(events.items())],
        'columns':['frame','hullZ',*['sole.'+k for k in legs],'upperDegrees','lowerDegrees','lampX','lampY','lampZ','lampWatts','lampSwing'],
        'poses':rows}
where=dest/(unit+'-fit.json')
print('Surface tests',unit,checked,narrow,len(events),'pairs crossing. Minimum sole',np.array(rows)[:,2:6].min(),flush=True)
where.write_text(json.dumps(record,ensure_ascii=False,indent=1)+'\n')
if '--strict' in opts:
    assert not events, sorted(events)
    assert not sample and not readings and len(rows)==559
    walks=np.asarray([line[2:6]for line in rows if 46<=line[0]<=84 and int(line[0])==line[0]])
    assert np.min((walks<=.005).sum(1))>=2
    assert np.min(np.asarray(rows)[::2,2:6])>-.004
    print('PASS',unit,flush=True)
