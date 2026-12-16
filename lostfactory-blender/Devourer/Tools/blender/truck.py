"""Load-bearing linkages. Domed arm covers, visible screws, slider guides and rock shoes.
Independent shoulder, knee, shin and foot meshes retain the animator's ground targets.
"""
from shop import *
from math import exp, copysign
def bevel_rim(s,label,p,n,r,depth,axial,outside):
    v=(n.cross(axial)).normalized()
    # Slot runs through the pivot cap. A darker inner step and a bright edge
    # make it read as an engraved screw even at the oblique battle angle.
    s.disc(label+' • head',p+n*(depth*.47),n,r,depth,outside,32,.008)
    s.beam(label+' • slot',p+n*depth-axial*r*.74,p+n*depth+axial*r*.74,.013,.027,'seam',.003,n)
    s.beam(label+' • slot lip',p+n*depth-axial*r*.64+v*.016,p+n*depth+axial*r*.64+v*.016,.008,.009,'old',.002,n)
def bearings(s,up,hip,knee,axle,link,fore,key):
    # Black housing at the knee. A larger, inset collar carries the shoulder.
    small='gold' if up else 'steel'
    wear='gold' if up else 'chrome'
    s.ball('Gimballed trunnion',hip,(.315,.306,.287),'iron',32,22)
    for a,x in enumerate([hip,knee]):
        r=.288 if not a else (.254 if fore>0 else .237)
        label='Shoulder' if a==0 else 'Knee'
        u=rot(link,axle,(-42 if fore<0 else 54) if a else 27)
        slots=[(-.236,.613),(-.213,.887),(-.18,.989),(-.157,1.),(-.139,.996),(-.125,.939),(-.11,.938),(-.10,.988),(.088,.988),(.098,.938),(.12,.938),(.133,1.),(.158,1.),(.191,.973),(.222,.831),(.229,.748)]
        s.turn(label+' • crown bearing',x,axle,[(p,r*q) for p,q in slots],'iron' if up else 'polish',48,False,.008)
        for d in (-1,1):
            s.tor(label+' • oiler groove',x+axle*(.117*d),axle,r*.945,.007,'old' if up else 'belly',52,9)
            s.tor(label+' • lip',x+axle*(.17*d),axle,r*.991,.014,'old' if up else 'steel',52,10)
            s.band(label+' • oil seal',x+axle*(.066*d),axle,r,.021,.031,'seam',44,.005)
        s.disc(label+' • back plate',x-axle*.222,axle,r*.714,.054,'iron',40,.009)
        s.tor(label+' • back seam',x-axle*.247,axle,r*.63,.012,wear,40,9)
        s.bolt(x-axle*.255,-axle,r*.355,'gold' if up else 'steel',label+' • back nut',False)
        p=x+axle*.203
        s.turn(label+' • cast collar',p,axle,[(-.031,.908*r),(-.02,.955*r),(.022,.947*r),(.036,.851*r),(.038,.797*r),(.029,.73*r),(-.009,.663*r)],'polish' if up else 'steel',48,True,.007)
        s.tor(label+' • trim',p+axle*.032,axle,r*.891,.013,'gold' if up else 'chrome',48,10)
        s.disc(label+' • recessed hub',p+axle*.026,axle,.76*r,.057,'iron',44,.008)
        s.tor(label+' • packing',p+axle*.046,axle,r*.633,.017,'seam',44,9)
        if a:
            s.turn(label+' • cam',p,axle,[(.031,.66*r),(.058,.651*r),(.089,.602*r),(.091,.482*r)],'polish' if up else 'steel',12,False,.009,smooth=False)
            bevel_rim(s,label+' • inspection screw',p+axle*.09,axle,.48*r,.023,u,'gold' if up else 'chrome')
        else:
            s.turn('Grease cup',p,axle,[(.027,.149),(.067,.158),(.088,.132),(.105,.074)],'belly' if up else 'steel',40,False,.006)
            s.bolt(p+axle*.111,axle,.069,'gold','Axle boss',False)
        # Offset index pips on the fixed collar. They are not a gear.
        for angle in [69,111,249,291]:
            d=rot(u,axle,angle)
            s.disc('Oil pin',p+axle*.041+d*r*.802,axle,r*.083,.014,'old' if not up else 'iron',16,.003)
            s.disc('Oil pin head',p+axle*.049+d*r*.802,axle,r*.048,.007,wear,14,.002)

