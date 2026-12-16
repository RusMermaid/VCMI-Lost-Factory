"""Trace the works cycle independently in the delivered DEFs and master scenes.
Run sight.py in each rig first. Only original pixels and master reports used.
"""
from pathlib import Path
from coppersmith import Card,IVORY,PARCH,GOLD,COPPER,SMOKE,WASH,RUST
import numpy as np
import argparse,sys,json,hashlib
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'tests'))
from worksframe import indices,defio

INDEX=[
 ('Gantry','Town','Gantry','Town','Gantry',30,[0,7,15,25,29],(28,21,132,125),3),
 ('Gantry-Up','Town','Gantry-Up','Town','Upgraded Gantry',30,[0,7,15,25,29],(28,40,132,144),3),
 ('AVGdread','Wasteland','Gantry','Wasteland','External works',25,[0,6,12,21,24],(16,8,94,86),4)
]
def measure(file,rows,n):
    q,p=indices(file)
    assert len(q)==n and len(rows)==n*2
    assert len({a.tobytes() for a in q})==n
    d=dict(file=file.name,sha256=hashlib.sha256(file.read_bytes()).hexdigest(),
           window=[q.shape[2],q.shape[1]],frames=n)
    for stage in ['ride','rack']:
        report=[]
        for k in range(n):
            r,=[a for a in rows if a['frame']==k and a['stage']==stage]
            x,y=map(round,r['centre'])
            clear=r['witness'].get('clear',0)
            assert sum(r['witness'].values())==25
            cut=q[k,y-4:y+5,x-3:x+4]
            assert cut.shape==(9,7)
            light=p[cut[cut>=8]].astype(int)
            peak=int(max(light.sum(axis=1),default=0))
            cnt=int(sum(light.sum(axis=1)>650))
            report.append(dict(frame=k,centre=r['centre'],open_rays=clear,peak_rgb_sum=peak,hot_pixels=cnt))
        if stage=='ride':
            assert report[-1]['open_rays']==0
            assert all(r['open_rays']==25 for r in report[:int(.85*n)])
            assert all(r['hot_pixels']>=2 for r in report if r['open_rays']==25)
            assert all(report[k]['centre'][1]<report[k-1]['centre'][1] for k in range(1,int(.85*n)))
            print(file.name,'boarding / arrival / stored',report[0],report[-4],report[-1])
        else:
            assert any(r['open_rays']>=20 and r['hot_pixels']>=2 for r in report)
        d[stage]=report
    imgs=[defio.rgba(p,a,(218,14,19)) for a in q]
    return imgs,d

def plate(root,rigs,out,base_only=False):
    out.mkdir(exist_ok=True,parents=True)
    entries=INDEX[:1] if base_only else INDEX
    w=2080
    sheet=Card(w,351+431*len(entries))
    sheet.heading('Lantern escalator','One load from boarding to storage','FACTORY    /    7B WORKS')
    sheet.txt(179,238,'NATIVE   1×',22,GOLD,'Sans-Bold','mm')
    labels=['Boarding','Ascent','Rack open','Transfer','Stowed']
    for x,caption in enumerate(labels):
        sheet.txt(501+337*x,238,caption,27,IVORY,'Sans','mm')
    result={'method':'Projection of the moving lantern centre from the master. Open rays count the clear paths in a 5 by 5 grid. The pixel check uses a 7 by 9 patch from a decoded DEF. Hot pixels have an RGB sum over 650, excluding special palette indices. A second lantern in the storage rack belongs to the previous load. Coordinates and frame numbers are zero based.','cycles':[]}
    for j,(stem,lens,model,site,label,n,steps,region,scale) in enumerate(entries):
        file,=root.rglob(stem+'.def')
        rows=[a for a in json.loads((rigs/(model+'-rays.json')).read_text()) if a['lens'].startswith(lens)]
        allframes,d=measure(file,rows,n)
        d.update(crop=region,steps=steps,scale=scale)
        result['cycles'].append(d)
        y=270+j*431
        sheet.rule(68,y,w-68,False)
        sheet.txt(179,y+51,site.upper(),19,COPPER,'Sans-Bold','mm')
        sheet.txt(179,y+82,label,22,IVORY,'Sans','mm',258)
        sheet.art(allframes[steps[2]],179,y+207)
        sheet.txt(179,y+330,'%d × %d px'%tuple(d['window']),21,WASH,'Sans','mm')
        sheet.txt(179,y+376,'DETAIL   %d×'%scale,20,GOLD,'Sans-Bold','mm')
        for i,k in enumerate(steps):
            x=501+337*i
            im=allframes[k].crop(region)
            sheet.art(im,x,y+181,scale,border=True)
            sheet.txt(x,y+376,'FRAME   %02d  /  %02d'%(k+1,n),20,WASH,'SansMono','mm')
    sheet.foot('The rack holds the previous lantern. Each detail uses the same crop through the cycle. Frame numbers start at 1.')
    sheet.write(out/'Escalator-sequence.png')
    (out/'Escalator-sequence.json').write_text(json.dumps(result,indent=2)+'\n')

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    for key in ['content','rigs','output']:p.add_argument(key,type=Path)
    p.add_argument('--base-only',action='store_true')
    a=p.parse_args()
    plate(a.content,a.rigs,a.output,a.base_only)
