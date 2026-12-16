"""Camera inspection loop. Each view comes from its own Cycles pass.
Preserve the world centre and the same grey card through all 120 angles.
"""
from pathlib import Path
from functools import lru_cache
import argparse,hashlib,subprocess,json
import numpy as np
from PIL import Image, ImageFilter
from studio import clip,byte,bloom,haze,denoise,smooth,prefilter
S=896
@lru_cache
def studio():
    y,x=np.ogrid[:S,:S];x=x.astype('f')/S;y=y.astype('f')/S
    matte=19*np.exp(-((x-.51)/.39)**4-((y-.829)/.129)**4)
    return haze(S,S)+matte[...,None]*np.array([1.,.95,.9],dtype='f')
def validated(f,h):
    assert hashlib.sha256(f.read_bytes()).hexdigest()==h
    return Image.open(f)
def prepare(src,dst,oidn):
    if dst.exists():
        return
    m=json.loads(src.read_text())
    assert m['camera']=='Turntable' and m['size']==S and m['frame']==int(src.stem)
    assert m['angle']==37-3*m['frame'] and m['pose']==1+m['frame']%24
    assert abs(m['height'])<.00001
    image=validated(src.with_suffix('.png'),m['rgba_sha256'])
    shadow=Image.open(src.with_suffix('.shadow.png'))
    assert hashlib.sha256(shadow.tobytes()).hexdigest()==m['shadow_hash']
    l,t,r,b=image.getbbox()
    assert min(l,t,S-r,S-b)>.023*S
    # Perform the noise and outlier pass where a specular would otherwise boil.
    a=image.getchannel('A')
    al=np.asarray(a,dtype='f')[...,None]/255.
    fg=np.asarray(image.convert('RGB'),dtype='f').copy()
    box=np.s_[t-7:b+7,l-7:r+7]
    w=al[box]
    base=fg[box]*w+58*(1-w)
    filtrate=denoise(prefilter(base),oidn)
    fg[box]+=.979*smooth(.47,.973,w)*np.clip(filtrate-base,-149,149)
    rgb=Image.fromarray(byte(fg)).filter(ImageFilter.UnsharpMask(1.,28,5))
    # Restrict alpha smoothing to lifted vapour away from cast metal.
    if m['steam']:
        l,t,r,b=m['steam']
        bb=(max(0,int(l)-3),max(0,int(t)-4),min(S,int(r)+4),min(S,int(b)+3))
        mist=a.crop(bb)
        mask=mist.filter(ImageFilter.MaxFilter(5)).point(lambda v:255 if v<220 else 0)
        sm=ImageFilter.GaussianBlur(.94)
        a.paste(mist.filter(sm),bb,mask)
        rgb.paste(rgb.crop(bb).filter(sm),bb,mask)
    al=np.asarray(a,dtype='f')/255.
    fg=np.asarray(rgb,dtype='f')
    soft=np.asarray(shadow.filter(ImageFilter.GaussianBlur(S*.019)),dtype='f')/255.
    hard=np.asarray(shadow.filter(ImageFilter.GaussianBlur(S*.00293)),dtype='f')/255.
    bg=studio()*(1-.427*soft-.386*hard)[...,None]
    col=bg+(fg-bg)*al[...,None]
    # Occluded lanterns should not illuminate the case through the chassis.
    x,y=m['lamp'];l,t,r,b=m['light_bounds']
    patch=fg[int(t):int(b)+1,int(l):int(r)+1]
    e=al[int(t):int(b)+1,int(l):int(r)+1]
    strength=(smooth(241,254,patch[...,0])*smooth(153,198,patch[...,1])*smooth(6,43,patch[...,0]-patch[...,2])*e).mean()
    v=smooth(.011,.118,strength)
    if v>0:
        col=bloom(col,al,x,y,max(11,r-l),m['watts']*v*v)
    dst.parent.mkdir(parents=True,exist_ok=True)
    Image.fromarray(byte(col)).save(dst,compress_level=3)
    print(m['unit'],m['frame'],round(float(v),4),dst.stat().st_size,flush=True)
def video(src,dst):
    assert all((src/('%03d.png'%i)).exists() for i in range(120))
    dst.parent.mkdir(parents=True,exist_ok=True)
    subprocess.run(['ffmpeg','-v','error','-nostdin','-y','-framerate','20','-start_number','0','-i',str(src/'%03d.png'),'-frames:v','120',
        '-c:v','libx264','-crf','13','-preset','slow','-pix_fmt','yuv420p','-threads','2','-movflags','+faststart',
        '-metadata','title='+src.name+' | Works turntable','-metadata','comment=Original fan art for RusMermaid',str(dst)],check=True)
    data=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-print_format','json',str(dst)]))['streams'][0]
    assert data['width']==data['height']==S and data['nb_frames']=='120' and float(data['duration'])==6
if __name__=='__main__':
    p=argparse.ArgumentParser()
    for k in ('src','cache','out'):p.add_argument('--'+k,type=Path,required=True)
    p.add_argument('--oidn',required=True)
    p.add_argument('--deliver',action='store_true')
    a=p.parse_args()
    for n in ('Devourer','Copperjaw'):
        for path in sorted((a.src/n).glob('[0-9][0-9][0-9].json')):
            prepare(path,a.cache/n/(path.stem+'.png'),a.oidn)
        if a.deliver:video(a.cache/n,a.out/(n+'-Turntable.mp4'))
