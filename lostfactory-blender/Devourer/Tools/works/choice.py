"""An original, indexed 800 x 600 town hall for the private Factory overlay.

The player tint occupies palette slots 224..255. CHallInterface supplies all
18 live building boxes, titles, marks, resource strip, status and exit button.
No original client or Factory artwork is sampled in this asset generator.
"""
from pathlib import Path
from PIL import Image,ImageDraw
import numpy as np
from scipy.ndimage import gaussian_filter, map_coordinates

def u8(a):
    return np.uint8(np.clip(a+.5,0,255))
def slots():
    for row,count in enumerate([4,3,3,4,4]):
        for k in range(count):
            yield 400-count*77-(count-1)*20+194*k,35+row*104

def shade(shape,rng):
    h,w=shape
    y,x=np.indices(shape,dtype='f')
    def texture(size):
        sh=(round(h/size)+5,round(w/size)+5)
        a=rng.standard_normal(sh).astype('f')
        return map_coordinates(a,[y/size+2,x/size+2],order=3)
    fine,brush,hair,scar,knots,grain,warp=[texture(k)for k in (1,1.96,4,9,18,36,71)]
    # Soft light on pressed leather, with an overlaid lengthwise drag.
    short=map_coordinates(hair*1.07+knots*.59,[y*.45,(x-y*.52+warp*3+brush*.2+scar*.63)],order=1,mode='reflect')
    laid=map_coordinates(brush,[y*.38+knots*2.75,x-y*.46+warp*4],order=1,mode='reflect')
    light=np.exp(-((x-407)**2/482**2+(y-110)**2/407**2))
    field=warp*.394+.52*grain+.50*knots+.49*scar+.43*hair+.69*short+.36*laid+.35*brush+.31*fine
    pores=1.62*brush+1.91*fine+hair*.82+1.73*laid
    q=light*(1.32+.19*short)+field*.306
    dz=np.gradient(q)[1]*5.2+np.gradient(q)[0]*3.5
    scratch=np.maximum(0,.17-abs(short*.72+laid*.17+scar*.26))
    ink=9.9*q+q*q*2.43+pores+dz+scratch*18.
    bed=np.array([26,13,6],dtype='f')+ink[...,None]*[1,.696,.427]
    # Long creases are easiest to see between the rows.
    r=np.random.default_rng(73229)
    for j in range(93):
        a=r.integers(2,797);b=r.integers(27,547)
        l=r.integers(9,72);dr=r.uniform(.35,1.65)*(1 if j%4 else -1)
        t=np.arange(l,dtype='f')
        y1=np.int32(b+t)
        x1=np.int32(a+t*dr+np.cumsum(r.normal(0,.45,l)))
        keep=(x1>=0)&(x1<800)&(y1<549)
        x2=x1[keep];y2=y1[keep]
        bed[y2,x2,:]+=np.sin(t[keep]*np.pi/l)[:,None]*r.uniform(-8,12)*[1,.81,.36]
    return bed,field,pores

def stamp():
    """Double-ended cast brass head, nested bevel, inset pin and oblique light.
    Local coordinates x=0..39 fit between the two untouched 154-pixel boxes.
    """
    k=6
    t=Image.new('RGBA',(40*k,38*k));d=ImageDraw.Draw(t)
    def pts(coords):return [(round(k*x),round(k*y))for x,y in coords]
    def fill(coords,c):d.polygon(pts(coords),fill=c)
    def path(coords,c,w):d.line(pts(coords),fill=c,width=round(k*w),joint='curve')
    def rosette(r,c,y=18):d.ellipse(pts([(20-r,y-r),(20+r,y+r)]),fill=c)
    def mirror(p):return [(40-x,y)for x,y in p]
    # For a direct, readable choice glyph keep negative space around the heads.
    half=[(2,18),(13.38,6.7),(13.38,14.35),(20,14.35),(20,21.65),(13.38,21.65),(13.38,29.3)]
    for v in [half,mirror(half)]:
        fill([(x+.26,y+2.07)for x,y in v],'#100907')
        path([(x+.26,y+2.07)for x,y in v+[v[0]]],'#0d0705',2.94)
        path(v+[v[0]],'#140b05',2.72)
    fill([(11,14),(29,14),(29,22),(11,22)],'#8c4710')
    for p,h1,h2 in [(half,'#fff3ab','#f6d776'),(mirror(half),'#fff3ad','#a76b27')]:
        a,b,c,e,f,g,h=p
        inside=(6.06 if p==half else 33.94,18)
        inner=(11.37 if p==half else 28.63,18)
        fill(p,'#c38425')
        fill([a,b,inner,inside],h1)
        fill([a,h,inner,inside],'#964710')
        fill([b,c,g,h,inner],h2)
        fill([inside,inner,e,f,inner],'#df9722')
        path([b,a],'#ffdf7b',1.20)
        path([a,h],'#f3bc42',1.04)
        path([b,c],'#966020',.97)
        path([g,h],'#784118',1.03)
        path([a,(10 if p==half else 30,18)],'#ffc34a',1.21)
    fill([(12,14.35),(28,14.35),(29.6,18),(10.4,18)],'#ebaf39')
    fill([(10.4,18),(29.6,18),(28,21.65),(12,21.65)],'#9f5918')
    path([(13,14.75),(27,14.75)],'#fff1aa',1.06)
    path([(11.3,17.3),(28.7,17.3)],'#ffce54',1.86)
    path([(13,21.24),(27,21.24)],'#e89024',.73)
    rosette(5.48,'#28170c',18.37)
    rosette(4.48,'#fff7b6')
    rosette(4.18,'#c07e22',18.52)
    rosette(3.04,'#3e240c')
    rosette(2.35,'#5b2d13')
    rosette(2.13,'#af511e',17.72)
    d.ellipse(pts([(18.39,16.24),(20.51,18.13)]),fill='#ffdf78')
    return t.resize((40,38),Image.Resampling.LANCZOS)

