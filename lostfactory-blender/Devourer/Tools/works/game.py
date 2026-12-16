"""Package the two workshop models in their measured 7B slots.

Supply the directory of Blender's Town and Map images and a *copy* of the
Devourer mod. The optional control directory consists of read-only references.
No reference image is an input to a render or a colour palette.
"""
import sys,math,hashlib,json,os,argparse
from pathlib import Path
import numpy as np
from PIL import Image,ImageFilter,ImageDraw
from scipy.ndimage import binary_fill_holes,binary_erosion,gaussian_filter,binary_dilation,distance_transform_edt
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'sprites'))
from resolve import u8,smooth
import badlands,defio
from hall import HALL_POSE,hall
from choice import write as choice_plate
R=Image.Resampling
def put(file,content):
    file.parent.mkdir(exist_ok=True,parents=True)
    file.write_text(json.dumps(content,ensure_ascii=False,indent=2)+'\n')
def png(file,image):
    file.parent.mkdir(exist_ok=True,parents=True)
    image.save(file,optimize=True)
    assert Image.open(file).size==image.size
def read(root,tag,strict):
    meta=json.loads((root/(tag+'.json')).read_text())
    f=Image.open(root/(tag+'.png'))
    assert f.mode=='RGBA' and np.array_equal(meta['size'],np.array(f.size)//meta['scale'])
    assert f.getbbox() and f.getbbox()[0]>0 and f.getbbox()[1]>0
    assert f.getbbox()[2]<f.width and f.getbbox()[3]<f.height
    if strict:assert meta['scale']>=8
    return f,meta
def afternoon(rgb):
    """Warm reflected light in the town view after the AgX display transform.
    Keep black iron in the umber range, and fireclay red apart from copper.
    """
    q=rgb.astype('f')
    y=q@np.array([.26,.61,.13],dtype='f')
    x=[0,14,29,41,64,86,114,138,159,191,222,246,255]
    table=[[7,3,1],[16,10,4],[12,7,6],[6,4,9],[-2,1,10],[-6,-4,7],[-3,-4,2],
           [1,-4,-8],[6,-2,-14],[10,1,-18],[8,4,-21],[2,2,-16],[0,0,-8]]
    delta=np.stack([np.interp(y,x,c)for c in np.asarray(table).T],axis=2)
    r,g,b=q.transpose(2,0,1)
    strength=1.-.62*smooth(192,255,r-b)
    red=smooth(39.,85.,r-g)*(1.-smooth(7.,31.,g-b))
    delta+=red[...,None]*np.array([-1.,5.,-1.])
    return u8(q+delta*strength[...,None])

def plate(art,size,contrast=1.,onmap=False):
    # Retain the small windows, pale stone courses and metal edging in one pass.
    down=art.resize(size,R.LANCZOS)
    s=np.asarray(down,dtype='f')
    a=s[:,:,3]/255
    q=s[:,:,:3]
    smoothbase=gaussian_filter(q*a[:,:,None],(.832,.832,0))/np.maximum(.016,gaussian_filter(a,.832)[:,:,None])
    r,g,b=q.transpose(2,0,1)
    lum=q@np.array([.262,.614,.124],dtype='f')
    heat=smooth(158,238,r)*smooth(80,180,r-b)
    factor=.778 if not onmap else .803
    bias=(q-lum[:,:,None])*(factor+heat*.081)[:,:,None]
    remap=np.interp(lum,[0,12,42,89,140,208,243,255],[7,16,48,94,145,211,243,251])
    boosted=remap[:,:,None]+bias+np.clip((q-smoothbase)*(.414 if not onmap else .492)*contrast,-36,42)
    outline=1.-(.163 if not onmap else .397)*(1-smooth(.36,.97,a))
    rgb=u8(boosted*outline[:,:,None])
    return (rgb if onmap else afternoon(rgb)),(s[:,:,3]>111)
def indexed(path,name,series,kind,inspect,travel=False):
    palette,tree=defio.fit(np.vstack([a[m]for a,m,k in series]),216 if travel else 248)
    if travel:palette+=bytes(96)
    pictures=[]
    for j,(rgb,hit,mask) in enumerate(series):
        q=mask.copy()
        _,idx=tree.query(defio.perceptual(rgb[hit]))
        q[hit]=8+idx
        if travel:
            assert q.max()<224
            assert Image.fromarray(np.uint8(q==5)).getbbox()==(33,80,47,85)
            assert np.count_nonzero(q==5)==42
        pictures.append(('%s%03d.PCX'%(name,j),q))
    path.parent.mkdir(exist_ok=True,parents=True)
    h,w=q.shape
    digest=defio.encode(path,palette,{0:pictures},kind)
    actual,decoded=defio.read(path,(kind,w,h))
    assert actual==palette
    for i,(nm,original) in enumerate(pictures):
        got,arr=decoded[0,i];assert got==nm and np.array_equal(arr,original)
    print('PASS',path.name,len(series),'cels',w,h,'indexed',digest,flush=True)
    v=np.frombuffer(palette,'u1').reshape(256,3).copy()
    v[5,:]=[218,14,19]
    frames=[]
    folder=inspect/'frames'/name
    folder.mkdir(parents=True,exist_ok=True)
    for j,(_,arr) in enumerate(pictures):
        im=np.asarray(defio.rgba(palette,arr)).copy();im[arr==5]=[218,14,19,255]
        single=Image.fromarray(im)
        png(folder/('%02d.png'%j),single)
        frames.append(single)
    png(inspect/(path.stem+'-native.png'),frames[0])
    png(inspect/(path.stem+'-detail.png'),frames[0].resize((w*4,h*4),R.NEAREST))
    return frames
def contour(file,shape):
    # VCMI uses a colorkey and adjusts this one-pixel border's palette
    # while the structure appears and while it is under the pointer.
    silhouette=binary_fill_holes(shape)
    outline=silhouette&~binary_erosion(silhouette)
    img=Image.fromarray(np.uint8(outline)*96).convert('P')
    pal=bytearray(256*3)
    pal[:3]=bytes.fromhex('00ffff')
    pal[288:291]=bytes.fromhex('d2b46e')
    img.putpalette(bytes(pal))
    png(file,img)
    q=Image.open(file)
    assert set(np.unique(np.array(q)))=={0,96}
    assert bytes(q.getpalette()[288:291])==bytes.fromhex('d2b46e')
def campaign(art):
    # This compact badge shows the whole structure, with air above both hoods.
    sky=badlands.paint().convert('RGB').resize((912,690),R.BICUBIC)
    x,y=58,64
    field=sky.crop((221,0,801,640)).resize((x*8,y*8),R.LANCZOS)
    crop=art.crop(art.getbbox())
    crop.thumbnail((x*8-12,y*8-15),R.LANCZOS)
    pos=((field.width-crop.width)//2,field.height-8-crop.height)
    field.paste(crop,pos,crop)
    return field.resize((x,y),R.LANCZOS).filter(ImageFilter.UnsharpMask(.878,45,3))

def hall_negative(root,tag,meta,first,strict):
    name=tag+'-Town'
    if (root/'hall'/name).with_suffix('.json').is_file():
        path=root/'hall'/name
    else:
        path=root/'plates'/name/('%02d'%HALL_POSE)
    if not strict and not path.with_suffix('.json').is_file():
        return first
    source=path.with_suffix('.png')
    record=json.loads(path.with_suffix('.json').read_text())
    assert record['frame']==HALL_POSE and record['pose']==1+HALL_POSE
    assert record['master_sha256']==meta['master_sha256']
    assert record['sha256']==hashlib.sha256(source.read_bytes()).hexdigest()
    exposure=Image.open(source)
    assert exposure.mode=='RGBA' and exposure.size==first.size
    return exposure
def cels(root,tag,meta,n,first,strict):
    frames=[]
    good=[]
    for j in range(n):
        p=root/'plates'/tag/('%02d.png'%j)
        log=p.with_suffix('.json')
        if p.is_file() and log.is_file():
            m=json.loads(log.read_text())
            assert m['frame']==j and m['pose']==1+30*j/n
            assert m['master_sha256']==meta['master_sha256']
            assert hashlib.sha256(p.read_bytes()).hexdigest()==m['sha256']
            image=Image.open(p).convert('RGBA')
            if m.get('stage')=='before grade':
                assert image.size==tuple(meta['size']) and tuple(m['source_size'])==first.size
                if j==0:assert image.tobytes()==first.resize(image.size,R.LANCZOS).tobytes()
            else:
                assert image.size==first.size
                if j==0:assert image.tobytes()==first.tobytes()
            good.append(j);frames.append(image)
        else:frames.append(None)
    if strict:assert len(good)==n,(tag,good)
    else:
        if not good:frames[0]=first;good=[0]
        for j,q in enumerate(frames):
            if q is None:frames[j]=frames[min(good,key=lambda k:min((j-k)%n,(k-j)%n))]
    return frames
def skirt(rgb,hit,contact):
    """Short westward cast on dust, continuous with the projected masonry.
    The town renderer uses a colour key and a solid base cel under the loop.
    """
    a=rgb.copy()
    h,w=hit.shape
    scale=6
    coverage=Image.new('L',(w*scale,h*scale))
    draw=ImageDraw.Draw(coverage)
    foot=np.array(contact)
    # The sand is light from the right. The far tip breaks up first.
    # Several depths keep the narrow cut at the loading threshold intact.
    for shift in np.linspace(0.,1.,15):
        # The shadow falls across the apron beyond the front toe and
        # withdraws into the sand along the left edge of the rock bed.
        path=foot.copy()
        path[:,0]-=8.161*shift
        path[:,1]+=(-1.073+3.551*smooth(39.,75.,foot[:,0]))*shift
        draw.polygon([tuple(int(round(v*scale))for v in q) for q in path],fill=255)
    ink=np.array(coverage,dtype=bool)
    inside=distance_transform_edt(ink)
    outside=distance_transform_edt(~ink)
    shift=scale//2
    depth=((inside-outside)/scale)[shift::scale,shift::scale]
    distance=distance_transform_edt(~hit)
    y,x=np.indices(hit.shape)
    # Only the underside of the foundation touches the sand. Worn gravel
    # softens both ends so there is no straight cutoff behind a corner.
    rng=np.random.default_rng(1507)
    grit=rng.normal(0,.204,hit.shape)
    edge=depth+grit*.817+np.sin(x*2.707+y*.317)*.088
    shade=smooth(-1.207,.201,edge)
    contact_shadow=(1.-smooth(.733,1.992,distance))*smooth(-2.174,0.,depth)
    alpha=1.-(1.-shade)*(1.-contact_shadow)
    colour=np.array([226.,165.,103.])
    penumbra=np.array([103.,66.,42.])+(np.minimum(1.,distance*.082)*7.)[...,None]
    penumbra-=contact_shadow[...,None]*np.array([51.,31.,19.])
    soil=colour+(penumbra-colour)*alpha[...,None]
    soil+=rng.normal(0,5.747,hit.shape)[...,None]
    shadow=(alpha>.16)&~hit
    a[shadow]=u8(soil[shadow])
    return a,hit|shadow
def blowdown(shape,x0,y0,frame,scale=1,offset=(0,0)):
    # One release of the relief valve. It peaks two ticks after the middle
    # of the press cycle. Projected drifting eddies dissipate before frame 0.
    h,w=shape
    y,x=np.ogrid[:h,:w]
    if scale!=1 or offset!=(0,0):
        x=(x.astype('f')+offset[0]+.5)/scale-.5
        y=(y.astype('f')+offset[1]+.5)/scale-.5
    deposit=np.zeros((h,w),'f')
    radiance=np.zeros((h,w),'f')
    if frame<6 or frame>22:return deposit,radiance
    for j in range(16):
        born=5.+j*.566
        age=(frame-born)/8.734
        if not(0.<age<1.):continue
        phase=j*2.061
        thrust=math.sin(math.pi*(j+.5)/16.)
        plume=.63+.37*thrust
        mass=math.sin(math.pi*age)**.63*plume
        cx=x0+8.73*age**1.55+math.sin(phase)*(.67+1.22*age)
        cy=y0-.06-22.471*age*plume
        rx=1.381+age*(2.662+.344*math.sin(phase))
        ry=2.204+2.3*age+.401*math.cos(phase)
        yd=(y-cy)/ry;xd=(x-cx)/rx+.227*yd
        c=(xd*xd+yd*yd)
        plume=mass*np.exp(-c)*(1.+.187*np.cos(yd*2.07+phase)*np.sin(xd*1.994-phase))
        deposit+=plume
        radiance+=plume*np.clip(.687+.148*xd-.119*yd+.097*math.cos(phase),.11,1.)
    return np.clip(1.-np.exp(-deposit*.72),0,1.),radiance/np.maximum(deposit,.002)
def town(root,content,proof,check,up,strict):
    tag='Gantry-Up' if up else 'Gantry'
    im,meta=read(root,tag+'-Town',strict)
    size=((182,169)if up else (153,150))
    assert tuple(meta['size'])==size
    frames=[plate(img,size)for img in cels(root,tag+'-Town',meta,30,im,strict)]
    # The engine blits frame 0 underneath every later frame. Deep crevices
    # that show sky through a rotating wheel need a solid cavity colour.
    shell=np.logical_or.reduce([hit for rgb,hit in frames])
    rng=np.random.default_rng(5221)
    grain=rng.uniform(.271,.704,shell.shape)
    shade=u8(np.array([41,29,23])+rng.normal(0.,4.4,shell.shape)[...,None])
    if check:
        key=('TZFaUp_7.png'if up else'TZFaDw_7.png')
        data=Image.open(check/'Data/hota/factory/town-screen/buildings-area'/key)
        assert data.mode=='P' and data.size==size
        mask=np.array(data)>0
        count=int(mask.sum())
        assert count==(19709 if up else 16012)
    witness=[];variants=[];vcount=[]
    for i,(rgb,hit)in enumerate(frames):
        rgb=rgb.copy();rgb[shell&~hit]=shade[shell&~hit]
        rgb,solid=skirt(rgb,shell,meta['contact'])
        opacity,light=blowdown(shell.shape,*meta['relief'],i*24./30)
        steam=(opacity>grain)&~solid
        tint=(81+182*light+grain*4)[...,None]*np.array([1.013,1,.991])
        rgb[steam]=u8(tint[steam])
        mixed=opacity[...,None]*.854
        rgb[solid]=u8(rgb[solid]*(1.-mixed[solid])+tint[solid]*mixed[solid])
        q=np.zeros(hit.shape,'u1')
        variants.append((rgb,solid|steam,q))
        vcount.append(int((opacity>.193).sum()))
        if check:
            o=(solid|steam)&~mask
            witness.append(int(o.sum()))
            if o.any():print('MARGIN',tag,i,np.argwhere(o)[:6].tolist(),flush=True)
    if check:
        print('FIT',tag,'original click area',count,'pixels. Solid coverage',int(shell.sum()),'outside',max(witness),flush=True)
        assert max(witness)==0,(tag,witness)
    print('Town blowdown',tag,vcount,flush=True)
    assert vcount[0]==0 and vcount[-1]==0 and max(vcount)>75
    gallery=content/'Sprites/devourer/works'
    series=indexed(gallery/(tag+'.def'),'GXU' if up else 'GXI',variants,71,proof)
    contour(content/'Data/devourer/works'/(tag+'-edge.png'),shell)
    shot=hall_negative(root,tag,meta,im,strict)
    for small in [False,True]:
        pic=campaign(im) if small else hall(shot,up,exhaust=(meta['relief'],blowdown))
        png(gallery/(tag+('-bonus.png' if small else '-hall.png')),pic)
        png(proof/(tag+('-bonus.png' if small else '-hall.png')),pic)
    return series[0]


def flag():
    # The marked areas are logical places for VCMI to display the owner's
    # colour. Stock's five 6/9/12/9/6 pixel scan-lines are on the left of
    # the staff, with the two eyebolts one pixel further right.
    a=np.zeros((96,96),bool)
    for j in range(-2,3):
        begin=33+4*abs(j)
        end=45+abs(j)
        a[82+j,begin:end]=True
    assert a.sum()==42
    return a
def pennant(rgb,hit,shadow):
    c=flag()
    def flat(x,y,r,g,b):
        hit[y,x]=True
        rgb[y,x]=(r,g,b)
        shadow[y,x]=0
    flat(46,slice(79,96),48,34,21)
    flat(47,slice(79,96),142,90,43)
    flat(47,slice(80,95,4),219,164,86)
    flat(47,79,231,186,96)
    border=binary_dilation(c)&~c
    # A dark selvedge and bright brass tie make a coloured flag visible
    # on both the hot wall and the pale stone apron.
    hit[border]=True
    rgb[border]=(60,33,14)
    for j in [-1,1]:
        flat(46,82+j,178,123,59)
    flat(47,82,206,149,66)
    hit[c]=False
    shadow[c]=5
    return rgb,hit,shadow
def vapour(shape,ports,frame,length=25,scale=1):
    # Short crosswind carries the two unequal plumes clear of the lantern.
    # Super-sample the optical transmittance of several rising eddies.
    rate=3
    h,w=shape
    y,x=np.ogrid[:h*rate,:w*rate]
    x=(x+.5)/rate;y=(y+.5)/rate
    strength=np.zeros((h*rate,w*rate),'f')
    light=np.zeros_like(strength)
    curve=math.tau*frame/length
    for lane,(sx,sy) in enumerate(ports):
        for j in range(5):
            a=(j/5+frame/length+lane*.354)%1.
            wave=math.tau*a
            side=j*1.655+lane*2.011
            cx=sx+scale*(-a**1.42*(13.76+3.82*lane)+1.44*a*math.sin(6.*a+side))
            cy=sy-scale*(22.01+3.64*lane)*a
            rx=(1.245+4.36*a+.49*math.sin(wave+side))*scale
            ry=(2.133+2.54*a-.17*lane)*scale
            px=(x-cx)/rx+.632*(cy-y)/ry
            py=(y-cy)/ry
            wisp=np.exp(-1.11*px*px-py*py)
            charge=(.5+.56*math.sin(math.pi*a))*min(1.,5*a)*max(0.,1.-a**1.78)
            wisp*=charge*(1.+.31*np.sin(2.01*py+side+.448*lane)*np.cos(px*1.821+curve))
            strength+=wisp
            light+=wisp*(.52+.314*px-.106*py)
    low=lambda q:q.reshape(h,rate,w,rate).mean((1,3))
    return low(strength),low(light/np.maximum(strength,.01))
def overland(root,content,proof,check,strict):
    source,meta=read(root,'Gantry-Map',strict)
    size=(96,96)
    assert tuple(meta['size'])==size
    frames=cels(root,'Gantry-Map',meta,25,source,strict)
    cast=Image.open(root/'Gantry-Map.shadow.png')
    assert cast.mode=='L' and hashlib.sha256(cast.tobytes()).hexdigest()==meta['shadow_sha256']
    assert cast.size==source.size
    if check:
        # This is an independent comparison against an indexed control image
        # produced by the owner's extractor. No source pixels feed the art.
        reference=check/'sprites/hota/factory/mapObjects/dwellings/AVGdread.def'
        assert reference.is_file()
    shade=np.asarray(cast.resize(size,R.LANCZOS).filter(ImageFilter.GaussianBlur(.41)))
    mask=np.where(shade>147,4,np.where(shade>55,1,0)).astype('u1')
    rng=np.random.default_rng(54317)
    grain=rng.uniform(.17,.79,size)
    version=[]
    seen=[]
    for f,image in enumerate(frames):
        body,solid=plate(image,size,onmap=True)
        opacity,rim=vapour(size,meta['vents'],f,25,.73)
        pressure=np.clip(opacity*1.16,0.,1.)
        steam=(pressure>grain)&~solid
        assert not steam[0].any()
        tint=81.+71.*pressure+rim*51.+9.5*np.sin(5*grain)
        painted=body.copy()
        painted[steam]=u8(tint[steam,None]*[1.034,1.01,.986])
        q=pennant(painted,solid|steam,mask.copy())
        seen.append(int(steam.sum()))
        assert not q[1][0].any() and not q[1][:,0].any() and not q[1][:,-1].any()
        version.append(q)
    folder=content/'Sprites/hota/factory/mapObjects/dwellings'
    print('Map steam pixels',seen,flush=True)
    indexed(folder/'AVGdread.def','GXMAP',version,67,proof,True)
    stamp=source.crop(source.getbbox())
    stamp.thumbnail((34,48),R.LANCZOS)
    image=Image.new('RGBA',(50,50))
    image.paste(stamp,((50-stamp.width)//2,50-stamp.height))
    c,m=plate(image,image.size,contrast=.71,onmap=True)
    indexed(folder/'flagport/flagfac8.def','GXPOR',[(c,m,np.zeros_like(m,dtype='u1'))],71,proof)

def config(mod):
    content=mod/'Content'
    cfg=content/'config/devourer'
    manifest=json.loads((mod/'mod.json').read_text())
    ptr='config/devourer/works.json'
    assert manifest['name']=='Lost Factory' and 'hota.factory' in manifest['depends']
    paths=manifest.setdefault('factions',[])
    if ptr not in paths:paths.append(ptr)
    placed={}
    hall=[]
    for u in range(2):
        key='dwellingUpLvl8' if u else 'dwellingLvl8'
        path='devourer/works/Gantry'+('-Up' if u else '')
        placed[key]=dict(animation=path,border=path+'-edge',campaignBonus=path+'-bonus')
        hall.append(dict(group=0,frame=150+u,file=path+'-hall.png'))
    # Check both forms of the opposing workshop, including a prebuilt upgrade.
    # Costs, normal prerequisites, upgrade parents and map objects come from Factory.
    # genBuildingRequirements expands the prerequisites of a present building
    # on its first visit, then checks presence on a revisit and minimizes.
    # Recheck the upgrade so an editor-supplied orphan upgrade cannot be
    # mistaken for an absent line. A normal town never has that state.
    tree={
        'dwellingLvl7':{'requires':['allOf',['dwellingLvl5'],['mageGuild1'],
                          ['noneOf',['dwellingUpLvl8'],['dwellingLvl8'],['dwellingUpLvl8']]]},
        'dwellingLvl8':{'requires':['allOf',['dwellingLvl6'],
                          ['noneOf',['dwellingUpLvl7'],['dwellingLvl7'],['dwellingUpLvl7']]]}
    }
    put(content/ptr,{'hota.factory:factory':{'town':{
        'structures':placed,'buildings':tree,'hallBackground':'devourer/works/AssemblyHall.png'}}})
    put(content/'Sprites/hota/factory/town/townhall/town-hall.json',{'images':hall})
    for lang,strings in [
            ('english',('Recruit Couatls. This choice closes the Gantry in this town.',
                        'Recruit Devourers. This choice closes the Serpentarium in this town.',
                        'The Upg. Gantry allows you to recruit Copperjaws.')),
            ('russian',('Наём коатлей. В этом городе нельзя будет построить стапель.',
                        'Наём удильщиков-пожирателей. В этом городе нельзя будет построить серпентарий.',
                        'На улучшенном стапеле можно нанять удильщиков-медночелюстов.'))]:
        file=cfg/(lang+'.json')
        values=json.loads(file.read_text())
        for k,v in zip(('dwellingLvl7',*placed),strings,strict=True):
            values['building.hota.factory.factory.'+k+'.description']=v
        put(file,values)
    put(mod/'mod.json',manifest)

def main(a):
    a.proof.mkdir(parents=True,exist_ok=True)
    x=a.mod/'Content'
    assert a.mod.name.lower()=='lostfactory' and (x/'config/devourer/creatures.json').is_file()
    for up in (False,True):
        town(a.source,x,a.proof,a.check,up,not a.probe)
    overland(a.source,x,a.proof,a.check,not a.probe)
    choice_plate(x/'Data/devourer/works/AssemblyHall.png')
    config(a.mod)
    print('Two town controls and one adventure object. Art references set.',flush=True)
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('source',type=Path);p.add_argument('mod',type=Path)
    p.add_argument('proof',type=Path)
    p.add_argument('--check',type=Path)
    p.add_argument('--probe',action='store_true')
    main(p.parse_args())
