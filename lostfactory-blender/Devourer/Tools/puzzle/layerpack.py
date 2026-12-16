"""Bundle the 50 already rendered layers as OpenRaster and lossless PNGs."""
from pathlib import Path
from xml.etree import ElementTree as ET
import csv,json,hashlib,zipfile,sys
d=Path(sys.argv[1]);l=d/'Layers'
visits=Path(sys.argv[2])
assert hashlib.sha256((d/'Full.png').read_bytes()).hexdigest()==hashlib.sha256((d/'Copperjaw-Puzzle.png').read_bytes()).hexdigest()
assert not any((d/name).exists() for name in ('Copperjaw-Puzzle.ora','Copperjaw-Puzzle-Layers.zip'))
m='image/openraster';src=l/'Registration.csv'
rows=list(csv.DictReader(src.open()))
assert len(rows)==50 and sorted(set(int(r['visit'])for r in rows))==list(range(1,49))
assert sum(int(r['painted_pixels'])for r in rows)==322048
root=ET.Element('image',{'w':'592','h':'544','version':'0.0.3','name':'Copperjaw – Factory puzzle'})
stack=ET.SubElement(root,'stack')
def put(z,key,x,store=False):
    data=x.read_bytes()if isinstance(x,Path)else x
    assert key not in z.namelist()
    i=zipfile.ZipInfo(key,date_time=(2026,12,16,0,0,0));i.external_attr=0o100644<<16
    z.writestr(i,data,compress_type=zipfile.ZIP_STORED if store else zipfile.ZIP_DEFLATED)
ora=d/'Copperjaw-Puzzle.ora'
with zipfile.ZipFile(ora,'w') as o:
    put(o,'mimetype',m,True)
    for r in rows[::-1]:
        f=r['filename'];name=f[:-4].replace('-',' ');path='data/'+f
        ET.SubElement(stack,'layer',{'name':name+' · VCMI '+r['visit'],'x':r['left'],'y':r['top'],'opacity':'1.0','visibility':'visible','composite-op':'svg:src-over','src':path})
        put(o,path,l/f,True)
    put(o,'stack.xml',ET.tostring(root,encoding='utf-8',xml_declaration=True))
    put(o,'mergedimage.png',d/'Copperjaw-Puzzle.png',True)
text="""Copperjaw • Factory puzzle
RusMermaid · private fan adaptation · VCMI 1.8 · Devourer 0.16.2

Open Copperjaw-Puzzle.ora in Krita or GIMP for 50 separate layers on a 592 × 544 canvas. Each PNG is also available separately. All 50 shapes are connected, cover the entire drawing and share no pixels. Registration.csv gives each layer's upper-left point on the canvas, its size, the number of painted pixels and the associated VCMI step. Coordinates start at zero.

The crane with the lantern, jaws and chassis are drawn as three separate puzzle pieces. The steam belongs to the rear mechanism. The black seam under the crane follows the pink guide provided by the owner.

Piece 50   ·  Jaws                ·  step 43
Piece 49   ·  Crane and lantern   ·  step 45
Piece 48   ·  Chassis and steam   ·  step 48

The game's Factory puzzle has 48 reveal events. Background pieces 33 and 45 clear together on step 33. Background pieces 42 and 43 clear together on step 42. The Three parts of Copperjaw clear independently. The actual Linux client was checked at every step. To play, install the separate Devourer.zip. Keep this art archive outside your Mods directory.

Original Factory illustration supplied by the owner, credited to the HotA team. Individual illustrator unconfirmed. New Copperjaw based on the original Blender model. The ink drawing and restoration of the street used OpenAI image generation. The final cuts,guaranteed pixel registration and palette came from the project's puzzle exporter. Private use only. No endorsement by the HotA team.
""".replace('The Three','The three').replace('cuts,guaranteed pixel','cuts, pixel')
bundle=d/'Copperjaw-Puzzle-Layers.zip'
with zipfile.ZipFile(bundle,'w')as z:
    for f in (ora,src,d/'Copperjaw-Puzzle.png'):put(z,f.name,f,True)
    for r in rows:put(z,'Layers/'+r['filename'],l/r['filename'],True)
    put(z,'Read me.txt',text)
    put(z,'48-visits.json',visits)
with zipfile.ZipFile(ora) as z:
    assert z.namelist()[0]=='mimetype' and z.read('mimetype').decode()==m
    layers=ET.fromstring(z.read('stack.xml')).findall('stack/layer')
    assert len(layers)==50
    for xml,r in zip(layers,rows[::-1]):
        assert (xml.get('x'),xml.get('y'))==(r['left'],r['top']) and z.read(xml.get('src'))==(l/r['filename']).read_bytes()
with zipfile.ZipFile(bundle)as z: assert not z.testzip() and len(z.namelist())==55
print('PASS 50 OpenRaster layers and 50 registered PNG files',bundle.stat().st_size,hashlib.sha256(bundle.read_bytes()).hexdigest())
