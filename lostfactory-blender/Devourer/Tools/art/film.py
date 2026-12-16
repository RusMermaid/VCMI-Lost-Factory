"""Source-scale action clips from the animated Cycles cameras.
No camera simulation by deforming pixels. World stride drives the floor only.
"""
from pathlib import Path
import argparse,sys,json,hashlib,subprocess,math,wave,os
import numpy as np
from PIL import Image,ImageFilter
from studio import clip,byte,smooth,bloom,haze,denoise,prefilter
import functools
FRAMES=[*range(1,25),*range(46,85),*range(114,129),*range(165,218)]
SIZE=1152
ORIGIN=(172,132)
SPAN=1360
SCALE=SIZE/SPAN
CROP=ORIGIN+tuple(a+SPAN for a in ORIGIN)
R=Image.Resampling
STEP=4.4*1664/166
def plate(src,unit,f):
    stem=src/unit/('%03d'%f)
    meta=json.loads(stem.with_suffix('.json').read_text())
    path=stem.with_suffix('.png')
    assert meta['rgba_sha256']==hashlib.sha256(path.read_bytes()).hexdigest()
    assert meta['frame']==f and meta['size']==1664
    l,t,r,b=meta['rendered']
    assert l>CROP[0]+45 and t>CROP[1]+45 and r<CROP[2]-45 and b<CROP[3]-45
    img=Image.open(path).crop(CROP).resize((SIZE,SIZE),R.LANCZOS)
    ground=Image.open(stem.with_suffix('.shadow.png')).crop(CROP).resize((SIZE,SIZE),R.LANCZOS)
    return img,ground,meta
def process(options,unit,f):
    path=options.cache/unit/('%03d.png'%f)
    if path.exists():return
    img,ground,meta=plate(options.src,unit,f)
    pix=np.array(img,dtype='f')
    alpha=pix[:,:,3:4]/255.
    raw=pix[:,:,:3]
    # Work within the actual part of the plate that contains details.
    l,t,r,b=img.getbbox()
    box=np.s_[max(t-6,0):b+7,max(l-6,0):r+7]
    if options.oidn:
        bg=raw[box]*alpha[box]+62*(1-alpha[box])
        # Isolated specular noise falls outside the neighbouring ink range.
        # A broad clamp keeps the long bevels and moves only the outliers.
        filt=denoise(prefilter(bg,weight=.673),options.oidn)
        # Retain a little of the surface grain along the curved highlights.
        raw[box]+=.973*smooth(.42,.974,alpha[box])*np.clip(filt-bg,-167,167)
    art=Image.fromarray(byte(raw))
    art=art.filter(ImageFilter.UnsharpMask(.91,28,7))
    a=img.getchannel('A')
    # Only the semi-transparent volumes above the two exhaust mouths are
    # softened. The metal at the vent rims retains its original alpha.
    if meta['steam']:
        l,t,r,b=np.array(meta['steam'])*SCALE-np.tile(np.array(ORIGIN)*SCALE,2)
        box=(max(0,int(l)-3),max(0,int(t)-2),int(r)+3,int(b)+3)
        mist=a.crop(box)
        limited=mist.filter(ImageFilter.MaxFilter(5)).point(lambda v:255 if v<228 else 0)
        gauss=ImageFilter.GaussianBlur(1.05)
        a.paste(mist.filter(gauss),box,limited)
        art.paste(art.crop(box).filter(gauss),box,limited)
    art.putalpha(a)
    path.parent.mkdir(exist_ok=True,parents=True)
    art.save(path,compress_level=3)
    print(unit,f,hashlib.sha256(path.read_bytes()).hexdigest(),flush=True)
