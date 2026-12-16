"""Render physical intermediate poses of the 7B lamp store for a 20 fps film.

Keep every third frame from the 30-pose town production render. Run the same
camera and materials on the actual animated geometry at the two subframes.
No optical flow or warping. The original 30-cel town DEF remains independent.
"""
import bpy,sys,argparse,os,time,hashlib,json
from pathlib import Path
from PIL import Image
from math import ceil
sys.path.insert(0,str(Path(__file__).resolve().parent))
from foundry import measure
def sha(f):return hashlib.sha256(f.read_bytes()).hexdigest()
p=argparse.ArgumentParser()
p.add_argument('town',type=Path)
p.add_argument('dst',type=Path)
p.add_argument('--first',type=int,default=0)
p.add_argument('--last',type=int,default=29)
args=p.parse_args(sys.argv[sys.argv.index('--')+1:])
s=bpy.context.scene
file=Path(bpy.data.filepath)
id=sha(file)
part=file.stem+'-Town'
hdr=json.loads((args.town/(part+'.json')).read_text())
assert id==hdr['master_sha256']and hdr['animation']==30 and hdr['scale']==8 and hdr['samples']==12
s.frame_set(1)
test=measure(s,'Town • 7B',hdr['scale'])
assert tuple(hdr['size'])==tuple(test['size'])
assert len(test['parts'])==len(hdr['parts'])
w,h=(i*hdr['scale'] for i in test['size'])
s.cycles.samples=hdr['samples'];s.cycles.use_denoising=False;s.cycles.seed=859
s.cycles.adaptive_threshold=.027;s.cycles.use_animated_seed=False
s.render.use_persistent_data=True
s.render.threads_mode='FIXED';s.render.threads=max(1,int(os.getenv('WORKS_THREADS','1')))
dst=args.dst.resolve()/part
dst.mkdir(exist_ok=True,parents=True)
assert 0<=args.first<=args.last<30
for old in range(args.first,args.last+1):
    for sub in (1,2):
        tick=old*3+sub
        pose=1.+tick/3.
        image=dst/('%02d.png'%tick)
        meta=image.with_suffix('.json')
        if image.exists() and meta.exists():
            r=json.loads(meta.read_text())
            assert r['master_sha256']==id and r['frame']==tick and r['pose']==pose and r['sha256']==sha(image)
            print('FOUND',part,tick,flush=True)
            continue
        t=time.time()
        s.frame_set(1+old,subframe=sub/3.)
        bpy.context.view_layer.update()
        s.render.filepath=str(image)
        bpy.ops.render.render(write_still=True)
        im=Image.open(image)
        assert im.mode=='RGBA' and im.size==(w,h)
        l,u,r,b=im.getbbox()
        assert min(l,u,w-r,h-b)>1
        data={'master_sha256':id,'frame':tick,'pose':pose,'sha256':sha(image),'size':im.size,
              'bounds':[l,u,r,b],'samples':hdr['samples']}
        meta.write_text(json.dumps(data,indent=1)+'\n')
        print('BRIDGE',part,tick,'subframe',pose,'time',round(time.time()-t,3),flush=True)
print('PASS',part,args.first,args.last,flush=True)
