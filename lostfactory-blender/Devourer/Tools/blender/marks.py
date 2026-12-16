"""Miniature workshop badges. Run in a fresh Blender session, or on a unit for the jaw plates."""
import bpy,sys,math,numpy as np,json
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from shop import *
import forge,metal
from PIL import Image
out=Path(sys.argv[sys.argv.index('--')+1]).resolve()
out.mkdir(exist_ok=True,parents=True)
s=bpy.context.scene
def lens(yaw,pitch,centre,scale):
    d=s.camera
    a=rad(yaw);p=rad(pitch)
    d.location=V(centre)+21*V((sin(a)*cos(p),-cos(a)*cos(p),sin(p)))
    d.data.ortho_scale=scale
    forge.aim(d,centre)
def render(name,size=608,samples=21):
    s.cycles.seed=5453;s.cycles.samples=samples;s.cycles.use_denoising=False
    s.cycles.adaptive_threshold=.04
    s.render.resolution_x=s.render.resolution_y=size
    s.render.resolution_percentage=100;s.render.use_persistent_data=True
    path=out/(name+'.png');s.render.filepath=str(path)
    if path.exists():return
    bpy.ops.render.render(write_still=True)
    im=Image.open(path);box=im.getbbox()
    print('BADGE',name,box,flush=True)
    assert box[0]>=4 and box[1]>=4 and max(box[2:])<size-3