@functools.lru_cache(maxsize=2)
def static():
    h=w=SIZE
    fog=haze(h,w).astype('f')
    y,x=np.ogrid[0:h,0:w];x=x.astype('f');y=y.astype('f')
    matte=np.exp(-((x/w-.48)/.402)**4-((y/h-.818)/.14)**4)
    rng=np.random.default_rng(24791)
    def field(a,b):
        return np.array(Image.fromarray(rng.normal(size=(a,b)).astype('f')).resize((4*w,h),R.BICUBIC))
    n=field(90,74)*1.27+field(330,210)*1.09+field(610,821)*1.31+field(h,4*w)*1.81
    u=np.arange(4*w,dtype='f')[None,:]
    # Inconspicuous panel divisions and wear lines. They travel at the exact
    # projected speed of a grounded boot, and are static outside the walk.
    seam=(u+(y-h*.8)*.39)%(w*.383)
    n+=-11*np.exp(-seam**2*.59)+7*np.exp(-(seam-2.1)**2*.57)
    p=(u-(y-h*.8)*6.4)%(w*1.13)
    n+=-7*np.exp(-p**2*.073)+5*np.exp(-(p-9.)**2*.067)
    period=round(20*SCALE*STEP)
    fade=smooth(.24,.91,np.arange(period,dtype='f')/period)
    tile=n[:,period:2*period]*(1-fade)+n[:,:period]*fade
    n=np.tile(tile,(1,math.ceil(4*w/period)))
    return fog,matte,n
def compose(options,unit,f,step=0):
    img=Image.open(options.cache/unit/('%03d.png'%f))
    stem=options.src/unit/('%03d'%f)
    meta=json.loads(stem.with_suffix('.json').read_text())
    g=Image.open(stem.with_suffix('.shadow.png')).crop(CROP).resize((SIZE,SIZE),R.LANCZOS)
    soft=np.asarray(g.filter(ImageFilter.GaussianBlur(SIZE*.0168)),dtype='f')/255
    hard=np.asarray(g.filter(ImageFilter.GaussianBlur(SIZE*.00317)),dtype='f')/255
    bg,matte,texture=static()
    idx=round((step%20)*SCALE*STEP)
    assert 0<=idx<=3*SIZE
    floor=matte*(18+texture[:,idx:idx+SIZE])
    a=np.asarray(img.getchannel('A'),dtype='f')/255.
    rgb=(bg+floor[...,None]*np.array([1.,.93,.89],'f'))*(1-.432*soft-.38*hard)[...,None]
    rgb+=a[...,None]*(np.asarray(img.convert('RGB'),dtype='f')-rgb)
    cx,cy=(np.array(meta['lamp'])-np.array(ORIGIN))*SCALE
    l,t,r,b=meta['light_bounds']
    return Image.fromarray(byte(bloom(rgb,a,cx,cy,(r-l)*SCALE,meta['watts'])))
def proof(options,unit,f):
    process(options,unit,f)
    compose(options,unit,f).save(options.cache/(unit+'-test.png'))
def schedule():
    full=[];cues=[];offset=0
    def part(first,last,sound=None,seconds=0.):
        nonlocal offset
        if sound:cues.append((len(full)/15.+seconds,sound))
        for i in range(first,last+1):
            full.append((i,offset))
            if 55<=i<=74:offset+=1
    part(1,24)
    part(46,54,'startMoving')
    for _ in range(3):
        cues.append((len(full)/15.,'stride'))
        part(55,74)
    part(75,84,'endMoving')
    part(114,128,'attack',7/15.-.346)
    part(1,24)
    part(165,184,'trap',9.5/15.-.346*1.81)
    part(185,200)
    part(185,200)
    part(201,217,'spit',7.4/15.-.4)
    part(1,24)
    return full,cues
def track(path,unit,takes,count,cues):
    sr=22050
    audio=np.zeros(round(count*sr/15.))
    for start,n in cues:
        with wave.open(str(takes/unit.lower()/(n+'.wav')),'rb') as src:
            assert src.getframerate()==sr and src.getnchannels()==1 and src.getsampwidth()==2
            samples=np.frombuffer(src.readframes(src.getnframes()),'<i2').astype('f')/32768
        if n=='stride':
            assert len(samples)==20*sr//15
        i=round(start*sr);a=audio[i:i+len(samples)];a+=samples[:len(a)]*(.56 if n=='stride' else .78)
    peak=np.max(abs(audio))
    with wave.open(str(path),'wb') as out:
        out.setparams((1,2,sr,len(audio),'NONE','PCM'))
        out.writeframes(np.rint(30012*audio/max(1.,peak)).astype('<i2').tobytes())
