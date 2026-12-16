"""Hot-work side of the Gantry. All beams, bricks, billets and lifting gear
are modelled here. The exposed three-stop wheel feeds a heated riveting jig.
"""
from shop import *
import elevator as el
import lanterns,random

def roundhouse(m,up,arch):
    paint,trim,dark,edge=el.colors(up)
    c=el.ROTARY
    m.at('20   Rotary magazine','Hull')
    # A pitch wheel takes the transferred lamp at six o'clock. The mount
    # swings around a shaft behind the lamp, keeping its mantle upright.
    m.disc('Back of the magazine',c+Y*.461,Y,2.611,.132,'seam',84,.043)
    m.disc('Dark casting',c+Y*.363,Y,2.323,.123,'soot',84,.025)
    m.cyl('Main shaft',c+Y*.598,c+Y*.229,.316,'nickel')
    m.parent=m.bone('Rotary rack',c,c+Y*.671,'Hull','Transfer wheel')
    m.band('Outer ring',c,Y,2.419,.19,.272,'steel',84,.032)
    m.band('Inner ring',c-Y*.057,Y,2.23,.173,.089,trim,84,.012)
    m.band('Hub',c,Y,.829,.426,.379,paint)
    m.crown(c-Y*.214,-Y,.647,9,.077,edge,'Hub bolts')
    for j in range(3):
        q=Q(Y,-TAU*j/3)
        v=q@(-Z)
        p=c+v*el.DIST
        m.disc('Drop-arm seat',p,Y,.522,.433,'bronze' if not up else 'brass')
        m.port('Pivot cap',p-Y*.217,-Y,.43,'seam',edge,'steel',.156,7)
        m.beam('Spoke',c+v*.54,p-v*.447,.221,.622,paint,.039,Y,.188,.331)
        m.beam('Spoke ridge',c-Y*.115+v*.55,p-v*.466-Y*.116,.11,.214,trim,.02,Y,.103,.119)
        m.beam('Spoke tip',p+v*.332,c+v*2.352,.204,.407,edge,.035,Y)
        for k in (-1,1):
            t=Q(Y,rad(k*38))@v
            m.beam('Spring web',p+v*.178,c+t*2.352,.148,.204,'nickel',.019,Y)
    for i in range(33):
        q=Q(Y,TAU*i/33)
        m.block('Magazine teeth',c+q@Z*2.414,(.216,.225,.199),edge,.027,q)
    m.parent='Hull'
    # The back end receives the actual unit lamp on a matching shoe.
    lanterns.cradle(m,up,el.STAGE-lanterns.HOOK,'Received lantern')
    m.at('21   Casting hall • front','Hull')
    # The lower bearing and the magazine are visible below the cantilever.
    m.block('Upper gate register',(0.,3.646,14.46),(6.305,.31,.269),dark,.036)
    # The right-hand pocket shuts once the lamp passes through it. The
    # cycle boundary lies with both transfer ports closed.
    k=el.carriage(15)
    p=V((1.675,3.195,12.658))
    m.parent=m.bone('Drawing gate',p,p+Z*.424,'Hull','Transfer wheel')
    m.block('Hammer finish',p,(2.844,.136,1.337),'steel',.086)
    for j in range(4):
        b=p-Y*.141+Z*((j-1.5)*.331)
        m.block('Louvre',b,(2.686,.193,.293),'weathered',.061)
        m.block('Vane edge',b-Y*.093-Z*.107,(2.715,.103,.071),trim,.023)
    m.parent='Hull'
    for x in [-3.108,3.442]:
        m.block('Vertical track',(x,3.124,12.764),(.151,.371,2.16),'seam',.023)
        m.block('Polished edge',(x+.046,2.926,12.764),(.063,.087,2.113),trim,.014)
    p=V((-1.594,2.289,12.806))
    m.block('Pinion column',p+Y*.438,(.353,.179,2.209),'steel',.024)
    # A three-spoke indicator pinion turns with the internal magazine.
    m.cyl('Pinion spindle',p+Y*.471,p+Y*.103,.121,'nickel')
    m.disc('Back bearing',p+Y*.202,Y,.244,.193,'steel')
    m.band('Three-stop guard',p+Y*.216,Y,.927,.116,.12,'seam')
    m.parent=m.bone('Index pinion',p,p+Y*.468,'Hull','Transfer wheel')
    m.port('Index pinion boss',p-Y*.129,-Y,.346,'seam',paint,trim,.251,6)
    m.disc('Boss',p-Y*.296,Y,.16,.251,trim,9)
    m.band('Timing ring',p,Y,.66,.162,.142,'brass' if up else 'copper')
    for j in range(3):
        v=rot(-Z,Y,j*120+14)
        w=rot(v,Y,27)
        m.beam('Index pinion • arms',p+v*.133,p+w*.617,.177,.177,trim,.034,Y,.128,.16)
        m.bolt(p-Y*.121+w*.572,-Y,.086,dark,'Index pinion • pins',False)
        v=rot(v,Y,59.)
        w=rot(v,Y,-18.)
        m.beam('Index pinion • webs',p+v*.207,p+w*.599,.151,.093,dark,.018,Y)
    for j in range(18):
        v=rot(X,Y,j*20)
        m.beam('Pinion teeth',p+v*.606,p+v*.763,.152,.131,trim,.016,Y,.141,.129)
    m.parent='Hull'
    import canopy
    canopy.hall(m,up)

