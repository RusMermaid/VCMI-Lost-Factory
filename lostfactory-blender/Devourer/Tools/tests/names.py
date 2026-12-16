"""Read Russian names and stack fields in original 800x600 VCMI captures.
The files are supplied privately by the tester. No screenshot or font is
redistributed. See Workshop.md for the prefixes and Hotseat setup.
"""
from pathlib import Path
import argparse,json,re
from PIL import Image
import trace as events
from noto_check import Label,Register,load,sha

SINGULAR=['Удильщик-пожиратель','Удильщик-медночелюст']
PLURAL=['Удильщики-пожиратели','Удильщики-медночелюсты']

def read_json(f):
    return json.loads(f.read_text(encoding='utf8'))

class Reader:
    def __init__(self,ttf,pics):
        self.pics=pics
        self.font=Label(ttf/'NotoSerif-Medium.ttf',11)
        self.title=Label(ttf/'NotoSerif-Bold.ttf',18)
        self.qty=Label(ttf/'NotoSerif-Bold.ttf',13)
        self.badge=Label(ttf/'NotoSans-Medium.ttf',9)
        self.fonts=[self.font,self.title,self.qty,self.badge]
        self.numbers=Register(self.font,list(range(281)),36)
        self.counts=Register(self.qty,list(range(1,40)),19)
        self.skills=Register(self.font,[str(i)for i in range(36)]+[
            f'{j} ({i})' for i in range(36) for j in (1,2,3,4,5,7,8,12,18,19,21,22) if i!=j],60)
        self.info={}
        self.scores=[]
    def picture(self,k):
        assert re.fullmatch(r'[a-zA-Z0-9_-]+',k)
        file=self.pics/(k+'.png')
        assert file.is_file()
        if k not in self.info:self.info[k]=dict(sha256=sha(file))
        return file
    def crop(self,k,box):
        with Image.open(self.picture(k)) as p:
            assert p.size==(800,600)
            return p.convert('RGB').crop(box).tobytes()
    def field(self,reg,im,y,r=487,minimum=.93):
        value,score,delta=reg.read(im,r,y,minimum,.022)
        self.scores.append((score,delta))
        return value
    def caption(self,key,words,big=False):
        im=load(self.picture(key));label=self.title if big else self.font
        h,w=label.render(words).shape
        x,y=(400,36) if big else (396,153)
        l=x-w//2
        z,r,top=label.locate(im,words,(l-9,y-5,l+w+9,y+h+5))
        assert z>.941 and 168<r-w<r<634,(key,z,r-w,r,top,words)
        self.info[key].update(name=words,correlation=z,box=[r-w,top,r,top+h])
        return im
    def town(self,units,shop,garrison):
        for i,(u,kind,base) in enumerate(zip(units,['base','up'],['devourer','copper'])):
            self.caption(f'{shop}-single-{kind}',SINGULAR[i])
            self.caption(f'{garrison}-g{i+3}',PLURAL[i])
            self.caption(f'{shop}-'+('ready' if i else 'base-price'),'Recruit '+PLURAL[i],True)
            k=f'{shop}-{base}'
            im=self.caption(k,SINGULAR[i])
            got=[self.field(self.numbers,im,h,minimum=.90)for h in [180,199,256,294]]
            assert got==[u['attack'],u['defense'],u['hitPoints'],u['speed']],(k,got)
            self.info[k].update(attack=got[0],defense=got[1],health=got[2],speed=got[3])
            print('PASS card and recruit titles',SINGULAR[i],PLURAL[i],got)
    def target(self,key):
        im=load(self.picture(key))
        assert self.font.score(im,'Health',362,264)>.97,key
        a,d,s=[self.field(self.skills,im,y) for y in (188,207,226)]
        assert s=='12 (11)' and self.field(self.numbers,im,264)==30,(key,s)
        hp=self.field(self.numbers,im,283)
        qty=self.field(self.counts,im,308,285,.83)
        b=[self.badge.score(im,str(i),233,368) for i in range(1,10)]
        assert max(b)<.59 or max(b)>.89,(key,b)
        bless=b.index(max(b))+1 if max(b)>.89 else 0
        state=dict(count=qty,frontHP=hp,total=30*(qty-1)+hp,shots=11,bless=bless,attack=a,defense=d)
        self.info[key].update(state)
        return state
    def pair(self,tag,num,index,rank,expected,unit):
        k=tag+str(num) if num>1 else tag
        pre=tag+'-wounded' if num==1 else k+'-before'
        action=k+('-after'if num==1 else '-strike')
        post=k+'-card'
        before=self.target(pre)
        after=self.target(post)
        for field in ['count','frontHP','shots','total']:
            assert before[field]==after[field],(field,before,after)
        assert after['total']==expected and after['bless']==max(0,before['bless']-2),(before,after,expected)
        assert before['attack']==['12 (13)','12 (7)','12 (4)'][min(2,rank-1)]
        assert after['attack']==('12 (7)'if rank==1 else '12 (4)')
        assert after['defense']in (('7 (4)','7 (5)')if rank==1 else ('7 (2)','7 (3)'))
        for box in [(410,225,488,241),(459,282,488,298),(255,307,286,326)]:
            assert self.crop(pre,box)==self.crop(post,box),(pre,post,box)
        held=k+'-loaded'
        im=load(self.picture(held))
        hp,live=[self.field(self.numbers,im,h) for h in [235,254]]
        speed,spells=[self.field(self.skills,im,h)for h in (273,292)]
        assert hp==unit['hitPoints'] and live>0 and speed==f"{unit['speed']} (0)" and spells.endswith(' (0)'),(hp,live,speed,spells)
        self.info[held].update(frontHP=live,speed=0,casts=0)
        def head(key,i):return self.crop(key,(203+41*i,15,232+41*i,41))
        holder,monk=head(pre,0),head(pre,1)
        assert holder!=monk
        stack=lambda key:self.crop(key,(687,264,708,311))
        bare=stack(action)
        for key in [pre,action,held,k+'-wait',k+'-returned',post]:
            lineup=''.join({holder:'H',monk:'M'}[head(key,i)]for i in range(10))
            hidden=key in [action,held,k+'-wait']
            assert lineup==('HH' if hidden else 'HM')*5,(key,lineup)
            assert (stack(key)==bare)==hidden,(key,'target area')
            self.info[key]['queue']=lineup
        print('PASS',SINGULAR[index],num,'capture',rank,before,'to',after)
        return dict(order=num,rank=rank,before=pre,loaded=held,after=post,hp=expected,
                    loss=50 if rank==1 else 75,shots=11)
    def close(self):
        for f in self.fonts:f.close()


