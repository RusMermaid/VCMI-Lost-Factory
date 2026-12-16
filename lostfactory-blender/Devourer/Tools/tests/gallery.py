"""Validate the offline turntable in memory, including both responsive layouts.
All WebPs are hashed against the build receipt and actually decoded in Chromium.
"""
from pathlib import Path
import argparse,json,re,hashlib,base64
from playwright.sync_api import sync_playwright

def sha(v):return hashlib.sha256(v).hexdigest()
def inspect(doc,proof,folder,chromium):
    folder.mkdir(parents=True,exist_ok=True)
    manifest=json.loads(proof.read_text())
    assert sha(doc.read_bytes())==manifest['viewer']
    html=doc.read_text(encoding='utf-8')
    data=json.loads(re.search(r'id="dataset" type="application/json">(.*?)</script>',html).group(1))
    assert sha(base64.b64decode(data['sound']))==manifest['sound']
    assert set(data['mixes'])=={'Pair','Devourer','Copperjaw'}
    for title,source in data['mixes'].items():
        assert sha(base64.b64decode(source))==manifest['mixes'][title]
    assert len(data['gauges'])==96 and data['gauges'][:48]==data['gauges'][48:]
    assert sha(json.dumps(data['gauges'],sort_keys=True,separators=(',',':')).encode('ascii'))==manifest['gauges']
    assert {k:sha(base64.b64decode(v))for k,v in data['engine'].items()}==manifest['engine']
    assert set(data['mixes'])==set(data['engine'])
    assert len(data['edit'])==235
    assert set(data['rig'])=={'Devourer','Copperjaw'} and sha(json.dumps(data['rig'],sort_keys=True,separators=(',',':')).encode('ascii'))==manifest['rig']
    assert all(len(table)==131 for table in data['rig'].values())
    moving={row[0]:row for row in data['poses']}
    assert len(moving)==131 and set(moving)==set(data['edit'])
    assert len(data['media'])==manifest['count'] and data['pilot']==manifest['pilot']
    for key,(size,s) in data['media'].items():
        m=manifest['sources'][key]
        assert size==m['edge'] and sha(base64.b64decode(s))==m['encoded']
    if not data['pilot']:
        assert manifest['count']==784
        assert [x[0]for x in data['chamber']]==list(range(96))
        assert [x[0]for x in data['spin']]==list(range(120))
        assert [x[0]for x in data['drive']]==list(range(0,90,3))
        assert len(data['album'])==12 and len(data['works'])==3
    errors=[];calls=[];seen=set();shots={}
    def audited(page):
        def watch(e):errors.append(str(e))
        page.on('pageerror',watch)
        page.on('request',lambda r:calls.append(r.url[:70])if not r.url.startswith(('data:','blob:','about:'))else None)
        page.set_default_timeout(75000)
        # A single base64 plate bank can exceed the browser automation pipe's
        # string limit. Feed the same verified file from an offline local input.
        page.set_content('<!doctype html><input type="file" id="book">')
        page.locator('#book').set_input_files(str(doc.resolve()))
        size=page.evaluate("""async()=> {
            const source = document.getElementById('book').files[0];
            const text = await source.text();
            document.open();
            document.write(text);
            document.close();
            return source.size;
        }""")
        assert size==doc.stat().st_size
        page.wait_for_function("()=>document.querySelector('#dataset')===null && document.documentElement.lang==='en'")
        assert not errors,errors
    with sync_playwright()as w:
        b=w.chromium.launch(executable_path=chromium,headless=True,args=['--disable-background-networking','--disable-sync','--disable-dev-shm-usage','--mute-audio'])
        p=b.new_page(viewport={'width':1440,'height':1000},offline=True)
        audited(p)
        def snap(label):
            shot=p.screenshot(path=str(folder/(label+'.png')),full_page=True)
            shots[label]=sha(shot)
        def wait(row,side=None):
            keys=row[1:]if side is None else [row[1+side]]
            p.wait_for_function("""keys=>{
              const stage=document.querySelector('#stage');
              if(stage.getAttribute('aria-busy')!='false')return false;
              const imgs=Array.from(stage.querySelectorAll('figure:not([hidden]) img'));
              return imgs.length===keys.length&&imgs.every((im,i)=>im.dataset.key===keys[i]&&im.complete&&im.naturalWidth>0)
            }""",arg=keys)
            info=p.evaluate("""()=>Array.from(document.querySelectorAll('#stage figure:not([hidden]) img'),im=>[im.dataset.key,im.naturalWidth,im.naturalHeight,im.clientHeight])""")
            for k,x,y,h in info:
                assert x==y==manifest['sources'][k]['edge'] and h>=75,(k,x,y,h)
                seen.add(k)
            assert not errors and not calls and not p.is_visible('#fault'),(errors,calls)
        def bounds():
            sizes=p.evaluate("""()=>[innerWidth,document.documentElement.scrollWidth,...['#footerbar','#tabs','#stage','#pick','#rigStudy','.steps','#driveStudy','#chamberReadings'].map(s=>{let e=document.querySelector(s);return e?e.scrollWidth-e.clientWidth:0})]""")
            assert sizes[0]==sizes[1]and max(sizes[2:])<=1,sizes
        def pick(k):p.click('[data-mode="'+str(k)+'"]')
        def tab(k):p.click('[data-scene="'+k+'"]')
        def shelf(k):p.click('#shelf [data-view="'+k+'"]')
        def move(i):
            p.evaluate("""i=>{const range=document.querySelector('#frame');range.value=i;range.dispatchEvent(new Event('input',{bubbles:true}))}""",i)
        def drag(xratio):
            box=p.locator('figure:not([hidden]) .lens').first.bounding_box()
            x=box['x']+box['width']*.58;y=box['y']+box['height']*.46
            p.mouse.move(x,y);p.mouse.down()
            p.mouse.move(x+box['width']*xratio,y+12,steps=5);p.mouse.up()
        spin=data['spin']
        wait(spin[0]);bounds();snap('Pair')
        p.click('#previous');wait(spin[-1])
        p.click('#next');wait(spin[0])
        p.focus('#stage');p.keyboard.press('ArrowRight');wait(spin[1])
        p.keyboard.press('Space')
        p.wait_for_function("()=>document.querySelector('#play').getAttribute('aria-pressed')==='true'&&document.querySelector('#frame').value!=='1'")
        p.keyboard.press('Space')
        assert p.get_attribute('#play','aria-pressed')=='false'
        p.click('#home');wait(spin[0]);drag(-.33)
        assert int(p.input_value('#frame'))>0
        for i,row in enumerate(spin):
            move(i);wait(row)
            assert p.inner_text('#spot')==str(row[0]*3)+'°'
        print('PASS rotation',len(spin),flush=True)
        p.click('#home');wait(spin[0])
        pick(1);wait(spin[0],1)
        p.dblclick('#right .lens')
        assert p.inner_text('#plus')=='2×'
        drag(-.31)
        assert p.evaluate("()=>document.querySelector('#right .panel').getBoundingClientRect().height>document.querySelector('#right .lens').clientHeight*1.9")
        snap('Magnified');p.keyboard.press('Escape');assert p.inner_text('#plus')=='1×'
        p.click('#expand');assert 'theater' in p.get_attribute('body','class')
        p.click('#expand');assert 'theater' not in (p.get_attribute('body','class')or'')
        pick(0);wait(spin[0],0);pick(2);wait(spin[0])
        tab('motion');wait(moving[1]);bounds()
        assert p.is_visible('#rigStudy') and not p.is_visible('#rigReadings')
        p.click('#rigStudy summary')
        def lamps(f):
            rows=p.evaluate("""()=>Array.from(document.querySelectorAll('#rigReadings .gauge'),b=>Array.from(b.querySelectorAll('dd'),span=>span.textContent))""")
            for unit,text in zip(['Devourer','Copperjaw'],rows):
                lift,jaw,tilt,bits=data['rig'][unit][str(f)]
                def signed(x):return ('+' if x>0 else '−' if x<0 else '')+f'{abs(x):.1f}'
                assert text==[signed(lift)+'%',f'{jaw:.1f}°',signed(tilt)+'°',str(bits.bit_count())+' / 4'],(unit,f,text)
            actual=p.evaluate("""()=>Array.from(document.querySelectorAll('.sample[aria-pressed=true]'),b=>+b.dataset.rigFrame)""")
            assert actual==([f] if 55<=f<=74 else []),(actual,f)
        assert p.locator('.sample').count()==20 and p.locator('.gauge').count()==2
        p.click('[data-rig-frame="55"]');wait(moving[55]);bounds();lamps(55)
        p.keyboard.press('ArrowLeft');wait(moving[74]);lamps(74)
        p.keyboard.press('ArrowRight');wait(moving[55]);lamps(55)
        actual=p.evaluate("""()=>Array.from(document.querySelectorAll('.sample'),b=>Array.from(b.querySelectorAll('i')).reduce((v,e,i)=>v+(e.classList.contains('down')?1<<i:0),0))""")
        assert all(actual==[h[str(f)][3] for f in range(55,75)] for h in data['rig'].values())
        pick(1);wait(moving[55],1);bounds()
        assert p.locator('.gauge').count()==1 and p.inner_text('#ground1')=='2 / 4'
        pick(2);wait(moving[55]);p.click('[data-rig-frame="60"]');wait(moving[60]);lamps(60);snap('Support')
        for i,f in enumerate(data['edit']):
            move(i);wait(moving[f])
            assert p.inner_text('#spot').split('/')[0].strip()==str(i+1).zfill(2)
            assert str(f).zfill(3) in p.inner_text('#stat')
            lamps(f)
        for title,k in [('Lift',46),('Travel',55),('Stop',75),('Chomp',114),('Engulf',165),('Loaded',185),('Open',201),('Stand',1)]:
            shelf(title);wait(moving[k])
            assert p.get_attribute(f'[data-view="{title}"]','aria-pressed')=='true'
        p.click('#rigStudy summary');move(154);wait(moving[177]);snap('Motion')
        def music(item,duration=235/15):
            p.wait_for_function("""name=>{
              const e=document.querySelector('#motor');
              return e.dataset.track===name&&e.currentTime>.25&&!e.paused&&e.readyState>=3
            }""",arg=item)
            assert abs(p.evaluate("()=>document.querySelector('#motor').duration")-duration)<.00005
        p.click('#home');wait(moving[1])
        p.click('#audio');music("Pair")
        pick(0);music("Devourer")
        pick(1);music("Copperjaw")
        pick(2);music("Pair")
        p.click('#play')
        assert p.evaluate('()=>document.querySelector("#motor").paused')
        p.click('#audio');assert p.get_attribute('#audio','aria-pressed')=='false'
        move(154);wait(moving[177]);p.click('#ru');bounds();p.click('#en')
        print('PASS 235 poses on the timeline, 131 per model, 8 cue points and 3 audio mixes',flush=True)
        chamber=data['chamber']
        tab('pressure');wait(chamber[0]);bounds()
        assert p.is_visible('#driveStudy')and not p.is_visible('#rigStudy')
        p.click('#driveStudy summary');bounds()
        for i,row in enumerate(chamber):
            move(i);wait(row)
            current=data['gauges'][row[0]]
            actual=p.locator('.curve output').all_text_contents()
            assert actual==[f'{current[0]:.4f}',f'{current[2]:.4f} · {current[1]:.1f}°'],(row,actual,current)
            assert p.locator('.cursorRail input').evaluate_all("els=>els.every(e=>e.value===document.getElementById('frame').value)")
            assert '960 × 960' in p.inner_text('#stat')
        p.click('#home');wait(chamber[0])
        p.focus('.cursorRail input');p.keyboard.press('ArrowRight');wait(chamber[1])
        p.keyboard.press('End');wait(chamber[-1])
        p.click('#next');wait(chamber[0]);snap('Drives')
        p.click('#audio');music('Drive-Pair',6.4)
        pick(0);music('Drive-Devourer',6.4)
        assert p.locator('.curve').count()==1
        pick(1);music('Drive-Copperjaw',6.4)
        pick(2);music('Drive-Pair',6.4)
        p.click('#play')
        assert p.evaluate('()=>document.querySelector("#motor").paused')
        p.click('#audio');assert p.get_attribute('#audio','aria-pressed')=='false'
        p.click('#home');wait(chamber[0]);bounds()
        print('PASS paired chambers',len(chamber),'half-frame camera views and three channel selections',flush=True)
        tab('album')
        assert not p.is_visible('#rigStudy')and not p.is_visible('#driveStudy')
        for row in data['album']:
            shelf(row[0]);wait(row);bounds()
            assert not p.is_visible('#play') and p.is_visible('#info') and not p.is_visible('#audio')
            if row[0] in ('Reveal','Mouth','Valve','Lamp'):snap(row[0])
        p.click('#next');wait(data['album'][0]);drag(-.22);wait(data['album'][1])
        print('PASS cameras',len(data['album']),flush=True)
        tab('works')
        for i,row in enumerate(data['drive']):
            move(i);wait(row)
            assert int(p.inner_text('#spot').split('/')[0])==i+1
        if len(data['drive'])>1:
            p.click('#home');wait(data['drive'][0]);p.click('#audio')
            p.wait_for_function("()=>document.querySelector('#motor').currentTime>.24&&!document.querySelector('#motor').paused")
            assert p.evaluate("()=>document.querySelector('#motor').duration")==9
            p.click('#play')
            assert p.evaluate('()=>document.querySelector("#motor").paused')
            p.click('#audio');assert p.get_attribute('#audio','aria-pressed')=='false'
        p.click('#home');wait(data['drive'][0]);snap('Cycle')
        for row in data['works']:
            shelf(row[0]);wait(row);assert not p.is_visible('#audio')
        shelf('Cycle');wait(data['drive'][0]);print('PASS works',len(data['drive']),len(data['works']),flush=True)
        p.click('#ru');wait(data['drive'][0]);assert p.get_attribute('html','lang')=='ru'
        for width in [1100,1000,810,791,760,601,550,425,390,360,320]:
            p.set_viewport_size({'width':width,'height':846})
            bounds()
            tab('motion');wait(moving[177]);bounds()
            assert p.inner_text('#name').replace('\n',' ')=='Удильщик-пожиратель и Удильщик-медночелюст'
            for side,expected in enumerate(('Удильщик-пожиратель','Удильщик-медночелюст')):
                btn=p.locator(f'#pick [data-mode="{side}"]')
                assert btn.text_content()==expected
                assert btn.evaluate('(b)=> b.scrollWidth-b.clientWidth<=1 && b.scrollHeight-b.clientHeight<=1'),(width,expected)
                assert p.locator('figcaption strong').nth(side).text_content()==expected
            if width==1000:snap('Russian-pair')
            if width==320:snap('Russian-small')
            p.click('#rigStudy summary');bounds();p.click('#rigStudy summary')
            tab('pressure');wait(chamber[0]);bounds()
            tab('works');wait(data['drive'][0])
        p.click('#en');bounds()
        assert seen==set(manifest['sources']),set(manifest['sources'])-seen
        version=b.version
        p.close()
        p=b.new_page(viewport={'width':390,'height':844},has_touch=True,is_mobile=True,offline=True)
        audited(p);wait(spin[0],0);bounds();snap('Phone')
        p.tap('[data-mode="1"]');wait(spin[0],1)
        p.tap('#plus');assert p.inner_text('#plus')=='1.5×'
        p.tap('#home');wait(spin[0],1)
        p.tap('#ru');p.tap('[data-mode="2"]');p.tap('[data-scene="album"]')
        wait(data['album'][0]);bounds()
        p.tap('[data-view="Wireframe"]');wait(data['album'][-1]);bounds();snap('Phone-wire')
        p.tap('[data-scene="motion"]');wait(moving[1]);bounds()
        p.tap('[data-view="Loaded"]');wait(moving[185]);bounds();snap('Phone-motion')
        p.tap('#rigStudy summary');p.tap('[data-rig-frame="61"]');wait(moving[61]);bounds()
        assert p.locator('#shelf [data-view="Travel"]').evaluate("""b=>{const r=b.getBoundingClientRect(),p=b.parentElement.getBoundingClientRect();return r.left>=p.left-1&&r.right<=p.right+1}""")
        assert ',' in p.inner_text('#swing0') and 'Наклон' in p.inner_text('#rigReadings')
        snap('Phone-support')
        p.tap('[data-scene="pressure"]');wait(chamber[0]);bounds()
        p.tap('#driveStudy summary');move(1);wait(chamber[1]);bounds()
        assert ',' in p.inner_text('#chamberReadings')
        snap('Phone-Drives')
        p.tap('[data-scene="works"]');wait(data['drive'][0]);bounds();snap('Phone-works')
        b.close()
    assert not errors and not calls,(errors,calls)
    record=dict(studio=manifest['viewer'],pilot=manifest['pilot'],chromium=version,decoded=len(seen),rig=manifest['rig'],rig_frames=131,walk_columns=20,motion_frames=len(data['edit']),motion_tracks=list(data['mixes']),pressure_views=len(chamber),drive_tracks=list(data['engine']),errors=errors,external=calls,views=shots)
    (folder/'Gallery.json').write_text(json.dumps(record,indent=1)+'\n')
    print('PASS gallery',len(seen),'images, desktop, touch, EN, RU, offline',flush=True)
if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    for k in ['doc','receipt','folder']:parser.add_argument(k,type=Path)
    parser.add_argument('--chromium',default='/usr/bin/chromium')
    a=parser.parse_args()
    inspect(a.doc,a.receipt,a.folder,a.chromium)
