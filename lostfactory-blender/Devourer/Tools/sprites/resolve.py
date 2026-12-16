"""Reduce individual Cycles plates to Heroes III native pixel cels.
Battle and adventure-map palettes come from the machines themselves.
"""
import numpy as np, json, sys
from scipy.ndimage import binary_dilation,maximum_filter,gaussian_filter
from pathlib import Path
from PIL import Image,ImageFilter
from defio import sha,rgba
import swatch,highlights
BW,BH=450,400
PLATE=(166,184)
# The walking rig leans three pixels to the rear in projection. Register the
# middle of the stride at the normal 218 centre line. The same one-pixel
# correction applies to idle, attack, flues, selected outlines and wrecks.
CENTRE=(221,252)
R=Image.Resampling
def smooth(lo,hi,x):
    a=np.clip((x-lo)/(hi-lo),0,1);return a*a*(3-2*a)
def u8(data):return np.uint8(np.clip(np.rint(data),0,255))
def graded(image,up=False,intensity=1.,outline=.46):
    # Keep a thin dark edge on the copper legs. Use the original unsharpened
    # hue to distinguish bronze, gold, clear steel and a viscous charge.
    rgb=np.asarray(image.convert('RGB'),dtype='f')
    alpha=np.asarray(image.getchannel('A'),dtype='f')/255.
    premult=rgb*alpha[...,None]
    blur=gaussian_filter(premult,(.89,.89,0))
    atten=gaussian_filter(alpha,.89)
    blur/=np.maximum(.035,atten[...,None])
    r,g,b=rgb.transpose(2,0,1)
    val=rgb.max(-1)
    copper=smooth(16,52,r-b)*smooth(4,22,r-g)*smooth(2,14,g-b)
    gold=smooth(34,68,r-b)*smooth(16,33,g-b)*(1-smooth(1.5,2.5,(r-g)/(g-b+.01)))
    silver=(1-smooth(12,43,r-b))*smooth(50,123,g)*smooth(61,112,b)
    wet=smooth(-6,20,g-r)*smooth(18,61,g-b)
    dark=1.-smooth(39,125,val)
    mid=smooth(25,89,val)*(1-smooth(185,242,val))
    lum=(rgb@np.array([.288,.60,.112],dtype='f'))
    shade=smooth(12,137,lum)
    sharp=rgb+(rgb-blur)*(.54*intensity)
    lift=(.119*mid*shade + .05*silver)[...,None]*rgb
    # The upgraded rig has no yellow-green material group, pipeline or effect.
    if up:
        lift+=(copper*mid)[...,None]*[1.,-3.,-1.]
        lift+=(gold*mid)[...,None]*[2.,5.,3.]
        lift-=(dark*mid)[...,None]*[3.,1.,.3]
    else:
        lift+=(copper*mid)[...,None]*[5.,2.,-1.]
        lift+=(silver*mid)[...,None]*[5.,6.,9.]
        lift+=wet[...,None]*[-3,7,-5]
    dst=sharp+lift*intensity
    if up:
        # Keep the fine warm contours separable from amber sand. Cool the
        # deepest gun-blued recesses while preserving the broad copper panels.
        low=smooth(11,40,val)*(1-smooth(51,151,val))
        dst+=low[...,None]*[-.8,.4,1.6]
        gilt=smooth(148,255,r)*smooth(70,158,g)*smooth(22,85,r-b)
        dst+=gilt[...,None]*[1.,2.,3.]
    else:
        dst+=dark[...,None]*[5.,7.,7.]
        dst-=wet[...,None]*[4.,8.,1.]
    dst=(dst-7.)*1.025
    dst*=1.-outline*(1.-smooth(.35,.95,alpha))[...,None]
    return u8(dst)
