"""Copperjaw. A kidney-shaped steam chest and a low pilot furnace.
There is no flame outlet. The two openings show different parts of the plant.
"""
from shop import *
from math import exp
def surfaces(ret,mk,node,port,noise,ramp,op):
    # Passing vapour crosses the glass, with a warm-lit return jacket behind it.
    m,t,o=mk('22   |   Amber steam window',(.582,.103,.008),.008,.172)
    xyz=node(t,'TexCoord',-1677,102,'Steam in return line').outputs['Object']
    shift=node(t,'VectorMath',-1371,92,'Convected steam')
    shift.operation='ADD';port(t,xyz,shift.inputs[0])
    steam=noise(t,shift.outputs[0],7.37,4,-1110,252,'Saturated vapour')
    swirl=noise(t,shift.outputs[0],20.,2,-1110,-127,'Fog')
    mix=op(t,'ADD',op(t,'MULTIPLY',steam,.77,-846,259),op(t,'MULTIPLY',swirl,.23,-846,58),-625,151)
    value=ramp(t,[(.299,(.547,.047,.001)),(.412,(1.,.132,.002)),(.534,(1.,.304,.013)),(.618,(1.,.58,.155)),(.706,(1.,.8,.43))],mix,-382,154,'Beam under steam')
    p=node(t,'BsdfPrincipled',242,225,'Steam light')
    for name,v in [('Base Color',(.171,.071,.013,1)),('Roughness',.177),('Coat Weight',.815),('Coat Roughness',.069),('Emission Color',value),('Emission Strength',1.54)]:port(t,v,p.inputs[name])
    port(t,p.outputs[0],o.inputs[0]);ret['window']=m
    m,t,o=mk('23   |   Blue-black shell',(.041,.04,.038),.733,.242)
    p=node(t,'BsdfPrincipled',264,245,'Heat tempered iron')
    x=node(t,'TexCoord',-827,239,'Boiler stock').outputs['Object']
    shell=noise(t,x,13.,5,-596,172,'Fire tint')
    tone=ramp(t,[(.266,(.021,.014,.006)),(.45,(.066,.051,.04)),(.61,(.064,.063,.066)),(.765,(.129,.102,.083))],shell,-304,245,'Dark iridescence')
    for name,v in [('Base Color',tone),('Metallic',.791),('Roughness',.334),('Coat Weight',.286),('Coat Roughness',.123)]:port(t,v,p.inputs[name])
    port(t,p.outputs[0],o.inputs[0]);ret['blackfire']=m

def intake(s,H,lamp):
    # The fire is behind and below the swallowway. Warmth is only visible at
    # the inner turn of the flue. No bright disc faces out of the mouth.
    s.at('03   Return flue & shuttered pilot','Neck')
    s.turn('Bell throat',H,X,[(-.237,.755),(-.068,.778),(.137,.704),(.232,.586),(.247,.55),(.231,.482),(.192,.461),(.167,.413),(.079,.392),(-.215,.302)],'blackfire',80,True,.01)
    s.tor('Throat innermost seam',H+X*.139,X,.412,.021,'grate',64,10)
    s.tor('Flue • compression bead',H+X*.222,X,.572,.031,'polish',64,10)
    s.disc('Shadow behind baffle',H-X*.214,X,.412,.048,'seam',56,.009)
    # Offset low crescent of fire, seen at the bottom of a sloping shelf.
    # The lip and vane obscure the fuel bed, leaving an irregular line of light.
    sections=[]
    for i in range(51):
        a=i/25-1
        p=H+X*.11+Y*(a*.398)+Z*(-.245+a*a*.151)
        d=.025+.055*(1.-a*a)
        sections.append([p+X*x+Z*z for x,z in [(-.199,-.051),(.006,-.064),(.008,d),(-.047,d+.018),(-.238,.009)]])
    s.loft('Banked pilot • hidden bed',sections,'embers',0,True)
    crest=[]
    for i in range(45):
        a=i/22-1
        q=H+X*.213+Y*a*.408+Z*(-.332+.201*a*a)
        crest.append([q+X*x+Z*z for x,z in [(-.294,-.034),(.025,-.073),(.046,-.034),(.023,.061),(-.009,.08),(-.031,.063),(-.06,.023)]])
    s.loft('Cast furnace sill',crest,'blackfire',.007,True)
    s.tube('Sill • banked fire edge',[q[4]for q in crest],.01,'grate',10)
    # The small flames remain in the intake. A little blue-black shading
    # between individual wicks keeps the end of the mouth dark at rest.
    for i,(y,lx,h,width,lean) in enumerate([
        (-.337,.148,.101,.057,.016),(-.259,.141,.162,.063,.024),(-.206,.127,.053,.037,-.012),
        (-.14,.106,.138,.065,-.052),(-.091,.091,.22,.057,.031),(-.024,.146,.116,.043,.027),
        (.073,.12,.191,.06,-.049),(.167,.161,.105,.076,.039),(.218,.118,.263,.061,-.042),
        (.292,.133,.152,.069,-.013),(.349,.12,.097,.054,-.017)]):
        p=H+X*lx+Y*y+Z*(-.238+1.011*y*y)
        # A curved teardrop silhouette, too short to resemble another tooth.
        path=[];hot=[]
        for k in range(17):
            t=k/16
            center=p+Z*(h*t)+X*(.031*sin(t*4.3)-.023*t)+Y*(lean*t+.019*sin(t*5+i)*t)
            r=width*(1.-t**1.813)**1.43*(1.+.187*sin(8*t+i))
            path.append(ring(center,Z,.0017+r,16,X,aspect=1.13))
            if k<11:hot.append(ring(center+X*.021,Z,.0018+.69*r*(1-.095*k),12))
        s.loft('Pilot flame %02d'%i,path,'embers',0,True)
        s.loft('Pilot heart %02d'%i,hot,'vermilion',0,True)
    lamp(s,'low pilot',H+X*.256-Z*.122,3.75,.218)

