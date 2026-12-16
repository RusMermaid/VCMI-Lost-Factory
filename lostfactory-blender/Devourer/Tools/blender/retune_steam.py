"""Re-key only the twin relief jets, leaving all geometry untouched."""
from pathlib import Path
import sys,bpy,hashlib
sys.path.insert(0,str(Path(__file__).resolve().parent))
import exhale
scene=bpy.context.scene
unit=scene['Unit']
rig=next(o for o in scene.objects if o.type=='ARMATURE')
dst=Path(sys.argv[sys.argv.index('--')+1]).resolve()/(unit+'.blend')
assert not dst.exists() and dst!=Path(bpy.data.filepath)
group=[o for o in scene.objects if o.type=='MESH' and o.parent_bone.startswith('Relief.')]
assert len(group)==28
assert all(o.animation_data.action.fcurves.find('location',index=2) for o in group)
scene.frame_set(1)
exhale.animate(scene,rig,unit=='Copperjaw',rebake=True)
for f in (25,31,37,42,45):
    scene.frame_set(f)
    print('Check',f,sum(not o.hide_render for o in group),max(o.location.z for o in group),flush=True)
scene.frame_set(1)
scene['Safety valve']='Shortened release column, frames 25–45. Low-pressure idle steam has independent controls.'
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(dst),compress=True)
print('UPDATED',unit,hashlib.sha256(dst.read_bytes()).hexdigest())
