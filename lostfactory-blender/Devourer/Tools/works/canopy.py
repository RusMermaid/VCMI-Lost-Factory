"""Canted sun shields and open steelwork of a hot desert workshop."""
from shop import *
import elevator as el
import random

def girder(m,a,b,height,depth,axis,web,edge):
    # Rolled I-sections. The shadow beneath the thin upper ledge is what
    # distinguishes each flange from a solid white bar at playing size.
    axis=V(axis).normalized()
    m.beam('Girder • rolled web',a,b,height,.101,web,.017,axis)
    for s in (-1,1):
        m.beam('Girder • flange',a+axis*height*.485*s,b+axis*height*.485*s,.093,depth,edge,.015,axis)

def vault(m,up,left,right,front,rear,h,rise,j):
    """Three vaulted vents. Rolled broad canopies and shrouded louvres
    repeat above the open works. Each one carries a pair of roof hoops."""
    paint,trim,dark,edge=el.colors(up)
    w=right-left
    d=rear-front
    r=w*.5
    p=V(((left+right)*.5,front,h))
    lean=Y*d-Z*rise
    def point(q,depth=0.,scale=1.):
        return p+X*(r*cos(q)*scale)+Z*(1.528*sin(q)*scale)+lean*depth
    def strip(name,a,b,t0,t1,s0,s1,mat,n=24,bev=.025):
        stations=[]
        for k in range(n+1):
            q=rad(a+(b-a)*k/n)
            stations.append([point(q,t,s) for s,t in [(s0,t0),(s1,t0),(s1,t1),(s0,t1)]])
        m.loft(name,stations,mat,bev,True)
    rim='brass' if up else 'burnt'
    trim='brass' if up else 'weathered'
    strip('Annealed vault',0,180,0,1,.892,1.,'roof',38)
    # Rain cowls over the three air shutters. These are separate from
    # the flue pistons on the left and the receivers behind the tower.
    # The return ducts leave each roof to the west of the fanlight.
    # Their throats sit on a cast shoe shaped to follow the arched base.
    axis=V((p.x-0.565,front+(.261,.04,.002)[j],h+1.2946))
    a=V((p.x-0.565*.84,front+.19,h+1.434))
    m.block('Air cowl shoe',a,(1.407,.762,.216),trim,.063,Q(Y,-.211))
    lift=(1.084,1.262,1.219)[j]
    m.turn('Saddle of the air cowl',axis,Z,[(-.173,.581),(.111,.546),
       (.261,.454),(lift-.224,.432),(lift-.174,.477),(lift-.049,.472)],
       'bronze',32,False,.016)
    m.band('Louvred cowl throat',axis+Z*(lift-.271),Z,.475,.192,.089,'seam',32,.018)
    for k in range(8):
        r1=rot(X,Z,k*45.)
        m.beam('Cowl stanchion',axis+r1*.441+Z*(lift-.491),
               axis+r1*.441+Z*(lift-.098),.051,.079,'brass',.011,r1)
    m.turn('Rain cap',axis+Z*lift,Z,[(-.129,.581),(-.067,.582),(.018,.482),(.082,.327)],
        'gold' if up else 'shine',38,False,.024)
    m.band('Cowl foot',axis+Z*.138,Z,.604,.169,.177,'brass' if up else 'burnt')
    # Light catches the rolled edge. Main panels remain broad at 1x.
    strip('Outer lip',-.6,180.6,-.023,.073,.719,1.059,'brass' if up else 'weathered',28,.041)
    strip('Drip',0,180,-.046,-.018,.701,.879,'gold' if up else 'peach',22,.019)
    strip('Soffit',0.,180.,-.014,.189,.624,.737,'deep',24,.023)
    for k in (0,1):
        a=.393+.509*k
        strip('Roof strap',0.,180.,a,a+.062,.986,1.049,'gold' if up else 'peach',22)
    for q in (14,47,83,116,157):
        a=point(rad(q),.052,1.011)
        m.beam('Roof seam',a,a+lean*.948,.071,.061,trim,.014,X)
    poly=[point(rad(k*10),.033,.761) for k in range(19)]
    m.prism('Dark vent',poly,Y*.177,'seam',.018)
    # Vented brass fanlight with a cast boss and six broad sections.
    for k in range(6):
        a,b=k*30.+1.7,(k+1)*30.-1.7
        strip('Sun panes',a,b,.005,.033,.229,.637,'hot brass' if k%3 else 'bronze',6,.016)
    m.disc('Air valve',p-Y*.114,Y,.381,.267,trim,32)
    m.disc('Valve seal',p-Y*.256,Y,.224,.183,edge,24)
    m.bolt(p-Y*.357,-Y,.138,dark,'Seal nut')
    girder(m,p-X*(r+.069)-Z*.19,p+X*(r+.069)-Z*.19,.384,.422,Z,'brick',rim)
    for sign in (-1,1):
        t=p+X*(r-.112)*sign-Z*.297
        b=t+lean
        m.beam('Vault girder',t,b,.269,.261 if j==0 else .512,'weathered',.046,X)
        m.beam('Gutter',t+X*.165*sign+Z*.141,b+X*.165*sign+Z*.141,.168,.192,rim,.026,X)
        m.block('Stop end',t-Y*.037,(.426,.454,.681),trim,.052)
        m.port('End pin',t-Y*.276,-Y,.187,'seam',rim,edge,.161,4)
        # One open spandrel at the corner below the projecting hood.
        if sign==-1 and j>0:continue
        m.beam('Vault bracket',t+Y*.037-Z*.029,t+Y*.99-Z*.876,.204,.243,'weathered',.031,X)
    girder(m,p+lean-X*r-Z*.172,p+lean+X*r-Z*.172,.312,.384,Z,'brick',rim)