def thigh(s,up,hip,knee,axle,key,fore):
    l=(knee-hip).normalized()
    top=l.cross(axle).normalized()
    if top.z<0:top=-top
    bearings(s,up,hip,knee,axle,l,fore,key)
    # Core narrows in the centre. The side webs gently flare at the two bearings.
    anchor=lerp(hip,knee,.098)
    end=lerp(hip,knee,.909)
    def profile(t):
        return .201-.059*t+.045*cos(TAU*t),.191-.058*t+.012*cos(TAU*t)
    def side(t,y,h):
        return lerp(anchor,end,t)+axle*y+top*h
    def core(t):
        w,d=profile(t)
        w-=.014;d-=.057
        return [side(t,d*a,w*b) for a,b in [(-.91,-1.),(.89,-1.),(1.,-.83),(1.,.81),(.88,1),(-.87,1),(-1,.8),(-1,-.83)]]
    ts=[i/24 for i in range(25)]
    s.loft('Tapered steel backbone',[core(t)for t in ts],'iron',.011,True)
    for sign in (-1,1):
        n=sign*axle
        def plate(t,y,h):
            w,d=profile(t)
            return side(t,(d+y)*sign,h*w)
        # A forged I beam with a thin black shadow at both flanges.
        rings=[]
        for t in ts:
            rings.append([plate(t,y,h)for y,h in [(-.067,.997),(.018,.997),(.028,.846),(.027,.691),(.002,.532),(.002,-.54),(.027,-.686),(.026,-.851),(.012,-1.),(-.071,-1.)]])
        s.loft('Forged channel',rings,'copper' if up else 'steel',.009,True)
        s.loft('Truss web',[[plate(t,y,h)for y,h in [(-.031,-.551),(.006,-.539),(.006,.539),(-.031,.556)]]for t in ts[2:-2]],'iron' if not up else 'polish',.004,True)
        for h in (-.727,.727):
            s.tube('Web highlight',[plate(t,.024,h) for t in ts[2:-2]],.009,'gold' if up else 'chrome',8)
        for i,t in enumerate([.129,.27,.641,.761,.884]):
            if i==2:
                bevel_rim(s,'Flexor socket',plate(t,.005,0.),n,.065,.033,l,'gold'if up else 'steel')
            else:
                s.bolt(plate(t,.006,-.134 if i%2 else .128),n,.039,'old' if up else 'chrome','Web stay',False)
    # The load cover is a thick swaged cowl, continuing down past the shoulders.
    # No single block determines the outline. Two rolled metal edges read at 1x.
    def loc(f,w,rise=0.):
        # deeper side lobe towards the inboard casting
        t=.026+.647*f + (.094*sin(f*pi)-.065*f*f)*w*w-.053*(1.-f)*w*w
        width=(.235+.056*sin(f*pi*1.138)-.017*f+.018*fore)*(1.+.067*sin(f*pi))
        height=.296+.079*sin(.416+2.77*f)-.071*f
        base=-.002+.032*f
        angle=rad(99-35*f)*w
        detail=.016+.019*sin(2.2*f+.13)
        flap=abs(w)
        y=width*sin(angle)
        z=base+height*cos(angle)
        # Top relief is deliberate, two ribs with an unbroken polished valley.
        flute=exp(-((flap-.367)/.109)**2)
        off=rise+detail*flute*max(0.,sin(f*pi))**.704
        return side(t,y+off*sin(angle),z+off*cos(angle))
    def cover(label,begin,finish,offset,material):
        A=[begin+(finish-begin)*i/18 for i in range(19)]
        W=[i/14 for i in range(-14,15)]
        shell=[]
        for t in A:
            shell.append([loc(t,w,offset) for w in W]+[loc(t,w,offset-.063) for w in W[::-1]])
        s.loft(label,shell,material,.009,True)
        for w in (-1.,1.):
            s.tube(label+' • binding',[loc(t,w,offset)for t in A],.019,'gold' if up else 'shine',12)
            s.tube(label+' • crease',[loc(t,w*.9,offset) for t in A[1:-1]],.011,'old' if up else 'belly',9)
        for t in (begin+.019,finish-.027):
            s.tube(label+' • rolled lip',[loc(t,w,offset) for w in W],.019,'gold' if up else 'shine',10)
        for side1 in [-1,1]:
            for ratio in [.143,.848]:
                f=begin+(finish-begin)*ratio
                nn=(axle*side1+top*.537).normalized()
                s.disc('Fastener cup',loc(f,.766*side1,offset),nn,.055,.019,'old' if up else 'belly',20,.004)
                s.bolt(loc(f,.766*side1,offset+.011),nn,.037,'gold' if up else 'chrome','Cover tack',False)
    if up:
        cover('Shield • shoulder',.009,.526,.007,'copper')
        cover('Shield • knee return',.49,1.026,-.021,'sheet')
        # Offset arch along the lower plate.
        for k in range(2):
            p=[loc(.655+.127*k-.063*f*f,f,-.019)for f in [j/18 for j in range(-15,16)]]
            s.tube('Shield • die strike',p,.018,'gold',12)
            s.tube('Shield • channel',[v-l*.021-top*.01 for v in p],.012,'old',9)
    else:
        cover('Oil hood • pressed copper',.01,.902,.0,'copper')
    # Three pierced reliefs in a curved row on the first shoulder.
    for k in range(3):
        t=.137+.115*k
        w=[j/15 for j in range(-10,11)]
        def air(q,y):return loc(t-.058*q*q/(max(.4,.51))+.019*q, q,y)
        vals=[air(q,.003)for q in w]
        s.tube('Oil hood • slit',vals,[.009+.022*(1.-(q*1.48)**2)**.65 for q in w],'iron',12,up=top,aspect=.763)
        s.tube('Oil hood • raised lip',[air(q,.011)+l*.027 for q in w],[.008+.014*(1.-(q*1.48)**2)**.65 for q in w],'gold' if up else 'shine',10)
    # A split yoke carries the live pin in shear.
    x=lerp(hip,knee,.39)
    s.disc('Hydraulic root',x-axle*.203,axle,.128,.165,'polish',24,.009)
    s.disc('Hydraulic knuckle',x-axle*.284,axle,.088,.047,'gold' if up else 'chrome',18,.008)
    s.bolt(x-axle*.311,-axle,.048,'iron','Tie screw',False)