def chest(s,c,n,key):
    s.at('04a   Steam chest • '+key,'Hull')
    # The circular crank bearing runs into an asymmetric teardrop-shaped
    # casting. The steam window widens towards the delivery pipe.
    s.disc('Crankcase base',c-n*.065,n,.579,.222,'iron',60,.033)
    s.turn('Recessed pressure plate',c,n,[(-.158,.526),(-.086,.587),(-.012,.592),(.075,.562),(.109,.519),(.145,.487),(.137,.423),(.127,.392),(.101,.332),(.097,.163)],'copper',68,False,.009)
    s.disc('Dark steam dome',c+n*.112,n,.422,.052,'blackfire',64,.015)
    for r in [.177,.249,.323,.393]:
        s.tor('Pressure chamber • rolled channels',c+n*.135,n,r,.009,'polish',60,9)
    s.turn('Split main race',c,n,[(.103,.461),(.134,.479),(.181,.482),(.195,.463),(.195,.435),(.171,.421),(.093,.414)],'polish',72,True,.006)
    s.tor('Wheel guard inlay',c+n*.189,n,.452,.012,'gold',64,10)
    # Streamlined sleeve, not a circular grate. The aperture returns behind
    # the outside casting at each end. It has no dial or index markings.
    def pos(f,w,extra=0):
        angle=rad(-49+121*f)
        shoulder=max(0.,sin(pi*f))**.667
        clearance=max(0.,1.-f/.462)**1.283
        rise=.109*clearance
        r=.472+.137*shoulder+(.077+.103*shoulder)*w-.061*(w+1)*clearance
        # Lead the lower foot around the moving flywheel and its trim.
        r+=.068*clearance**1.372
        # A cast scroll arch curves down onto a flush recess at the bottom.
        height=.154+.123*shoulder+.073*f-.048*w*w+extra
        return c-X*cos(angle)*r+Z*(sin(angle)*r+rise)+n*height
    ts=[j/54 for j in range(55)]
    w=[j/10 for j in range(-10,11)]
    s.loft('Steam jacket • volute',[[pos(t,y)for y in w]+[pos(t,y,-.22)for y in w[::-1]]for t in ts],'copper',.011,True)
    for sign in [-1,1]:
        s.tube('Volute • raised bound',[pos(t,.946*sign,.008) for t in ts],.024,'gold',12)
        s.tube('Volute seal',[pos(t,.792*sign,.011) for t in ts[2:-2]],.011,'belly',9)
    def window(begin,end,wide,rise,name,finish):
        rings=[]
        for j in range(49):
            z=j/48;f=begin+(end-begin)*z
            k=.103+.897*min(1.,max(.012,min(z,1-z)*10.))**.445
            k*=.66+.54*z
            elements=[]
            for w0,z0 in [(1,.01),(.816,.72),(.55,.94),(0,1.),(-.55,.94),(-.816,.72),(-1,.01),(-.84,-1.),(.84,-1.)]:
                elements.append(pos(f,wide*k*w0,rise+.014*z0))
            rings.append(elements)
        s.loft(name,rings,finish,.002,True)
        return rings
    rim=window(.043,.96,.766,.026,'Porthole • black frame','blackfire')
    for d in (2,4):
        s.tube('Porthole coaming',[line[d]for line in rim],.012,'polish',10)
    window(.091,.902,.553,.048,'Steam under amber glass','window')
    window(.082,.917,.589,.054,'Steam chamber • sight glass','mica')
    # One copper bridge holds the curved glass. The far side carries the
    # return valve manifold on the same chamber.
    for t in [.059,.414 if key=='L' else .602,.932]:
        path=[]
        for i in range(-10,11):
            w=i/11.
            path.append(pos(t,w,.013+.074*(1.-w*w)))
        s.tube('Steam strap',path,.022,'gold' if t<.1 or t>.92 else 'belly',12,up=n,aspect=1.2)
        for p in (path[0],path[-1]):s.bolt(p+n*.011,n,.032,'gold','Clamp screw',False)
    # The slim return embraces the forward side of the flywheel.
    ee=[-69+2.5*i for i in range(62)]
    def at(d,r,x):return c+X*cos(rad(d))*r+Z*sin(rad(d))*r+n*x
    rings=[]
    for j,d in enumerate(ee):
        swell=.026*sin(pi*j/61)
        p=[at(d,r+v*swell,h+v*.05) for r,h,v in [(.416,.087,0),(.495,.041,1),(.555,.062,1),(.57,.123,1),(.551,.198,1),(.498,.224,.7),(.468,.228,.51),(.429,.173,0)]]
        rings.append(p)
    s.loft('Steam chest • front arch',rings,'copper',.009,True)
    for j in [3,6]:
        s.tube('Front arch • bound',[p[j] for p in rings],.016,'gold',10)
    for j in (4,16,39,57):
        p=rings[j][5]
        s.disc('Arch seat',p,n,.056,.021,'iron',18,.005)
        s.bolt(p+n*.013,n,.036,'gold','Arch boss',False)
    # Visible brass return into the side of the boiler.
    a=pos(.864,.844,.027);b=c-X*.554+Z*.517-n*.193
    tube=cubic([a,a-X*.152+Z*.163+n*.068,b-X*.111+Z*.156+n*.081,b],28)
    s.tube('Live vapour • return loop',tube,.053,'shine',18)
    for j in (1,14,24):
        q=tube[j];normal=tube[j+1]-tube[j-1]
        s.disc('Loop flange',q,normal,.074,.039,'polish',18,.007)
        s.tor('Loop lock',q,normal,.07,.011,'gold',24,9)

