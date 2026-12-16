"""Audit the steam escalator, lantern and crank in the two saved Blender files.
Blender -b Gantry.blend --disable-autoexec -P inspection.py -- reports
"""
from pathlib import Path
import bpy,sys,math,json,hashlib
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree
sys.path.insert(0,str(Path(__file__).resolve().parent))
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'blender'))
from elevator import *
from itertools import combinations
scene=bpy.context.scene
up=scene['Works']=='Upgraded Gantry'
dst=Path(sys.argv[sys.argv.index('--')+1]);dst.mkdir(exist_ok=True,parents=True)
file=Path(bpy.data.filepath)
rig=next(o for o in scene.objects if o.type=='ARMATURE')
bones=rig.pose.bones
assert not bpy.data.libraries
assert bpy.app.version[:2]==(4,3)
assert len(bones)==(76 if up else 75)
assert scene.frame_start==1 and scene.frame_end==CLOCK and abs(scene.render.fps_base/scene.render.fps-.15)<1.e-6
def hash_file(f):
    return hashlib.sha256(f.read_bytes()).hexdigest()
def dist(a,b):return (V(a)-V(b)).length
def at(f):
    scene.frame_set(int(f),subframe=f-int(f));bpy.context.view_layer.update()
def pos(k,p):
    return (bones[k].matrix@bones[k].bone.matrix_local.inverted())@p
from collections import defaultdict
import numpy as np
samples=sorted(set([j*.5 for j in range(2*CLOCK+1)]+[CLOCK*j/MAP_COUNT for j in range(MAP_COUNT)]+[CLOCK*2]))
frame0={}
first,last=throw(0)
limit=defaultdict(float)
def check(name,delta):
    limit[name]=max(limit[name],float(abs(delta)))
def store():
    return {k.name:k.matrix.copy() for k in bones}
def collision_mesh(objects):
    pts=[];faces=[];names=[];size=0
    for o in objects:
        v=np.empty(len(o.data.vertices)*3,'f')
        o.data.vertices.foreach_get('co',v)
        a=np.array(o.matrix_world)
        vertices=v.reshape(-1,3)@a[:3,:3].T+a[:3,3]
        o.data.calc_loop_triangles()
        q=np.empty(len(o.data.loop_triangles)*3,'i')
        o.data.loop_triangles.foreach_get('vertices',q)
        pts.append(vertices);faces.append(q.reshape(-1,3)+size)
        size+=len(vertices);names.extend([o.name]*int(len(q)/3))
    return np.concatenate(pts),np.concatenate(faces).tolist(),names
def bvh(part,offset):
    v,tri,names=part
    return BVHTree.FromPolygons((v+np.asarray(offset)).tolist(),tri,all_triangles=True),names
def parts(groups):
    return [o for o in scene.objects if o.type=='MESH' and o.parent_bone in groups and not o.hide_render]
at(1)
load_objects=parts(['Unit lantern'])
moving=collision_mesh(load_objects)
second=collision_mesh(parts(['Received lantern']))
second_gate=collision_mesh(parts(['Drawing gate']))
static=collision_mesh(parts(['Hull']))
covers={k.name:collision_mesh(parts([k.name])) for k in bones if k.name.startswith('Storage ')}
def shift(k):return bones[k].head-bones[k].bone.head_local
fixed=bvh(static,O)
intersections=defaultdict(set)
def clash(t,f,g):
    for i,j in f[0].overlap(g[0]):
        pair=f[1][i].split('.')[0]+' × '+g[1][j].split('.')[0]
        intersections[pair].add(round(t,4))
history=[]
trays={i:collision_mesh(parts([shoe(i)])) for i in range(COUNT)}
# Tread boxes in a cross-section include each bevel and stud on the actual
# mesh. Test the separation at all turns and run triangle checks where close.
extent={}
for i,(v,tri,names) in trays.items():
    yy=v[:,1:].copy()
    extent[i]=np.asarray([yy.min(0),yy.max(0)])
def close(pair,other,epsilon=.0001):
    return not np.any((pair[1]<other[0]+epsilon)|(other[1]<pair[0]+epsilon))
