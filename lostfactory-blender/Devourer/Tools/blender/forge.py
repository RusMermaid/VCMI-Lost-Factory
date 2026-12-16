"""Build the two self-contained Blender masters and render a proof frame.
blender -b --factory-startup --python-exit-code 1 -P forge.py -- Devourer output_dir [--proof]
"""
import bpy,sys,os,json,time,argparse,math
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
import shop,metal,mill
from shop import V,Q,E,X,Y,Z,O,rad,cos,sin
def aim(o,point):
    o.rotation_euler=(V(point)-o.location).to_track_quat('-Z','Y').to_euler()
def stage(scene,up):
    scene.render.engine='CYCLES'
    scene.cycles.samples=32
    scene.cycles.use_denoising=False;scene.cycles.max_bounces=5
    scene.cycles.volume_bounces=1;scene.cycles.volume_step_rate=2.5
    scene.cycles.transparent_max_bounces=7
    scene.cycles.sample_clamp_indirect=3.0
    scene.render.film_transparent=True
    scene.render.resolution_percentage=100
    scene.render.image_settings.file_format='PNG';scene.render.image_settings.color_mode='RGBA'
    scene.view_settings.view_transform='AgX';scene.view_settings.look='AgX - Very High Contrast'
    scene.view_settings.exposure=-.912 if not up else -.927
    scene.world=bpy.data.worlds.new('Wasteland overcast');scene.world.use_nodes=True
    w=scene.world.node_tree.nodes.get('Background');w.inputs[0].default_value=(.42,.465,.55,1)
    w.inputs[1].default_value=.44 if not up else .353
    lighting=bpy.data.collections.new('95   Workshop softboxes');scene.collection.children.link(lighting)
    for name,loc,power,tint,dim,sy in [
       ('Sky window',(.87,-5.55,8.36),678,(1,.948,.872),5.422,2.48),
       ('Steel strip',(-4.67,-3.08,5.218),381,(.788,.884,1),1.18,4.45),
       ('Sunlit rim',(-3.18,4.3,7.54),835,(1,.844,.71),3.415,2.22),
       ('Reflector',(5.85,2.,4.7),417,(1,.94,.876),1.39,4.37),
       ('Door',(4.32,-6.81,2.63),129,(.951,.966,1),2.418,5.9),
       ('Foot bounce',(.24,-1.2,-3.55),68,(.74,.641,.514),4.72,4.8)]:
        l=bpy.data.lights.new(name,'AREA')
        l.shape='RECTANGLE';l.size=dim;l.size_y=sy;l.energy=power;l.color=tint
        obj=bpy.data.objects.new(name,l);lighting.objects.link(obj)
        obj.location=loc;aim(obj,(0,0,2.54))
    cameras=bpy.data.collections.new('96   Cameras');scene.collection.children.link(cameras)
    def camera(name,yaw,pitch,distance,scale,target):
        d=bpy.data.cameras.new(name);d.type='ORTHO';d.ortho_scale=scale
        o=bpy.data.objects.new(name,d);cameras.objects.link(o)
        a=rad(yaw);p=rad(pitch)
        o.location=V(target)+distance*V((sin(a)*cos(p),-cos(a)*cos(p),sin(p)))
        aim(o,target);return o
    scene.camera=camera('Reveal',27,14,23,7.928,(-.241,0,2.953))
    camera('Side',0,10,25,7.965,(.033,0,2.948))
    camera('Regulator',146,17,24,8.112,(-.28,0,2.951))
    camera('Reverse',180,10,25,7.986,(.033,0,2.965))
    camera('Rear',-137,20,23,7.984,(-.29,0,2.896))
    camera('Intake',65,17,24,8.092,(.16,0,2.992))
    battle=camera('Battle',29,16,24,208/17.5,(.0,0,2.65))
    import exhale
    exhale.inspect_camera(cameras,battle)
    camera('Portrait',52 if not up else 40,14 if not up else 11,23,4.25,(.73,0,3.34))
    camera('Front',90,8,23,7.725,(0,0,2.922))
    camera('Engine',12,8,23,2.346,(-1.024,-1.381,2.873))
    camera('Glass',27,19,23,2.485,(1.299,-.883,3.843))
    camera('Hoist',18,32,24,3.01,(1.333,0,5.263))
    camera('Tank',12,9,23,2.286,(-1.001,-1.35,3.012))
    camera('Boot',34,16,23,1.995,(.88,-1.75,.618))
    camera('Stern',-94,25,22,3.32,(-1.557,0,2.885))
    camera('Chamber',48,19,23,2.799,(-.923,-1.241,2.94))
    camera('Plan',0,89.999,25,7.1,(.27,0,2.6))
    scene.render.resolution_x=scene.render.resolution_y=1600;scene.render.fps=15
