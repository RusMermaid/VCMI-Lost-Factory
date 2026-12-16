"""Non-destructive macro plates directly from an editable machine.
Run with the desired master already open, using --out and a private folder.
Each call adds an in-memory camera and never saves the original scene.
"""
import argparse,bpy,sys,re,time,json,hashlib,math
from pathlib import Path
from mathutils import Vector as V
from math import cos,sin,radians,atan2
p=argparse.ArgumentParser()
p.add_argument('--out',type=Path,required=True)
p.add_argument('--size',type=int,default=1920)
p.add_argument('--samples',type=int,default=54)
p.add_argument('--shots',nargs='+',default=['Valve','Lens','Lamp','Mouth'])
a=p.parse_args(sys.argv[sys.argv.index('--')+1:])
assert 300<=a.size<=4096 and 2<=a.samples<=300
scene=bpy.context.scene
name=scene['Unit']
up=name=='Copperjaw'
assert up or name=='Devourer'
def sha(f):return hashlib.sha256(Path(f).read_bytes()).hexdigest()
source=sha(bpy.data.filepath)
folder=a.out.resolve()/name
folder.mkdir(exist_ok=True,parents=True)
props=bpy.data.cameras.new('Index • macro')
props.type='ORTHO'
cam=bpy.data.objects.new('Temporary inspection',props)
scene.collection.objects.link(cam)
scene.camera=cam
scene.render.resolution_x=scene.render.resolution_y=a.size
scene.render.resolution_percentage=100
scene.render.film_transparent=True
scene.render.image_settings.file_format='PNG'
scene.render.image_settings.color_mode='RGBA'
scene.render.image_settings.color_depth='8'
scene.render.image_settings.compression=42
scene.render.use_persistent_data=True
scene.cycles.samples=a.samples
scene.cycles.adaptive_min_samples=min(17,a.samples)
scene.cycles.adaptive_threshold=.014
scene.cycles.use_adaptive_sampling=True
scene.cycles.seed=907105
scene.cycles.use_animated_seed=False
scene.cycles.use_denoising=False
scene.cycles.max_bounces=5
scene.cycles.glossy_bounces=3
scene.cycles.diffuse_bounces=2
scene.cycles.caustics_reflective=scene.cycles.caustics_refractive=False
scene.cycles.volume_step_rate=2
def at(frame):
    scene.frame_set(frame)
    bpy.context.view_layer.update()
def look(anchor,yaw,pitch,scale):
    y,p=radians(yaw),radians(pitch)
    cam.location=V(anchor)+23*V((cos(p)*sin(y),-cos(p)*cos(y),sin(p)))
    cam.rotation_euler=(V(anchor)-cam.location).to_track_quat('-Z','Y').to_euler()
    cam.data.ortho_scale=scale
    bpy.context.view_layer.update()
    return {'focus':list(anchor),'yaw':yaw,'pitch':pitch,'scale':scale}
def aim(kind):
    if kind=='Valve':
        at(11 if up else 16)
        return look((-1.03,-1.370,2.911 if up else 3.022),12,10.5,2.461 if up else 2.417)
    if kind=='Lens':
        at(4)
        obj=next(o for o in scene.objects if o.name.startswith('Searchlight • arc mantle'))
        near=[obj.matrix_world@v.co for v in obj.data.vertices if v.co.y<0]
        assert len(near)==336
        anchor=sum(near,V())/len(near)
        return look(anchor+V((.031,0,-.031)),40,21,1.375)
    if kind=='Lamp':
        at(19)
        obj=next(o for o in scene.objects if o.name.startswith('Working lantern • local'))
        return look(obj.matrix_world.translation+V((.113,.079,.101)),18,-2.5,1.675)
    if kind=='Tread':
        at(1)
        return look((.912,-1.769,.551),34,16,1.985)
    if kind=='Bridle':
        at(1)
        return look((.956,0,5.071),18,31,3.416)
    if kind.startswith('Mouth'):
        which=kind[5:]
        assert which in ('','A','B','C')
        frame,scale,yaw,elev={'':(177,3.07,29,5),'A':(175,3.39,20,7),'B':(177,3.47,59,2),'C':(180,2.95,23,-2)}[which]
        at(frame)
        teeth=[o for o in scene.objects if re.match(r'(Gilded tip|Forged tooth|Gold tooth) (\d\d)',o.name)]
        assert len(teeth)==20
        central=[o.matrix_world@(sum([V(c)for c in o.bound_box],V())/8) for o in teeth]
        bubble=[o for o in scene.objects if o.name.startswith('Mucilage')]
        assert len(bubble)==(0 if up else 2)
        assert up or any(not o.hide_render for o in bubble)
        focus=sum(central,V())/len(central)+V((-.076,-.085,.043))
        return look(focus,yaw,elev,scale)
    raise ValueError(kind)
for kind in a.shots:
    t=time.monotonic()
    lens=aim(kind)
    rec={'shot':kind,'lens':lens,'pose':scene.frame_current,'master':source,'unit':name,'size':a.size,'samples':a.samples}
    path=folder/(kind+'.png');meta=path.with_suffix('.json')
    if meta.is_file():
        old=json.loads(meta.read_text())
        assert old.pop('sha256')==sha(path) and old==rec
        continue
    print('FOCUS',kind,lens,flush=True)
    scene.render.filepath=str(path)
    bpy.ops.render.render(write_still=True)
    rec['sha256']=sha(path)
    meta.write_text(json.dumps(rec,indent=1)+'\n')
    print('DETAIL',name,kind,scene.frame_current,a.samples,round(time.monotonic()-t,1),flush=True)
assert source==sha(bpy.data.filepath)
