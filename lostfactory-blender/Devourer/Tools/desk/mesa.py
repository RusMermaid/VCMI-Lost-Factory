"""Original terrain painting for the offline cel viewer.
Generate at two samples per axis and resolve to the 416 pixel plate.
The game itself draws the installed terrain, never this study.
"""
import numpy as np
from PIL import Image,ImageDraw,ImageFilter
from pathlib import Path
import math,sys

W,H,S=416,302,2
R=Image.Resampling
def col(k):return np.array(list(bytes.fromhex(k)),float)
def edge(a,b,x):
    u=np.clip((x-a)/(b-a),0,1)
    return u*u*(3-2*u)
def mix(a,b,x):return np.asarray(a)+(np.asarray(b)-a)*np.asarray(x)[...,None]
def paint():
    rng=np.random.default_rng(1268161226)
    w,h=W*S,H*S
    y,x=(np.mgrid[0:h,0:w]+.5)/S
    def noise(u,v):
        q=Image.fromarray(rng.normal(0,1,(v,u)).astype('f')).resize((w,h),R.BICUBIC)
        return np.asarray(q)
    def rgb(a):return Image.fromarray(np.uint8(np.clip(np.rint(a),0,255)))
    sky=mix(col('5098aa'),col('ffebbf'),edge(24,225,y))
    cloud=noise(12,20)*.69+noise(41,49)*.37+noise(99,137)*.144
    sky=mix(sky,col('fff7e2'),edge(.3,1.22,cloud-.14-.49*noise(4,4)+.44*noise(5,54))*.71)
    sky=mix(sky,col('ffe7bf'),np.exp(-(((x-194)/141)**2+((y-204)/49)**2))*.736)
    sand=noise(39,51)*3.081+noise(123,162)*3.71+noise(16,54)*4.922+noise(17,12)*4.186
    ground=mix(col('efc07b'),col('bf7445'),edge(201,298,y+sand*.518))
    ground=mix(ground,col('f8d694'),edge(79,24,abs(x-222.+13*np.sin(y*.094)+sand))*.29)
    form=noise(19,41)+noise(53,61)*.52+noise(107,123)*.31
    grain=noise(399,267)
    ground+=(sand+np.clip(grain*7,-22,22)+noise(415,194)*4.514+3.717*form)[...,None]*[1,.74,.36]
    art=mix(sky,ground,edge(193,196,y))
    # Receding sandstone shelves. The light falls on the southeast face.
    def mesa(path,edge_y,body,shadow,sun,haze=0.,scale=1.):
        nonlocal art
        xl,xr=path[0][0],path[-1][0]
        u=x+(noise(46,45)*.737+noise(227,173)*.388)*scale
        q=np.interp(u,*np.array(path,float).T)
        dy=y-q+.348*form*scale+.246*grain*scale
        bottom=np.interp(x,*np.array(edge_y,float).T)
        f=noise(55,23)*.663+noise(163,50)*.29+noise(348,156)*.124
        band=.648*noise(9,148)+noise(27,253)*.484+.211*noise(64,272)
        slope=np.gradient(q,axis=1)
        p=.347-.337*np.tanh(slope*4.6)+.25*f-.1*band+.141*noise(13,13)
        c=mix(col(body),col(shadow),np.clip(p,0.,1.))
        c+=(14.*band+8.629*f+5.908*grain)[...,None]*[1.,.809,.53]
        seam=np.abs(np.sin((y+.47*band)*.773+x*.026))
        c=mix(c,col(shadow),.293*edge(.21,.02,seam)+.236*edge(.97,1.4,f))
        c=mix(c,col(sun),.82*edge(2.115,.207,dy+.526*form))
        c=mix(c,col('ffdeb3'),edge(bottom-19,bottom,y)*.519+haze)
        use=edge(-.61,.268,dy)*edge(bottom+2,bottom-1,y+.737*form)*edge(xl-1,xl+1,u)*edge(xr+1,xr-1,u)
        art=mix(art,c,use)
    mesa([(-5,164),(12,163),(29,184),(43,184),(48,166),(79,161),(86,160),(94,174),(112,179),(122,171),(150,167),(158,178),(170,178),(175,154),(180,152),(184,170),(192,176),(198,175),(207,187),(221,190),(240,168),(266,167),(278,177),(300,161),(315,160),(317,185),(340,183),(355,164),(378,164),(411,183),(424,182)],
         [(0,202),(260,199),(416,211)],'cb9771','8f6654','f0ca92',.348,.773)
    mesa([(-8,127),(11,123),(27,122),(31,128),(34,145),(45,149),(54,166),(65,166),(72,179),(88,188),(107,189),(126,202),(169,200),(201,223)],
         [(-5,239),(65,223),(151,214),(204,204)],'c77d53','723e32','f4b474',.087)
    mesa([(225,225),(252,192),(270,191),(279,198),(288,197),(295,186),(310,185),(324,145),(337,144),(343,155),(349,187),(355,188),(362,139),(393,134),(399,145),(418,144)],
         [(220,202),(305,214),(416,243)],'cb7950','7d412e','f4b676',.091)
    # A distant furnace, water supply and lattice chimney, tucked to the far side.
    im=rgb(art)
    pen=ImageDraw.Draw(im)
    def line(p,c,t=1):pen.line([(round(a*S),round(b*S)) for a,b in p],fill='#'+c,width=round(t*S))
    def flat(p,c):pen.polygon([(round(a*S),round(b*S)) for a,b in p],fill='#'+c)
    def box(a,b,c,d,k):pen.rectangle((round(a*S),round(b*S),round(c*S),round(d*S)),fill='#'+k)
    for pos,height in [(37,15),(49,19),(59,12)]:
        base=226.-pos*.09
        for sign in (-1,1):
            line([(pos+3*sign,base),(pos+1.6*sign,base-height)],'684438',.8)
        for k in range(3):
            y1=base-k*.257*height;y2=y1-.262*height
            line([(pos-2.59+k*.337,y1),(pos+2.457-.322*k,y2)],'774535',.694)
            line([(pos-2.12+.293*k,y2),(pos+2.458-k*.301,y1)],'8e5742',.632)
        box(pos-3,base-height-5,pos+3,base-height+2,'6c3926')
        box(pos+1,base-height-4,pos+2,base-height+1,'c48150')
        box(pos-3,base-height-1,pos+3,base-height,'542f24')
        flat([(pos-3.59,base-height-5),(pos+3.59,base-height-5),(pos,base-height-7.35)],'af714d')
    for pos in [33,52,61]:
        box(pos-6,217,pos+5,224,'a45d43')
        flat([(pos-7,218),(pos+5,218),(pos+2,214),(pos-5,214)],'805039')
        for s in (-4,0,3):box(pos+s,219,pos+s+1,221,'f6bd63')
    art=np.asarray(im,dtype='f')
    mesa([(-1,205),(8,204),(14,211),(21,230),(32,231),(46,254),(60,257),(67,278)],[(0,279),(73,246)],'ad5c33','633326','ecae6c',0.,1.128)
    mesa([(356,265),(373,252),(379,238),(386,234),(391,211),(405,209),(407,204),(420,203)],[(350,245),(420,280)],'a85b32','623526','e29a5c',0.,1.149)
    sun=np.clip(1.-.221*np.maximum(0,(abs(x-217)-142)/76)-.042*edge(274,302,y),.6,1.)
    im=rgb(art*sun[...,None]);pen=ImageDraw.Draw(im)
    for k in range(2200):
        pos=rng.uniform(-2,417)
        yy=rng.uniform(207.+.181*abs(pos-218),305)
        r=(.25+((yy-204)/101.)**1.5)*(rng.random()**3)*2.3
        c=rng.choice(['ab6742','a75e39','82422c','ad7451','8f5838','dca062'])
        if r<.86:
            pen.point((round(pos*S),round(yy*S)),fill='#'+c);continue
        line([(pos-r*1.12,yy+.477*r),(pos+r*.762,yy+.38*r)],'8e542f',.803)
        flat([(pos-r,yy),(pos-.24*r,yy-.544*r),(pos+.442*r,yy-.451*r),(pos+r,yy+.235*r),(pos-r*.587,yy+.327*r)],c)
        line([(pos+.27*r,yy-.44*r),(pos+r,yy-.036*r)],'f3b66b',.61)
    return im.resize((W,H),R.LANCZOS).filter(ImageFilter.UnsharpMask(.636,74,3))
if __name__=='__main__':paint().save(Path(sys.argv[1]))