def pose(obj,up):
    b=obj.pose.bones
    b['Maxilla'].rotation_euler.y=0
    b['Mandible'].rotation_euler.y=0
    b['Pendulum'].rotation_euler.y=rad(-7)
    for side in ['L','R']:
        for i in range(5):
            v=b['Steam.'+side+'.'+str(i)]
            t=.006+i*.24
            v.location=(-t*.21-.047*sin(t*8),.07*cos(t*7),t*.816)
            v.scale=V((.7+1.19*t,.75+.85*t,1.14))*(.526-.08*t+.427*sin(t*math.pi))
def run(a):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc=bpy.context.scene;up=a.name=='Copperjaw'
    sc.name=a.name+'   |   Wasteland works'
    out=Path(a.folder).resolve();out.mkdir(parents=True,exist_ok=True)
    stage(sc,up)
    sh=shop.Shop(sc,metal.materials(up,a.proof),0 if a.proof else 1)
    import gilding
    gilding.install(sc,sh.m,up)
    feet=mill.construct(sh,up)
    obj=sh.finish(a.name);pose(obj,up)
    if up:
        import steamwork
        steamwork.baking(obj)
    import controls
    controls.handles(sc,obj)
    sc.frame_start=1;sc.frame_end=1;sc.frame_set(1)
    if not a.proof:
        import motion
        motion.animate(sc,obj,up,feet,out)
        if not up:
            import slime
            slime.makefilm(sh,sc,obj)
            slime.reservoir(sc)
        import exhale
        exhale.animate(sc,obj,up)
    bpy.context.view_layer.update()
    sc['Origin']='Original fan work • RusMermaid • Factory 7B'
    sc['Unit']=a.name
    print('GEOMETRY',len([o for o in sc.objects if o.type=='MESH']),'meshes,',sum(len(o.data.polygons) for o in sc.objects if o.type=='MESH'),'polygons,',len(obj.data.bones),'bones',flush=True)
    for ar in bpy.context.screen.areas:
        if ar.type=='VIEW_3D':
            v=ar.spaces.active;v.overlay.show_overlays=False
            v.region_3d.view_distance=9.4;v.region_3d.view_location=(0,0,2.62);v.region_3d.view_rotation=sc.camera.rotation_euler.to_quaternion()
            v.region_3d.view_perspective='ORTHO';v.shading.color_type='MATERIAL';v.shading.show_cavity=True
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(out/(a.name+'.blend')),compress=True)
    if a.render:
        gilding.mask_output(sc,out/a.name)
        sc.render.resolution_x=sc.render.resolution_y=a.size;sc.cycles.samples=a.samples
        for cam in a.render.split(','):
            sc.camera=bpy.data.objects[cam];sc.render.filepath=str(out/(a.name+'-'+cam+'.png'))
            bpy.ops.render.render(write_still=True)
if __name__=='__main__':
    ap=argparse.ArgumentParser()
    ap.add_argument('name',choices=['Devourer','Copperjaw'])
    ap.add_argument('folder')
    ap.add_argument('--proof',action='store_true')
    ap.add_argument('--render',default='')
    ap.add_argument('--samples',type=int,default=6);ap.add_argument('--size',type=int,default=704)
    run(ap.parse_args(sys.argv[sys.argv.index('--')+1:]))
