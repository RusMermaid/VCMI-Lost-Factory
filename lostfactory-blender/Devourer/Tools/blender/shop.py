"""Rigid parts for the RusMermaid workshop. Blender 4.3. No external meshes."""
import bpy, bmesh, math
from math import sin,cos,sqrt,pi,atan2,radians as rad
from mathutils import Vector as V, Matrix as M, Quaternion as Q, Euler as E
from collections import defaultdict
X=V((1,0,0)); Y=V((0,1,0)); Z=V((0,0,1)); O=V()
TAU=2*pi
def lerp(a,b,t):return V(a).lerp(V(b),t)
def rot(v,w,degrees):return Q(V(w),rad(degrees))@V(v)
def basis(n,across=None):
    w=V(n).normalized()
    if across is None:across=Y if abs(Y.dot(w))<.90 else Z
    u=(V(across)-w*w.dot(V(across))).normalized()
    return u,w.cross(u).normalized(),w
def linepoints(a,b,n):return [lerp(a,b,i/n) for i in range(n+1)]
def ring(c,normal,r,n=40,up=None,angle=0,aspect=1):
    u,v,w=basis(normal,up)
    return [V(c)+u*(r*cos(angle+TAU*i/n))+v*(r*aspect*sin(angle+TAU*i/n)) for i in range(n)]
def cubic(p,n=16):
    a,b,c,d=map(V,p)
    return [a*(1-t)**3+b*(3*t*(1-t)**2)+c*(3*(1-t)*t*t)+d*t**3 for t in (i/n for i in range(n+1))]
def joined(*paths):return list(paths[0])+sum((list(l)[1:] for l in paths[1:]),[])
def quad(a,b,c,n=18):
    a,b,c=map(V,(a,b,c))
    return [a*(1-t)**2+b*(2*t*(1-t))+c*t*t for t in (i/n for i in range(n+1))]
def arclen(path):
    t=[0]
    for a,b in zip(path,path[1:]):t.append(t[-1]+(V(a)-V(b)).length)
    return t
def sample(path,t):
    ds=arclen(path)
    if t>=1:return V(path[-1])
    if t<=0:return V(path[0])
    j=next(j for j,u in enumerate(ds) if u>=t*ds[-1])
    return lerp(path[j-1],path[j],(t*ds[-1]-ds[j-1])/(ds[j]-ds[j-1]))

