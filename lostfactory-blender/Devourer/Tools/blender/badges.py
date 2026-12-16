"""Prepare one editable medallion and effect source and test the result.

Use Blender 4.3.2 in background mode with factory startup. Each stage is
appended as its own scene with no linked libraries. Only exact matches of
packed bytes, colour treatment and alpha mode may share a texture. The two
Devour jaw studies are posed in the creature rigs and have no static copy.
"""
import bpy,sys,json,hashlib,argparse
from pathlib import Path
import numpy as np
from PIL import Image

spec=[('MineGuard','01   Land mine immunity',528,24)]
def checksum(b):return hashlib.sha256(b).hexdigest()
def origin(land,slug):
    return a.steam.resolve() if slug=='valve' else land
def height(slug,width):return width*3//4 if slug=='valve' else width
def view(s):
    bpy.context.window.scene=s
    screen=bpy.context.screen
    for area in screen.areas:
        if area.type!='VIEW_3D':continue
        space=area.spaces.active
        space.camera=s.camera
        space.overlay.show_floor=False
        space.overlay.show_cursor=False
        space.overlay.show_extras=False
        space.overlay.show_relationship_lines=False
        space.overlay.show_outline_selected=False
        space.shading.type='SOLID'
        space.shading.light='STUDIO'
        space.shading.color_type='MATERIAL'
        space.region_3d.view_perspective='CAMERA'
        space.region_3d.view_camera_zoom=8.0

def stats():
    meta={'images':{},'scenes':{}}
    assert not bpy.data.libraries
    for pic in bpy.data.images:
        if pic.source!='FILE':continue
        assert pic.packed_file and pic.packed_file.size>0
        meta['images'][pic.name]=checksum(pic.packed_file.data)
    for slug,stage,width,samples in spec:
        s=bpy.data.scenes[stage]
        assert s.camera and s.cycles.samples==samples and s.render.resolution_x==width and s.render.resolution_y==height(slug,width)
        assert s.render.resolution_percentage==100
        mesh=[m for m in s.objects if m.type=='MESH']
        assert len(mesh)>1
        assert all(any(slot.material for slot in m.material_slots) for m in mesh)
        assert not s.library
        meta['scenes'][slug]={'camera':s.camera.name,'objects':len(mesh),
           'vertices':sum(len(m.data.vertices) for m in mesh),
           'materials':sorted({slot.material.name for m in mesh for slot in m.material_slots if slot.material}),
           'layers':sorted(c.name for c in s.collection.children)}
    return meta

def build(land,output):
    path=output/'Workshop-Badges.blend'
    assert not path.exists(),path
    bpy.ops.wm.read_factory_settings(use_empty=True)
    empty=bpy.context.scene
    stages=[]
    for slug,stage,width,samples in spec:
        root=origin(land,slug)
        with bpy.data.libraries.load(str(root/(slug+'.blend')),link=False) as (src,dst):
            assert len(src.scenes)==1
            dst.scenes=src.scenes
        s=dst.scenes[0];s.name=stage
        s['Brief']='Private Factory fan work for RusMermaid. Select a scene to edit a different emblem. Native 51 px finishing is done in enamel.py.'
        if slug=='valve':s['Brief']='Private Factory fan work for RusMermaid. Edit the wheel independently in Pose Mode. The 48 by 36 effect is finished in valve.py.'
        s['Source']=slug+'.png'
        s['Stamped']=checksum((root/(slug+'.png')).read_bytes())
        s.cycles.seed=5453;s.cycles.samples=samples;s.cycles.use_denoising=False
        s.cycles.adaptive_threshold=.04
        s.render.resolution_x=width;s.render.resolution_y=height(slug,width);s.render.resolution_percentage=100
        s.render.filepath='//Proofs/'+slug+'/'
        s.render.threads_mode='AUTO'
        bpy.context.window.scene=s
        for o in s.objects:
            if o.type=='CAMERA' and o!=s.camera:o.hide_viewport=True
            if o.type=='ARMATURE':
                o.show_in_front=False
                o.hide_viewport=(slug!='valve')
                o.data.display_type='STICK'
            o.select_set(False)
        view(s);stages.append(s)
    bpy.data.scenes.remove(empty)
    # Remove no visual data. Retain all packed boxes that are still bound.
    images={}
    for pic in list(bpy.data.images):
        if pic.source!='FILE':continue
        assert pic.packed_file
        key=(checksum(pic.packed_file.data),pic.colorspace_settings.name,pic.alpha_mode)
        if key in images:
            pic.user_remap(images[key])
        else:images[key]=pic
    bpy.data.orphans_purge(do_recursive=True)
    # Appending also creates a library record for the originating file in
    # memory. Drop the empty origin only after checking every ID is local.
    for library in list(bpy.data.libraries):
        members=list(library.users_id)
        print('Origin',library.name,library.users,len(members),[x.name for x in members[:7]],flush=True)
        assert not members,library.name
        bpy.data.libraries.remove(library)
    view(stages[0])
    bpy.context.preferences.filepaths.save_version=0
    data=stats()
    bpy.ops.wm.save_as_mainfile(filepath=str(path),compress=True)
    data['sha256']=checksum(path.read_bytes())
    (output/'Workshop-Badges.json').write_text(json.dumps(data,indent=2)+'\n')
    print('STAGES',len(data['scenes']),len(data['images']),'textures',data['sha256'],flush=True)

def check(land,output,render):
    original=Path(bpy.data.filepath)
    expected=json.loads((output/'Workshop-Badges.json').read_text())
    assert checksum(original.read_bytes())==expected.pop('sha256')
    assert stats()==expected
    print('PASS',len(spec),'self-contained scenes, cameras, meshes, materials and packed textures',flush=True)
    if not render:return
    result={}
    for slug,stage,width,samples in spec:
        root=origin(land,slug)
        ref=root/(slug+'.png')
        s=bpy.data.scenes[stage]
        assert checksum(ref.read_bytes())==s['Stamped']
        target=output/(slug+'.png')
        if not target.exists():
            bpy.context.window.scene=s
            s.render.threads_mode='FIXED';s.render.threads=1
            s.render.filepath=str(target)
            bpy.ops.render.render(write_still=True,scene=stage)
        a=np.asarray(Image.open(ref).convert('RGBA'),'f')
        b=np.asarray(Image.open(target).convert('RGBA'),'f')
        delta=abs(a-b)
        measured={'master':checksum(ref.read_bytes()),'render':checksum(target.read_bytes()),'max':float(delta.max()),
                  'rms':float(np.mean(delta**2)**.5),'identical':bool((a==b).all())}
        print('RENDER',stage,measured,flush=True)
        assert measured['rms']<.86
        result[slug]=measured
    (output/'Workshop-Badges-reopen.json').write_text(json.dumps(result,indent=2)+'\n')

p=argparse.ArgumentParser()
for key in ('land','output'):p.add_argument(key,type=Path)
p.add_argument('--steam',type=Path)
p.add_argument('--check',action='store_true');p.add_argument('--render',action='store_true')
a=p.parse_args(sys.argv[sys.argv.index('--')+1:])
a.output.mkdir(exist_ok=True,parents=True)
if a.steam:spec.append(('valve','02   Steam valve',576,19))
if not a.check:build(a.land.resolve(),a.output.resolve())
else:check(a.land.resolve(),a.output.resolve(),a.render)
