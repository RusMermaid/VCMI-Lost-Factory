"""Orthographic camera and softbox orbit. One full revolution on the real armature.
Blender -b UNIT.blend -t 2 -P turntable.py -- folder [--study | --frames 0,20,40]
The lantern travels with the boom. Only the studio boxes turn with the camera.
"""
from pathlib import Path
import sys,math,json,time,argparse,hashlib
sys.path.insert(0,str(Path(__file__).resolve().parent))
from take import bpy, scene, unit, point, geometry, transform, bounds, lens, shadow, Image, np
from mathutils import Vector,Matrix
p=argparse.ArgumentParser()
p.add_argument('folder',type=Path)
p.add_argument('--study',action='store_true');p.add_argument('--frames',default='all')
p.add_argument('--size',type=int,default=896);p.add_argument('--samples',type=int,default=24)
p.add_argument('--ortho',type=float,default=8.94)
args=p.parse_args(sys.argv[sys.argv.index('--')+1:])
folder=args.folder/unit;folder.mkdir(exist_ok=True,parents=True)
camera=bpy.data.objects['Reveal'];scene.camera=camera
camera.data.ortho_scale=args.ortho
studio={o:o.matrix_world.copy() for o in scene.objects if o.type=='LIGHT' and o.data.type=='AREA'}
assert len(studio)==6 and point not in studio
origin=Vector((-.165,0,2.979))
def pose(i):
    u=i/120.*math.tau
    scene.frame_set(i%24+1)
    a=math.radians(37)-u
    h=math.radians(17+2.5*math.sin(u*2))
    camera.location=origin+23*Vector((math.sin(a)*math.cos(h),-math.cos(a)*math.cos(h),math.sin(h)))
    camera.rotation_euler=(origin-camera.location).to_track_quat('-Z','Y').to_euler()
    orbit=Matrix.Translation(origin)@Matrix.Rotation(-u,4,'Z')@Matrix.Translation(-origin)
    for light,m in studio.items():light.matrix_world=orbit@m
    bpy.context.view_layer.update()
    return math.degrees(a)
s=args.size
scene.render.use_persistent_data=True
scene.render.resolution_x=scene.render.resolution_y=s
scene.render.resolution_percentage=100
scene.cycles.samples=args.samples
scene.cycles.use_adaptive_sampling=True
scene.cycles.adaptive_threshold=.024
scene.cycles.adaptive_min_samples=min(12,args.samples)
scene.cycles.seed=82104;scene.cycles.use_animated_seed=False
scene.cycles.use_denoising=False
scene.render.image_settings.compression=48
ids=range(120) if args.frames=='all' else [int(j)for j in args.frames.split(',')]
proof=[]
for i in ids:
    stem='%03d'%i;path=folder/(stem+'.png');meta=folder/(stem+'.json')
    if not args.study and path.exists() and meta.exists():continue
    start=time.time()
    yaw=pose(i)
    plane=lens(camera,s)
    v,f,mist,light,info=geometry()
    solid=transform(v,plane);steam=transform(mist,plane);lamp=transform(light,plane)
    info.update(dict(unit=unit,pose=i%24+1,frame=i,angle=round(yaw,3),camera='Turntable',size=s,samples=args.samples,
               subject=bounds(solid),steam=bounds(steam),lamp=lamp.mean(0).round(4).tolist(),
               light_bounds=bounds(lamp),watts=point.data.energy,height=v[:,2].min().item(),
               ground=transform(np.zeros((1,3)),plane)[0].tolist()))
    proof.append(info)
    if not args.study:
        info.update(shadow(folder/(stem+'.shadow.png'),s,plane,v,f))
        scene.render.filepath=str(path)
        bpy.ops.render.render(write_still=True)
        bb=Image.open(path).getbbox()
        assert min(bb[0],bb[1],s-bb[2],s-bb[3])>.026*s,(i,bb)
        info.update(rendered=bb,rgba_sha256=hashlib.sha256(path.read_bytes()).hexdigest())
        meta.write_text(json.dumps(info,indent=1)+'\n')
        print('ORBIT',unit,i,'sec',round(time.time()-start,2),flush=True)
if args.study:
    for key in ('subject','steam'):
        q=np.array([r[key] for r in proof])
        print(key,q[:,:2].min(axis=0),q[:,2:].max(axis=0))
    (folder/'angles.json').write_text(json.dumps(proof,indent=1)+'\n')
