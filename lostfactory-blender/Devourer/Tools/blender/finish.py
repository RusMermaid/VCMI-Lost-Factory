"""Prepare the self-contained Blender files, then reopen them with --check.
Each release is a new file. Rig geometry and every keyed value must survive.
"""
import bpy,math,sys,hashlib,json,numpy as np
from pathlib import Path
args=sys.argv[sys.argv.index('--')+1:]
src=Path(bpy.data.filepath)
scene=bpy.context.scene
name=scene['Unit']
dest=Path(args[0]).resolve()
dest.mkdir(exist_ok=True,parents=True)
rig=next(o for o in scene.objects if o.type=='ARMATURE')
assert not bpy.data.libraries
def scan():
    assert scene.frame_end==280 and scene.render.fps==15 and len(rig.data.bones)==(74 if name=='Devourer' else 80)
    assert len(scene.timeline_markers)==18
    shapes=[x for x in rig.pose.bones if x.custom_shape]
    ik=[c for b in rig.pose.bones for c in b.constraints if c.type=='IK']
    assert len(ik)==4 and all(c.chain_count==2 and not c.use_stretch for c in ik)
    for k in ('Pendulum','Derrick','Maxilla','Mandible'):
        assert rig.pose.bones[k].custom_shape
        assert rig.animation_data.action.fcurves.find('pose.bones["'+k+'"].rotation_euler',index=1)
    external=[x.filepath for x in bpy.data.images if x.source=='FILE' and not x.packed_file and x.filepath]
    assert not external and not any(x.filepath for x in bpy.data.texts)
    emit=next(o for o in scene.objects if o.name.startswith('Working lantern'))
    assert emit.type=='LIGHT' and emit.data.type=='POINT' and emit.parent_bone=='Pendulum'
    plumes=[o for o in scene.objects if o.type=='MESH' and o.parent_bone.startswith('Steam.')]
    jets=[o for o in scene.objects if o.type=='MESH' and o.parent_bone.startswith('Relief.')]
    assert len(plumes)==10 and len(jets)==28
    assert bpy.data.objects['Relief'].data.ortho_scale>bpy.data.objects['Battle'].data.ortho_scale
    assert sum(o.name.startswith('Cowl bead') for o in scene.objects)==2
    if name=='Copperjaw':
        assert len(rig.animation_data.drivers)==4
        assert all(c.driver.is_valid and c.driver.is_simple_expression for c in rig.animation_data.drivers)
        assert sum(o.name.startswith('Pilot flame ')for o in scene.objects)==11
        assert sum(o.name.startswith('Steam under amber')for o in scene.objects)==2
    assert not any(txt.use_module for txt in bpy.data.texts)
    finishes=[m.name for m in bpy.data.materials if m.users]
    assert any('Digestive slime' in m for m in finishes)==(name=='Devourer')
    textures={x.name:hashlib.sha256(x.packed_file.data).hexdigest() for x in bpy.data.images if x.packed_file}
    assert set(textures)=={'Raised-sheet.png','Sand-casting.png','Planished-metal.png','Copper-patina.png','Pressed-seams.png'}
    active=[o for o in scene.objects if o.type=='MESH' and (not o.hide_render or o.name.startswith(('Adhesive ','Mucilage')) or o in jets)]
    tips=[o for o in active if o.name.startswith(('Gilded tip ','Gold tooth ','Forged tooth '))]
    assert len(tips)==20
    assert sum(o.name.startswith('Gilded tip ') for o in tips)==(10 if name=='Devourer' else 0)
    if name=='Copperjaw':
        assert all('gold tooth' in o.active_material.name for o in tips)
        assert not any(o.get('finish') in ('slime','bubble') for o in active)
        assert all(o['finish']=='polish' for o in active if o.name.startswith('U • bumper'))
    fluid=[o for o in active if o.name.startswith(('Adhesive ','Viscous blister '))]
    assert len(fluid)==(19 if name=='Devourer' else 0)
    assert len([o for o in active if o.name.startswith('Slime • elastic')])==(1 if name=='Devourer' else 0)
    sheets=[o for o in active if o.name.endswith(' • raised quarter')]
    assert len(sheets)==4 and all(o.data.uv_layers.get('Quarter')for o in sheets)
    assert sum(o['finish']=='panelcopper' for o in sheets)==2
    assert sum(o['finish']=='panelsheet' for o in sheets)==2
    strands=[o for o in active if o.name.startswith('Mucilage')]
    assert len(strands)==(2 if name=='Devourer' else 0)
    fingerprint=hashlib.sha256()
    for o in sorted(active,key=lambda m:m.name):
        for key in ('vertices','edges','loops'):
            data=getattr(o.data,key)
            size,attr,kind={'vertices':(3,'co','<f4'),'edges':(2,'vertices','<i4'),'loops':(1,'vertex_index','<i4')}[key]
            col=np.empty(len(data)*size,kind)
            data.foreach_get(attr,col);fingerprint.update(col.tobytes())
        for uv in o.data.uv_layers:
            values=np.empty(2*len(uv.data),'<f4')
            uv.data.foreach_get('uv',values)
            fingerprint.update(values.tobytes())
        if o.data.shape_keys:
            for key in o.data.shape_keys.key_blocks:
                values=np.empty(3*len(key.data),'<f4')
                key.data.foreach_get('co',values)
                fingerprint.update(values.tobytes())
        fingerprint.update((o.name+' / '+o.parent_bone+' / '+o.active_material.name).encode())
    # Validate evaluation, not only stored curve definitions. Quantise matrices
    # to a tenth of a millimetre to avoid a different CPU's rounding noise.
    poses=[];energy=[];pressure=[];adhesion=[]
    for frame in range(1,281):
        scene.frame_set(frame);bpy.context.view_layer.update()
        a=np.asarray([np.array(pb.matrix) for pb in rig.pose.bones])
        open_jets=sum(not o.hide_render for o in jets)
        assert (open_jets>0)==(25<=frame<=44),(frame,open_jets)
        pressure.append(open_jets)
        adhesion.append(sum(not o.hide_render for o in strands))
        for strand in strands:
            if not strand.hide_render:
                keys=strand.data.shape_keys.key_blocks
                values=[x.value for x in list(keys)[1:]]
                assert abs(sum(values)-1.)<.00001 and max(values)>.99999,(strand.name,frame,values)
                assert 114<=frame<=128 or 165<=frame<=184 or 241<=frame<=280
        b=np.array([o.color[3] for o in plumes+jets]+[v for o in jets for v in [*o.scale,*o.location,float(o.hide_render)]]+[emit.data.energy]+[v for o in fluid for v in [*o.scale,*o.location,float(o.hide_render)]])
        if not (165<=frame<=184 or 241<=frame<=280):
            assert all(o.hide_render for o in fluid if o.name.startswith('Adhesive '))
        assert np.isfinite(a).all() and np.isfinite(b).all()
        energy.append(round(emit.data.energy,4))
        buf=np.rint(np.r_[a.ravel(),b]*10000.).astype('<i4').tobytes()
        poses.append(hashlib.sha256(buf).hexdigest())
    scene.frame_set(1)
    return dict(unit=name,version=bpy.app.version_string,mesh_count=len(active),
                mesh_sha256=fingerprint.hexdigest(),tracks=len(rig.animation_data.action.fcurves),
                controls=[o.name for o in shapes],bones=len(rig.pose.bones),ik=len(ik),materials=finishes,
                editable_bevels=sum(m.type=='BEVEL' for o in active for m in o.modifiers),
                groups=[{'name':m.name,'frame':m.frame} for m in scene.timeline_markers],
                packed_textures=textures,teeth=len(tips),external_images=external,point_light=emit.name,energy_W=energy,steam_parcels=len(plumes),
                pose_hashes=poses,pressure_parcels=len(jets),active_valves=pressure,mouth_strands=adhesion,
                expression_drivers=len(rig.animation_data.drivers),receiver_shells=len(sheets))
