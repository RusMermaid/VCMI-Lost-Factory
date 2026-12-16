"""Make the seamless channel maps used by the model. No photographic sources.
R is relief. G is oxide settlement. B is bare metal exposed by scratches.
The two stock sheets have different manufacturing processes. Triple projection
in rest space keeps their frequency independent of the dimensions of a part.
"""
from pathlib import Path
import sys,hashlib
import numpy as np
from scipy.ndimage import map_coordinates,gaussian_filter
from PIL import Image
Size=2048
n=Size
def unit(a):return np.clip(a,0.,1.)
def ease(x):
    t=unit(x)
    return t*t*(3.-2.*t)
def normalized(a):return (a-a.mean())/max(a.std(),.00001)
def smooth(a,s):return gaussian_filter(a,s,mode='wrap')
def supply(path,seed,hammer):
    rng=np.random.default_rng(seed)
    xy=np.indices((n,n),dtype='f')/n
    def field(k,m=None):
        m=m or k
        lattice=rng.standard_normal((k,m),dtype='f')
        return normalized(map_coordinates(lattice,xy*np.array([k,m],'f')[:,None,None],order=3,mode='grid-wrap'))
    def patches(count,spread,mode=0):
        layer=np.zeros((n,n),dtype='f')
        for j in range(count):
            x,y=rng.integers(0,n,2)
            u,v=rng.uniform(.63,1.12,2)*rng.uniform(*spread)
            d=int(1.16*max(u,v)+1)
            b,a=np.ogrid[-d:d+1,-d:d+1];a=a.astype('f');b=b.astype('f')
            angle=rng.uniform(0,6.28)
            k=np.cos(angle);l=np.sin(angle)
            q=np.sqrt(((a*k+b*l)/u)**2+((b*k-a*l)/v)**2)
            if mode==0:
                # Face of a hand tool, depression with a small raised lip.
                patch=-ease((1.01-q)*1.65)+.118*ease((.171-abs(q-.927))*7.)
            elif mode==1:
                # Small sharp pits in an as-cast skin.
                patch=-ease((1.-q)*2.74)+.25*ease((.154-abs(q-.98))*9.)
            else:
                patch=ease((1.15-q)*1.64)
            ys,xs=(b.astype(int)+y)%n,(a.astype(int)+x)%n
            layer[ys,xs]+=rng.uniform(.34,1.)*patch
        return layer
    def scratches(count):
        layer=np.zeros((n,n),dtype='f')
        # Rare groups of short chisel tracks and shallow criss-cross rubs.
        for i in range(count):
            x,y=rng.integers(0,n,2);angle=rng.uniform(-2.5,2.5)
            s,c=np.sin(angle),np.cos(angle)
            length=(rng.random()**2.6)*210+13
            width=rng.uniform(.54,1.78); bend=rng.normal()*1.95
            repeats=rng.choice([1,1,1,2,2,3,5])
            intensity=rng.uniform(.25,.96)
            for j in range(repeats):
                L=length*rng.uniform(.41,1.15)
                direction=rng.uniform(.6,2.7)*j
                x+=rng.normal()*2;y+=rng.normal()*2
                xd,yd=int(abs(c*L)),int(abs(s*L))
                r=int(np.ceil(abs(bend)+width+3+direction))
                b,a=np.ogrid[-yd-r:yd+r+1,-xd-r:xd+r+1];a=a.astype('f');b=b.astype('f')
                u=(c*a+s*b)/L
                t=c*b-s*a-(bend*u*u+direction)+.28*np.sin(.18*u*L)
                q=abs(t)/(width*(.15+unit(1.-u*u)))
                patch=ease((1.44-q)*1.47)*ease((1-abs(u))*6.)
                ys,xs=(b.astype(int)+int(y))%n,(a.astype(int)+int(x))%n
                layer[ys,xs]=np.maximum(layer[ys,xs],intensity*patch)
        return layer
    dark=field(7)
    rub=field(19)
    micro=field(243)
    spot=field(541)
    small=rng.standard_normal((n,n),dtype='f')
    edge=patches(2500 if hammer else 4600,(1.65,7.8),1)
    stain=patches(360,(3,48),2)
    gouge=scratches(105 if hammer else 147)
    if hammer:
        tool=patches(2510,(11,46))
        height=.54+.116*normalized(tool)+.029*field(53)+.022*micro+.014*spot+.011*small
        oxide=.45+.115*dark+.117*rub+.077*field(57)+.052*micro+.05*spot+.024*small
        oxide+=.125*stain-.071*tool
    else:
        waves=field(67,144);grain=field(640,116)
        height=.526+.052*waves+.04*micro+.036*grain+.042*spot+.036*small
        oxide=.46+.089*dark+.100*rub+.057*waves+.088*micro+.061*spot+.047*small+.13*stain
        gouge+=.19*ease((grain-1.23)*1.79)*ease(.38-.29*dark)
    height+=.225*edge-.14*gouge+.062*smooth(gouge,2.)
    oxide-=.211*edge
    gouge*=.85+.26*spot+.22*small
    fields=np.stack([height,oxide,gouge],axis=2)
    image=Image.fromarray(np.uint8(np.rint(unit(fields)*255)))
    image.save(path,compress_level=7)
    print(path,hashlib.sha256(path.read_bytes()).hexdigest(),flush=True)
if __name__=='__main__':
    out=Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).resolve().parents[1]/'textures'
    out.mkdir(parents=True,exist_ok=True)
    supply(out/'Raised-sheet.png',319027,True)
    supply(out/'Sand-casting.png',711245,False)
