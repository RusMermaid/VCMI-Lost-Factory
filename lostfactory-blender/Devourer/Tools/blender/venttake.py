"""Film the keyed high-pressure volume pass with the matching, taller camera.
Its lower central half aligns to the existing 166 x 184 battle projection exactly.
"""
import bpy, numpy as np, hashlib, json,sys,os,time,math,argparse
from pathlib import Path
from PIL import Image
sys.path.insert(0,str(Path(__file__).resolve().parent))
import exhale
from mathutils import Vector as V
p=argparse.ArgumentParser()
p.add_argument('folder');p.add_argument('--samples',type=int,default=6)
p.add_argument('--size',type=int,default=1328)
p.add_argument('--frames',nargs='*',type=int)
a=p.parse_args(sys.argv[sys.argv.index('--')+1:])
s=bpy.context.scene;unit=s['Unit'];d=Path(a.folder)/unit
d.mkdir(parents=True,exist_ok=True)
s.camera=bpy.data.objects['Relief']
cam=s.camera
base=bpy.data.objects['Battle']
s.render.resolution_x=s.render.resolution_y=a.size;s.render.resolution_percentage=100
s.render.use_persistent_data=True;s.render.film_transparent=True
s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGBA'
s.cycles.samples=a.samples;s.cycles.use_adaptive_sampling=False
s.cycles.max_bounces=2;s.cycles.volume_bounces=0;s.cycles.use_denoising=False
s.cycles.seed=144269
s.cycles.volume_step_rate=2.46
s.cycles.use_animated_seed=False
for col in s.collection.children:
    col.hide_render=col.name[:2].isdigit() and col.name[:2] not in ('00','91','95','96')
    if col.name.startswith('91'):assert col.name==exhale.TAIL
def coordinates(camera,point,wh):
    p=camera.matrix_world.inverted()@V(point)
    return np.array([(p.x/camera.data.ortho_scale+.5)*wh[0],(.5-p.y/camera.data.ortho_scale)*wh[1]])
for pt in [(0,0,0),(-1.,-.57,4.1),(3.55,-.71,7.21)]:
    assert np.allclose(coordinates(base,pt,(166,184))+[83,184],coordinates(cam,pt,(332,368)),atol=.0001)
for f in (a.frames if a.frames else range(25,46)):
    file=d/('vent-%03d.png'%f);meta=file.with_suffix('.json')
    if file.exists() and meta.exists():continue
    s.frame_set(f);bpy.context.view_layer.update()
    visible=[obj for obj in bpy.data.collections[exhale.TAIL].objects if not obj.hide_render]
    vents=[]
    for o in s.objects:
        if not o.name.startswith('Cowl bead'):continue
        p=sum((o.matrix_world@v.co for v in o.data.vertices),V())/len(o.data.vertices)
        vents.append(coordinates(cam,p,(332,368)).tolist())
    t=time.time()
    if visible:
        s.render.filepath=str(file.resolve());bpy.ops.render.render(write_still=True)
    else:
        Image.new('RGBA',(a.size,a.size)).save(file)
    with Image.open(file) as im:
        assert im.size==(a.size,a.size) and im.mode=='RGBA'
        box=im.getbbox()
        if box:assert min(box[0],box[1],a.size-box[2],a.size-box[3])>6,(f,box)
    rec=dict(frame=f,unit=unit,sha256=hashlib.sha256(file.read_bytes()).hexdigest(),size=a.size,box=box,
        ground=coordinates(cam,(0,0,0),(332,368)).tolist(),vents=vents,parcels=len(visible),samples=a.samples)
    meta.write_text(json.dumps(rec,indent=1)+'\n')
    print('JET',unit,f,len(visible),box,round(time.time()-t,3),flush=True)
