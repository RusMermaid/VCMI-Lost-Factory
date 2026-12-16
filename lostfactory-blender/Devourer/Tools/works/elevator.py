"""The lantern escalator. An endless pair of pin chains carries eighteen
individually levelled platforms. The empty return run passes underneath.
The upper shutter encloses each lamp before a fresh one arrives at the toe.
"""
from shop import *
import math
import lanterns
from lanterns import ease
CLOCK=30
MAP_COUNT=25
COUNT=18
ADVANCE=9
RUN=7
TURN=2
A=V((0.,-4.394,2.533))
PITCH=V((0.,.926,.717))
B=A+PITCH*RUN
AXIS=PITCH.normalized()
NORMAL=X.cross(AXIS)
R=PITCH.length*TURN/pi
TOE=A-NORMAL*R
TOP=B-NORMAL*R
UPPER=TOP+R*Z
# Centres of the marked tread and its actual loading surface.
SOLE=Z*.161
OFFSET=SOLE-Y*.058
LAMP=A+OFFSET+lanterns.HOOK
DECK=UPPER.z+SOLE.z
GATE=3.352
STORE=4.339
STAGE=V((0.,STORE,DECK))+lanterns.HOOK
DIST=1.859
ROTARY=STAGE+Y*1.382+Z*DIST
def index(t):return ease((t-.495)/12.44)
def carriage(t):
    if t>=CLOCK:return STAGE
    angle=index(t)*TAU/3.
    return STAGE+V((sin(angle)*DIST,0.,(1.-cos(angle))*DIST))
def intake(t):return ease((t-2.57)/3.99)*(1.-ease((t-16.64)/5.65))
SHAFT=V((5.457,2.185,3.148))
ECCENTRIC=.804
CRANK=SHAFT+X*.823
BIGEND=CRANK
ROD=2.77
PORT=V((-3.948,-3.509,7.355))
PUMP_TIP=PORT.copy()
BAYS=[-.607,1.595,3.746]
GUIDE=V((-4.544,2.526,11.31))
SECONDARY=V((-4.544,4.708,11.723))
def sprag(sign):return 'east' if sign>0 else 'west'
def door(sign):return 'Storage • '+sprag(sign)
def plunger(sign,j):return 'Pressure '+sprag(sign)+' '+str(j+1)
def shoe(i):return 'Platform %02d'%(i+1)
def link(i):return 'Chain link %02d'%(i+1)
def route(q):
    u=q%COUNT
    if u<RUN:return A+PITCH*u
    u-=RUN
    if u<TURN:
        a=u*pi/TURN
        return TOP+R*(NORMAL*cos(a)+AXIS*sin(a))
    u-=TURN
    if u<RUN:return B-NORMAL*R*2-PITCH*u
    a=(u-RUN)*pi/TURN
    return TOE-R*(NORMAL*cos(a)+AXIS*sin(a))
def travel(t):return t*ADVANCE/CLOCK
def throw(angle):
    pin=CRANK+ECCENTRIC*(Y*cos(angle)+Z*sin(angle))
    guide=CRANK+Z*(ECCENTRIC*sin(angle)+sqrt(ROD**2-(pin.y-CRANK.y)**2))
    return pin,guide
def stroke(t):
    return -TAU*t/CLOCK+.063*sin(2*TAU*t/CLOCK)
def wave(t,j,sign):
    return .606*(.5-.5*cos(TAU*t/CLOCK-TAU*j/3.+sign*.283))**2.62
def shutters(t):
    return ease((t-17.546)/4.011)*(1.-ease((t-27.166)/2.321))
# The transfer occurs at the upper tangent, where the path is horizontal.
TANGENT=RUN+math.atan2(AXIS.z,AXIS.y)*TURN/pi
def load(t):
    if t>=CLOCK:return LAMP
    q=travel(t)
    if q<=TANGENT:return route(q)+OFFSET+lanterns.HOOK
    p=UPPER+OFFSET+lanterns.HOOK
    # Match the forward component of the chain at the stripping comb, then
    # accelerate into the housing and come gently to rest.
    x=min(1.,(q-TANGENT)/(8.159-TANGENT))
    return p+Y*((STORE-p.y)*ease(x)+PITCH.length*(8.159-TANGENT)*x*(1.-x)**2)

