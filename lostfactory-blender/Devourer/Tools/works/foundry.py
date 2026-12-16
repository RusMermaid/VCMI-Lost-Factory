"""A new Factory 7B works, modelled for the two Gantry placements.
Run with Blender 4.3
    -P foundry.py -- brass|iron directory [--preview]
The escalator, vents, gears, cylinder, yoke and casing are all geometry.
The original 7B area mask remains in the user's installation.
"""
from pathlib import Path
import math,sys,random,hashlib,os,json,argparse
import bpy
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'blender'))
from shop import *
from metal import port,node,ramp,op,noise,mk
def alloy(key,rgb,metal,rough,texture,density,glow):
    # Values are sRGB colour chips. Dust and grain live in model coordinates.
    color=[(i/255.)**2.2 for i in bytes.fromhex(rgb)]
    m,t,o=mk(key,color,metal,rough)
    p=node(t,'BsdfPrincipled',480,120,'Facing and return')
    port(t,metal,p.inputs['Metallic'])
    port(t,p.outputs[0],o.inputs[0])
    if glow:
        port(t,(*color,1),p.inputs['Base Color'])
        port(t,(*color,1),p.inputs['Emission Color'])
        port(t,glow,p.inputs['Emission Strength'])
        port(t,.26,p.inputs['Roughness']);return m
    pos=node(t,'TexCoord',-1030,160,'Block or casting').outputs['Object']
    patch=noise(t,pos,density,3,-844,457,'Desert wear')
    tooth=noise(t,pos,density*14,2,-820,-12,'Chisel grain')
    body=op(t,'MULTIPLY',patch,.785,-559,344)
    fine=op(t,'MULTIPLY',tooth,.215,-564,106)
    field=op(t,'ADD',body,fine,-341,348)
    tint=ramp(t,[(.238,[i*(1-texture) for i in color]),(.537,color),(.792,[min(1.,i*(1+texture*.86))for i in color])],field,-120,441,'Water stains and scale')
    port(t,tint,p.inputs['Base Color'])
    surface=op(t,'MULTIPLY',tooth,.23,-555,-70)
    port(t,op(t,'ADD',surface,rough-.1,53,-89),p.inputs['Roughness'])
    q=node(t,'Bump',72,-371,'Minute casting pits')
    port(t,tooth,q.inputs['Height'])
    port(t,.016 if metal>.4 else .039,q.inputs['Distance'])
    port(t,.262 if metal>.4 else .454,q.inputs['Strength'])
    port(t,q.outputs['Normal'],p.inputs['Normal'])
    return m
def library():
    parts=[
    ('seam','Oil black','2b2019',.51,.52,.5,2.41,0),
    ('soot','Inside the press','180f0b',.06,.91,.3,2.83,0),
    ('burnt','Oxidised eaves','803f24',.537,.527,.444,1.947,0),
    ('hot brass','Dark glass','9e5127',.327,.466,.32,1.322,0),
    ('weathered','Satin copper','a45428',.586,.475,.32,1.782,0),
    ('roof','Folded copper sheet','894024',.438,.532,.523,2.117,0),
    ('brick','Sienna firebrick','8d2220',.037,.78,.53,2.76,0),
    ('joints','Burnt pointing','59321f',.02,.873,.63,3.5,0),
    ('stone','Mortared granite','846952',.063,.78,.68,2.76,0),
    ('sand','Sandstone','bd8a58',.02,.76,.69,2.46,0),
    ('cream','Limestone coping','ebcb96',.02,.782,.53,2.2,0),
    ('peach','Fireclay coping','ce975d',.017,.76,.61,2.4,0),
    ('steel','Iron truss','584f45',.844,.409,.697,1.82,0),
    ('nickel','Machine steel','978569',.842,.347,.48,2.32,0),
    ('copper','Old copper','9c4a1f',.769,.384,.602,1.62,0),
    ('bronze','Cast bronze','753717',.724,.406,.529,1.844,0),
    ('shine','Burnished lip','c58342',.769,.338,.512,2.234,0),
    ('gold','Yellow gilt','ddba5a',.827,.306,.43,1.63,0),
    ('deep','Oil washed metal','5e321f',.721,.379,.528,2.13,0),
    ('brass','Brass mount','a86b2d',.77,.369,.499,2.4,0),
    ('heat','Furnace heart','ff8514',.04,.391,0,0,3.67),
    ('pane','Glowing clinker','f6802a',.12,.416,0,0,1.588),
    ('lamp','Oil lamp','ff972d',.061,.291,0,0,7.46),
    ('ember','Amber sight glass','ff8424',.05,.266,0,0,4.83),
    ('slit','Hot grate','f27512',.04,.4,0,0,1.063)]
    return {k:alloy(str(i+1).zfill(2)+'   '+name,*spec) for i,(k,name,*spec) in enumerate(parts)}