def rolling_mill(m,up,arch,light):
    """The visible press is set on a bevel across the corner of the site.
    A blackened upper die closes on three different copper blanks in turn.
    The repeated chucks turn the rough forgings into a jaw at game scale.
    """
    paint,trim,dark,edge=el.colors(up)
    angle=rad(57)
    rot=Q(Z,angle)
    u=rot@X;n=-(rot@Y)
    m.at('22   Jaw mill • discharge apron','Hull')
    a=V((4.269,-2.108,.752))
    def p(i,j,k):return a+u*i+n*j+Z*k
    def box(name,i,j,k,size,mat,bevel=.034):
        m.block(name,p(i,j,k),size,mat,bevel,rot)
    box('Mill bed • basalt',0.,-.672,.387,(5.392,2.553,.719),'joints',.057)
    box('Apron',0.,-.494,.687,(5.364,2.196,.233),'cream',.042)
    box('Refractory floor',0.,-.917,.891,(4.924,1.996,.241),'steel',.046)
    for i in range(-3,4):
        box('Hot rails',i*.526,.137,.941,(.186,1.741,.223),'nickel' if i%2 else 'bronze',.028)
        box('Open clinker pit',i*.526+.239,.075,.857,(.234,1.188,.141),'heat',.02)
    # The outer flange of the socket must clear the line of sight to the
    # lamp as the middle two steps climb past the cheek of the press.
    tool_track=1.462
    # Fireclay back with vertical sight lines through to the pouring shop.
    box('Deep reveal',0.,-1.602,3.988,(4.874,.379,6.426),'soot',.08)
    for j in range(-4,5):
        h=3.633+1.462*math.cos(j*.366)
        box('Drawn hot glass',j*.399,-1.379,1.208+h*.5,(.359,.166,h),'heat' if abs(j)<3 else 'pane',.071)
    for z in [1.667,3.095,5.072]:
        box('Back rail',0.,-1.23,z,(4.581,.153,.168),'steel',.017)
    for sign in (-1,1):
        for j in range(10):
            box('Limestone return',sign*2.174,-.72,.912+j*.512,(.701,1.806,.499),
              ['sand','peach','sand','cream','stone'][(j+sign)%5],.027)
        box('Firebox foot',sign*2.189,-.261,.698,(.924,1.246,1.2),'stone',.052)
        box('Anvil frame',sign*2.119,.174,3.149,(.419,.48,4.231),dark,.063)
        box('Copper trim',sign*2.119,.436,3.031,(.176,.103,3.748),trim,.023)
        box('Corbel cap',sign*2.098,.087,4.949,(.913,.941,.334),'brass' if up else 'peach',.047)
        for j in range(5):m.bolt(p(sign*2.119,.487,1.445+j*.783),n,.08,dark,'Pier bolts',False)
        # Diagonal braces rising toward the crown of the furnace.
        m.beam('Knee',p(2.069*sign,.14,4.221),p(1.116*sign,.14,5.668),.312,.219,paint,.038,n)
        box('Service duct',sign*tool_track,-.571,5.972,(.681,1.604,2.388),paint,.099)
    for j in range(7):
        a0=180*j/7
        arch(m,'Cinder hood',a+n*.17,u,-n,1.862,2.429,4.96,2.03,
             ('copper' if j%2 else 'bronze') if not up else ('copper' if j%2 else 'brass'), a0+.211,a0+25.486,.033,11)
        m.bolt(p(2.119*cos(rad(a0+12.86)),.196,4.96+2.119*sin(rad(a0+12.86))),n,.117,trim,'Keystone rivets')
    arch(m,'Die opening',a+n*.354,u,-n,1.675,1.912,4.96,.417,'seam',bevel=.037,segments=32)
    arch(m,'Fore edge',a+n*.408,u,-n,1.694,1.772,4.96,.141,trim,bevel=.018,segments=32)
    # Press dies are driven from the three independently clocked valves.
    box('Drag rest',0.,-.306,1.458,(3.642,1.019,.328),'seam',.053)
    box('Anvil band',0.,-.272,1.712,(3.412,1.073,.161),'nickel',.041)
    for j in range(3):
        x=(j-1)*1.043
        y=-.336
        box('Hot jaw blank',x,y,1.917,(.938,.901,.265),'gold' if up else 'shine',.053)
        m.turn('Drawn tooth',p(x,y,2.032),Z,[(0.,.403),(.253,.336),(.626,.139),(.842,.034)],'gold' if up else 'nickel',16,False,.026)
        m.band('Overhead slide',p(x,y,5.329),Z,.478,1.446,.268,'steel',36,.033)
        m.band('Socket trim',p(x,y,4.705),Z,.519,.214,.166,trim,32)
        m.port('Crosshead wheel',p(x,.079,5.372),n,.382,'seam','nickel',paint,.136,4)
        b=p(x,y,3.246)
        name=el.plunger(1,j)
        m.parent=m.bone(name,b,b+Z*.558,'Hull','Drawing press')
        m.cyl('Mandrel',b+Z*.341,b+Z*2.142,.177,'nickel')
        m.turn('Hammer head',b,Z,[(-.238,.413),(-.143,.451),(.013,.404),(.439,.402),(.537,.222)],paint,24,False,.023)
        m.disc('Striking face',b-Z*.279,Z,.456,.146,dark,24,.024)
        m.band('Girdle',b+Z*.163,Z,.423,.131,.105,trim)
        m.parent='Hull'
    # Tall rear block flanks the winding engine.
    # Each pier ends in a forged seat with clear access to the three dies.
    for sign in (-1,1):
        for j in range(3):
            box('Firebox cornice',sign*tool_track,-.556,7.011+j*.225,(.939+.064*j,1.821,.207),
                ('brick','peach','copper')[j],.04)
        box('Tool socket',sign*tool_track,-.556,7.596,(.796,1.544,.239),'seam',.062)
        for i in range(-1,2):
            c=p(tool_track*sign,-.556+i*.441,7.729)
            m.port('Tool mount',c,Z,.203,'bronze','soot',trim,.114)
    m.block('Side firewall',(3.141,.288,4.169),(1.541,2.774,6.78),'brick',.088)
    m.block('Bed return',(2.968,2.353,4.256),(.864,2.077,6.628),'steel',.064)
    m.block('Engine plate',(3.533,2.763,4.309),(.616,3.579,6.378),'bronze',.037)
    light(m,'Draw furnace',p(-.066,-1.08,2.378),139.,(1.,.232,.026),.466)
    light(m,'Heat off the dies',p(.22,.563,1.331),48.,(1.,.365,.044),.39)


