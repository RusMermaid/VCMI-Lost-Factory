"""Original Devourer and Copperjaw hard-surface assemblies, millimetre-independent Blender units."""
from shop import *
from math import exp
H=V((.035,0,2.74));BASE=V((-.98,0,3.884)); HEAD=V((2.94,0,5.26))
ROOT=V((0,0,2.60))
TANK_Z=3.006
def setup(s,up):
    s.bone('Ground',O,(0,.8,0),None,'Motion')
    s.bone('Hull',ROOT,ROOT+Y*.78,'Ground','Motion')
    s.bone('Neck',H,H+Y*.67,'Hull','Jaw')
    s.bone('Maxilla',H,H+Y*.83,'Neck','Jaw')
    s.bone('Mandible',H,H-Y*.0+Y*.49,'Neck','Jaw')
    s.bone('Derrick',BASE,BASE+.56*Y,'Hull','Lamp')
    s.bone('Pendulum',HEAD,HEAD+.40*Y,'Derrick','Lamp')
    s.bone('Flywheel',(-1.79,0,2.65),(-1.24,0,2.65),'Hull','Hardware')
    if up:
        import steamwork
        steamwork.setup(s)
        return
    for sign,key in [(-1,'L'),(1,'R')]:
        z=TANK_Z if sign<0 else 2.803
        s.bone('Gauge.'+key,(-1.032,sign*1.03,z),(-1.032,sign*1.46,z),'Hull','Hardware')
def torso(s,up):
    s.at('01   Riveted pressure hull','Hull')
    c=V((0,0,2.66))
    prof=[(-2.10,.38),(-2.05,.55),(-1.96,.71),(-1.76,.894),(-1.52,1.0),(-1.07,1.066),(-.77,1.066),(-.4,1.014),(-.15,.943),(.10,.842),(.17,.68)]
    # The gullet is bored all the way through the front boiler cap.
    shell=prof+[(.158,.487),(.127,.422),(-.327,.411),(-.361,.324)]
    s.turn('Boiler • standing seams',c,X,shell,'iron',72,aspect=1.036)
    def radius(x):
        for (a,r),(b,q) in zip(prof,prof[1:]):
            if x<=b:return r+(q-r)*(x-a)/(b-a)
        return .68
    def pp(x,t,ext=.0):
        r=radius(x)+ext
        return c+X*x+Y*r*cos(t)+Z*r*1.036*sin(t)
    def plate(name,x0,x1,a0,a1,m):
        xs=[x0]+[x for x,r in prof if x0<x<x1]+[x1]
        ts=[rad(a0+(a1-a0)*i/12) for i in range(13)]
        s.loft(name,[[pp(x,t,z) for z,order in [(.059,ts),(-.014,ts[::-1])] for t in order] for x in xs],m,.016,True)
    for j,(x0,x1) in enumerate([(-2.01,-1.71),(-1.682,-1.23),(-1.199,-.592),(-.56,.07)]):
        degrees=[-92,-44,18,58,121,162,224,268] if j%2 else [-74,-19,34,79,101,146,199,254,286]
        for k,(a,b) in enumerate(zip(degrees,degrees[1:])):
            if j==1 and k==3:
                plate('Port surround',x0,x1,a+.92,68,'belly')
                plate('Starboard surround',x0,x1,112,b-.92,'belly')
                continue
            m='copper' if (k+j)%3 or j==3 else 'belly'
            if up and j==0:m='old'
            plate('Raised strake %d / %d'%(j+1,k+1),x0,x1,a+.92,b-.92,m)
            for x in [x0+.068,x1-.071]:
                for t in [a+4.7,b-4.7]:
                    n=V((-.2 if x<-1.6 else .04,cos(rad(t)),sin(rad(t))))
                    s.bolt(pp(x,rad(t),.054),n,.035,'gold' if up or j==2 else 'steel','Strake rivets',False)
    for i,x in enumerate([-1.708,-.573]):
        r=radius(x)+.086
        s.turn('Tray hoop %d'%i,c,X,[(x-.065,r-.04),(x-.058,r),(x+.052,r+.013),(x+.065,r-.025),(x+.06,r-.14),(x-.06,r-.14)],'gold' if up else 'steel',64,True,.009,aspect=1.035)
        for a in range(0,360,24):
            t=rad(a)
            s.bolt(pp(x, t,.095),V((0,cos(t),sin(t))),.039,'iron' if up else 'gold','Hoop dogs',False)
    # A recessed circular breather with rotating vanes and a split anti-fouling cage.
    s.at('02   Tail fan & keel','Hull')
    axle=V((-2.063,0,2.66))
    s.turn('Breather cowl',axle,-X,[(-.23,.721),(-.13,.734),(.035,.655),(.09,.605),(.09,.49),(-.12,.49)],'copper',60,True,.019)
    s.band('Breather flange',axle-X*.08,X,.61,.056,.087,'gold' if up else 'steel')
    s.disc('Exhaust cavity',axle+X*.018,X,.522,.065,'seam')
    # The stern keeper spans the two exhaust sockets. The cap below is a
    # detachable dark service hatch, recessed behind the crane mounting.
    def stern(angle,x,depth):
        a=rad(angle)
        return V((x,depth*cos(a),2.66+depth*sin(a)))
    vals=[53+74*j/38 for j in range(39)]
    s.loft('Transverse gold keeper',[[stern(d,x,r) for x,r in [(-2.174,.612),(-2.161,.659),(-2.114,.68),(-2.028,.706),(-2.014,.669),(-2.077,.621)]]for d in vals],'gold',.01,True)
    for x,r in [(-2.161,.657),(-2.031,.706)]:
        s.tube('Keeper • rolled edges',[stern(d,x,r+.006) for d in vals],.016,'gold',10)
    for d in (57,79,101,123):
        d0=rad(d)
        s.bolt(stern(d,-2.096,.687),(-.29,cos(d0),sin(d0)),.025,'polish','Keeper screws',False)
    # A blackened vent over the boiler. Each raised slat is a folded metal
    # return, with a narrow dark gap behind it following the hull curvature.
    plate('Blackened saddle',-1.67,-1.219,69,111,'polish')
    def pt(x,d,off):return pp(x,rad(d),off)
    ds=[70+j*40/22 for j in range(23)]
    for i in range(6):
        x=-1.655+.068*i
        s.loft('Vent slat %02d'%(i+1),[[pt(x+t,d,h) for t,h in [(0,.058),(-.009,.094),(.032,.127),(.054,.117),(.048,.084),(.023,.051)]]for d in ds],'polish' if i%2 else 'iron',.006,True)
    for d in (69,111):
        a=pt(-1.665,d,.113);b=pt(-1.23,d,.119)
        s.beam('Hatch side clips',a,b,.043,.071,'polish',.008)
        for v in [a,b]:
            s.bolt(v+Z*.034,Z,.025,'gold' if up else 'chrome','Hatch fasteners',False)
    for x in (-1.659,-1.237):
        s.tube('Cover returns',[pt(x,d,.119) for d in ds],.02,'polish',10)
    s.crown(axle-X*.108,-X,.562,12,.032,'iron' if up else 'gold','Vent clamps')
    s.at(parent='Flywheel')
    for i in range(8):
        d=rot(Z,X,i*45);v=X.cross(d)
        p=axle-X*.035
        s.prism('Vent impeller',[p+d*.108-v*.045,p+d*.43+v*.013,p+d*.449+v*.16,p+d*.365+v*.172,p+d*.131+v*.037],-X*.033,'hot' if up else 'steel',.014)
    s.port('Fan boss',axle-X*.076,-X,.161,'gold' if up else 'steel','iron','shine')
    s.at(parent='Hull')
    for i in range(4):s.beam('Vent guard',axle-X*.159+rot(Z,X,45+i*90)*.078,axle-X*.136+rot(Z,X,45+i*90)*.525,.045,.046,'iron',.009,X)
    s.band('Fan guard',axle-X*.156,X,.354,.034,.028,'old')
    s.turn('Crankcase',(-.802,0,1.46),Z,[(-.204,.297),(-.15,.591),(-.067,.762),(.06,.813),(.26,.86),(.414,.68)],'belly',48,aspect=1.04)
    s.band('Sump gasket',(-.802,0,1.425),Z,.78,.09,.135,'gold' if up else 'steel')
    s.disc('Sump access',(-.802,0,1.248),-Z,.359,.087,'iron',12)
    for x in [-1.491,-.125]:
        s.cyl('Truck axle',(x,-1.427 if x>-.99 else -1.119,1.973 if x>-.99 else 1.959),(x,1.427 if x>-.99 else 1.119,1.973 if x>-.99 else 1.959),.232,'iron',40,.02)
        for sign in (-1,1):
            s.beam('Crosshead bracket',(x,(1.164 if x>-.99 else .91)*sign,1.973 if x>-.99 else 1.959),(-.73,.49*sign,1.49),.265,.294,'steel',.035)
    # Mouth throat. All inner ribs stop at the hinge line.
    s.at('03   Smooth intake','Neck')
    s.turn('Intake funnel',H,X,[(-.25,.826),(-.10,.901),(.007,.851),(.097,.779),(.141,.696),(.105,.625),(-.067,.541),(-.19,.431)],'iron',64,True,.02)
    if up:
        import steamwork
        steamwork.throat(s,H)
        return
    s.disc('Black throat',H+X*.064,X,.653,.075,'seam')
    for r in [.354,.535,.72]:s.tor('Throat rings',H+X*.131,X,r,.032,'steel' if r>.64 else 'iron')
    # A smooth dark drum absorbs the light behind the one biting row.
    s.cyl('Intake drum',H+V((.071,-.463,0)),H+V((.071,.463,0)),.312,'seam',36,.022)
    for y in [-.385,.385]:
        s.band('Intake drum shoulder',H+X*.071+Y*y,Y,.322,.052,.043,'iron',40)
