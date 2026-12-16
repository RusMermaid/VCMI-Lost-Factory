"""Workshop finishes. All surface detail comes from object-space 3D fields."""
import bpy
def node(T,kind,x,y,label=''):
    n=T.nodes.new('ShaderNode'+kind);n.location=(x,y)
    if label:n.label=label;n.name=label
    return n
def port(T,src,dst):
    if isinstance(src,bpy.types.NodeSocket):T.links.new(src,dst)
    else:dst.default_value=src
def op(T,mode,a,b,x,y):
    n=node(T,'Math',x,y);n.operation=mode
    port(T,a,n.inputs[0]);port(T,b,n.inputs[1]);return n.outputs[0]
def ramp(T,pairs,src,x,y,label):
    n=node(T,'ValToRGB',x,y,label);r=n.color_ramp
    for k,(t,col) in enumerate(pairs):
        el=r.elements[k] if k<2 else r.elements.new(t);el.position=t;el.color=(*col,1)
    r.interpolation='EASE';port(T,src,n.inputs[0])
    return n.outputs[0]
def noise(T,p,s,detail,x,y,label):
    n=node(T,'TexNoise',x,y,label)
    port(T,p,n.inputs['Vector']);n.inputs['Scale'].default_value=s;n.inputs['Detail'].default_value=detail
    n.inputs['Roughness'].default_value=.58;return n.outputs['Fac']
def mk(name,color=(.2,.2,.2),metal=.8,rough=.30):
    m=bpy.data.materials.new(name);m.use_nodes=True
    m.diffuse_color=(*color,1);m.roughness=rough;m.metallic=metal
    t=m.node_tree;t.nodes.clear()
    output=node(t,'OutputMaterial',790,80,'Surface')
    return m,t,output