def stacks(m,up,light):
    """The pressure bank faces the approach used by the adventure camera."""
    paint,trim,dark,edge=el.colors(up)
    m.at('23   Expansion house','Hull')
    for j in range(3):
        y=[.344,el.GUIDE.y,el.SECONDARY.y][j]
        x=-4.544
        top=[10.648,el.GUIDE.z,el.SECONDARY.z][j]
        root=V((x,y,.75))
        flue=V((x,y,top))
        m.block('Combustion chamber',(-3.623,y,3.737),(2.419,2.139,5.971),'brick',.088)
        m.block('Tie course',(-3.66,y,1.173),(2.794,2.127,.757),'stone',.073)
        for k in range(9):
            c=V((-4.806,y,1.859+k*.565))
            m.block('Face block',c,(.39,2.128,.553),'peach' if k%3 else 'sand',.029)
        m.block('Return grille',(-5.027,y,3.522),(.322,1.535,3.413),'seam',.074)
        m.block('Copper panel',(-5.204,y,3.816),(.128,1.211,2.431),paint,.061)
        m.block('Chimney inspection',(-5.276,y,3.961),(.067,.891,1.481),'pane',.061)
        for side in (-1,1):
            m.block('Vents',(-5.313,y+side*.173,3.968),(.059,.093,1.531),dark,.018)
        m.port('Combustion face',(-5.127,y,2.254),-X,.625,paint,'slit',trim,.197,9)
        m.block('Spring cornice',(-3.913,y,6.845),(2.673,2.173,.413),'cream',.041)
        p0=V((x,y,7.011))
        m.cyl('Brick uptake',p0,flue-Z*1.011,.961,'weathered',44,.061,.755)
        m.band('Brick strap',p0+Z*.359,Z,.977,.229,.234,dark)
        m.band('Hot collar',p0+Z*.651,Z,.916,.188,.161,trim)
        for k in range(9):
            v=rot(X,Z,k*40)
            m.beam('Vertical tie',p0+Z*.781+v*.872,flue-Z*1.194+v*.732,.139,.163,'brass' if up else 'weathered',.028,v)
        m.turn('Flare',flue,Z,[(-1.366,.793),(-1.164,.921),(-1.051,.91),(-.931,.741),(-.583,.655),(-.454,.729),(-.325,.742),(-.176,.566),(-.171,.373),(-.581,.365)],dark,46,True,.029)
        m.band('Max pressure',flue-Z*.394,Z,.766,.143,.122,trim)
        k=el.plunger(-1,j)
        v=flue-Z*.057
        m.parent=m.bone(k,v,v+Z*.557,'Hull','Low pressure pistons')
        m.cyl('Piston',v-Z*.747,v+Z*.157,.34,'nickel',28)
        m.turn('Ballast',v,Z,[(-.095,.461),(.044,.698),(.192,.697),(.253,.452),(.388,.335),(.427,.229)],paint,46,False,.025)
        m.band('Crown ring',v+Z*.129,Z,.733,.121,.156,trim)
        m.disc('Safety',v+Z*.427,Z,.251,.125,dark,8)
        m.parent='Hull'
        # Three horizontal bends with ribbed steam joints, like the shoulders
        # of the machines waiting below. The third is gilded on the upgrade.
        n=V((-.751,-.66,0.)).normalized()
        a=flue-Z*1.907+n*.34
        b=a+n*.666
        path=[a]+list(cubic([b,b+n*.779,b+n*.866+Z*.322,b+n*.866+Z*.916],9))
        m.tube('Elbow',path,.436,'weathered',26)
        q=path[-1]
        m.band('Elbow mouth',q,Z,.526,.227,.268,trim,36,.024)
        m.disc('Elbow shadow',q+Z*.069,Z,.357,.076,'seam')
        m.cyl('Elbow valve',q-X*.249+Z*.133,q+X*.249+Z*.133,.066,edge,16)
    # Boiler below the release valve. Front gauge below its two dark hoods.
    p=el.PORT
    root=V((p.x,p.y,.753))
    m.block('Sump',root+Z*.458,(2.273,2.714,.967),'stone',.103)
    m.block('Sump coping',root+Z*.993,(2.401,2.845,.346),'peach',.06)
    m.turn('Expansion vessel',root,Z,[(.98,.823),(1.142,1.103),(1.466,1.153),(1.764,1.052),(4.128,1.052),(4.414,1.148),(4.588,1.117),(4.957,.969),(5.321,.563)],paint,48,False,.033)
    for k in [1.525,1.92,3.794,4.114,4.394]:
        m.band('Boiler strap',root+Z*k,Z,1.164,.174,.181,trim if k in [1.92,4.394] else dark)
    for i in [0,-1]:
        v=-Y if not i else -X
        m.port('Inspection',root+Z*2.88+v*1.018,v,.827,'seam','pane',edge,.237,9)
        for sign in [-1,1]:
            n=Z.cross(v)
            a=root+Z*2.88+v*1.17+n*sign*.213
            m.cyl('Burn guards',a-Z*.659,a+Z*.655,.076,dark,16)
    side=root+Z*4.208
    for j in (-1,1):
        a=side+X*.539*j
        m.tube('Steam pipe',[a,a+Y*1.014,a+Y*1.32+Z*.285,a+Y*1.551+Z*1.31,a+Y*1.882+Z*1.544,a+Y*3.383+Z*1.589],.183,'copper',24)
        m.band('Band',a+Y*1.814+Z*1.473,Y,.254,.198,.117,trim)
    light(m,'Side return',root+Z*2.81-Y*1.667,18.,(1.,.345,.128),.277)


