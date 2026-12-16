"""Render the rig with an analytic ground projection using Blender 4.3, NumPy and Pillow."""
from pathlib import Path
import math, sys, os, argparse,json,time,hashlib
import bpy
import numpy as np
from PIL import Image, ImageDraw
scene=bpy.context.scene
unit=scene['Unit']
root=Path(bpy.data.filepath)
arm=next(ob for ob in scene.objects if ob.type=='ARMATURE')
point=next(ob for ob in scene.objects if ob.name.startswith('Working lantern'))
bulb=next(ob for ob in scene.objects if ob.name.startswith('Amber mica'))
def getparts():
    out=[]
    for o in scene.objects:
        if o.parent_bone.startswith('Relief.'):continue
        if o.type!='MESH' or (o.hide_render and not o.name.startswith(('Adhesive ','Mucilage'))):continue
        v=np.empty(len(o.data.vertices)*3,'f')
        o.data.vertices.foreach_get('co',v)
        o.data.calc_loop_triangles()
        ids=np.empty(len(o.data.loop_triangles)*3,'i')
        o.data.loop_triangles.foreach_get('vertices',ids)
        out.append((o,v.reshape(-1,3),ids.reshape(-1,3)))
    return out
parts=getparts()
def lens(cam,sz):
    inv=np.asarray(cam.matrix_world.inverted(),float)
    plane=inv[:2,:]*np.array([[sz/cam.data.ortho_scale],[-sz/cam.data.ortho_scale]])
    plane[:,3]+=sz/2
    return plane
def transform(v,m):return v@m[:,:3].T+m[:,3]
def bounds(p):return np.round(np.r_[p.min(axis=0),p.max(axis=0)],4).tolist() if len(p) else None
def geometry():
    solid=[];steam=[];tips=[];lamp=[];faces=[]
    offset=0
    lowest={};centres={}
    for o,vertices,ids in parts:
        if o.hide_render:continue
        if o.data.shape_keys:
            ge=o.evaluated_get(bpy.context.evaluated_depsgraph_get()).data
            coords=np.empty(3*len(ge.vertices),'f')
            ge.vertices.foreach_get('co',coords)
            vertices=coords.reshape(-1,3)
        p=transform(vertices,np.asarray(o.matrix_world)[:3])
        if o.parent_bone.startswith('Steam.'):
            if o.color[3]>.0001:steam.append(p)
            continue
        if o==bulb:lamp.append(p)
        if o.name.startswith('Cowl bead'):tips.append(p.mean(0).round(5).tolist())
        if o.parent_bone.startswith('Foot.'):
            key=o.parent_bone;lowest[key]=min(lowest.get(key,1e9),float(p[:,2].min()))
            centres[key]=list(arm.pose.bones[key].head)
        solid.append(p);faces.append(ids+offset);offset+=len(p)
    return (np.concatenate(solid),np.concatenate(faces),np.concatenate(steam) if steam else np.empty((0,3)),
            np.concatenate(lamp),{'foot_heights':lowest,'ankles':centres,'vents':tips})
def shadow(impath,sz,plane,v,f):
    # Rightward and away from the viewer, as in the classic two-cell combat art.
    u=plane[0,:2];u=u/np.linalg.norm(u)
    direction=.157*u+.715*np.array([-u[1],u[0]])
    v=v.copy();v[:,:2]+=v[:,2:3]*direction;v[:,2]=0.
    points=transform(v,plane)
    guard=bounds(points)
    poly=np.int32(np.rint(points))[f]
    a,b,c=poly[:,0],poly[:,1],poly[:,2]
    ab=b-a;ac=c-a
    # Closed meshes cast the same silhouette with back faces culled.
    draw=poly[(ab[:,0]*ac[:,1]-ab[:,1]*ac[:,0]<0)].reshape(-1,6)
    im=Image.new('L',(sz,sz));d=ImageDraw.Draw(im)
    for tri in draw.tolist():d.polygon(tri,255)
    im.save(impath,compress_level=2)
    return {'shadow_bounds':guard,'shadow_rendered':im.getbbox(),'shadow_hash':hashlib.sha256(im.tobytes()).hexdigest()}
