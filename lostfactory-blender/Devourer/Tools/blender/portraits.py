"""Distinct recruitment lens on the actual production armature.
bpy background, one shot at 12× the 58 by 64 frame. Script never saves
over the rig or changes the animation. The arc and the lamp are measured
from the rendered pose, prior to the final hand strokes in cards.py.
"""
import bpy,sys,hashlib,math,json,time,argparse
from mathutils import Vector as V
from pathlib import Path
from PIL import Image
sys.path.insert(0,str(Path(__file__).resolve().parent))
import forge,gilding
p=argparse.ArgumentParser();p.add_argument('out',type=Path)
p.add_argument('--shots',nargs='+',default=['A','B'])
p.add_argument('--samples',type=int,default=16)
p.add_argument('--separations',action='store_true',help='Record the three native surface passes for the 58×64 colour match, render to a separate folder.')
a=p.parse_args(sys.argv[sys.argv.index('--')+1:])
s=bpy.context.scene
n=s['Unit'];up=n=='Copperjaw'
assert n in ('Devourer','Copperjaw')
# camera yaw, elevation, vertical field and centre
takes={
 'A':(60.7 if up else 62.,10.4 if up else 11.2,4.47 if up else 4.39,(.265,0.,3.189)),
 'B':(54.5 if up else 57.,16.4 if up else 14.,4.651 if up else 4.491,(.37,0.,3.257)),
 'C':(50.2 if up else 54.,10.1 if up else 12.5,4.887 if up else 4.734,(.38,0.,3.242))}
def sha(f):return hashlib.sha256(f.read_bytes()).hexdigest()
s.frame_set(1)
s.render.resolution_x=696;s.render.resolution_y=768;s.render.resolution_percentage=100
if a.separations:
    s.render.resolution_percentage=50
    gilding.mask_output(s,a.out.resolve()/'.plates'/n)
s.render.pixel_aspect_x=s.render.pixel_aspect_y=1
s.render.image_settings.file_format='PNG'
s.render.image_settings.color_mode='RGBA'
s.render.film_transparent=True;s.render.use_persistent_data=True
s.cycles.seed=54412;s.cycles.samples=a.samples;s.cycles.adaptive_threshold=.031
s.cycles.use_denoising=False
s.camera=cam=s.objects['Portrait']
arc=next(o for o in s.objects if o.name.startswith('Searchlight • arc mantle'))
vs=[v.co.copy() for v in arc.data.vertices if v.co.y<0]
assert len(vs)==336
eye=arc.matrix_world@((sum(vs[:56],V())/56).lerp(sum(vs[-56:],V())/56,.627))
light=next(o for o in s.objects if o.type=='LIGHT' and o.parent_bone=='Pendulum')
prior=sha(Path(bpy.data.filepath))
for tag in a.shots:
    start=time.time()
    out=a.out.resolve()/tag/n
    out.mkdir(exist_ok=True,parents=True)
    f=out/('Separations.png' if a.separations else 'Recruit.png')
    j=f.with_suffix('.json')
    if f.exists() and j.exists():
        manifest=json.loads(j.read_text())
        assert manifest['sha']==sha(f) and manifest['source']==prior and manifest['samples']==a.samples
        continue
    yaw,height,span,target=takes[tag]
    span=float(span)
    y=math.radians(yaw);phi=math.radians(height)
    cam.location=V(target)+23.*V((math.sin(y)*math.cos(phi),-math.cos(y)*math.cos(phi),math.sin(phi)))
    cam.data.ortho_scale=span
    forge.aim(cam,target)
    bpy.context.view_layer.update()
    inv=cam.matrix_world.inverted()
    def pix(q):
        v=inv@q
        return [round(28.5+v.x*64/span,3),round(31.5-v.y*64/span,3)]
    pos=pix(eye);lamp=pix(light.matrix_world.translation)
    print('SEATS',tag,n,pos,lamp,flush=True)
    s.render.filepath=str(f)
    bpy.ops.render.render(write_still=True)
    im=Image.open(f);assert im.size==((348,384) if a.separations else (696,768)) and im.mode=='RGBA'
    info=dict(unit=n,source=prior,sha=sha(f),shot=tag,camera=cam.name,setup=takes[tag],focus=pos,lamp=lamp,
               size=im.size,samples=a.samples)
    if a.separations:
        for metal in ('gold','copper','annealed'):
            sep=metal+'-001.png'
            (a.out.resolve()/'.plates'/n/sep).replace(out/sep)
            q=Image.open(out/sep)
            assert q.mode=='L' and q.size==im.size and q.getbbox()
            info[metal]=sha(out/sep)
    j.write_text(json.dumps(info,indent=2)+'\n')
    print('PRINT',tag,n,pos,lamp,round(time.time()-start,2),'sec',flush=True)