def gallery(m,up):
    paint,trim,dark,edge=el.colors(up)
    m.at('28   Cooling gallery and wind braces','Hull')
    for s in [-1,1]:
        outer=s*3.421
        inner=s*2.351
        m.block('Lower mounting',(s*2.917,3.988,7.672),(1.72,4.087,.331),'seam',.031)
        m.block('Planked floor',(s*3.097,3.866,7.836),(1.349,4.263,.12),'sand',.029)
        m.block('Porch lip',(s*2.917,1.773,7.924),(1.846,.29,.13),trim,.023)
        # One open space on either side of the door. A diagonal rather than
        # a solid panel carries the tip of the cantilever back to the pier.
        a=V((s*2.517,2.184,7.918))
        b=V((outer,3.787,10.96))
        m.beam('Strut',a,b,.231,.273,paint,.028,Y)
        p=V((outer,3.524,7.695))
        finish=V((outer,3.524,14.078))
        girder(m,p,finish,.381,.493,X,'steel','brass' if up else 'bronze')
        m.block('Foot plate',p+Z*.233,(.676,.722,.527),'cream',.042)
        p=V((outer,5.697 if s<0 else 4.431,7.673))
        girder(m,p,p+Z*6.461,.352,.354,Y,paint,'steel')
        girder(m,p+Z*3.434,p-Y*2.213+Z*3.434,.278,.426,Z,'seam',trim)
        for g in (0,1):
            t=p+Z*(.353+g*3.251)
            m.beam('Side lattice',t,t-Y*2.184+Z*2.95,.208,.18,paint,.021,X)
            m.beam('Side lattice',t+Z*2.95,t-Y*2.184,.184,.146,dark,.018,X)
            m.port('Pivot',t-Y*1.092+Z*1.481+X*s*.12,X*s,.257,paint,dark,trim,.132,5)
        for j in range(3):
            loc=V((s*(2.291+.672*j),1.859,8.026))
            m.cyl('Gallery rail post',loc,loc+Z*.892,.067,dark,20,.009)
            m.disc('Post socket',loc+Z*.097,Z,.133,.211,edge)
        for z in [8.387,8.924]:
            m.cyl('Service rail',(s*2.201,1.859,z),(s*3.735,1.859,z),.072,trim)
        # Project the two roof supports well beyond the piers but leave the
        # delivery line open below them from both isometric viewing axes.
        t=V((outer,3.481,12.964 if s>0 else 10.778))
        end=V((outer+(.803 if s>0 else 0.),0.581 if s>0 else 1.306,14.191 if s>0 else 14.117))
        m.beam('Raking post',t,end,.231,.291,'steel',.025,X,.294,.443)
        m.beam('Raking post edge',t+X*s*.136,end+X*s*.136,.114,.137,trim,.014,X)
        mid=lerp(t,end,.523)
        m.beam('Brace of the knee',mid,t+Z*(.946 if s>0 else 2.373),.202,.176,paint,.021,X)
        for p in (mid,end,t):
            m.disc('Edge clevis',p,X,.276,.422,paint,26,.017)
            m.bolt(p+X*s*.227,s*X,.121,edge,'Clevis cap')
    for y in (4.675,5.846):
        m.block('Rafter',(-.712,y,14.528),(5.909,.365,.309),paint,.041)
    a=V((-5.471,1.3809,13.858))
    for k in (0,1):
        b=a+Y*k*4.2621-Z*k*1.029
        m.beam('Counterbrace',b,b+X*1.692-Z*2.176,.331,.277,'weathered',.042,Y)
        m.beam('Tie',b,b+X*2.873,.502,.31,'roof',.032,Y)
        m.disc('Outer pin',b-Y*.086,Y,.363,.358,'copper')
    m.block('Rear partition',(-.432,6.324,11.169),(5.735,.214,6.361),'brick',.081)
    for z in (8.311,13.988):
        m.block('Back flashing',(-.436,6.418,z),(5.837,.31,.316),'sand',.036)
    for s in (-1,1):
        for k in range(9):
            b=V((-.432+s*2.636,6.433,8.751+k*.597))
            m.block('Quoin',b,(.48,.412,.559),'peach' if k%2 else 'sand',.043)
    m.block('Hood below the north lights',(-.532,5.691,14.249),(5.941,1.479,.316),'weathered',.047)
    m.block('Lintel beneath the fanlights',(-.672,5.738,14.304),(6.131,.837,.213),'bronze',.028)
    for s in (-1,1):
        m.block('Door casing',(s*2.843,5.923,10.661),(.279,.819,5.621),'brick',.074)
    # A cantilever made from two paired tees. The lower tie fixes the
    # brace to the existing stanchion at the crown of the boiler bank.
    for k in range(2):
        a=V((-3.394,3.588+2.057*k,10.891))
        b=V((-5.463,.928+4.715*k,13.853-1.026*k))
        if k:
            m.beam('Cantilever',a,b,.274,.261,paint,.029,X)
        else:
            c=V((-3.602,2.832,13.114))
            m.beam('Forged return',a,c,.274,.261,paint,.029,X)
            m.beam('Cantilever',c,b,.274,.261,paint,.029,X)
            m.disc('Stiffening boss',c,-Y,.231,.361,'steel')
            m.bolt(c-Y*.178,-Y,.118,trim,'Double shear')
        m.beam('Knee bracket',b-X*.051+X*1.69-Z*2.143,a,.198,.201,trim,.027,X)
    m.beam('Tie bar',(-5.472,1.3999,13.873),(-5.471,5.653,12.827),.287,.281,'roof',.038,X)