def shot(a,frame,folder,sz):
    stem='%03d'%frame;path=folder/(stem+'.png')
    meta=folder/(stem+'.json')
    if not a.force and path.exists() and meta.exists():return
    st=time.time()
    scene.frame_set(frame);bpy.context.view_layer.update()
    cam=scene.camera;plane=lens(cam,sz)
    v,ids,mist,light,record=geometry()
    solid=transform(v,plane);steam=transform(mist,plane);lamp=transform(light,plane)
    record.update(dict(unit=unit,frame=frame,camera=a.camera,size=sz,samples=a.samples,
        subject=bounds(solid),steam=bounds(steam),lamp=lamp.mean(0).round(4).tolist(),
        light_bounds=bounds(lamp),watts=point.data.energy,height=v[:,2].min().item(),
        ground=transform(np.zeros((1,3)),plane)[0].tolist()))
    if not a.no_shadow:record.update(shadow(folder/(stem+'.shadow.png'),sz,plane,v,ids))
    if not a.no_render:
        scene.render.filepath=str(path)
        bpy.ops.render.render(write_still=True)
        if scene.camera.name=='Battle':
            mask=folder/('gold-%03d.png'%frame)
            assert mask.exists(),mask
            with Image.open(mask) as part:
                assert part.size==(sz,sz) and part.mode=='L' and part.getbbox()
            for color in ('gold','copper','annealed'):
                entry=folder/(color+'-%03d.png'%frame)
                with Image.open(entry) as sample:
                    assert sample.size==(sz,sz) and sample.getbbox() and sample.mode=='L'
                record[color+'_sha256']=hashlib.sha256(entry.read_bytes()).hexdigest()
        with Image.open(path) as im:
            bbox=im.getchannel('A').getbbox()
            assert im.size==(sz,sz) and im.mode=='RGBA'
            record.update(rendered=bbox,rgba_sha256=hashlib.sha256(path.read_bytes()).hexdigest())
            if a.camera=='Battle':
                assert min(*bbox[:2],sz-bbox[2],sz-bbox[3])>8, (stem,bbox)
    meta.write_text(json.dumps(record,indent=1)+'\n')
    print('FRAME',unit,stem,a.camera,'bounds',record.get('rendered'), 'took',round(time.time()-st,3),'sec',flush=True)
def main(a):
    dest=Path(a.folder).resolve()/unit;dest.mkdir(exist_ok=True,parents=True)
    scene.camera=bpy.data.objects[a.camera]
    if a.camera=='Battle':
        for c in bpy.data.collections:
            if c.name.startswith('91   '):c.hide_render=True
    if a.camera=='Battle' and not a.no_render:
        sys.path.insert(0,str(Path(__file__).resolve().parent))
        import gilding
        gilding.mask_output(scene,dest)
        # Two bounces beyond the first glossy reflection. The volume and local
        # point source are kept. Only sub-pixel turntable and sprite shots use
        # this lower ray budget.
        scene.cycles.max_bounces=3
        scene.cycles.glossy_bounces=2;scene.cycles.diffuse_bounces=1
        scene.cycles.caustics_reflective=False;scene.cycles.caustics_refractive=False
        scene.cycles.volume_step_rate=3.1
        for t in bpy.data.node_groups:
            for node in t.nodes:
                if node.bl_idname=='ShaderNodeAmbientOcclusion':node.samples=2
    scene.render.use_persistent_data=True
    scene.render.resolution_x=scene.render.resolution_y=a.size
    if a.ortho:scene.camera.data.ortho_scale=a.ortho
    scene.cycles.samples=a.samples
    scene.cycles.use_adaptive_sampling=True
    scene.cycles.adaptive_threshold=a.threshold
    scene.cycles.adaptive_min_samples=min(a.samples,12)
    scene.cycles.seed=122615;scene.cycles.use_animated_seed=False
    scene.cycles.use_denoising=False
    scene.render.image_settings.compression=48
    if a.frames=='all':frames=range(1,scene.frame_end+1)
    elif a.frames=='def':
        frames=[f for g in json.loads(root.with_suffix('.json').read_text())['groups'] for f in g['frames'] if g['group'] is not None]
    else:
        frames=[]
        for arg in a.frames.split(','):
            if '-' in arg:
                x,y=map(int,arg.split('-'));frames.extend(range(x,y+1))
            else:frames.append(int(arg))
    for frame in frames:shot(a,frame,dest,a.size)
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('folder');p.add_argument('--camera',default='Battle');p.add_argument('--frames',default='all')
    p.add_argument('--samples',type=int,default=12);p.add_argument('--size',type=int,default=1664)
    p.add_argument('--threshold',type=float,default=.022);p.add_argument('--ortho',type=float)
    for s in ['no-shadow','no-render','force']:p.add_argument('--'+s,action='store_true')
    main(p.parse_args(sys.argv[sys.argv.index('--')+1:]))
