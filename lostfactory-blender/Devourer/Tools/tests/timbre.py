"""Duration and level summaries for workshop cues. Does not export source sound."""
from pathlib import Path
import numpy as np
import subprocess,wave,sys
def get(path):
    if path.name.startswith(('DRED','HAUT','AUT')):
        content=subprocess.check_output(['ffmpeg','-nostdin','-v','error','-i',str(path),'-ac','1','-ar','22050','-f','s16le','-'])
    else:
        with wave.open(str(path),'rb') as f:
            assert f.getframerate()==22050 and f.getsampwidth()==2 and f.getnchannels()==1
            content=f.readframes(f.getnframes())
    return np.frombuffer(content,'<i2').astype('f')/32768
def audit(path):
    a=get(path)
    samples=len(a)
    seconds=samples/22050
    db=lambda x:20*np.log10(max(1.e-6,x))
    energy=np.abs(np.fft.rfft(a))**2
    freqs=np.fft.rfftfreq(samples,1/22050)
    cutoff=np.searchsorted(np.cumsum(energy),np.asarray([.25,.5,.75,.90])*energy.sum())
    edges=np.r_[0,np.diff(np.signbit(a)).sum()]
    win=441
    chunk=a[:samples//win*win].reshape(-1,win)
    impact=np.argmax(np.std(chunk,axis=1))*.02
    print('%14s %5.3f %5.2f %5.2f %4.2f'%(path.stem,seconds,db(a.std()),db(np.abs(a).max()),impact),*[round(k) for k in freqs[cutoff]])
    if not path.name.startswith('DRED'):
        assert np.isfinite(a).all() and np.count_nonzero(np.abs(a)>=.999)==0
        assert abs(a.mean())<.008
        assert abs(a[0])<.001 and abs(a[-1])<.001
        assert -27.1<db(a.std())<-10.
if __name__=='__main__':
    print('           Cue   Sec   RMS  Peak  At   Hz quartiles and 90%')
    for src in sys.argv[1:]:
        for wav in sorted(Path(src).glob('*.wav')):audit(wav)
