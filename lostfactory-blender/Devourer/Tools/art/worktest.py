"""Independent preview of set-out, loaded walk, settle and single melee.
The long performance is generated separately by film.py.
"""
from pathlib import Path
import numpy as np
from PIL import Image
import sys,json,hashlib,subprocess
import film,argparse
p=argparse.ArgumentParser()
for q in ['src','cache','out','sounds']:p.add_argument('--'+q,type=Path,required=True)
p.add_argument('--unit',choices=['Devourer','Copperjaw'],required=True)
a=p.parse_args()
a.out.mkdir(exist_ok=True,parents=True)
src=film.schedule()
n=next(i for i,t in enumerate(src[0]) if t[0]==165)
frames=src[0][:n]
cues=[q for q in src[1]if q[0]<n/15.]
wav=a.cache/(a.unit+'-Stride.wav')
film.track(wav,a.unit,a.sounds,n,cues)
dst=a.out/(a.unit+'-Stride.mp4')
cmd=['ffmpeg','-v','error','-nostdin','-y','-f','rawvideo','-pixel_format','rgb24','-video_size',f'{film.SIZE}x{film.SIZE}','-framerate','15','-i','pipe:0',
     '-i',str(wav),'-metadata','title='+a.unit+' | Walk and bite','-metadata','artist=RusMermaid',
     '-c:v','libx264','-threads','2','-preset','medium','-crf','14','-pix_fmt','yuv420p','-movflags','+faststart',
     '-c:a','aac','-b:a','112k',str(dst)]
proc=subprocess.Popen(cmd,stdin=subprocess.PIPE)
seen={}
for pose,phase in frames:
    if pose not in seen:
        seen[pose]=film.compose(a,a.unit,pose,phase).tobytes()
    proc.stdin.write(seen[pose])
proc.stdin.close()
assert proc.wait()==0
print(dst,hashlib.sha256(dst.read_bytes()).hexdigest(),len(frames),cues,flush=True)
info=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-of','json',str(dst)]))
v,s=info['streams']
assert v['width']==v['height']==film.SIZE and v['r_frame_rate']=='15/1' and int(v['nb_frames'])==len(frames)
assert s['channels']==1 and abs(float(s['duration'])-len(frames)/15)<.02
print('PASS',v['nb_frames'],v['duration'],s['duration'],flush=True)