def hall(m,up):
    paint,trim,dark,edge=el.colors(up)
    gallery(m,up)
    m.at('27   Cantilevered north lights','Hull')
    vault(m,up,-5.691,-2.316,0.946,5.331,14.384,.122,0)
    vault(m,up,-2.362,1.152,0.943,5.331,14.594,.122,1)
    vault(m,up,1.109,4.573,0.94,3.818,14.804,.077,2)
    clerestory(m,up)
    porch(m,up)
    # The three lips align on the front datum. Two open flitch trusses
    # carry the projecting eaves clear across the sun-facing gallery.
    for j,x in enumerate((1.356,4.221)):
        a=V((x,0.889,14.384));b=V((x,3.818,14.307))
        m.beam('Open edge beam',a,b,.146,.166,paint,.031,X)
        v=(b-a)/6
        for k in range(6):
            lo=a+v*k;hi=lo+v
            m.beam('Pierced diagonal',lo+Z*.04,hi+Z*.445,.119,.122,'steel',.018,X)
            m.bolt(lo+X*.078,X,.062,trim,'Tip bolt',False)
    girder(m,V((-3.741,2.349,14.363)),V((3.661,2.349,14.363)),.322,.513,Z,'steel',paint)
    # The shaded wing is open all the way through to the big chain wheel.
    # A pair of bright hold-downs separates those moving parts from the roof.
    for s in (-1,1):
        p=V((s*3.466,2.44,14.249))
        m.block('Bevel knee',p,(.622,.683,.623),'brass' if up else 'peach',.051)
        m.port('Tie clamp',p-Y*.331,-Y,.274,dark,trim,edge,.153,4)
        m.beam('Roof stay',p-Y*.021,p+Y*1.144-Z*2.097,.157,.259,paint,.024,X)


