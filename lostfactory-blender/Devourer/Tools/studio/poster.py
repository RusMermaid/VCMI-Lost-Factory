"""Pose the editable Lost Factory masters for the reveal. Blender 4.3 Cycles.
 Run once per unit with -- output-folder [sample-count] [pixel-width] [pose names].
 All changes remain in memory, so the battle animation is never overwritten.
 """
import bpy,sys,math,time,hashlib,json
from pathlib import Path
from mathutils import Vector, Matrix
from math import radians as rad, sin,cos
import numpy as np
A=sys.argv[sys.argv.index('--')+1:]
root=Path(A[0]).resolve()
samples=int(A[1]);sz=int(A[2])
root.mkdir(parents=True,exist_ok=True)
s=bpy.context.scene
n=s['Unit']
up=n=='Copperjaw'
arm=next(o for o in s.objects if o.type=='ARMATURE')
cam=s.camera=bpy.data.objects['Reveal']
b=arm.pose.bones
O=Vector((-.165,0.,2.979))
lights={o:o.matrix_world.copy() for o in s.objects if o.type=='LIGHT' and o.data.type=='AREA'}
print('STAGE', [(o.name,o.data.type,o.data.energy,tuple(round(a,3)for a in o.matrix_world.translation)) for o in s.objects if o.type=='LIGHT'])
print('CAM',cam.data.type, cam.data.ortho_scale,cam.location)
print('SCENE',s.render.engine,s.view_settings.view_transform,s.view_settings.look,s.view_settings.exposure,s.render.film_transparent)
s.render.resolution_x=s.render.resolution_y=sz
s.render.resolution_percentage=100
s.render.use_persistent_data=True
s.render.film_transparent=True
s.render.image_settings.file_format='PNG'
s.render.image_settings.color_mode='RGBA'
s.render.image_settings.color_depth='8'
s.render.image_settings.compression=51
s.render.use_compositing=False
s.cycles.use_denoising=False
s.cycles.samples=samples
s.cycles.seed=81603
s.cycles.use_animated_seed=False
s.cycles.use_adaptive_sampling=True
s.cycles.adaptive_threshold=.022
s.cycles.adaptive_min_samples=min(8,samples)
s.cycles.max_bounces=5
s.cycles.glossy_bounces=3
s.cycles.diffuse_bounces=2
s.cycles.caustics_reflective=False
s.cycles.caustics_refractive=False
s.cycles.volume_step_rate=1.65
for tree in bpy.data.node_groups:
 for node in tree.nodes:
    if node.bl_idname=='ShaderNodeAmbientOcclusion':node.samples=3 if samples>10 else 1
