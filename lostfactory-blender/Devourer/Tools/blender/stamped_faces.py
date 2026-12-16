"""Press marks registered to the four independent stamped jaw panels."""
import bpy
from pathlib import Path

def grid():
    return [0,.018,.043,.072]+[.1+.8*k/14 for k in range(15)]+[.928,.957,.982,1.]

def panels(mesh,name):
    idx=(1 if name.startswith('Nose') else 0)+(0 if '• port' in name else 2)
    axis=grid()
    table=axis+axis[::-1]
    assert len(mesh.vertices)==len(axis)*len(table)
    uv=mesh.uv_layers.new(name='Quarter')
    inset=3/1024.
    for loop,entry in zip(mesh.loops,uv.data):
        i,j=divmod(loop.vertex_index,len(table))
        u=axis[i];v=table[j]
        entry.uv=(.5*(idx%2+inset+u*(1.-2.*inset)),1.-.5*(idx//2+inset+v*(1.-2.*inset)))

def prepare(ret,node,port,op,up):
    path=Path(__file__).resolve().parents[1]/'textures'/'Pressed-seams.png'
    image=bpy.data.images.load(str(path))
    image.colorspace_settings.name='Non-Color';image.pack()
    image.filepath='//textures/'+path.name
    for i,material in enumerate(['copper','sheet']):
        clone=ret[material].copy()
        clone.name=('06c  |   Stamped copper' if not i else '13c  |   Stamped gold')
        ret['panel'+material]=clone
        t=clone.node_tree;group=t.nodes['Finish controls']
        coord=node(t,'UVMap',-914,211,'Individual stamped faces')
        coord.uv_map='Quarter'
        tex=node(t,'TexImage',-663,260,'Panel etching  •  scale, rim and depth')
        tex.image=image;tex.extension='EXTEND'
        port(t,coord.outputs[0],tex.inputs[0])
        centers=node(t,'SeparateColor',-323,219,'Visible wear')
        port(t,tex.outputs[0],centers.inputs[0])
        speed=([.574,.291] if up else [1.216,.692])[i]
        for j,(n,factor) in enumerate(zip(['Surface scale','Edge burnish','Broken skin'],[1.331,.82,.964])):
            val=op(t,'MULTIPLY',centers.outputs[j],speed*factor,-103,314-179*j)
            port(t,val,group.inputs[n])