def setup():
    assert src.parent!=dest
    for n in ('Side','Rear','Front','Intake','Regulator','Reverse'):bpy.data.objects[n].data.ortho_scale=8.39
    camera=bpy.data.objects['Reveal'];scene.camera=camera
    camera.data.ortho_scale=8.30
    scene.render.resolution_x=scene.render.resolution_y=2560
    scene.render.resolution_percentage=100
    scene.cycles.samples=112;scene.cycles.adaptive_threshold=.014
    scene.cycles.use_adaptive_sampling=True;scene.cycles.adaptive_min_samples=12
    scene.cycles.seed=122615;scene.cycles.use_animated_seed=False
    scene.cycles.use_denoising=False
    scene.render.filepath='//Frames/'+name+'-'
    scene.render.image_settings.color_mode='RGBA'
    scene.render.image_settings.compression=48
    scene.render.use_persistent_data=False
    scene.render.use_file_extension=True
    scene.frame_preview_start=1;scene.frame_preview_end=24;scene.use_preview_range=False
    scene.frame_set(1)
    # Pick light controls against the metal and dark World, including at 1x UI scale.
    for pb in rig.pose.bones:
        if not pb.custom_shape:
            continue
        colour=pb.bone.color
        colour.palette='CUSTOM'
        colour.custom.normal=(
            (.39,.92,.61) if pb.name.startswith(('Foot.','Knee.')) else
            (1.,.72,.21) if pb.name in ('Maxilla','Mandible') else
            (.90,.52,1.) if pb.name in ('Pendulum','Derrick') else
            (.29,.83,1.))
        colour.custom.select=(1.,.42,.26)
        colour.custom.active=(1.,.96,.90)
        if hasattr(pb,'custom_shape_wire_width'):pb.custom_shape_wire_width=1.6
    for obj in scene.objects:
        if obj.type=='MESH' and obj.parent_bone.startswith('Steam.'):
            obj.display_type='BOUNDS'
    for screen in bpy.data.screens:
        for ar in screen.areas:
            if ar.type=='VIEW_3D':
                v=ar.spaces.active;ol=v.overlay
                side=screen.name.startswith('Animation') and ar.x>0
                ol.show_overlays=side
                ol.show_extras=False;ol.show_floor=False;ol.show_axis_x=False;ol.show_axis_y=False
                ol.show_relationship_lines=False;ol.show_text=False;ol.show_cursor=False
                v.region_3d.view_distance=9.42;v.region_3d.view_location=(-.27,0,2.69)
                v.region_3d.view_rotation=(bpy.data.objects['Side'] if side else camera).rotation_euler.to_quaternion()
                if side:
                    v.region_3d.view_distance=9.97;v.region_3d.view_location=(.08,0,2.67)
                if screen.name.startswith('Animation') and not side:
                    # Leave room for the farthest extension of the lantern
                    # inside the narrow left preview on a 1280 x 940 display.
                    v.region_3d.view_distance=11.64
                    v.region_3d.view_location=(.130,.146,2.72)
                if screen.name.startswith('Animation'):
                    print('Animation',ar.x,ar.width,side,flush=True)
                v.region_3d.view_perspective='ORTHO'
                v.shading.type='SOLID';v.shading.color_type='MATERIAL'
                v.shading.light='STUDIO';v.shading.show_cavity=True
                v.shading.cavity_type='BOTH';v.shading.cavity_ridge_factor=1.08
                v.shading.show_specular_highlight=True
                v.shading.background_type='WORLD'
                v.shading.show_object_outline=False
            elif ar.type=='TIMELINE':
                ar.spaces.active.show_markers=True
    scene.world.color=(.034,.038,.045)
    note=bpy.data.texts.get('READ ME   |   Animator')
    assert note is not None
    note.write('\nOUTPUT\nF12 renders the active Reveal camera to a transparent 2560 square. The separate studio prints add the ground shadow, grey backlight and a small lantern halo.\n')
    note.write('Select RIG and enter Pose Mode. The Animation workspace shows a clean view and a side view with controls. In Layout, enable the Viewport Overlays button to see the rig.\n')
    note.write('Cyan moves the hull and neck, green places the feet and leg pole targets, amber closes the jaws, and lilac guides the boom and lantern. Selected controls change to coral or ivory.\n')
    note.write('Set the preview range to frames 1–24 to loop the idle. A complete walking cycle occupies 55–74. The walk on the spot assumes a moving ground plane.\n')
    note.write('Pressure venting is at 25–45. Use the Relief camera to view the complete column at its highest point. The close framing of the Battle camera is deliberate.\n')
    note.write('The paired flues use animated volumes. Their cages appear as boxes in a solid viewport. F12 shows the actual steam. No external add-ons are needed.\n')
    note.write('The fan-made design interprets two owner-supplied early Factory references. The machine in those references has no verified official name or individual artist credit here.\n')
    note.write('Private project for RusMermaid. Original mesh, rig, shader fields and motion. No retail game files or reference pixels are embedded.\n')
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.file.pack_all()
    bpy.ops.wm.save_as_mainfile(filepath=str(dest/(name+'.blend')),compress=True)