# frame / angle from side / elevation / lens / jaw angles / boom / sway / yaw / pitch / roll / pilot
poses={
'chomp':(173,31,6,46,32,26,5,10,2,13,1,0),
'predator':(173,67,8,41,36,36,11.5,14,1,1,-3.5,18),
}
pilot_orig={}
def poseshot(key):
    f,az,el,lens,hi,lo,boom,sway,yaw,pitch,bank,fire=poses[key]
    s.frame_set(f)
    original_jaw=(b['Maxilla'].rotation_euler.y,b['Mandible'].rotation_euler.y)
    def pose(k,**kw):
        for dim,v in kw.items():setattr(b[k].rotation_euler,dim,rad(v))
    pose('Maxilla',y=26.5-hi)
    pose('Mandible',y=lo-28)
    pose('Derrick',y=-boom)
    pose('Pendulum',x=sway-bank,y=boom-pitch+(6 if up else -9))
    pose('Hull',x=bank,y=pitch,z=yaw)
    pose('Neck',y=-1 if up else 1)
    if not up:
        b['Hull'].location.x=1.61
        b['Hull'].location.z=.045
        b['Foot.F.L'].location=(1.12,-.28,0.)
        b['Foot.F.R'].location=(.82,-.41,0.)
        b['Foot.B.R'].location=(.4,-.21,0.)
        b['Foot.F.L'].rotation_euler.y=0
        b['Foot.F.R'].rotation_euler.y=0
    if up:
        b['Hull'].location=(.67,.14,.02)
        b['Foot.F.L'].location=(.61,-.28,0.)
        b['Foot.F.R'].location=(1.07,.45,0.)
        b['Foot.B.L'].location=(-.35,-.32,0.)
        b['Foot.B.R'].location=(.28,-.25,0.)
        b['Foot.F.L'].rotation_euler.y=0
        b['Foot.F.R'].rotation_euler.y=0
    for k in ['Hull','Neck','Maxilla','Mandible','Derrick','Pendulum','Foot.F.L','Foot.F.R','Foot.B.L','Foot.B.R']:
        b[k].keyframe_insert(data_path='rotation_euler',frame=f)
        b[k].keyframe_insert(data_path='location',frame=f)
    print('HULL',key,tuple(b['Hull'].location))
    if up:
        for o in s.objects:
            if o.type=='LIGHT' and 'pilot' in o.name.lower():
                o.data.energy=fire
                o.data.keyframe_insert(data_path='energy',frame=f)
            if o.name.startswith(('Pilot flame','Pilot heart')):
                o.scale.z=pilot_orig.setdefault((o.name,f),o.scale.z)*1.40
                o.keyframe_insert(data_path='scale',frame=f)
    a,h=rad(az),rad(el)
    direct=Vector((sin(a)*cos(h),-cos(a)*cos(h),sin(h)))
    aim=O+Vector((.64,0.,0.))
    cam.data.type='PERSP';cam.data.lens=lens;cam.data.sensor_width=36.
    cam.data.sensor_fit='HORIZONTAL'
    cam.rotation_euler=(-direct).to_track_quat('-Z','Y').to_euler()
    cam.data.shift_x=cam.data.shift_y=0.
    M=Matrix.Translation(O)@Matrix.Rotation(rad(az-37),4,'Z')@Matrix.Translation(-O)
    for light,m in lights.items():light.matrix_world=M@m
    bpy.context.view_layer.update()
    # Keep the two small wet bridges seated in the tips when the jaws open.
    if not up:
        root_joint=arm.data.bones['Neck'].head_local
        da=b['Maxilla'].rotation_euler.y-original_jaw[0]
        db=b['Mandible'].rotation_euler.y-original_jaw[1]
        for o in s.objects:
            if o.hide_render or not o.name.startswith('Mucilage'):continue
            carrier=o.data.shape_keys
            assert len(o.data.vertices)==740
            for block in carrier.key_blocks:
                for i,p in enumerate(block.data):
                    u=(i//20)/36
                    # Weighted shortest-arc rotation for the pulled glycerine.
                    theta=da*(1-u)+db*u
                    p.co=root_joint+Matrix.Rotation(theta,3,'Y')@(p.co-root_joint)
        bpy.context.view_layer.update()
    if samples==0:
        import runpy
        script=Path(bpy.data.filepath).resolve().parents[1]/'Tools/blender/clearance.py'
        before=sys.argv
        sys.argv=[str(script),'--']
        safe=runpy.run_path(str(script))
        safe['check'](key)
        sys.argv=before
    coords=[[],[]]
    checklist={}
    for o in s.objects:
        if o.hide_render or o.type!='MESH' or o.parent_bone.startswith('Relief.'):continue
        mist=o.parent_bone.startswith('Steam.')
        if mist and o.color[3]<.0001:continue
        if not mist and o.parent_bone.startswith('Foot.'):
            pts=np.array([tuple(o.matrix_world@v.co) for v in o.data.vertices])
            checklist[o.parent_bone]=min(checklist.get(o.parent_bone,1e4),float(pts[:,2].min()))
        coords[int(mist)].extend(tuple(o.matrix_world@Vector(v))for v in o.bound_box)
    hard=np.array(coords[0]);gas=np.array(coords[1]); R=np.array(cam.rotation_euler.to_matrix(),dtype='f')
    def points(q,d):
        view=(q-np.array(aim+direct*d))@R
        return (-view[:,:2]/view[:,2:3])*lens/36
    def extent(d):
        v=points(hard,d)
        if len(gas):v=np.vstack([v,points(gas,d)])
        return np.stack([v.min(axis=0),v.max(axis=0)])
    near,far=7.,42.
    for j in range(18):
        test=(near+far)/2.
        if np.ptp(extent(test),axis=0).max()>.92:near=test
        else:far=test
    cam.location=aim+direct*far
    cam.data.shift_x,cam.data.shift_y=extent(far).mean(axis=0).tolist()
    bpy.context.view_layer.update()
    bulb=next(o for o in s.objects if o.name.startswith('Amber mica'))
    lamp=points(np.array([tuple(bulb.matrix_world@v.co) for v in bulb.data.vertices]),far).mean(axis=0)-extent(far).mean(axis=0)
    lamp=[.5+float(lamp[0]),.5-float(lamp[1])]
    print('SHOT',key,'bounds',extent(far),'distance',far,'feet',checklist,'angle',az,el, 'lamp',lamp,flush=True)
    path=root/(n+'-'+key+'.png')
    if '--save-copy' in A:
        target=root/(n+'-'+key+'.blend')
        if target.exists() or target==Path(bpy.data.filepath).resolve():
            raise FileExistsError('Choose an empty pose folder for a scene copy')
        # A zero-sample dry run still produces a render-ready pose copy.
        if not samples:
            s.cycles.samples=100
            s.cycles.adaptive_min_samples=8
        s.render.filepath='//'+n+'-'+key+'.png'
        bpy.ops.wm.save_as_mainfile(filepath=str(target),copy=True,compress=True)
    if not samples:return
    t=time.time()
    s.render.filepath=str(path)
    bpy.ops.render.render(write_still=True)
    report=dict(unit=n,pose=key,master_sha256=hashlib.sha256(Path(bpy.data.filepath).read_bytes()).hexdigest(),frame=f,azimuth=az,elevation=el,camera_position=list(cam.location),focal_mm=lens,feet=checklist,lamp=lamp,samples=samples,width=sz,rgba_sha256=hashlib.sha256(path.read_bytes()).hexdigest())
    path.with_suffix('.json').write_text(json.dumps(report,indent=2)+'\n')
    print('DONE',path,round(time.time()-t,2),flush=True)
key='predator' if up else 'chomp'
if A[3:] not in ([key],[key,'--save-copy']):
    raise SystemExit('Supply '+key+' and optionally --save-copy')
poseshot(key)
