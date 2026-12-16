"""Detect isolated parts in the workshop by connected mesh shells.
Reports islands with no contact even allowing 12 mm of joining allowance.
A cuboid support overlap is a conservative test, not a weld diagnosis.
The static case excludes the crank, valve stems and all moving parts.
"""
from pathlib import Path
from hashlib import sha256
import bpy,sys,numpy as np,json
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
scene=bpy.context.scene
file=Path(bpy.data.filepath)
dest=Path(sys.argv[sys.argv.index('--')+1]);dest.mkdir(exist_ok=True,parents=True)
labels=[]
low=[];high=[]
scene.frame_set(1);bpy.context.view_layer.update()
for o in scene.objects:
    if o.type!='MESH' or o.hide_render or not o.parent_bone=='Hull':continue
    v=np.empty(len(o.data.vertices)*3,'f')
    o.data.vertices.foreach_get('co',v)
    a=np.asarray(o.matrix_world)
    vertices=v.reshape(-1,3)@a[:3,:3].T+a[:3,3]
    q=np.empty(len(o.data.edges)*2,'i')
    o.data.edges.foreach_get('vertices',q)
    c,lab=connected_components(coo_matrix((np.ones(len(q)//2,'B'),tuple(q.reshape(-1,2).T)),
      shape=(len(vertices),len(vertices))),directed=False)
    m=np.full((c,3),np.inf)
    r=np.full((c,3),-np.inf)
    np.minimum.at(m,lab,vertices);np.maximum.at(r,lab,vertices)
    low.extend(m);high.extend(r);labels.extend([o.name]*c)
n=len(low)
a=np.array(low);b=np.array(high)
def fit(limit):
    m=np.ones((n,n),bool)
    for i in range(3):
        m&=(a[:,i,None]-b[:,i][None,:])<=limit
    m&=m.T.copy()
    c,lab=connected_components(m,directed=False)
    root=lab[a[:,2].argmin()]
    islands=[]
    for i in range(c):
        if i==root:continue
        ix=np.nonzero(lab==i)[0]
        names=sorted(set(labels[j] for j in ix))
        islands.append(dict(shells=len(ix),names=names,low=a[ix].min(0).round(3).tolist(),high=b[ix].max(0).round(3).tolist()))
    return dict(mounted=int((lab==root).sum()),shells=n,margin=limit,possibleGaps=islands)
rep=fit(.012)
rep['master']=sha256(file.read_bytes()).hexdigest()
rep['frame']=1
rep['test']='Static Hull shells only, axis-aligned bounds and 12 mm fit allowance'
print('GROUND',file.name,n,rep['mounted'],len(rep['possibleGaps']),flush=True)
(dest/(file.stem+'-foundation.json')).write_text(json.dumps(rep,indent=2)+'\n')
