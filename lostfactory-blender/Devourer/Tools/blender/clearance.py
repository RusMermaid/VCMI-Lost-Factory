"""Dry-fit the moving parts in Blender. Checks the un-bevelled indexed surfaces."""
import bpy,sys,math,itertools,os
from mathutils import Vector as V, Matrix as M
from mathutils.bvhtree import BVHTree
from collections import defaultdict
s=bpy.context.scene
rig=next(o for o in s.objects if o.type=='ARMATURE')
b=rig.pose.bones
args=sys.argv[sys.argv.index('--')+1:]
allparts=defaultdict(list)
def group(o):
    if o.type!='MESH':return
    k=o.parent_bone
    if k in ('Mandible','Maxilla'):
        if o.name.startswith(('Outer pivot','Pivot','Recessed stud','Centre pin','Oiled','Locking')):return
        return ('Up' if k=='Maxilla' else 'Down')
    if any(c.name.startswith('04') for c in o.users_collection):
        return 'Chest'
    if k.startswith('Femur.'):return k
    if k.startswith('Tibia.'):return k
    if k.startswith('Foot.'):return k
    if k=='Pendulum':return 'Lamp'
    if k=='Derrick':return 'Boom'
    if k.startswith('Flexor '):return k[:10]
    if k=='Hull' and o.name.startswith(('Suspension','Sump','Crankcase')):return 'Belly'
for o in s.objects:
    key=group(o)
    if key:allparts[key].append((o,[v.co.copy() for v in o.data.vertices],[tuple(p.vertices) for p in o.data.polygons]))
pairs=[('Up','Down'),('Up','Boom'),('Lamp','Up'),('Lamp','Down')]
for side in ['L','R']:
    for t in ['Femur.','Tibia.','Foot.']:
        for other in ['Up','Down']:pairs.append((other,t+'F.'+side))
        for casing in ('Belly','Chest'):
            for bank in ('F.','B.'):pairs.append((t+bank+side,casing))
        for q in ['Femur.','Tibia.','Foot.']:
            pairs.append((t+'F.'+side,q+'B.'+side))
def trees(key):
    verts=[];polys=[];names=[]
    for o,v,f in allparts[key]:
        i=len(verts);mm=o.matrix_world
        verts.extend([mm@p for p in v]);polys.extend(tuple(a+i for a in face) for face in f)
        names.extend([o.name]*len(f))
    return BVHTree.FromPolygons(verts,polys),names,(verts,polys)
def check(note):
    bpy.context.view_layer.update()
    cache={k:trees(k) for k in allparts if not k.startswith('Flexor')}
    hits=[]
    for a,c in pairs:
        ta,na,va=cache[a];tc,nc,vc=cache[c]
        pt=ta.overlap(tc)
        if pt:
            if os.getenv('VERBOSE'):
                for vv in [va,vc]:
                    pts=[vv[0][j] for ix in pt for j in vv[1][ix[int(vv is vc)]]]
                    print(a,c,[[round(fn(p[i] for p in pts),2) for i in range(3)] for fn in [min,max]])
            names=set((na[i].split('.')[0],nc[j].split('.')[0])for i,j in pt)
            hits.append((a,c,len(pt),sorted(names)))
    print('POSE',note,'CONTACTS',len(hits),flush=True)
    for a,c,n,t in hits:
        print('   ',a,c,n,str(t)[:500],flush=True)
    for i in ('F.L','F.R','B.L','B.R'):
        upper=b['Femur.'+i];lower=b['Tibia.'+i]
        target=b['Foot.'+i].head
        err=(lower.tail-target).length
        if err>.002:print('    STRETCH',i,round(err,3))
for arg in args:
    if arg.startswith('range='):
        a,z,step=map(int,arg[6:].split(','))
        for f in range(a,z+1,step):s.frame_set(f);check(f)
    elif ',' in arg:
        hi,lo,boom,neck=map(float,arg.split(','))
        for k,t in [('Maxilla',26.5-hi),('Mandible',lo-28),('Derrick',-boom),('Neck',-neck)]:b[k].rotation_euler.y=math.radians(t)
        check(arg)
    else:s.frame_set(int(arg));check(arg)
