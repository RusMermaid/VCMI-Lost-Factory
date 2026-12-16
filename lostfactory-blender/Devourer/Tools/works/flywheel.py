"""Two matched, fixed-camera lamp deliveries from the Blender production rigs.

Every third exposure also supplies a town frame. The other 60 in a delivery
come from bridge.py, with the same lens and sampled motion curves. Hold the
camera steady and use the same high-resolution pressure equation as the
native artwork. Compare decoded picture changes, frame timing and audio
against the measured masters before accepting the film.
"""
import sys,math,hashlib,subprocess,json,argparse,functools,time,os
from pathlib import Path
from PIL import Image,ImageFilter
from scipy.ndimage import gaussian_filter
import numpy as np
from photograph import decorate,studio
from game import blowdown
SIZE=1376
WIDTH=1120
COUNT=90
FPS=20
STAGES=('Gantry','Gantry-Up')
studio.haze=functools.lru_cache(maxsize=2)(studio.haze)
def sha(f):return hashlib.sha256(f.read_bytes()).hexdigest()
def read(f):return json.loads(f.read_text())
def save(f,data):f.write_text(json.dumps(data,indent=2)+'\n')
def draw(art,xy,tick,scale=8):
    # Keep native centre conventions and the exact opening and closing time
    # of the in-town relief valve, then shade each vortex at source resolution.
    t=tick*24./COUNT
    if t<6 or t>22:return art
    x,y=xy
    left=max(0,int((x-17)*scale));top=max(0,int((y-43)*scale))
    right=min(art.width,int((x+31)*scale));bottom=min(art.height,int((y+14)*scale))
    shape=(bottom-top,right-left)
    mist,light=blowdown(shape,x,y,t,scale,(left,top))
    if mist.max()<.001:return art
    assert np.max([mist[0].max(),mist[-1].max(),mist[:,0].max(),mist[:,-1].max()])<.001
    # Soft advection of fine strands across the large rolling eddies.
    rng=np.random.default_rng(78017)
    v,u=np.ogrid[:shape[0],:shape[1]]
    v=(v.astype('f')+top+.5)/scale-y-.5;u=(u.astype('f')+left+.5)/scale-x-.5
    def curls(size,drift,phase):
        vx=u/size-.49*drift+.31*np.cos(v*.851+.8*phase)
        vy=v/size+1.6*drift+.276*np.sin(u*.69-.74*phase)
        grid=rng.normal(0,1,size=(160,160)).astype('f')
        from scipy.ndimage import map_coordinates
        return map_coordinates(grid,[vy,vx],order=3,mode='grid-wrap',prefilter=True)
    q=curls(1.27,.914*t,t)*.53+curls(.558,2.2*t,t)*.239+curls(.215,5.11*t,t)*.121
    light=np.clip(light+.127*q,.37,1.)
    a=gaussian_filter(np.clip(mist*(.863+.117*q),0.,.972),.55)
    rgb=(81+182*light[...,None])*np.array([1.014,1.,.991],dtype='f')
    cloud=Image.fromarray(studio.byte(np.dstack((rgb,a*255))))
    out=art.copy();out.alpha_composite(cloud,(left,top))
    return out

def fetch(root,bridge,stage,tick,allow=False):
    part=stage+'-Town'
    src=bridge if tick%3 else root/'plates'
    panel=tick if tick%3 else tick//3
    path=src/part/('%02d.png'%panel)
    if allow and not path.with_suffix('.json').is_file():return None
    hdr=read(root/(part+'.json'))
    a=read(path.with_suffix('.json'))
    assert a['frame']==panel and abs(a['pose']-1.-tick/3.)<1.e-9
    assert a['master_sha256']==hdr['master_sha256']
    assert a['sha256']==sha(path)
    assert hdr['samples']==a.get('samples',12)==12
    assert hdr['scale']==8 and [i*8 for i in hdr['size']]==a['size']
    a['anchor']=read(root/'plates'/part/'00.json')['bounds']
    a['port']=hdr['relief'];a['tick']=tick;a['key']=not(tick%3)
    binfile=root/'photocache'/(part+'-'+a['sha256'][:16]+'.png')
    return path,binfile,a

def expose(src,oidn,steam=None):
    path,cache,a=src
    im=studio.image(path,cache,oidn,.937)
    assert list(im.size)==a['size'] and list(im.getbbox())==a['bounds']
    im=draw(im,a['port'],a['tick'] if steam is None else steam)
    rgb,rgba=decorate(im,SIZE,.909,a['anchor'])
    alpha=rgba.getchannel('A')
    crop=alpha.getbbox()
    assert min(crop[0],crop[1],SIZE-crop[2],SIZE-crop[3])>21
    rgb=rgb.resize((WIDTH,WIDTH),Image.Resampling.LANCZOS)
    return rgb.filter(ImageFilter.UnsharpMask(.734,16,5))

def board(root,bridge,out,oidn,inspect):
    # Engineering check of the two real valve locations at maximum flow.
    test=Image.new('RGB',(WIDTH*2,WIDTH))
    for j,stage in enumerate(STAGES):
        src=fetch(root,bridge,stage,0)
        shot=expose(src,oidn,steam=inspect)
        test.paste(shot,(j*WIDTH,0))
    test.save(out/('Pressure-check-%02d.png'%inspect),compress_level=3)
    print('PORT TEST',inspect,flush=True)