def pilot(scene,rig,up):
    # Mesh-level pivot is at the base of each flame, all in the same neck space.
    import re
    flames=[]
    for p in scene.objects:
        match=re.match(r'Pilot (flame|heart) (\d\d)',p.name)
        if not match:continue
        a=int(match.group(2))
        base=V((0.,0.,0.))
        base=sum([v.co.copy() for v in p.data.vertices[:16 if 'flame' in p.name else 12]],V())/(16 if 'flame' in p.name else 12)
        p.data.transform(M.Translation(-base))
        p.location=base
        flames.append((p,a))
    assert len(flames)==22
    return flames
def pulse(p,frames,f,time,fx,run):
    for o,j in frames:
        a=TAU*time
        z=(.864+.331*sin(3*a+j*1.77)+.139*sin(7*a+j*.737)+.074*cos(2*a-j*.93))*fx
        o.scale=(1.,.924+.148*sin(a+2.4*j),max(.00021,z))
        o.rotation_euler.x=.129*sin(4*a+j*.413)
        o.keyframe_insert(data_path='scale',frame=f,group='Draw')
        o.keyframe_insert(data_path='rotation_euler',index=0,frame=f,group='Draft')
    t=bpy.data.materials['22   |   Amber steam window'].node_tree
    nd=t.nodes['Convected steam'].inputs[1]
    clock=TAU*time
    nd.default_value=(.052*sin(clock),.062*cos(clock),.108*cos(clock+.54))
    nd.keyframe_insert(data_path='default_value',frame=f,group='Steam motion')
    glow=t.nodes['Steam light'].inputs['Emission Strength']
    glow.default_value=fx*(1.486+.491*cos(2*clock+.3)+.172*run)
    glow.keyframe_insert(data_path='default_value',frame=f,group='Pressure')
