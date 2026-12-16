"""Machined arc headlights and a two-tone, gravity-hung boiler lamp.
Both the pressed hood and the lens seats have closed backs and rolled edges.
"""
from shop import *
from math import exp

def light_materials(ret,mk,node,port):
    # Radiance is kept low except for the working filament and the tiny optic core.
    # Mantle and rings are deliberately separate from the meal and firebox effects.
    def enamel(key,name,a,b,strength,rough=.31,coat=.58):
        m,t,o=mk(name,a,0.,rough)
        p=node(t,'BsdfPrincipled',313,160)
        p.inputs['Base Color'].default_value=(*a,1.)
        p.inputs['Roughness'].default_value=rough
        p.inputs['Emission Color'].default_value=(*b,1.)
        p.inputs['Emission Strength'].default_value=strength
        p.inputs['Coat Weight'].default_value=coat;p.inputs['Coat Roughness'].default_value=.074
        port(t,p.outputs[0],o.inputs[0]);ret[key]=m
    enamel('lens','15   |   Ground amber • lens shoulder',(.49,.053,.002),(1,.114,.005),.561,.145,.798)
    enamel('pupil','15a  |   Arc centre',(.679,.218,.017),(1.,.42,.136),1.875,.174,.646)
    enamel('mantle','15d  |   Arc mantle',(.936,.614,.274),(1.,.64,.282),3.439,.148,.303)
    enamel('reflector','15e  |   Oxide in cup',(.118,.034,.006),(.335,.071,.009),.289,.231,.686)
    enamel('iris','15b  |   Reflector flutes',(.71,.201,.012),(1.,.354,.013),1.548,.15,.618)
    enamel('wick','14   |   Lamp • orange mica',(.49,.067,.005),(1,.192,.018),2.127,.117,.749)
    enamel('filament','16   |   White-hot mantle',(.731,.25,.061),(1,.463,.132),3.414,.123,.39)
    enamel('vermilion','14b  |   Amber edge band',(.406,.042,.004),(1.,.084,.004),1.17,.197,.81)
    # A translucent cover catches a direct soft-box reflection. The primary light
    # ray passes through a thin shell, which prevents the optic turning opaque.
    m,t,o=mk('15c  |   Convex sight glass',(.46,.276,.098),.0,.129)
    glass=node(t,'BsdfPrincipled',-221,30,'Highly polished mica')
    for key,value in [('Base Color',(.117,.025,.004,1)),('Metallic',.25),('Roughness',.111),('Coat Weight',.885),('Coat Roughness',.048)]:
        glass.inputs[key].default_value=value
    edge=node(t,'LayerWeight',-855,499,'Grazing angle')
    edge.inputs[0].default_value=.295
    multiply=node(t,'Math',-573,520,'Internal reflection')
    multiply.operation='MULTIPLY_ADD'
    port(t,edge.outputs['Fresnel'],multiply.inputs[0])
    multiply.inputs[1].default_value=.55;multiply.inputs[2].default_value=.109
    through=node(t,'BsdfTransparent',-202,322,'Facing pane')
    mix=node(t,'MixShader',181,84,'Cast glass')
    for i,x in enumerate([multiply.outputs[0],through.outputs[0],glass.outputs[0]]):port(t,x,mix.inputs[i])
    port(t,mix.outputs[0],o.inputs[0]);ret['mica']=m