def gauge(s,up,sign,key):
    n=Y*sign
    s.at('04   '+('Reduction gears' if up else 'Closed pressure circuit'),'Hull')
    c=V((-1.032,sign*1.032,TANK_Z if sign<0 and not up else 2.82))
    if up:
        import steamwork
        steamwork.plant(s,sign,key)
    elif sign<0:
        s.turn('Bulb jacket',c,n,[(-.64,.178),(-.56,.351),(-.311,.554),(-.112,.592),(.166,.568),(.162,.512),(-.089,.556),(-.292,.524),(-.52,.338),(-.603,.161)],'iron',60,True,.007)
    elif not up:
        # The left flank alone carries the bulb. This smaller opposite-side
        # box is a dry bearing with an eccentric, a packed shaft and grease cap.
        s.at('04b   Dry side • pressure regulator','Hull')
        c0=V((-1.024,.941,2.803))
        s.turn('Regulator base',c0,n,[(-.084,.613),(.039,.649),(.086,.626),(.126,.544),(.197,.521),(.231,.449)],'iron',64,bev=.011)
        s.band('Band clamp',c0+n*.118,n,.594,.076,.096,'steel',56,.014)
        s.crown(c0+n*.138,n,.546,12,.037,'polish','Clamp lock',pi/12)
        s.turn('Stepped cover',c0,n,[(.137,.516),(.20,.498),(.24,.472),(.273,.423),(.296,.337),(.302,.286),(.289,.277)],'copper',60,bev=.012)
        s.tor('Eccentric trim',c0+n*.284,n,.335,.017,'shine')
        s.disc('Crank well',c0+n*.294,n,.287,.068,'seam',48,.01)
        for i in range(12):
            v=rot(Z,n,30*i)
            s.beam('Oiling flute',c0+v*.347+n*.292,c0+v*.469+n*.233,.045,.047,'belly',.011,n,.047,.075)
        s.at(parent='Gauge.R')
        s.disc('Pressure crank',c0+n*.329,n,.248,.086,'steel',40,.011)
        s.tor('Counterweight',c0+n*.384,n,.212,.019,'old',44)
        s.port('Crank pin',c0+n*.393+X*.088,n,.11,'polish','iron','gold',.104)
        s.bolt(c0+n*.457+X*.088,n,.052,'gold','Regulator nut')
        s.at(parent='Hull')
        for sign0 in (-1,1):
            a=c0-X*.37+n*.17+Z*.249*sign0
            b=c0-X*.537+Z*.436*sign0-n*.086
            s.tube('Regulator tap',cubic([a,a-X*.246+n*.118,b-X*.147+n*.23,b]),.056,'shine',16)
            s.disc('Tap shoulder',a,n,.078,.162,'steel',16,.008)
        return
    if not up:
        s.disc('Cast oval sump mounting',c-n*.09,n,.67,.255,'iron',48,.026)
        s.turn('Pump shoulder',c,n,[(-.14,.64),(-.02,.701),(.057,.689),(.14,.63),(.18,.578),(.163,.488),(-.14,.407)],'copper',56,True,.014)
        s.tor('Seal',c+n*.145,n,.60,.054,'gold' if up else 'steel')
        s.crown(c+n*.113,n,.646,12,.036,'gold','Valve body studs',pi/12)
        s.disc('Rubber backing',c+n*.142,n,.593,.082,'seam',48)
        s.tor('Pressure washer',c+n*.185,n,.533,.025,'old' if up else 'gold')
        # Viscous cushion with several subtly raised lobes. All of the moving
        # blisters share the one spherical reservoir on the near side.
        def bump(x,z):
            return .009*sin(x*18+z*13)*sin(x*12-z*9)+.005*cos(x*27+z*15)
        def swell(a,b):
            x=.554*sin(a)*cos(b);z=.554*sin(a)*sin(b)
            return c+X*x+n*(-.087+.554*cos(a)+bump(x,z)*cos(a))+Z*z
        shape=[[swell(.01+(pi-.02)*j/48,i*TAU/84) for i in range(84)] for j in range(49)]
        s.loft('Slime • elastic meniscus',shape,'slime',0,True)
        # Movement is keyed on the individual bead centres in motion.py.
        for i,(x,z,r) in enumerate([(-.256,.169,.085),(-.179,.163,.038),(-.109,.291,.033),(.167,-.158,.067),(.222,-.061,.035),(.342,.026,.04),(-.203,-.247,.057),(.307,.172,.034),(.116,.156,.041),(-.056,-.056,.027),(-.306,-.102,.025)]):
            dy=-.096+.554*sqrt(max(0,1-(x/.554)**2-(z/.554)**2))+bump(x,z)
            p=c+n*dy+X*x+Z*z
            label='Viscous blister '+key+str(i+1).zfill(2)
            s.ball(label,p,(r,r*.966,r*.573),'bubble' if i%3!=1 else 'slime',24,14,norm=n)
        # Mechanically fastened sight glass bezel with a narrow packing line.
        s.tor('Wet seal',c+n*.191,n,.507,.013,'iron')
        for j in range(16):
            d=rot(Z,n,j*22.5+11.25)
            q=c+n*.174+d*.583
            s.bolt(q+n*.014,n,.022,'polish','Seal rivets',False)
        for z in (-.343,.343):
            path=[c+n*(-.069+.578*sqrt(max(0,1-(x/.591)**2-(z/.591)**2)))+V((x,0,z)) for x in [i*.043 for i in range(-9,10)]]
            s.tube('Sight guard',path,.026,'steel',16)
            for a in (path[0],path[-1]):
                s.cyl('Sight bridge',a,a-n*.097,.035,'iron',16,.004)
                s.bolt(a+n*.023,n,.03,'gold','Sight bridge screw',False)
        for i in range(5):
            z=-.19+i*.09
            s.beam('Pressure graduations',c-X*.548+n*.216+Z*z,c-X*(.420 if i%2==0 else .465)+n*.276+Z*z,.022,.021,'gold',.004)
    # Flexible pressure lines terminate at the stationary hinge manifold.
    s.at(parent='Hull')
    for z in [1,-1]:
        a=c+n*.088+V((.472,0,z*.39));b=H-X*.293+n*1.045+Z*z*.299
        control=[a,a+X*.153+n*.123+Z*.122*z,b-X*.11+n*.172+Z*.12*z,b]
        path=cubic(control)
        s.tube('Return' if z<0 else 'Supply',path,.064 if not up else .076,'hose' if not up else 'old')
        for p,q in [(a,path[3]),(b,path[-4])]:
            s.cyl('Compression fittings',p,q,.093,'hot' if up else 'steel',8,.009)
        for j in range(4,13,2):
            s.disc('Armoured line ribs',path[j],path[j+1]-path[j-1],.072 if not up else .084,.014,'gold' if up else 'steel',14,.002)
