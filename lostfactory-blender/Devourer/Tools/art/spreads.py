"""Build lossless private comparison spreads from original studio exposures.
No resampling, mirroring or interpolation. Pixel-verify each panel after saving.
"""
from pathlib import Path
import argparse,hashlib,json
from PIL import Image,PngImagePlugin
D,C='Devourer','Copperjaw'
def pair(n):return [D+'-'+n,C+'-'+n]
PAGES={
    'Factory-Gold-Plan':(1920,[pair('Plan')]),
    'Factory-Gold-Reveal':(2560,[pair('Reveal')]),
    'Jaw-pressure':(1920,[pair('Mouth')]),
    'Metalwork-Study':(1920,[pair('Lens'),pair('Lamp')]),
    'Two-Flanks':(1920,[[n+'-Side',n+'-Regulator'] for n in [D,C]]),
    'Devourer-Tank-and-Regulator':(1920,[[D+'-Valve',D+'-Regulator']]),
    'Steam-Drive':(1920,[pair('Valve')]),
    'Intake':(1920,[pair('Intake')])
}
def digest(p):
    with p.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def make(folder,out,name):
    n,rows=PAGES[name]
    out.mkdir(parents=True,exist_ok=True)
    result=Image.new('RGB',(n*len(rows[0]),n*len(rows)))
    report=[]
    for r,row in enumerate(rows):
        for i,key in enumerate(row):
            source=folder/(key+'.png')
            x,y=n*i,n*r
            with Image.open(source)as im:
                assert im.size==(n,n) and im.mode in ('RGB','RGBA')
                if im.mode=='RGBA':assert im.getextrema()[-1]==(255,255)
                im=im.convert('RGB')
                rgb=hashlib.sha256(im.tobytes()).hexdigest()
                result.paste(im,(x,y))
            report.append(dict(file=source.name,sha256=digest(source),rgb=rgb,box=[x,y,x+n,y+n]))
    meta=PngImagePlugin.PngInfo()
    meta.add_text('Title','RusMermaid | Factory 7B | '+name.replace('-',' '))
    meta.add_text('Description','Original fan project. Two matched camera views per row, at the original render resolution.')
    dst=out/(name+'.png')
    result.save(dst,pnginfo=meta,compress_level=5)
    del result
    with Image.open(dst)as test:
        test.load()
        for panel in report:assert hashlib.sha256(test.crop(panel['box']).tobytes()).hexdigest()==panel['rgb']
    stats=dict(file=dst.name,sha256=digest(dst),sources=report)
    dst.with_suffix('.json').write_text(json.dumps(stats,indent=2)+'\n')
    print('PASS',dst,test.size,stats['sha256'],flush=True)
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('studio',type=Path)
    p.add_argument('destination',type=Path)
    p.add_argument('print',nargs='+',choices=list(PAGES))
    a=p.parse_args()
    for n in a.print:make(a.studio,a.destination,n)