def face(obj,point):
    obj.rotation_euler=(V(point)-obj.location).to_track_quat('-Z','Y').to_euler()
def light(m,name,loc,power,tint,size,kind='POINT',target=None):
    data=bpy.data.lights.new(name,kind)
    data.color=tint;data.energy=power
    if kind=='POINT':data.shadow_soft_size=size
    elif kind=='AREA':data.shape='DISK';data.size=size
    else:data.angle=rad(size)
    obj=bpy.data.objects.new(name,data);obj.location=loc
    m.collection('90   Sun, sky, and fire').objects.link(obj)
    if target is not None:face(obj,target)
    return obj
def camera(m,name,yaw,pitch,width,height,pixelsPerMetre,origin):
    c=bpy.data.cameras.new(name);c.type='ORTHO'
    c.ortho_scale=max(width,height)/pixelsPerMetre
    a=rad(yaw);p=rad(pitch)
    d=V((sin(a)*cos(p),-cos(a)*cos(p),sin(p)))
    right=V((cos(a),sin(a),0));up=d.cross(right)
    centre=(width*.5-origin[0])/pixelsPerMetre*right+(origin[1]-height*.5)/pixelsPerMetre*up
    obj=bpy.data.objects.new(name,c)
    obj['window']=(width,height);obj['pixels per metre']=pixelsPerMetre;obj['anchor']=origin
    obj.location=centre+d*40
    m.collection('95   Production cameras').objects.link(obj);face(obj,centre)
    return obj
def fit_back(scene):
    """Frame the upgraded inspection shot. Do not move either map camera."""
    if scene['Works']!='Upgraded Gantry':return
    cam=scene.objects['Inspection • north-west']
    anchor=tuple(cam['anchor'])
    if anchor==(1140,1600):return
    assert anchor==(1039,1730) and cam['pixels per metre']==87,anchor
    bpy.context.view_layer.update()
    cam.location+=cam.matrix_world.to_quaternion() @ (V((-101,-130,0))/87.)
    cam['anchor']=(1140,1600)
    bpy.context.view_layer.update()
def setup(scene,m,up):
    scene.render.engine='CYCLES';scene.render.film_transparent=True
    scene.render.image_settings.file_format='PNG';scene.render.image_settings.color_mode='RGBA'
    scene.render.image_settings.color_depth='8'
    scene.cycles.use_denoising=False;scene.cycles.use_adaptive_sampling=True
    scene.cycles.samples=32;scene.cycles.adaptive_threshold=.028
    scene.cycles.max_bounces=5;scene.cycles.diffuse_bounces=2
    scene.cycles.glossy_bounces=3;scene.cycles.sample_clamp_indirect=5
    scene.cycles.blur_glossy=.63;scene.cycles.seed=859
    scene.render.resolution_percentage=100;scene.view_settings.view_transform='AgX'
    scene.view_settings.look='AgX - High Contrast';scene.view_settings.exposure=-.534
    scene.world=bpy.data.worlds.new('Sunlit dust');scene.world.use_nodes=True
    w=scene.world.node_tree.nodes.get('Background')
    w.inputs[0].default_value=(.479,.407,.327,1)
    w.inputs[1].default_value=.738
    # Hard sunlight on the right walls, the door in reflected ochre light.
    light(m,'Late morning sun',(12.6,-1.934,14.6),9.977,(1,.927,.683),2.01,'SUN',(0,0,1))
    light(m,'Returning sky',(-2.,-10.88,16.391),755,(1.,.839,.728),10.618,'AREA',(0,1,7.925))
    light(m,'Oblique shop light',(9.66,-11.674,6.75),576,(1.,.913,.849),8.804,'AREA',(0.,2.419,8.885))
    light(m,'Western sky',(-10,-8,13),2520,(.956,.873,.782),9.61,'AREA',(0,0,4))
    light(m,'Horizon',(1.5,14,14),2871,(1,.92,.806),6.788,'AREA',(0,0,4))
    light(m,'Ground bounce',(1,-11,.12),1148,(1,.651,.323),10.12,'AREA',(0,-2,3.5))
    light(m,'Clerestory',(-4.3,-2,18),729,(.8,.934,1),4.97,'AREA',(0,0,4))
    width,height=(182,169)if up else(153,150)
    scene.camera=camera(m,'Town • 7B',42.1,8.9,width,height,7.465,(79.324,134.612+19*up))
    camera(m,'Wasteland • entrance',-38.1,21.6,96,96,4.187,(57.34,78.04))
    camera(m,'Inspection • south-east',28,19,2048,2048,85 if up else 93,(941,1752) if up else (1003,1714))
    camera(m,'Inspection • north-west',-142,21,2048,2048,87 if up else 92,(1140,1600) if up else (1048,1678))
    scene.render.resolution_x=width*8;scene.render.resolution_y=height*8
    return scene