def fight(reader,units,lang,case):
    index,tag,path,skip=case
    index=int(index)
    name=SINGULAR[index];raw=Path(path)
    groups=[];orders=[];lines=[]
    for number,_,s in events.excerpt(raw,int(skip)):
        assert not s.startswith(('ROLL ','BEFORE ','HIDDEN ')),'observer active'
        if s.startswith('ORDER '):
            m=re.fullmatch(r"ORDER side '(\d+)', stackNumber '(\d+)', actionType '(\d+)', actionSubtype '(-?\d+)', target \{(.*?)\}",s)
            assert m,s
            orders.append([*map(int,m.groups()[:4]),[int(x)for x in m[5].split(',') if x]])
            lines.append(number);groups.append([])
        if groups:groups[-1].append(s)
    spell=4294967295
    assert orders[0]==[0,spell,4,15,[100]]
    assert orders[1][:4]==[0,0,5,-1] and orders[2]==[1,spell,4,41,[100]]
    assert orders[3]==[1,1,9,-1,orders[1][4]]
    assert 'CONSOLE The Magic Arrow does 45 damage to the Monks.' in groups[0]
    assert "CONSOLE Adela casts 'Bless' on the Monks." in groups[2]
    assert any('damage to the '+name+'.' in s for s in groups[3]),groups[3]
    assert [i for i,p in enumerate(groups)if 'RECEIVE BattleResult' in p]==[len(groups)-1]
    assert 'perish' in ' '.join(groups[-1])
    capture=lang['devourer.action.capture']
    release=lang['devourer.action.release']
    hp=255;hits=[];pairs=[];attack=0
    for i,order in enumerate(orders):
        if order[:4]!=[0,0,8,-1]:continue
        attack+=1
        assert order[4][-1]==100
        gp=groups[i]
        target='Monks' if hp>30 else 'Monk'
        names=['Monks','Monk']
        yes=[s for s in names if 'CONSOLE '+capture%(s,name) in gp]
        if yes:
            assert len(yes)==1
            assert orders[i+1:i+3]==[[0,0,6,-1,[]],[0,0,7,-1,[]]]
            timeline=sum(groups[i:i+3],[])
            assert timeline.count('RECEIVE BattleUnitsChanged')==2
            assert timeline.count('ROUND START')==2
            # Pinned BattleSpellMechanics.cpp:461-465 emits an empty
            # StacksInjured animation signal for casts. Reject any melee,
            # kill or damage report and compare the two full numeric cards.
            assert not any(x in timeline for x in ['RECEIVE BattleAttack','RECEIVE BattleResult'])
            assert not any(re.search(r'damage to|\bperish',x) for x in timeline if x.startswith('CONSOLE '))
            assert any('CONSOLE '+release%s in groups[i+2] for s in names)
            loss=lang['devourer.action.'+('once' if not pairs else 'twice')]
            # The second penalty replaces the first. At the cap there is
            # neither another modifier nor a fresh loss message.
            assert any('CONSOLE '+loss.replace('%s',s) in groups[i+2] for s in names)==(len(pairs)<2)
            pair=reader.pair(tag,attack,index,len(pairs)+1,hp,units[index])
            pair.update(actionLine=lines[i],releaseLine=lines[i+2])
            pairs.append(pair)
        else:
            damage=[int(m[1])for text in gp if(m:=re.search(r'The '+re.escape(name)+r' does (\d+) damage to the Monks?\.',text))]
            assert len(damage)==1 and 'RECEIVE BattleAttack' in gp,(i,gp)
            hp-=damage[0];hits+=damage
    assert hp==0 and len(hits)+len(pairs)==attack,(hp,hits,pairs)
    return dict(logSHA256=sha(raw),skipLines=int(skip),name=name,orderLines=lines,commands=orders,
                openingDamage=45,chance=units[index]['abilities']['devouring']['val'],
                abilityChecks=attack,normalMelee=hits,captures=pairs,hex=100)