def tibia(s,up,knee,ankle,axle,fore,key):
    z=(ankle-knee).normalized()
    out=z.cross(axle)
    if out.dot(X)*fore<0:out=-out
    link=(ankle-knee).length
    # Black cast hock with flared ends, a forked steel (copper) yoke and
    # piston slide. The distance between both pins is a fixed length.
    a=lerp(knee,ankle,.101);b=lerp(knee,ankle,.874)
    s.cyl('Boot • central slide',a,b,.143,'iron',32,.012,r2=.119)
    for side in (-1,1):
        u=side*axle
        # The web of the fork has an actual pin boss at either end.
        rings=[]
        for i in range(19):
            t=i/18;x=.088+.82*t
            pos=lerp(knee,ankle,x)+u*(.126+.014*cos(t*TAU))
            wd=.081+.053*(1.-sin(pi*t))
            rings.append([pos+out*w*wd+u*d for w,d in [
                (-.91,-.04),(.92,-.04),(1,-.018),(.986,.023),(.732,.041),(.36,.041),
                (.222,.027),(-.459,.027),(-.56,.041),(-.786,.041),(-1,.022),(-1,-.017)]])
        s.loft('Forged boot fork',rings,'polish' if up else 'steel',.005,True)
        s.tube('Fork • oil line',[(q[6]+q[7])*.5 for q in rings[2:-1]],.019,'iron',10,up=out,aspect=.7)
        for i in (2,14,17):
            p=lerp(rings[i][6],rings[i][7],.532)+u*.006
            s.bolt(p,u,.029,'gold' if up else 'chrome','Fork fastener',False)
    s.beam('Forged toe link',b,ankle,.194,.203,'polish',.018,axle)
    # Most of the lower leg is gunmetal. A warm collar carries the guide.
    rod='gold' if up else 'chrome'
    wire='gold' if up else 'shine'
    for v in [-1,1]:
        s.cyl('Fixed heel rod',a+out*.13+axle*v*.051,b+out*.109+axle*v*.051,.044,rod,24,.008)
    for t,r in [(.22,.194),(.743,.186)]:
        p=lerp(knee,ankle,t)
        s.turn('Spring sleeve',p,z,[(-.082,.842*r),(-.067,r),(-.035,1.02*r),(.031,1.02*r),(.075,r),(.086,.87*r)],'copper' if up else 'iron',32,False,.007)
        for k in [-.047,.051]:
            s.tor('Cuff rolled return',p+z*k,z,r*1.016,.012,wire,36,9)
        s.band('Grease band',p,z,r+.009,.036,.024,'polish' if up else 'belly',36,.004)
        for side in [-1,1]:
            s.bolt(p+axle*side*(r+.013),axle*side,.037,'gold' if up else 'steel','Band clamp bolt',False)
    # The hock plate is an arched, tapered casting with a separate lower hook.
    def shell(t,w,r):
        mu=rad(80-26*t)*w
        y=.163+.054*(1-t)+.016*sin(pi*t)
        h=.155+.057*(1-t)+.044*sin(pi*t)+.029*exp(-21*w*w)
        u=.195+(.444 if up else .279)*t+(.074-.126*t)*w*w
        center=lerp(knee,ankle,u)
        return center+out*((h+r)*cos(mu))+axle*((y+r)*sin(mu))
    xs=[i/17 for i in range(18)]
    ww=[i/12 for i in range(-12,13)]
    hood=[]
    for t in xs:hood.append([shell(t,w,.011)for w in ww]+[shell(t,w,-.044) for w in ww[::-1]])
    s.loft('Hock • arched shroud',hood,'copper' if up else 'steel',.012,True)
    for t in (.043,.924):
        s.tube('Turned hock hem',[shell(t,w,.016) for w in ww],.016,'gold' if up else 'chrome',10)
    for w in [-.87,.87]:
        s.tube('Hock • side bead',[shell(t,w,.013)for t in xs],.013,'gold' if up else 'iron',10)
        for t in [.174,.778]:
            pt=shell(t,w*.825,.015)
            s.bolt(pt,(out+axle*w*1.64).normalized(),.026,'polish','Cuff rivet',False)
    if up:
        for w in [-.39,.39]:
            s.tube('Tempered flute',[shell(t,w,.009) for t in xs[3:-3]],.023,'belly',10)
        s.tube('Raised splint',[shell(t,0.,.022)for t in xs],.021,'gold',10)
    else:s.tube('Worn knee edge',[shell(t,0.,.012)for t in xs],.019,'polish',10)
    pin=lerp(knee,ankle,.708)
    s.disc('Tie rod • lower socket',pin-axle*.188,axle,.127,.144,'polish',32,.013)
    s.disc('Tie rod • collar',pin-axle*.267,axle,.086,.03,'copper' if up else 'steel',24,.005)
    s.bolt(pin-axle*.285,-axle,.054,wire,'Tie rod • clamp',False)
    # The casting leaves a visible portion of the rod and guide.
    s.turn('Ankle ring',b,z,[(-.061,.123),(-.021,.154),(.005,.159),(.031,.152),(.041,.116)],'polish',36,False,.007)
    s.tor('Ankle locking wire',b,z,.155,.012,'gold' if up else 'steel',36,9)

