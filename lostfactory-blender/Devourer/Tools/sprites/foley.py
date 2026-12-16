"""Devourer workshop recording bench.

No sample input. Excite metal modes, granular contacts, air jets and chambers
at the contact times of this pair. One movement loop covers two hexes at
VCMI 1.8 battle speed factor 2. A different game speed changes visuals only.

python foley.py path/to/devourer/Content [--screen dir]
The optional screen folder holds the two film-only cues per form and a
separate walking take aligned with the Blender clock.
"""
from pathlib import Path
import math, json, wave, argparse
import numpy as np
from scipy.signal import butter, sosfilt, lfilter, iirpeak, fftconvolve, resample_poly
from scipy.ndimage import uniform_filter1d, maximum_filter1d

SR=22050
# Duration, integrated level in dB RMS, individual peak limit.
# Leave room for two things at once. In particular, closing the mouth
# over a defending stack should still leave the latter's shield audible.
TAKES={'startMoving':(.463,-17.5,.57),'move':(.775,-14.5,.657),
       'endMoving':(.516,-16.3,.539),'attack':(.938,-14.1,.590),
       'defend':(.651,-16.9,.406),'wince':(.520,-16.2,.405),
       'killed':(1.528,-13.6,.608),'cast':(1.637,-16.6,.533),
       'latch':(.707,-18.0,.461),'release':(.752,-17.0,.461),
       'trap':(1.271,-14.3,.659),'spit':(1.073,-15.0,.605),
       'stride':(20/15,-14.2,.647)}
WAVES=list(TAKES)[:8]
EXTRA=['trap','spit','stride']
VALVES={'latch':'devouringBite','release':'reliefValve'}
def band(x,lo,hi):
    return sosfilt(butter(2,[lo,hi],btype='bandpass',fs=SR,output='sos'),x)

def envelope(t,rise,hold,fall):
    return (np.sin(.5*np.pi*np.clip(t/rise,0,1))**2 *
            np.cos(.5*np.pi*np.clip((t-hold-rise)/fall,0,1))**2)

