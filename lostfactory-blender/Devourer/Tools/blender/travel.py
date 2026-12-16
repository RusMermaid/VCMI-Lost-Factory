"""Measure contact against the floor and drift against VCMIs 44-pixel hex.
Reads the animated matrices after constraints. Does not adjust the animation.
"""
import bpy,csv,sys,json,math
import numpy as np
from pathlib import Path
s=bpy.context.scene
u=s['Unit']
path=Path(sys.argv[sys.argv.index('--')+1])
path.mkdir(parents=True,exist_ok=True)
rig=next(o for o in s.objects if o.type=='ARMATURE')
bones=rig.pose.bones
legs=['F.L','F.R','B.L','B.R']
shoes=['Foot.'+leg for leg in legs]
cam=bpy.data.objects['Battle']
plane=np.array(cam.matrix_world.inverted())[0,:]*166./cam.data.ortho_scale
# All components on a boot share one bone transform. Use the matrices on
# the actual meshes and the minimum of all sole and toe vertices.
boots={}
for k in shoes:
    items=[o for o in s.objects if o.type=='MESH' and not o.hide_render and o.parent_bone==k]
    points=[]
    for o in items:
        assert np.allclose(np.array(o.matrix_parent_inverse),np.array(items[0].matrix_parent_inverse))
        assert np.allclose(np.array(o.matrix_basis),np.eye(4))
        pts=np.empty(len(o.data.vertices)*3,'f');o.data.vertices.foreach_get('co',pts)
        points.append(pts.reshape(-1,3))
    boots[k]=items[0],np.concatenate(points)
rows=[]
for f in range(1,s.frame_end+1):
    s.frame_set(f);bpy.context.view_layer.update()
    def lowest(o,vs):
        a=np.array(o.matrix_world)[2]
        return np.min(vs@a[:3]+a[3])
    feet=np.array([lowest(*boots[k]) for k in shoes])
    places=np.array([plane@np.r_[np.array(rig.matrix_world@bones[k].head),1.] for k in shoes])
    stretch=max((bones['Tibia.'+leg].tail-bones['Foot.'+leg].head).length for leg in legs)
    lift=bones['Hull'].head.z
    rows.append([f,lift,stretch,*feet,*places])
with (path/(u+'-contacts.csv')).open('w') as fp:
    csv.writer(fp).writerows([['Pose','Hull height','Max IK error']+[a+k for a in ('Ground ','Screen ') for k in legs]]+rows)
a=np.array(rows)
low=a[:,3:7]
P=a[:,7:11]
plant=(low<=.005)
entry=[i+1 for i,q in enumerate(plant[:217]) if q.sum()<1]
print(u,'frames',len(rows),'min sole',low.min(),'max error',a[:,2].max(),'no support',entry,flush=True)
for i in range(45,84):
    j=(i+1 if i!=73 else 54)
    print('%3d'%int(a[i,0]),'heights',np.round(low[i],3),'lift %.3f'%(a[i,1]-a[0,1]),'touch',int(plant[i].sum()),'drift',np.round(P[j]-P[i]+4.4,2) if i>=54 and i<74 else '',flush=True)
drift=[]
for i in range(54,74):
    j=54+(i+1-54)%20
    for k in range(4):
        if plant[i,k] and plant[j,k]:
            drift.append(P[j,k]-P[i,k]+4.4)
dx=max(abs(v)for v in drift)
print(u,'floor height delta by action')
for n,l,r in [('stand',1,24),('reach',46,54),('travel',55,74),('brake',75,84),('turn',85,98),('melee',99,143),('loaded',185,200),('collapse',218,240),('special high and low',241,280)]:
    print(n,'min',round(low[l-1:r].min(),5),'feet down',plant[l-1:r].sum(axis=1).min(),'lift range',np.round([a[l-1:r,1].min()-a[0,1],a[l-1:r,1].max()-a[0,1]],5))
print('steady support intervals',len(drift),'max planted drift per render pose',dx,'pixels')
if '--strict' in sys.argv:
    assert not entry
    assert low.min()>-.004 and a[:,2].max()<.002
    assert dx<.001
    print('PASS',u,flush=True)
