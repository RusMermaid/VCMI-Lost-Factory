"""Original stereo foley for the two-shot Steam Works film only.

The two 4.5-second deliveries make one circuit of the chain. The unloaded
treads pass back under the ramp. Impact times follow elevator.py's analytic
drive, the six separate plunger curves, the comb and the cabinet shutters.
Two takes are performed with fresh excitation, keeping the seam continuous.
No game recording or external sample input. Use the clock in elevator.py
when re-timing either model.
"""
import json,sys,math,hashlib,wave,argparse
from pathlib import Path
import numpy as np
from scipy.signal import resample_poly,sosfilt,butter
from scipy.ndimage import maximum_filter1d,uniform_filter1d
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'sprites'))
from foley import Workshop,SR,band
PERIOD=4.5
N=round(SR*PERIOD)*2
TANGENT=7.+math.atan2(.717,.926)*2/math.pi
OUT=48000

class Shop(Workshop):
    def __init__(self,gilt):
        super().__init__('move',gilt)
        self.rng=np.random.default_rng(829645+873*int(gilt))
        self.uniform=self.rng.uniform
        self.pitch=.849 if gilt else .979
        self.frames=N
        self.x=np.zeros(N+SR*2)
        self.gain=.932 if gilt else 1.
    def expose(self,off):
        # A marked step takes half a second to pass between two stations.
        U=self.uniform
        offset=.011 if self.gilt else 0.
        def at(x):return off+x+offset
        for step in range(9):
            pos=at(step*.5)
            self.note(pos,'Escalator lug %02d'%(step+1))
            a=U(.083,.134)*(1.+.175*math.cos(math.pi*step/2))
            self.ring(pos,135,a,.072,'body',.152)
            self.drum(pos+.006,.479*a,81,.061)
            self.ring(pos+.011,657,a*.522,.029,'bolt')
            self.ring(pos+.068,212,a*.337,.086,'rod')
            self.air(pos+.037,.153,1080,4680,.103*a,.09,.047)
            # Second chain slightly leads the rear return roller.
            self.pin(pos+.249,.277*a)
            self.ring(pos+.273,143,a*.374,.042,'body')
            self.rasp(pos+.118,.251,.117*a)
        # Clear the previous workpiece. Inside the overhang a rack indexes
        # by a third of a turn before the next lantern reaches the upper comb.
        self.note(at(.07425),'Index pinion starts')
        self.rasp(at(.077),1.856,.051)
        self.air(at(.099),1.733,276,737,.027,.257,.314)
        for j in range(10):
            stamp=at(.07425+1.866*math.acos(1-2*(j+.5)/10)/math.pi)
            self.ring(stamp,867,.049,.047,'rod')
            self.ring(stamp+.017,111,.063,.051,'plate')
        self.note(at(.3855),'Drawer opens')
        self.piston(at(.3855),.594,.12)
        self.ring(at(.976),286,.123,.12,'plate')
        self.pin(at(.987),.069)
        self.drum(at(1.941),.136,93.,.148)
        self.ring(at(1.956),301,.14,.12,'rod')
        self.note(at(1.941),'Rack seats')
        # Laterally opposed valve pairs have a small offset on their cams.
        for j in range(3):
            for side in (-1,1):
                point=(.5+j/3.-side*.283/(2.*math.pi))%1.
                stamp=at(point*PERIOD)
                self.note(stamp,'Expansion %d %s'%(j+1,'port' if side<0 else 'starboard'))
                self.piston(stamp-.341,.363,.135,False)
                self.ring(stamp,152,.149,.086,'plate',.1)
                self.steam(stamp+.009,.315,.067)
                self.drum(stamp+.005,.082,65,.116)
        for i in range(2):
            stroke=at(PERIOD*(.25+.5*i))
            self.note(stroke,'Winding engine dead centre')
            self.drum(stroke,.154,57,.137)
            self.ring(stroke+.007,123,.181,.174,'rod',.32)
            self.piston(stroke+.051,.489,.08,i==1)
        self.note(at(1.125),'Relief horn')
        self.air(at(1.125),2.936,364,1653,.084,.301,.23,.26)
        self.air(at(1.125),2.712,1632,5744,.052,.247,.252,.41)
        self.air(at(1.278),2.380,3013,8721,.028,.236,.118,.61)
        # Rolling door and a sliding pair of covers. The cargo remains
        # suspended between the two clicks of the retaining detent.
        self.note(at(2.496),'Drawer returns')
        self.piston(at(2.496),.848,.091,False)
        self.note(at(2.6319),'Storage shutters open')
        self.ring(at(2.632),364,.173,.061,'bolt')
        self.rasp(at(2.647),.59,.087,True)
        self.ring(at(3.23355),129,.174,.084,'body')
        self.pin(at(3.26),.092)
        self.drum(at(3.3435),.143,72,.078)
        seat=at(TANGENT*.5)
        self.note(seat,'Carrier meets the stripping comb')
        self.ring(seat,540,.105,.181,'rod')
        self.ring(seat+.018,1339,.067,.126,'rod')
        self.ring(seat+.061,617,.087,.106,'plate')
        self.rasp(seat+.01,.338,.138)
        capture=at(8.159*.5)
        self.note(capture,'Lantern seated inside')
        self.pin(capture,.138)
        self.ring(capture+.009,1030,.071,.136,'rod')
        self.ring(capture+.044,497,.099,.129,'plate')
        self.piston(at(4.075),.349,.177)
        self.rasp(at(4.084),.31,.111)
        last=at(4.42305)
        self.note(last,'Shutters strike the stops')
        self.drum(last,.183,79,.137)
        self.ring(last+.014,189,.169,.138,'plate')
        self.ring(last+.021,671,.133,.079,'bolt')
        self.pin(last+.038,.12)
    def render(self):
        for off in (0.,PERIOD):self.expose(off)
        # Fold every ringing tail, including the final quiet catches.
        mix=self.x[:N].copy();mix[:len(self.x)-N]+=self.x[N:]
        rng=self.rng
        time=np.arange(N)/SR
        # Continuous drive under the contacts. Exact integer cycles per
        # loop, small frequency variation from the eccentric.
        for freq,g in [(48,.027),(71,.024),(108,.018),(195,.013),(353,.007)]:
            cycles=round(freq*self.pitch*9)
            theta=2*math.pi*time/4.5
            mix+=g*np.sin(cycles*theta*.5+.672*np.sin(theta+.29)+rng.uniform(0.,6.28))*(.971+.263*np.cos(2*theta))
        white=rng.standard_normal(N)
        for low,hi,scale in ((35,263,.023),(530,1327,.012),(1859,3786,.006)):
            q=band(np.tile(white,2),low,hi)[-N:]
            mix+=q*(scale/q.std())
        return mix*self.gain

