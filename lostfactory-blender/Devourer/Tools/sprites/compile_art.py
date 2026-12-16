"""Make real format-1 DEFS and their audit manifests. Draft is diagnostic only.
Typical use: python compile_art.py --rig ../masters --plates ../renders --map-shadows ../shade --output ../work
"""
from pathlib import Path
import argparse,sys,csv,json,numpy as np
from PIL import Image
import defio,swatch
from resolve import part,opencel
from defio import sha
STEM={'Devourer':'DEVOUR','Copperjaw':'COPJAW'}
def group_table(master):
    table={g['group']:(g['label'],g['frames']) for g in master['groups'] if g['group'] is not None}
    table[22]=('Wreck at rest',[240])
    table[24]=('Repair restart',list(range(240,229,-2))+list(range(228,217,-1)))
    table[25]=('Motionless',[1])
    # Directional ability groups close as the blow arrives, then the pump
    # exhales. The native front cast also carries the automatic release.
    # The full separate swallow, hold and discharge poses stay in the rig.
    for k,source,label in [(30,241,'Bite and vent high'),(31,165,'Bite and vent'),(32,261,'Bite and vent low')]:
        table[k]=(label,[source+i for i in [0,2,4,5,6,7,8,9,10,11,12,13,14,16,18,19]]+
                       [202,204,206,208,210,212,214,217])
    return dict(sorted(table.items()))
def substitute(available,clip,mode):
    if not mode:
        assert set(clip)<=available,'incomplete shot: '+str(sorted(set(clip)-available))
        return clip
    # Preserve diagnostic timing. Never used by the release builder.
    regular=available.intersection(clip) or available
    return [min(regular,key=lambda f:(abs(f-frame),f)) for frame in clip]
def asset(opts,name,groups,out,onmap=False):
    stem=('A' if onmap else '')+STEM[name]
    prefix=('M' if onmap else 'B')+name[0]
    available={int(p.stem) for p in (opts.plates/name).glob('*.json') if p.stem.isdecimal()}
    if onmap:available&={int(p.stem)for p in (opts.map_shadows/name).glob("*.png")}
    groups={g:(label,substitute(available,shot,opts.draft)) for g,(label,shot) in groups.items()}
    ids=sorted({f for _,clip in groups.values() for f in clip})
    print(stem,'sources',len(ids),'entries',sum(len(shot) for label,shot in groups.values()),flush=True)
    if onmap:
        ids=sorted(set(ids+[min(available,key=lambda f:abs(f-118))]))
    parts={}
    for i,f in enumerate(ids):
        parts[f]=part(opts.plates,name,f,opts.map_shadows if onmap else None)
        if not onmap and f<218:
            l,t,r,b=parts[f][-1]['bounds']
            if 46<=f<=84 or 1<=f<=24 or 144<=f<=164:
                assert l>=170 and r<=270 and t>=155 and b<=275,(f,l,t,r,b)
        if i%32==0:print(name,'plate',f,flush=True)
    if not opts.draft and not onmap:
        assert parts[1][-1]['eyes']>0,'The front glass should be illuminated at rest'
    samples=np.vstack([p[0] for p in parts.values()])
    pal,tree=defio.fit(samples,goal=216 if onmap else 248,fixed=swatch.METALS)
    swatch.embedded(pal)
    # Some image consumers reserve entries 224–255 for owner colours on the
    # adventure map. Leave that range unused by both travel sprites.
    if onmap:pal+=bytes(96)
    lookup={};errors=[]
    for f,(rgb,q,body,stats) in parts.items():
        d,j=tree.query(defio.perceptual(rgb))
        errors.extend(d)
        t=q.copy()
        t[body]=j+8
        if not opts.draft:
            assert np.count_nonzero(j<32)>=stats['gold_pixels']>0,(stem,f,stats['gold_pixels'])
            assert np.count_nonzero((j>=32)&(j<59))>=stats['copper_pixels']>0,(stem,f,stats['copper_pixels'])
        if onmap:assert t.max()<224
        else:
            assert np.any(t==5) and np.any(t==4)
            assert np.all(np.isin(t[~body],[0,1,4,5,6,7]))
        lookup[f]=t
    images={};entries=[]
    for group,(label,shot) in sorted(groups.items()):
        pictures=[]
        for idx,f in enumerate(shot):
            pcx='%s%02d%03d.PCX'%(prefix,group,idx)
            pictures.append((pcx,lookup[f]))
            entries.append(dict(group=group,cel=idx,clip=label,name=pcx,
                            indices_sha256=sha(lookup[f].tobytes()),**parts[f][-1]))
        images[group]=pictures
    dest=out/(stem+'.def');dest.parent.mkdir(parents=True,exist_ok=True)
    kind=67 if onmap else 66
    sig=(kind,96,64) if onmap else (kind,450,400)
    filehash=defio.encode(dest,pal,images,kind)
    actual,reconstructed=defio.read(dest,signature=sig)
    assert pal==actual
    swatch.embedded(actual)
    for k,items in images.items():
        for idx,(n,expected) in enumerate(items):
            a,b=reconstructed[k,idx]
            assert a==n and (b==expected).all()
    if onmap:
        for left in (True,False):
            f=min(available,key=lambda f:abs(f-118))
            im=opencel(*part(opts.plates,name,f,opts.map_shadows,mirror=left,attack=True)[:3])
            im.save(out/(stem+('L' if left else 'R')+'.png'))
    manifest=dict(definition=dest.name,unit=name,draft=opts.draft,signature=sig,source_count=len(parts),
        palette_sha256=sha(pal),def_sha256=filehash,unique_views=len({m['indices_sha256'] for m in entries}),
        perceptual_error=np.round(np.percentile(errors,[50,95,99,100]),5).tolist(),frames=entries)
    trace=opts.output/'manifests';trace.mkdir(exist_ok=True)
    (trace/(stem+'.json')).write_text(json.dumps(manifest,ensure_ascii=False,indent=1)+'\n')
    print('PASS',dest,len(images),len(entries),manifest['unique_views'],manifest['perceptual_error'],filehash,flush=True)
    return manifest
def compile_one(opts,name):
    spec=json.loads((opts.rig/(name+'.json')).read_text())
    groups=group_table(spec)
    dst=opts.output/'Sprites'/'devourer'
    if not opts.draft:
        assert all((opts.plates/name/('%03d.json'%j)).is_file() for j in range(1,281)), 'Missing Cycles frames'
        views=json.loads((opts.plates/name/'optics.json').read_text())
        assert views['unit']==name and all(len(views['frames'][str(j)])==2 for j in range(1,281)), 'Missing illumination positions'
    if not opts.map_only:asset(opts,name,groups,dst)
    if not opts.battle_only:
        sequence=[*range(1,13),*range(25,46),21,22,23,24]
        asset(opts,name,{0:('Map inspection',sequence)},dst,True)
if __name__=='__main__':
    p=argparse.ArgumentParser()
    for q in ['rig','plates','output','map-shadows']:p.add_argument('--'+q,type=Path,required=True)
    p.add_argument('--unit',choices=tuple(STEM))
    p.add_argument('--draft',action='store_true')
    p.add_argument('--map-only',action='store_true');p.add_argument('--battle-only',action='store_true')
    opt=p.parse_args()
    for name in ([opt.unit] if opt.unit else STEM):compile_one(opt,name)