def arch(m,n,c,u,v,inner,outer,z,depth,mat,start=0,end=180,bevel=.029,segments=28):
    c=V(c);u=V(u);v=V(v)
    stations=[]
    for i in range(segments+1):
        a=rad(start+(end-start)*i/segments)
        nrm=cos(a)*u+sin(a)*Z
        stations.append([c+z*Z+nrm*t+v*q for t,q in [(inner,0),(outer,0),(outer,depth),(inner,depth)]])
    m.loft(n,stations,mat,bevel,segments>2)
def roundwall(m,label,centre,r,t,z1,z2,a,b,mat,bev=.019,count=7):
    cx,cy=centre
    rows=[]
    for n in range(count+1):
        g=rad(a+(b-a)*n/count)
        rows.append([(cx+cos(g)*v,cy+sin(g)*v,z)for v,z in [(r,z1),(r,z2),(r-t,z2),(r-t,z1)]])
    m.loft(label,rows,mat,bev,count>2)
def workshop_plan(up):
    """Shared casting bed used for the masonry and its projected contact."""
    pts=[(-5.154,-4.972),(-2.532,-4.972),(-2.532,-6.482),
         (2.532,-6.482),(2.532,-4.631),(3.451,-4.631),
         (5.622,-1.276),(5.622,.332),(5.213,.876),(5.213,5.391)]
    if up:
        pts += [(4.957,5.62),(4.957,9.522),(4.063,9.869),
                (-4.213,9.869),(-4.975,9.459),(-4.975,5.998)]
    else:
        pts += [(2.971,6.432),(-4.241,6.432)]
    pts+=[(-5.155,5.689),(-5.155,-.86)]
    return pts

def footings(m,up):
    """Continuous die house slab with short, individually laid masonry runs.
    The two discharge corners and the loading lane have separate aprons."""
    m.at('01   Foundation and machine beds','Hull')
    rng=random.Random(753)
    points=[V((x,y,0.)) for x,y in workshop_plan(up)]
    m.prism('Forging pit',points,Z*.702,'joints',.039)
    m.prism('Fireclay hearth',[p+Z*.676 for p in points],Z*.084,'stone',.021)
    for k,(a,b) in enumerate(zip(points,points[1:]+points[:1])):
        u=(b-a).normalized();v=u.cross(Z)
        w=(b-a).length
        n=max(1,int(round(w/.863)))
        for j in range(n):
            lo=lerp(a,b,(j+.006)/n)
            hi=lerp(a,b,(j+.994)/n)
            depth=rng.uniform(.193,.297)
            for z,h,d,choices in [
                (.159,.309,depth,['stone','stone','joints']),
                (.484,.349,depth*.894,['stone','sand','peach','sand']),
                (.702,.133,depth*1.196,['sand','stone','sand','peach'])]:
                lo1=lo+Z*z+v*.061
                hi1=hi+Z*z+v*.061
                m.beam('Rubble course' if z<.6 else 'Quoin',lo1,hi1,h,d,rng.choice(choices),.022,Z)
    # Copper railhead enters the ground through a boiler-plate ramp.
    m.prism('Sloped threshold',[(-2.052,-6.483,.034),(2.052,-6.483,.034),
            (2.052,-6.483,.792),(-2.052,-6.483,.792)],Y*.181,'steel',.022)
    for j in range(-4,5):
        a=V((.438*j,-6.886,.086))
        m.beam('Intake sill',a,a+Y*.582+Z*.73,.401,.151,'bronze' if j%2 else 'steel',.029,X)

