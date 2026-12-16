"""Headless offline QA for the standalone viewer.

Use a blank Chromium document with the literal release HTML supplied as test
input. No local browser navigation or HTTP is required. Transfer decoded cels
as losslessly compressed PNGs through the Playwright test harness, and check
the bytes against the independent Python decoder's frame audit.
"""
from pathlib import Path
import tempfile, hashlib, argparse, json, base64, io, os
from PIL import Image
from playwright.sync_api import sync_playwright
import numpy as np

def sha(buf):return hashlib.sha256(buf).hexdigest()
def js_frames(page,key,start,count):
    return page.evaluate(r"""([key,start,count])=>{
        const sp=sprites[key], images=Array.from(sp.groups.values()).flat();
        const c=document.createElement('canvas');
        c.width=sp.width;c.height=sp.height;
        const ct=c.getContext('2d');
        return images.slice(start,start+count).map(f=>{
            // A grayscale auxiliary canvas retains even the reserved indices.
            const im=new ImageData(c.width,c.height), indices=sp.indices(f);
            for(let i=0;i<indices.length;i++){
                im.data[4*i]=im.data[4*i+1]=im.data[4*i+2]=indices[i];
                im.data[4*i+3]=255;
            }
            ct.putImageData(im,0,0);
            const left=c.toDataURL('image/png').split(',')[1];
            const right=sp.surface(f,'').toDataURL('image/png').split(',')[1];
            return [f.id,f.j,f.name,left,right];
        });
    }""",[key,start,count])
def data(src):
    return Image.open(io.BytesIO(base64.b64decode(src))).convert('RGBA')
def verify(page,keys,quick):
    n=0
    for key,source in keys.items():
        total=len(source)
        ranges=[(0,1),(total-1,1)] if quick and total>1 else [(i,min(12,total-i)) for i in range(0,total,12)]
        for offset,count in ranges:
            rows=js_frames(page,key,offset,count)
            assert len(rows)==count
            for i,(g,f,name,code,rgb)in enumerate(rows,offset):
                ref=source[i]
                assert [g,f,name]==ref[:3]
                left=data(code).getchannel('R').tobytes()
                right=data(rgb).tobytes()
                assert sha(left)==ref[3],(key,i,'bad index')
                assert sha(right)==ref[4],(key,i,'bad rgba')
                n+=1
        print('PASS index and RGBA bytes',key,sum(c for _,c in ranges),'of',total,flush=True)
    return n
def save(page,button):
    with page.expect_download(timeout=14000)as info:button.click()
    target=info.value
    return target.suggested_filename,Path(target.path()).read_bytes()
def check_sampler(page,folder):
    ev=page.evaluate
    page.click('#sampleTitle')
    page.wait_for_selector('#metal[open] .used')
    assert not ev('playing')
    assert ev("document.querySelectorAll('.swatches button').length")==59
    for choice in ['battle','adventure']:
        ev("(m)=>setMode(m)",choice)
        for who in ['1','0']:
            page.select_option('#sampleWho',who)
            page.click('#showAll')
            locator=page.locator('#sampleCanvas')
            rect=locator.bounding_box()
            meta=ev(r"""([choice,who])=>{
               const sp=sprites[changes[choice][+who]];
               const rec=current.find(t=>t.sheet===sp),f=rec.seq[cel];
               const src=sp.indices(f),w=sp.width;
               const ox=w===96?0:148,oy=w===96?0:120;
               const edges=$('sampleCanvas');
               const context=edges.getContext('2d');
               const got=context.getImageData(0,0,edges.width,edges.height).data;
               const chip=i=>'#'+Array.from(sp.palette.slice(i*3,i*3+3)).map(x=>x.toString(16).padStart(2,'0')).join('').toUpperCase();
               let point, visible=0, shown=0;
               for(let i=0;i<src.length;i++)if(src[i]>7)visible++;
               for(let i=0;i<got.length/4;i++){
                    const x=i%edges.width,y=(i-x)/edges.width;
                    const d=src[(oy+y)*w+x+ox];
                    if(d<8)continue;
                    shown++;
                    for(let k=0;k<3;k++)if(got[4*i+k]!==sp.palette[3*d+k])throw new Error('Unmatched colour');
                    if(!point&&d>=8&&d<40)point={x,y,k:d,cr:chip(d),ox,oy,w:edges.width,h:edges.height};
               }
               guard(shown===visible&&visible>50,'sample coverage');
               return point;
            }""",[choice,who])
            location={i:(meta[i]+.5)*rect[u]/meta[z] for i,u,z in [('x','width','w'),('y','height','h')]}
            locator.click(position=location)
            assert page.inner_text('#sampleRGB').startswith(meta['cr']),meta
            assert ev("$('sampleCursor').hidden===false")
            assert f"x {meta['x']+meta['ox']}"in page.inner_text('#sampleAt')
            locator.press('ArrowRight')
            assert f"x {meta['x']+meta['ox']+1}"in page.inner_text('#sampleAt')
            assert ev("cel===0")
            page.click('#showCopper')
            assert page.get_attribute('#showCopper','aria-pressed')=='true'
            page.locator('#copperList button.used').first.click()
            assert page.locator('#copperList [aria-pressed=true]').count()==1
            page.click('#showYellow')
            page.click('#sampleStep')
            assert ev("cel===1")
            page.click('#sampleBack')
            assert ev("cel===0")
            if who=='1':
                page.locator('#metal').screenshot(path=str(folder/('Colours-'+choice+'.png')))
    ev("setMode('town')");assert not page.is_visible('#metal')
    ev("setMode('battle')")
    page.click('#showAll')
    page.select_option('#clip','1');ev('freeze(16)')
    assert ev("$('sampleCanvas').height===284")
    page.select_option('#clip','2')
    page.click('#sampleTitle')
    print('PASS material palette, DEF pixel inspection, swatches and keyboard navigation',flush=True)