def animation(scene,rig,up):
    scene.render.fps=20;scene.render.fps_base=3.
    scene.frame_start=1;scene.frame_end=CLOCK
    rig['Drive']='Continuous steam escalator. 18 articulated platforms in two linked chains with 36 pins apiece. The upper wheels run through 2¼ revolutions per delivery.'
    rig['Loop']='Town at 30 ticks and map at 25 ticks, both 4.5 seconds. Follow any single platform for two deliveries to see its complete circuit.'
    rig['Load']='Gearbox carries the lamp to the comb where horizontal rails feed it into a shuttered cabinet. The next lamp comes in from below.'
    bones=rig.pose.bones
    inv={b.name:b.bone.matrix_local.to_3x3().inverted() for b in bones}
    def move(n,p,f,g):
        t=bones[n];t.location=inv[n]@V(p)
        t.keyframe_insert(data_path='location',frame=f,group=g)
    def spin(n,a,f,g):
        t=bones[n];t.rotation_euler.y=a
        t.keyframe_insert(data_path='rotation_euler',index=1,frame=f,group=g)
    def orient(n,delta,rest,f,g):
        t=bones[n];t.rotation_mode='QUATERNION'
        q=t.bone.matrix_local.to_quaternion()
        r=q.inverted()@rest.rotation_difference(delta)@q
        r.make_compatible(t.rotation_quaternion)
        t.rotation_quaternion=r
        t.keyframe_insert(data_path='rotation_quaternion',frame=f,group=g)
    # Independent chamber and chain clocks. Extra subframes at the two
    # terminal wheels allow close scrutiny with frame stepping in Blender.
    ticks=sorted(set([j*.5 for j in range(2*CLOCK+1)]+[CLOCK*j/MAP_COUNT for j in range(MAP_COUNT+1)]))
    for i in range(COUNT):
        b=bones[shoe(i)]
        b.lock_rotation=(True,True,True)
        b.lock_location=(True,False,False)
        for t in sorted(set(ticks+[j+CLOCK for j in ticks])):
            q=travel(t)
            move(b.name,route(i+q)-route(i),t+1,b.name)
    # Short telescoping clevises accommodate the difference between straight
    # pitch and the chord length as each section rounds a chainwheel.
    for i in range(2*COUNT):
        c=route(i*.5);v=route((i+1)*.5)-c
        n=link(i)
        for t in sorted(set(ticks+[j+CLOCK for j in ticks])):
            q=travel(t)+i*.5
            first=route(q);sec=route(q+.5)
            move(n,first-c,t+1,n)
            orient(n,sec-first,v,t+1,n)
            b=bones[n];b.scale.y=(sec-first).length/v.length
            b.keyframe_insert(data_path='scale',index=1,frame=t+1,group=n)
    first,last=throw(0.)
    for t in ticks:
        f=1+t
        move('Unit lantern',load(t)-LAMP,f,'Lantern transfer')
        spin('Index pinion',index(t)*TAU/3.,f,'Indexing wheel')
        spin('Rotary rack',-index(t)*TAU/3.,f,'Indexing wheel')
        move('Received lantern',carriage(t)-STAGE,f,'Next station')
        move('Drawing gate',-X*intake(t)*3.202,f,'Next station')
        spin('Head sprocket',-travel(t)*pi/TURN,f,'Twin chains')
        spin('Foot sprocket',-travel(t)*pi/TURN,f,'Twin chains')
        for side in (-1,1):
            move(door(side),X*side*1.182*shutters(t),f,'Cabinet covers')
            for j in range(3):
                move(plunger(side,j),Z*wave(t,j,side),f,'Expansion chambers')
        theta=stroke(t)
        spin('Winding engine',theta,f,'Live steam')
        spin('Tail pinion',-theta*2,f,'Transmission')
        pin,wrist=throw(theta)
        move('Pitman',pin-first,f,'Live steam')
        move('Crosshead',wrist-last,f,'Live steam')
        orient('Pitman',wrist-pin,last-first,f,'Live steam')
        move('Exhaust',Z*.242*sin(pi*t/CLOCK)**6,f,'Release')
        if up:spin('Condenser fan',-theta,f,'Condenser')
    action=rig.animation_data.action
    action.name='Lantern escalator • '+scene.name.split(' | ')[0]
    for c in action.fcurves:
        for key in c.keyframe_points:key.interpolation='LINEAR'
        if 'Unit lantern' in c.data_path or 'Received lantern' in c.data_path:
            c.keyframe_points[-2].interpolation='CONSTANT'
        repeat=c.modifiers.new('CYCLES')
        if c.data_path.endswith('rotation_euler'):
            repeat.mode_before='REPEAT_OFFSET';repeat.mode_after='REPEAT_OFFSET'
    for f,title in [(1,'Fresh load'),(6,'Rack turns'),(13,'Second station'),(19,'Shutters opening'),(24,'Top platform'),(28,'Store lantern'),(30,'Latch and repeat')]:
        scene.timeline_markers.new(title,frame=f)
    scene.frame_set(1)