def main():
    p=argparse.ArgumentParser()
    for k in ('font','profile','out'):p.add_argument(k,type=Path)
    p.add_argument('--shop',default='ru2')
    p.add_argument('--town',default='atrium')
    p.add_argument('--battle',action='append',nargs=4,metavar=('INDEX','PREFIX','LOG','LINES_TO_SKIP'))
    a=p.parse_args()
    mod=a.profile/'data/vcmi/Mods/devourer'
    folder=mod/'Content/config/devourer'
    lang=read_json(folder/'russian.json')
    units=list(read_json(folder/'creatures.json').values())
    for i,key in enumerate(['hotaDreadnought','hotaJuggernaut']):
        f='creatures.hota.factory.'+key+'.name.'
        assert lang[f+'singular']==SINGULAR[i] and lang[f+'plural']==PLURAL[i]
        assert units[i]['abilities']['devouring']['val']==[20,30][i]
    r=Reader(a.font,a.profile/'images')
    try:
        r.town(units,a.shop,a.town)
        battles=[fight(r,units,lang,case)for case in (a.battle or ())]
        if battles:assert {b['name']for b in battles if b['captures']}==set(SINGULAR)
        out=dict(scope='Hotseat, Russian game setting, English retail data. Read actual queue, numeric fields, commands and messages.',
                 nativeNameProof='All complete titles fitted against SDL2_ttf using the game fonts.',
                 modSHA256=sha(a.profile/'import/Devourer.zip'),localeSHA256=sha(folder/'russian.json'),
                 statsSHA256=sha(folder/'creatures.json'),fonts={f.ttf.name:sha(f.ttf)for f in r.fonts},
                 checks=len(r.scores),minimumCorrelation=min(q[0]for q in r.scores),minLead=min(q[1]for q in r.scores),
                 images=r.info,battles=battles)
    finally:r.close()
    a.out.write_text(json.dumps(out,indent=2,ensure_ascii=False)+'\n')
    print('PASS',len(r.info),'captures read,',len(r.scores),'numeric fields,',len(battles),'battles,',sum(len(b['captures'])for b in battles),'successful Devours')
if __name__=='__main__':main()
