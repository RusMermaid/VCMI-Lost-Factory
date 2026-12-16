"""Small painted view past the loading doors, for a 150 × 70 Town Hall tile.

All geometry is from the new 7B assembly scene. The two mesas and the strata
beneath them are drawn at the scale of the slot, with no external images.
"""
from functools import lru_cache
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter
from resolve import smooth, u8

R=Image.Resampling
# Index in the thirty exposures. The carrier has rounded the bottom wheel and
# it still has several steps to travel before it enters the storage magazine.
HALL_POSE=17

def colour(h):
    return np.frombuffer(bytes.fromhex(h),dtype='u1').astype('f')

@lru_cache(maxsize=1)
def mesa():
    scale=4
    w,h=150*scale,70*scale
    rnd=np.random.default_rng(57164413)
    y,x=(np.indices((h,w),'f')+.5)/scale
    def grain(a,b):
        return np.asarray(Image.fromarray(rnd.standard_normal((b,a)).astype('f')).resize((w,h),R.BICUBIC))
    def gradient(a,b,t):
        return colour(a)+(colour(b)-colour(a))*np.clip(t,0,1)[...,None]
    fine=grain(320,166)
    coarse=grain(57,28)
    pigment=grain(140,70)
    art=gradient("84bccf","d8ebe5",y/44+.023*grain(4,5)+.019*pigment)
    def paint(a,k):
        art[:]+=np.clip(k,0,1)[...,None]*(a-art)
    # Wind-swept bands. Keep the upper curve of each hood clear against blue.
    for cx,cy,sx,sy in [(9,7,19,2),(29,8,7,1.72),(6,9,31,1.3),
                       (125,18,20,2),(145,16,16,3),(91,2,24,.93),(42,28,27,3.04)]:
        i=(x-cx+(y-cy)*.77)/sx
        j=(y-cy)/sy
        d=i*i+j*j+.17*coarse+.069*grain(110,55)
        paint(gradient("fffef2","e9f1ed",.35+.45*j+.12*coarse),smooth(1.25,.34,d)*.846)
    paint(gradient("f7d497","c7804b",(y-40)/27),smooth(38,43,y))
    # Sun on the cap, shelf and occasional broken edge of each wall. Violet
    # in the deep cuts ties them to the small dark gaps behind the conveyor.
    cliffs=[
        ([(0,20),(4,19),(5,16),(14,16),(16,19),(19,28),(36,32),(45,31),(81,36),(102,34),(110,31),(114,24),(117,23),(121,23),(124,28),(128,30),(131,29),(135,25),(151,23)],
         ("e0b889","ad7e63","946a58","ffe1ab"),.641,47),
        ([(0,25),(8,27),(10,30),(22,30),(26,36),(34,38),(39,43),(54,46),(80,48),(94,44),(108,42),(113,39),(118,38),(125,34),(137,32),(139,28),(145,26),(151,25)],
         ("e0a66b","a86a47","793f31","ffcf80"),.97,51),
        ([(0,31),(4,32),(5,35),(10,35),(13,39),(15,54),(29,56),(38,61),(52,64),(90,65),(113,59),(128,56),(132,52),(135,43),(139,40),(150,39)],
         ("d88a4a","9c4931","622e28","ffc47e"),1.16,65)]
    for n,(outline,(sun,clay,core,rim),gain,base) in enumerate(cliffs):
        r=grain(76,17)
        cap=np.interp(x+.43*coarse+.21*r+.12*pigment,*np.array(outline).T).astype('f')
        depth=y-cap+.32*grain(137,13)+.12*fine
        horiz=grain(11,65)
        scale=grain(34,5)
        crack=grain(108,8)
        tone=.37+.238*scale+.123*r-.07*crack+.095*coarse+.04*horiz
        strata=(1.021+.054*n)*y+1.34*grain(7,2)+.56*scale+.19*pigment
        ridge=np.abs(np.mod(strata,4.87)-2.435)
        cuts=smooth(1.05,.197,ridge)*smooth(-.47,.51,grain(12,28))
        # Broken vertical fissures terminate in the scree.
        fissure=smooth(.904,1.61,crack+.31*r+.11*pigment)*smooth(.85,3.,depth)
        shade=gradient(sun,clay,tone)
        shade+=(colour(core)-shade)*np.clip(.46*cuts+.88*fissure+.25*smooth(.7,1.41,scale),0,1)[...,None]
        glint=(.81*smooth(1.5,.57,depth)+.33*smooth(.84,.06,abs(ridge-.74))*smooth(-.15,.9,grain(8,20)))
        shade+=(colour(rim)-shade)*np.clip(glint,0,1)[...,None]
        shade+=((horiz*6+coarse*4+pigment*8+fine*10)*gain)[...,None]
        far=base+1.14*grain(17,3)+.41*pigment
        paint(shade,smooth(-.25,.39,depth)*smooth(far+1.8,far-1.8,y))
    # Sunbleached salt crust and patches of grit on the valley floor.
    silt=grain(14,140)
    floor=gradient("efb574","fbe1a1",.58+.34*grain(6,47)+.19*silt)
    floor+=np.array([1,.88,.74])*(8.4*silt+10.3*pigment+6*fine)[...,None]
    paint(floor,smooth(44,51,y)*smooth(18.5,26,x)*smooth(132,121,x))
    art+=smooth(40,66,y)[...,None]*(6*grain(112,70)+10.5*fine)[...,None]
    return Image.fromarray(u8(art))

def hall(art,up,framing=None,exhaust=None):
    # Coordinates in the original legacy camera, relative to the slot.
    a,b,width=framing or (-9+6*up,1+14*up,192)
    ratio=art.width/(182 if up else 153)
    h=width*7/15
    roi=tuple(round(v*ratio) for v in (a,b,a+width,b+h))
    image=art.crop(roi).resize((600,280),R.LANCZOS)
    background=mesa().copy()
    background.paste(image,(0,0),image)
    if exhaust:
        relief,blowdown=exhaust
        factor=600./width
        alpha,light=blowdown((280,600),*relief,HALL_POSE*24./30,factor,(a*factor,b*factor))
        # A high-pressure pulse and a fainter envelope behind the hot core.
        vapour=(82+179*light)[...,None]*np.array([1.014,1.,.988])
        background=Image.fromarray(u8(np.array(background)*(1.-alpha[...,None]*.878)+vapour*alpha[...,None]*.878))
    native=background.resize((150,70),R.LANCZOS)
    q=np.asarray(native,dtype='f')
    matte=np.asarray(image.getchannel('A').resize(native.size,R.LANCZOS),dtype='f')/255
    diff=np.clip(q-gaussian_filter(q,(.822,.822,0)),-70,76)
    y=q@np.array([.247,.65,.103],dtype='f')
    tone=np.interp(y,[0,18,72,144,201,255],[4,17,78,148,209,250])
    fg=tone[...,None]+(q-y[...,None])*.876
    grade=q+(fg-q)*matte[...,None]+diff*(.395+matte*.21)[...,None]
    dust=np.random.default_rng(9321).standard_normal((70,150))
    texture=(smooth(18,35,np.arange(70)[:,None])*6.5+1.39)*(1-matte)
    age=np.minimum(1.,np.maximum(0.,(y-29)/25))*matte*3.73
    grade+=(dust*(texture+age))[...,None]*np.array([1.,.887,.739])
    return Image.fromarray(u8(grade))
