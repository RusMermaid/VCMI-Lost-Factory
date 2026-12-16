"""Composite Cycles RGBA passes. Originals untouched. Supply OIDN's executable with --oidn.
No reference image, sampled paper, sky or third-party texture is used here.
"""
from pathlib import Path
from PIL import Image,ImageFilter
import numpy as np, argparse,tempfile,subprocess,json,hashlib,math,os
def clip(a):return np.clip(a,0.,1.)
def byte(a):return np.uint8(np.rint(np.clip(a,0,255)))
def smooth(a,b,x):
    u=clip((x-a)/(b-a));return u*u*(3-2*u)
def denoise(src,oidn,threads=1):
    # IEC sRGB. Neural filter handles the render noise only, with edge preservation
    # and part of the original unscrubbed surface retained in the following pass.
    with tempfile.TemporaryDirectory() as t:
        i=Path(t)/'raw.pfm';o=Path(t)/'filtered.pfm';h,w=src.shape[:2]
        with i.open('wb') as f:
            f.write(('PF\n%d %d\n-1.0\n'%(w,h)).encode('ascii'))
            np.asarray(src[::-1]/255,dtype='<f4').tofile(f)
        result=subprocess.run([oidn,'--device','cpu','--threads',str(threads),'--quality','high',
             '--ldr',i,'--srgb','-o',o],check=True,capture_output=True)
        with o.open('rb') as f:
            assert f.readline().strip()==b'PF'
            assert list(map(int,f.readline().split()))==[w,h]
            assert float(f.readline())<0
            a=np.fromfile(f,dtype='<f4').reshape(h,w,3)[::-1].copy()
        return np.clip(a*255,0,255)
def prefilter(base,weight=.66):
    """A small joint colour and distance filter for low-sample motion passes."""
    median=np.asarray(Image.fromarray(byte(base)).filter(ImageFilter.MedianFilter(3)),dtype='f')
    t=weight*smooth(22,73,np.abs(median-base).mean(2,keepdims=True))
    center=base+t*(median-base)
    mean=base.copy()
    totals=np.ones((*base.shape[:2],1),dtype='f')
    for y in (-1,0,1):
        for x in (-1,0,1):
            if not x and not y:continue
            sample=np.roll(base,(y,x),axis=(0,1))
            distance=np.abs(base-sample).mean(axis=2,keepdims=True)
            w=(1-smooth(3,48,distance))/(1+x*x+y*y)
            mean+=w*sample
            totals+=w
    return center+.70*(1.-t)*(mean/totals-base)
def image(src,dst,oidn,portion=.55):
    if not dst.exists():
        rgba=Image.open(src).convert('RGBA')
        pix=np.asarray(rgba,dtype='f')
        a=pix[:,:,3:4]/255
        color=pix[:,:,:3]
        # Avoid a dark contour where the render touches transparency.
        pre=color*a+54*(1-a)
        if oidn:
            # Kill sparse hot pixels before denoising. Keep detail from the
            # resolvable metal pattern at frequencies below the ray noise.
            median=np.asarray(Image.fromarray(byte(pre)).filter(ImageFilter.MedianFilter(3)),dtype='f')
            spikes=smooth(61,158,np.abs(median-pre).mean(2,keepdims=True))
            filtered=denoise(pre+.48*spikes*(median-pre),oidn)
            strength=smooth(.54,.989,a)
            color+=strength*((filtered-pre)+(1.-portion)*np.clip(pre-filtered,-35,35))
        rgb=Image.fromarray(byte(color))
        rgb=rgb.filter(ImageFilter.UnsharpMask(1.04,21,4))
        rgb.putalpha(rgba.getchannel('A'))
        dst.parent.mkdir(exist_ok=True,parents=True)
        rgb.save(dst,compress_level=4)
    return Image.open(dst).convert('RGBA')
def haze(h,w):
    # Compact irregular grey studio light on black, at a consistent angle.
    rng=np.random.default_rng(113954)
    y,x=np.ogrid[0:h,0:w];x=x.astype('f')/w;y=y.astype('f')/h
    def field(a,b):
        return np.asarray(Image.fromarray(rng.standard_normal((a,b),dtype='f')).resize((w,h),Image.Resampling.BICUBIC))
    low=field(5,6);medium=field(17,18)
    cloud=low*.41+medium*.37+field(32,37)*.19+field(75,90)*.12+field(209,216)*.087
    sx=x-.488+(y-.486)*.24
    r=(sx/.397)**2+((y-.479)/.342)**2
    mask=smooth(1.43,.146,r+cloud*.192)
    mid=mask*(.685+.16*cloud)+.13*np.exp(-2.5*r)
    haze=clip(mid)*(.85+.17*smooth(.23,.53,y))
    v=79*haze
    # A narrow pool of light and a long, dim falloff below the machined feet.
    floor=np.exp(-((x-.48)/.33)**4-((y-.816)/.097)**2)
    v+=floor*(15+4*medium)
    v+=rng.standard_normal(size=(h,w),dtype='f')*smooth(0,20,v)*.68
    return v[...,None]*np.array([.985,.995,1.018],'f')
