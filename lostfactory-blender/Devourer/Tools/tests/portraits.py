"""Read-only comparison of native portraits from an owner-provided installation.
Never distribute the reference strip with the original artwork or mod.
"""
from pathlib import Path
from PIL import Image,ImageEnhance
import argparse,hashlib,json
import numpy as np
from colorsys import rgb_to_hsv
def compare(installed,art,dst):
    dst.mkdir(parents=True,exist_ok=True)
    examples=installed/'sprites/hota/factory/creatures'
    keys=[(7,'Automaton'),(8,'Sentinel Automaton'),(13,'Couatl'),(14,'Crimson Couatl'),
          (15,'Dreadnought'),(16,'Juggernaut'),(0,'Devourer'),(0,'Copperjaw')]
    W,H=62*len(keys),104
    view=Image.new('RGB',(W,H),(56,34,23));native=Image.new('RGB',(124,104),(56,34,23))
    log=[]
    for i,(k,unit) in enumerate(keys):
        seq=[]
        for small in (False,True):
            if not k:
                f=art/(unit.lower()+('-small' if small else '-large')+'.png')
            else:
                name='S' if small else 'L'
                f=examples/('iconsSmall' if small else 'iconsLarge')/('CPr%s%03dF.png'%(name,k))
            im=Image.open(f).convert('RGBA')
            assert im.size==((32,32)if small else(58,64))
            x=15 if small else 2
            y=70 if small else 2
            view.paste(im,(62*i+x,y),im)
            if not k:native.paste(im,(62*(i-6)+x,y),im)
            a=np.array(im,dtype=float)
            rows=a[:,:,:3][a[:,:,3]>150]
            l=rows@[.241,.641,.118]
            spread=rows.max(axis=1)-rows.min(axis=1)
            stats={"source":f.name,"sha256":hashlib.sha256(f.read_bytes()).hexdigest(),
                   "pixels":len(rows),"luma":np.percentile(l,[10,50,90]).round(1).tolist(),
                   "colour":round(float(np.mean(spread)),2)}
            seq.append(stats)
        log.append({"name":unit,"detail":seq[0],"queue":seq[1]})
        print(unit,seq[0]['luma'],seq[1]['luma'],seq[1]['pixels'])
    for im,stem in [(view,'Factory-Portraits'),(native,'Recruits')]:
        for z in (1,4):
            im.resize((im.width*z,im.height*z),Image.Resampling.NEAREST).save(dst/(stem+'-'+str(z)+'x.png'))
    (dst/'Portrait-index.json').write_text(json.dumps(log,indent=1)+'\n')
if __name__=='__main__':
    p=argparse.ArgumentParser()
    for k in ('installed','art','dst'):p.add_argument(k,type=Path)
    compare(**vars(p.parse_args()))