class Shop:
    def __init__(self,scene,materials,grade=1):
        self.scene=scene;self.m=materials;self.grade=grade
        self.parts=defaultdict(list);self.collections={};self.group='Chassis';self.parent='Hull'
        self.joints={};self.middle=[];self.follow=[];self.ik=[];self.bound=[];self.empty={};self.families={}
    def collection(self,key):
        if key not in self.collections:
            c=bpy.data.collections.new(key);self.scene.collection.children.link(c)
            self.collections[key]=c
        return self.collections[key]
    def at(self,group=None,parent=None):
        if group is not None:self.group=group
        if parent is not None:self.parent=parent
        return self
    def bone(self,name,head,tail=None,parent='Hull',cat='Mechanism'):
        if tail is None:tail=V(head)+Y*.34
        assert name not in self.joints
        self.joints[name]=(V(head),V(tail),parent,cat)
        return name
    def link(self,o,parent=None,group=None):
        self.collection(group or self.group).objects.link(o)
        if parent or self.parent:self.bound.append((o,parent or self.parent))
        return o
    def point(self,name,point,parent=None,cat='Pins'):
        return self.bone(name,point,V(point)+Y*.1,parent or self.parent,cat)
    def piston(self,name,start,end,b1,b2,r,body='steel',rod='chrome',tip='gold',split=.57):
        a,b=map(V,(start,end));axis=(b-a).normalized()
        l=self.bone(name+'.Barrel',a,b,b1,'Links')
        q=self.bone(name+'.Ram',b,a,b2,'Links')
        self.follow.extend([(l,self.point(name+'.End B',b,b2)),(q,self.point(name+'.End A',a,b1))])
        before=self.parent
        self.parent=l
        self.cyl(name+' • Cylinder',a,lerp(a,b,split),r,body,bev=r*.13)
        for t in [.10,split-.035]:
            p=lerp(a,b,t);self.cyl(name+' • Gland',p-axis*r*.28,p+axis*r*.28,r*1.13,tip,bev=r*.09)
        self.ball(name+' • Eye',a,(r*1.23,)*3,body)
        # The rear articulation has too much travel for a single barrel. The
        # floating stage follows the true midpoint between the two anchor pins.
        long=name.startswith('Flexor')
        if long:
            stage=self.bone(name+'.Sleeve',lerp(a,b,.5),b,b1,'Links')
            self.middle.append((stage,name+'.End A',name+'.End B'))
            self.follow.append((stage,name+'.End B'))
            self.parent=stage
            self.cyl(name+' • Floating sleeve',lerp(a,b,.211),lerp(a,b,.789),r*.778,rod,bev=r*.057)
            self.cyl(name+' • Sleeve packing',lerp(a,b,.753),lerp(a,b,.779),r*.917,tip,bev=r*.05)
        self.parent=q
        self.cyl(name+' • Chromed rod',lerp(a,b,.414 if long else .32),b,r*(.534 if long else .64),rod,bev=r*.04)
        self.ball(name+' • Pin',b,(r*1.18,)*3,body)
        self.parent=before
    def mesh(self,name,verts,faces,material,bev=0,smooth=False):
        # Keep components of like fasteners together as disconnected editable islands.
        self.parts[(self.group,self.parent,name,material,round(bev,5),smooth)].append((verts,faces))
    def loft(self,name,rings,material,bev=0,smooth=True,cap=True,wrap=False,closed=True):
        n=len(rings[0]);m=len(rings)
        points=[v for ring in rings for v in ring]
        fs=[]
        for j in range(m if wrap else m-1):
            a=j*n;b=((j+1)%m)*n
            for i in range(n if closed else n-1):
                h=(i+1)%n;fs.append((a+i,a+h,b+h,b+i))
        if cap and not wrap:
            fs.append(tuple(reversed(range(n))));fs.append(tuple(range((m-1)*n,m*n)))
        self.mesh(name,points,fs,material,bev,smooth)
    def cyl(self,name,a,b,r,m,n=32,bev=.012,r2=None,angle=0):
        if r2 is None:r2=r
        a,b=map(V,(a,b));d=b-a
        assert d.length>1e-5,(name,a,b)
        if n>18 and self.grade==0:n=max(12,n//2)
        self.loft(name,[ring(c,d,z,n,angle=angle) for c,z in [(a,r),(b,r2)]],m,bev,n>12)
    def disc(self,name,c,norm,r,h,m,n=40,bev=.012,angle=0):
        d=V(norm).normalized()*h/2
        self.cyl(name,V(c)-d,V(c)+d,r,m,n,bev,angle=angle)
    def turn(self,name,c,norm,profile,m,n=48,closed=False,bev=0,angle=0,aspect=1,smooth=True):
        w=V(norm).normalized()
        if self.grade==0 and n>24:n=n//2
        self.loft(name,[ring(V(c)+w*d,w,r,n,angle=angle,aspect=aspect) for d,r in profile],m,bev,smooth,not closed,closed)
    def band(self,name,c,norm,r,h,t,m,n=52,bev=.007):
        self.turn(name,c,norm,[(-h/2,r-t),(-h/2,r),(h/2,r),(h/2,r-t)],m,n,True,bev)
    def ball(self,name,c,r,m,n=28,k=16,norm=Z):
        if isinstance(r,(float,int)):r=(r,r,r)
        if self.grade==0:n=max(10,n//2);k=max(8,k//2)
        u,v,w=basis(norm,X if abs(V(norm).normalized().dot(X))<.95 else Y)
        self.loft(name,[[V(c)+r[0]*u*(sin(a)*cos(b))+r[1]*v*(sin(a)*sin(b))+r[2]*w*cos(a) for b in (i*TAU/n for i in range(n))] for a in (.025+(pi-.05)*j/k for j in range(k+1))],m,0,True)
    def tube(self,name,path,r,m,n=12,loop=False,up=None,aspect=1,smooth=True,bev=0):
        path=list(map(V,path))
        if self.grade==0 and n>10:n=max(8,n//2)
        rr=r if isinstance(r,(list,tuple)) else [r]*len(path)
        assert len(rr)==len(path)
        rings=[]
        for i,(p,z) in enumerate(zip(path,rr)):
            direction=path[(i+1)%len(path) if loop else min(i+1,len(path)-1)]-path[i-1 if loop else max(0,i-1)]
            u,v,w=basis(direction,up);up=u
            rings.append([p+u*z*cos(j*TAU/n)+v*z*aspect*sin(j*TAU/n) for j in range(n)])
        self.loft(name,rings,m,bev,smooth,not loop,loop)
    def tor(self,name,c,normal,r,t,m,n=48,k=10,aspect=1,up=None):
        if self.grade==0 and n>28:n=n//2
        self.tube(name,ring(c,normal,r,n,up,aspect=aspect),t,m,k,True,normal)
    def prism(self,name,poly,extrude,m,bev=.018,smooth=False):
        self.loft(name,[list(map(V,poly)),[V(p)+V(extrude) for p in poly]],m,bev,smooth)
    def block(self,name,p,size,m,bev=.023,q=None):
        a,b,c=V(size)/2;q=q or Q()
        self.prism(name,[V(p)+q@V((i,j,-c)) for i,j in [(-a,-b),(a,-b),(a,b),(-a,b)]],q@V((0,0,2*c)),m,bev)
    def beam(self,name,a,b,w,h,m,bev=.013,up=Y,w2=None,h2=None):
        u,v,z=basis(V(b)-V(a),up)
        def corners(c,s,t):return [V(c)+u*(i*s/2)+v*(j*t/2) for i,j in [(-1,-1),(1,-1),(1,1),(-1,1)]]
        self.loft(name,[corners(a,w,h),corners(b,w2 or w,h2 or h)],m,bev,False)
    def bolt(self,c,norm,r=.043,m='gold',name='Hex nuts',washer=True):
        n=V(norm).normalized()
        if washer:self.disc(name+' • washers',V(c)+n*r*.09,n,r*1.28,r*.30,'seam',16,r*.06)
        self.disc(name,V(c)+n*r*.38,n,r,r*.68,m,6,r*.11,pi/6)
    def crown(self,c,norm,r,count,size=.045,m='gold',name='Hex nuts',phase=0):
        for p in ring(c,norm,r,count,angle=phase):self.bolt(p,norm,size,m,name)
    def port(self,name,c,norm,r,m='steel',inner='seam',rim='gold',depth=.14,bolts=0):
        c=V(c);n=V(norm).normalized()
        self.disc(name+' • socket',c,n,r,depth,m,48,.018)
        self.disc(name+' • insert',c+n*depth*.52,n,r*.79,depth*.14,inner,40,.008)
        self.tor(name+' • turned edge',c+n*depth*.55,n,r*.81,r*.06,rim)
        if bolts:self.crown(c+n*depth*.60,n,r*.91,bolts,r*.067,rim,name+' • pin')
    def finish(self,name):
        for (group,bone,label,mat,bevel,smooth),parts in self.parts.items():
            v=[];f=[]
            for vs,fs in parts:
                ix=len(v);v.extend(vs);f.extend([tuple(a+ix for a in face) for face in fs])
            mesh=bpy.data.meshes.new(label);mesh.from_pydata(v,[],f);mesh.update()
            if isinstance(mat,tuple):
                root,tip,count=mat
                assert len(parts)==1
                mesh.materials.append(self.m[root]);mesh.materials.append(self.m[tip])
                for face in mesh.polygons:
                    face.material_index=int(face.index>=count and face.index!=len(mesh.polygons)-2)
            else:mesh.materials.append(self.m[mat])
            bm=bmesh.new();bm.from_mesh(mesh)
            bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
            for face in bm.faces:face.smooth=smooth
            if smooth:
                for edge in bm.edges:
                    edge.smooth=bool(edge.is_manifold and edge.calc_face_angle(0)<rad(46))
            bm.to_mesh(mesh);bm.free();mesh.update()
            if label.endswith(' • raised quarter'):
                import stamped_faces
                stamped_faces.panels(mesh,label)
            o=bpy.data.objects.new(label,mesh)
            o['finish']=mat if isinstance(mat,str) else mat[0]+' / '+mat[1];o['assembly']=bone
            if bevel>0:
                mod=o.modifiers.new('Rolled edges','BEVEL');mod.width=bevel;mod.segments=3 if self.grade>0 else 2
                mod.limit_method='ANGLE';mod.angle_limit=rad(33);mod.harden_normals=True
                wm=o.modifiers.new('Planished faces','WEIGHTED_NORMAL');wm.keep_sharp=True
            self.link(o,bone,group)
        self.parts.clear()
        return self.rig(name)
    def rig(self,name):
        arm=bpy.data.armatures.new(name+' • motion system')
        obj=bpy.data.objects.new('RIG | '+name,arm)
        self.collection('00   Motion controls').objects.link(obj)
        bpy.context.view_layer.objects.active=obj;obj.select_set(True)
        obj.show_in_front=True;arm.display_type='STICK'
        bpy.ops.object.mode_set(mode='EDIT')
        for key,(h,t,p,c) in self.joints.items():
            b=arm.edit_bones.new(key);b.head=h;b.tail=t
        for k,(h,t,p,c) in self.joints.items():
            if p:arm.edit_bones[k].parent=arm.edit_bones[p]
        bpy.ops.object.mode_set(mode='OBJECT')
        for key,(h,t,p,c) in self.joints.items():
            bc=arm.collections.get(c) or arm.collections.new(c)
            b=arm.bones[key];bc.assign(b)
            b.color.palette={'Motion':'THEME04','Feet':'THEME03','Links':'THEME02','Steam':'THEME13','Jaw':'THEME09','Lamp':'THEME06'}.get(c,'THEME08')
            b.use_deform=False
            obj.pose.bones[key].rotation_mode='XYZ'
            if c in ('Pins','Links','Steam','Hardware'):bc.is_visible=False
        for o,bone in self.bound:
            b=arm.bones[bone];o.parent=obj;o.parent_type='BONE';o.parent_bone=bone
            o.matrix_parent_inverse=(b.matrix_local@M.Translation((0,b.length,0))).inverted()
        for stage,pinA,pinB in self.middle:
            for target,amount in [(pinA,1.),(pinB,.5)]:
                c=obj.pose.bones[stage].constraints.new('COPY_LOCATION')
                c.name='First eye' if amount==1. else 'Half stroke'
                c.target=obj;c.subtarget=target;c.influence=amount
                c.owner_space='POSE';c.target_space='POSE'
        for a,b in self.follow:
            c=obj.pose.bones[a].constraints.new('DAMPED_TRACK')
            c.target=obj;c.subtarget=b;c.track_axis='TRACK_Y';c.name='Eye to eye'
        for upper,lower,foot,pole in self.ik:
            ob=obj.pose.bones[lower];ob.bone.use_inherit_rotation=True
            ob.ik_stretch=0;obj.pose.bones[upper].ik_stretch=0
            c=ob.constraints.new('IK');c.target=obj;c.subtarget=foot;c.pole_target=obj;c.pole_subtarget=pole
            c.chain_count=2;c.use_stretch=False;c.name='Two-link ground contact'
            first,second=arm.bones[upper],arm.bones[lower]
            axis=(second.tail_local-first.head_local).normalized()
            n=axis.cross(arm.bones[pole].head_local-first.head_local)
            desired=n.cross(first.y_axis).normalized()
            c.pole_angle=atan2(first.x_axis.cross(desired).dot(first.y_axis),first.x_axis.dot(desired))
        bpy.context.view_layer.update()
        for up,sh,ft,pol in self.ik:
            err=(obj.pose.bones[up].tail-arm.bones[up].tail_local).length
            if err>.002:
                co=obj.pose.bones[sh].constraints[-1];co.pole_angle*=-1
                bpy.context.view_layer.update()
                err=(obj.pose.bones[up].tail-arm.bones[up].tail_local).length
            print('IK rest',up,round(err,5))
            assert err<.01,(up,err)
        return obj