def return_bank(m,up,light):
    m.at('24   Machinery hall','Hull')
    # The upper run passes through a cut-out between the saddle beams.
    # The hidden return must also clear the front wall of the pit.
    m.block('Magazine pit',(0.,4.988,4.188),(5.292,2.161,6.939),'joints',.131)
    for sign in (-1,1):
        m.block('Rafter support',(sign*2.813,3.913,7.708),(1.862,2.456,.293),'steel',.063)
        m.block('Well cheeks',(sign*2.547,3.926,3.937),(.327,.549,6.312),'joints',.071)
    m.block('Magazine lintel',(0.,4.561,7.708),(4.136,1.232,.293),'steel',.063)
    m.block('Recovery plate',(0.,6.021,3.994),(5.751,.271,6.283),'steel',.122)
    for i in (-2,-1,0,1,2):
        c=V((i*1.038,6.124,3.266))
        m.block('Hot cell',c,(.878,.498,3.684),'bronze',.128)
        m.block('Inspection slot',c+Y*.284,(.615,.096,2.36),'pane',.061)
        m.block('Tie',c+Y*.327,(.157,.116,2.68),'seam',.023)
        m.port('Cold drain',c+Y*.136+Z*2.589,Y,.463,'seam','copper','nickel',.23,7)
    for i in range(-4,5):
        h=2.547 if i else 1.683
        m.block('Inlet ramp',(i*.41,-5.58,.837),(.304,1.58,.19),'nickel' if i%2 else 'seam',.027)
    m.block('Inlet threshold',(0.,-6.355,.812),(4.118,.286,.237),'bronze',.036)
    for side in (-1,1):
        m.block('Counterweight vault',(side*2.547,1.464,3.428),(.539,3.722,5.458),'brick',.081)
        n=X*side
        m.beam('Counterweight support',V((side*2.616,-2.445,1.168)),V((side*2.616,1.476,6.671)),.361,.686,'bronze',.037,X)
        m.beam('Top rail',V((side*2.093,1.758,5.946)),V((side*2.093,2.646,8.666)),.362,.416,'steel',.027,Y)
    # The gilded hall recovers exhaust through a raised condenser and a
    # radial cooling rotor, and has room for a second bank of jaw plates.
    if not up:return
    m.at('25   Copperjaw • heat recovery','Hull')
    m.block('Condenser floor',(0.,7.737,1.416),(9.086,3.425,1.455),'joints',.135)
    for i in range(4):
        for j in range(3):
            p=V((4.422,6.448+i*.844,1.005+j*.466))
            mat=['sand','stone','stone','sand','peach'][(i+j*3)%5]
            m.block('Cooling brick',p,(.377,.811,.428),mat,.042)
    m.block('Slag course',(4.426,7.769,2.173),(.661,3.66,.214),'brass',.041)
    m.block('Heat recovery body',(0.,7.741,4.944),(8.277,3.096,5.907),'brick',.133)
    m.block('Gilded course',(0.,7.761,7.737),(8.694,3.417,.429),'brass',.071)
    for j in range(-3,4):
        t=V((1.128*j,9.356,4.357))
        m.block('Discharge door',t,(1.097,.41,3.963),'seam',.136)
        m.block('Return grille',t+Y*.233,(.691,.17,3.287),'brass',.063)
        for k in range(7):
            m.block('Return vents',t+Y*.347+Z*(.414*k-1.231),(.818,.311,.237),'bronze',.04,Q(X,.481))
    axis=V((4.286,7.416,8.817))
    m.port('Heat exchanger',axis,X,2.059,'seam','soot','gold',.53,18)
    m.band('Air duct',axis+X*.661,X,1.839,.691,.184,'brass')
    m.parent=m.bone('Condenser fan',axis,axis+X*.655,'Hull','Cooling')
    for j in range(7):
        a=TAU*j/7
        u=rot(Y,X,360*j/7);v=rot(u,X,-23)
        b=axis+X*.717
        m.beam('Fan blade',b+u*.244,b+v*1.574,.179,.269,'brass',.039,X,.198,.628)
        m.beam('Blade edge',b+X*.114+u*.319,b+X*.114+v*1.558,.049,.097,'gold',.017,X)
    m.port('Hub',axis+X*.878,X,.477,'seam','gold','brass',.307,8)
    m.parent='Hull'
    # Ventilation grill feeding the condenser fan from the discharge floor.
    p=V((4.176,7.747,4.143))
    m.block('Recirculation intake',p,(.213,2.684,3.603),'seam',.113)
    for j in range(7):
        a=p+Z*(j*.44-1.312)+X*.181
        m.block('Pitch vane',a,(.331,2.436,.246),'copper' if j%3 else 'brass',.042,Q(Y,.391))
        m.block('Vane edge',a+X*.161-Z*.059,(.114,2.468,.083),'gold',.021)
    for sign in (-1,1):
        a=p+Y*1.129*sign+X*.419-Z*1.967
        b=a+Z*3.617
        c=b-Y*sign*.656+Z*.934
        m.tube('Reflux pipe',[a,b-Z*.339]+cubic([b,b+Z*.526,c-Z*.441,c],13)+[c+Z*.284],.236,'brass',32)
        for z in [.376,1.947,3.377]:
            m.band('Pipe clip',a+Z*z,Z,.317,.194,.126,'gold',32,.017)
            m.bolt(a+Z*z+X*.281,X,.099,'seam','Clamp')
        m.block('Pipe stool',a+Z*.201,(.751,.693,.474),'bronze',.046)
    for i in range(-3,4):
        t=V((1.128*i,9.379,6.829))
        m.beam('Discharge arch',t-X*.592-Z*.277,t+Z*.253,.167,.223,'brass',.024,Y)
        m.beam('Discharge arch',t+Z*.253,t+X*.592-Z*.277,.167,.223,'brass',.024,Y)
    # Telescoped necks above the crossfeed. The lower shell and both
    # pipe saddles remain seated on the original return passage.
    neck=1.416
    for j in range(2):
        p=V((-.531+2.688*j,7.821,7.927))
        m.turn('Receiver',p,Z,[(0.,1.129),(.457,1.368),(1.128,1.342),(3.354,1.119),(4.312,1.293),(4.973,1.271),(5.481,.837),(7.513+neck,.826),(8.17+neck,.933),(8.49+neck,.417)],'copper',44,False,.068)
        for z,r,h in [(1.029,1.427,.267),(3.352,1.29,.223),(4.16,1.416,.277),(4.921,1.396,.364),(5.562,.946,.199),(7.213,.973,.278),(7.956,1.06,.312)]:
            m.band('Gilt ligature',p+Z*(z+neck*(z>7.)),Z,r,h,.239,'gold' if z in [3.352,4.921,7.956] else 'brass')
        for k in range(11):
            a=rot(X,Z,k*360/11.)
            b=p+a*.846
            m.beam('Fluting',b+Z*5.601,b+Z*(7.884+neck),.176,.144,'brass' if k%2 else 'seam',.022,a)
        m.band('Upper vent',p+Z*(8.373+neck),Z,.606,.316,.172,'seam')
        m.disc('Air slit',p+Z*(8.48+neck),Z,.497,.13,'soot')
    m.cyl('Return pipe',V((-.531,7.822,14.427)),V((2.157,7.822,14.427)),.344,'brass')
    for i in [.338,1.285]:m.disc('Clamp',V((i,7.822,14.427)),X,.473,.267,'gold')

