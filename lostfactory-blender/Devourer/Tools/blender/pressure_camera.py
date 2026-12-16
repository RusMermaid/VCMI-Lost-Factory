"""Two turns at 30 fps. The camera follows a very short arc around the side valve.
Only the last half-frame of the idle wraps, in memory. Never saves a Blender file.
"""
from pathlib import Path
from math import sin,cos,radians,degrees,tau
from mathutils import Vector
import sys,os,bpy,hashlib,json,argparse,time
from PIL import Image
p=argparse.ArgumentParser()
p.add_argument('out',type=Path);p.add_argument('--samples',type=int,default=24)
p.add_argument('--frames',type=int,nargs='+');p.add_argument('--size',type=int,default=960)
p.add_argument('--audit',action='store_true')
a=p.parse_args(sys.argv[sys.argv.index('--')+1:])
scene=bpy.context.scene
name=scene['Unit'];up=name=='Copperjaw'
def sha(file):return hashlib.sha256(Path(file).read_bytes()).hexdigest()
master=sha(bpy.data.filepath)
camera=bpy.data.objects['Engine' if up else 'Tank']
scene.camera=camera
rig=next(o for o in scene.objects if o.type=='ARMATURE')
b=rig.pose.bones
bulbs=sorted((o for o in scene.objects if o.name.startswith('Viscous blister ')),key=lambda x:x.name)
assert len(bulbs)==(0 if up else 11)
root=a.out.resolve()/name;root.mkdir(exist_ok=True,parents=True)
# Interpolate 24 -> 1, respecting the flywheel's four-fold and the
# pressure dial's six-fold symmetry. Copperjaw completes one revolution.
for act in bpy.data.actions:
    for fc in act.fcurves:
        keys=fc.keyframe_points
        if len(keys)<25 or keys[0].co[0]!=1 or keys[24].co[0]!=25:continue
        angle=0
        if fc.array_index==1 and fc.data_path.endswith('rotation_euler'):
            if '"Gauge.' in fc.data_path:angle=tau if up else tau/6
            if '"Flywheel"' in fc.data_path:angle=tau/4
        keys[24].co[1]=keys[0].co[1]+angle
        keys[23].interpolation='LINEAR'
        fc.update()
scene.render.resolution_percentage=100
scene.render.resolution_x=scene.render.resolution_y=a.size
scene.render.use_persistent_data=True
scene.render.image_settings.compression=48
scene.cycles.samples=a.samples
scene.cycles.adaptive_min_samples=min(12,a.samples)
scene.cycles.adaptive_threshold=.026
scene.cycles.use_adaptive_sampling=True
scene.cycles.seed=270629
scene.cycles.use_animated_seed=False
scene.cycles.use_denoising=False
scene.cycles.max_bounces=4
scene.cycles.glossy_bounces=3
scene.cycles.diffuse_bounces=1
scene.cycles.caustics_reflective=scene.cycles.caustics_refractive=False
scene.cycles.volume_step_rate=2.7
for t in bpy.data.node_groups:
    for node in t.nodes:
        if node.bl_idname=='ShaderNodeAmbientOcclusion':node.samples=4
anchor=Vector((-1.024,-1.381,2.873) if up else (-1.001,-1.35,3.012))
def place(i):
    tick=i%48
    frame=1+tick//2
    scene.frame_set(frame,subframe=.5 if tick%2 else 0.)
    t=i*tau/96
    yaw=radians(12+5.8*sin(t))
    pitch=radians((8 if up else 9)+2.04*(cos(t)-.2))
    camera.location=anchor+23*Vector((cos(pitch)*sin(yaw),-cos(pitch)*cos(yaw),sin(pitch)))
    camera.rotation_euler=(anchor-camera.location).to_track_quat('-Z','Y').to_euler()
    camera.data.ortho_scale=(2.412 if up else 2.357)+.046*cos(t)
    bpy.context.view_layer.update()
    rec=dict(index=i,unit=name,master=master,pose=1+tick*.5,size=a.size,samples=a.samples,
             angle=[degrees(yaw),degrees(pitch)],scale=camera.data.ortho_scale,
             crank=degrees(b['Gauge.L'].rotation_euler.y))
    if up:
        for k in ['L','R']:
            axle=b['Gauge.'+k];rod=b['Connecting rod.'+k];slide=b['Slide.'+k]
            assert (slide.head-rod.tail).length<.00002
            assert abs((slide.head-rod.head).length-.407)<.00002
            rec['piston'+k]=(slide.head-axle.head).dot(slide.vector.normalized())
    else:
        rec['bubbles']=[[round(v,6)for v in (*o.location,*o.scale)]for o in bulbs]
    return rec
if a.audit:
    led=[place(i)for i in range(97)]
    for key in led[0]:
        if key!='index':assert led[0][key]==led[-1][key] or key in ['angle','scale']
    if up:
        angles=[r['crank'] for r in led]
        deltas=[(y-x)%360 for x,y in zip(angles,angles[1:])]
        assert min(deltas)>4 and max(deltas)<10 and abs(sum(deltas)-720)<.001
    for k in ('pistonL','pistonR') if up else ['bubbles']:
        assert len({str(z[k])for z in led})==48
    (root/'Measurements.json').write_text(json.dumps(led,indent=1)+'\n')
    print('AUDIT',name,len(led),'pressures',flush=True)
else:
    for i in a.frames if a.frames else range(96):
        assert 0<=i<96
        path=root/('%03d.png'%i)
        meta=path.with_suffix('.json')
        if path.exists() and meta.exists():
            record=json.loads(meta.read_text())
            assert record['index']==i and record['sha256']==sha(path)
            assert (record['master'],record['samples'],record['size'])==(master,a.samples,a.size)
            continue
        rec=place(i)
        t=time.monotonic()
        scene.render.filepath=str(path)
        bpy.ops.render.render(write_still=True)
        with Image.open(path) as im:
            assert im.mode=='RGBA' and im.size==(a.size,a.size)
            rec.update(sha256=sha(path),bounds=im.getbbox())
        meta.write_text(json.dumps(rec,indent=1)+'\n')
        print('PLANT',name,i,round(time.monotonic()-t,1),flush=True)