def paint(image,meta,up=False,supersample=None):
    w,h=image.size
    pix=np.asarray(image)
    a=pix[:,:,3].astype('f')
    y,x=np.indices((h,w),dtype='f')
    plate=np.asarray(image.convert('RGB'),dtype='f')
    rgb=graded(image,up, .777 if not up else .819,.544 if up else .467)
    if supersample:
        # Preserve the brightest third of a worked bevel at pixel scale. The
        # sharper response favours gold high points over the dark contact faces.
        hi=np.asarray(supersample,dtype='f').reshape(h,3,w,3,4)
        v=hi.transpose(0,2,1,3,4).reshape(h,w,9,4)
        br=(v[...,:3]@np.array([.28,.61,.11],dtype='f'))*(v[...,3]/255)
        peak=np.take_along_axis(v,np.argsort(br,axis=2)[:,:,-2:,None],axis=2).mean(2)
        r,g,b,opacity=peak.transpose(2,0,1)
        gold=smooth(.58,.79,g/(r+.01))*smooth(22,61,r-b)
        lit=smooth(89,184,g)*smooth(140,238,opacity)*smooth(145,240,a)
        positive=peak[:,:,:3]-rgb
        amt=.255 if up else .145
        hues=np.clip(positive,0,156)
        restoration=amt*hues
        if up:restoration+=gold[...,None]*[3.,6.,3.]
        rgb=u8(rgb+lit[...,None]*restoration)
    # Keep black joints and the dark space in the open mouth. At native
    # resolution black contact points were swallowing much of the worked
    # metal. Recover specular mid-tones before indexing the gold surfaces.
    q=rgb.astype('f')
    value=q@np.array([.29,.6,.11],'f')
    if up:
        stops=[4.,10.,20.,34.,51.,75.,119.,166.,213.,248.,255.]
    else:
        stops=[3.,8.,16.,25.,38.,58.,97.,132.,184.,234.,255.]
    lum=np.interp(value,[0,6,15,26,40,61,98,138,189,232,255],stops)
    # Limit chroma expansion on the orange copper. The raised metal edges
    # should stay warm, with neutral black metal in the spaces between them.
    ratio=np.minimum(1.178,(lum+32)/(value+32))
    temper=lum[...,None]+(q-value[...,None])*ratio[...,None]
    dark=(1-smooth(18,112,value))[...,None]
    if up:
        temper+=dark*[.2,.6,2.]
    else:
        temper+=dark*[0.,.5,3.]
        # Tiny iron tongues at the lid, feet and lantern feel cooler than
        # the glass even if they receive some of its bounce.
        cool=(1-smooth(7,34,q[...,0]-q[...,2]))*smooth(31,99,value)
        temper+=cool[...,None]*[0.,1.,4.]
    rgb=u8(temper)
    surface=a>(45 if up else 62)
    mist=np.zeros_like(surface)
    if meta.get('steam') is not None:
        x0,y0,x1,y1=np.array(meta['steam'])/meta['size']*[w,h,w,h]
        mist=(x>x0-1)&(x<x1+1)&(y>y0-1)&(y<y1+1)
        mist &= (np.ptp(plate,axis=2)<29)&(plate.min(axis=2)>106)&(a<218)
        pattern=np.array([[1,9,3,11],[13,5,15,7],[4,12,2,10],[16,8,14,6]],'f')
        weight=pattern[np.int32(y)%4,np.int32(x)%4]
        vapor=a>37+weight*7
        surface=np.where(mist,vapor,surface)
        tone=86+np.minimum(146,a*.647)
        # Steam is grey with a warm glint, never green or tinted by the boiler.
        rgb[mist]=u8(tone[mist,None]*[1.008,.986,.977]+np.clip(plate[mist]-203.,-12.,11.)*.145)
    # One-pixel shoulder around the amber light, graded by actual exposure.
    cx,cy=np.asarray(meta['lamp'])/meta['size']*[w,h]
    x0,y0,x1,y1=np.asarray(meta['light_bounds'])/meta['size']*[w,h,w,h]
    dx=(x+.5-cx)/max(1.,(x1-x0)*.57);dy=(y+.5-cy)/max(1.,(y1-y0)*.53)
    r=dx**2+dy**2
    light=np.clip(meta['watts']/71.,0.,1.06)
    amber=np.exp(-r*.72)*light
    rgb=u8(rgb+(255.-rgb)*amber[...,None]*[.82,.31,.035])
    rim=(r<1.06)&~surface&(a>12)&(light>.5)
    rgb[rim]=u8(amber[rim,None]*[161.,88.,17.]+[92.,38.,9.])
    surface|=rim
    art=surface & ~mist
    return rgb,surface,art,mist
def getplate(root,unit,f):
    stem=root/unit/('%03d'%f)
    m=json.loads(stem.with_suffix('.json').read_text())
    assert m['camera']=='Battle' and m['unit']==unit and m['frame']==f
    if (root/'Press.json').is_file():
        sh=Image.open(stem.with_suffix('.shadow.png'))
        assert sh.mode=='L' and sh.size==(1664,1664) and sh.getbbox()==tuple(m['shadow_rendered'])
        assert sha(sh.tobytes())==m['shadow_hash'] and sh.getbbox()[1]>0
        return None,sh,m
    path=stem.with_suffix('.png')
    assert m['rgba_sha256']==sha(path.read_bytes()),path
    im=Image.open(path)
    assert im.mode=='RGBA' and im.size==(1664,1664) and tuple(m['rendered'])==im.getbbox()
    x,y,r,b=m['rendered'];assert min(x,y,1664-r,1664-b)>7
    sh=Image.open(stem.with_suffix('.shadow.png'))
    assert sh.mode=='L' and sh.size==im.size and sh.getbbox()==tuple(m['shadow_rendered'])
    assert sha(sh.tobytes())==m['shadow_hash'] and sh.getbbox()[1]>0
    return im,sh,m
