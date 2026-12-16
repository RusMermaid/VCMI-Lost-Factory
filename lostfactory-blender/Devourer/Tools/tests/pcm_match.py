"""Measure whether the exact own cues reached an unmodified SDL2 game.

Record only into a private disposable directory. This tool emits cue times,
gain and normalised correlation. It never writes a waveform or screenshots.
"""
from pathlib import Path
import numpy as np
from scipy.signal import resample_poly,fftconvolve,find_peaks
from scipy.io.wavfile import read
import argparse,hashlib

def matches(pcm,folder,since,until,unit):
    start=round(since*44100)
    stop=min(pcm.stat().st_size//4,(round(until*44100) if until else 2**45))
    ab=np.fromfile(pcm,dtype='<i2',offset=4*start,count=(stop-start)*2).reshape(-1,2)
    mono=(ab.astype('f').mean(axis=1)/32768.)
    print('VCMI SDL2   44100 Hz s16 LE stereo    from %.3f through %.3f'%(start/44100,stop/44100))
    print('  Time         Normalised   Gain      Length   Own file and SHA-256 prefix')
    # SDL's normal mixer begins each effect at a 1024-sample callback.
    # Coarse search on an 8:1 decimation, then confirm each hit in full.
    down=resample_poly(mono,1,8)
    squares=np.r_[0,np.cumsum(down.astype('d')**2)]
    events=[]
    paths=sorted(folder.rglob('*.wav'))
    assert paths
    for p in paths:
        if unit and p.parent!=folder and p.parent.name!=unit:continue
        sr,x=read(p)
        assert sr==22050 and x.ndim==1
        ref=resample_poly(x.astype('f')/32768.,2,1)
        # Work with a prefix for a loop, in case the movement was cut short.
        active=p.stem=='move'
        sample=ref[:round(.329*44100)] if active else ref
        small=resample_poly(sample,1,8)
        m=len(small)
        corr=fftconvolve(down,small[::-1],mode='valid')
        scale=np.sqrt(np.maximum(0,squares[m:]-squares[:-m])*np.dot(small,small))
        dot=corr/np.maximum(scale,.002)
        hits=find_peaks(dot,height=.38,distance=round(.18*44100/8))[0]
        for j in hits:
            best=0
            for k in range(j*8-10,j*8+11):
                if k<0 or k+len(sample)>len(mono):continue
                piece=mono[k:k+len(sample)]
                coeff=np.dot(sample,piece)
                gain=coeff/np.dot(sample,sample)
                confidence=coeff/(np.linalg.norm(piece)*np.linalg.norm(sample)+1.e-9)
                if confidence>best:
                    best=confidence;at=k;level=gain
            if best<.425 or level<.075:continue
            label=p.relative_to(folder).as_posix()
            events.append(((start+at)/44100,best,level,len(sample)/44100,label,hashlib.sha256(p.read_bytes()).hexdigest()[:16]))
    for row in sorted(events):
        print('%9.4f s   %8.5f   %8.5f   %.4f   %s   %s'%row)
    print('Matched',len(events),'instances,',len(set(x[-2] for x in events)),'of',len(paths),'files in tree')
    return events
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('pcm',type=Path)
    p.add_argument('folder',type=Path)
    p.add_argument('--since',type=float,default=0.)
    p.add_argument('--until',type=float)
    p.add_argument('--unit')
    p.add_argument('--require',nargs='*')
    a=p.parse_args()
    events=matches(a.pcm,a.folder,a.since,a.until,a.unit)
    if a.require:
        missing=set(a.require)-{k[-2]for k in events}
        assert not missing,missing
