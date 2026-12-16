"""Devourer only. A pulse under the sealed sight glass and two short adhesive threads.
Each bridge is a shape-keyed closed mesh, secured to the actual two tooth positions
in the neutral neck frame. Retime or reshape them in the data properties.
"""
from shop import *
from mill import TANK_Z
from math import exp
import re
def sat(t):return min(1.,max(0.,t))
def bell(t):
    a=sat(t);return a*a*(3-2*a)
def gate(t,a,b,c,d):
    return bell((t-a)/(b-a))*(1-bell((t-c)/(d-c)))
def locate(scene):
    objects={}
    for o in scene.objects:
        m=re.match(r'(Gilded tip|Forged tooth) (\d\d)',o.name)
        if m:objects[o.parent_bone,int(m.group(2))]=o
    assert len(objects)==20
    return objects
def makefilm(s,scene,rig):
    objects=locate(scene)
    # The outermost metal points are real vertices from the chosen bite.
    # Use centres a little below the crest so the wet menisci seat securely.
    rows={}
    for pair,o in objects.items():
        verts=[v.co.copy() for v in o.data.vertices]
        n=32 if s.grade else 16
        rows[pair]=[sum(verts[i:i+n],V())/n for i in range(0,len(verts),n)]
    root=rig.data.bones['Neck'].head_local
    records={}
    def anchors(k,i,fraction):
        r=rows[k,i]
        j=max(1,min(len(r)-1,round((len(r)-1)*fraction)))
        return r[j]
    for f0,n,trigger in [(114,15,1),(129,15,0),(165,20,2),(241,20,2),(261,20,2)]:
        if not trigger:continue
        for i in range(n):
            t=i/(n-1)
            phase=gate(t,.371,.476,.749,.858) if trigger==2 else gate(t,.412,.492,.674,.779)*.76
            if phase<.002:continue
            scene.frame_set(f0+i)
            a=rig.pose.bones['Maxilla'].rotation_euler.y
            b=rig.pose.bones['Mandible'].rotation_euler.y
            records[f0+i]=(t,trigger,phase,Q(Y,a),Q(Y,b))
    def build(spec):
        name,front,rear,proportion=spec
        # A wing of the meniscus adheres to the nearest lower tooth and is
        # drawn into a thread before contracting back into the lower cup.
        def rings(f):
            t,trigger,phase,upper,lower=records[f]
            t0=phase
            if front==5:t0*=gate(t,.391,.506,.668,.796)
            a=root+upper@(anchors('Maxilla',front,.57 if front==4 else .69)-root)
            b=root+lower@(anchors('Mandible',rear,.477 if front==4 else .586)-root)
            slack=sat(1.48*(b-a).length)
            opening=.517+.483*slack
            pull=1.-sat(1.79*t0)
            detach=.791*pull**1.2 if t>.596 else .958*pull**.731
            start=lerp(a,b,detach)
            start.x-=.073*detach
            start.z+=.044*sin(pi*pull)
            thickness=proportion*(.115 if trigger==2 else .093)
            thickness*=max(.001,t0)**.41
            arm=start.lerp(b,.252)
            elbow=start.lerp(b,.673)
            arm-=Y*(.129 if front==4 else .058)*opening
            arm.x+=.022 if front==4 else .067
            arm.z-=.057*slack
            elbow-=Y*(.286 if front==4 else .081)*opening
            elbow.x+=.135*opening
            elbow.z-=.053*slack
            path=cubic([start,arm,elbow,b],36)
            sections=[];up=Z
            for j,p in enumerate(path):
                u=j/36
                tangent=path[min(36,j+1)]-path[max(0,j-1)]
                xx,yy,zz=basis(tangent,up);up=xx
                # The long bridge gets thinner as the mandible opens. The
                # bead near its lower end lags the movement of both jaws.
                lean=1.-.475*slack+(.055*sin(10*t+4*u))
                lean*=.548+.73*(2*u-1)**2
                tip=exp(-((u-.084)*13.8)**2)
                bulb=exp(-((u-.833+.082*sin(8*t))*8.6)**2)
                mass=.288*tip+.539*bulb+lean
                mass*=.84+.16*sin(21*u+4*t)
                radius=thickness*mass*(.425+.575*gate(u,-.03,.064,.937,1.03))
                sections.append([p+xx*(radius*cos(q)*(1+.12*cos(q*3.+u*8)))+
                                  yy*(radius*sin(q)*(1.167+.273*cos(q*2.+u*4))) for q in [TAU*h/20 for h in range(20)]])
            return [point for section in sections for point in section]
        frames=[f for f in records if front==4 or (records[f][1]==2 and .391<records[f][0]<.796)]
        v=rings(frames[0]);ff=[]
        for j in range(36):
            for h in range(20):
                a=j*20+h;b=j*20+(h+1)%20
                ff.append((a,b,b+20,a+20))
        ff.append(tuple(range(19,-1,-1)))
        ff.append(tuple(range(720,740)))
        mesh=bpy.data.meshes.new(name)
        mesh.from_pydata(v,[],ff);mesh.update()
        for face in mesh.polygons:face.use_smooth=True
        mesh.materials.append(s.m['slime'])
        obj=bpy.data.objects.new(name,mesh)
        s.collection('09   Viscous bite • Devourer').objects.link(obj)
        obj['finish']='slime';obj['assembly']='Neck'
        obj['pressure circuit']='Tooth %02d to lower tooth %02d'%(front,rear)
        obj.parent=rig;obj.parent_type='BONE';obj.parent_bone='Neck'
        neck=rig.data.bones['Neck']
        obj.matrix_parent_inverse=(neck.matrix_local@M.Translation((0,neck.length,0))).inverted()
        obj.shape_key_add(name='Basis')
        # Reuse a key if two animation groups close to the same angle.
        every={}
        for f in frames:
            a=rings(f)
            ind=tuple(round(c,5) for p in a[1::20]for c in p)
            if ind not in every:
                sk=obj.shape_key_add(name='Pulled %03d'%f,from_mix=False)
                sk.data.foreach_set('co',[c for p in a for c in p])
                every[ind]=sk
            sk=every[ind]
            for k,t in [(f-1,0.),(f,1.),(f+1,0.)]:
                sk.value=t;sk.keyframe_insert(data_path='value',frame=k,group='Stretch')
        for curve in obj.data.shape_keys.animation_data.action.fcurves:
            for p in curve.keyframe_points:p.interpolation='LINEAR'
        for f in sorted({1,280}.union({t for f in frames for t in (f-1,f,f+1)})):
            invisible=f not in frames
            obj.hide_render=invisible
            obj.hide_viewport=invisible
            for q in ('hide_render','hide_viewport'):obj.keyframe_insert(data_path=q,frame=f,group='Bead')
        print('Adhesion',name,len(every),'shapes,',len(frames),'wet frames',flush=True)
    build(('Mucilage • pulled bead',4,3,1.))
    build(('Mucilage • inner thread',5,4,.683))
    scene.frame_set(1)
