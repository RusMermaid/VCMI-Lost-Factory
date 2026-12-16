"""Copperjaw's working single-expansion steam plant.
The crosshead has an analytic slider-crank driver on its local Y. The
conrod is a rigid forging tracked to the wrist pin. All lengths are fixed.
"""
from shop import *
from math import exp
OBLIQUE=-14.5
STROKE=.154
ROD=.407
INCLINATION=Q(Y,rad(OBLIQUE))
ALONG=INCLINATION@Z
ACROSS=INCLINATION@X
REST=sqrt(ROD**2-STROKE**2)
FLY=V((-1.014,0,2.765))

def baking(s):
    """Add a driver to a local linear axis. Uses simple expressions only."""
    for key in ('L','R'):
        rot='Gauge.'+key
        for name,expr in [
            ('Slide.'+key, 'sqrt(%.10f - %.10f * cos(theta)*cos(theta)) - %.9f * sin(theta) - %.12f'%(ROD**2,STROKE**2,STROKE,REST)),
            ('Pilot slide.'+key,'.053 * sin(theta + .428)')]:
            joint=s.pose.bones[name]
            f=joint.driver_add('location',1)
            drv=f.driver;drv.type='SCRIPTED'
            var=drv.variables.new();var.name='theta';var.type='SINGLE_PROP'
            var.targets[0].id=s;var.targets[0].data_path='pose.bones["'+rot+'"].rotation_euler[1]'
            drv.expression=expr
            joint.lock_location=(True,False,True)
            joint.lock_rotation=(True,True,True);joint.lock_scale=(True,True,True)
        s.pose.bones[rot].lock_rotation=(True,False,True)
        s.pose.bones[rot].lock_location=(True,True,True)
    bpy.context.view_layer.update()

def setup(s):
    for key,side in [('L',-1),('R',1)]:
        a=FLY+side*1.032*Y
        s.bone('Gauge.'+key,a,a+Y*.35,'Hull','Steam plant')

def coal_material(ret,mk,node,port,noise,ramp,op):
    import pressure
    pressure.surfaces(ret,mk,node,port,noise,ramp,op)
    m,t,o=mk('20   |   Pilot fire',(.172,.023,.001),0,.54)
    tc=node(t,'TexCoord',-1340,180,'Grate coordinates').outputs['Object']
    ground=noise(t,tc,7.81,3,-1060,274,'Banked coal')
    fine=noise(t,tc,26.,2,-1060,-83,'Ash crust')
    value=op(t,'ADD',op(t,'MULTIPLY',ground,.74,-776,305),op(t,'MULTIPLY',fine,.26,-776,123),-525,176)
    col=ramp(t,[(.352,(.026,.0007,.0002)),(.459,(.297,.018,.0007)),(.488,(.725,.064,.002)),(.572,(1.,.226,.003)),(.668,(1.,.595,.035))],value,-318,187,'Low pilot')
    p=node(t,'BsdfPrincipled',286,130,'Incandescent fuel')
    for name,v in [('Base Color',(.041,.001,0.,1.)),('Roughness',.76),('Emission Color',col),('Emission Strength',1.685)]:port(t,v,p.inputs[name])
    port(t,p.outputs[0],o.inputs[0]);ret['embers']=m
    m,t,o=mk('21   |   Heat-worn lip',(.184,.028,.009),.84,.286)
    p=node(t,'BsdfPrincipled',326,168,'Inside steel')
    p.inputs['Base Color'].default_value=(.197,.04,.011,1)
    p.inputs['Metallic'].default_value=.812
    p.inputs['Roughness'].default_value=.423
    p.inputs['Emission Color'].default_value=(.089,.006,0.,1.)
    p.inputs['Emission Strength'].default_value=.444
    port(t,p.outputs[0],o.inputs[0]);ret['grate']=m

def lamp(s,key,position,power,r):
    d=bpy.data.lights.new('Inside light • '+key,'POINT')
    d.energy=power;d.shadow_soft_size=r;d.color=(1.,.108,.013)
    o=bpy.data.objects.new('Firebox • '+key,d)
    o.location=position
    s.link(o)

def throat(s,H):
    import pressure
    pressure.intake(s,H,lamp)