sys.path.insert(0,str(Path(__file__).resolve().parent))
import elevator
def execute(scene,out,up):
    m=Shop(scene,library(),1)
    title='Gantry' if not up else 'Upgraded Gantry'
    scene.name=title+' | RusMermaid, 7B'
    setup(scene,m,up)
    m.bone('Hull',O,Z,None,'Footings')
    footings(m,up)
    elevator.factory(m,up,arch,light)
    rig=m.finish(title);rig.show_in_front=False
    elevator.animation(scene,rig,up)
    bpy.context.view_layer.update()
    scene['Works']=title
    scene['Origin']='Original geometry and motion for RusMermaid. Clerestory and exhausts after the early Factory workshop sheet and Don_ko’s Forge studies. The owner suggested a continuous steam escalator feeding unit lanterns into storage. Research credits are in the project notes.'
    scene['Materials']='Procedural. The moving lantern casts warm light on the travelling carrier and inside the storage bay.'
    scene['Adjustment']='Animate in Pose Mode or edit the grouped curves. Platforms 01 through 18, both chainwheels, Winding engine, Pitman, Crosshead, storage shutters and Unit lantern have independent controls.'
    scene['User']='RusMermaid, private fan work'
    scene['Town anchor']=(427,162 if up else 181,2)
    for view in bpy.context.screen.areas:
        if view.type=='VIEW_3D':
            view.spaces.active.region_3d.view_perspective='CAMERA'
            view.spaces.active.overlay.show_overlays=False
            view.spaces.active.shading.color_type='MATERIAL'
    name='Gantry-Up' if up else 'Gantry'
    bpy.context.preferences.filepaths.save_version=0
    dst=out/(name+'.blend')
    bpy.ops.wm.save_as_mainfile(filepath=str(dst),compress=True)
    print('BUILT',dst,len(rig.pose.bones),len(scene.objects),hashlib.sha256(dst.read_bytes()).hexdigest(),flush=True)
    return name