def exhaust(s,up,sign,key):
    s.at('05   Paired boiler exhausts','Hull')
    n=Y*sign
    base=V((-1.696,sign*.562,3.165));direction=V((-.218,.086*sign,1)).normalized()
    height=(1.012 if sign<0 else 1.232)+(.09 if up else 0)
    tip=base+direction*height
    s.turn('Cast stack elbow',base,direction,[(-.304,.253),(.02,.286),(.146,.301),(.227,.249),(.318,.18),(height-.218,.155),(height-.101,.168)],'copper' if up else 'steel',40)
    for z in [.111,.30,height-.198]:
        r=.31 if z<.19 else .214
        s.disc('Collar',base+direction*z,direction,r,.079,'gold' if up else 'shine',32,.013)
    s.turn('Flared funnel',tip,direction,[(-.188,.195),(-.128,.183),(-.055,.242),(0,.236),(.013,.184),(-.099,.139),(-.194,.139)],'gold' if up else 'iron',48,True,.009)
    s.tor('Cowl bead '+key,tip,direction,.225,.023,'gold' if up else 'chrome')
    s.disc('Soot',tip-direction*.096,direction,.161,.019,'seam')
    if up:
        for d in range(0,360,60):
            w=rot(basis(direction)[0],direction,d)
            s.beam('Flue splines',base+direction*.277+w*.209,tip-direction*.125+w*.17,.049,.058,'gold',.009,w)
    else:
        s.prism('Pipe patch',[base+direction*d+n*.167+X*x for x,d in [(-.135,.445),(.104,.413),(.124,.617),(-.068,.696),(-.143,.631)]],n*.026,'belly',.009)
        for x,d in [(-.083,.50),(.063,.554),(-.064,.625)]:s.bolt(base+direction*d+n*.196+X*x,n,.027,'steel','Flue patch rivets',False)
    a=base+n*.25-X*.07; b=V((-1.99,.52*sign,2.14))
    s.tube('Steam bypass',cubic([a,a+n*.143-X*.38,b-X*.36+n*.18,b]),.076,'shine' if not up else 'gold')
    for i in range(5):
        p=tip+direction*.075
        vein=s.bone('Steam.'+key+'.'+str(i),p,p+Y*.143,'Hull','Steam')
        s.at('90   Steam • five overlapping puffs',vein)
        s.ball('Steam '+key+' '+str(i+1),p,(.28,.264,.393),'steam',16,10)
    import exhale
    exhale.sockets(s,up,key,tip+direction*.035)
    return tip