def main():
    record=scan()
    manifest=dest/(name+'-integrity.json')
    if '--check' in args:
        assert scene.render.resolution_x==scene.render.resolution_y==2560
        assert scene.camera.name=='Reveal' and abs(scene.camera.data.ortho_scale-8.30)<.00001
        panes=[ar for scr in bpy.data.screens if scr.name.startswith('Animation') for ar in scr.areas if ar.type=='VIEW_3D']
        assert len(panes)>=2
        close=min(panes,key=lambda ar:ar.x).spaces.active.region_3d
        assert abs(close.view_distance-11.64)<1.e-4 and abs(close.view_location.x-.13)<1.e-4
        previous=json.loads(manifest.read_text())
        for key,v in record.items():
            if v!=previous[key]:
                print('MISMATCH',key,flush=True);raise AssertionError(key)
        assert previous['delivered_sha256']==hashlib.sha256(src.read_bytes()).hexdigest()
        print('PASS',name,record['bones'],'bones,',len(record['pose_hashes']),'poses,',record['editable_bevels'],'live bevels. No linked or unpacked files.',flush=True)
    else:
        record['source_sha256']=hashlib.sha256(src.read_bytes()).hexdigest()
        setup()
        record['delivered_sha256']=hashlib.sha256((dest/(name+'.blend')).read_bytes()).hexdigest()
        manifest.write_text(json.dumps(record,ensure_ascii=False,indent=2)+'\n')
if __name__=='__main__':main()