def colors(up):
    return ('copper','gold','seam','brass')if up else('bronze','shine','steel','nickel')


def platforms(m,up):
    paint,bright,dark,edge=colors(up)
    for i in range(COUNT):
        c=route(i)
        k=m.bone(shoe(i),c,c+Z*.276,'Hull','Escalator • level platforms')
        m.at('06  Moving platforms',k)
        m.block('Pressed tread',c+Z*.037,(3.073,.776,.213),dark,.036)
        m.block('Lower flange',c-Z*.108,(2.844,.568,.117),'seam',.028)
        m.block('Bright nosing',c-Y*.383+Z*.078,(3.063,.133,.133),('gold' if up else 'shine') if i%3==0 else ('copper' if i%3==1 else edge),.025)
        m.block('Deep apron',c-Y*.322-Z*.096,(2.955,.121,.212),paint,.021)
        m.block('Carrier rib',c-Y*.342-Z*.214,(2.044,.129,.072),'brass' if up else 'steel',.014)
        for j in range(-2,3):
            m.block('Crowned slats',c+X*.482*j+Z*.139,(.247,.671,.042),paint if j%2 else 'nickel',.009)
        for sign in (-1,1):
            m.block('Step cap',c+X*sign*1.27-Y*.313,(.251,.26,.332),paint,.048)
            m.bolt(c+X*sign*1.275-Y*.444,-Y,.071,edge,'Set bolts',False)
            for x in [.381,.829]:
                m.bolt(c+X*sign*x-Y*.38-Z*.099,-Y,.049,'seam','Tread rivet',False)
            m.disc('Roller axle',c+X*sign*1.527,X,.102,.382,'nickel',20,.008)
        if i%3==0:
            m.block('Golden clasp',c-Y*.394-Z*.095,(.681,.113,.207),'gold' if up else 'shine',.024)
            m.disc('Clasp centre',c-Y*.457-Z*.087,Y,.066,.059,dark,6,.007)
    for i in range(COUNT*2):
        a,b=route(i/2),route((i+1)/2)
        k=m.bone(link(i),a,b,'Hull','Two continuous pin chains')
        m.at('07  Pin chains',k)
        for sign in (-1,1):
            c=a+X*(1.646+.058*(i%2))*sign
            finish=bright if i%2 else 'seam'
            m.beam('Link cheeks',c,c+(b-a),.077,.18,finish,.023,X)
            m.disc('Chain roller',c,X,.147,.201,edge if i%2 else paint,20,.017)
            m.disc('Pivot',c+X*sign*.113,X,.083,.061,dark,12,.006)
            if i%2==0:
                m.bolt(c+X*sign*.134,X*sign,.072,bright,'Pivot cap',False)
    m.at('08  Escalator frame','Hull')
    for tip,name in [(TOE,'Foot sprocket'),(TOP,'Head sprocket')]:
        k=m.bone(name,tip,tip+X*.599,'Hull','Sprockets')
        m.parent=k
        m.disc('Drive shaft',tip,X,.147,4.503,'steel',32,.017)
        for sign in (-1,1):
            q=tip+sign*X*1.623
            m.band('Chain socket',q,X,R-.103,.197,.114,'seam',48,.012)
            for j in range(8):
                r=Y*cos(TAU*j/8)+Z*sin(TAU*j/8)
                m.beam('Chain tooth',q+r*(R-.173),q+r*(R-.033),.157,.142,edge,.011,X,.132,.102)
                if j%2==0:m.beam('Chain spoke',q+r*.086,q+r*(R-.199),.166,.149,paint,.022,X)
            m.disc('Roller',q+X*.079*sign,X,.211,.225,bright)
            m.port('End of shaft',q+X*.636*sign,X*sign,.251,edge,'deep',paint,.091,4)
        m.parent='Hull'
    # Open stringers allow the lifting run and the lower return to remain
    # distinct. The moving pin chain is visible above each diagonal.
    for sign in (-1,1):
        across=sign*X
        a,b=TOE+across*1.968,TOP+across*1.968
        m.beam('Chrome channel',a+AXIS*.227,b-AXIS*.227,.231,.396,dark,.047,X)
        m.beam('Running trim',a+NORMAL*.179,b+NORMAL*.179,.253,.061,bright,.014,X)
        m.beam('Return trim',a-NORMAL*.201,b-NORMAL*.201,.277,.072,paint,.017,X)
        for p in (a,b):
            m.band('Carrier hub',p,across,.523,.304,.256,paint,48,.026)
            m.band('Trim',p+across*.132,across,.469,.071,.089,edge)
            m.crown(p+across*.159,across,.387,8,.053,'seam','End screws')
        for k in range(1,7):
            p=a+PITCH*k
            m.bolt(p+across*.111,across,.091,edge,'Frame studs')
        # Stays and the side guides stop short of the receiving pocket.
        t=a-PITCH*.241+Z*.431
        end=b-PITCH*.267+Z*.437
        c=t+Z*.376+Y*.133
        v=end+Z*.376+Y*.133
        m.tube('Tubular guide',[a-Z*.354,a-Y*.453,a-Y*.587+Z*.214,t-Y*.281+Z*.204,c,v,end+Z*.216+Y*.414,end+Y*.468,b+Z*.348],.087,bright if up else 'steel',20)
        m.tube('Grip inlay',[c+Z*.074,v+Z*.074],.037,'gold' if up else 'shine',14)
        for j in (1,3,5):
            n=a+PITCH*j
            m.cyl('Supports',n,n+Z*.788,.061,paint,16)
            m.disc('Grip',n+Z*.749,Z,.091,.156,edge,16)
        m.block('Foot block',a-Z*.853,(.436,1.393,.716),'stone',.096)
        m.block('Escalator bearing',a-Z*.45,(.363,.932,.354),dark,.06)
        m.beam('Inclined footing',a+Y*.501-Z*.914,a+PITCH*3,.31,.491,paint,.049,X)
        m.beam('Guide post',a+PITCH*5-Z*4.864,a+PITCH*5,.392,.465,'steel',.053,X)
        m.beam('Cross brace',a+PITCH*4,a+PITCH*6-Y*.184-Z*2.613,.235,.223,paint,.036,X)
    m.block('Lower return tunnel',V((0.,-3.016,.818)),(3.75,2.489,.116),'seam',.041)
    m.block('Intake sill',(0.,-5.052,.923),(3.75,.382,.272),paint,.037)
    m.block('Footboard rim',(0.,-5.193,1.053),(3.747,.137,.084),edge,.019)
    for i in range(-5,6):
        m.block('Grille',(i*.314,-5.243,.931),(.138,.067,.196),'seam',.014)
    lanterns.cradle(m,up,A+OFFSET)