def sides(s,up):
    for sign,key in [(-1,'L'),(1,'R')]:
        gauge(s,up,sign,key);exhaust(s,up,sign,key)
        s.at('06   Split jaw bearings','Neck')
        n=Y*sign
        b=H+n*1.025
        s.cyl('Transverse gudgeon',H+n*.693,b+n*.121,.303,'iron')
        s.disc('Lower ring',b-n*.051,n,.456,.234,'iron',48,.027)
        s.disc('Trunnion shoulder',b+n*.069,n,.414,.139,'copper' if up else 'steel',56,.023)
        s.at(parent='Maxilla')
        s.band('Outer pivot',b+n*.158,n,.406,.073,.092,'gold' if up else 'chrome',56,.013)
        s.crown(b+n*.191,n,.361,8,.037,'iron','Recessed studs',pi/8)
        s.disc('Pivot seat',b+n*.137,n,.308,.080,'seam',48,.013)
        s.at(parent='Mandible')
        s.tor('Oiled bearing',b+n*.165,n,.257,.033,'old' if up else 'gold')
        s.disc('Pivot block',b+n*.184,n,.202,.138,'polish' if up else 'steel',12,.019)
        s.disc('Locking nut',b+n*.255,n,.145,.067,'belly' if up else 'iron',6,.009,pi/6)
        s.disc('Centre pin',b+n*.293,n,.066,.044,'gold' if up else 'chrome',16,.009)