def part(root,unit,f,mapdir=None,mirror=False,attack=False):
    im,sh,m=getplate(root,unit,f)
    onmap=mapdir is not None
    if onmap:
        spath=mapdir/unit/('%03d.png'%f)
        sh=Image.open(spath)
        entry=json.loads((mapdir/unit/'shadows.json').read_text())[str(f)]
        assert sha(sh.tobytes())==entry['shadow_hash']
        size=(96,64);wh=(92,99);pivot=(48,57)
    else:
        size=(BW,BH);wh=PLATE;pivot=CENTRE
    if im is None:
        import printkit
        fg,large,masks=printkit.picture(root,unit,f,onmap,wh)
    else:
        fg=im.resize(wh,R.LANCZOS)
        large=im.resize((3*wh[0],3*wh[1]),R.LANCZOS)
        masks=swatch.cover(root,unit,f,m,wh)
    ground=sh.resize(wh,R.LANCZOS)
    if mirror:
        # Preserve the leftward ground shadow for left-facing map art.
        imap=ground.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
        if not attack:ground=imap
    x,y=np.rint(np.asarray(pivot)-np.asarray(wh)*np.array(m['ground'])/m['size']).astype('i4')
    rgb,body,art,mist=paint(fg,m,unit=='Copperjaw',large)
    rgb=highlights.relief(rgb,masks,large,art,unit=='Copperjaw')
    eyes=highlights.glass(rgb,art,body,fg,root,unit,f,m)
    gilt,bronze=swatch.match(rgb,masks,body,unit=='Copperjaw')
    if mirror:
        rgb,body,art,mist=(q[:,::-1] for q in (rgb,body,art,mist))
    mask=np.asarray(ground.filter(ImageFilter.GaussianBlur(.42 if onmap else .66)))
    indices=np.where(mask>145,4,np.where(mask>45,1,0)).astype('u1')
    if not onmap:
        border=binary_dilation(art)&~body
        indices[border]=np.take([5,7,7,6,6],indices[border])
    if onmap:
        # The original map object is 96x64 and has a 3x2 VVV/VAV tile mask.
        # Its feet belong on the lower centre tile, not the bottom corner.
        l,t,r,b=Image.fromarray(np.uint8(body)).getbbox()
        if y+b>size[1]:y=size[1]-b
        if y+t<0:y=-t
    maskout=np.zeros(size[::-1],dtype='u1')
    canvas=np.zeros_like(maskout,dtype=bool)
    L,T=max(x,0),max(y,0);R1,B1=min(x+wh[0],size[0]),min(y+wh[1],size[1])
    crop=np.s_[T-y:B1-y,L-x:R1-x]
    assert body[crop].sum()==body.sum()
    canvas[T:B1,L:R1]=body[crop]
    maskout[T:B1,L:R1]=indices[crop]
    l,t,r,b=Image.fromarray(np.uint8(art)).getbbox()
    solid=list(map(int,(x+l,y+t,x+r,y+b)))
    area=int(body.sum())
    stats=dict(frame=f,plate=m['rgba_sha256'],projection=entry['shadow_hash'] if onmap else m['shadow_hash'],
               bounds=solid,pixels=area,gold_pixels=gilt,copper_pixels=bronze,eyes=eyes,steam=int((mist&body).sum()),light_W=round(m['watts'],3),
               lamp=list(np.round(np.array(m['lamp'])/m['size']*wh+[x,y],3)))
    palette=rgb[body].copy()
    if 25<=f<=45 and not onmap:
        import jet
        palette=jet.apply(root,unit,f,palette,canvas,maskout,stats,CENTRE)
    return palette,maskout,canvas,stats
def opencel(rgb,mask,body):
    pal=np.array([0,64,64,128,128,0,127,63],dtype='u1')
    pix=np.zeros((*mask.shape,4),dtype='u1');pix[:,:,3]=pal[mask];pix[body,:3]=rgb;pix[body,3]=255
    return Image.fromarray(pix)
