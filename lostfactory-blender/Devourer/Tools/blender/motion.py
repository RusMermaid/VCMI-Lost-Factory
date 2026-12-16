"""Animator's dope sheet. One continuous rig action and non-overlapping shot ranges."""
from shop import *
from mill import TANK_Z
from math import exp,floor
import json
from pathlib import Path
FPS=15
# The moving sprite advances 8.8 screen pixels per DEF frame on the SDL2 client.
# Twenty scene poses per two-hex cycle. DEF samples the odd poses.
CLIPS=[(2,'Idle',24),(1,'Inspect',21),(20,'Set out',9),(0,'Walk',20),(21,'Brake',10),
       (7,'Turn in',7),(8,'Turn out',7),(11,'Bite high',15),(12,'Bite',15),(13,'Bite low',15),
       (3,'Hit',10),(4,'Guard',11),(18,'Swallow',20),(None,'Loaded',16),(31,'Spit',17),(5,'Wreck',23),
       (30,'Swallow high',20),(32,'Swallow low',20)]
def smooth(t):
    t=min(1,max(0,t));return t*t*(3-2*t)
def curve(t,*pairs):
    if t<=pairs[0][0]:return pairs[0][1]
    for (t0,y0),(t1,y1) in zip(pairs,pairs[1:]):
        if t<=t1:return y0+(y1-y0)*smooth((t-t0)/(t1-t0))
    return pairs[-1][1]
def bell(t,a,b,c):return curve(t,(a,0),(b,1),(c,0))
def walk(i,leg,fore,side):
    # Sync touch-down and lift-off to the 10-pose stride. The rear legs
    # bear the weight a little longer while the front pair changes footing.
    contact=.60 if fore>0 else .64
    phase=(i/10+(0 if fore*side<0 else .5)+.5*contact)%1
    span=44/(17.5*166/208)
    h=span*contact*.5
    if phase<contact:
        stride=h-span*phase
        step=0;tilt=0
    else:
        q=(phase-contact)/(1-contact)
        # No skating on the support stroke. Ease the raised boot past the contact point.
        stride=-h+2*h*smooth(q)-span*(1-contact)*q*(1-q)*(1-2*q)
        step=.383*sin(pi*q)**1.3
        tilt=10.75*sin(TAU*q)
    return (stride*cos(rad(29)),stride*sin(rad(29))+side*.176*step,step,tilt,0)