def jaw(s,up,top):
    v=1 if top else -1
    key='Maxilla' if top else 'Mandible'
    category='07   Maxilla • hooked crown' if top else '08   Mandible • cup & lip'
    s.at(category,key)
    root=H+Z*.065*v
    length=(2.012 if top else 2.035)+(.032 if up else 0)
    width=(1.025 if top else .93)+(.038 if up else 0)
    height=(.982 if top else .646)+(.034 if up else 0)
    def section(t):
        q=1 if t<.49 else sqrt(max(.0005,1-((t-.49)/.51)**2))
        return width*q*(.865+.135*sin(min(1,t/.52)*pi*.5)),height*sqrt(max(.0005,1-max(0,t)**2.65))*(.881+.119*sin(t*pi)),(.107*(1-t)**2-.041*sin(t*pi))*v
    def pos(t,a,offset=0):
        ry,rz,dz=section(t)
        return root+V((length*t,(ry+offset)*cos(a),v*(rz+offset)*sin(a)+dz))
    def panel(label,t1,t2,lo,hi,off,thick,m,bev=.014,ns=17,na=16):
        aa=[rad(lo+(hi-lo)*i/na) for i in range(na+1)]
        xx=[t1+(t2-t1)*i/ns for i in range(ns+1)]
        s.loft(label,[[pos(t,a,e) for e,angles in [(off,aa),(off-thick,aa[::-1])] for a in angles] for t in xx],m,bev,True)
    panel('Channeled iron lining',-.015,.992,0,180,-.016,.083,'iron',.008,35,32)
    # Four compound-curved stampings. The lateral tongue dovetails with the
    # centre rib. A rolled return on each panel exposes the dark subframe.
    if top:
        panel('Forged crown bed',-.004,.986,1,179,.018,.057,'iron',.009,35,32)
        spine='iron' if up else 'steel'
        pins='gold' if up else 'chrome'
        def bead(name,steps,thickness,m):
            s.tube(name,[pos(t,rad(a),d) for t,a,d in steps],thickness,m,10)
        def station(a):
            return .474-.045*cos(rad(2*a))-.017*cos(rad(4*a))
        def division(t):
            return 90+1.52*sin((t-.504)*pi*2)
        def tile(side,front):
            tip=.97
            def uv(u,w):
                # The returns touch a thick load-bearing centre rib on both axes.
                a=90+side*(3.35+(85.-3.35)*w)
                seam=station(a)
                t=seam+.020+u*(tip-(seam+.020)) if front else .009+(seam-.029)*u
                a+= (division(t)-90)*(1-w)
                # Roll back the edge near the nose where both sides narrow.
                a+=side*max(0.,t-.75)**2*139*(1-w)
                return t,a
            def at(u,w):
                t,a=uv(u,w)
                edge=lambda x:min(1.,max(0.,min(x,1.-x)*19))
                # Crown sweeps from turned lip up onto a shallow raised back.
                lip=edge(w)*edge(u)
                off=.056+.019*lip+.047*max(0,sin(w*pi)*sin(u*pi))**.81
                return t,a,off
            import stamped_faces
            seq=stamped_faces.grid()
            material='copper' if (side==1)==front else 'sheet'
            name=('Nose' if front else 'Nape')+(' • port' if side==1 else ' • starboard')
            loops=[]
            for u in seq:
                vals=[at(u,w) for w in seq]
                loops.append([pos(t,rad(a),d) for t,a,d in vals]+[pos(t,rad(a),.002) for t,a,_ in vals[::-1]])
            s.loft(name+' • raised quarter',loops,'panel'+material,.008,True)
            # A pressed border follows each quadrant, not a straight stripe.
            edge='gold' if material=='sheet' else 'shine'
            for w in [.082,.881]:
                bead(name+' • welt',[at(u,w) for u in seq[2:-2]],.0125 if up else .009,edge)
            u=.09 if front else .91
            bead(name+' • folded edge',[at(u,w) for w in seq[2:-2]],.013,edge)
            for w in [.163,.378,.806]:
                t,a,d=at(.127 if front else .861,w)
                n=(pos(t+.001,rad(a))-pos(t-.001,rad(a))).cross(pos(t,rad(a+.1))-pos(t,rad(a-.1))).normalized()
                if n.z<0:n=-n
                p=pos(t,rad(a),d)
                s.bolt(p,n,.03 if not up else .036,'iron' if up else 'old',name+' • flat head',False)
        for side in (-1,1):
            tile(side,False);tile(side,True)
        def keeled(label,fn,steps,m,base=.044):
            # Half-round thick section with a bright crown and black flanks.
            body=[]
            for u in range(steps+1):
                row=[]
                for side,off in [(-1,.017),(-1,base),(-.725,base+.023),(0,base+.031),(.725,base+.023),(1,base),(1,.017)]:
                    t,a=fn(u/steps,side)
                    row.append(pos(t,rad(a),off))
                body.append(row)
            s.loft(label,body,m,.006,True)
        def transom(f,side):
            a=3+174*f
            return station(a)+side*.016,a
        def ridge(f,side):
            t=.008+.966*f
            return t,division(t)+side*(2.84+max(0.,t-.75)**2*129)
        keeled('Crown rib • scarf across',transom,46,spine,.06)
        keeled('Crown rib • through tenon',ridge,42,spine,.074)
        if up:
            for side in [-.79,.79]:
                bead('Inlaid gilding',[(*transom(j/32,side),.085) for j in range(33)],.013,'gold')
            bead('Gilded spine',[(*ridge(j/30,0),.104) for j in range(31)],.023,'gold')
        for a in (21,43,64,78,102,116,137,159):
            p=pos(station(a),rad(a),.092)
            s.bolt(p,(.177,cos(rad(a)),sin(rad(a))),.029,pins,'Seam rivets',False)
        mid=pos(station(90),rad(90),.107)
        normal=V((.19,0,1)).normalized()
        s.disc('Joining plate',mid,normal,.134,.044,spine,8,.009,pi/8)
        s.bolt(mid+normal*.023,normal,.073,'gold','Crown key')
        panel('Nose shield',.963,.994,1,179,.068,.085,'old' if up else 'steel',.011,6,28)
        if up:
            for low,high in [(11,38),(142,169)]:
                panel('Cheek plate • gusset',.122,.452,low,high,.122,.072,'copper',.019,13,15)
            panel('Nose band',.914,.963,3,177,.108,.064,'gold',.012,6,24)
    else:
        rows=[(0,.365),(.380,.641),(.657,.842),(.857,.990)]
        for j,(a,b) in enumerate(rows):
            bounds=[0,47,133,180] if j<2 else [0,180]
            for i,(low,high) in enumerate(zip(bounds,bounds[1:])):
                m='belly' if i==1 else 'copper'
                if up and j==1 and i==1:m='hot'
                panel('Cupped armour %d.%d'%(j+1,i+1),a,b,low+.82,high-.82,.055,.082,m,.013,11 if j<3 else 18,12 if j<3 else 24)
            if j!=3:
                p=[pos((b+rows[j+1][0])/2,pi*i/24,.052) for i in range(25)]
                s.tube('Folded transverse seam',p,.026,'gold' if up else 'steel',10)
    # Close the tip with a narrow cast nose cap.
    s.ball('Cap at rim',root+X*(length-.021)+Z*v*.028,(.1,width*.26,.115),'gold' if up else 'steel')
    for a in [.317,.524,.725,.862]:
        p=[pos(a,pi*i/24,-.124) for i in range(25)]
        s.tube('Interior flutes',p,.047 if not top else .041,'iron',16)
        if not top:
            ry,rz,dz=section(a)
            s.cyl('Feeder crossbar',pos(a,rad(137),-.152),pos(a,rad(43),-.152),.058,'iron',16,.007)
    # Continuous U-channel with socket blocks and swept, faceted fangs.
    side=[pos(j*.985/47,pi,.006) for j in range(48)]
    outline=side+[root+X*length]+[V((p.x,-p.y,p.z)) for p in side[::-1]]
    trim='polish' if up else 'steel'
    import bite
    bite.jawbeam(s,up,top,outline)
    # Staggered upper and lower rows. The lower teeth tuck inside the upper arc.
    total=11 if top else 9
    for j in range(total):
        frac=.114+.772*j/(total-1)
        p=sample(outline,frac)
        tangent=(sample(outline,frac+.006)-sample(outline,frac-.006)).normalized()
        n=tangent.cross(Z).normalized()
        reach=(p.x-H.x)/length
        r=(.078+.068*reach)*(.97+(.105 if up else 0))
        long=(.138+.713*reach) * (1 if top else .84)
        long*=([.506,.725,.946,.942,.988,1.038][min(j,total-1-j)])
        if not top:
            p-=n*.151
            s.beam('Recessed socket bed',p+n*.158,p-n*.067,r*1.77,.122,'old' if up else 'iron',.018,tangent)
        off=Z*(-v)
        base=p+off*.047
        s.cyl('Tooth socket',base-off*.09,base+off*.095,r*1.15,'iron',20,.009,r2=r*1.008)
        s.disc('Tooth ferrule',base+off*.08,off,r*1.14,.042,'polish' if up else 'chrome',32,.005)
        # False teeth are forged in one arc. A smooth oval section blends into
        # the narrow crest along the outer edge. The root and tip remain one mesh.
        tipped=not up and (j%2 == (1 if top else 0))
        nface=32 if s.grade else 16
        def profile(t):
            # Fat root, a soft roll where the ferrule stops, slight undercut.
            k=.79+.236*(1-exp(-t*19))
            return k*max(.002,1-t**1.527)**.908
        def curve(t):
            return base+off*(.043+long*t)+n*((.134 if top else .051)*sin(pi*t*.89)-.118*t*t)+tangent*((j-(total-1)*.5)*.006*t*t)
        def tooth_ring(t,weight=1.):
            scale=profile(t)*weight
            row=[]
            for i in range(nface):
                theta=2*pi*i/nface
                u,w=cos(theta),sin(theta)
                convex=1-.093*cos(3*theta+.19)
                x=.899*u*convex
                y=.817*w+.127+.198*max(0,w)**12-.073*max(0,-w)**8
                f=t+.014*(.5-x)*exp(-((t-.302)*10)**2)
                row.append(curve(f)+scale*r*(x*tangent+y*n))
            return row
        profile_rings=[(0,1),(.043,1),(.096,1),(.14,1),(.203,1),(.262,1),(.29,1)]
        if tipped:
            # Small turned step in the plating at the change in alloy.
            profile_rings.extend([(.303,.981),(.317,.981),(.327,1.013),(.35,1.01)])
        else:
            profile_rings.extend([(.31,1),(.35,1)])
        profile_rings.extend([(z,1) for z in (.40,.46,.527,.61,.69,.76,.818,.875,.929,.971,.994)])
        mat=('tooth','gold',8*nface) if tipped else 'tooth'
        s.loft(('Gold tooth' if up else ('Gilded tip' if tipped else 'Forged tooth'))+' %02d'%(j+1),
               [tooth_ring(t,k) for t,k in profile_rings],mat,0,True)
        # An annular groove on the socket lets the ferrule read in close views.
        s.tor('Tooth gasket',base+off*.046,off,r*1.11,.011,'seam',28,8)
        s.tor('Coined socket edge',base+off*.107,off,r*1.066,.009,'old' if up else 'steel',28,8)
        # Tooth is anchored through the annular ferrule, inside the load beam.
    if not top and not up:
        # A short branch from each cheek terminates inside the lower lip.
        # The slime clings to the cup, never drips outside or alters the teeth.
        for side,tag in [(-1,'L'),(1,'R')]:
            n=Y*side
            channel=cubic([H+X*.18+n*.672-Z*.115,H+X*.471+n*.707-Z*.226,H+X*.788+n*.66-Z*.27,H+X*.994+n*.494-Z*.217],20)
            s.tube('Charge feed',channel,.047,'iron')
            flow=(channel[-1]-channel[-2]).normalized()
            s.cyl('Pressure jet',channel[-1]-flow*.097,channel[-1]+flow*.024,.063,'steel',26,.008)
            s.tor('Mouth gland',channel[-1],flow,.062,.012,'gold')
            # Short, unequal swell with a returned tail on the inside of the lip.
            body=H+X*1.27+n*.423-Z*.242
            path=cubic([channel[-1],body-X*.214+n*.051,body+X*.212-n*.049+Z*.043,body+X*.409-n*.242-Z*.014],24)
            s.tube('Adhesive charge '+tag,path,[.01+.139*max(0.,sin(pi*t/24))**.615*(.96+.1*sin(t*.82)) for t in range(25)],'slime',24,up=Z,aspect=1.237)
            for j in [0,1]:
                s.ball('Adhesive bead '+tag+str(j),path[10+7*j]+Z*.119,(.133,.121,.097) if j==0 else (.103,.072,.061),'slime',24,14)
        p=H+X*1.44-Z*.312
        s.ball('Adhesive charge C',p,(.343,.433,.151),'slime',42,18)
        s.ball('Adhesive bead C',p+Z*.137+X*.14,(.085,.118,.049),'bubble',24,14)
    for sign in [-1,1]:
        n=Y*sign
        # Curved overlapping link plates lacquered copper against a darker rim.
        a=V((.142,sign*1.017,H.z+v*.061))
        b=H+n*(width+.052)+X*(1.32 if top else 1.22)+Z*v*(.253 if top else .18)
        path=[a+Z*v*.18, a+X*.34+Z*v*.343, b-X*.42+Z*v*.139, b-X*.067+Z*v*.147,b+X*.065,b-X*.147-Z*v*.126, a+X*.33-Z*v*.024,a+Z*v*.004]
        path=[V((p.x,sign*(width+.056),p.z)) for p in path]
        s.prism('Reinforced cheek' if up else 'Cheek stay',path,n*(.119 if up else .068),'copper' if up else 'steel',.032)
        ext=n*(.138 if up else .085)
        p1=V((.355,path[0].y,H.z+v*.194))+ext
        p2=V((b.x-.113,path[0].y,b.z))+ext
        s.beam('Raised cheek rib',p1,p2,.073,.123,'gold' if up else 'iron',.015,Y,.06,.062)
        s.disc('Auxiliary pin boss',p2+n*.011,n,.117,.092,'copper' if up else 'steel',24,.011)
        s.bolt(p2+n*.062,n,.071,'gold','Clevis pin')
        if up:
            for t in (.176,.405,.64):
                pt=lerp(p1,p2,t)-n*.07+Z*.094*v
                s.block('Fluted armour stop',pt,(.123,.15,.166),'copper',.021,Q(Y,rad(-v*16)))
                s.bolt(pt+n*.084,n,.042,'gold','Armour stop',False)
        if up:
            s.beam('Inlaid lower web',p1-Z*v*.127,p2-Z*v*.077,.038,.044,'shine',.009,n)
            for t in [.17,.42,.67]:
                s.bolt(lerp(p1,p2,t)+n*.039,n,.034,'old','Web rivets',False)
        if top:
            import optics
            optics.headlamp(s,up,pos,sign)
            # Three louvres on the rear gold quarter, pressed tangent to the skin.
            # They line up with the high-pressure take-off on the cheek.
            for j in range(3):
                t=.14+.077*j
                def edge(w,d=0):
                    angle=rad(90-sign*(30+w*23))
                    return pos(t+.023*w*w,angle,.11+d)
                vals=[q/20 for q in range(-20,21)]
                basepoints=[edge(w,.005) for w in vals]
                s.tube('Relief vent',basepoints,[.005+.023*(1-w*w)**.42 for w in vals],'iron',12)
                s.tube('Drawn lip',[edge(w,.024)-X*.027 for w in vals],[.006+.022*(1-w*w)**.43 for w in vals],'gold' if up else 'sheet',12)
            # Small interleaved steel tabs stitch the four main plates.
            for j in (26,62):
                a=90+j*(-sign)
                path=[pos(station(a)+k*.005,rad(a),.105+.016*cos(k*.19))for k in range(-13,14)]
                s.tube('Flush cramp',path,.031,'polish' if up else 'steel',10)
                for p in [path[0],path[-1]]:
                    direction=V((.17,cos(rad(a)),sin(rad(a)))).normalized()
                    s.disc('Cramp shoe',p-direction*.013,direction,.052,.056,'polish' if up else 'steel',16,.006)
                    s.bolt(p+direction*.014,direction,.024,'gold','Cramp stud',False)
            if up:
                g=[pos(.25+.37*j/10,rad(147 if sign<0 else 33),.154) for j in range(11)]
                s.tube('Gilded brow guard',g,.072,'gold',12)
                for p in (g[0],g[-1]):
                    s.disc('Guard anchor',p,n,.106,.094,'old',16,.007)
                    s.bolt(p+n*.049,n,.067,'gold','Guard anchor lock',False)
        if not top:
            for j in range(3):
                p=pos(.245+.065*j,rad(138 if sign<0 else 42),.069)
                s.block('Drain recess',p,(.074,.115,.065),'seam',.025,Q(X,rad(-sign*44)))
    # The compression ram extends as the upper housing tips.
        if top:
            a=H-X*.312+Z*.369+n*1.237
            b=H+X*.571+Z*.342+n*1.247
            s.at(parent='Neck')
            s.cyl('Pump block',a-n*.307,a+n*.033,.102,'iron',12,.009)
            s.bolt(a+n*.051,n,.059,'gold','Block pin',False)
            s.at(parent='Maxilla')
            s.cyl('Hydraulic take-off',b-n*.224,b+n*.053,.094,'copper' if up else 'steel',16,.009)
            s.bolt(b+n*.061,n,.066,'gold','Dog pin',False)
            s.piston('Jaw drive '+('R' if sign>0 else 'L'),a,H+Q(Y,rad(-26.5))@(b-H),'Neck','Maxilla',.072 if up else .058,'old' if up else 'belly','gold' if up else 'chrome','gold' if up else 'steel',.502)
    # All fixed hoses terminate on the outer stationary ring.
