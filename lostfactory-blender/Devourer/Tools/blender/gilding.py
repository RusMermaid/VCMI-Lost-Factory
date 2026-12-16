"""Give exposed metal, dark steel and the two kinds of copper a controllable print response.
Each plate is lit in scene space. The compositor only affects that plate's
contribution to the image. Everything is self-contained in the .blend.
"""
from pathlib import Path
import bpy, json

def tone(hexcode):
    def inv(a):return a/12.92 if a<.04045 else ((a+.055)/1.055)**2.4
    return tuple(inv(v/255.) for v in bytes.fromhex(hexcode))

def install(scene,materials,up):
    layer=scene.view_layers[0]
    scene.view_settings.view_transform='Standard'
    scene.view_settings.look='None'
    scene.view_settings.exposure=0.
    scene.view_settings.gamma=1.
    tones=json.loads(Path(__file__).with_name('finishes.json').read_text())
    masks=[
        ('Gunmetal',[] if up else ['steel','chrome','tooth'],.406,.163),
        ('Blackened',['iron','polish']+(['steel'] if up else []),.487,.11),
        ('Annealed',['belly','hot'],.32,.015),
        ('Copper',['copper','shine','panelcopper'],.404,.008),
        ('Gilding',['gold','sheet','panelsheet']+(['tooth','chrome'] if up else []),.428 if up else .502,.0)]
    masks=[p for p in masks if p[1]]
    for i,(nm,keys,strength,residual) in enumerate(masks):
        channel=layer.aovs.add();channel.name=nm;channel.type='VALUE'
        for key in keys:
            tree=materials[key].node_tree
            target=tree.nodes.new('ShaderNodeOutputAOV')
            target.aov_name=nm;target.label=nm;target.location=(608,-200)
            target.inputs['Value'].default_value=1.
    scene.use_nodes=True
    tree=scene.node_tree;tree.nodes.clear()
    def node(name,x,y,label):
        p=tree.nodes.new('CompositorNode'+name);p.location=(x,y);p.name=label;p.label=label
        return p
    def connect(src,dest):
        if isinstance(src,bpy.types.NodeSocket):tree.links.new(src,dest)
        else:dest.default_value=src
    def op(mode,a,b,x,y,label):
        p=node('Math',x,y,label);p.operation=mode
        connect(a,p.inputs[0]);connect(b,p.inputs[1]);return p.outputs[0]
    src=node('RLayers',-1528,404,'Exposed plate')
    layer.update_render_passes()
    img=src.outputs['Image']
    mono=node('RGBToBW',-1312,581,'Incident light')
    connect(img,mono.inputs[0])
    ln=mono.outputs[0]
    # Soft compression for the non-metallic areas. Lamp and ember glass retain colour.
    first=node('MixRGB',-938,815,'Exposure for glass')
    first.blend_type='MULTIPLY';first.use_clamp=True
    first.inputs[0].default_value=1.
    connect(img,first.inputs[1]);first.inputs[2].default_value=(.733,.733,.733,1)
    last=first.outputs[0]
    for i,(name,keys,s,residual) in enumerate(masks):
        y=455-374*i
        shoulder=op('ADD',ln,s,-1050,y,name+'  |  Brightness')
        val=op('DIVIDE',ln,shoulder,-858,y,name+'  |  Shoulder')
        ramp=node('ValToRGB',-637,y,name+'  |  Factory colour')
        ramp.width=293;connect(val,ramp.inputs[0])
        curve=ramp.color_ramp;curve.interpolation='LINEAR'
        values=tones[name].split()
        for j,v in enumerate(values):
            a,b,c=bytes.fromhex(v)
            Y=(.262*a+.618*b+.12*c)/255.
            element=curve.elements[0] if j==0 else curve.elements[-1] if j==len(values)-1 else curve.elements.new(Y)
            element.position=Y
            element.color=(*tone(v),1)
        alpha=op('MULTIPLY',src.outputs[name],1.-residual,-296,y,name+'  |  Coverage')
        hi=node('MixRGB',-35+i*218,828-173*i,name+'  |  Print')
        for j,p in enumerate([alpha,last,ramp.outputs[0]]):connect(p,hi.inputs[j])
        last=hi.outputs[0]
    out=node('Composite',1112,206,'Final colour')
    connect(last,out.inputs['Image'])
    connect(src.outputs['Alpha'],out.inputs['Alpha'])
    print('Surface responses',[i[0] for i in masks])

def mask_output(scene,location):
    tree=scene.node_tree
    for j,name in enumerate(('Gilding','Copper','Annealed')):
        mask=tree.nodes.new('CompositorNodeOutputFile');mask.label='Inspection • '+name
        mask.location=(-1175+j*330,-1480);mask.base_path=str(location)
        mask.format.file_format='PNG'
        mask.format.color_mode='BW'
        mask.format.color_depth='8'
        mask.format.color_management='OVERRIDE';mask.format.view_settings.view_transform='Raw'
        mask.format.view_settings.look='None'
        mask.format.view_settings.exposure=0.;mask.format.view_settings.gamma=1.
        mask.file_slots[0].path=('gold' if j==0 else name.lower())+'-###'
        tree.links.new(tree.nodes['Exposed plate'].outputs[name],mask.inputs[0])
    return mask
