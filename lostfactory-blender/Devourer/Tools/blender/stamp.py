"""Four individually laid-out faces for the raised jaw armour.
Nothing is sampled from an existing character. The coordinates below are
local to each stamped shell. Channels store scale, polished rim and lost depth.
Run with CPython and SciPy to regenerate the editable linear mask.
"""
from pathlib import Path
import hashlib,sys
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter,map_coordinates,maximum_filter
from math import pi,cos,sin
# u follows the spine from boiler to nose, v follows the sweep to the cheek.
# x,y, width, height, angle. The jaw line and rear seam accumulate wear.
blooms=[
 [(.098,.316,.141,.029,-.11),(.069,.875,.062,.129,.07),(.924,.832,.152,.08,.65),
  (.773,.556,.066,.033,-.223),(.367,.876,.053,.05,.22),(.23,.79,.074,.014,.32),
  (.519,.066,.019,.053,.436),(.287,.239,.087,.03,.272),(.61,.802,.021,.039,-.6)],
 [(.072,.404,.055,.218,-.138),(.262,.83,.107,.028,.27),(.533,.812,.034,.115,.365),
  (.819,.115,.126,.053,.643),(.809,.921,.135,.053,.165),(.683,.313,.043,.036,-.11),
  (.237,.319,.028,.027,-.384),(.375,.262,.066,.016,.29),(.664,.917,.067,.079,.21)],
 [(.894,.693,.07,.112,-.28),(.064,.421,.107,.087,-.11),(.164,.24,.043,.016,.121),
  (.237,.09,.145,.04,-.058),(.596,.853,.105,.061,-.083),(.386,.562,.027,.111,.387),
  (.402,.384,.085,.037,-.31),(.703,.61,.01,.046,-.137),(.414,.802,.032,.016,.224)],
 [(.109,.742,.048,.153,-.306),(.24,.536,.067,.043,.158),(.176,.282,.158,.042,.082),
  (.412,.119,.138,.08,.35),(.69,.69,.121,.057,.06),(.582,.872,.088,.067,-.348),
  (.822,.491,.048,.096,.458),(.921,.32,.064,.067,-.097),(.652,.121,.012,.041,.83)]]
scrapes=[
 [(.19,.8,.58,.741,.0023),(.85,.36,.92,.453,.0021),(.207,.157,.389,.141,.0025)],
 [(.7,.68,.896,.614,.0038),(.285,.358,.657,.226,.0011),(.756,.807,.796,.696,.0023)],
 [(.27,.373,.665,.281,.0013),(.166,.226,.355,.279,.0021),(.471,.79,.723,.597,.0018)],
 [(.245,.685,.593,.78,.0019),(.772,.316,.895,.442,.0029),(.22,.237,.332,.197,.0017)]]
def mix(v):
    x=v.clip(0,1)
    return x*x*(3.-2*x)
def paint(k,size):
    rng=np.random.default_rng(701050+k)
    uv=(np.indices((size,size),dtype='f')+.5)/size
    y,x=uv
    def field(a,b=None):
        return map_coordinates(rng.standard_normal((a,b or a),dtype='f'),
            uv*np.array((a,b or a),dtype='f')[:,None,None],order=3,mode='reflect')
    soft=field(27,24)
    mid=field(53,49)
    fine=field(147,119)
    grit=field(428,343)
    pits=field(820)
    line=field(472,46)
    edge=np.minimum(np.minimum(y,1-y),np.minimum(x,1-x))
    profile=.177*soft+.148*mid+.083*fine+.073*grit+.02*pits
    body=1.-mix((edge-.031)/.045)
    fieldmap=body*.65
    for cx,cy,rx,ry,a in blooms[k]:
        l=max(int(size*(cx-2*(rx+ry))),0);r=min(int(size*(cx+2*(rx+ry))),size)
        t=max(int(size*(cy-2*(rx+ry))),0);b=min(int(size*(cy+2*(rx+ry))),size)
        X=x[t:b,l:r]-cx;Y=y[t:b,l:r]-cy
        radius=((X*cos(a)+Y*sin(a))/rx)**2+((Y*cos(a)-X*sin(a))/ry)**2
        fieldmap[t:b,l:r]=np.maximum(fieldmap[t:b,l:r],1.139-.486*np.sqrt(radius))
    wave=.64*mid+.593*fine+.506*grit+.41*pits+.225*line
    # Thin flaking oxide at the edge of a few larger islands. An arbitrary
    # uniform grunge mask would obscure the rose colour of the copper.
    irregular=fieldmap+profile+.056*line
    deep=mix(11.*(irregular-.624))
    bloom=mix((irregular-.337)*5.21)
    freckles=mix((wave-1.201)*6.)*mix(1.97*irregular)
    rubbed=gaussian_filter(maximum_filter(deep,3),.94)-deep
    dent=.628*deep+.178*freckles+.082*bloom
    cut=np.zeros_like(x)
    for a,b,c,d,r in scrapes[k]:
        delta=(c-a)**2+(d-b)**2
        for j in range(rng.integers(2,5)):
            p=((x-a)*(c-a)+(y-b)*(d-b))/delta
            along=(y-b)*(c-a)-(x-a)*(d-b)
            w=r*(1. if not j else .486)
            tick=(max(1,j)*rng.uniform(.003,.006) if j else 0.)
            drift=.008*np.sin(2.823*p)+.0017*soft+.000165*grit
            radius=abs(along/np.sqrt(delta)-drift+tick)/(w+.0001)
            dashed=mix((.98-radius)*2.7)*mix(p*13)*mix((1.-p)*11.)
            cut=np.maximum(cut,dashed*(.793 if j==0 else .571))
    ink=.734*deep+.191*bloom+.588*freckles-.137*cut
    stroke=.604*cut+.496*rubbed+.345*mix((.057-edge)*58.)*mix(soft+.25*fine+.35)
    pixels=np.stack([ink,stroke,dent-.445*rubbed+.617*cut],2)
    return np.uint8(np.rint(255.*pixels.clip(0.,1.)))
def atlas():
    tiles=[paint(k,1024) for k in range(4)]
    return np.concatenate([np.concatenate(tiles[:2],1),np.concatenate(tiles[2:],1)],0)
if __name__=='__main__':
    path=(Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).resolve().parents[1]/'textures')/'Pressed-seams.png'
    path.parent.mkdir(parents=True,exist_ok=True)
    Image.fromarray(atlas()).save(path,compress_level=7)
    print(path,hashlib.sha256(path.read_bytes()).hexdigest())