def factory(m,up,arch,light):
    roundhouse(m,up,arch)
    before=set(m.parts)
    old=set(m.joints)
    rolling_mill(m,up,arch,light)
    def shift(v):
        a=V((4.269,-2.108,.752))
        return a+(V(v)-a)*.851
    for key in set(m.parts)-before:
        group,bone,part=key[:3]
        if part in ('Side firewall','Bed return','Engine plate'):continue
        for i,(vs,fs) in enumerate(m.parts[key]):
            m.parts[key][i]=([shift(v) for v in vs],fs)
    for k in set(m.joints)-old:
        a,b,parent,label=m.joints[k]
        m.joints[k]=(shift(a),shift(b),parent,label)
    for obj in [bpy.data.objects['Draw furnace'],bpy.data.objects['Heat off the dies']]:
        obj.location=shift(obj.location)
    stacks(m,up,light)
    return_bank(m,up,light)
    pressure_trusses(m,up)
    cooling_drum(m,up)
    firebox_air(m,up)


def firebox_air(m,up):
    """Low louvered air register with a folded return above the firebrick.
    The inboard face clears the whole chain and never crosses the footway.
    """
    paint,trim,dark,edge=el.colors(up)
    m.at('28   Firebox air register','Hull')
    c=V((3.141,.288,7.559))
    # The deep throat sits inside a bolted cast rim. The slats open rearward,
    # away from the person approaching the inspection door at the lower end.
    m.block('Firebrick neck',c-Z*.107,(1.596,2.641,.213),'sand',.039)
    m.block('Cast lip',c+Z*.041,(1.595,2.69,.154),'steel',.044)
    m.block('Flue slot',c+Z*.126,(1.226,2.174,.054),'soot',.013)
    for s in (-1,1):
        m.block('Angle strip',c+X*s*.676+Z*.163,(.209,2.484,.183),paint,.028)
        m.block('End flange',c+Y*s*1.155+Z*.166,(1.336,.187,.191),dark,.028)
        m.block('Lip polish',c+X*s*.555+Z*.212,(.053,2.225,.075),trim,.012)
        for side in (-1,1):
            m.bolt(c+X*s*.673+Y*side*1.157+Z*.256,Z,.081,edge,'Grate • bolts')
    for k in range(-2,3):
        p=c+Y*(k*.397)+Z*.246
        m.block('Intake vane',p,(1.196,.292,.088),paint if up else 'weathered',.019,Q(X,.613))
        m.block('Rolled louvre',p+Y*.114+Z*.083,(1.172,.071,.086),edge,.015,Q(X,.613))
    # Separate the flat return wall with a small field-service cover, on the
    # opposite side of the geared hammer. The top of the wall bears the duct.
    v=c-X*.779-Z*.743
    m.block('Draft cover seat',v,(.123,2.174,1.181),'seam',.053)
    m.block('Draft cover',v-X*.074,(.087,1.962,.995),paint,.037)
    m.port('Locking collar',v-X*.129,-X,.399,'seam','steel',trim,.106,6)
    m.bolt(v-X*.192,-X,.161,edge,'Locking spindle',True)
    for side in (-1,1):
        for s in (-1,1):m.bolt(v-X*.116+Y*s*.841+Z*side*.356,-X,.075,dark,'Door screws',False)


