"""Pose Mode manipulators. Shapes are local meshes with no render visibility."""
from shop import *
def handles(scene,rig):
    collection=bpy.data.collections.new('98   Control templates')
    scene.collection.children.link(collection);collection.hide_render=True
    collection.hide_viewport=True
    def contour(key,paths):
        verts=[];edges=[]
        for points,closed in paths:
            n=len(verts);verts.extend(points);l=len(points)
            edges.extend([(n+j,n+j+1)for j in range(l-1)])
            if closed:edges.append((n+l-1,n))
        mesh=bpy.data.meshes.new(key);mesh.from_pydata(verts,edges,[])
        o=bpy.data.objects.new('Handle • '+key,mesh);collection.objects.link(o)
        o.hide_render=True;return o
    def track(k,r,base=O):
        return [(base+V((r*cos(i*TAU/40),r*sin(i*TAU/40),0))) for i in range(40)]
    root=contour('Floor',[(track('root',2.69),True),([V((2.56,-.35,0)),V((3.08,0,0)),V((2.56,.35,0))],False)])
    body=contour('Suspension',[([V((v,w,0)) for v,w in [(-2.22,-1.23),(.121,-1.23),(.45,0),(.121,1.23),(-2.22,1.23)]],True)])
    foot=contour('Boot',[([V((v,w,-.49)) for v,w in [(-.45,-.293),(.434,-.293),(.656,0),(.434,.293),(-.45,.293)]],True)])
    pole=contour('Elbow',[(ring(O,n,.14,4),True) for n in [X,Y,Z]])
    arcs=[]
    for k,ar,r,start in [('Upper',1,2.29,19),('Lower',-1,2.24,16),('Boom',1,3.03,8)]:
        arc=[V((r*cos(rad(a)),0,ar*r*sin(rad(a)))) for a in range(start,start+30,2)]
        arcs.append(contour(k,[(arc,False),([arc[0]-.091*X,arc[0]+.091*X],False),([arc[-1]-.091*X,arc[-1]+.091*X],False)]))
    lamp=contour('Bob',[(ring(-Z*.679,n,.472,24),True) for n in (Y,Z)])
    tips=contour('Collar',[(ring(O,X,1.36,36),True)])
    controls={'Ground':root,'Hull':body,'Neck':tips,'Maxilla':arcs[0],'Mandible':arcs[1],'Derrick':arcs[2],'Pendulum':lamp}
    for b in rig.pose.bones:
        glyph=foot if b.name.startswith('Foot.') else pole if b.name.startswith('Knee.') else controls.get(b.name)
        if glyph:
            b.custom_shape=glyph;b.use_custom_shape_bone_size=False
            b.lock_scale=(True,True,True)
            if b.name in ('Neck','Maxilla','Mandible','Derrick','Pendulum'):
                b.lock_location=(True,True,True)
                if b.name!='Pendulum':b.lock_rotation=(True,False,True)
            if b.name in ('Maxilla','Mandible'):
                c=b.constraints.new('LIMIT_ROTATION');c.name='Mechanical stops • 14.7° to 37°'
                c.owner_space='LOCAL';c.use_limit_y=True;c.use_transform_limit=True
                c.min_y=rad(-10.5 if b.name=='Maxilla' else -13.3)
                c.max_y=rad(11.8 if b.name=='Maxilla' else 9.)
    for o in scene.objects:
        if o.type=='MESH' and o.parent_bone.startswith('Steam.'):
            o.display_type='WIRE';o.hide_select=True
