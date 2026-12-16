from playwright.sync_api import sync_playwright
from pathlib import Path
import base64,json
u=Path(__file__).resolve().parents[4]
s=u/'lostfactory-blender/Devourer/Records/Studio'
g=u/'lostfactory-blender/gallery'
a={'Comparison':g/'Glider-Comparison.png','gantry':s/'VCMI-Recruit.png'}
for n in ['Glider','Sapper-Glider']:a[n]=g/f'Lost-Factory-{n}-Reveal.png'
lamps={}
for n,pose in [('Devourer','chomp'),('Copperjaw','predator')]:
 a[n+'-pose']=s/(n+'-Strike.png')
 lamps[n]=json.loads((s/f'{n}-{pose}.json').read_text())['lamp']
 a[n+'-transparent']=s/(n+'-Reveal-RGBA.png')

with sync_playwright() as p:
 b=p.chromium.launch(executable_path='/usr/bin/chromium',headless=True,args=['--disable-background-networking','--disable-sync','--disable-dev-shm-usage'])
 page=b.new_context(offline=True).new_page()
 page.set_content('<canvas></canvas>')
 out=page.evaluate(Path(__file__).with_suffix('.js').read_text(),{'lamps':lamps,'art':{k:'data:image/png;base64,'+base64.b64encode(v.read_bytes()).decode()for k,v in a.items()},'stats':list(json.loads((u/'lostfactory/Content/config/devourer/creatures.json').read_text()).values())})
 for k,s in out.items():(g/(k+'.png')).write_bytes(base64.b64decode(s))
 b.close()
 print(list(out))