def clerestory(m,up):
    """An inset wind screen above the crank, built on the existing gallery.
    The cream fireclay ribs step out past a hot, dark ventilated recess.
    """
    paint,trim,dark,edge=el.colors(up)
    m.at('31   Sun wall • high level intake','Hull')
    a=V((3.663,3.119,7.876))
    b=V((3.663,5.502,7.876))
    for foot in (a,b):
        end=foot+Z*5.548
        m.beam('Air pier',foot,end,.344,.377,'brick',.039,Y)
        m.beam('Sunlit reveal',foot+X*.199,end+X*.199,.161,.266,'cream',.03,X)
        m.block('Lower shoe',foot+Z*.239,(.626,.608,.462),'sand',.048)
        m.block('Upper pier cap',end,(.705,.581,.443),'peach',.041)
        m.port('Weathering cap',end+X*.364,X,.177,trim,'seam',edge,.107,4)
    c=lerp(a,b,.5)
    m.block('Intake shadow',c+Z*2.839,(.234,2.209,5.302),'soot',.047)
    for j in range(10):
        p=c+Z*(.711+j*.46)+X*.106
        m.block('Fired shutters',p,(.259,2.082,.358),'brick' if j%3 else 'burnt',.023,Q(Y,.379))
        m.block('Shutter hem',p+X*.169-Z*.127,(.079,2.073,.091),'brass' if up else 'weathered',.013)
    for z in (.425,4.983,5.438):
        m.block('Air sill',c+Z*z,(.634,2.711,.177),trim if z<5 else 'sand',.032)
    # A short segmental rain hood seals the exposed back of the third bay.
    # Its low lip throws a shadow over the top louvre.
    for i in range(3):
        pa=V((3.002,3.477+.757*i,14.279))
        pb=pa+X*1.065-Z*.571
        m.beam('Hot air deflector',pa,pb,.129,.761,'roof',.041,Z)
        m.beam('Rolled joint',pa-Y*.346,pb-Y*.346,.204,.109,
               'brass' if up else 'sand',.025,Z)
    e=V((4.085,3.114,13.711))
    m.beam('Shade • continuous drip',e,e+Y*2.451,.164,.209,'shine',.021,Z)
    for x in (3.333,3.843):
        g=V((x,3.055,13.567))
        girder(m,g,g+Y*2.967,.249,.276,Z,'steel',paint)
        m.beam('Lintel return',g+Y*.234,g+X*.42+Y*.234+Z*.887,.258,.268,'bronze',.024,X)
        m.beam('Lintel tail',g+Y*2.364,g-X*.612+Y*2.364+Z*.677,.203,.182,'steel',.021,X)

def porch(m,up):
    paint,trim,dark,edge=el.colors(up)
    m.at('29   Overhanging crane runway','Hull')
    a=V((4.245,0.248,14.54))
    b=V((4.245,3.531,14.463))
    c=V((4.245,0.296,13.866))
    d=V((4.245,3.531,13.789))
    for p,q in [(a,b),(c,d)]:
        girder(m,p,q,.226,.312,Z,'steel',paint)
    # A deep pierced beam gives the overhang a clear lower edge.
    for i in range(5):
        h=lerp(a,b,i/5)
        l=lerp(c,d,i/5)
        q=lerp(a,b,(i+1)/5)
        m.beam('Sun shield hanger',h,l,.189,.191,'seam',.023,X)
        m.beam('Sun shield tie',l,q,.171,.221,paint,.029,X)
        for t in (l,h):
            m.disc('Cover pin',t,X,.211,.339,edge,24,.017)
            m.bolt(t+X*.171,X,.111,'gold' if up else 'steel','Outer pin',False)
    p=V((4.124,0.249,13.857))
    m.beam('Traverse',p,p-X*2.763,.226,.326,dark,.026,Z)
    t=p-X*2.763
    m.beam('Inner cleat',t,t+Z*.773,.181,.22,paint,.022,X)
    # One pulley and two chains suspended over the press like a tool rig.
    m.disc('Pulley guard',p-Z*.265,Y,.428,.216,paint)
    m.port('Guide pulley',p-Y*.186-Z*.265,-Y,.381,edge,'seam',trim,.141,5)
    for k in (-1,1):
        a=p-X*.244*k-Z*.482
        for j in range(8):
            m.tor('Sling link',a-Z*j*.224,X if j%2 else Y,.144,.034,'steel',18,8,.587,Z)
    m.block('Travelling yoke',p-Z*2.337,(.931,.484,.413),'copper',.061)
    m.block('Trim',p-Z*2.417,(.967,.524,.116),trim,.025)
    hook=p-Z*2.774
    v=Y
    path=[hook+Z*.316]+[hook+(X*cos(rad(t))+Z*sin(rad(t)))*.276 for t in range(123,337,11)]
    m.tube('Foundry hook',path,.097,dark,16)
    m.port('Rigging pin',p-Z*2.244-Y*.196,-Y,.195,dark,edge,trim,.227,4)