for t in samples:
    at(t+1)
    q=travel(t)
    off=pos('Winding engine',first)
    wrist=pos('Crosshead',last)
    u=pos('Pitman',first);v=pos('Pitman',last)
    check('crank end',dist(off,u));check('wrist pin',dist(wrist,v))
    check('guide',max(abs(wrist[i]-BIGEND[i]) for i in [0,1]))
    check('rod length',dist(u,v)-ROD)
    current=pos('Unit lantern',LAMP)
    deck=pos(shoe(0),A)
    for i in range(COUNT):
        now=pos(shoe(i),route(i))
        check('tread position',dist(now,route(i+q)))
        check('level deck',dist(pos(shoe(i),route(i)+Z)-now,Z))
        for j in range(2):
            k=i*2+j
            a=pos(link(k),route(k/2))
            b=pos(link(k),route((k+1)/2))
            check('pin centre',dist(a,route(k/2+q)))
            check('link closure',dist(b,route((k+1)/2+q)))
        if t==CLOCK:
            check('replacement shoe',dist(now,route(i+ADVANCE)))
            assert i%3==(i+ADVANCE)%3
    check('cargo',dist(current,load(t)))
    stored=pos('Received lantern',STAGE)
    phase=t%CLOCK
    check('carousel',dist(stored,carriage(phase)))
    check('upper shutter',dist(shift('Drawing gate'),-X*3.202*intake(phase)))
    # Registration of the upward facing lug turns by 120 degrees on each cycle.
    r=pos('Rotary rack',STAGE+Y*1.382)
    if t<CLOCK:check('rack and saddle',dist(r,stored+Y*1.382))
    if q<=TANGENT:check('ride',dist(current,deck+OFFSET+lanterns.HOOK))
    for sign in (-1,1):
        check('shutter',dist(shift(door(sign)),X*(1.182*sign*shutters(t))))
        for j in range(3):check('pressure',dist(shift(plunger(sign,j)),Z*wave(t,j,sign)))
    if not t:frame0=store()
    if t==CLOCK*2:
        for name,value in store().items():
            if 'sprocket' not in name and name not in ['Rotary rack','Index pinion']:
                check('two cycles',np.abs(np.array(value)-np.array(frame0[name])).max())
        continue
    cargo=bvh(moving,shift('Unit lantern'))
    box=moving[0][:,1:]+np.asarray(shift('Unit lantern'))[1:]
    cargoBounds=np.array([box.min(0),box.max(0)])
    clash(t,cargo,fixed)
    previous=bvh(second,shift('Received lantern'))
    tailgate=bvh(second_gate,shift('Drawing gate'))
    clash(t,cargo,previous)
    clash(t,previous,fixed)
    clash(t,previous,tailgate)
    clash(t,cargo,tailgate)
    for k,data in covers.items():
        doors=bvh(data,shift(k))
        clash(t,cargo,doors)
        clash(t,previous,doors)
    boxes={k:bounds+np.asarray(shift(shoe(k)))[1:] for k,bounds in extent.items()}
    active={}
    def placed(key):
        if key not in active:active[key]=bvh(trays[key],shift(shoe(key)))
        return active[key]
    for i,box in boxes.items():
        # All treads pass every piece of the fixed structure over a full
        # cycle, including the hidden return run below the inclined deck.
        clash(t,placed(i),fixed)
        if close(box,cargoBounds):clash(t,cargo,placed(i))
        j=(i+1)%COUNT
        if close(box,boxes[j]):clash(t,placed(i),placed(j))
        if box[1,1]>DECK-.51:
            for k,raw in covers.items():clash(t,placed(i),bvh(raw,shift(k)))
    history.append(dict(time=t,platform=list(deck),lamp=list(current),crank=list(off),wrist=list(wrist)))
    if t in (0.,15.,20.,22.,30.):
        print('CONTROL',t,'tread',deck,'cargo',current,flush=True)
details={'master':file.name,'sha256':hash_file(file),'parts':len(scene.objects),
 'controls':len(bones),'clockTown':CLOCK,'clockMap':MAP_COUNT,'seconds':4.5,
 'samples':len(samples),'platforms':COUNT,'links':COUNT*2,'pitch':list(PITCH),
 'cycleSeam':'Platform assignment advances by nine each cycle. One full return in two deliveries.',
 'error':dict(limit),'contact':{k:sorted(v) for k,v in intersections.items()},
 'stations':3,'values':history}
(dst/(file.stem+'-mechanism.json')).write_text(json.dumps(details,indent=2)+'\n')
print('STEAM FIT',{k:str(v)[:380] for k,v in details.items()if k!='values'},flush=True)
assert max(limit.values())<.00008,limit
assert not intersections,list(intersections.keys())[:15]
print('PASS',file.name,'indexed three-stop magazine, guided pin chains, level platforms, two-cycle return, shutter and cargo clearance, tread clearance against fixed parts, connecting rod',flush=True)