def legs(s,up):
    feet={}
    for frontkey,fore in [('F',1),('B',-1)]:
        for side,sign in [('L',-1),('R',1)]:
            key=frontkey+'.'+side;n=Y*sign
            hip=V((-.125 if fore>0 else -1.491,sign*(1.431 if fore>0 else 1.132),1.973 if fore>0 else 1.959))
            ankle=V(((1.06 if fore>0 else -1.755)+.11*sign,sign*(1.669 if fore>0 else 1.425),.493))
            pole=hip+V((fore*2.88,sign*1.40,.052))
            axis=(ankle-hip).normalized()
            out=(pole-hip)-axis*(pole-hip).dot(axis);out.normalize()
            l1=1.52 if fore>0 else 1.417;l2=1.304
            dist=(ankle-hip).length
            along=(l1*l1-l2*l2+dist*dist)/(2*dist)
            knee=hip+axis*along+out*sqrt(l1*l1-along*along)
            axle=axis.cross(out).normalized()
            if axle.dot(n)<0:axle=-axle
            leg=s.bone('Femur.'+key,hip,knee,'Hull','Legs')
            shin=s.bone('Tibia.'+key,knee,ankle,leg,'Legs')
            foot=s.bone('Foot.'+key,ankle,ankle+Y*.40,'Ground','Feet')
            pol=s.bone('Knee.'+key,pole,pole+Y*.31,'Hull','Feet')
            s.ik.append((leg,shin,foot,pol));feet[foot]=(ankle,hip,l1,l2,fore,sign)
            s.at('10   Truck '+key+' • thigh',leg)
            if fore>0:
                s.at('02   Tail fan & keel','Hull')
                s.disc('Outrigger',hip-n*.342,n,.24,.271,'copper',20,.027)
                s.disc('Outrigger collar',hip-n*.271,n,.27,.056,'gold' if up else 'steel',24,.012)
            s.at('10   Truck '+key+' • thigh',leg)
            import truck
            truck.install(s,up,fore,sign,key,hip,knee,ankle,axle,leg,shin,foot)
    return feet

