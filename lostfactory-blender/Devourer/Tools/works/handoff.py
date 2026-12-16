"""Finish the editable building UI. Source poses and geometry are checked again
when each saved master is opened. Run this on a copy of a foundry.py build.
blender -b Gantry.blend --disable-autoexec -t 1 -P handoff.py -- folder [--check]
"""
import bpy,sys,math,hashlib,json
from pathlib import Path
from mathutils import Vector as V, Euler
from array import array
args=sys.argv[sys.argv.index('--')+1:]
dest=Path(args[0]).resolve();dest.mkdir(exist_ok=True,parents=True)
scene=bpy.context.scene
src=Path(bpy.data.filepath).resolve()
up=scene['Works']=='Upgraded Gantry'
label='Gantry-Up' if up else 'Gantry'
rig=next(obj for obj in scene.objects if obj.type=='ARMATURE')
data=rig.data
front=scene.objects['Inspection • south-east']
plaques=dest/(label+'-source.json')
assert src.stem==label and bpy.app.version[:2]==(4,3)
assert not bpy.data.libraries and not bpy.data.images
assert len(rig.pose.bones)==75+int(up)
def fingerprint():
    surfaces=hashlib.sha256()
    controls=hashlib.sha256()
    motions=hashlib.sha256()
    count=0;verts=0;polys=0
    for o in sorted(scene.objects,key=lambda v:v.name):
        if o.type=='MESH':
            m=o.data;count+=1
            verts+=len(m.vertices);polys+=len(m.polygons)
            names=(o.name,o.parent_bone,[(p.material.name if p.material else '')for p in o.material_slots])
            surfaces.update(repr(names).encode())
            for section,member,t,channels in ((m.vertices,'co','f',3),(m.loops,'vertex_index','i',1),(m.polygons,'material_index','i',1),(m.polygons,'loop_start','i',1)):
                a=array(t,[0])*(len(section)*channels)
                section.foreach_get(member,a);surfaces.update(a.tobytes())
    for b in rig.pose.bones:
        controls.update(repr((b.name,b.parent.name if b.parent else '',[list(c)for c in b.bone.matrix_local])).encode())
    action=rig.animation_data.action
    for curve in sorted(action.fcurves,key=lambda f:(f.data_path,f.array_index)):
        motions.update(repr((curve.data_path,curve.array_index,[(list(k.co),k.interpolation)for k in curve.keyframe_points])).encode())
    return dict(parts=count,vertices=verts,faces=polys,controls=len(rig.pose.bones),
                curves=len(action.fcurves),materials=len(bpy.data.materials),mesh=surfaces.hexdigest(),
                bones=controls.hexdigest(),animation=motions.hexdigest())