def foot(s,up,ankle,n,fore,sign,key):
    # A rearward spur and two broad thrust shoes spread the load. The heel
    # and both toe treads share z=0 in the planted pose.
    aim=rad(sign*(10 if fore>0 else 17))
    lead=Q(Z,aim)@X
    width=Z.cross(lead)
    z0=ankle-Z*ankle.z
    m='gold' if up else 'chrome'
    mat='copper' if up else 'steel'
    s.ball('Heel • universal bearing',ankle,(.196,.195,.184),'iron',36,20)
    s.turn('Ankle • bearing sleeve',ankle,n,[(-.139,.119),(-.083,.144),(.098,.154),(.158,.14),(.191,.104)],'polish',36,False,.008)
    s.band('Ankle lock',ankle+n*.177,n,.142,.041,.043,mat,28,.005)
    s.tor('Grease seal',ankle+n*.186,n,.121,.012,'iron',36,9)
    s.disc('Ankle collar',ankle+n*.215,n,.094,.043,'gold' if up else 'steel',10,.009)
    bevel_rim(s,'Ankle key',ankle+n*.241,n,.063,.02,Q(n,rad(43))@X,'polish' if up else 'chrome')
    s.cyl('Ankle thrust',ankle-Z*.28,ankle,.134,'polish',32,.009)
    # Accordion gaiter, with rubber between the polished lips.
    for j in range(4):
        p=z0+Z*(.255+.034*j)
        s.tor('Boot • bellows',p,Z,.145-.007*j,.019,'hose' if j%2==0 else 'polish',36,10)
    pivot=z0+.185*Z
    s.turn('Cast instep',pivot,Z,[(-.121,.22),(-.108,.26),(-.078,.282),(-.027,.28),(.035,.258),(.072,.222),(.108,.185),(.137,.166)],mat,48,False,.011,aspect=1.08)
    s.tor('Split shoe collar',pivot+Z*.092,Z,.211,.022,'gold' if up else 'chrome',44,12)
    s.tor('Boot gasket',pivot+Z*.052,Z,.248,.013,'seam',44,10)
    for a in (-128,-68,0,68,128,180):
        d=Q(Z,rad(a))@lead
        s.disc('Grease cap',pivot+Z*.014+d*.273,d,.037,.024,'iron',16,.004)
        s.bolt(pivot+Z*.014+d*.288,d,.026,m,'Instep studs',False)
    for d in [-1,1]:
        orient=aim+rad(14.7*d)
        u=Q(Z,orient)@X
        w=Z.cross(u)
        h=z0+width*(.095*d)+lead*.031
        def sole(t,k,off=0):
            r=.125+.032*sin(pi*t)-.038*t**4
            return h+u*(.511*t-.033)+w*r*k+Z*off
        # Produce a broken-in bronze shoe above a black exchangeable sole.
        vals=[j/22 for j in range(23)]
        block=[]
        for j in vals:
            z=.061+.027*sin(j*pi)
            block.append([sole(j,k,g)for k,g in [(-1,.03),(-.886,.015),(.886,.015),(1,.029),(1,z-.005),(.84,z+.022),(-.84,z+.022),(-1,z-.002)]])
        s.loft('Thrust shoe • brake block',block,'iron',.006,True)
        for j in range(5):
            u0=.074+.184*j
            s.loft('Hob • ground lug',[[sole(a,k,q)for k,q in [(-.91,0.),(.912,0.),(.93,.029),(-.96,.029)]]for a in (u0-.064,u0+.069)],'polish',.004,False)
        def toe(t,k,dz=0):
            r=.213+.059*sin(pi*t+.21)-.119*t*t
            height=r-.063*k*k-.021*k**6 + .031*exp(-k*k*15)*sin(pi*t)
            height=max(.069,height)
            return sole(t,k,height+dz)
        W=[j/10 for j in range(-10,11)]
        cap=[]
        for t in vals:
            x=[toe(t,k) for k in W]
            x+=[sole(t,k,.064) for k in [1,.87,.2,-.28,-.89,-1]]
            cap.append(x)
        s.loft('Foot • drawn cap',cap,mat,.009,True)
        for t in (.458,.709):
            def lobe(k,h):return toe(t+.061*abs(k)**2,k,h)
            s.tube('Toe slot',[lobe(k,-.007)for k in W],.016,'belly' if up else 'iron',10)
            s.tube('Toe impression',[lobe(k,.004)+u*.023 for k in W],.012,'gold' if up else 'chrome',10)
        s.tube('Tread • polished seam',[toe(t,0,.004)for t in vals[9:-1]],.012,'gold' if up else 'chrome',10)
        s.bolt(toe(.586,.755*d),Z+w*d*.52,.024,'old' if up else 'iron','Toe nail',False)
        # A hard contact toe wraps round the front, independent of the cap.
        s.loft('Scuff guard',[[toe(t,k,.009)for k in W]+[toe(t,k,-.032)for k in W[::-1]]for t in vals[-5:]],'gold' if up else 'polish',.005,True)
    # The rear piece is cast around a narrow heel plate.
    q=Q(Z,aim)
    s.turn('Heel boss',z0-lead*.18,Z,[(.011,.168),(.028,.193),(.081,.197),(.137,.167),(.193,.128),(.212,.106)],mat,24,False,.009)
    s.block('Heel • replaceable tread',z0-lead*.176+Z*.036,(.375,.324,.072),'iron',.018,q)
    s.tor('Heel • tread seal',z0-lead*.18+Z*.094,Z,.189,.016,'gold' if up else 'chrome',32,10)

def install(s,up,fore,sign,key,hip,knee,ankle,axle,leg,shin,footbone):
    s.at('10   Truck '+key+' • thigh',leg)
    thigh(s,up,hip,knee,axle,key,fore)
    s.at('11   Truck '+key+' • hock',shin)
    tibia(s,up,knee,ankle,axle,fore,key)
    s.piston('Flexor '+key,lerp(hip,knee,.39)-axle*.247,lerp(knee,ankle,.708)-axle*.226,leg,shin,.093,'belly' if up else 'iron','gold' if up else 'chrome','gold' if up else 'shine',.58)
    s.at('12   Truck '+key+' • boot',footbone)
    foot(s,up,ankle,Y*sign,fore,sign,key)