def pressure_trusses(m,up):
    paint,trim,dark,edge=el.colors(up)
    m.at('26   Triple return and recuperator','Hull')
    # The open space above the return is deliberate.
    # Fireclay bed wraps around the visible corner of the pressure bank.
    for j in range(8):
        p=V((-3.644,-.879,1.851+j*.645))
        for sign in (-1,1):
            m.block('Outer brick',p+X*sign*.556,(1.086,.236,.601),
               ['peach','sand','brick','peach'][(j+sign)%4],.036)
    m.block('Tall intake',(-3.149,-1.101,4.119),(1.263,.271,3.922),'seam',.089)
    for k in range(6):
        m.block('Intake louvres',(-3.149,-1.334,2.788+k*.507),(.971,.289,.339),paint,.046,Q(X,.526))
    for sign in (-1,1):
        m.block('Recess frame',(-3.149+.626*sign,-1.287,4.149),(.171,.216,3.967),edge,.029)
    # Twin hot pipes connect the die bed to the winding engine.
    for k in range(2):
        a=V((4.993+k*.206,-1.353+.181*k,5.413))
        b=V((5.529+k*.396,1.913,7.867))
        run=cubic([a,a+Z*2.013,b-Y*1.381,b],17)
        m.tube('Compound exhaust',run,.148,paint,26)
        for t in [.226,.414,.742]:
            p=sample(run,t)
            n=(sample(run,t+.01)-sample(run,t-.01)).normalized()
            m.disc('Expansion piece',p,n,.193,.166,trim,28,.021)
    # Platform for parts waiting to be loaded, integral to the foundation.
    for s in (-1,1):
        m.block('Cable trough',(s*2.255,-5.431,.818),(.351,2.113,.194),dark,.025)
        for j in range(5):
            m.block('Trough cover',(s*2.255,-6.287+.413*j,.942),(.446,.371,.097),paint,.013)
        m.block('Carrier guide',(s*2.363,-5.401,1.131),(.256,1.933,.314),'steel',.032)
        for j in range(4):
            m.block('Clasp',(s*2.363,-6.131+.476*j,1.316),(.327,.363,.172),'brass' if up else 'nickel',.021)