def gif(out,unit,snapshots,label,frames):
    path=out/(unit+'-'+label+'.gif')
    seq=[snapshots[f] for f in frames]
    # Fit a global palette to actual film frames. No flashing background.
    import palette
    indexed=palette.reduce(seq)
    duration=[10*(round((i+1)*100/15)-round(i*100/15)) for i in range(len(seq))]
    indexed[0].save(path,save_all=True,append_images=indexed[1:],duration=duration,loop=0,optimize=False,disposal=1)
def gait(options,unit):
    options.out.mkdir(exist_ok=True,parents=True)
    # A complete two-step floor period loops with the feet.
    snapshots={i:compose(options,unit,i,i-55).resize((640,640),R.LANCZOS) for i in range(55,75)}
    gif(options.out,unit,snapshots,'Gait',range(55,75))
def jaw(options,unit):
    options.out.mkdir(exist_ok=True,parents=True)
    frames=range(165,218)
    snapshots={i:compose(options,unit,i,0).resize((640,640),R.LANCZOS) for i in frames}
    gif(options.out,unit,snapshots,'Jaw-cycle',frames)
def deliver(options,unit):
    assert all((options.cache/unit/('%03d.png'%f)).is_file() for f in FRAMES)
    out=options.out
    out.mkdir(exist_ok=True,parents=True)
    full,cues=schedule()
    master=out/(unit+'-Workshop.mp4')
    wav=options.cache/(unit+'.wav')
    track(wav,unit,options.sounds,len(full),cues)
    command=['ffmpeg','-v','error','-nostdin','-y','-f','rawvideo','-pixel_format','rgb24','-video_size',f'{SIZE}x{SIZE}','-framerate','15','-i','pipe:0',
        '-i',str(wav),'-metadata','title='+unit+' | Workshop study','-metadata','artist=RusMermaid',
        '-c:v','libx264','-threads','2','-preset','slow','-crf','14','-pix_fmt','yuv420p','-movflags','+faststart',
        '-c:a','aac','-b:a','96k',str(master)]
    proc=subprocess.Popen(command,stdin=subprocess.PIPE)
    snapshots={}
    for f,step in full:
        art=compose(options,unit,f,step)
        if f not in snapshots and (55<=f<=74 or 165<=f<=217):
            snapshots[f]=art.resize((640,640),R.LANCZOS)
        proc.stdin.write(art.tobytes())
    proc.stdin.close()
    assert proc.wait()==0
    gait(options,unit)
    gif(out,unit,snapshots,'Jaw-cycle',range(165,218))
    json.dump({'unit':unit,'fps':15,'full':full,'audio':cues,'capture':'standalone rig performance'},(options.cache/(unit+'-edit.json')).open('w'),indent=1)
if __name__=='__main__':
    p=argparse.ArgumentParser()
    for q in ['src','cache','out','sounds']:p.add_argument('--'+q,type=Path,required=q in ['src','cache'])
    p.add_argument('--oidn');p.add_argument('--unit',choices=['Devourer','Copperjaw']);p.add_argument('--test',type=int)
    p.add_argument('--gait',action='store_true')
    p.add_argument('--jaw',action='store_true')
    p.add_argument('--deliver',action='store_true')
    args=p.parse_args()
    for unit in ([args.unit] if args.unit else ['Devourer','Copperjaw']):
        if args.gait:gait(args,unit);continue
        if args.test:proof(args,unit,args.test);continue
        for f in FRAMES:
            if (args.src/unit/('%03d.json'%f)).exists():process(args,unit,f)
        if args.jaw:jaw(args,unit)
        if args.deliver:deliver(args,unit)
