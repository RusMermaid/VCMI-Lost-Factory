"""Decode a workshop movie end to end. Check native dimensions, timing,
looping GIFs, AAC delay and reconstructed signal level. No game capture."""
import subprocess,json,hashlib,argparse,sys,math
from pathlib import Path
from fractions import Fraction
import numpy as np
from PIL import Image
from scipy.signal import resample_poly
TAGS={'Gantry-Sounds':(2240,1260,900,30,True),'Gait':(640,640,20,15,False),'Jaw-cycle':(640,640,53,15,False),
      'Stride':(1152,1152,142,15,True),'Workshop':(1152,1152,235,15,True),
      'Pressure-and-Steam':(1952,976,192,30,True),'Turntable':(896,896,120,20,False),'Steam-Works':(2240,1120,180,20,True)}
def digest(d):return hashlib.sha256(d).hexdigest()
def output(*cmd):return subprocess.check_output([str(q)for q in cmd])
def stream(path):
    return json.loads(output('ffprobe','-v','error','-show_streams','-of','json',path))['streams']
def sound(path,sample,channels):
    return np.frombuffer(output('ffmpeg','-nostdin','-v','error','-threads','1','-i',path,'-vn','-ar',sample,
                                  '-ac',channels,'-f','f32le','-'),dtype='<f4').reshape(-1,channels)
def pcm(movie,source,seconds,sample,channels):
    frames=round(sample*seconds)
    heard=sound(movie,sample,channels)
    assert frames-1<=len(heard)<=frames+1024,(frames,len(heard))
    peak=float(np.max(abs(resample_poly(heard,4,1,axis=0,window=('kaiser',10.1)))))
    assert 0.06<peak<.999,peak
    result={'audio_hz':sample,'audio_channels':channels,'dBTP_4x':round(20*math.log10(peak),2)}
    if source:
        master=sound(source,sample,channels)
        assert abs(len(master)-frames)<=1, (len(master),frames)
        size=min(len(master),len(heard))
        scores=[np.corrcoef(master[:size,i],heard[:size,i])[0,1] for i in range(channels)]
        assert min(scores)>.975,scores
        result.update({'correlation':np.round(scores,6).tolist(),'master_sha256':digest(source.read_bytes())})
    return result
def check(path,audio,out):
    name=path.stem
    kind=next(k for k in TAGS if name.endswith(k))
    w,h,n,fps,snd=TAGS[kind]
    if kind=='Pressure-and-Steam' and path.suffix=='.gif':w,h,n,fps,snd=1152,576,96,30,False
    report={'file':path.name,'sha256':digest(path.read_bytes()),'resolution':[w,h],'frames':n,'fps':fps}
    if path.suffix=='.gif':
        movie=Image.open(path)
        assert (movie.size,movie.n_frames,movie.info['loop'])==((w,h),n,0)
        t=0;keys=set()
        for i in range(n):
            movie.seek(i)
            t+=movie.info['duration']
            assert abs(t/1000-(i+1)/fps)<=.00501,t
            keys.add(digest(movie.convert('RGB').tobytes()))
        assert len(keys)==n,len(keys)
        report.update({'loop_forever':True,'ms':t,'distinct':len(keys)})
    else:
        streams=stream(path)
        assert len(streams)==1+int(snd)
        v=streams[0]
        assert (v['codec_name'],v['pix_fmt'])==('h264','yuv420p')
        assert (v['width'],v['height'],int(v['nb_frames']),Fraction(v['avg_frame_rate']))==(w,h,n,fps),v
        assert abs(float(v['duration'])-n/fps)<.001
        hashes=output('ffmpeg','-nostdin','-v','error','-xerror','-threads','1','-i',path,'-an','-f','framemd5','-')
        rows=[l.split(',') for l in hashes.decode().splitlines() if not l.startswith('#')]
        assert len(rows)==n
        assert all((int(r[2]),int(r[3]))==(i,1) for i,r in enumerate(rows))
        report['decoded_sha256']=digest(hashes)
        report['distinct']=len(set(r[-1] for r in rows))
        assert report['distinct']>=n//2
        assert all(a[-1]!=b[-1] for a,b in zip(rows,rows[1:]))
        if snd:
            a=streams[1]
            assert a['codec_name']=='aac' and abs(float(a['duration'])-n/fps)<.003
            report.update(pcm(path,audio,n/fps,int(a['sample_rate']),a['channels']))
    print('PASS',json.dumps(report,sort_keys=True),flush=True)
    if out:
        out.mkdir(exist_ok=True,parents=True)
        (out/(name+'.json')).write_text(json.dumps(report,indent=2)+'\n')
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('path',type=Path)
    p.add_argument('--audio',type=Path)
    p.add_argument('--out',type=Path)
    check(**vars(p.parse_args()))