def group(sheet,satin=False):
    from pathlib import Path
    stem='Raised-sheet' if sheet else 'Sand-casting'
    t=bpy.data.node_groups.new('FOUNDRY   |   '+('Polished sheet' if satin else 'Hammered plates' if sheet else 'Cast fittings'),'ShaderNodeTree')
    def socket(name,kind,mode='INPUT'):
        return t.interface.new_socket(name=name,in_out=mode,socket_type='NodeSocket'+kind)
    socket('Alloy','Color');socket('Scale in recesses','Color')
    for name in ['Metal','Roughness','Wear','Relief','Surface scale','Edge burnish','Broken skin']:
        s=socket(name,'Float');s.min_value=0;s.max_value=1
    socket('BSDF','Shader','OUTPUT')
    a=t.nodes.new('NodeGroupInput');a.location=(-800,860)
    out=t.nodes.new('NodeGroupOutput');out.location=(1260,320)
    uv=node(t,'TexCoord',-2100,-200,'Local mill space').outputs['Object']
    def tile(stem,period,y):
        div=node(t,'VectorMath',-1870,y,'Sheet size • %.2fm'%period);div.operation='SCALE'
        port(t,uv,div.inputs[0]);port(t,1/period,div.inputs['Scale'])
        image=bpy.data.images.get(stem+'.png')
        if not image:
            image=bpy.data.images.load(str(Path(__file__).resolve().parents[1]/'textures'/(stem+'.png')))
            image.colorspace_settings.name='Non-Color';image.pack()
            image.filepath='//textures/'+stem+'.png'
        tex=node(t,'TexImage',-1635,y,stem+'   /   Height • Soil • Wear')
        tex.image=image;tex.projection='BOX';tex.projection_blend=.333;tex.width=275
        port(t,div.outputs[0],tex.inputs['Vector'])
        chan=node(t,'SeparateColor',-1305,y,'Three layers')
        port(t,tex.outputs['Color'],chan.inputs[0])
        return chan.outputs[:3]
    base,scale,wound=tile(stem,2.48 if sheet else 1.86,-30)
    lay,oil,abrasion=tile('Planished-metal',3.74 if sheet else 2.93,-590)
    glaze,edgeflakes,scale_edges=tile('Copper-patina',2.41 if sheet else 1.67,-1115)
    bare=op(t,'MAXIMUM',wound,abrasion,-1050,-359)
    cut=op(t,'ADD',op(t,'MULTIPLY',edgeflakes,.46 if not satin else .17,-1031,-1288),bare,-823,-1134)
    cut=op(t,'ADD',cut,a.outputs['Edge burnish'],-673,-1134)
    stain=op(t,'ADD',op(t,'MULTIPLY',scale,.73,-1050,22),op(t,'MULTIPLY',oil,.71,-1050,-172),-849,169)
    relief=op(t,'ADD',base,op(t,'MULTIPLY',lay,.34 if not satin else .273,-1050,-643),-837,-696)
    ring=op(t,'MULTIPLY',scale_edges,.223 if not satin else .127,-836,-1422)
    relief=op(t,'SUBTRACT',op(t,'SUBTRACT',relief,ring,-600,-610),op(t,'MULTIPLY',abrasion,.44,-608,-892),-412,-686)
    relief=op(t,'SUBTRACT',relief,a.outputs['Broken skin'],-175,-754)
    # The dark oxide survives in hand-worked depressions and between rims.
    ao=node(t,'AmbientOcclusion',-1520,515,'Assembly contact');ao.samples=2
    port(t,.139,ao.inputs['Distance']);ao.inside=False;ao.only_local=False
    nook=op(t,'SUBTRACT',1.,ao.outputs['AO'],-1290,442)
    crease=op(t,'MULTIPLY',nook,.787,-1080,420)
    stain0=op(t,'MULTIPLY',op(t,'SUBTRACT',stain,.64,-675,65),.53 if not satin else .39,-477,93)
    stipple=op(t,'MULTIPLY',glaze,.203 if satin else .88 if sheet else .384,-535,-1200)
    oxide=op(t,'ADD',op(t,'ADD',stain0,stipple,-242,84),crease,-406,321)
    patina=op(t,'MULTIPLY',op(t,'MULTIPLY',oxide,1.55,-205,331),a.outputs['Wear'],-21,331)
    patina=op(t,'ADD',patina,a.outputs['Surface scale'],-45,547)
    an=node(t,'MixRGB',116,599,'Tarnished alloy');an.use_clamp=True
    port(t,patina,an.inputs[0]);port(t,a.outputs['Alloy'],an.inputs[1]);port(t,a.outputs['Scale in recesses'],an.inputs[2])
    edge=node(t,'NewGeometry',-774,-69,'Rolled edge')
    bright=op(t,'MULTIPLY',op(t,'SUBTRACT',edge.outputs['Pointiness'],.516,-560,-36),3.37,-345,-37)
    worn=op(t,'ADD',bright,op(t,'MULTIPLY',cut,.65,-336,144),-102,60)
    polished=node(t,'MixRGB',354,556,'Exposed metal');polished.blend_type='SCREEN'
    port(t,worn,polished.inputs[0]);port(t,an.outputs[0],polished.inputs[1]);polished.inputs[2].default_value=(.63,.54,.429,1)
    micro=op(t,'MULTIPLY',op(t,'SUBTRACT',stain,.693,-497,-438),.243,-320,-438)
    rough=op(t,'ADD',micro,a.outputs['Roughness'],-111,-394)
    rough=op(t,'ADD',rough,op(t,'MULTIPLY',a.outputs['Surface scale'],.135,-133,-564),116,-486)
    smooth=op(t,'MAXIMUM',.17,op(t,'SUBTRACT',rough,op(t,'MULTIPLY',cut,.088,56,-431),263,-286),501,-338)
    b=node(t,'Bump',430,59,'Raising hammer' if sheet else 'Foundry sand')
    b.inputs['Distance'].default_value=.0034 if satin else .0069 if sheet else .0086
    port(t,a.outputs['Relief'],b.inputs['Strength']);port(t,relief,b.inputs['Height'])
    p=node(t,'BsdfPrincipled',777,488,'Worked metal')
    for key,value in [('Base Color',polished.outputs[0]),('Roughness',smooth),('Metallic',a.outputs['Metal']),('Normal',b.outputs['Normal'])]:
        port(t,value,p.inputs[key])
    port(t,p.outputs[0],out.inputs[0])
    return t
def vapor():
    m,t,o=mk('VAPOUR   |   Condensing boiler steam',(.8,.81,.84),0)
    tex=node(t,'TexCoord',-1060,139,'Vapour coordinates').outputs['Generated']
    dist=node(t,'VectorMath',-819,298);dist.operation='DISTANCE'
    port(t,tex,dist.inputs[0]);dist.inputs[1].default_value=(.5,.5,.5)
    fac=noise(t,tex,3.8,4,-831,-40,'Turbulence')
    curve=op(t,'SUBTRACT',op(t,'MULTIPLY',fac,.753,-620,112),dist.outputs['Value'],-410,220)
    neg=op(t,'MAXIMUM',curve,0,-186,200)
    info=node(t,'ObjectInfo',-401,-205,'Vapour mass')
    flow=op(t,'MULTIPLY',neg,info.outputs['Alpha'],-143,15)
    density=op(t,'MULTIPLY',flow,22,42,185)
    p=node(t,'VolumePrincipled',307,153,'Steam, no combustion')
    p.inputs['Color'].default_value=(.711,.75,.787,1)
    p.inputs['Anisotropy'].default_value=.12
    port(t,density,p.inputs['Density']);port(t,p.outputs[0],o.inputs['Volume'])
    return m
