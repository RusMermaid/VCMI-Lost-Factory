"""Plate wear. All layers wrap, with no image inputs.
R = copper bloom under thinning lacquer. G = edge of a rubbed patch.
B = islands of hard scale with trailing hammer marks along the draw.
"""
from pathlib import Path
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter,map_coordinates
import sys,hashlib
def saturate(x):return x.clip(0.,1.)
def smooth(x):
    x=saturate(x)
    return x*x*(3.-2.*x)
def layer(seed=322107,n=2048):
    rng=np.random.default_rng(seed)
    xy=np.indices((n,n),dtype='f')/n
    def field(h,w=None):
        z=rng.standard_normal((h,w or h),dtype='f')
        vals=map_coordinates(z,xy*np.array(z.shape,dtype='f')[:,None,None],order=3,mode='grid-wrap')
        return (vals-vals.mean())/(vals.std()+1.e-6)
    def blur(z,s):return gaussian_filter(z,s,mode='wrap')
    # Broad areas retain their original machining, oxidation advances only
    # locally along the grain, with small islands separated from the main patch.
    blade=field(24,13)
    meander=field(5)
    grain=field(224,69)
    pin=field(473)
    form=.92*blade+.39*field(34)+.27*field(79)+.14*field(142)+.085*field(333)+.054*pin
    mark=field(7,11)+.54*field(43,11)+.32*grain+.22*pin
    undercoat=smooth((form+.33*meander-1.31)*6.)
    traces=smooth((form+mark*.44-1.76)*7.)
    trails=smooth((mark-.937)*5.)*smooth((form-.625)*2.4)
    scale=undercoat*(.674+.203*smooth(2*mark))+traces*.213+trails*.313
    scale*=.814+.195*smooth(.24+field(64))
    clean=smooth(.039+(.61-form)*1.82)
    oil=smooth((.81*meander+.51*field(14)+.41*field(34,10)+.11*grain+.06*pin+.43)/2.)
    chip=smooth((.746*form+.81*mark-1.524)*5.7)+.26*scale
    edge=smooth((blur(chip,2.15)-blur(chip,.59))*.94*3.5)
    edge+=smooth((blur(scale,5.6)-blur(scale,.91))*3.25)*.78
    brush=field(357,26)
    edge*=.714+.25*smooth(brush)
    pits=smooth((.72*pin+.67*grain-.97)*3.26)*smooth(.9+form)
    glaze=smooth(.36+.611*clean)*oil
    wear=scale*.824+glaze*.146+pits*.21+edge*.222
    border=edge+.478*pits+.11*brush
    iron=chip*.822+scale*.473+smooth(2.*(grain-.82))*.19
    return np.uint8(np.rint(saturate(np.stack([wear,border,iron],axis=2))*255))
if __name__=='__main__':
    out=Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).resolve().parents[1]/'textures'
    out.mkdir(parents=True,exist_ok=True)
    path=out/'Copper-patina.png'
    image=Image.fromarray(layer())
    image.save(path,compress_level=7)
    print(path,hashlib.sha256(path.read_bytes()).hexdigest())