def plant(s,sign,key):
    n=Y*sign
    s.at('04a   Steam chest • '+key,'Hull')
    v=ALONG;h=ACROSS
    c=V((-1.032,sign*1.032,2.82))
    o=FLY+n*1.032
    wheel='Gauge.'+key
    import pressure
    pressure.chest(s,c,n,key)
    # Two depth planes. The counterbalanced wheel turns behind the connecting rod.
    # Here the cylinder axis intentionally inclines towards the flue.
    s.disc('Hidden main bearing',o+n*.169,n,.095,.098,'iron',48,.007)
    s.disc('Crank journal',o+n*.209,n,.115,.037,'belly',44,.011)
    s.at('04b   Crankshaft & wheel • '+key,wheel)
    s.turn('Flywheel • copper drum',o,n,[(.208,.246),(.213,.319),(.241,.347),(.303,.347),(.329,.329),(.331,.263),(.291,.246)],'copper',72,True,.007)
    for depth,radius,thick,finish in [(.234,.343,.012,'polish'),(.304,.338,.015,'gold'),(.329,.266,.013,'old')]:
        s.tor('Wheel running groove',o+n*depth,n,radius,thick,finish,64,10)
    for d in range(0,360,60):
        u=rot(h,n,d);w=n.cross(u)
        rings=[]
        for i in range(17):
            t=i/16
            ex=.036-.017*sin(pi*t)
            pos=o+n*.274+u*(.072+.204*t)+w*(.081*sin(pi*t/1.71))
            rings.append([pos+w*p*ex+n*q*.037 for p,q in [(1,0),(1,.66),(.66,.94),(-.66,.94),(-1,.68),(-1,-.59),(-.6,-.92),(.71,-.92),(1,-.52)]])
        s.loft('Cast S spokes',rings,'gold',.003,True)
        s.bolt(o+n*.333+u*.297,n,.019,'iron','Flywheel fastener',False)
    s.disc('Crank • hub',o+n*.309,n,.11,.136,'iron',48,.012)
    s.tor('Crank shoulder',o+n*.361,n,.091,.014,'gold',36,10)
    # Heavy crescent opposite the pin. Its motion reads even in a 15 px wheel.
    rings=[]
    for angle in range(-52,53,2):
        tang=rot(-h,Y,angle);width=cos(rad(angle*1.5))
        rings.append([o+tang*r+n*d for r,d in [
            (.204-.108*width,.325),(.265,.314),(.272,.352),
            (.268,.38),(.248,.397),(.221-.102*width,.397),(.202-.108*width,.377)]])
    s.loft('Crescent counterweight',rings,'polish',.007,True)
    s.tube('Counterweight gilt edge',[row[4] for row in rings],.012,'gold',10)
    for ang in [-31,31]:
        s.bolt(o+rot(-h,Y,ang)*.211+n*.399,n,.022,'gold','Balance screw',False)
    wrist=o+v*REST+n*.579
    pin=o+h*STROKE+n*.579
    s.beam('Crank arm',o+n*.367,pin-n*.212,.073,.145,'copper',.013,n,.073,.104)
    s.disc('Crank pin boss',pin-n*.223,n,.076,.068,'gold',32,.009)
    s.disc('Crank pin',pin-n*.081,n,.035,.243,'old',32,.004)
    # The guide bearing and the rotary oil channel are fixed in the body.
    s.at('04c   Cylinder & crosshead • '+key,'Hull')
    for across in [-1,1]:
        p=o+h*.128*across+n*.481
        s.cyl('Crosshead rail',p+v*.164,p+v*.71,.018,'gold',20,.004)
        s.disc('Rail seat',p+v*.176,v,.026,.020,'polish',18,.005)
        s.beam('Crosshead strut',p+v*.641,p+v*.724+h*.071*across,.049,.061,'old',.008,n)
    head=o+v*.699+n*.481
    s.turn('Steam cylinder',head,v,[(-.01,.079),(.021,.117),(.048,.122),(.066,.114),(.301,.108),(.346,.124),(.382,.124),(.411,.097),(.423,.055),(.423,.047),(.012,.047),(-.01,.048)],'copper',40,True,.004)
    for z,r,w,k in [(.019,.122,.034,'gold'),(.059,.12,.017,'iron'),(.22,.115,.014,'old'),(.337,.126,.022,'polish'),(.373,.134,.037,'gold')]:
        s.band('Barrel retaining ring',head+v*z,v,r,w,.042,k,32,.004)
    s.turn('Connecting head',head,v,[(-.004,.051),(.018,.126),(.059,.147),(.108,.152),(.14,.133),(.111,.121),(.065,.119),(.03,.102)],'polish',36,True,.006)
    s.tor('Cylinder head bead',head+.109*v,v,.152,.012,'gold',36,10)
    for side in [-1,1]:
        p=head+v*.12+h*.116*side
        s.cyl('Cylinder shoe',p,n*(-.181)+p,.055,'belly',24,.006)
        s.bolt(p+n*.061,n,.032,'gold','Cylinder lock')
    s.band('Piston gland',head-v*.013,v,.073,.044,.028,'polish',32,.006)
    s.tor('Piston packing',head-v*.03,v,.064,.012,'gold',32,9)
    s.disc('Steam valve • cap',head+v*.433,v,.066,.045,'gold',16,.005)

    # The cylinder ram slides strictly along v. A scripted simple expression
    # with one bone input makes the slider fully editable without add-ons.
    slide=s.bone('Slide.'+key,wrist,wrist+v*.218,'Hull','Steam plant')
    pilot=o-.261*h+n*.488+v*.512
    bypass=s.bone('Pilot slide.'+key,pilot,pilot+v*.134,'Hull','Steam plant')
    arm=s.bone('Connecting rod.'+key,pin,wrist,wheel,'Links')
    s.follow.append((arm,slide))
    s.at(parent=slide)
    seat=wrist-n*.098
    s.cyl('Live piston rod',seat,seat+v*.512,.04,'gold',32,.004)
    s.disc('Live piston • lower lip',seat+v*.067,v,.049,.037,'old',32,.004)
    s.block('Wrist slider',seat,(.206,.062,.091),'polish',.012,INCLINATION)
    s.disc('Wrist axle',seat+n*.037,n,.032,.132,'old',32,.005)
    for j in [-1,1]:
        s.band('Guide bush',seat+h*(j*.128),v,.04,.091,.017,'copper',28,.004)
    s.at('04d   Main rod • '+key,arm)
    direction=(wrist-pin).normalized()
    w0=n.cross(direction).normalized()
    path=[]
    for i in range(17):
        t=.146+.711*(i/16);w=.041+.045*(2*t-1)**2
        p=lerp(pin,wrist,t)
        path.append([p+w0*w*u+n*k for u,k in [(-1,-.031),(1,-.031),(1,.024),(.80,.034),(.55,.041),(-.55,.041),(-.80,.034),(-1,.024)]])
    s.loft('Connecting rod • drop forging',path,'gold',.006,True)
    s.beam('Rod oil channel',lerp(pin,wrist,.142)+n*.041,lerp(pin,wrist,.883)+n*.041,.011,.028,'old',.003,n,.012,.018)
    for p,r in [(pin,.09),(wrist,.076)]:
        s.band('Wrist bearing',p,n,r,.092,r-.037,'gold',36,.006)
        s.disc('Wrist bearing seal',p+n*.054,n,r*.711,.026,'polish',32,.006)
        s.bolt(p+n*.07,n,r*.47,'copper','Wrist bearing bolt',False)
    # A second, narrower valve stem and disconnect next to the cylinder.
    s.at('04c   Cylinder & crosshead • '+key,'Hull')
    s.disc('Slide valve housing',pilot+v*.156,v,.066,.185,'gold',20,.009)
    s.disc('Pilot gland',pilot+v*.095,v,.077,.027,'polish',20,.005)
    s.at(parent=bypass)
    s.cyl('Pilot valve stem',pilot-v*.085,pilot+v*.151,.029,'chrome',20,.004)
    s.disc('Pilot valve stop',pilot-v*.054,v,.054,.047,'belly',24,.006)
    s.disc('Pilot cross pin',pilot-v*.073,n,.043,.116,'gold',18,.006)
    s.at(parent='Hull')
    loop=head+v*.349-h*.113
    to=pilot+v*.196
    s.tube('Live steam balance pipe',cubic([loop,loop-h*.186,to-h*.153,to]),.038,'shine',18)
    port=head+v*.337+h*.092
    gasket=c+X*.46+n*.145+Z*.331
    flow=cubic([port,port+X*.38+n*.026,gasket+n*.27+Z*.238,gasket],28)
    s.tube('Steam to jaw chest',flow,.049,'copper',20)
    for i in [2,8,18,26]:
        s.disc('Steam pipe nut',flow[i],flow[i+1]-flow[i-1],.063,.049,'gold',10,.006)

def angle(g,t,sign,shut=0):
    # An integral number of full revolutions per loop. The two pistons are
    # quartered to avoid dead centres. Normal idle is a single revolution.
    clock={0:2,2:1,None:1,7:.5,8:.5,20:1,21:1,18:2,30:2,32:2}.get(g,1)
    if g==5:clock=.69
    base=28+(90 if sign>0 else 0)
    progress=(.5-.5*cos(pi*min(1.,t*1.27))) if g==5 else t
    return base+clock*360.*(progress-.093*sin(TAU*t)-.023*sin(TAU*2*t) if g not in (0,2,5,None) else progress-.025*sin(TAU*t))+shut*21.6