def receiver(m,up):
    paint,bright,dark,edge=colors(up)
    p=V((0.,GATE,DECK))
    m.at('04  High level store','Hull')

    m.block('Cabinet floor',p+V((0,.932,-.093)),(3.416,1.526,.168),'steel',.031)

    m.block('Threshold',p+V((0,.346,-.141)),(3.233,.312,.192),dark,.039)
    for i in (-1,0,1):
        m.block('Roller rail',p+V((i*.752,.91,-.025)),(.138,1.636,.067),edge,.014)
    for sign in (-1,1):

        q=p+V((sign*2.016,-.728,1.984))
        m.block('Armoured pocket',q,(1.262,.341,3.725),paint,.076)
        m.block('Dark chase',q-Y*.201,(.877,.116,3.648),dark,.055)
        m.block('Polished flashing',q-Y*.269,(.338,.068,3.487),bright,.018)
        for side in (-1,1):
            m.block('Slot',q-Y*.256+X*.365*side,(.096,.131,3.402),edge,.029)
            for z in (-1,1):
                m.bolt(q-Y*.325+Z*z*1.494+X*side*.237,-Y,.079,bright,'Sash pins',False)
        m.block('Inner liner',p+V((sign*2.141,.182,1.968)),(1.365,.089,3.739),'bronze',.034)
        m.block('Outer cheek',p+V((sign*2.627,-.157,1.962)),(.239,1.147,3.727),'steel',.036)
        q=p+V((sign*.588,0.,1.932))
        m.parent=m.bone(door(sign),q,q+Z*.578,'Hull','Transfer shutter')
        m.block('Plate',q,(1.174,.134,3.799),'seam',.018)
        m.block('Return',q-Y*.088,(1.033,.136,3.497),paint,.061)
        m.block('Sunken chevron',q-Y*.141,(.803,.132,3.13),'deep',.091)
        m.block('Strip',q-X*sign*.505-Y*.176,(.113,.171,3.468),edge,.019)
        for k in (-1,1):
            m.beam('Arrowhead moulding',q-X*.426*sign+Z*(k*1.336)-Y*.239,q+X*sign*.369-Y*.24,.083,.176,bright,.019,Y)
        m.port('Pivot boss',q-Y*.279,-Y,.341,'steel',paint,bright,.16,7)
        m.parent='Hull'
    # The fanlight and iron arch above the doors are part of the assembly hall.
    m.block('Lintel bed',(0.,2.846,DECK+3.934),(4.36,.591,.339),dark,.033)
    m.block('Weather strip',(0.,2.496,DECK+3.951),(4.395,.142,.133),bright,.017)

