"""The small battle effect marker. Original four-spoke steam valve.
The plate and gland are separate from the adjustable handwheel. Orthographic
calibration leaves two native picture elements around the entire assembly.
"""
from pathlib import Path
import bpy,json,sys,hashlib
from PIL import Image
sys.path.insert(0,str(Path(__file__).resolve().parent))
from shop import *
import forge,metal
dest=Path(sys.argv[sys.argv.index('--')+1]).resolve()
dest.mkdir(exist_ok=True,parents=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
s=bpy.context.scene;s.name='04   Steam valve'
forge.stage(s,False)
m=Shop(s,metal.materials(False,False),1)
m.bone('Hull',O,parent=None)
hub=V((-.463,.291,2.09))
mast=V((1.096,.291,2.09))
normal=(-Y+Z*.213).normalized()
grip=hub+1.051*normal
m.bone('Wheel',grip,grip+normal*.675,'Hull','Handwheel')
m.at('01   Return pipe and flanges')
m.cyl('Burnished pipe',hub-X*1.882,mast+.368*X,.315,'shine',48,.039)
m.cyl('Black elbow',mast+.314*X,mast+.511*X,.357,'iron',48,.047)
for pt in [hub-X*1.613,hub+X*.906,mast+X*.326]:
    m.disc('Service flange',pt,X,.501,.166,'steel',48,.027)
    m.disc('Gasket',pt-X*.098,X,.467,.053,'iron',48,.009)
    m.disc('Sealing lip',pt-X*.155,X,.473,.068,'gold',48,.013)
    m.crown(pt+.105*X,X,.409,8,.051,'old')
m.ball('Regulator body',hub,.675,'iron',48,30)
m.disc('Needle chest',hub+normal*.446,normal,.598,.271,'copper',48,.027)
m.band('Bolted casting',hub+normal*.59,normal,.615,.14,.155,'old',56,.028)
m.crown(hub+normal*.679,normal,.537,8,.06,'gold')
m.cyl('Gland',hub+normal*.554,hub+normal*.777,.401,'polish',32,.037,.279)
m.disc('Threaded stem',hub+.801*normal,normal,.191,.347,'chrome',36,.015)
m.at('02   Cast iron handwheel','Wheel')
m.band('Rolled copper',grip,normal,1.242,.23,.248,'copper',84,.069)
m.tor('Bright rolled edge',grip+normal*.103,normal,1.194,.046,'shine',84,12)
m.tor('Dark inner bead',grip+normal*.097,normal,1.042,.049,'old',84,12)
for i in range(4):
    spoke=rot(X,normal,25+i*90)
    edge=spoke.cross(normal).normalized()
    pts=[grip+spoke*d+edge*w-.11*normal for d,w in
        [(.245,-.153),(.794,-.092),(1.069,-.179),(1.085,.118),(.726,.142),(.295,.147)]]
    m.prism('Wheel arm',pts,normal*.203,'copper',.039)
    m.beam('Ridge',grip+spoke*.315+normal*.083,grip+spoke*1.016+normal*.083,.062,.066,'shine',.023,normal)
    m.bolt(grip+spoke*1.132+normal*.119,normal,.051,'gold')
m.disc('Wheel hub',grip,normal,.395,.322,'iron',48,.046)
m.band('Wheel trim',grip+normal*.171,normal,.356,.118,.133,'gold',52,.014)
m.disc('Lock nut',grip+.251*normal,normal,.211,.169,'steel',6,.028)
m.disc('Stamp',grip+.342*normal,normal,.096,.036,'gold',28,.008)
m.at('03   Sprung outlet','Hull')
m.cyl('Expansion seat',mast+Z*.017,mast+Z*.543,.409,'copper',48,.047)
m.disc('Step',mast+Z*.541,Z,.472,.137,'steel',48,.027)
m.disc('Inlet nut',mast+Z*.661,Z,.358,.175,'gold',8,.029)
m.cyl('Sleeve',mast+Z*.682,mast+Z*1.038,.226,'iron',40,.014)
m.tube('Compression coil',[mast+V((.266*cos(t*.29),.266*sin(t*.29),.696+t*.006)) for t in range(63)],.061,'shine',10)
m.disc('Stop',mast+Z*1.096,Z,.387,.136,'polish',40,.031)
elbow=mast+Z*1.221
angle=(X*.653+Z).normalized()
bell=elbow+angle*.503
m.ball('Swivel',elbow,.288,'copper',36,18)
m.cyl('Outlet',elbow,bell,.222,'copper',42,.036,.411)
m.band('Brass rolled edge',bell,angle,.462,.199,.162,'gold',48,.031)
m.disc('Throat',bell+.036*angle,angle,.32,.056,'seam',40,.009)
m.tor('Cast inner edge',bell+angle*.055,angle,.296,.033,'iron',56,9)
m.finish('Steam valve')
cam=s.camera
target=V((0.,0.,2.55))
cam.location=target+V((9.1,-20.7,5.1))
forge.aim(cam,target)
s.render.resolution_x=576;s.render.resolution_y=432
s.render.resolution_percentage=100
s.cycles.seed=5453;s.cycles.samples=19;s.cycles.use_denoising=False
s.cycles.adaptive_threshold=.04
s.render.use_persistent_data=True
s.frame_set(1)
bpy.context.view_layer.update()
dg=bpy.context.evaluated_depsgraph_get()
inverse=cam.matrix_world.inverted()
points=[]
for obj in s.objects:
    if obj.type!='MESH':continue
    m=obj.evaluated_get(dg)
    tr=inverse@m.matrix_world
    points.extend(tr@v.co for v in m.data.vertices)
tip=inverse@(bell+.612*angle)
points.append(tip)
u,v=[(min(p[j] for p in points)+max(p[j] for p in points))*.5 for j in range(2)]
span=max((max(p.x for p in points)-min(p.x for p in points))*48/44,(max(p.y for p in points)-min(p.y for p in points))*48/32)
cam.location+=cam.matrix_world.to_quaternion()@V((u,v,0))
cam.data.ortho_scale=span
bpy.context.view_layer.update()
def pix(point):
    q=cam.matrix_world.inverted()@point
    return [round(23.5+q.x*48/span,3),round(17.5-q.y*48/span,3)]
info={'centre':pix(grip+normal*.29),'tip':pix(bell+.104*angle),'plume':pix(bell+.62*angle)}
print('REGULATOR',info,flush=True)
s.render.filepath='//Proofs/valve/'
bpy.context.preferences.filepaths.save_version=0
assert not (dest/'valve.blend').exists()
bpy.ops.wm.save_as_mainfile(filepath=str(dest/'valve.blend'),compress=True)
im=dest/'valve.png'
s.render.filepath=str(im)
bpy.ops.render.render(write_still=True)
art=Image.open(im)
bounds=art.getbbox();assert art.size==(576,432) and art.mode=='RGBA'
assert min(bounds[:2])>13 and bounds[2]<562 and bounds[3]<418,bounds
info['sha256']=hashlib.sha256(im.read_bytes()).hexdigest()
im.with_suffix('.json').write_text(json.dumps(info,indent=1)+'\n')
print('PASS',bounds,flush=True)