def headlamp(s,up,pos,sign):
    # The optical axis follows the curvature of the moving nose.
    t=.725;a=rad(143 if sign<0 else 37)
    origin=pos(t,a,.058)
    normal=(pos(t+.005,a,.097)-pos(t-.005,a,.097)).cross(pos(t,a+.008,.097)-pos(t,a-.008,.097)).normalized()
    if normal.z<0:normal=-normal
    normal=(normal*.69+V((.51,sign*.78,.372))*.31).normalized()
    tilt=(Z-normal*normal.z).normalized()
    v=normal.cross(tilt).normalized()
    def radial(d):return tilt*cos(rad(d))+v*sin(rad(d))
    def q(r,d,z):return origin+normal*z+radial(d)*r
    center=lambda z:origin+normal*z
    rim='gold' if up else 'chrome';mid='polish' if up else 'steel'
    # A dark stepped seat outlines the mechanism against BOTH shell finishes.
    s.turn('Searchlight • bed',origin,normal,[(-.144,.244),(-.026,.279),(.055,.303),(.084,.302),(.115,.278),(.128,.251),(.121,.158),(-.038,.142)],'iron',72,True,.009)
    s.turn('Searchlight • bollard',origin,normal,[(.066,.282),(.085,.289),(.103,.271),(.129,.249),(.139,.216),(.117,.205),(.071,.211)],'copper' if up else 'belly',64,True,.006)
    s.tor('Rolled optical seam',center(.096),normal,.277,.012,rim,64,12)
    s.tor('Recessed seal',center(.119),normal,.247,.016,'seam',64,12)
    for k in range(12):
        dir=15+k*30
        if not k in (1,10):
            s.disc('Optic nut seat',q(.259,dir,.121),normal,.022,.009,'iron',18,.003)
            s.bolt(q(.259,dir,.124),normal,.016,'gold' if up else 'steel','Optic nut',False)
    s.turn('Fluted lamp rim',origin,normal,[(.099,.229),(.139,.233),(.152,.212),(.152,.198),(.139,.187),(.098,.182)],mid,64,True,.004)
    s.tor('Lens unbroken light edge',center(.151),normal,.215,.009,rim,64,9)
    s.disc('Dark lamp chamber',center(.089),normal,.219,.027,'seam',64,.008)
    # Amber reflector, gold ribs, black lacquer iris and luminous central pupil.
    s.turn('Parabolic amber cup',origin,normal,[(.091,.068),(.088,.181),(.126,.186),(.139,.182),(.128,.157),(.109,.131),(.102,.091)],'lens',72,True,.004)
    for i in range(18):
        d=i*20
        s.loft('Reflector cuts',[
            [q(r,d+k,z+hh) for k,hh in [(-w,-.005),(-w,.002),(0,.005),(w,.002),(w,-.007)]]
            for r,z,w in [(.107,.102,3.),(.134,.112,4.7),(.165,.131,3.7),(.177,.139,2.5)]
        ],'iris' if i%3!=0 else 'hot',0,True)
    s.tor('Amber lens lock',center(.138),normal,.184,.011,'seam',64,10)
    s.tor('Iris aperture',center(.122),normal,.111,.024,'seam',64,10)
    s.tor('Iris ring of light',center(.141),normal,.113,.005,'old',64,10)
    # A shaped pool of orange-white light. The narrow black ferrule,
    # iris, small white centre and coloured glass read at different distances.
    s.turn('Arc lamp • ferrule',origin,normal,[(.091,.079),(.117,.098),(.146,.098),(.157,.09),(.153,.083),(.143,.078),(.093,.07)],'reflector',64,True,.003)
    s.ball('Searchlight • electric core',center(.133),(.088,.088,.047),'pupil',48,23,norm=normal)
    s.turn('Searchlight • arc mantle',center(.151),normal,[(.004,.066),(.018,.063),(.027,.054),(.033,.037),(.036,.017),(.037,.006)],'mantle',56,False,.001)
    for j in (0,3,6,9,12,15):
        d=(j+.5)*20.
        s.loft('Focussing stops',[[q(r,d+dy,h) for dy,h in [(-w,z-.007),(-w,z+.003),(w,z+.003),(w,z-.007)]]
            for r,z,w in [(.134,.124,4.1),(.169,.139,6.2),(.185,.149,6.8)]],'reflector',.001)
    # These two small bright points sit on the first reflecting surface,
    # offset from the filament. They follow the socket through the entire bite.
    s.ball('Lamp • top glint',q(.137,337,.184),(.027,.014,.009),'mantle',24,12,norm=normal)
    s.ball('Lamp • outer glint',q(.148,355,.182),(.008,.008,.006),'pupil',18,9,norm=normal)
    # Protective glass carries a true Fresnel glint over the separate amber iris.
    dome=[(.138+.068*sin(rad(j)),.187*cos(rad(j))) for j in range(0,90,5)]
    dome+=[(.206,.0012)]
    s.turn('Curved sight glass',origin,normal,dome,'mica',64,False,0.)
    # A brow over the aperture throws a narrow wedge of shadow.
    steps=45
    rings=[]
    for i in range(steps):
        f=i/(steps-1)
        d=-77+154*f
        lip=.116+(.128 if up else .103)*sin(pi*f)**.79
        row=[q(r,d,z) for r,z in [(.274,.036),(.295,.041),(.313,.06),(.314,.114),(.288,lip-.017),(.265,lip),(.252,lip-.012),(.264,.115),(.273,.087)]]
        rings.append(row)
    s.loft('Crescent lamp shroud',rings,'copper' if up else 'steel',.004,True)
    s.tube('Shroud rolled bead',[r[5] for r in rings],.013,'gold' if up else 'chrome',10)
    s.tube('Upper sun shield • dark return',[r[6] for r in rings],.014,'iron',10)
    for i in (2,8,36,42):
        p=rings[i][4]
        s.bolt(p,normal,.016,'gold' if up else 'polish','Hood rivet',False)