def gear(m,c,r,teeth,phase,spokes,body,rim):
    # Both pitch radii share the same 0.102 module. Leave a small backlash
    # at the flanks so paired teeth pass one another throughout the turn.
    m.band('Pitch ring',c,X,r-.109,.31,.214,body,64,.021)
    for sign in (-1,1):
        m.band('Balance rim',c+X*sign*.143,X,r-.166,.127,.105,rim,48,.017)
    for i in range(teeth):
        a=(i+phase)*TAU/teeth
        direction=Y*cos(a)+Z*sin(a)
        m.beam('Cast tooth',c+direction*(r-.161),c+direction*(r+.087),.243,.209,body,.013,X,.229,.096)
    m.disc('Boss',c,X,r*.245,.389,body)
    m.band('Concentric brass',c+X*.191,X,r*.291,.121,.113,rim)
    for i in range(spokes):
        a=i*TAU/spokes
        e=Y*cos(a)+Z*sin(a);l=-Y*sin(a)+Z*cos(a)
        m.beam('Tapered spoke',c+e*(.195*r)-l*r*.027,c+e*(r-.273)+l*.057*r,
            .224,.187*r,body,.032,X,.146,.094*r)
        m.bolt(c+X*.206+e*(r-.224),X,.064,'seam','Rim pins',False)

