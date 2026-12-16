"""Listen for own 7B samples in two private VCMI Hotseat recordings.

The default windows describe one captured 44.1 kHz 16-bit LE stereo stream,
with both battles in sequence. To test a new recording, choose three windows
in seconds. In each battle move, devour, release, defend, take a hit, retaliate
and die. The first window is a menu or other interval with no 7B sounds.
Only measurements and hashes go into the JSON report.
"""
from pathlib import Path
import argparse,json,hashlib
from pcm_match import matches

def sha(f):
    with f.open('rb')as inp:
        digest=hashlib.sha256()
        while chunk:=inp.read(1024*512):digest.update(chunk)
    return digest.hexdigest()

def measure(wav,folder,intervals):
    sources={v.relative_to(folder).as_posix():sha(v)for v in sorted(folder.rglob('*.wav'))}
    assert len(sources)==len(set(sources.values()))==18
    size=wav.stat().st_size
    assert size%4==0
    result=dict(pcm_sha256=sha(wav),stereo_frames=size//4,rate_hz=44100,
        wave_sha256=sources,correlation_threshold=.425,gain_threshold=.075,
        move_prefix_seconds=.329,windows={})
    for role,window in intervals:
        begin,end=window
        assert end>begin>=0 and end*44100<=size//4
        found=sorted(matches(wav,folder,begin,end,None))
        window=dict(seconds=[begin,end],searched=len(sources),samples=[])
        result['windows'][role]=window
        if role=='control':
            assert not found,('unexpected cues in control',found)
            continue
        expected={k for k in sources if '/'not in k or k.startswith(role+'/')}
        heard={row[4]for row in found}
        assert expected==heard,(role,'missing',expected-heard,'unexpected',heard-expected)
        assert len(heard)==10
        for t,corr,level,sec,label,prefix in found:
            assert sources[label].startswith(prefix)
            row=dict(at_frame=round(t*44100),seconds=round(t,6),cue=label,
                     samples=round(sec*44100),correlation=round(float(corr),6),gain=round(float(level),6))
            window['samples'].append(row)
        casts=[t for t,c,l,s,k,p in found if k==role+'/cast.wav']
        replies=[(t,k)for t,c,l,s,k,p in found if '/'not in k]
        assert len(casts)==len(replies)>=2
        assert [key for _,key in replies[:2]]==['latch.wav','release.wav']
        delta=[round((r[0]-c)*1000,2) for r,c in zip(replies,casts)]
        assert all(0<d<2000 for d in delta)
        window.update(distinct=len(heard),cast_to_effect_ms=delta)
    return result
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    for k in ('pcm','folder','report'):p.add_argument(k,type=Path)
    for key,window in [('control',(1,41)),('copperjaw',(45,164)),('devourer',(216,336))]:
        p.add_argument('--'+key,nargs=2,type=float,default=window)
    args=p.parse_args()
    obj=measure(args.pcm,args.folder,[(unit,getattr(args,unit))for unit in ['control','copperjaw','devourer']])
    with args.report.open('x')as f:json.dump(obj,f,indent=2);f.write('\n')
    print('PASS 18 distinct samples, both forms, no opposite-form detections or false matches in control')
