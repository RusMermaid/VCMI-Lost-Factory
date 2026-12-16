"""Pair the two different working plants for a close inspection of the 24-pose idle.
Uses two independently ray-traced camera passes. Every moving part is from the
saved armatures, including the wheel, connecting rods and gelatinous meniscus.
"""
from pathlib import Path
import argparse,hashlib,subprocess,json
import numpy as np
from PIL import Image,ImageFilter
from studio import byte,denoise,smooth
def one(src,cache,f,unit,camera,oidn):
    file=src/unit/('%03d.png'%f)
    if not file.with_suffix('.json').exists():return
    data=json.loads(file.with_suffix('.json').read_text())
    assert data['unit']==unit and data['frame']==f and data['camera']==camera
    assert hashlib.sha256(file.read_bytes()).hexdigest()==data['rgba_sha256']
    dst=cache/unit/file.name;dst.parent.mkdir(exist_ok=True,parents=True)
    if dst.exists() and dst.stat().st_mtime_ns>file.stat().st_mtime_ns:return
    im=Image.open(file).convert('RGBA')
    assert im.size==(470,470)
    opaque=Image.new('RGB',im.size,(20,20,20))
    opaque.paste(im,(0,0),im)
    raw=np.asarray(opaque,dtype='f')
    median=np.asarray(opaque.filter(ImageFilter.MedianFilter(size=3)),dtype='f')
    clean=raw+.376*smooth(63,164,np.abs(median-raw).mean(2,keepdims=True))*(median-raw)
    film=denoise(clean,oidn,1)
    bright=film+.083*np.clip(raw-film,-44,44)
    result=Image.fromarray(byte(bright)).filter(ImageFilter.UnsharpMask(.97,42,4))
    result.save(dst,compress_level=3)
    print(unit,f,data['samples'],dst.stat().st_size,flush=True)
def pair(cache):
    folder=cache/'Comparison';folder.mkdir(parents=True,exist_ok=True)
    for f in range(1,25):
        file='%03d.png'%f
        im=Image.new('RGB',(960,484),(7,7,7))
        for nm,x in [('Devourer',7),('Copperjaw',483)]:
            art=Image.open(cache/nm/file)
            im.paste(art,(x,7))
        im.save(folder/file,compress_level=3)
    return folder
def encode(folder,out):
    out.mkdir(parents=True,exist_ok=True)
    name='Pressure-and-Steam'
    film=out/(name+'.mp4')
    source=['ffmpeg','-v','error','-nostdin','-y','-threads','1','-framerate','15','-start_number','1','-i',str(folder/'%03d.png')]
    subprocess.run(source+['-vf','loop=loop=3:size=24:start=0,settb=1/15,setpts=N','-fps_mode','cfr','-r','15','-frames:v','96','-an','-c:v','libx264','-crf','12','-threads','2','-pix_fmt','yuv420p','-preset','slow','-movflags','+faststart','-metadata','title=Pressure and steam','-metadata','comment=Private Factory fan art for RusMermaid',str(film)],check=True)
    data=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-print_format','json',str(film)]))['streams'][0]
    assert int(data['nb_frames'])==96 and abs(float(data['duration'])-6.4)<.02
    gif=out/(name+'.gif')
    subprocess.run(source+['-filter_complex_threads','1','-filter_complex','[0:v]scale=720:364:flags=lanczos,split[a][b];[a]palettegen=reserve_transparent=0:stats_mode=full[p];[b][p]paletteuse=dither=sierra2_4a','-loop','0',str(gif)],check=True)
    assert Image.open(gif).n_frames==24
    print('PASS 96 video frames, 24 GIF poses',film,flush=True)
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('src',type=Path)
    p.add_argument('cache',type=Path)
    p.add_argument('out',type=Path)
    p.add_argument('--oidn',required=True);p.add_argument('--encode',action='store_true')
    a=p.parse_args()
    for name,camera in [('Devourer','Tank'),('Copperjaw','Engine')]:
        for f in range(1,25):one(a.src,a.cache,f,name,camera,a.oidn)
    if a.encode:encode(pair(a.cache),a.out)