def state(g,i,N,up,feet):
    t=i/(N if g in [0,2,None] else N-1);u=t*TAU
    hi=26.5;low=28;neck=roll=yaw=heading=pitch=0.;x=y=z=0.
    boom=0.;pend=-6.5;twist=0.;sway=0.;mass=1.;fan=0.;lamp=1.;gauge=0.;drift=0.
    shoe={name:(0.,)*5 for name in feet}
    if g==2:
        z=.034*sin(u)+.012*sin(2*u)
        roll=.465*sin(u);pitch=.482*sin(2*u)
        low+=1.82*sin(u);hi+=.52*sin(u)
        boom=.792*sin(u)-.22*sin(2*u)
        pend+=6.7*sin(u-.07)+.86*sin(2*u)
        sway=1.83*sin(u);twist=3.8*sin(u)
        fan=90*t;gauge=60*t
    elif g==1:
        close=bell(t,.0,.30,.56);open_=bell(t,.34,.61,.96);sweep=bell(t,.015,.48,.96)
        low+=-11*close+4.32*open_
        hi+=-8*close+5.1*open_
        neck=1.3*open_;yaw=-8.6*sweep+3*bell(t,.60,.84,1)
        roll=2.26*sweep;z=.106*open_-.118*close
        boom=5.7*sweep
        pend+=-11.2*sin(1.87*u)*sin(pi*t)
        twist=20*sweep;sway=-7*sweep;mass=1+.24*open_;fan=135*t;gauge=60*t
    elif g in (20,0,21):
        f=i if g==0 else 0
        if g==20:
            # Unlock the suspension first. Lift on planted feet, then shift
            # into the first diagonal. The rise precedes horizontal travel.
            q=smooth((t-.493)/.507);prep=bell(t,.035,.384,.977)
            lift0=curve(t,(0.,0.),(.135,-.039),(.654,.274),(.856,.221),(1.,.146))
        elif g==21:
            # The springs take up the stop after both fore shoes have found
            # the floor. Settle below standing height and return to neutral.
            q=1.-smooth(t/.492);prep=bell(t,.0,.271,.794)
            lift0=curve(t,(0.,.146),(.327,.194),(.717,-.136),(.942,.018),(1.,0.))
        else:q=1.;prep=0.;lift0=.146
        phase=TAU*f/10;slow=TAU*f/20
        x=.077*sin(2*phase)*q+(-.189 if g==20 else .163)*prep
        y=.101*sin(phase)*q
        z=lift0+.083*cos(2*phase+.38)*q
        roll=2.733*sin(phase+.27)*q
        pitch=1.689*sin(phase*2-.2)*q+(-1.92 if g==20 else 3.58)*prep
        yaw=-2.4*sin(phase)*q
        low+=q*(-2.8+2.15*sin(phase*2-.6));hi+=q*(-2.33+.86*sin(phase-.145))
        boom=q*(.9+1.23*sin(2*phase-.9))+1.6*prep
        pend+=q*(11.28*sin(slow-.73)+3.2*sin(phase-1.32))+(-12 if g==20 else 13)*prep
        sway=q*4.1*sin(phase-.87);twist=q*8.6*sin(phase-.74)
        mass=1+.32*q;drift=q*.198;fan=180*t;gauge=120*t
        for name,(_,_,_,_,fore,sg) in feet.items():
            a,b,c,d,e=walk(f,name,fore,sg)
            # Hold the supporting diagonal through the entire brake. The
            # opposing pair lands before the machine compresses its springs.
            lift=.102*bell(t,.459,.757,1.) if g==20 and fore*sg>0 else 0.
            shoe[name]=(q*a,q*b,q*c+lift,q*d,q*e)
    elif g in (7,8):
        turn=t if g==7 else 1-t
        heading=-61*turn
        z=-.103*sin(pi*turn);roll=2.68*sin(pi*turn)
        x=-.09*sin(pi*turn);low-=5*turn;hi-=2.6*turn
        pend+=7*turn;twist=(1 if g==7 else -1)*15*sin(pi*turn)
        sway=(1 if g==7 else -1)*14*sin(pi*turn)
        for name,(ank,_,_,_,fore,sg) in feet.items():
            # Alternate diagonal supports. The unweighted foot turns in world space.
            if fore*sg<0:
                aim=.50*(smooth(turn*3)+smooth(turn*3-2))
                k=max(0,sin(3*pi*turn))
            else:
                aim=smooth(turn*3-1)
                k=max(0,-sin(3*pi*turn))
            lag=rad(-61*aim-heading)
            shift=Q(Z,lag)@ank-ank
            shoe[name]=(shift.x,shift.y,.261*k,0,math.degrees(lag))
    elif g in (11,12,13,18,30,32):
        special=g in (18,30,32);direction={11:1,12:0,13:-1,18:0,30:1,32:-1}[g]
        # Preload the rear links. The leading feet step first and plant before
        # the hinge takes the load. A smaller second chew belongs to the same
        # melee impulse, never another damage event or roll.
        wind=bell(t,.0,.209,.394)
        snap=curve(t,(0,0),(.205,0),(.452,.979),(.5,1),(.603,.805),(.714,.923),(.814,.547),(.961,0))
        retrieve=bell(t,.669,.857,1.)
        wide=bell(t,.058,.293,.462)
        second=bell(t,.563,.705,.816)
        shut=curve(t,(0,0),(.329,0),(.492,1),(.526,1),(.626,.401 if special else .147),(.714,.974),(.781,.961),(.89,.21 if not special else .993),(1,0 if not special else 1))
        x=-.347*wind+(1.403 if direction else 1.704)*snap-.068*retrieve
        y=(.396*direction if direction else .346)*snap
        z=-.261*wind+(-.211+direction*.249)*snap-.104*retrieve-.092*second
        pitch=1.98*wind+(3.22-12.98*direction)*snap+2.17*retrieve+1.83*second
        yaw=(direction*16.3 if direction else 5.84)*snap
        roll=-direction*3.5*snap+1.31*second
        neck=2.13*wide+(5.54*direction-.89)*snap-2.02*retrieve+1.41*second
        hi=26.5+(8.17 if special else 6.04)*wide-(11.01 if special else 11.67)*shut
        low=28+(6.165 if special else 5.31)*wide-(12.48 if special else 12.83)*shut
        boom=5.96*wide+7.66*snap+1.71*retrieve+1.1*second
        pend+=-11.02*wind+14.13*snap-14.7*retrieve+7*bell(t,.782,.899,1)
        sway=-direction*9.0*snap;twist=6*sin(2*u)*sin(pi*t)
        mass=1+.65*wind+.694*snap+.52*second;drift=.29*snap;fan=180*t;gauge=120*t
        for name,(ank,hip,l1,l2,fore,sg) in feet.items():
            q=t+.016*sg
            thrust=curve(q,(0,0),(.157,0),(.396,1),(.735,1),(.955,0))
            h=bell(q,.157,.298,.396)+bell(q,.735,.846,.955)
            k=(.942 if direction else 1.27)
            if fore>0:shoe[name]=(k*thrust,(.336*direction if direction else .205)*thrust,.328*h,-6.67*h,(direction*9.4 if direction else 3.)*thrust)
    elif g is None:
        hi=15.49+.34*sin(u);low=15.52+.492*sin(2*u)
        x=.073*sin(u);roll=1.14*sin(u);z=-.072+.07*cos(u)
        boom=.49*sin(u);pend=-5.4+4.7*sin(u)
        mass=1.39+.26*sin(u);fan=90*t;gauge=12*sin(u)
    elif g==31:
        press=bell(t,0,.265,.436);kick=bell(t,.214,.465,.743);return_=bell(t,.5,.703,.974)
        discharge=curve(t,(0,0),(.274,0),(.44,1),(.517,.97),(.86,.52),(1,.57))
        x=.281*press-.397*kick+.162*return_
        z=-.27*press+.14*kick-.123*return_
        pitch=5.16*press-4.46*kick+2.811*return_
        hi=15.49+19.29*discharge;low=15.52+17.84*discharge+2.31*return_+2.31*smooth(t)
        neck=2.52*kick;boom=7.59*kick+.521*return_;pend+=14*press-15*kick+11*return_
        mass=1+1.14*kick;drift=.12*press;fan=180*t;gauge=120*t
    elif g in [3,4]:
        p=bell(t,0,.35,.885);rebound=bell(t,.465,.74,1)
        if g==3:
            x=-.416*p+.142*rebound;z=.152*p-.15*rebound
            pitch=-5.62*p+3.2*rebound;roll=-5.8*p;yaw=4.36*p
            hi+=5*p-3*rebound;low+=4*p-5*rebound
        else:
            x=-.146*p;z=-.342*p+.066*rebound;roll=1.25*p
            pitch=5.9*p;hi-=10.32*p;low-=12.74*p
        boom=3.6*p;pend+=-14.73*p+13.6*rebound;mass+=.57*p;fan=45*t;gauge=60*t
    elif g==5:
        hit=bell(t,0,.145,.331);fall=curve(t,(0,0),(.18,0),(.507,1),(.623,.878),(.824,1))
        finish=smooth((t-.50)/.44)
        z=.09*hit-1.146*fall-.028*finish
        x=-.311*hit-.132*fall;y=-.197*fall
        roll=-4.74*hit+10.59*fall;pitch=-5.24*hit+2.53*fall
        yaw=-11.5*fall
        hi+=5.1*hit-11.72*fall;low+=3.3*hit-12.96*fall
        neck=2*hit+2.44*fall;boom=5*hit-2.46*finish
        pend=-6.5-17.6*hit+21*sin((t-.23)*15)*sin(pi*t)-17.5*finish
        sway=-7*hit-45*finish;twist=47.5*finish
        mass=(1+.9*hit+.56*fall)*(1-smooth((t-.44)/.52))
        lamp=1-.93*finish
        fan=132*smooth(t/.707);gauge=125*smooth(t/.774)
        for name,(ank,hip,l1,l2,fore,sg) in feet.items():
            q=smooth((t-(.19 if sg<0 else .284))/.325)
            shoe[name]=(fore*q*.735-.19*fall,sg*q*.53+.14*fall,.155*hit if fore>0 else 0.,0,sg*q*19.6)
    return locals()