def crankcase(m,up):
    paint,bright,dark,edge=colors(up)
    m.at('10  Winding engine','Hull')
    h=SHAFT
    r=1.632
    p=h+Y*r*1.5
    m.block('Chock',(4.293,2.118,1.144),(1.468,2.095,.77),'stone',.073)
    m.block('Granite bearing seat',(4.293,2.118,1.613),(1.565,2.121,.223),'sand',.057)
    m.block('Engine frame',(4.291,2.117,2.587),(1.253,1.591,2.338),dark,.16)
    m.port('Overhung bearing',h-X*.532,X,.874,paint,'seam',edge,.333,10)
    m.cyl('Main shaft',h-X*1.737,h-X*.161,.273,'nickel')
    m.port('Pinion bed',p-X*.664,X,.739,dark,'seam',edge,.29,5)
    m.cyl('Tail drive',p-X*2.108,p-X*.161,.134,'nickel')
    # Horizontal cylinder projecting from the engine room. The smaller
    # wheel transmits power to an enclosed right-angle shaft in this casing.
    for j in (0,1,2):
        m.block('Furnace doors',(4.284,1.342,2.223+j*.371),(.941,.132,.202),paint,.039)
    m.block('Bedplate',(4.271,2.149,3.713),(1.291,1.67,.31),paint,.074)
    m.block('Secondary drive case',p-X*1.213,(1.323,1.794,2.213),'bronze',.114)
    m.block('Winder underframe',(4.345,3.974,1.586),(1.54,2.892,1.823),'stone',.104)
    for i in range(3):
        m.block('Break line',(4.393,3.958,1.012+i*.543),(1.574,2.818,.096),'sand',.021)
    m.parent=m.bone('Winding engine',h,h+X*.584,'Hull','Crankshaft')
    gear(m,h,r,32,0.,6,paint,bright if up else 'shine')
    m.disc('Crank boss',h+X*.248,X,.403,.079,edge)
    pin,guide=throw(0.)
    m.beam('Weighted web',h+X*.165-Y*.971,h+X*.165+Y*.923,.16,.694,'seam',.051,X,.16,.385)
    m.disc('Crank pin',pin-X*.247,X,.187,.762,'nickel')
    m.port('Counterpoise face',h+X*.235-Y*.804,X,.313,'steel',bright,dark,.161,4)
    m.port('Hub centre',h+X*.331,X,.31,dark,paint,edge,.197,6)
    m.parent=m.bone('Tail pinion',p,p+X*.388,'Hull','Crankshaft')
    gear(m,p,r*.5,16,.5,4,'steel',edge)
    m.disc('Driven shaft end',p+X*.272,X,.189,.116,bright,8)
    m.parent='Hull'
    # Clear the upper sweep of the rod and keep the guide in front of the
    # large wheel. Crosshead and big end remain at constant separation.
    q=BIGEND+Z*3.294
    m.block('Bed extension',q-X*1.614,(.766,.737,4.985),dark,.074)
    for i in [-1,1]:
        m.block('Slide trim',q-X*1.608-Y*.368+Z*i*.748,(.738,.186,1.119),paint,.059)
    for sign in (-1,1):
        t=q+Y*sign*.542-X*.38
        m.cyl('Slide bar',t-Z*1.795,t+Z*1.21,.086,'nickel',24)
        u=t+Y*sign*.318
        m.beam('Slide knee',t-Z*1.854,u-Z*1.839,.185,.162,paint,.021,X)
        m.beam('Slide knee',u-Z*1.856,u-X*.105-Z*1.432,.164,.141,paint,.022,Y)
        m.beam('Slide knee',u-X*.105-Z*1.432,u-X*1.346-Z*1.144,.164,.149,paint,.024,Y)
        m.beam('Truss tie',u-X*1.346-Z*1.144,u-X*1.346-Z*1.144-Y*sign*.752,.191,.221,paint,.024,X)
        m.block('Slide bar shoe',t-Z*1.839,(.264,.288,.245),bright,.037)
    a=BIGEND+Z*4.066-X*.38
    m.turn('Steam cylinder',a,Z,[(.003,.164),(.003,.398),(.099,.515),(.26,.556),(.378,.531),(.49,.606),(2.018,.606),(2.193,.557),(2.276,.433),(2.352,.281),(2.352,.164)],paint,52,True,.025)
    for z in [.189,.476,1.881,2.072]:
        m.band('Lagging hoops',a+Z*z,Z,.659,.134,.138,edge if z<.37 or z>2. else dark,44,.019)
    for j in range(10):
        b=a+X*.623*cos(TAU*j/10)+Y*.623*sin(TAU*j/10)
        m.cyl('Cylinder stays',b+Z*.187,b+Z*2.064,.049,bright,16)
    m.port('Steam dome',a+Z*2.339,Z,.416,'seam',paint,bright,.148,7)
    t=a+Z*1.6
    m.tube('Return steam',[t-X*.391,t-X*.719,t-X*1.234+Y*.398,t-X*1.688+Y*1.932,t-X*2.93+Y*1.943],.197,paint,24)
    m.port('Sight glass',a+Z*1.162-Y*.585,-Y,.374,edge,'slit','seam',.16,6)
    m.parent=m.bone('Pitman',pin,guide,'Hull','Steam engine')
    m.beam('Bearing bar',pin,guide,.187,.251,edge,.033,X,.17,.193)
    m.beam('Raised fillet',lerp(pin,guide,.146)+X*.071,lerp(pin,guide,.916)+X*.071,.108,.107,bright,.018,X)
    m.port('Big end',pin,X,.339,paint,'seam',edge,.257,8)
    m.bolt(pin+X*.167,X,.147,bright,'Cotter pin',False)
    m.port('Small end',guide,X,.256,paint,'seam',bright,.263,6)
    m.parent=m.bone('Crosshead',guide,guide+Z*.815,'Hull','Steam engine')
    m.block('Sliding saddle',guide-X*.38,(.22,.856,.437),dark,.046)
    for k in (-1,1):
        m.band('Slide bushing',guide-X*.38+Y*k*.542,Z,.174,.525,.073,paint,36)
    m.cyl('Ram',guide-X*.38,guide-X*.38+Z*2.362,.112,'nickel',28)
    m.disc('Rod end',guide-X*.38+Z*.255,Z,.194,.177,bright)
    m.disc('Side pin',guide-X*.192,X,.125,.489,'nickel')
    m.disc('Wrist pin',guide+X*.176,X,.109,.089,edge,8)
    m.parent='Hull'