def lamp(s,up,head):
    s.at('16   Lantern • handle & caged mantle','Pendulum')
    outside='gold' if up else 'polish'
    copper='shine' if up else 'copper'
    silver='gold' if up else 'steel'
    c=head-Z*.838
    # Outer dark steel, a rolled copper inlay, and the pivot beneath the hoist.
    s.tor('Swivel eye',head-Z*.084,Y,.069,.019,outside,36,10,up=Z,aspect=.822)
    s.tor('Hanging link',head-Z*.18,X,.074,.017,copper,32,10,up=Z,aspect=.661)
    def bail(a,h):
        return c+Z*(.326+.302*sin(a))+X*(.157*cos(a))+Y*h
    theta=[pi*j/38 for j in range(39)]
    for d in [-1,1]:
        s.tube('Bail • rolled outer cap',[bail(a,d*.021) for a in theta],.016,outside,12)
    s.tube('Bail • copper web',[bail(a,0) for a in theta],.021,copper,14)
    for side in (1,-1):
        p=c+X*.157*side+Z*.327
        s.cyl('Bail mounting pin',p-Y*.08,p+Y*.08,.036,outside,24,.005)
        s.disc('Bail pin centre',p-Y*.079,Y,.017,.025,copper,14,.003)
    s.turn('Canopy • vented cap',c,Z,[(.201,.196),(.239,.262),(.268,.261),(.285,.24),(.309,.183),(.346,.13),(.411,.108),(.428,.084),(.436,.049)],'copper',32,bev=.005,smooth=True)
    s.tor('Canopy bright return',c+Z*.257,Z,.257,.016,outside,48,10)
    s.tor('Canopy rim',c+Z*.32,Z,.172,.009,copper,48,10)
    s.turn('Roof top button',c,Z,[(.365,.119),(.387,.121),(.402,.151),(.418,.152),(.447,.102),(.47,.076)],outside,32,bev=.003)
    s.tor('Lantern cap fillet',c+Z*.419,Z,.144,.01,copper,40,10)
    for i in range(12):
        v=rot(X,Z,i*30+15)
        s.beam('Chimney vent',c+v*.156+Z*.33,c+v*.135+Z*.367,.03,.021,'iron',.006,Z.cross(v))
    s.turn('Wick reservoir',c,Z,[(-.373,.047),(-.355,.105),(-.333,.116),(-.309,.183),(-.277,.206),(-.245,.201),(-.214,.171)],'copper',32,bev=.008)
    s.tor('Cage shoe',c-Z*.262,Z,.201,.015,outside,40,10)
    s.tor('Lower sole',c-Z*.327,Z,.143,.009,'shine',40,10)
    # Dark orange edges of the chimney, hotter vertical filament, and flint.
    s.turn('Amber mica chimney',c,Z,[(-.243,.114),(-.217,.136),(-.168,.155),(-.045,.171),(.123,.186),(.207,.178),(.235,.142)],'wick',32,bev=.005)
    for sign in (-1,1):
        s.band('Glass attenuation',c+Z*.194*sign,Z,.186 if sign>0 else .156,.064,.021,'vermilion',32,.006)
        s.tor('Jacket end',c+Z*.222*sign,Z,.196 if sign>0 else .168,.011,'iron',44,10)
    for i in range(6):
        d=rot(X,Z,60*i+15)
        ey=Z.cross(d)
        mid=rot(d,Z,30)
        fire=[c+mid*r+Z*z for z,r in [(-.162,.156),(-.123,.165),(-.041,.174),(.074,.185),(.156,.186)]]
        s.tube('Amber mantle • vertical cut',fire,[.014,.026,.039,.027,.011],'filament',12,up=ey,aspect=.526)
        foot=c+d*.184-Z*.26;tip=c+d*.249+Z*.244
        s.beam('Frame • cage upright',foot,tip,.034,.043,outside,.007,ey)
        s.beam('Frame • copper inset',foot+d*.019+Z*.023,tip+d*.019-Z*.02,.016,.012,copper,.004,ey)
        for p in [tip,foot]:
            s.bolt(p+d*.019,d,.02,silver,'Basket screw',False)
        if i in [3,4]:
            for z in [-.16,.135]:
                p=c+d*(.22+.129*z)+Z*z
                s.band('Glass door hinge',p,Z,.034,.061,.024,outside,20,.004)
                s.disc('Door hinge pin',p+Z*.006,Z,.017,.089,copper,20,.002)
    if up:
        s.tor('Gilt protection band',c-Z*.041,Z,.221,.014,'gold',48,10)
        s.tor('Dark belt lining',c-Z*.022,Z,.22,.009,'iron',48,10)
    s.turn('Wick adjuster',c,Z,[(-.47,.012),(-.421,.062),(-.384,.059),(-.362,.035)],outside,16,bev=.006)
    s.tor('Valve bevel',c-Z*.396,Z,.063,.009,copper,28)
    # The point source sits just inside the body-side frame, not out at the tip.
    light=bpy.data.lights.new('Amber spill • boiler lamp','POINT')
    light.color=(1,.207,.015);light.energy=58 if up else 64
    light.shadow_soft_size=.167
    obj=bpy.data.objects.new('Working lantern • local light',light)
    obj.location=c+V((-.214,-.072,-.026));s.link(obj)
