"""Render each complete 3D Gantry pose at a multiple of native size.
Run from a saved workshop blend. Frame 0 is static in the game's town renderer.
The generated per-frame manifests are valid restart points for the camera job.
"""
from pathlib import Path
import bpy,sys,math,time,hashlib,json,argparse,os
from PIL import Image
sys.path.insert(0,str(Path(__file__).resolve().parent))
from foundry import measure,fit_back
p=argparse.ArgumentParser()
p.add_argument('directory',type=Path)
p.add_argument('--camera',choices=['Town','Map','Front','Rear'],required=True)
p.add_argument('--scale',type=int,default=8)
p.add_argument('--samples',type=int,default=12)
p.add_argument('--frames',default='all')
p.add_argument('--overwrite',action='store_true')
args=p.parse_args(sys.argv[sys.argv.index('--')+1:])
dst=args.directory.resolve();dst.mkdir(exist_ok=True,parents=True)
scene=bpy.context.scene
file=Path(bpy.data.filepath)
def digest(f):return hashlib.sha256(f.read_bytes()).hexdigest()
identity=digest(file)
nm=file.stem
assert nm in ('Gantry','Gantry-Up') and scene.frame_end==30
camera=args.camera
key={'Town':'Town • 7B','Map':'Wasteland • entrance','Front':'Inspection • south-east','Rear':'Inspection • north-west'}[camera]
name=nm+'-'+camera
total={'Town':30,'Map':25,'Front':1,'Rear':1}[camera]
frames=list(range(total))if args.frames=='all'else list(map(int,args.frames.split(',')))
assert all(0<=i<total for i in frames)
scene.frame_set(1)
if camera=='Rear':fit_back(scene)
header=measure(scene,key,args.scale)
if camera in ('Front','Rear'):
    l,t,r,b=header['bounds']
    assert min(l,t,2048-r,2048-b)>35,(l,t,r,b)
header.update({'animation':total,'master_sha256':identity,'samples':args.samples})
if 'shadow' in header:
    cast=header.pop('shadow')
    header['shadow_sha256']=hashlib.sha256(cast.tobytes()).hexdigest()
    cast.save(dst/(name+'.shadow.png'))
hdr=dst/(name+'.json')
if hdr.exists():
    check=json.loads(hdr.read_text())
    assert check.get('master_sha256')==identity and check.get('samples')==args.samples and check.get('scale')==args.scale
hdr.write_text(json.dumps(header,ensure_ascii=False,indent=1)+'\n')
sub=dst/'plates'/name
sub.mkdir(parents=True,exist_ok=True)
scene.cycles.samples=args.samples
scene.cycles.use_denoising=False
scene.cycles.adaptive_threshold=.061 if args.samples<10 else .027
scene.cycles.use_animated_seed=False
scene.cycles.seed=859
scene.render.use_persistent_data=True
scene.render.threads_mode='FIXED'
scene.render.threads=max(1,int(os.getenv('WORKS_THREADS','1')))
native=tuple(int(k*args.scale)for k in header['size'])
for i in frames:
    f=1+30*i/total
    path=sub/('%02d.png'%i)
    meta=path.with_suffix('.json')
    if path.exists() and meta.exists() and not args.overwrite:
        audit=json.loads(meta.read_text())
        assert audit['sha256']==digest(path) and audit['pose']==f and audit['master_sha256']==identity
        print('RESTORED',name,i,flush=True)
    else:
        t=time.time()
        scene.frame_set(int(f),subframe=f-int(f))
        bpy.context.view_layer.update()
        scene.render.filepath=str(path)
        bpy.ops.render.render(write_still=True)
        plate=Image.open(path)
        assert plate.mode=='RGBA' and plate.size==native
        l,t0,r,b=plate.getbbox()
        assert min(l,t0,native[0]-r,native[1]-b)>0,(l,t0,r,b)
        audit={'master_sha256':identity,'pose':f,'size':native,'bounds':[l,t0,r,b],'sha256':digest(path),'frame':i}
        meta.write_text(json.dumps(audit,indent=1)+'\n')
        print('WORKS',name,i,'pose',f,'bounds',l,t0,r,b,'seconds',round(time.time()-t,2),flush=True)
    if i==0:
        target=dst/(name+'.png')
        if not target.exists()or args.overwrite:target.write_bytes(path.read_bytes())
        assert digest(target)==audit['sha256']
print('DONE',name,frames,flush=True)