def score(folder):
    folder.mkdir(parents=True,exist_ok=True)
    report={}
    rooms=[]
    for j,n in enumerate(('Gantry','Gantry-Up')):
        shop=Shop(j==1)
        dry=shop.render()
        report[n]=sorted(shop.trace)
        # Both rooms contribute to both ears. Very short decorrelated
        # first reflections and the damped rear of the stone assembly hall.
        rng=shop.rng
        wet=[]
        low=band(np.concatenate((dry,dry)),104,4157)[-N:]
        for ear in (0,1):
            other=ear!=j
            main=np.roll(dry,6 if other else 0)*(.501 if other else .906)
            for k in range(38):
                delay=.0076+.267*(k/37.)**1.61+rng.uniform(-.0011,.0011)
                gain=rng.uniform(.012,.092)*math.exp(-delay*11.)*(-1)**(k+ear)
                main+=gain*np.roll(low,round(SR*delay))
            wet.append(main)
        rooms.append(np.stack(wet,axis=-1))
    mix=sum(rooms)
    sos=butter(3,[35,9340],fs=SR,btype='bandpass',output='sos')
    mix=sosfilt(sos,np.tile(mix,(2,1)),axis=0)[-N:]
    level=uniform_filter1d(np.mean(mix**2,axis=1),round(.174*SR),mode='wrap')
    gain=np.clip((np.mean(level)/np.maximum(level,1.e-8))**.186,.65,1.633)
    mix*=gain[:,None]
    mix/=np.sqrt(np.mean(mix**2))/.142
    cap=maximum_filter1d(np.max(abs(mix),axis=1),int(.014*SR),mode='wrap')
    mix*=np.minimum(1.,.839/uniform_filter1d(cap,int(.009*SR),mode='wrap'))[:,None]
    mix=resample_poly(mix,320,147,axis=0,padtype='wrap')
    assert mix.shape==(OUT*9,2)
    peak=abs(resample_poly(mix,4,1,axis=0,padtype='wrap')).max()
    mix*=min(1.,.833/peak)
    f=folder/'Steam-Works.wav'
    pcm=np.int16(np.rint(mix*32767.))
    with wave.open(str(f),'wb') as out:
        out.setparams((2,2,OUT,len(pcm),'NONE','NONE'))
        out.writeframes(pcm.astype('<i2').tobytes())
    decibel=lambda v:round(float(20*np.log10(np.maximum(v,1.e-9))),3)
    db=decibel(np.sqrt(np.mean(mix**2)))
    corr=np.corrcoef(mix.T)[0,1]
    steps=abs(mix-np.roll(mix,1,axis=0))
    seam=float(steps[0].max())
    assert seam<np.quantile(steps,.9999) and .17<corr<.972
    assert -23<db<-15
    report['master']=dict(seconds=len(pcm)/OUT,frequency=OUT,channels=2,bitDepth=16,
                           rms=db,peak=decibel(abs(mix).max()),truePeak=decibel(min(.833,peak)),
                           correlation=round(float(corr),5),cutStep=round(seam,6),
                           sha256=hashlib.sha256(f.read_bytes()).hexdigest())
    (folder/'Steam-Works-Sound.json').write_text(json.dumps(report,indent=1)+'\n')
    print('PASS',report['master'],flush=True)
if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('folder',type=Path)
    score(**vars(parser.parse_args()))