def safety(m,up):
    paint,bright,dark,edge=colors(up)
    m.at('16  Steam relief','Hull')
    p=PORT
    m.turn('Live steam',p,Z,[(-1.459,.497),(-1.31,.61),(-1.214,.602),(-1.081,.411),(-.456,.391),(-.397,.544),(-.312,.553)],dark,52,False,.018)
    m.band('Check ring',p-Z*.42,Z,.582,.104,.216,bright)
    m.cyl('Valve stem',p-Z*.358,p+Z*.437,.091,'nickel',28)
    m.disc('Stop nut',p+Z*.443,Z,.239,.133,paint,8)
    m.parent=m.bone('Exhaust',p,p+Z*.348,'Hull','Release')
    m.turn('Check valve',p,Z,[(-.302,.104),(-.302,.446),(-.242,.603),(-.114,.618),(-.032,.384),(.071,.23),(.071,.104)],paint,44,True,.017)
    m.band('Lock ring',p-Z*.194,Z,.634,.121,.092,bright)
    m.parent='Hull'
def factory(m,up,arch,light):
    import assembly
    receiver(m,up)
    platforms(m,up)
    safety(m,up)
    crankcase(m,up)
    assembly.factory(m,up,arch,light)
    m.parent='Hull'
    light(m,'Low sun off rails',(-1.819,-5.37,5.013),88.,(1.,.693,.51),.966)
    light(m,'Gap lamps',(.098,-.354,3.068),14.,(1.,.305,.047),.391)
    light(m,'Coal grate',(-2.127,-.172,5.148),38.18,(1.,.317,.077),.372)
    light(m,'Firebrick return',(2.338,-4.496,3.633),42.74,(1.,.445,.164),.373)