def run(document,receipt,audit,folder,chromium='/usr/bin/chromium',quick=False):
    folder.mkdir(parents=True,exist_ok=True)
    meta=json.loads(receipt.read_text());keys=json.loads(audit.read_text())
    text=document.read_bytes()
    assert sha(text)==meta['sha']
    print('Document',meta['name'],meta['sha'],'study',meta['study'],flush=True)
    files=meta['files']
    def ident(path):
        match=[item for item in files if item['path'].endswith('/'+path)]
        assert len(match)==1,(path,match)
        return match[0]
    with sync_playwright() as pw:
        browser=pw.chromium.launch(executable_path=chromium,headless=True,args=['--disable-background-networking','--disable-sync','--disable-dev-shm-usage','--mute-audio'])
        print('Chromium',browser.version,flush=True)
        page=browser.new_page(viewport={'width':1400,'height':1000},offline=True,accept_downloads=True)
        errors=[];external=[]
        page.on('pageerror',lambda e: errors.append(str(e)))
        page.on('request',lambda r:external.append(r.url[:120])if not r.url.startswith(('data:','blob:','about:'))else None)
        page.on('console',lambda e: errors.append(e.text[:140]) if e.type=='error'else None)
        page.set_default_timeout(30000)
        page.set_content(text.decode('utf8'))
        page.wait_for_selector('body[data-ready=true]')
        ev=page.evaluate
        page.locator('#scrub[aria-valuetext]:not([aria-valuetext="Frame 1 / 24"])').wait_for()
        page.click('#play')
        assert not ev('playing')
        ev('freeze(0)')
        def snap(key):page.screenshot(path=str(folder/(key+'.png')),full_page=True)
        def tab(i):page.click('#tabs button:nth-child(%d)'%i)
        def clip(v):page.select_option('#clip',str(v))
        snap('Viewer')
        check_sampler(page,folder)
        page.click('#one');assert ev('screen.clientWidth')==416
        page.click('#back');assert ev('cel===frames-1')
        page.click('#step');assert ev('cel')==0
        page.keyboard.press('ArrowRight');assert ev('cel')==1
        page.keyboard.press('ArrowLeft');assert ev('cel')==0
        page.click('#flip');page.click('#outline')
        assert ev('marked && mirror')
        page.select_option('#ground','grid')
        clip(31)
        page.click('#target')
        page.keyboard.press('Escape')
        page.select_option('#target','1')
        assert ev('current.length===1 && current[0].key==="COPJAW"')
        ev("const v=$('scrub');v.value=7;v.dispatchEvent(new Event('input'))")
        assert ev('cel===7')
        controls=page.locator('#sources .source').first
        name,png=save(page,controls.locator('button').first)
        raw=Image.open(io.BytesIO(png)).convert('RGBA')
        assert name=='COPJAW-31-07.png' and raw.size==(450,400) and sha(raw.tobytes())==next(x[4]for x in keys['COPJAW']if x[:2]==[31,7])
        name,buf=save(page,controls.locator('button').last)
        assert name=='COPJAW.def' and sha(buf)==ident(name)['sha']
        print('PASS scrub, keys, mirror, selection, raw PNG, original DEF',flush=True)
        page.click('#profiles button:last-child')
        assert ev('current.length===2')
        page.click('#flip');page.click('#outline')
        page.select_option('#ground','sky')
        page.click('#fit')
        clip(-31);ev('freeze(18)')
        assert ev("valveMode() && frames>=bank.steam.length && bank.steam.length===29 && current.every(r=>r.seq[18].id===31 && r.seq[18].j===12)")
        assert ev("document.querySelector('#jetName').textContent")== 'Purge/18.png'
        snap('Valve')
        name,buf=save(page,page.locator('#sources .source').last.locator('button'))
        assert name=='18.png' and sha(buf)==ident('Purge/18.png')['sha']
        assert ev("""(()=>{const screenShot=()=>ctx.getImageData(0,0,screen.width,screen.height).data;
            const frame=screenShot(),key=jetRecord(),actual=pictures[key];
            pictures[key]=pictures['relief-pause'];draw();
            const bare=screenShot(); pictures[key]=actual;draw();
            let q=0,p=0,off=0;
            for(let i=0;i<frame.length;i+=4){
                if(Math.abs(bare[i+2]-frame[i+2])<20)continue;
                let x=(i/4)%screen.width,y=Math.floor(i/4/screen.width);
                if(y<screen.height-82||y>screen.height-39)off++;
                else if(x<screen.width/2)q++;
                else p++;
            }
            return q>125&&p>125&&off===0;})()""")
        print('PASS opposed relief jets, original RGBA download and unaltered group 31',flush=True)
        clip(1);ev('freeze(9)');assert ev('screen.height')==302
        snap('Steam')
        page.select_option('#rate','0.5')
        assert ev('pace')==.5
        page.select_option('#rate','1')
        tab(2);assert ev('frames')==37
        tab(3);assert ev('frames===30 && current[0].key==="Gantry"')
        page.click('#ru');ev('freeze(14)')
        snap('Town-RU')
        assert ev("document.documentElement.lang==='ru'")
        tab(4);assert ev('frames')==25
        page.select_option('#owner','blue')
        assert ev("""(()=>{const t=current[0],x=t.sheet.pixels(t.seq[cel],mark(t)).data;
            let n=0;for(let i=0;i<x.length;i+=4) if(x[i]===47&&x[i+1]===91&&x[i+2]===224)n++;
            return n})()""")==42
        clip('key');assert ev('frames===1 && $("play").disabled')
        tab(5);clip('shared')
        assert ev('current.length')==3
        name,buf=save(page,page.locator('#sources .source').nth(1).locator('button').last)
        assert sha(buf)==ident('MineGuard.png')['sha']
        for i,key in ((0,'Mechanical'),(2,'Flying')):
            name,buf=save(page,page.locator('#sources .source').nth(i).locator('button').last)
            assert sha(buf)==ident(key+'.png')['sha']
        assert ev('document.querySelectorAll("#crests button img").length')==3
        page.locator('#crests button').last.click()
        assert ev("info===3 && !!document.querySelector('#crests .rank-label')")
        page.select_option('#sounds','copperjaw.attack')
        ev("""sound.addEventListener('timeupdate',()=>{if(sound.currentTime>0 && sound.readyState>1)document.body.dataset.audioChecked='true';})""")
        page.click('#listenBtn')
        page.locator('body[data-audio-checked=true]').wait_for()
        name,buf=save(page,page.locator('#wav'))
        assert sha(buf)==ident('copperjaw/attack.wav')['sha']
        print('PASS Russian labels, portraits, colours, controls and WAV playback/download',flush=True)
        tab(1);clip(2)
        page.click('#sampleTitle')
        widths=[375,912] if quick else [320,360,375,430,575,590,768,891,1000,1152,1400]
        for lang in ['ru','en']:
            page.click('#'+lang)
            expected=['Удильщик-пожиратель','Удильщик-медночелюст'] if lang=='ru' else ['Devourer','Copperjaw']
            assert page.locator('#profiles span').all_text_contents()==expected
            for n in expected:
                assert n in page.locator('h1').inner_text() and n in page.title(),n
            for w in widths:
                page.set_viewport_size(dict(width=w,height=810))
                result=ev(r"""()=>{
                    const overflow=[];
                    for(const m of ['battle','adventure','town','outpost','marks']){
                        setMode(m);
                        if(m==='marks'){clipId='shared';panels();replaceSources();}
                        for(const n of ['fit','one','three']){
                            $(n).click();
                            const extra=document.documentElement.scrollWidth-innerWidth;
                            if(extra>2)overflow.push([m,n,extra]);
                        }
                    }
                    setMode('battle');$('fit').click();return overflow;
                }""")
                assert not result,(lang,w,result)
                if w==375:
                    snap('Mobile-'+lang)
                    page.locator('#metal').screenshot(path=str(folder/('Phone-colours-'+lang+'.png')))
        print('PASS responsive width checks',widths,flush=True)
        n=verify(page,keys,quick)
        assert not errors,errors[:5]
        assert not external,external[:5]
        print('PASS no page errors, no external requests')
        print('PASS browser cel count',n)
        browser.close()
if __name__=='__main__':
    p=argparse.ArgumentParser()
    for k in ('document','receipt','audit','folder'):p.add_argument(k,type=Path)
    p.add_argument('--quick',action='store_true')
    p.add_argument('--chromium',default='/usr/bin/chromium')
    run(**vars(p.parse_args()))