class Workshop:
    def __init__(self,slug,gilt):
        self.rng=np.random.default_rng(108731+955*list(TAKES).index(slug)+int(gilt))
        self.uniform=self.rng.uniform
        self.slug=slug
        self.gilt=gilt
        self.pitch=.871 if gilt else 1.
        self.dur,self.db,self.limit=TAKES[slug]
        self.loop=slug in ('move','stride')
        # Render the whole ring-out after the period, then fold it around.
        self.frames=round(self.dur*SR)
        self.x=np.zeros(self.frames+round(.68*SR))
        self.trace=[]

    def section(self,at,length):
        i=round(at*SR)
        assert i>=0
        out=self.x[i:i+round(length*SR)]
        return out,np.arange(len(out))/SR

    def note(self,at,label):
        self.trace.append((round(at,5),label))

    def air(self,at,span,lo,hi,a,rise=.08,hold=.04,flutter=.26):
        """Short steam releases, air turbulence, ground and iron transients."""
        dst,t=self.section(at,span)
        if not len(dst):return
        n=self.rng.standard_normal(len(dst)+512)
        src=band(n,lo,hi)[512:]
        grain=np.interp(t,np.linspace(0,span,max(3,int(span*94))),
                        self.rng.uniform(1-flutter,1+flutter,max(3,int(span*94))))
        env=envelope(t,span*rise,span*hold,span*(1-rise-hold))
        dst+=a*src*grain*env/max(src.std(),1.e-6)

    def ring(self,at,root,amp,tail,kind='plate',bend=0.,pitch=None):
        """An impact excites inharmonic modes. Contact pressure decays quickly."""
        dst,t=self.section(at,min(.65,tail*4.86))
        if not len(dst):return
        modes={'plate':[1.,1.576,1.928,2.297,3.126,3.61,5.975,6.926],
               'rod':[1.,2.747,5.397,8.925,13.412],
               'body':[1.,1.184,1.725,2.173,2.598],
               'bolt':[1.,2.219,2.511,4.291,6.708,8.512]}
        clr=self.pitch if pitch is None else pitch
        fundamental=root*clr*self.uniform(.98,1.018)
        progress=t+bend*.027*(1-np.exp(-t/.027))
        strike=np.minimum(t/.00084,1.)
        for k,r in enumerate(modes[kind]):
            hz=fundamental*r*self.uniform(.989,1.011)
            if hz>9000:break
            env=strike*np.exp(-t*(1+.249*k)/tail)
            dst+=amp*env*np.sin(2*np.pi*hz*progress+self.uniform(-np.pi,np.pi))/(1+.341*k)

    def drum(self,at,a,body=67.,tail=.123):
        """A low shove into the ground, with the rumble of a sprung frame."""
        self.air(at,tail*2.35,31,body*1.58,.614*a,.043,.045,.30)
        self.air(at+.002,tail*1.34,body*1.65,443,.37*a,.04,.013,.26)
        self.ring(at,body,.79*a,tail,'body',.648)
        self.ring(at+.014,body*1.29,.447*a,tail*.954,'plate',.081)
        dst,t=self.section(at,tail*3)
        f=body*self.pitch*.809
        dst+=a*1.193*np.sin(2*np.pi*f*(t+.0143*(1-np.exp(-t/.016))))*np.exp(-t/tail)*np.tanh(410*t)

    def rasp(self,at,span,a,down=False):
        """Friction drives a short cluster of metal resonances.
        Stick/slip timing follows the speed of the piston rather than a tone."""
        dst,t=self.section(at,span)
        if not len(dst):return
        vel=t/span
        if down: vel=1.-vel
        impulses=np.zeros(len(t))
        j=0
        while j<len(t):
            impulses[j]=self.uniform(.06,1.3)*(1 if self.uniform()<.5 else -1)
            j+=max(1,int(SR*self.uniform(.28,1.9)/(115+889*vel[j])))
        response=0.
        for f,q,l in [(323,5.,1.),(726,13.,.774),(1531,7.7,.555),(2593,14.,.331),(4009,25.,.19)]:
            sig=lfilter(*iirpeak(f*self.pitch,q,fs=SR),impulses)
            response+=l*sig/max(1.e-5,sig.std())
        dst+=a*response*envelope(t,span*.281,span*.22,span*.499)
        self.air(at,span,925,6072,.564*a,.312,.061,.53)


    def grit(self,at,a,span=.156,count=35):
        """Sparse ejecta over a thicker, slower bed of crushed grit."""
        self.air(at,span*.88,298,1406,.218*a,.123,.114)
        for j in range(count):
            u=self.uniform()**2
            h=self.uniform(819,4327)
            f=(1.-u)**1.2
            level=a*self.uniform(.096,.42)*f
            dst,t=self.section(at+u*span,.037)
            freq=h*(t+.00197*(1-np.exp(-t/.0023)))
            dst+=level*np.sin(2*np.pi*freq)*np.exp(-t*377)*np.tanh(4800*t)

    def pin(self,at,a):
        self.ring(at,499,a*.656,.041,'bolt')
        self.ring(at+.011,809,a*.33,.064,'rod')
        self.ring(at+.017,243,a*.52,.034)
        self.air(at,.056,410,6020,.455*a,.035)
        if self.gilt:
            self.ring(at+.002,277,a*.52,.072)
            self.air(at+.002,.059,1504,8539,.19*a)

    def steam(self,at,span,a,pulse=False):
        self.air(at,span,187,789,a*.366,.155,.16,.51)
        self.air(at,span*.91,1275,4705,a*.441,.078,.115,.41)
        self.air(at,span*.764,3210,8573,a*.302,.104,.083)
        if pulse:
            for j in range(3):
                off=at+span*(.07+j*.246)
                self.air(off,span*.307,237,1823,a*(.714-.141*j),.063,.11,.32)
                self.ring(off,113,a*(.267-.057*j),.064,'body',.444)

    def piston(self,at,span,a,out=True):
        """Cylinder pressure follows the stroke. Low resonances drift down
        as the enclosed space opens. The upgraded unit has a compound return."""
        self.rasp(at,span,.129*a,not out)
        self.air(at+.013,span*.94,68,263,.476*a,.276,.073,.28)
        self.air(at,span*.79,604,2810,.219*a,.232,.18)
        dst,t=self.section(at,span)
        if len(t):
            r=t/span
            f=1-r if out else r
            env=envelope(t,span*.207,span*.157,span*.636)
            x=(59.+81.*f**1.4)*self.pitch
            # Perturb the resonance with the clatter of a worn guide.
            x*=1.+.037*np.cos(2*np.pi*38.*t)+.017*np.sin(2*np.pi*33*t+.72)
            phase=2*np.pi*np.cumsum(x)/SR
            dst+=a*env*(.547*np.sin(phase)+.194*np.sin(2.093*phase+1.6)+.13*np.sin(3.887*phase))
        if self.gilt:
            self.ring(at+.206*span,131,.447*a,span*.163,'body',.186)
            self.ring(at+.438*span,166,.38*a,span*.165,'plate',.213)
            self.air(at+.464*span,.48*span,81,463,.352*a,.219)
            self.air(at+.591*span,.381*span,871,3779,.267*a,.082)
        else:
            self.air(at+.158*span,.364*span,293,3660,.196*a,.377)
            self.ring(at+.64*span,224,.181*a,.052,'bolt',-.059)

    def ooze(self,at,span,a):
        """Air pockets squeezed through viscous material. Used on the
        unupgraded machine only, separate from the common valve effects."""
        assert not self.gilt and self.slug not in VALVES
        self.note(at,'slime de-aeration')
        self.air(at,span*.94,107,455,.433*a,.222,.227,.51)
        self.air(at+.009,span*.889,395,1921,.202*a,.131,.108,.82)
        for j in range(29):
            u=self.uniform()**1.29
            delta=at+span*u*.792
            base=self.uniform(145.,543.)*(1+u*.88)
            tau=self.uniform(.009,.044)*(1.56-u*.616)
            dst,t=self.section(delta,tau*3.1)
            phase=2*np.pi*base*(t-.00634*(1-np.exp(-t/.0091)))
            env=np.tanh(t*791)*np.exp(-t/tau)
            dst+=a*self.uniform(.092,.461)*env*(np.sin(phase)+.21*np.sin(2.053*phase))*(1.-u*.49)

        # Last two large bubbles pass the non-return valve after the bite.
        for when,freq in [(.607,161.),(.849,197.)]:
            n=at+span*when
            dst,t=self.section(n,.139)
            v=np.sin(2*np.pi*freq*(t-.0283*(1-np.exp(-t/.0362))))
            dst+=a*.943*envelope(t,.006,.003,.13)*np.tanh(1.42*v)
            self.air(n,.084,324,1110,.384*a,.12,.17,.59)
            self.air(n+.011,.061,1526,3128,.195*a,.109,.021,.77)

    def whistle(self,at,span,a):
        # A narrow, wheezy steam leak oscillating in the slotted sleeve.
        # The pitch drifts as the governor unloads. No sustained musical note.
        assert self.gilt
        dst,t=self.section(at,span)
        if not len(dst):return
        r=t/span
        slow=self.rng.standard_normal(len(t))
        wobble=band(slow,5,39)
        wobble*=.017/(np.std(wobble)+1.e-7)
        pitch=self.uniform(651,697)*(1.+.139*np.sin(3.627*r)-.21*r+wobble)
        angle=2*np.pi*np.cumsum(pitch)/SR
        src=(.703*np.sin(angle)+.307*np.sin(2.046*angle)+.133*np.sin(3.062*angle))
        dst+=a*src*envelope(t,span*.227,span*.089,span*.684)*(1+9*wobble)
        self.air(at,span,491,1185,.642*a,.318,.107)
        self.air(at,span,2656,4581,.353*a,.231,.083)

    def governor(self,at,span,a):
        assert self.gilt
        self.note(at,'compound steam branch')
        for q,b in [(.0,.84),(.186,1.),(.436,.72),(.649,.448)]:
            v=at+q*span
            self.ring(v,152,b*a*.473,.079,'plate',.09)
            self.air(v,.297*span,95,555,.67*b*a,.107,.116,.33)
            self.air(v,.345*span,1369,5741,.231*b*a,.142)
            self.pin(v+.019,b*a*.218)
        self.steam(at+.315*span,.685*span,.328*a)
        self.whistle(at+.309*span,.751*span,.459*a)

    def shoe(self,at,a,right=False):
        self.note(at,'load left'if not right else 'load right')
        self.drum(at,a,65 if self.gilt else 76,.117 if self.gilt else .106)
        # Each pair has a heavier front pad and a smaller follower.
        self.ring(at+.001,161 if right else 145,.731*a,.113)
        self.ring(at+.004,231 if self.gilt else 348,.31*a,.153,'rod')
        self.grit(at+.007,.832*a)
        self.pin(at+.008,.683*a)
        self.ring(at+.019,97,.437*a,.061,'plate',.225)
        self.ring(at+.033,431 if right else 516,.348*a,.087,'bolt')
        self.air(at+.017,.111,1250,4866,.166*a,.051)
        self.pin(at+.089,.19*a)
        if self.gilt:self.ring(at+.006,376,.348*a,.166,'bolt')
        else:self.pin(at+.112,.186*a)

    def bite(self,at,a,primary=True):
        self.note(at,'bite' if primary else 'chew')
        self.drum(at,a*(1.12 if primary else .887),65 if primary else 89,.169 if primary else .091)
        self.ring(at+.001,139,.978*a,.118,'plate',.098)
        self.ring(at+.003,361,.589*a,.104,'plate')
        self.air(at,.146,711,5431,.462*a,.063,.029,.245)
        self.grit(at+.009,.55*a,count=19)
        for j in range(9 if primary else 5):
            u=self.uniform(0.,.042)
            self.ring(at+.003+u,self.uniform(669,1918),a*self.uniform(.137,.298),self.uniform(.039,.099),'rod')
        self.ring(at+.039,167,.703*a,.186,'body',.153)
        self.pin(at+.061,.494*a)
        if self.gilt:
            self.ring(at+.024,466,.32*a,.183,'rod',-.047)
            self.ring(at+.071,217,.339*a,.063,'plate')
        else:
            self.ring(at+.063,688,.27*a,.09,'bolt')


    def score(self):
        slug=self.slug
        alternate=self.governor if self.gilt else self.ooze
        if slug=='startMoving':
            self.pin(.006,.87)
            self.piston(.011,.337,1.22,False)
            self.steam(.047,.368,.638,self.gilt)
            if self.gilt:self.whistle(.021,.291,.374)
            self.ring(.181,131,.632,.149,'plate',.11)
            self.ring(.257,421,.364,.088,'rod')
            self.pin(.302,.411)
            self.rasp(.218,.192,.086)
        elif slug in ('move','stride'):
            # Dual diagonal landing on 57, 62, 67, 72. At the native 10
            # poses per two hexes, odd contacts fall between two cels.
            period=self.dur/4
            for i,b in enumerate([1.,.817,1.052,.849]):
                base=period*(i+.4)
                self.shoe(base,b,i%2)
                self.piston(period*i,period*.674,.668*b,not i%2)
                self.air(base+.032,period*.749,59,162,.284*b,.216,.164)
                if self.gilt:
                    self.steam(base+.076,period*.777,.296*b)
                else:
                    self.rasp(base+.076,period*.617,.093*b,True)
                    self.pin(base+.121,.147*b)
            self.steam(period*.233,period*2.479,.204)
            self.steam(period*2.163,period*1.782,.20)
            if self.gilt:
                self.whistle(period*.549,period*1.13,.124)
                self.whistle(period*2.587,period*.79,.171)
        elif slug=='endMoving':
            self.drum(.006,.835,70,.143)
            self.ring(.018,173,.524,.116)
            self.pin(.062,.728)
            self.piston(.045,.296,.748)
            self.shoe(.205,.782)
            self.steam(.185,.326,.587)
            if self.gilt:self.whistle(.167,.241,.453)
            self.pin(.322,.29)
        elif slug in ('attack','trap'):
            # The film holds the pressure stroke. In a normal melee the
            # short chew follows the initial strike on the same action.
            k=1. if slug=='attack' else 1.81
            snap=.346*k
            chew=.495*k
            self.pin(.004,.446)
            self.piston(.01,snap*.917,1.638,False)
            self.steam(snap*.328,snap*.724,.794)
            self.rasp(snap*.496,snap*.446,.241)
            self.shoe(snap*.799,.527,True)
            self.bite(snap,1.193)
            self.bite(chew,.739,False)
            alternate(snap+.057,.363*k,.969 if slug=='attack' else 1.245)
            self.piston(chew+.024,.267,.886)
            self.steam(chew+.083,.367,.481)
            self.pin(chew+.149,.512)
            self.ring(chew+.234,278,.141,.131,'rod')
            self.drum(chew+.165,.477,84,.091)
        elif slug=='defend':
            self.pin(.006,.518)
            self.rasp(.01,.141,.297)
            self.piston(.008,.193,1.01,False)
            self.drum(.117,.879,83,.162)
            self.ring(.131,159,.773,.168)
            self.ring(.141,421,.763,.132,'bolt')
            self.ring(.155,723,.371,.12,'rod')
            self.pin(.172,.489)
            self.steam(.186,.353,.671)
            self.pin(.346,.434)
            self.piston(.283,.211,.594)
            self.ring(.388,112,.427,.08)
        elif slug=='wince':
            self.air(.002,.153,1109,7229,.953,.064,.148)
            self.air(.011,.301,1644,5119,.712,.073,.167,.379)
            self.ring(.005,236,.567,.117,'plate',-.05)
            self.ring(.006,633,.916,.137,'rod',-.012)
            self.ring(.012,1149,.694,.115,'bolt')
            self.ring(.051,442,.342,.166,'plate')
            self.ring(.022,93,.701,.127,'body',.332)
            self.rasp(.032,.174,.298)
            self.pin(.139,.452)
            self.steam(.152,.338,.404)
            self.pin(.294,.238)
        elif slug=='killed':
            # Front legs fold first. The second ground contact is the
            # housing bottoming out after a small suspension rebound.
            self.drum(.009,1.141,58,.226)
            self.ring(.022,187,.764,.167)
            self.rasp(.019,.362,.258,True)
            self.piston(.041,.492,1.24)
            self.steam(.016,.719,.797,True)
            for k in range(8):
                self.pin(self.uniform(.048,.489),self.uniform(.24,.541))
            self.drum(.508,2.139,43,.271)
            self.grit(.518,1.767,.412,98)
            self.ring(.541,93,.983,.337,'body',.343)
            self.ring(.551,163,.634,.296,'plate')
            self.ring(.581,244,.614,.261,'rod')
            self.air(.535,.859,29,73,1.227,.14,.223,.43)
            self.air(.612,.811,127,1628,.431,.057,.147,.36)
            self.drum(.876,1.173,47,.242)
            self.grit(.898,1.214,.357,77)
            self.ring(.891,74,1.013,.217,'body',.238)
            self.steam(.749,.71,.712)
            if self.gilt:self.whistle(.593,.708,.381)
            for i in range(14):
                at=self.uniform(.647,1.361)
                self.ring(at,self.uniform(339,1411),(1.466-at)*.427,.126,'rod')
            self.pin(1.09,.472)
            self.pin(1.286,.151)
        elif slug=='cast':
            # The native creature group is shared between two spells. Their
            # actual hit cues below disambiguate intake from safe release.
            self.pin(.013,.48)
            self.piston(.049,.471,1.072,False)
            self.rasp(.133,.348,.168)
            self.steam(.165,.495,.521)
            self.shoe(.401,.646,True)
            self.bite(.535,.978)
            self.bite(.795,.481,False)
            alternate(.603,.594,.987)
            self.steam(.911,.682,.498)
            self.piston(1.163,.347,.694)
            self.pin(1.326,.296)
            self.ring(1.374,144,.227,.162,'plate')
        elif slug=='latch':
            # These cues also accompany automatic releases outside a
            # regular action. Neither includes slime nor relies on a cast.
            self.note(0.,'receiver closes')
            self.piston(.013,.276,.942,False)
            self.air(.006,.528,55,176,.624,.317,.053)
            self.air(.012,.291,496,2746,.34,.435,.047)
            self.rasp(.058,.214,.114,True)
            self.drum(.224,1.069,78,.211)
            self.ring(.229,238,.825,.132,'plate')
            self.pin(.237,.774)
            self.pin(.298,.547)
            self.ring(.339,124,.458,.173,'body',.201)
        elif slug in ('release','spit'):
            at=.40 if slug=='spit' else .028
            if slug=='spit':
                self.piston(.007,.429,1.124,False)
                self.pin(.266,.421)
                self.drum(.264,.753,87,.118)
                alternate(at-.048,.51,.698)
            self.note(at,'valve opens')
            self.pin(at,.866)
            self.drum(at+.026,1.168,63,.159)
            self.air(at+.031,.381,92,745,.891,.065,.114)
            self.steam(at+.025,.631,1.246)
            self.ring(at+.073,363,.611,.179,'plate',.088)
            self.piston(at+.113,.332,.919)
            self.grit(at+.264,.623)
            self.pin(at+.387,.321)
            self.pin(at+.49,.171)
        else:
            raise ValueError(slug)


    def render(self):
        self.score()
        # Filter DC and alias-prone content before the first reflections.
        x=band(self.x,28,8968)
        dry=x.copy()
        for seconds,atten in [(.0123,.119),(.0317,.097),(.0431,.063),(.0774,.041)]:
            k=round(seconds*SR)
            x[k:]+=dry[:-k]*atten
        time=np.arange(round(SR*.251))/SR
        diffuse=self.rng.standard_normal(len(time))
        diffuse*=np.exp(-time/.062)*np.tanh(time*54)
        diffuse=band(diffuse,136,4997)
        diffuse*=.152/np.linalg.norm(diffuse)
        x+=fftconvolve(dry,diffuse)[:len(x)]
        if self.loop:
            ring=np.arange(len(x))%self.frames
            x=np.bincount(ring,x,minlength=self.frames)
            # Keep two-hex continuity, while allowing an immediate stop at
            # either landing even when only a single hex was traversed.
            i=np.arange(self.frames)
            near=np.minimum(np.minimum(i,self.frames-1-i),abs(i-round(self.frames/2)))
            window=np.sin(.5*np.pi*np.minimum(near/(SR*.00276),1.))**2
        else:
            x=x[:self.frames]
            t=np.arange(self.frames)/SR
            window=envelope(t,.003,self.frames/SR-.059-1/SR,.056)
        x-=x.mean()
        # Level a long decay gently for audibility at native resolution.
        mode='wrap' if self.loop else 'reflect'
        rms=np.sqrt(1.e-6+np.abs(uniform_filter1d(x*x,995,mode=mode)))
        x*=np.minimum(2.523,(.44/(rms+.051))**.557)
        x-=x.mean()
        # Roll off isolated peaks before normalising. Keep true overlap
        # headroom even when the game's volume is turned to 100%.
        target=10**(self.db/20.)
        gain=target/np.std(x)
        for _ in range(16):
            raw=gain*x
            a=np.abs(raw/self.limit)
            y=window*raw/np.power(1+a**4,.25)
            gain*=target/np.std(y)
        y-=np.mean(y)*window/np.mean(window)
        y*=min(1.,self.limit/np.max(np.abs(y)))
        # Guard the interpolated waveform when SDL converts the mono
        # 22.05 kHz file to its 44.1 kHz mix. Short peaks get a few ms
        # of look-ahead and recovery, preserving the remaining decay.
        cap={'startMoving':.443,'move':.531,'endMoving':.443,
             'attack':.491,'defend':.478,'wince':.478,'killed':.49,
             'cast':.496,'latch':.474,'release':.474}.get(self.slug,.79)
        for _ in range(7):
            level=np.abs(resample_poly(y,4,1)).reshape(-1,4).max(1)
            if np.max(level)<=cap:break
            shield=maximum_filter1d(level,115,mode=mode)
            a=np.minimum(.998,cap*.985/np.maximum(shield,1.e-5))
            y*=uniform_filter1d(a,92,mode=mode)
            y-=np.mean(y)*window/np.mean(window)
            y*=min(1.09,target/y.std())
        limit=max(np.max(abs(resample_poly(y,4,1)))/cap,np.max(abs(y))/self.limit)
        y/=max(1.,limit)
        assert np.isfinite(y).all()
        assert abs(20*np.log10(y.std())-self.db)<.12
        if not self.loop:
            assert max(abs(y[0]),abs(y[-1]))<1.e-7
        else:
            assert abs(y[0]-y[-1])<np.quantile(np.abs(np.diff(y)),.997)
        return np.rint(y*32767).astype('<i2')

