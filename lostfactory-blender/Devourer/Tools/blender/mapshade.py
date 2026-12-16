"""Render an adventure-map ground shadow. The key light projects left on the adventure map.
blender -b Devourer.blend --python-exit-code 1 -P mapshade.py -- map_shadows
"""
from pathlib import Path
import bpy,sys,json,numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parent))
import take
s=bpy.context.scene
folder=Path(sys.argv[sys.argv.index('--')+1])/s['Unit'];folder.mkdir(exist_ok=True,parents=True)
records={}
eligible=(*range(1,46),*range(114,129))
selection=sys.argv[sys.argv.index('--')+2:]
frames=[int(x) for x in selection] if selection else eligible
assert all(i in eligible for i in frames)
for i in frames:
    s.frame_set(i);bpy.context.view_layer.update()
    v,f,*_=take.geometry()
    p=take.lens(bpy.data.objects['Battle'],1664)
    right=p[0,:2]/np.linalg.norm(p[0,:2])
    # Offset the right-facing combat shadow by -0.83 unit for every vertical unit.
    # This produces a -0.673 right vector with the same receding component.
    v=v.copy();v[:,:2]-=v[:,2:3]*.83*right
    name=folder/('%03d.png'%i)
    m=take.shadow(name,1664,p,v,f)
    assert min(m['shadow_bounds'][:2])>=0 and max(m['shadow_bounds'][2:])<1664
    records[i]=m
(folder/'shadows.json').write_text(json.dumps(records,indent=2)+'\n')
print('MAP SHADOWS',s['Unit'],len(records),min(x['shadow_rendered'][0] for x in records.values()))