def bloom(rgb,alpha,cx,cy,diameter,watts):
    h,w=alpha.shape
    y,x=np.ogrid[:h,:w]
    r2=((x.astype('f')-cx)/diameter)**2+((y.astype('f')-cy)/diameter)**2
    # Restrained, elliptical halation next to amber mica only. The lamp in the
    # model is a real point emitter. No large flare or wash across the body.
    source=(watts/71.)**.5
    halo=source*(.172*np.exp(-r2/1.21)+.076*np.exp(-r2/4.48))*(1-.69*alpha)
    rgb+=(255-rgb)*halo[...,None]*np.array([1.,.474,.108],'f')
    return rgb
def plate(file,cache,out,oidn,edge=0,thumbnail=0):
    info=json.loads(file.with_suffix('.json').read_text())
    u=info['unit'];view=info['camera']
    assert info['rgba_sha256']==hashlib.sha256(file.read_bytes()).hexdigest()
    subject=image(file,cache/view/u/file.name,oidn, .842 if info['samples']>80 else .901)
    w,h=subject.size
    mask=subject.getchannel('A')
    l,t,r,b=mask.point(lambda q:255 if q>=17 else 0).getbbox()
    shift=(round((w-l-r)*.5),round((h-t-b)*.5))
    assert min(l+shift[0],t+shift[1],w-r-shift[0],h-b-shift[1])>w*.02
    def position(im):
        p=Image.new(im.mode,im.size,0);p.paste(im,shift);return p
    # Present the real render at native resolution, centred to visible silhouette.
    a=np.asarray(position(mask),dtype='f')/255
    clean=position(subject)
    fg=np.asarray(clean.convert('RGB'),dtype='f')
    sh=position(Image.open(file.with_suffix('.shadow.png')))
    base=haze(h,w)
    soft=np.asarray(sh.filter(ImageFilter.GaussianBlur(w*.019)),dtype='f')/255
    contact=np.asarray(sh.filter(ImageFilter.GaussianBlur(w*.0028)),dtype='f')/255
    base*=clip(1-.42*soft-.38*contact)[...,None]
    rgb=base+(fg-base)*a[...,None]
    xx,yy=info['lamp'];ll,tt,rr,bb=info['light_bounds']
    if info['watts']>1:
        l,t=max(0,int(ll+shift[0])),max(0,int(tt+shift[1]))
        r,b=min(w,int(rr+shift[0])+1),min(h,int(bb+shift[1])+1)
        patch=fg[t:b,l:r]
        if patch.size:
            active=smooth(241,254,patch[...,0])*smooth(152,196,patch[...,1])
            strength=(active*smooth(6,43,patch[...,0]-patch[...,2])*a[t:b,l:r]).mean()
            v=smooth(.011,.118,strength)
            if v>0:
                rgb=bloom(rgb,a,xx+shift[0],yy+shift[1],max(8,rr-ll),info['watts']*v*v)
    result=Image.fromarray(byte(rgb))
    # Fine detail only. Metal edge profile originates in actual mesh bevels.
    result=result.filter(ImageFilter.UnsharpMask(.76,17,5))
    out.mkdir(exist_ok=True,parents=True)
    name=u+'-'+view
    path=out/(name+'.png');result.save(path,compress_level=5)
    clean.save(out/(name+'-RGBA.png'),compress_level=5)
    if thumbnail:
        result.resize((thumbnail,thumbnail),Image.Resampling.LANCZOS).save(cache/(name+'.png'))
    print(name,w,h,shift,hashlib.sha256(path.read_bytes()).hexdigest(),flush=True)
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('root',type=Path);p.add_argument('cache',type=Path);p.add_argument('out',type=Path)
    p.add_argument('--oidn');p.add_argument('--thumb',type=int,default=0)
    a=p.parse_args()
    for f in sorted(a.root.glob('*/*/001.png')):
        if f.parents[1].name in ('Face','Portrait') or not f.with_suffix('.json').exists():continue
        if not f.with_suffix('.shadow.png').exists():continue
        if json.loads(f.with_suffix('.json').read_text())['camera']!=f.parents[1].name:continue
        if not (a.out/(f.parent.name+'-'+f.parents[1].name+'-RGBA.png')).exists():
            plate(f,a.cache,a.out,a.oidn,thumbnail=a.thumb)