def cooling_drum(m,up):
    """Fixed louvred back of the indexing gear, and two shunt ducts."""
    paint,trim,dark,edge=el.colors(up)
    m.at('30   Settling chamber and cooling louvres','Hull')
    a=V((-.432,6.452,11.166))
    if not up:
        m.disc('Circular back',a,Y,2.447,.164,'bronze',64,.061)
        m.disc('Deep radiator',a+Y*.134,Y,2.305,.199,'soot',64)
        m.band('Radiator frame',a+Y*.214,Y,2.429,.204,.221,'copper',64,.037)
        m.band('Return',a+Y*.333,Y,2.339,.106,.064,trim,64)
        m.crown(a+Y*.353,Y,2.375,22,.083,'steel','Frame stud',.017)
        for j in range(-5,6):
            z=.393*j
            w=math.sqrt(2.186**2-z**2)
            p=a+Z*z+Y*.245
            m.block('Louvre shadow',p,(2*w,.171,.312),'slit' if j%3 else 'deep',.075)
            m.block('Louvre',p+Y*.087,(2*w,.283,.193),'bronze' if j%3 else 'weathered',.031,Q(X,-.541))
        for s in (-1,1):
            p=a+Y*.433+X*s*.713
            m.block('Slat holder',p,(.137,.223,4.274),'steel',.024)
            for k in range(9):
                m.bolt(p+Z*(k-4)*.493+Y*.107,Y,.081,trim,'Grille pins')
        m.port('Return bearing',a+Y*.43,Y,.774,paint,edge,trim,.308,10)
        m.disc('Axle',a+Y*.674,Y,.387,.237,'steel',16)
        m.disc('Axle cap',a+Y*.774,Y,.272,.194,'copper',8)
        m.block('Magazine separator',(-.412,6.402,7.773),(6.035,.681,.483),'weathered',.058)
        for j in range(5):
            p=V(((j-2)*1.038,6.396,3.498))
            for z in [-1.33,-.011,1.219]:
                m.block('Retaining band',p+Z*z,(.788,.169,.103),'copper',.022)
    # A narrow, shielded sight glass and two broad pipes make the tall
    # wall behind the winding engine functional in profile and from behind.
    a=V((3.893,3.444,6.243))
    m.block('Brush housing',a,(.247,1.687,2.538),'seam',.084)
    for j in range(4):
        t=a+Z*(.467*j-.702)+X*.125
        m.block('Hot lamp',t,(.082,1.421,.251),'slit',.032)
        m.block('Vaned outlet',t+X*.082+Z*.088,(.233,1.49,.128),paint,.024,Q(Y,.371))
    for sign in (-1,1):
        o=a+Y*sign*.869+X*.24-Z*.912
        z=o+Z*2.49
        end=z+Z*.543-X*1.638
        path=[o]+cubic([z-Z*.45,z+Z*.548,end+X*1.071,end],13)
        m.tube('Overhead steam',path,.184,paint,28)
        for d in [0.,1.414,2.233]:
            m.band('Overhead collar',o+Z*d,Z,.248,.197,.088,trim)
        m.block('Steam shoe',o-Z*.16,(.681,.692,.528),'bronze',.054)
