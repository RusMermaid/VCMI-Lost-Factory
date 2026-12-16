"""Pack revised surface maps into a new machine master and reopen it.
Run with Blender 4.3 in background mode on a copy of either machine.
Both positional arguments are directories. Only named surface maps change.
"""
from pathlib import Path
from hashlib import sha256
from io import BytesIO
import argparse, bpy, json, sys
import numpy as np
from PIL import Image

TILES=('Copper-patina.png','Planished-metal.png','Pressed-seams.png','Raised-sheet.png','Sand-casting.png')
def digest(b):return sha256(b).hexdigest()

def tiles():
    packed={i.name:i for i in bpy.data.images if i.packed_file}
    if not all(k in packed for k in TILES):
        raise ValueError('Missing a packed machine surface. Open a Devourer or Copperjaw master.')
    for k in TILES:
        img=packed[k]
        if tuple(img.size)!=(2048,2048) or img.colorspace_settings.name!='Non-Color':
            raise ValueError('Expected a 2048 × 2048 data texture for '+k)
    return {k:packed[k] for k in TILES}

def packed_hashes():
    return {k:digest(x.packed_file.data) for k,x in tiles().items()}

def fingerprint():
    """Hash editable data in stable object order, independent of file compression."""
    h=sha256()
    def mark(*row):
        h.update(json.dumps(row,separators=(',',':'),ensure_ascii=False).encode('utf8')+b'\0')
    def buffer(coll,name,width,t='<f4'):
        if len(coll):
            raw=np.empty(len(coll)*width,dtype=t)
            coll.foreach_get(name,raw)
            h.update(raw.tobytes())
    scene=bpy.context.scene
    mark(scene.get('Unit'),scene.frame_start,scene.frame_end,scene.render.fps)
    for obj in sorted(scene.objects,key=lambda x:x.name):
        mark(obj.name,obj.type,obj.parent_bone,obj.parent.name if obj.parent else None)
        if obj.type=='MESH':
            d=obj.data
            mark(len(d.vertices),len(d.loops),len(d.polygons),[m.name if m else '' for m in d.materials])
            buffer(d.vertices,'co',3)
            buffer(d.loops,'vertex_index',1,'<i4')
            for uv in d.uv_layers:
                mark(uv.name)
                buffer(uv.data,'uv',2)
            if d.shape_keys:
                for key in d.shape_keys.key_blocks:
                    mark(key.name)
                    buffer(key.data,'co',3)
        if obj.type=='ARMATURE':
            for bone in sorted(obj.data.bones,key=lambda x:x.name):
                mark(bone.name,bone.parent.name if bone.parent else None,
                     [round(a,6)for a in (*bone.head_local,*bone.tail_local)])
                pose=obj.pose.bones[bone.name]
                mark([(c.name,c.type) for c in pose.constraints],pose.custom_shape.name if pose.custom_shape else None)
    total=0
    for a in sorted(bpy.data.actions,key=lambda x:x.name):
        if not a.users:continue
        for fc in sorted(a.fcurves,key=lambda f:(f.data_path,f.array_index)):
            ks=fc.keyframe_points
            total+=len(ks)
            mark(a.name,fc.data_path,fc.array_index,len(ks))
            for prop in ('co','handle_left','handle_right'):
                buffer(ks,prop,2)
            buffer(ks,'interpolation',1,'<i4')
    connections=[]
    trees=[m.node_tree for m in bpy.data.materials if m.use_nodes and m.users]
    trees.extend(g for g in bpy.data.node_groups if g.users)
    for t in trees:
        for node in t.nodes:
            if node.type=='TEX_IMAGE' and node.image and node.image.name in TILES:
                connections.append([t.name,node.name,node.image.name,node.image.colorspace_settings.name])
    connections.sort()
    if set(a[2] for a in connections)!=set(TILES):
        raise ValueError('Unconnected surface texture')
    mark(connections)
    return {'edit_hash':h.hexdigest(),'keys':total,'links':connections}

def apply(folder,out):
    if not bpy.app.background:
        raise ValueError('Use Blender background mode so the working scene is never replaced.')
    original=Path(bpy.data.filepath).resolve()
    source=digest(original.read_bytes())
    name=bpy.context.scene.get('Unit')
    if name not in ('Devourer','Copperjaw'):raise ValueError('Choose a machine master')
    out=out.resolve()
    dest=out/(name+'.blend')
    record=out/(name+'-textures.json')
    if any(x.exists() or x.is_symlink() for x in (dest,record)):
        raise FileExistsError('Choose a new destination for '+name)
    if not folder.is_dir():raise NotADirectoryError(folder)
    edits={k:(folder/k).read_bytes() for k in TILES if (folder/k).is_file()}
    if not edits:raise FileNotFoundError('No machine data maps in '+str(folder))
    for k,raw in edits.items():
        with Image.open(BytesIO(raw)) as img:
            if (img.format,img.mode,img.size,img.n_frames)!=('PNG','RGB',(2048,2048),1):
                raise ValueError('Expected a 2048 × 2048 RGB PNG for '+k)
            img.verify()
    previous=packed_hashes()
    expected={**previous,**{k:digest(raw) for k,raw in edits.items()}}
    before=fingerprint()
    for k,raw in edits.items():
        if previous[k]==expected[k]:continue
        old=bpy.data.images[k]
        new=bpy.data.images.load(str((folder/k).resolve()),check_existing=False)
        new.colorspace_settings.name=old.colorspace_settings.name
        new.alpha_mode=old.alpha_mode
        new.pack()
        if digest(new.packed_file.data)!=expected[k]:
            raise ValueError('Packed file differs from supplied texture '+k)
        new.filepath='//textures/'+k
        old.name='Previous '+k
        new.name=k
        old.user_remap(new)
        old.use_fake_user=False
        if old.users:raise ValueError('Could not reassign all users of '+k)
    for name_key,img in tiles().items():
        img.filepath='//textures/'+name_key
        img.packed_files[0].filepath=img.filepath
    if packed_hashes()!=expected or fingerprint()!=before:
        raise ValueError('Image assignment changed the rig or shader bindings')
    out.mkdir(parents=True,exist_ok=True)
    result=bpy.ops.wm.save_as_mainfile(filepath=str(dest),compress=True,copy=True,relative_remap=False)
    if result!={'FINISHED'}:raise RuntimeError('Cannot save a working copy')
    bpy.ops.wm.open_mainfile(filepath=str(dest),load_ui=False,use_scripts=False)
    if any(not i.packed_file for i in bpy.data.images if i.source=='FILE' and i.filepath):
        raise ValueError('Saved copy still depends on external textures')
    for name_key,img in tiles().items():
        if img.filepath!='//textures/'+name_key or img.packed_files[0].filepath!=img.filepath:
            raise ValueError('Working copy needs a local texture path for '+name_key)
    if packed_hashes()!=expected or fingerprint()!=before or digest(original.read_bytes())!=source:
        raise ValueError('The saved data did not round-trip')
    diff=[k for k in TILES if previous[k]!=expected[k]]
    report=dict(master=name,before=source,after=digest(dest.read_bytes()),changed=diff,
                original=previous,packed=expected,verified=before)
    with record.open('x',encoding='utf8')as sink:
        json.dump(report,sink,indent=2,ensure_ascii=False)
        sink.write('\n')
    print('PASS',name,'changed',diff,'preserved',before['keys'],'keys and',len(before['links']),'image bindings',flush=True)

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('surfaces',type=Path)
    p.add_argument('output',type=Path)
    opt=p.parse_args(sys.argv[sys.argv.index('--')+1:])
    apply(opt.surfaces,opt.output)