def animate(scene,obj,up,feet,out):
    b=obj.pose.bones
    f=1;groups=[];startclock=0.
    scene.render.fps=FPS
    def keypose(k,loc=(0,0,0),angles=(0,0,0),scale=(1,1,1),channels=('location','rotation_euler')):
        p=b[k];p.location=loc;p.rotation_euler=tuple(rad(t) for t in angles);p.scale=scale
        for name in channels:p.keyframe_insert(data_path=name,frame=f,group=k)
    meshes={o.parent_bone:o for o in scene.objects if o.type=='MESH' and o.parent_bone.startswith('Steam.')}
    light=next(o.data for o in scene.objects if o.name.startswith('Working lantern'))
    original=light.energy
    bulbs=[m.node_tree.nodes.get('Principled BSDF').inputs['Emission Strength'] for m in bpy.data.materials if m.name[:2] in ('14','15','16') and m.node_tree.nodes.get('Principled BSDF')]
    watts=[v.default_value for v in bulbs]
    furnaces=[(d,d.energy) for d in bpy.data.lights if d.name.startswith('Inside light • ')]
    import steamwork,pressure
    pilot=pressure.pilot(scene,obj,up) if up else []
    coals=next((m.node_tree.nodes['Incandescent fuel'].inputs['Emission Strength'] for m in bpy.data.materials if m.name.startswith('20   |')),None)
    # Mesh origins are at the centre of each animated meniscus and bolus.
    # Baking those centres now keeps the keyed transforms local to the rig.
    bubbles=[];bolus=[]
    for part in scene.objects:
        if not part.name.startswith(('Viscous blister ','Adhesive ')):continue
        c=sum([v.co for v in part.data.vertices],V())/len(part.data.vertices)
        part.data.transform(M.Translation(-c))
        part.location=c
        if part.name.startswith('Viscous'):
            j=int(part.name[-2:])
            sign=1 if part.name[-3]=='R' else -1
            bubbles.append((part,c,j,sign))
        else:
            bolus.append((part,c))
    assert len(bubbles)==(0 if up else 11)
    assert len(bolus)==(0 if up else 8)
    def pump(state):
        t=state['t'];u=state['u']
        # The pressure lags jaw closure. Bubbles swell in place, ease upward
        # against the sight glass and shrink back into the opaque mass.
        pulse=state.get('shut',0)
        for o,c,j,sign in bubbles:
            phase=TAU*((j*.618+sign*.139)%1)
            w=u+phase;z0=c.z-TANK_Z;x0=c.x+1.032
            flow=.5+.5*sin(w-.51*cos(w))
            strength=1-.68*abs(z0)/.38
            x=x0+.021*(sin(w)-sin(phase))+.018*pulse
            z=z0+strength*(.083*(flow-.45)+.048*pulse)
            r=sqrt(max(0,1-(x/.554)**2-(z/.554)**2))
            dy=-.096+.554*r+.009*sin(x*18+z*13)*sin(x*12-z*9)+.005*cos(x*27+z*15)
            size=.914+.224*sin(w-.43)+.117*sin(2*w+1.11)+.112*pulse
            o.location=(-1.032+x,sign*(1.032+dy),TANK_Z+z)
            o.scale=(size*(1+.072*sin(w)),size*(.833+.33*flow),size*(1-.115*sin(w)))
            o.keyframe_insert(data_path='location',frame=f,group='Sight glass')
            o.keyframe_insert(data_path='scale',frame=f,group='Cohesion')
        for j,(o,c) in enumerate(bolus):
            q=(.012*(j%4))
            amount=0 if g not in (18,30,32) else curve(t,(0,0),(.20+q,0),(.4+q,1),(.55,.985),(.69,.625),(.818,0),(1,0))
            o.hide_render=amount<.001
            o.keyframe_insert(data_path='hide_render',frame=f,group='Capture')
            volume=max(.0002,amount)
            o.scale=(volume,volume*(1+.081*sin(2*u+j)),volume*(1+.23*sin(u*1.51+j)))
            o.location=c+V((-.161*(1-amount),0,.115*amount)) if amount else c
            o.keyframe_insert(data_path='scale',frame=f,group='Capture')
            o.keyframe_insert(data_path='location',frame=f,group='Capture')
    for g,name,N in CLIPS:
        start=f;tag='%02d'%g if g is not None else 'ART'
        scene.timeline_markers.new(tag+'  |  '+name,frame=f)
        for i in range(N):
            p=state(g,i,N,up,feet)
            if not up:pump(p)
            def val(*k):return tuple(p[q] for q in k)
            keypose('Ground',angles=(0,0,p['heading']))
            keypose('Hull',val('x','y','z'),val('roll','pitch','yaw'))
            for k,j in [('Neck',-p['neck']),('Maxilla',26.5-p['hi']),('Mandible',p['low']-28),('Derrick',-p['boom'])]:
                keypose(k,angles=(0,j,0),channels=['rotation_euler'])
            keypose('Pendulum',angles=(p['sway']-p['roll'],p['pend']+p['boom']-p['pitch'],p['twist']),channels=['rotation_euler'])
            keypose('Flywheel',angles=(0,p['fan'],0),channels=['rotation_euler'])
            for sign,side in [(-1,'L'),(1,'R')]:
                ang=steamwork.angle(g,p['t'],sign,p.get('shut',0)) if up else p['gauge']
                keypose('Gauge.'+side,angles=(0,ang,0),channels=['rotation_euler'])
            if up:
                pressure.pulse(p,pilot,f,p['t'],p['lamp'],p.get('shut',0.))
                intensity=p['lamp']*(.89+.11*sin(p['u']*2.)+.021*sin(p['u']*5.))*(1+.44*p.get('shut',0))
                for light0,watts0 in furnaces:
                    light0.energy=watts0*intensity;light0.keyframe_insert(data_path='energy',frame=f)
                coals.default_value=1.067*intensity;coals.keyframe_insert(data_path='default_value',frame=f,group='Firebox')

            for k,(dx,dy,dz,angle,yaw) in p['shoe'].items():keypose(k,(dx,dy,dz),(0,angle,yaw))
            for j,(k,mesh) in enumerate(meshes.items()):
                sign=1 if '.R.' in k else -1
                # Five parcels of steam interleave and lose density as they spread.
                time=(p['t'] if g in [0,2,None] else i/(N-1))*(1 if N>=14 else .5)
                age=(int(k[-1])*.2+time+(.119 if sign>0 else .022))%1
                puff=V((-.371*age-.245*age**1.43*sin(10*age+sign)-age*p['drift'],
                        sign*(.07*age+.143*age*sin(7*age)),(1.61 if up else 1.429)*age-.054))
                size=.643+1.369*age
                vol=(size*(.84+.49*age),size*(.78+.52*age),1.066+.49*age)
                keypose(k,puff,(4*sign,age*-31,age*75),vol,['location','scale','rotation_euler'])
                alpha=min(1.,p['mass']*1.043*smooth(age/.072)*(1-smooth((age-.253)/.736))**1.318)
                mesh.color=(1,1,1,alpha);mesh.keyframe_insert(data_path='color',index=3,frame=f,group='Steam density')
            light.energy=original*p['lamp']*(1+.035*sin(p['u']*3));light.keyframe_insert(data_path='energy',frame=f)
            for lamp,wt in zip(bulbs,watts):
                lamp.default_value=wt*p['lamp'];lamp.keyframe_insert(data_path='default_value',frame=f,group='Lamp dimmer')
            f+=1
        frames=list(range(start,f,2 if g==0 else 1))
        groups.append(dict(group=g,label=name,lo=start,hi=f-1,frames=frames))
    scene.frame_end=f-1;scene.frame_set(1)
    obj.animation_data.action.name=scene['Unit']+' • fabrication score' if 'Unit' in scene else ('Copperjaw' if up else 'Devourer')+' • animation'
    for act in bpy.data.actions:
        for c in act.fcurves:
            for k in c.keyframe_points:k.interpolation='LINEAR'
    scene.frame_set(1)
    data={'unit':'Copperjaw' if up else 'Devourer','fps':FPS,'groups':groups}
    (out/(data['unit']+'.json')).write_text(json.dumps(data,indent=2)+'\n')
    note=bpy.data.texts.new('READ ME   |   Animator')
    note.write('RusMermaid   •   '+data['unit']+'    /    Original Factory 7B fan design\n\n')
    note.write('Five texture maps are packed. Three Foundry node groups use object coordinates. Four individual raised panels also use the Quarter UV layer.\n')
    note.write('Show overlays and select RIG in Pose Mode. Use the bone collections in Armature properties.\n')
    note.write('Ground turns the whole mechanism. Hull loads the suspension. Foot and Knee controls aim each two-link leg.\\n'.replace('\\n','\n'))
    note.write('Neck carries both cutters. Maxilla and Mandible are independently keyed about Y. The neutral jaw angles are 26.5° and 28° open. The closing stop is 14.7° per half.\n')
    note.write('Derrick and Pendulum can be retimed independently. Hidden Links follow their opposing pins. Each flue has five low-pressure parcels and fourteen larger ones. Switch to the Relief camera to see the high exhaust plume at frames 25–45.\n')
    if up:
        note.write('Gauge.L and Gauge.R drive independent connecting rods, piston slides and cut-off valves. The crossheads use built-in mathematical expressions. No scripts need to be enabled.\\n'.replace('\\n','\n'))
        note.write('The steam window and banked pilot illuminate the chamber and the very back of the mouth. These are internal heat and pressure.\\n'.replace('\\n','\n'))
    else:
        note.write('The left side alone has a slime bulb. The opposite side has a dry regulator. Inspect the mouth strands on frames 114–128 and 165–184.\\n'.replace('\\n','\n'))
    note.write('Group numbers in the following shot list identify art. A listed shot does not imply a gameplay trigger.\n\n')
    for row in groups:note.write('%3d – %3d    %s    %s\n'%(row['lo'],row['hi'],str(row['group']) if row['group']!=None else 'art',row['label']))
    return groups