def measure(scene,profile,scale):
    scene.camera=bpy.data.objects[profile]
    cam=scene.camera
    bpy.context.view_layer.update()
    mapper=cam.matrix_world.inverted()
    width,height=cam['window']
    scene.render.resolution_x=width*scale;scene.render.resolution_y=height*scale
    from bpy_extras.object_utils import world_to_camera_view
    import numpy as np
    matrix=np.array(mapper,float)[:2]
    matrix[1]*=-1
    ppu=cam['pixels per metre']
    matrix*=ppu;matrix[:,3]+=np.array([width,height])*.5
    samples=[]
    verts=[];tris=[];offset=0
    for obj in scene.objects:
        if obj.type!='MESH' or obj.hide_render:continue
        mat=matrix@np.array(obj.matrix_world,float)
        v=np.empty(len(obj.data.vertices)*3,'f')
        obj.data.vertices.foreach_get('co',v)
        p=v.reshape(-1,3)@mat[:,:3].T+mat[:,3]
        if profile.startswith('Wasteland'):
            mesh=obj.data;mesh.calc_loop_triangles()
            indexes=np.empty(3*len(mesh.loop_triangles),'i');mesh.loop_triangles.foreach_get('vertices',indexes)
            w=np.asarray(obj.matrix_world)[:3]
            verts.append(v.reshape(-1,3)@w[:,:3].T+w[:,3])
            tris.append(indexes.reshape(-1,3)+offset)
            offset+=len(verts[-1])
        lo=p.min(0);hi=p.max(0)
        samples.append({'part':obj.name,'box':np.concatenate((lo,hi)).round(4).tolist()})
    bounds=np.array([q['box']for q in samples])
    bb=np.concatenate((np.min(bounds[:,:2],0),np.max(bounds[:,2:],0)))
    print('COVER',profile,'scale',scale,'bounds',bb.round(3),flush=True)
    data={'camera':profile,'size':[width,height],'scale':scale,'bounds':bb.tolist(),'parts':samples}
    if profile.startswith('Town'):
        plan=np.asarray(workshop_plan(scene['Works']=='Upgraded Gantry'))
        data['contact']=(plan@matrix[:,:2].T+matrix[:,3]).tolist()
        tip=np.array([list(elevator.PUMP_TIP)])
        data['relief']=(tip@matrix[:,:3].T+matrix[:,3])[0].tolist()
        src=np.asarray([list(elevator.PUMP_TIP),list(elevator.GUIDE),list(elevator.SECONDARY)])
        data['vents']=(src@matrix[:,:3].T+matrix[:,3]).tolist()
    if profile.startswith('Wasteland'):
        from PIL import Image,ImageDraw
        solid=np.concatenate(verts)
        # In the native overland projection the sun comes from screen right.
        # Flatten the mesh along that direction to cast a real ground shadow.
        u=matrix[0,:2]/ppu
        d=np.array([-u[1],u[0]])
        path=-.286*u+1.263*d
        solid[:,:2]+=solid[:,2:3]*path
        ground=solid[:,:2]@matrix[:,:2].T+matrix[:,3]
        polygon=np.int32(np.rint(ground*scale))[np.concatenate(tris)]
        a,b,c=polygon[:,0],polygon[:,1],polygon[:,2];ab=b-a;ac=c-a
        select=polygon[(ab[:,0]*ac[:,1]-ab[:,1]*ac[:,0]<0)].reshape(-1,6)
        field=Image.new('L',(width*scale,height*scale))
        pen=ImageDraw.Draw(field)
        for t in select.tolist():pen.polygon(t,255)
        extents=np.concatenate((ground.min(0),ground.max(0)))
        data['shadow']=field
        data['projection']=extents.tolist()
        src=np.asarray([list(elevator.GUIDE),list(elevator.SECONDARY)])
        data['vents']=(src@matrix[:,:3].T+matrix[:,3]).tolist()
        print('PROJECTION',extents.round(4),data['vents'],flush=True)
    return data
def render(scene,output,name,kind,scale,samples,dry=False):
    profile={'Town':'Town • 7B','Map':'Wasteland • entrance','Front':'Inspection • south-east','Rear':'Inspection • north-west'}[kind]
    points=measure(scene,profile,scale)
    stem=output/(name+'-'+kind)
    if 'shadow' in points:
        plane=points.pop('shadow')
        points['shadow_sha256']=hashlib.sha256(plane.tobytes()).hexdigest()
        plane.save(stem.with_suffix('.shadow.png'))
    stem.with_suffix('.json').write_text(json.dumps(points,indent=1,ensure_ascii=False)+'\n')
    if dry:return
    scene.cycles.samples=samples;scene.cycles.adaptive_threshold=.068 if samples<10 else .028
    scene.render.filepath=str(stem.with_suffix('.png'))
    bpy.ops.render.render(write_still=True)
    print('FINISHED',kind,stem,flush=True)
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('variant',choices=['iron','brass']);p.add_argument('out',type=Path)
    p.add_argument('--preview',action='store_true');p.add_argument('--loaded',action='store_true')
    p.add_argument('--camera',nargs='+',choices=['Town','Map','Front','Rear'])
    p.add_argument('--scale',type=int,default=3);p.add_argument('--samples',type=int,default=4)
    p.add_argument('--dry',action='store_true')
    args=p.parse_args(sys.argv[sys.argv.index('--')+1:])
    up=args.variant=='brass'
    out=args.out.resolve();out.mkdir(parents=True,exist_ok=True)
    if not args.loaded:bpy.ops.wm.read_factory_settings(use_empty=True)
    scene=bpy.context.scene
    if args.loaded:
        n='Gantry-Up'if up else 'Gantry'
        assert scene['Works']==('Upgraded Gantry' if up else 'Gantry')
    else:n=execute(scene,out,up)
    for k in args.camera or ((['Town'] if up else ['Town','Map']) if (args.preview or args.dry)else[]):
        render(scene,out,n,k,args.scale,args.samples,args.dry)