def panel():
    rng=np.random.default_rng(330024)
    bed,field,pores=shade((600,800),rng)
    y,x=np.indices(field.shape)
    # Pressed wells with a dark right lip. The icons themselves begin at +(2,2).
    for a,b in slots():
        xx=x[b-7:b+103,a-12:a+170].copy()-a
        yy=y[b-7:b+103,a-12:a+170].copy()-b
        r=np.maximum(np.maximum(-xx,xx-153),np.maximum(-yy,yy-91))
        z=np.maximum(np.maximum(-xx+4,xx-158),np.maximum(-yy+4,yy-95))
        shadow=.56*np.exp(-(np.clip(z,0,None)/6.6)**2)+.23*np.exp(-(np.clip(r,0,None)/1.8)**2)
        a0=bed[b-7:b+103,a-12:a+170,:]
        a0*=1.-shadow[...,None]
        a0[(r<=-1)&(yy<=72)]=[8,4,2]
        a0[(r<=-1)&(yy>72)]=[44,25,11]
        a0[r==1]=np.array([27,14,5],dtype='f')*.72
        bright=(xx<1)|(yy<1)
        a0[(r==0)&bright]=[218,170,66]
        a0[(r==0)&~bright]=[144,99,33]
        a0[(r==-1)&bright]=[97,64,13]
        a0[(r==-1)&~bright]=[60,39,12]
        a0[(r==0)&(xx%153==0)&(yy%91==0)]=[255,229,146]
    im=Image.fromarray(u8(bed))
    d=ImageDraw.Draw(im)
    def rim(box,n,reverse=False):
        a,b,c,e=box
        sun=['#30200d','#f1cf72','#b88e3d','#65411d','#301909']
        earth=['#251309','#bd8f39','#917231','#503513','#22180e']
        if reverse:earth,sun=sun,earth
        for i in range(n):
            d.line([(a+i,e-i),(a+i,b+i),(c-i,b+i)],fill=sun[i])
            d.line([(c-i,b+i),(c-i,e-i),(a+i,e-i)],fill=earth[i])
    rim((0,0,799,599),4)
    rim((0,0,799,25),4)
    rim((0,552,747,577),4)
    rim((0,574,747,599),4)
    rim((745,552,799,599),4,True)
    # Bookend studs, in the margins outside the buttons.
    for a in (11,787):
        for b in (33,544):
            for q,col in [(4,'#140b04'),(3,'#aa7326'),(2,'#67411a'),(1,'#8d5018')]:
                d.ellipse((a-q,b-q,a+q,b+q),fill=col)
            d.line((a-2,b-1,a-1,b-2),fill='#edd387')
            d.point((a,b),fill='#db9628')
    arrow=stamp()
    im.paste(arrow,(574,478),arrow)
    # Quantise surface tones separately. Keep specular arrow colours and
    # the eight reserved indices out of the player-coloured bank.
    swatch=im.crop((574,478,614,516))
    sample=Image.new('RGB',(800,676));sample.paste(im)
    for i in range(20):
        for j in range(2):sample.paste(swatch,(40*i,600+j*38))
    quant=sample.quantize(colors=216,method=Image.Quantize.MEDIANCUT,dither=Image.Dither.NONE)
    pal=np.array(quant.getpalette()[:648],dtype=np.uint8).reshape(216,3)
    a=(np.asarray(quant)[:600].astype('i')+8)
    side=((y>=4)&(y<=21)&(x>=4)&(x<=795))|((y>=578)&(y<=595)&(x>=4)&(x<=743))
    tone=241+field*4.66+pores*.63+.52*np.sin(.273*x+.543*y)
    a[side]=np.clip(np.rint(tone[side]),227,254)
    blue=np.arange(32)[:,None]
    colors=np.vstack([[[0,255,255]]*8,pal,u8([14,20,42]+blue*[1.29,2.22,4.65])])
    pic=Image.fromarray(np.uint8(a))
    pic.putpalette(colors.reshape(-1))
    assert (a[25:553]<224).all() and a.min()>=8
    return pic

def write(path):
    path=Path(path)
    path.parent.mkdir(parents=True,exist_ok=True)
    pic=panel()
    pic.save(path,optimize=True)
    check=Image.open(path)
    assert check.mode=='P'and check.size==(800,600)
    assert np.array_equal(np.asarray(check),np.asarray(pic))
if __name__=='__main__':
    import sys
    write(sys.argv[1])