def prepare(root,bridge,out,oidn,partial=False):
    count=0;views={}
    for stage in STAGES:
        d=out/stage;d.mkdir(exist_ok=True)
        present=[]
        for i in range(COUNT):
            seed=fetch(root,bridge,stage,i,allow=partial)
            if not seed:continue
            path,cache,a=seed
            image=d/('%02d.png'%i)
            record=image.with_suffix('.json')
            present.append(a['sha256'])
            if record.exists():
                data=read(record)
                assert data['entry']==a and data['sha256']==sha(image)
                continue
            start=time.monotonic()
            rgb=expose(seed,oidn)
            rgb.save(image,compress_level=3)
            data={'entry':a,'sha256':sha(image),'size':rgb.size}
            save(record,data);count+=1
            print(stage,i,data['sha256'][:12],round(time.monotonic()-start,1),'s',flush=True)
        assert len(set(present))==len(present)
        if not partial:assert len(present)==COUNT
        views[stage]=len(present)
    print('Sources',views,'New frames',count,flush=True)
    return views

def measure(out):
    # Compare every exposure to both neighbours including the loop seam.
    # Stable parts share an unchanging seed in the camera. Reject a repeated
    # still frame, jitter and large non-local pops before video compression.
    doc={}
    for stage in STAGES:
        d=out/stage
        previous=np.asarray(Image.open(d/'89.png'),dtype='i2')
        notes=[];seen=set()
        for tick in range(COUNT):
            file=d/('%02d.png'%tick)
            meta=read(file.with_suffix('.json'))
            digest=sha(file)
            assert digest==meta['sha256'] and digest not in seen
            seen.add(digest)
            image=np.asarray(Image.open(file),dtype='i2')
            change=np.abs(image-previous).max(-1)
            assert image.shape==(WIDTH,WIDTH,3)
            count=int((change>19).sum())
            assert count>777,(stage,tick,count)
            notes.append(dict(tick=tick,pose=meta['entry']['pose'],step=count,average=round(float(change.mean()),6),
                         source=meta['entry']['sha256'],sha256=digest))
            previous=image
        doc[stage]=notes
        m=np.array([q['step'] for q in notes])
        print(stage,'Changed pixels, min/median/max',int(m.min()),int(np.median(m)),int(m.max()),'wrap',m[0],flush=True)
    save(out/'Exposure-index.json',doc)

def film(out,sound):
    assert sha(sound)==read(sound.with_name('Steam-Works-Sound.json'))['master']['sha256']
    args=['ffmpeg','-nostdin','-y','-v','error','-filter_complex_threads','1']
    for stage in STAGES:
        args+=['-threads','1','-framerate',str(FPS),'-i',str(out/stage/'%02d.png')]
    dst=out/'Steam-Works.mp4'
    args+=['-i',str(sound),'-filter_complex',
           '[0:v][1:v]hstack=inputs=2,format=rgb24,loop=loop=1:size=90:start=0,setpts=N/(20*TB),scale=out_color_matrix=bt709:flags=accurate_rnd+full_chroma_int,format=yuv420p[v]',
           '-map','[v]','-map','2:a:0','-af','volume=-2.7dB','-ar','48000','-c:a','aac','-b:a','232k',
           '-c:v','libx264','-threads','2','-preset','medium','-crf','14','-tune','film',
           '-g','90','-keyint_min','90','-sc_threshold','0','-color_trc','bt709','-colorspace','bt709',
           '-color_primaries','bt709','-movflags','+faststart','-metadata','title=Steam Works | A private Factory fan study',
           '-metadata','comment=Two deliveries, one circuit. Original workshop sounds. No game audio.',str(dst)]
    subprocess.run(args,check=True)
    info=json.loads(subprocess.check_output(['ffprobe','-loglevel','error','-show_streams','-of','json',str(dst)]))
    v,a=info['streams']
    assert (v['width'],v['height'],v['nb_frames'],v['r_frame_rate'])==(WIDTH*2,WIDTH,'180','20/1')
    assert float(v['duration'])==9 and abs(float(a['duration'])-9.)<.022 and a['channels']==2
    # Compare the decoded audio envelope and timing with the new studio master.
    def samples(f):
        data=subprocess.check_output(['ffmpeg','-loglevel','error','-threads','1','-i',str(f),'-map','0:a:0','-f','f32le','-'])
        return np.frombuffer(data,dtype='<f4').reshape(-1,2)[:9*48000]
    original=samples(sound);stream=samples(dst)
    assert stream.shape==original.shape and abs(stream).max()<.989
    sync=[float(np.corrcoef(stream[:,j],original[:,j])[0,1]) for j in (0,1)]
    assert min(sync)>.95
    report=dict(path=dst.name,sha256=sha(dst),audio=sha(sound),sync=sync,gainDB=-2.7,fps=20,exposures=180,plays=2,duration=9.)
    print('PASS',report,flush=True);save(dst.with_suffix('.json'),report)

def main(root,bridge,out,oidn,partial,inspect,score):
    out.mkdir(parents=True,exist_ok=True)
    if inspect is not None:return board(root,bridge,out,oidn,inspect)
    prepare(root,bridge,out,oidn,partial)
    if partial:return
    measure(out)
    if score:film(out,score)

if __name__=='__main__':
    p=argparse.ArgumentParser()
    for field in ('root','bridge','out','oidn'):p.add_argument(field,type=Path)
    p.add_argument('--partial',action='store_true')
    p.add_argument('--inspect',type=int,choices=range(COUNT))
    p.add_argument('--score',type=Path)
    main(**vars(p.parse_args()))
