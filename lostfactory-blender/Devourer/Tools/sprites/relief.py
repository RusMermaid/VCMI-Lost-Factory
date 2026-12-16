"""Two cool jets from the underside of the pressure cradle.

The shot is attached to the relief valve's caster only. VCMI chooses group
31 for two different frontal commands. This second pass distinguishes valve
opening without replacing the original creature or its directional frames.
"""
from pathlib import Path
import sys,math,json,argparse,hashlib
import numpy as np
from scipy.ndimage import gaussian_filter,map_coordinates
from PIL import Image
W,H,S=128,72,3
N=29
def smooth(a,b,t):
    x=np.clip((np.asarray(t)-a)/(b-a),0,1)
    return x*x*(3-2*x)
def eddies(rng):
    # Small rotating blue-grey strands about the main vortex torus.
    cubes=[]
    for side in (-1,1):
        for k in range(14):
            radius=.713 if k<5 else 1.
            when=(.0 if side<0 else .88)+k*.384+rng.uniform(-.125,.125)
            phase=rng.uniform(0,math.tau)
            drift=rng.uniform(-.71,.66)
            x=rng.normal(0,.27)
            for j in range(7):
                turn=phase+math.tau*j/7
                cubes.append((side,when,radius*rng.uniform(.81,1.19),
                              x,turn,drift,rng.uniform(.54,1.34),
                              rng.uniform(.64,1.21)))
    return cubes
def plate(when,tracers,noise):
    h,w=H*S,W*S
    p=np.zeros((h,w),dtype='f')
    v=np.zeros((h,w),dtype='f')
    X0=W/2.;Y0=H/2.
    # Initial momentum goes outwards, the light condensate then curls up
    # around the cool peripheral air. Both sides are separately seeded.
    for side,start,scale,lunge,phi,drift,volume,yield_ in tracers:
        age=when-start-7.38
        if not 0<age<14.25:continue
        q=age/14.25
        velocity=3.7+lunge
        drag=velocity*10.2*(1-math.exp(-age/10.2))
        radius=(.42+.175*age)*scale
        twist=phi+side*(1.78*age/(.764+age*.071))
        push=math.sin(twist)*(.54+q*2.37)
        loft=math.cos(phi)*(.74+q*3.57)+math.sin(twist)*(.236+.29*age)
        xv=X0+side*(16.1+drag+push+.079*age*math.cos(phi))
        yv=Y0+7.4+.64*age-.097*age**2+drift*age+loft
        # Project the weighted Gaussians analytically along the camera ray.
        rx=radius*(1.55-.69*q);ry=radius
        x0=max(0,int((xv-3*rx)*S));x1=min(w,int((xv+3*rx)*S)+1)
        y0=max(0,int((yv-3*ry)*S));y1=min(h,int((yv+3*ry)*S)+1)
        if x1<=x0 or y1<=y0:continue
        y,x=np.ogrid[y0:y1,x0:x1]
        x=((x+.5)/S-xv)/rx
        y=((y+.5)/S-yv)/ry
        r2=x*x+(y-x*.18*side)**2
        weight=volume*.292*smooth(.0,1.2,age)*smooth(14.25,4.1,age)
        local=np.exp(-.724*r2)*weight
        p[y0:y1,x0:x1]+=local
        v[y0:y1,x0:x1]+=local*(yield_*(.85+.15*(1-q))-.243*y-.1*x)
    # Curl noise moves with the gas. No per-frame random residue.
    y,x=np.indices(p.shape,dtype='f')
    x=(x+.5)/S-X0;y=(y+.5)/S-Y0
    curl=map_coordinates(noise,[y*.996+when*.163,x*.883-np.sign(x)*when*1.316],order=1,mode='wrap')
    faint=map_coordinates(noise,[y*.388+when*.086,x*.427-np.sign(x)*when*.643],order=1,mode='wrap')
    p1=p*np.clip(.931+.203*curl+.307*faint,.104,1.73)
    p1*=smooth(62,52,np.abs(x))*smooth(33,25,np.abs(y))
    a=(1.-np.exp(-p1*.561))*.692
    ygrad=gaussian_filter(p,(.988,.918),order=(1,0))
    tone=np.clip(161+59*v/np.maximum(.015,p)+8*curl+7*faint+74*ygrad,128,247)
    z=np.stack((tone-.2,tone+1.74,tone+2.79,a*255.),axis=2)
    result=Image.fromarray(np.clip(np.rint(z),0,255).astype('uint8'))
    scaled=result.resize((W,H),Image.Resampling.LANCZOS)
    code=np.asarray(scaled).copy()
    code[code[:,:,3]<7]=0
    return Image.fromarray(code)
def sequence():
    rng=np.random.default_rng(4558421)
    tracers=eddies(rng);noise=rng.standard_normal((103,163),dtype='f')
    frames=[plate(k,tracers,noise)for k in range(N)]
    active=[im.getbbox() for im in frames]
    assert not active[0] and not active[-1]
    for q in active:
        if q:assert min(q[0],q[1],W-q[2],H-q[3])>=1,q
    return frames
def build(mod,inspect):
    frames=sequence()
    cfg=mod/'Content/config/devourer/valve.json'
    spells=json.loads(cfg.read_text())
    assert spells['reliefValve']['targetType']=='NO_TARGET'
    spells['reliefValve']['animation']={'cast':[{'defName':'devourer/Purge','verticalPosition':'top','transparency':1.0}]}
    root=mod/'Content/Sprites/devourer'
    sub=root/'Purge'
    sub.mkdir(exist_ok=True,parents=True)
    files=[]
    for i,f in enumerate(frames):
        name=('%02d.png'%i if f.getbbox()else 'pause.png')
        if name not in files:f.save(sub/name,optimize=True)
        files.append(name)
    # Do not add a hit layer to this no-target spell. It would fill the field.
    seq={'basepath':'devourer/Purge/','sequences':[{'group':0,'frames':files}]}
    # Vent at the translated destination before showing the original captive.
    mist={'basepath':seq['basepath'],'sequences':[{'group':0,'frames':files[14:26:2]}]}
    for path,d in ((root/'Purge.json',seq),(root/'ReleaseMist.json',mist),(cfg,spells)):
        path.write_text(json.dumps(d,indent=2,ensure_ascii=False)+'\n')
    print('Valve overlay',N,'cels',len(set(files)),'PNGs',max(a.getchannel('A').getextrema()[1]for a in frames))
    if inspect:
        inspect.mkdir(exist_ok=True,parents=True)
        sys.path.insert(0,str(Path(__file__).resolve().parent))
        import defio
        p,c=defio.read(root/'DEVOUR.def')
        s=Image.new('RGB',(6*168,5*133),'#5c4936')
        for i,r in enumerate(frames):
            t=i*1./1.45
            f=min(max(k for g,k in c if g==31),round(t))
            main=defio.rgba(p,c[31,f][1]).crop((134,120,302,253))
            blank=Image.new('RGB',(168,133),'#a06b37')
            blank.paste(main,(0,-6),main)
            blank.paste(r,(20,225-120-6-H//2),r)
            s.paste(blank,(i%6*168,i//6*133))
        s.save(inspect/'Pressure-timing.png')
        sig=[dict(frame=i,bounds=im.getbbox(),alpha=round(np.asarray(im)[:,:,3].sum()/255.,2))for i,im in enumerate(frames)]
        (inspect/'Pressure-timing.json').write_text(json.dumps(sig,indent=1)+'\n')
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('mod',type=Path);p.add_argument('--inspect',type=Path)
    build(**vars(p.parse_args()))
