"""Abraded metal at two scales. Original, generated and periodic in X and Y.
Red carries the fine burnishing grain, green the variable oil beneath a dried
oxide skin, and blue the cut-throughs. Every groove has a small displaced lip.
"""
from pathlib import Path
import numpy as np,sys,hashlib
from scipy.ndimage import map_coordinates,gaussian_filter
from PIL import Image
def clamp(a):return a.clip(0,1)
def ease(x):
    t=clamp(x);return t*t*(3.-2.*t)
def norm(a):return (a-a.mean())/max(1e-7,a.std())
def stock(path,seed=474817,n=2048):
    rng=np.random.default_rng(seed)
    xy=np.indices((n,n),dtype='f')/n
    def field(k,m=None):
        lattice=rng.standard_normal((k,m or k),dtype='f')
        return norm(map_coordinates(lattice,xy*np.array(lattice.shape,'f')[:,None,None],order=3,mode='grid-wrap'))
    def smooth(a,s):return gaussian_filter(a,s,mode='wrap')
    # Build curved groups of polishing marks with split ends. Store two populations.
    def scrape(number,heavier):
        p=np.zeros((n,n),'f')
        for i in range(number):
            x,y=rng.integers(0,n,2)
            theta=rng.uniform(0,2*np.pi) if heavier else rng.normal(0,.14)
            length=12+(165 if heavier else 102)*rng.random()**1.8
            radius=rng.uniform(1.71,3.93) if heavier else rng.uniform(.5,1.38)
            bend=length*.076*rng.normal()
            sz=rng.uniform(.616,1.11)
            pitch=rng.uniform(1.25,2.4) if heavier else rng.uniform(1,4.91)
            for k in range(rng.integers(2,6) if heavier else rng.integers(1,4)):
                t=theta+rng.normal()*rng.uniform(.001,.029)
                a,b=np.cos(t),np.sin(t)
                h=rng.uniform(.54,1.08)*length
                w=radius*rng.uniform(.55,1.18)
                X=int(abs(h*a)+abs(bend)+3*w+1);Y=int(abs(h*b)+abs(bend)+3*w+1)
                v,u=np.ogrid[-Y:Y+1,-X:X+1];u=u.astype('f');v=v.astype('f')
                f=(u*a+v*b)/h;r=v*a-b*u-bend*f*f
                r+=.094*np.sin(u*.162+v*.123)*w
                w*=1-.61*ease(abs(f))
                line=ease((1.18-abs(r)/w)*1.51)*ease((1.-abs(f))*5)
                factor=0 if k==0 else rng.normal(.7,.22)
                dx=x+factor*(a*length*rng.normal()*.179-b*k*pitch*radius)
                dy=y+factor*(b*length*rng.normal()*.179+a*k*pitch*radius)
                Yidx,Xidx=(v.astype(int)+round(dy))%n,(u.astype(int)+round(dx))%n
                p[Yidx,Xidx]=np.maximum(p[Yidx,Xidx],line*sz*(1. if k==0 else rng.uniform(.46,.98)))
        return p
    scuffs=scrape(150,True);brushed=scrape(412,False)
    big=field(8);med=field(19);fine=field(91)
    micro=field(597);chips=field(252)
    grain=.47*field(810,16)+.37*field(416,33)+.23*field(893,91)
    swirls=field(58,6)
    field1=field(32,14)
    var=med*.42+big*.31+fine*.26+chips*.21+micro*.219
    islands=ease((var-.36)*4.8);small=ease((chips+micro*.674-1.355)*1.9)
    ring=abs(smooth(islands,5)-smooth(islands,1.11))*2.6
    metal=.483+grain*.127+field1*.033-.11*small-.129*scuffs-.081*brushed
    metal-=ring*.12*ease(.32+med)
    metal+=.102*smooth(scuffs,2.39)+.062*islands
    soot=.39+.075*swirls+.086*big+.086*fine+.103*small+.141*islands+.056*grain+.104*ring
    scratches=scuffs*clamp(.64+.337*chips+.276*micro+.084*med)+brushed*.549
    scratches+=.465*small*ease(var+.14)*ease(med+.041)
    tile=Image.fromarray(np.uint8(np.rint(clamp(np.stack([metal,soot,scratches],2))*255)))
    tile.save(path,compress_level=7)
    print(path,hashlib.sha256(path.read_bytes()).hexdigest())
if __name__=='__main__':
    out=Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).resolve().parents[1]/'textures'
    out.mkdir(exist_ok=True,parents=True)
    stock(out/'Planished-metal.png')
