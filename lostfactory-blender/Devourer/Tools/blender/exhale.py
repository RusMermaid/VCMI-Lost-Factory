"""Interleaved pressure-release valves and persistent low-pressure wisps.
All parcels are deformable Blender volumes. Native art can isolate the large
pressure release so the small adventure-map frame has its own unobstructed cap.
"""
from shop import *
from math import exp,floor
TAIL='91   High-pressure discharge'
PERIOD=14
def high_material(node,port,op,noise,mk):
    m,t,o=mk('24   |   Flash steam • high pressure',(.78,.799,.835),0,.53)
    local=node(t,'TexCoord',-1433,200,'Parcel').outputs['Generated']
    d=node(t,'VectorMath',-1163,243,'Falloff');d.operation='DISTANCE'
    port(t,local,d.inputs[0]);d.inputs[1].default_value=(.5,.5,.5)
    vol=noise(t,local,3.356,4.1,-1172,-179,'Unsteady eddy')
    layer=op(t,'ADD',op(t,'MULTIPLY',vol,.925,-897,-92),-.042,-719,45)
    frac=op(t,'MAXIMUM',0.,op(t,'SUBTRACT',layer,d.outputs['Value'],-515,174),-282,63)
    alpha=node(t,'ObjectInfo',-504,-192,'Particle age')
    factor=op(t,'MULTIPLY',frac,alpha.outputs['Alpha'],-103,0)
    density=op(t,'MULTIPLY',factor,13.29,92,178)
    p=node(t,'VolumePrincipled',416,217,'Condensed vapour')
    p.inputs['Color'].default_value=(.803,.84,.89,1)
    p.inputs['Anisotropy'].default_value=.047
    port(t,density,p.inputs['Density'])
    # Neutral multiscattered light within the upper jet. No coloured flame.
    p.inputs['Emission Color'].default_value=(.857,.874,.894,1)
    port(t,op(t,'MULTIPLY',density,.124,235,-218),p.inputs['Emission Strength'])
    port(t,p.outputs[0],o.inputs['Volume'])
    return m

def sockets(s,up,key,p):
    carrier=s.bone('Relief.'+key,p,p+Y*.205,'Hull','Steam')
    s.at(TAIL,carrier)
    for j in range(PERIOD):
        s.ball('Delivery '+key+' • %02d'%j,p,(.485,.451,.817),'vapour',20,13)
def size(age,high,phase):
    k=.636+.77*age+.64*age**2
    q=1.+.102*sin(7*phase+3*age)
    return (k*q,k*(2.-q),1.273+.23*age+.139*cos(11*phase))
def ease(t):
    t=max(0.,min(1.,t));return t*t*(3.-2.*t)

def animate(scene,rig,up,*,rebake=False):
    # Projected at the battle camera, an exhaust turn lasts 21 poses. The
    # second pulse is slightly stronger and lights the top of the first.
    for obj in scene.objects:
        if obj.type!='MESH' or not obj.parent_bone.startswith('Relief.'):continue
        pos=rig.data.bones[obj.parent_bone].head_local
        if not rebake:
            obj.data.transform(M.Translation(-pos))
        obj.location=pos
        key=obj.parent_bone[-1]
        sign=-1 if key=='L' else 1
        j=int(obj.name.split('• ')[1])
        for i in (-1,*range(21),21):
            f=25+i
            start=-.58 if sign>0 else 1.163
            duration=12.04 if sign>0 else 14.097
            spacing=.50
            cycle=spacing*PERIOD
            release=start+j*spacing
            age=(i-release)%cycle
            when=i-age
            norm=age/cycle
            a=when-start
            on=-.019<a<duration
            # A wet column with a clear narrow, stiff lower stem and a head
            # blown slowly aft by a cross-draught. The second vent overlaps it.
            late=ease((a-6.33)*.21)*(.95 if sign<0 else .28)
            # Regulate the sustained column. The last, diffuse tuft still clears
            # the released Factory steam by a few pixels at the native scale.
            speed=(1.376+.629*late)*(.987 if not up else 1.)
            speed*=1+.046*sin(a*.76+.682*sign)
            h=.064+speed*(age-.0548*age*age)
            rise=norm**1.49
            drift=.092*age+.542*rise*sin(5.97*norm+sign*.922+a*.413)
            x=.024-.126*min(1.,age)-drift+.214*rise*sin(1.77*when+sign)+.073*sin(2.97*age+sign)
            y=sign*(.193*rise+.217*norm*sin(12*norm+sign+when))
            volume=size(norm,up,a)
            alpha=1.058*(1-ease((norm-.228)/.772)**1.7)*(.788+.212*cos(.719*a+sign))
            alpha*=ease((duration+.422-a)/2.017)*ease((19.998-i)/1.987)
            if not on or i<0 or i>=20 or alpha<.002:
                alpha=0.;h=0.;x=y=0.;volume=(.001,)*3
            obj.location=pos+V((x,y,h))
            obj.scale=volume;obj.rotation_euler=(.07*sign+.109*norm,.017-.236*norm,.33*a+age*.42)
            obj.color=(1,1,1,min(alpha,1.))
            obj.hide_render=alpha==0.
            obj.hide_viewport=alpha==0.
            obj.display_type='BOUNDS';obj.hide_select=True
            for k in ['location','rotation_euler','scale','hide_render','hide_viewport']:
                obj.keyframe_insert(data_path=k,frame=f,group='Delivery')
            obj.keyframe_insert(data_path='color',index=3,frame=f,group='Expansion')
    scene.frame_set(1)

def inspect_camera(cameras,original):
    data=original.data.copy();data.name='Relief';data.ortho_scale*=2.
    target=bpy.data.objects.new('Relief',data);cameras.objects.link(target)
    target.rotation_euler=original.rotation_euler
    target.location=original.location+(original.rotation_euler.to_quaternion()@Y)*original.data.ortho_scale*.5
    target['pose']='Long-pressure column • frames 25–45'
    return target