def save(path,data):
    path.parent.mkdir(parents=True,exist_ok=True)
    with wave.open(str(path),'wb')as f:
        f.setparams((1,2,SR,len(data),'NONE','PCM'))
        f.writeframes(data.tobytes())

def export(content,screen):
    cfg=content/'config'/'devourer'
    actors=json.loads((cfg/'creatures.json').read_text())
    valves=json.loads((cfg/'valve.json').read_text())
    log={}
    def take(name,gilt,path,tag):
        bench=Workshop(name,gilt)
        samples=bench.render()
        save(path,samples)
        log[tag]={'duration':round(len(samples)/SR,5),
                  'events':sorted(bench.trace),'rate':SR,'samples':len(samples)}
        print(tag,round(len(samples)/SR,4),'s',flush=True)
    for i,slug in enumerate(['devourer','copperjaw']):
        links={}
        for name in WAVES:
            links[name]='devourer/'+slug+'/'+name+'.wav'
            take(name,i,content/'Sounds'/links[name],slug+'/'+name)
        links['shoot']=links['cast']
        actors['hota.factory:'+['hotaDreadnought','hotaJuggernaut'][i]]['sound']=links
        if screen:
            for name in EXTRA:
                take(name,i,screen/slug/(name+'.wav'),slug+'/'+name)
    for name,key in VALVES.items():
        dest='devourer/'+name+'.wav'
        valves[key]['sounds']={'cast':dest}
        take(name,0,content/'Sounds'/dest,'shared/'+name)
    for path,info in [('creatures',actors),('valve',valves)]:
        (cfg/(path+'.json')).write_text(json.dumps(info,ensure_ascii=False,indent=2)+'\n')
    if screen:
        (screen/'Cue-timing.json').write_text(json.dumps(log,indent=2)+'\n')
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('content',type=Path)
    p.add_argument('--screen',type=Path)
    a=p.parse_args()
    export(a.content,a.screen)