def reservoir(scene):
    # Pressure waves remain inside the sight glass and propagate under the
    # separately animated bubbles. Shape keys make the pulse directly editable.
    o=next(o for o in scene.objects if o.name.startswith('Slime • elastic'))
    o.shape_key_add(name='Basis')
    for j,phase in enumerate([0,2*pi/3,4*pi/3]):
        sk=o.shape_key_add(name='Pressure crest '+str(j+1),from_mix=False)
        for p in sk.data:
            x,y,z=p.co
            x+=1.032;z-=TANK_Z
            radius=(x*x+z*z)**.5
            v=gate(radius,-.39,0.,.388,.505)*bell((-y-.992)/.33)
            k=.017*sin(15*x+phase-10*z)*cos(7*z+.5*phase)+.013*cos(15*z+phase)
            p.co.y-=v*k
            p.co.z+=.009*v*sin(8*x+5*z-phase)
        for f0,count in [(1,24),(25,21),(46,9),(55,20),(75,10),(85,7),(92,7),(99,15),(114,15),(129,15),(144,10),(154,11),(165,20),(185,16),(201,17),(218,23),(241,20),(261,20)]:
            for i in range(count):
                t=i/(count if f0 in (1,55,185) else count-1)
                sk.value=.492+.485*cos(TAU*t*(2 if f0 in (55,165,201,241,261) else 1)-phase)
                if f0==218:sk.value*=1-bell(t)
                sk.keyframe_insert(data_path='value',frame=f0+i,group='Pump wave')
    scene.frame_set(1)