def guard():
    """Cloisonné, cold enamel, raised silver edging and a cut earth emblem."""
    global s
    import random
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s=bpy.context.scene;s.name='Mine immunity  |  The buried sun'
    forge.stage(s,False)
    plates=metal.materials(False,False)
    m=Shop(s,plates,1)
    import gilding
    gilding.install(s,plates,False)
    def surface(key,color,mix,rough,light):
        mat,t,o=metal.mk(key,color,mix,rough)
        p=metal.node(t,'BsdfPrincipled',180,120)
        p.inputs['Base Color'].default_value=(*color,1.)
        p.inputs['Metallic'].default_value=mix
        p.inputs['Roughness'].default_value=rough
        p.inputs['Emission Color'].default_value=(*color,1.)
        p.inputs['Emission Strength'].default_value=light
        p.inputs['Coat Weight'].default_value=.36
        p.inputs['Coat Roughness'].default_value=.1
        metal.port(t,p.outputs[0],o.inputs[0]);plates[key]=mat
    surface('Vitreous blue',(.036,.086,.204),.47,.366,.121)
    surface('Sable',(.0082,.0182,.051),.361,.314,.033)
    surface('Ruby',(.422,.019,.004),.337,.194,.193)
    surface('Clay',(.196,.078,.035),.134,.546,.048)
    surface('Amber inlay',(.76,.263,.014),.39,.281,1.465)
    surface('Amber rim',(.634,.169,.021),.48,.194,.385)
    surface('Gilt top',(.85,.514,.089),.595,.247,.957)
    surface('Clinker',(.139,.042,.011),.316,.432,.03)
    surface('Steelblue',(.047,.167,.251),.427,.347,.12)
    form=next((i[7:]for i in sys.argv if i.startswith('--form=')),'shield')
    heater=form in ('shield','heater','crest','cinder','iron')
    cameo=form in ('agate','aegis')
    stride=form in ('traverse','brasswalk','clearance','spur','wader')
    rich=form in ('heater','crest','iron','cinder') or stride or cameo
    pallid=form=='iron'
    m.bone('Hull',O,parent=None)
    c=V((0.,0.,2.6));v=-Y
    def pt(x,z,h=0.):return c+V((x,-h,z))
    def cut(name,xy,offset,depth,mat,bevel=.035):
        m.prism(name,[pt(x,z,offset)for x,z in xy],v*depth,mat,bevel)
    def outline(name,coords,depth,radius,mat):
        m.tube(name,[pt(x,z,depth)for x,z in coords],radius,mat,14,True)
    m.at('01  Edge and enamel')
    shape=[(-1.641,1.145),(-.921,1.278),(-.31,1.519),(0.,1.726),(.31,1.519),(.921,1.278),(1.641,1.145),
           (1.59,.188),(1.441,-.36),(1.205,-.867),(.712,-1.325),(0.,-1.877),(-.712,-1.325),(-1.205,-.867),(-1.441,-.36),(-1.59,.188)]
    if heater:
        for f,d,h,b,r in [(1.,-.509,.377,'iron',.09),(.963,-.138,.147,'tooth',.034),(.877,.004,.077,'old',.025),(.807,.078,.065,'Sable',.024)]:
            cut('Inlaid shield',[(x*f,y*f)for x,y in shape],d,h,b,r)
        outline('Wire surround',[(x*.89,y*.89)for x,y in shape],.102,.058,'gold')
        for i in (0,3,6,9,11,13):m.bolt(pt(shape[i][0]*.853,shape[i][1]*.853,.146),v,.089,'steel','Setting',False)
        for direct in (-1,1):
            cut('Blue glass',[(x*.78,y*.78)for x,y in shape if x*direct>=0.],.111,.072,('steel' if direct==1 else 'iron') if pallid else ('Steelblue' if direct==1 else 'Sable') if form=='cinder' else 'Vitreous blue' if direct==1 else 'Sable')
    elif not stride:
        m.disc('Enamel backing',c-v*.199,v,1.514,.273,'Sable',56,.059)
        m.band('Coin',c,v,1.747,.266,.257,'old',64,.054)
        m.band('Silver inside',c+v*.108,v,1.585,.209,.112,'tooth',72,.024)
        for d in (-1,1):
            for j in range(10):
                a=rad(4+j*17.8)
                ctr=pt(d*1.666*sin(a),-1.666*cos(a),.163)
                tangent=V((d*cos(a),0,sin(a)))
                norm=(ctr-c-v*.163).normalized()
                tip=ctr+tangent*.452+norm*.216
                pts=[ctr-tangent*.162-norm*.107,ctr-norm*.169,tip,ctr+tangent*.022+norm*.132]
                m.prism('Repoussé leaves',pts,v*.098,'gold' if j%3 else 'hot',.029)
                m.beam('Laurel',ctr+v*.087,tip+v*.082,.051,.062,'old',.013,Y)
    if cameo:
        # Wide oval and a raised lower edge leave room for the ability text.
        # Hammered wire and feathered leaves catch the rim light.
        for r,depth,thick,finish in [(1.4,.073,.076,'iron'),(1.43,.141,.038,'gold')]:
            m.tor('Twisted wire',c+v*depth,v,r,thick,finish,72,10)
        for i in range(32):
            ray=rot(X,Y,i*11.25)
            m.disc('Glass setting',c+ray*1.487+v*.199,v,.029,.036,'gold',12,.008)
        for key,parts in list(m.parts.items()):
            if key[0]!='01  Edge and enamel':continue
            for i,(points,faces) in enumerate(parts):
                parts[i]=([V((p[0]*1.118,p[1],2.702+.923*(p[2]-2.6))) for p in points],faces)
        # Low relief ripples in cold enamel.
        for i,mat in enumerate(('Vitreous blue','Steelblue','Vitreous blue')):
            radius=(1.32,.99,.775)[i]
            center=c+v*(.18+.031*i)+Z*.109
            a=V((0,-1.,0))
            m.disc('Cobalt inlay',center,a,radius,.052,mat,64,.019)
    m.at('02  Ground sigil')
    centre=pt(.014 if rich else 0,-.192 if rich else -.234,.553 if rich else .468)
    if stride:
        c=V((.167,0,1.564))
        centre=pt(0,-.132,.509)
        if form in ('spur','wader'):
            c=V((.13,0.,1.631))
            centre=pt(0,-.134,.626)
    if cameo:centre=pt(.037,-.241,.756)
    flat=(form in ('agate','spur','wader'))
    axis=V((0.,-.353 if flat else -.519,.936 if flat else .855)).normalized()
    tangent=V((0.,axis.z,-axis.y))
    # A dark broken circle of baked clay, with short gilt strokes. No fire.
    for i in range(10):
        angle=i*36+(17 if rich else 9)
        pt1=rot(X,axis,angle-15)
        pt2=rot(X,axis,angle+15)
        pt3=rot(X,axis,angle)
        r=([1.302,1.233,1.296,1.25,1.286] if rich else [1.224,1.175,1.247,1.208,1.184])[i%5]
        path=[centre+pt1*.64,centre+pt1*(r-.053),centre+pt3*r,centre+pt2*(r-.091),centre+pt2*.647]
        m.prism('Clay radial',path,axis*.22,(['Clinker','belly','copper','Clinker','belly'] if rich else ['belly','Clay','copper','Clay','belly'])[i%5],.044)
        if rich and i>=5:
            m.bolt(centre+pt3*(r-.271)+axis*.239,axis,.091,'old','Earth stud',False)
    m.disc('Night rim',centre+axis*.208,axis,.899 if rich else .876,.268,'iron',42,.054)
    m.band('Onyx',centre+axis*.315,axis,.907 if rich else .87,.16,.167 if rich else .119,'iron' if rich else 'steel',48,.031)
    m.disc('Amber centre',centre+axis*.401,axis,.713 if rich else .653,.148,'Amber rim' if rich else 'lens',40,.032)
    m.band('Gold halo',centre+axis*.496,axis,.744 if rich else .699,.104,.098 if rich else .079,'old' if rich else 'gold',40,.021)
    m.disc('Medallion field',centre+axis*.485,axis,.633 if rich else .597,.087,'iron',38,.019)
    spikes=[]
    for j in range(16):
        a=TAU*j/16
        spikes.append(centre+axis*.553+(X*cos(a)+tangent*sin(a))*(.602 if not j%4 else .416 if not j%2 else .204))
    if rich:
        m.disc('Amber field',centre+axis*.567,axis,.422 if form!='crest' else .558,.042,'Amber inlay' if form!='iron' else 'Gilt top',40,.022)
        spts=[centre+axis*.105+(v-centre)for v in spikes]
        m.prism('Dawn star',spts,axis*.041,'Gilt top' if form!='crest' else 'Amber rim',.015)
        m.disc('Light catch',centre+axis*.694,axis,.127,.06,'mantle',14,.012)
        for k in (-1,1):
            a=centre+X*k*.643-axis*.088-tangent*.55
            m.beam('Gilded shoulder',a,a+axis*.579,.149,.167,'gold',.025,X)
    else:m.prism('Buried sun',spikes,axis*.048,'mantle',.016)
    for i in range(-2,3):
        d=rot(Z,Y,i*31)
        a=pt(0,-.151,.307)+d*(.829-.015*abs(i))
        b=a+d*((.467-.049*abs(i)) if rich else (.388-.095*abs(i)))
        m.beam('Five facets',a,b,.135 if rich else .082,.172 if rich else .188,('tooth' if i%2 else 'hot') if rich else 'tooth' if i%2 else 'sheet',.027,Y,.034,.018)
    if cameo:
        for k in (-1,1):
            d=rot(Z,Y,k*42)
            a=pt(.01,-.151,.51)+d*.817
            m.beam('Silver spark',a,a+d*.44,.128,.125,'tooth',.019,Y,.016,.008)
        for key,parts in list(m.parts.items()):
            if key[0]!='02  Ground sigil':continue
            for i,(points,faces) in enumerate(parts):
                parts[i]=([V((p[0]*1.167,p[1],2.6+1.17*(p[2]-2.6)))for p in points],faces)
    if form in ('ribbon','bar'):
        m.at('03  Deflection')
        v1=rot(X,Y,43)
        for band,width,mix,y0 in [('Silver lip',.346,'tooth',1.138),('Enamel',.212,'Ruby',1.233)]:
            m.beam(band,pt(0,0,y0)-v1*1.817,pt(0,0,y0)+v1*1.817,.136,width,mix,.036,Y)
        for sign in (-1,1):m.bolt(pt(0,0,1.291)+v1*sign*1.618,v,.099,'gold')
    if stride:
        import truck
        gilded=form in ('brasswalk','wader')
        boot=form=='clearance'
        m.at('04   Stepping clear')
        pivot=V((0.,0.,.493))
        truck.foot(m,gilded,pivot,-Y,1,-1,'Fore')
        knee=pivot+V((-1.226,0.,.648))
        if form in ('spur','wader'):
            knee=pivot+V((-.505,0.,1.218))
        truck.tibia(m,not gilded,knee,pivot,-Y,1,'Fore')
        pitch=-27 if boot else -14
        turn=Q(Z,rad(-9 if boot else 14))@Q(Y,rad(pitch))
        factor=2.754
        centre=V((.088,-.39,3.713 if boot else 3.553))
        if form in ('spur','wader'):
            factor=2.574
            turn=Q(Z,rad(-24 if gilded else 28))@Q(Y,rad(-10 if gilded else -16))
            centre=V((-.402,-.106,3.795))
        for key,pieces in list(m.parts.items()):
            if key[0]!='04   Stepping clear':continue
            for index,(points,faces) in enumerate(pieces):
                pieces[index]=([centre+turn@((V(p)-pivot)*factor)for p in points],faces)
        # Camera-cropped shin, with two feet of air under the sole.
    m.finish('Mine immunity')
    lens(-4,4,(0.,-.35,2.564),4.157 if heater else 4.86 if cameo else 4.51)
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(out/'MineGuard.blend'),compress=True)
    if stride:
        s.render.filepath=str(out/'MineGuard.png')
        s.cycles.seed=5453;s.cycles.samples=28
        s.render.resolution_x=s.render.resolution_y=612
        bpy.ops.render.render(write_still=True)
        print('BADGE stride',form)
    else:render('MineGuard',528,24)
def jaws():
    # The icon comes from the actual jaws in an open pose.
    name=s['Unit'];rig=next(o for o in s.objects if o.type=='ARMATURE')
    for o in s.objects:
        if o.type=='MESH':
            if not o.parent_bone in ('Maxilla','Mandible','Neck'):o.hide_render=True
            if o.name.startswith(('Jaw drive','Boot')):o.hide_render=True
    s.camera=bpy.data.objects['Battle']
    for i in [170]:
        s.frame_set(i);bpy.context.view_layer.update()
        p=rig.matrix_world@rig.pose.bones['Maxilla'].head
        target=p+V((.69,0,.18))
        lens(28,13,target,4.91)
        render(name+'-Bite-%03d'%i,416,15)
if 'Unit' in s:jaws()
elif '--mine-guard' in sys.argv:guard()
else:raise SystemExit('Open a creature scene or specify --mine-guard --form=agate')