def materials(up,quick=False):
    cast=group(False);press=group(True);silk=group(True,True);ret={}
    def forge(key,name,col,metal=.8,rough=.29,wear=.83,relief=.30,pat=None):
        m,t,o=mk(name,col,metal,rough)
        p=node(t,'Group',236,160,'Finish controls');p.node_tree=silk if key in ["gold","chrome","sheet","tooth","polish"] else press if key in ["copper","belly","shine"] else cast;p.width=255
        if pat is None:pat=tuple(x*.195 for x in col)
        for s,v in zip(p.inputs,[(*col,1),(*pat,1),metal,rough,wear,relief]):port(t,v,s)
        port(t,p.outputs[0],o.inputs[0]);ret[key]=m
    forge('seam','01   |   Furnace black',(.007,.005,.004),.29,.564,.52,.37)
    forge('iron','02   |   Blackened metal',(.059,.054,.049) if up else (.054,.054,.058),.709,.323,.83,.253)
    forge('steel','03   |   '+('Burnished black' if up else 'Cool silver steel'),(.12,.108,.095) if up else (.369,.377,.39),.768,.306,.75,.241)
    forge('chrome','04   |   '+('Hard gilded rods' if up else 'Silver piston rods'),(.529,.371,.098) if up else (.676,.69,.694),.93,.219,.35,.08)
    forge('tooth','05   |   '+('Forged gold tooth' if up else 'Hardened silver tooth'),(.991,.682,.142) if up else (.57,.591,.609),.799,.274,.56,.131)
    forge('copper','06   |   Raised copper',(.521,.181,.067) if up else (.442,.151,.056),.753,.316 if up else .359,.648 if up else .875,.205,(.131,.036,.016) if up else (.092,.031,.015))
    forge('belly','07   |   Annealed copper',(.367,.081,.022) if up else (.337,.092,.033),.704,.354,.86,.275)
    forge('shine','08   |   Rolled copper lip',(.757,.302,.087) if up else (.622,.226,.077),.836,.267,.59,.174)
    forge('gold','09   |   Yellow gold',(.899,.627,.138),.776,.274 if up else .293,.64,.136,(.283,.149,.022))
    forge('old','10   |   Blackened gilding',(.298,.155,.027) if up else (.226,.117,.045),.86,.346)
    forge('hose','11   |   Oil-bound packing',(.021,.015,.011),.23,.435,.65,.43)
    forge('hot','12   |   Burnished bronze',(.587,.265,.071),.82,.293,.65,.18)
    forge('sheet','13   |   Repoussé gold plate',(.794,.565,.113),.729,.288 if up else .306,.698,.161,(.221,.122,.017))
    forge('polish','13b  |   Polished black metal',(.097,.09,.084) if up else (.083,.088,.094),.853,.239,.52,.102,(.018,.016,.014))
    import stamped_faces,optics
    stamped_faces.prepare(ret,node,port,op,up)
    optics.light_materials(ret,mk,node,port)
    if up:
        import steamwork
        steamwork.coal_material(ret,mk,node,port,noise,ramp,op)
    if not up:
        m,t,o=mk('17   |   Digestive slime • closed sight glass',(.462,.56,.04),0,.18)
        uv=node(t,'TexCoord',-780,104).outputs['Object']
        n=noise(t,uv,3.6,3,-552,180,'Viscous cells')
        col=ramp(t,[(.29,(.054,.073,.004)),(.49,(.306,.392,.016)),(.63,(.62,.733,.074)),(.74,(.925,.961,.31))],n,-288,171,'Worm reference • yellow olive')
        p=node(t,'BsdfPrincipled',267,240,'Viscous slime under glass')
        for a,b in [('Base Color',col),('Roughness',.26),('IOR',1.41),('Coat Weight',.81),('Coat Roughness',.081),('Emission Color',col),('Emission Strength',.14),('Subsurface Weight',.034)]:port(t,b,p.inputs[a])
        port(t,p.outputs[0],o.inputs[0]);ret['slime']=m
        forge('bubble','18   |   Trapped gas',(.773,.82,.17),.3,.118,.45,.025)
    ret['steam']=vapor()
    import exhale
    ret['vapour']=exhale.high_material(node,port,op,noise,mk)
    return ret
