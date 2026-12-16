"""Confirm in-game portrait, badge and queue pixels on the 800 by 600 Hotseat client.
Takes actual right-click captures. No game graphics are embedded in this tool.
"""
from pathlib import Path
import json,argparse,hashlib
import numpy as np
from PIL import Image
def frame(p):
    rgba=Image.open(p).convert('RGBA')
    return np.array(rgba,dtype='i2')
def locate(image,picture,mask=None):
    h,w,_=picture.shape;H,W,_=image.shape
    if mask is None:mask=picture[...,3]>246
    ys,xs=np.where(mask)
    # Prefer distinctive colours that occur rarely in the whole field.
    probes=np.random.default_rng(235).choice(len(ys),min(len(ys),17),replace=False)
    scores=[]
    for i in probes:
        y,x=ys[i],xs[i]
        view=image[y:H-h+y+1,x:W-w+x+1,:3]
        diff=np.max(abs(view-picture[y,x,:3]),axis=-1)
        count=int((diff<=3).sum())
        if not count:continue
        scores.append((count,np.where(diff<=3)))
        if count<24:break
    if not scores:return []
    y,x=min(scores,key=lambda s:s[0])[1]
    result=[]
    for j,i in zip(y,x):
        area=image[j:j+h,i:i+w,:3]
        change=np.abs(area[mask]-picture[mask,:3]).max(-1)
        equal=float(np.mean(change==0))
        if np.mean(change<=3)>.92:result.append((int(i),int(j),round(equal,6)))
    return result

def main(folder,images,stem,record):
    data={}
    for n,unit in enumerate(('devourer','copperjaw')):
        shot=images/(stem+('-up' if n else '-base')+'.png')
        img=frame(shot)
        assert img.shape==(600,800,4)
        badges=['MawGilt' if n else 'MawBase','Mechanical','MineGuard']
        checks={}
        for k in [unit+'-small',unit+'-large',*badges]:
            src=folder/(k+'.png')
            art=frame(src)
            if k in badges:
                # Ability text is drawn by VCMI across the bottom of a badge.
                m=art[...,3]>245
                # The right frame hides the final column. The lower
                # rows carry the current language's ability caption.
                m[35:]=False;m[:,50:]=False
                hits=locate(img,art,m)
            elif k.endswith('small'):
                hits=locate(img[:60],art)
            else:
                # The stack count is drawn on top of the right lower corner.
                m=art[...,3]>246
                m[46:,46:]=False
                hits=locate(img,art,m)
            checks[k]=hits
            print(k,hits,flush=True)
        data[unit]=dict(screenshot=shot.name,sha256=hashlib.sha256(shot.read_bytes()).hexdigest(),hits=checks)
    record.parent.mkdir(exist_ok=True,parents=True)
    record.write_text(json.dumps(data,indent=2)+'\n')
    for name,v in data.items():
        assert all(q and any(i[2]==1. for i in q) for q in v['hits'].values()),name
    print('PASS both native portraits, queue and badges')
if __name__=='__main__':
    p=argparse.ArgumentParser()
    for key in ('folder','images','stem','record'):p.add_argument(key,type=str if key=='stem' else Path)
    main(**vars(p.parse_args()))