def markers():
    wires=[]
    def shape(name,paths):
        v=[];e=[]
        for pts,closed in paths:
            start=len(v)
            v.extend(pts)
            e.extend((i,i+1) for i in range(start,len(v)-1))
            if closed:e.append((len(v)-1,start))
        m=bpy.data.meshes.new('Guide • '+name)
        m.from_pydata(v,e,[]);m.update()
        o=bpy.data.objects.new('Guide • '+name,m)
        # Keep the control objects out of render layers, camera tests and FBX selections.
        o.hide_render=True;o.use_fake_user=True;o.display_type='WIRE'
        wires.append(o)
        return o
    def wheel(r=1.,steps=36):
        return [(r*math.cos(math.tau*i/steps),0,r*math.sin(math.tau*i/steps))for i in range(steps)]
    circle=shape('Hand wheel',[(wheel(),True),([(.88,0,0),(1.25,0,0)],False),([(1.,0,-.163),(1.25,0,0),(1.,0,.163)],False)])
    stroke=shape('Slide',[([(x,y,0) for x,y in ((-.28,.557),(0,.98),(.28,.557),(.125,.557),(.125,-.557),(.28,-.557),(0,-.98),(-.28,-.557),(-.125,-.557),(-.125,.557))],True)])
    arc=shape('Lamp',[(wheel(.847,8),True),([(x,z,y)for x,y,z in wheel(.847,8)],True),([(y,z,x)for x,y,z in wheel(.847,8)],True)])
    base=shape('Plinth',[([(x,y,0)for x,y in ((-5.86,8),(5.86,8),(7.58,6.6),(7.58,-4.7),(5.86,-5.3),(1.83,-5.3),(0,-6.74),(-1.83,-5.3),(-5.86,-5.3),(-7.58,-4.7),(-7.58,6.6))],True)])
    pin=shape('Pin',[(wheel(.21,10),True)])
    deck=shape('Tread',[([(-1.59,0,-.317),(1.59,0,-.317),(1.59,0,.317),(-1.59,0,.317)],True)])
    pad=shape('Gate',[([(x,y,0) for x,y in ((-.516,-1.498),(.516,-1.498),(.516,1.498),(-.516,1.498))],True)])
    gold=(1.,.75,.194);teal=(.184,.886,.963);red=(1.,.471,.296)
    leaf=(.33,.96,.55);lilac=(.821,.505,1.)
    for p in rig.pose.bones:
        k=p.name
        if k=='Hull':handle,tint,size=base,teal,1.
        elif k.startswith('Chain link'):handle,tint,size=pin,teal,.89
        elif k.startswith('Platform'):handle,tint,size=deck,leaf,1.
        elif k.endswith('lantern'):handle,tint,size=arc,gold,1.50
        elif k.startswith('Storage'):handle,tint,size=pad,lilac,1.15
        elif k.startswith(('Pressure','Crosshead','Exhaust','Pitman','Drawing gate')):handle,tint,size=stroke,red,.73
        else:handle,tint,size=circle,teal,{'Rotary rack':1.686,'Winding engine':1.633,
                'Condenser fan':1.804,'Foot sprocket':.901,'Head sprocket':.901,'Tail pinion':.81}.get(k,.617)
        p.custom_shape=handle;p.use_custom_shape_bone_size=False;p.custom_shape_scale_xyz=(size,)*3
        if k=='Hull':
            p.custom_shape_rotation_euler=p.bone.matrix_local.to_3x3().inverted().to_euler()
        p.bone.color.palette='CUSTOM'
        style=p.bone.color.custom
        style.normal=tint;style.select=(1.,.482,.11);style.active=(1.,.981,.873)
        if hasattr(p,'custom_shape_wire_width'):p.custom_shape_wire_width=1.15 if handle in (deck,pin) else 1.75
        p.bone.select=k=='Unit lantern'
    data.bones.active=data.bones['Unit lantern']
    for group in data.collections:
        if group.name in ('Two continuous pin chains','Escalator • level platforms'):group.is_visible=False
    rig.show_in_front=True
    return len(wires)

