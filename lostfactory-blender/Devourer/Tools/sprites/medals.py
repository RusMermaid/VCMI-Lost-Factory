"""Ability panels. All artwork originates in the two rigs and the original mine immunity model."""
from pathlib import Path
import numpy as np
from PIL import Image,ImageFilter,ImageOps
from scipy.ndimage import gaussian_filter,shift
from resolve import graded,u8
def stock():
    y,x=np.indices((51,51))
    rng=np.random.default_rng(80139)
    grain=rng.normal(size=x.shape)
    welt=np.sin(.61*y+.18*x)*np.sin(.86*x+.12*y)
    rough=.95*(1.1*grain+1.85*gaussian_filter(grain,.85)+6*gaussian_filter(grain,3.8))
    wear=(((x+y)%2)*2-1)*2 + 5.8*rough+3.8*welt
    light=np.exp(-((x-24)**2+(y-21)**2)/410.)
    under=np.exp(-((x-1)**2+(y-12)**2)/510.)
    a=np.array([64,37,21])+(wear+23*light+12*under)[...,None]*[1,.78,.48]
    a[:,0]=a[0,:]=np.array([95,78,56])+wear[:,0,None]
    a[:,-1]=a[-1,:]=np.array([50,32,25])+wear[:,-1,None]*.83
    a[1,1:-1]+=np.array([19,17,12]);a[1:-1,1]+=np.array([16,16,16])
    a[-2,2:-2]*=.55;a[2:-2,-2]*=.52
    return a
def place(art,up):
    image=art.crop(art.getbbox())
    tile=ImageOps.contain(image,(46,46),Image.Resampling.LANCZOS)
    turn=Image.new("RGBA",(51,51))
    turn.paste(tile,((51-tile.width)//2,(51-tile.height)//2-1))
    a=np.asarray(turn.getchannel("A"),dtype='f')/255.
    rgb=graded(turn,up,.97,.16).astype('f')
    shadow=np.clip(.78*gaussian_filter(shift(a,(2.45,2.52)),1.4)+.5*gaussian_filter(a,1.),0,.88)
    b=stock()*(1-shadow[...,None])+np.array([10,6,3])*shadow[...,None]
    base=rgb*a[...,None]+b*(1.-a[...,None])
    return Image.fromarray(u8(base))
def plates(src,out):
    out.mkdir(exist_ok=True,parents=True)
    canvas=Image.new('RGB',(51*3+4,51),(37,23,19))
    for i,(n,k) in enumerate([('Devourer-Bite-170','MawBase'),('Copperjaw-Bite-170','MawGilt'),('MineGuard','MineGuard')]):
        tile=place(Image.open(src/(n+'.png')),i==1)
        canvas.paste(tile,(i*53,0));tile.save(out/(k+'.png'),optimize=True)
    return canvas
if __name__=='__main__':
    import sys
    m=plates(*map(Path,sys.argv[1:3]))
    if len(sys.argv)>3:m.resize((m.width*4,m.height*4),Image.Resampling.NEAREST).save(sys.argv[3])
