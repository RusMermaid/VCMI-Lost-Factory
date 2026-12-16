"""Verify own PCM cues, cadence, reproducibility, overlap and source links."""
from pathlib import Path
import numpy as np
from itertools import product
import sys,json,wave,hashlib
from scipy.signal import resample_poly
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'sprites'))
from foley import TAKES,WAVES,EXTRA,VALVES,SR,Workshop

def load_wav(path,up):
    with wave.open(str(path),'rb')as f:
        assert (f.getframerate(),f.getsampwidth(),f.getnchannels())==(SR,2,1)
        assert f.getcomptype()=='NONE' and f.getnframes()==round(SR*TAKES[path.stem][0])
        x=np.frombuffer(f.readframes(f.getnframes()),'<i2')
    scene=Workshop(path.stem,up)
    assert np.array_equal(x,scene.render()),'non-reproducible '+str(path)
    f=x.astype('f')/32768
    db=20*np.log10(f.std())
    assert abs(db-TAKES[path.stem][1])<.13
    assert max(abs(f[0]),abs(f[-1]))<.001
    assert abs(f.mean())<.0001
    assert np.max(abs(f))<=TAKES[path.stem][2]+.0001
    if path.stem in ('stride','move'):
        assert abs(f[round(len(f)/2)])<.001
        hits=[q[0]for q in scene.trace if q[1].startswith('load')]
        assert np.allclose(hits,np.array([2,7,12,17])*TAKES[path.stem][0]/20.,atol=.00005)
    if path.stem in ('attack','cast','trap','spit'):
        assert any('slime' in k for t,k in scene.trace)==(not up)
        assert any('compound' in k for t,k in scene.trace)==bool(up)
    return resample_poly(f,2,1)
def overlap(x,y,sec):
    start=round(2*SR*sec)
    n=min(len(y),len(x)-start)
    out=max(abs(x).max(),abs(y).max())
    if n>0:out=max(out,np.max(np.abs(x[start:start+n]+y[:n])))
    return out
def main(content,screen):
    cfg=content/'config'/'devourer'
    actors=json.loads((cfg/'creatures.json').read_text())
    spells=json.loads((cfg/'valve.json').read_text())
    here=content/'Sounds'/'devourer'
    m=[]
    hashes=set()
    for i,slug in enumerate(['devourer','copperjaw']):
        u={}
        actor=actors['hota.factory:'+['hotaDreadnought','hotaJuggernaut'][i]]
        for k in WAVES:
            path=here/slug/(k+'.wav')
            assert actor['sound'][k]==str(path.relative_to(content/'Sounds'))
            u[k]=load_wav(path,i)
            hashes.add(hashlib.sha256(path.read_bytes()).digest())
        assert actor['sound']['shoot']==actor['sound']['cast']
        for k in EXTRA:
            path=screen/slug/(k+'.wav')
            load_wav(path,i)
            hashes.add(hashlib.sha256(path.read_bytes()).digest())
        m.append(u)
    for k,key in VALVES.items():
        path=here/(k+'.wav')
        assert spells[key]['sounds']['cast']==str(path.relative_to(content/'Sounds'))
        cue=load_wav(path,False)
        hashes.add(hashlib.sha256(path.read_bytes()).digest())
        for u in m:u[k]=cue
    assert len(hashes)==24
    print('PASS 18 distinct linked PCM cues plus 6 distinct film takes reproducible from seed')
    print('PASS 22050 Hz mono 16-bit. No clipped samples. Four paired landings. Unit-specific cues checked.')
    for a,b,lo,hi in [('attack','defend',0.,.55),('attack','wince',0.,.55),('attack','killed',.225,.551),('cast','release',0.,1.43),('cast','latch',0.,1.43),('startMoving','move',.412,.501),('move','endMoving',.324,.79)]:
        peak=max(overlap(x[a],y[b],z)for x,y in product(m,repeat=2)for z in np.arange(lo,hi+.001,.001))
        default=peak*112/128
        print('PASS'if peak<1 else 'FAIL',a,b,'max @100',round(float(peak),5),'@88',round(float(default),5),'44.1 kHz, offsets ms',round(1000*lo),round(1000*hi))
        assert peak<1
if __name__=='__main__':main(*map(Path,sys.argv[1:]))