def crane(s,up):
    trim='gold' if up else 'steel';light='gold' if up else 'chrome';rib='shine' if up else 'steel'
    s.at('14   Luffing winch','Hull')
    z=BASE
    for sign in (-1,1):
        n=Y*sign
        s.beam('Saddle',z-X*.479+n*.432-Z*.386,z+X*.295+n*.267-Z*.238,.27,.294,'belly',.043)
        s.beam('Saddle cheek',z-X*.07+n*.32-Z*.298,z+Z*.095+n*.32,.182,.387,'copper',.039)
    s.cyl('Winch axle',z-Y*.498,z+Y*.498,.156,'iron')
    for n in [Y,-Y]:
        s.disc('Axle cap',z+n*.504,n,.135,.077,trim,16,.009)
        s.bolt(z+n*.541,n,.081,'old' if up else 'gold','Winch bolt',False)
    # The truss uses two real triangular webs, tied across the depth.
    s.at('15   Riveted lattice boom','Derrick')
    arch=V((.602,0,5.676 if up else 5.595))
    bend=V((.734,0,4.96 if up else 5.025))
    heel=z+X*.363+Z*.111
    def interpolate(a,b,c,t):
        return lerp(a,b,t/.448) if t<.448 else lerp(b,c,(t-.448)/.552)
    for sign in (-1,1):
        n=Y*sign
        a=z+n*.26;b=arch+n*.188;c=HEAD+n*.101
        d=heel+n*.26;e=bend+n*.174;f=c-Z*.052
        top=joined(linepoints(a,b,3),linepoints(b,c,4));low=joined(linepoints(d,e,3),linepoints(e,f,4))
        for j in range(7):
            hi=top[j];lo=low[j]
            s.beam('Upper chord',hi,top[j+1],.089 if up else .077,.119 if up else .092,trim,.012)
            s.beam('Lower chord',lo,low[j+1],.097,.104,'copper' if up else 'iron',.012)
            p,q=(hi,low[j+1]) if j%2 else (lo,top[j+1])
            s.beam('Warren web',p,q,.046,.065,rib,.009)
            if j<6 and (up or j in [1,3,5]):
                s.beam('Upright',hi,lo,.047,.053,'old' if up else 'iron',.008)
            if sign<0:
                s.cyl('Transverse tie',hi,V((hi.x,-hi.y,hi.z)),.038,'iron',16,.009)
                if j<6:s.cyl('Transverse tie',lo,V((lo.x,-lo.y,lo.z)),.039,trim,16,.006)
            for q in (hi,lo):
                if j==0 or j==3:continue
                s.disc('Pin washer',q+n*.034,n,.082,.034,'old' if up else 'iron',12,.008)
                s.bolt(q+n*.052,n,.044,'gold' if up else 'chrome','Truss pivots',False)
        for k,(pt,r) in enumerate([(a,.26),(b,.183 if up else .157),(e,.111),(c,.125)]):
            s.port('Pulley '+str(k+1),pt+n*.068,n,r,'polish' if up else 'steel','iron',light,.166)
            s.bolt(pt+n*.162,n,r*.34,'gold' if up else 'chrome','Pulley axle',False)
        if up:
            s.tube('Tension rail',quad(a-X*.213+Z*.088,b-X*.15+Z*.354,b+Z*.2),.046,'gold',12)
            s.beam('Shoulder guard',top[1]+n*.073,top[2]+n*.073,.085,.194,'copper',.013)
            for p in [top[1],top[2]]:s.bolt(p+n*.123,n,.071,'gold','Shoulder nuts')
        s.piston('Lift '+('L' if sign<0 else 'R'),z-X*.495+n*.432-Z*.23,lerp(a,b,.531)+n*.108,'Hull','Derrick',.084,'belly','gold' if up else 'chrome',trim,.522)
    s.cyl('Crest axle',arch-Y*.265,arch+Y*.265,.124,'iron')
    s.cyl('Hook roller',HEAD-Y*.132,HEAD+Y*.132,.09,'old')
    import derrick,optics
    derrick.geometry(s,up,z,arch,heel,bend,HEAD)
    optics.lamp(s,up,HEAD)
def construct(s,up):
    setup(s,up);torso(s,up);sides(s,up)
    jaw(s,up,True);jaw(s,up,False)
    feet=legs(s,up);crane(s,up)
    # Machine both shells at their natural open angle. The neutral pose is safe
    # even if all action tracks are removed and transforms cleared.
    for key,batches in s.parts.items():
        if key[1] not in ('Maxilla','Mandible'):continue
        angle=-26.5 if key[1]=='Maxilla' else 28
        q=Q(Y,rad(angle))
        for i,(v,faces) in enumerate(batches):
            batches[i]=([H+q@(V(a)-H) for a in v],faces)
    return feet
