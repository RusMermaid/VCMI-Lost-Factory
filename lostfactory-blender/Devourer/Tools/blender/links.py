"""Inspect the lengths of all hydraulic linkages against the machined rest length."""
import bpy,os,csv,sys
from pathlib import Path
scene=bpy.context.scene
rig=next(ob for ob in scene.objects if ob.type=='ARMATURE')
ram=[b.name[:-7] for b in rig.pose.bones if b.name.endswith('.Barrel')]
path=Path(sys.argv[sys.argv.index('--')+1]);path.mkdir(exist_ok=True,parents=True)
log=path/(scene['Unit']+'-links.csv')
with open(log,'w') as out:
 w=csv.writer(out);w.writerow(['Frame']+ram)
 trace=[]
 for f in range(1,scene.frame_end+1):
    scene.frame_set(f);b=rig.pose.bones
    row=[(b[name+'.Barrel'].head-b[name+'.Ram'].head).length/rig.data.bones[name+'.Barrel'].length for name in ram]
    for n in ram:
        a=b[n+".Barrel"].head;z=b[n+".Ram"].head
        if n.startswith("Flexor"):
            assert ((a+z)*.5-b[n+".Sleeve"].head).length<.001,n
            assert b[n+".Sleeve"].vector.normalized().dot((z-a).normalized())>.999,n
    trace.append(row)
    w.writerow([f]+row)
 for name,values in zip(ram,zip(*trace)):
    print(name,round(min(values),4),values.index(min(values))+1,round(max(values),4),values.index(max(values))+1)