def studio():
    assert dest!=src.parent
    sys.path.insert(0,str(Path(__file__).resolve().parent))
    from foundry import fit_back
    fit_back(scene)
    photo='Inspection • south-east'
    scene.camera=front
    scene.render.resolution_x=scene.render.resolution_y=2048
    scene.render.resolution_percentage=100
    scene.render.filepath='//Frames/'+label+'-'
    scene.cycles.samples=64;scene.cycles.adaptive_threshold=.019
    scene.render.use_persistent_data=False;scene.render.film_transparent=True
    scene.render.use_file_extension=True
    scene.world.color=(.026,.028,.034)
    for child in scene.collection.children:
        for idx,code in [('00',4),('09',2),('06',3),('07',5),('10',1),('20',6),('21',7),('90',8),('95',8)]:
            if child.name.startswith(idx):child.color_tag='COLOR_%02d'%code
    scene.frame_set(1)
    for obj in bpy.context.selected_objects:obj.select_set(False)
    rig.select_set(True);bpy.context.view_layer.objects.active=rig
    inst=markers()
    bpy.ops.object.mode_set(mode='POSE')
    bpy.context.view_layer.update()
    for area in bpy.data.screens:
        animation=area.name.startswith('Animation')
        for ar in area.areas:
            if ar.type=='VIEW_3D':
                view=ar.spaces.active;ol=view.overlay
                wide=animation and ar.x>0
                ol.show_overlays=wide
                ol.show_extras=False;ol.show_floor=False;ol.show_axis_x=False;ol.show_axis_y=False
                ol.show_relationship_lines=False;ol.show_text=False;ol.show_cursor=False
                cam=scene.objects['Town • 7B'] if wide else front
                v=view.region_3d
                # The raised exhaust pair needs extra space below the toolbar.
                if up:
                    v.view_distance=22.38 if wide else 21.52 if animation else 25.91
                    v.view_location=(.235,1.47,7.553)
                else:
                    v.view_distance=19.70 if wide else 21.32 if animation else 22.81
                    v.view_location=(.235,1.47,7.283)
                v.view_rotation=cam.rotation_euler.to_quaternion()
                v.view_perspective='ORTHO'
                shade=view.shading;shade.type='SOLID';shade.light='STUDIO'
                shade.color_type='MATERIAL';shade.show_cavity=True;shade.cavity_type='BOTH'
                shade.cavity_ridge_factor=1.21;shade.show_specular_highlight=True
                shade.background_type='WORLD';shade.show_object_outline=False
            elif ar.type in {'DOPESHEET_EDITOR','TIMELINE'}:
                if not (animation or area.name.startswith('Layout')):continue
                view=ar.spaces.active
                if hasattr(view,'show_markers'):view.show_markers=True
                if hasattr(view,'show_region_ui'):view.show_region_ui=False
                region=next((reg for reg in ar.regions if reg.type=='WINDOW'),None)
                if region is not None:
                    with bpy.context.temp_override(screen=area,area=ar,region=region):
                        if bpy.ops.action.view_all.poll():
                            bpy.ops.action.view_all()
                            print('VIEW',area.name,view.type,'all',flush=True)
            elif ar.type=='OUTLINER':
                # A clear top-level list of parts and controls on first open.
                if ar.spaces.active.display_mode=='VIEW_LAYER':
                    ar.spaces.active.use_sort_alpha=True
    scene['Presentation']='Layout presents the geometry. Animation shows the feed and steam controls. The lamp is selected in Pose Mode.'
    scene['Native Town']='Town • 7B. Render at '+('1456 × 1352' if up else '1224 × 1200')+' before 8 to 1 pixel reduction.'
    scene['Native Map']='Wasteland • entrance. Render the base only, at 768 × 768. The map keeps its stock object ID.'
    scene['Steam']='Pressure release is baked as pixel-scale steam in the game exporter. The visible pistons and elbows here are animated geometry.'
    note=bpy.data.texts.new('READ FIRST   |   The lantern works')
    note.write('RUSMERMAID    /    '+scene['Works'].upper()+'\n\n')
    note.write('The eighteen platforms return below the deck. A cargo lamp travels on the level shoe, enters the cabinet and changes hands behind the shutter. Three bays in the overhead magazine index in sequence.\n')
    note.write('Open Animation to see the lamp selected in Pose Mode. Ctrl+Tab switches back to Object Mode. Scrub the first thirty frames for a 4.5 second print cycle. At 24 the shoe reaches the comb. Around 28 the load settles inside. The second set of keys lets one platform make a complete circuit in sixty frames. Keep the render range at 1–30 for the town loop.\n\n')
    note.write('Gold cages move the lanterns. Lilac rectangles guide the shutters. Coral arrows drive pistons and gates. Cyan rings turn the winders, pinions and magazine. The foot and head sprockets are independent controls.\n')
    note.write('To show individual treads and pins enable Escalator • level platforms or Two continuous pin chains in Armature Data / Bone Collections. For a global speed change scale the curves of the whole action around frame 1. Keep each profile aligned to prevent the shoes passing through the cargo and railings.\n\n')
    note.write('F12 renders a transparent 2048 square. The two Inspection cameras share this aspect. '+scene['Native Town']+' '+scene['Native Map']+'\n')
    note.write('The materials are procedural. Two moving lights follow the loaded and magazine lamps. '+scene['Steam']+' No add-ons, scripts or external textures are needed to open, rearrange or render the geometry.\n')
    note.write('Original private fan art. The sources and reference credits accompany this master. No retail data or reference images are included.\n')
    for area in bpy.data.screens:
        for ar in area.areas:
            if ar.type=='TEXT_EDITOR':ar.spaces.active.text=note
    bpy.context.preferences.filepaths.save_version=0
    print('CONTROLS',inst,'shape types',flush=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(dest/(label+'.blend')),compress=True)
meta=fingerprint()
if '--check' in args:
    original=json.loads(plaques.read_text())
    assert meta==original['source'],(meta,original)
    assert all(b.custom_shape is not None for b in rig.pose.bones)
    assert all(not b.custom_shape.users_collection for b in rig.pose.bones)
    assert all(not im.filepath for im in bpy.data.images)
    assert scene.camera==front
    assert tuple(scene.objects['Inspection • north-west']['anchor'])==((1140,1600)if up else(1048,1678))
    assert tuple(front['anchor'])==((941,1752)if up else(1003,1714))
    assert scene.frame_start==1 and scene.frame_end==30
    assert bpy.data.texts.get('READ FIRST   |   The lantern works')
    assert scene.render.resolution_x==scene.render.resolution_y==2048
    print('PASS',label,'artist master matches production mesh, bind, curves and materials by assignment',meta,flush=True)
else:
    origin=hashlib.sha256(src.read_bytes()).hexdigest()
    studio()
    assert meta==fingerprint()
    plaques.write_text(json.dumps({'production':origin,'artist':hashlib.sha256((dest/src.name).read_bytes()).hexdigest(),
                                  'source':meta},indent=2)+'\n')
