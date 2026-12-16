"use strict";
const $=id=>document.getElementById(id);
let language=0,mode='battle',who='both',group=2,cel=0,mirror=false,marked=false,zoom=0,pace=1,info=0;
let playing=!matchMedia('(prefers-reduced-motion: reduce)').matches;
let clipId='large',owner='red',backdrop='sky',cue='devourer.attack';
let current=[],frames=0,phase=0,elapsed=0,changed=true;
const tag=(en,ru)=>language?ru:en;
const unitTitle=i=>tag(bank.units[i].name,bank.units[i].ru);
const local={
  series:['Factory · Tier 7B','Фабрика · Уровень 7Б'],
  subtitle:['Offline sprite viewer · VCMI 1.8','Автономный просмотр графики · VCMI 1.8'],
  draft:['Motion study · Work in progress','Пробная анимация · В работе'],
  roster:['Gantry recruits','Существа стапеля'],
  assets:['Original files and frames','Файлы и кадры'],
  guide:['Controls & technical notes','Управление и технические сведения'],
  credit:['Private fan project. Original graphics and sound. No official endorsement.','Частный фанатский проект. Авторская графика и звук. Без официальной поддержки.'],
  foley:['Workshop sounds','Звуки мастерской'],
  scale:['Display','Масштаб'],fit:['Fit','По ширине'],
  flip:['Mirror (M)','Отразить (M)'],outline:['Battle selection outline (O)','Выделение в бою (O)'],
  prev:['Previous frame (←)','Предыдущий кадр (←)'],next:['Next frame (→)','Следующий кадр (→)'],
  play:['Play (space)','Пуск (пробел)'],pause:['Pause (space)','Пауза (пробел)'],
  download:['Save','Сохранить'],listen:['Listen','Прослушать'],stop:['Stop','Остановить'],
  clip:['Animation','Анимация'],scrub:['Frame','Кадр'],target:['Show','Показать'],owner:['Flag','Флаг'],
  rate:['Viewer speed','Скорость просмотра'],ground:['Background','Фон'],sounds:['Sound cue','Звуковой эффект'],
  turn:['Both machines','Обе машины'],works:['Both workshops','Обе мастерские'],
  room:['Gantry','Стапель'],second:['Upgraded Gantry','Улучшенный стапель'],
  hp:['Health','Здоровье'],att:['Attack','Атака'],def:['Defense','Защита'],dmg:['Damage','Урон'],
  speed:['Speed','Скорость'],roll:['Devour','Поглощение'],cost:['Gold','Золото'],gem:['Crystals','Кристаллы'],
  ability:['Devour','Поглощение'],mech:['Mechanical','Механизм'],mines:['Mine immunity','Невосприимчивость к минам'],
  rank:['Expert King','Царь III ранга'],
  pair:['Both','Оба'],sky:['Wasteland','Пустошь'],dark:['Charcoal','Антрацит'],grid:['Grid','Сетка'],
  red:['Red','Красный'],blue:['Blue','Синий'],plain:['No colour','Без цвета'],
  battle:['Battle','Бой'],adventure:['Adventure','На карте'],town:['In town','В городе'],outpost:['Map dwelling','Жилище на карте'],marks:['Portraits & icons','Портреты и значки'],
  key:['Kingdom icon','Обзор королевства'],build:['Building','Здание'],
  large:['Recruitment portraits','Портреты для найма'],small:['Battle queue','Очередь ходов'],attackL:['Map combat · Left','Бой на карте · слева'],attackR:['Map combat · Right','Бой на карте · справа'],
  badges:['Devour icons','Значки поглощения'],shared:['Factory abilities','Свойства существ Фабрики'],
  valve:['Pressure valve','Клапан'],hall:['Town hall','Управа'],campaign:['Campaign bonus','Бонус кампании'],mask:['Hover contours','Контуры при наведении'],
  move:['Walk','Шаги'],attack:['Bite','Укус'],wince:['Hit','Ранение'],killed:['Collapse','Гибель'],defend:['Guard','Защита'],startMoving:['Rise','Подъём'],endMoving:['Settle','Остановка'],cast:['Valve','Клапан'],
  latch:['Capture','Захват'],release:['Release','Освобождение'],
  native:['Native pixels','Исходный размер'],group:['Group','Группа'],frame:['Frame','Кадр'],
  main:['Clockwork assembly','Сборка механизма'],loop:['Map cycle','Цикл на карте']
};
const txt=k=>local[k][language];
const motion=[
 [2,'Standing idle','Ожидание'],[1,'Steam vent','Выпуск пара'],[20,'Rise to move','Подъём'],[0,'Walk','Движение'],[21,'Settle','Остановка'],
 [11,'Bite high','Укус вверх'],[12,'Straight bite','Прямой укус'],[13,'Bite low','Укус вниз'],
 [30,'High bite & vent','Поглощение вверх'],[31,'Capture · Front','Поглощение спереди'],[-31,'Release · Steam jets','Выпуск с паром'],[32,'Low bite & vent','Поглощение вниз'],
 [4,'Guard','Защита'],[3,'Hit','Получение урона'],[5,'Collapse','Крушение'],[22,'Wreck','Обломки'],
 [7,'Turn in','Разворот к центру'],[8,'Turn out','Разворот наружу'],[18,'Swallow · Special slot','Захват · особый слот'],
 [24,'Restart · Recovery slot','Подъём · особый слот'],[25,'Motionless','Без движения']
];
const assets={
 large:['devourer-large','copperjaw-large'],small:['devourer-small','copperjaw-small'],
 badges:['MawBase','MawGilt'],shared:['Mechanical','MineGuard','Flying'],valve:['valve'],
 attackL:['ADEVOURL','ACOPJAWL'],attackR:['ADEVOURR','ACOPJAWR'],
 hall:['Gantry-hall','Gantry-Up-hall'],campaign:['Gantry-bonus','Gantry-Up-bonus'],mask:['Gantry-edge','Gantry-Up-edge']
};
const infoNames=['ability','mech','mines','rank'];
const rates={0:1550,1:1700,2:1846,3:750,4:800,5:1740,7:500,8:500,11:1450,12:1450,13:1450,18:1470,20:614,21:688,22:0,24:1320,25:0,30:1640,31:1640,32:1640};
const changes={battle:['DEVOUR','COPJAW'],adventure:['ADEVOUR','ACOPJAW'],town:['Gantry','Gantry-Up']};
const flagNames=['AVGdread','flagfac8'];
const meters=['att','def','dmg','hp','speed','cost','gem','roll'];
const make=(type,name,txt)=>{const a=document.createElement(type);if(name)a.className=name;if(txt!=null)a.textContent=txt;return a;};
const on=(a,val)=>a.setAttribute('aria-pressed',String(val));
function label(a,text){a.setAttribute('aria-label',text);a.title=text;}
function button(text,fn,tip){
    const a=make('button','',text);
    a.onclick=fn;
    if(tip)label(a,tip);
    return a;
}
function select(a,pairs,value){
    a.replaceChildren(...pairs.map(([v,t])=>new Option(t,v)));
    a.value=String(value);
    if(a.selectedIndex<0) a.selectedIndex=0;
}
function keys(a,ks,now){select(a,ks.map(k=>[k,txt(k)]),now);}
const pad=k=>String(k).padStart(2,'0');
const screen=$('screen'),ctx=screen.getContext('2d',{alpha:false});
const pictures={};
function loadPNG(data){
    const img=new Image();
    img.src='data:image/png;base64,'+data;
    return img;
}
const terrain=loadPNG(bank.terrain);
for(const [id,file] of Object.entries(bank.images))pictures[id]=loadPNG(file.data);
const imageReady=Promise.all([terrain,...Object.values(pictures)].map(i=>i.decode()));
window.addEventListener('error',event=>{const el=$('note');el.textContent=event.message;el.style.color='#ff9473';});
function setMode(m){
    mode=m;
    if (mode==='outpost')clipId='build';
    if (mode==='marks')clipId='large';
    cel=0;elapsed=0;
    panels();replaceSources();
}
function choices(){
    if(mode==='battle')return motion.map(([g,en,ru])=>[g,pad(Math.abs(g))+(g<0?' + ':' · ')+tag(en,ru)]);
    if(mode==='outpost')return ['build','key'].map(k=>[k,txt(k)]);
    if(mode==='marks')return Object.keys(assets).map(k=>[k,txt(k)]);
    return [[0,txt(mode==='town'?'main':'loop')]];
}
function panels(){
    $('tabs').replaceChildren(...['battle','adventure','town','outpost','marks'].map(m=>{
        const el=button(txt(m),()=>setMode(m));on(el,m===mode);return el;
    }));
    const workshop=mode==='town'||(mode==='marks'&&['hall','campaign','mask'].includes(clipId));
    const single=mode==='outpost'||(mode==='marks'&&['shared','valve'].includes(clipId));
    $('target').hidden=single;
    $('owner').hidden=!(mode==='outpost' && clipId==='build');
    $('outline').hidden=mode!=='battle';
    $('flip').hidden=mode==='marks';
    $('toggles').hidden=mode==='marks';
    on($('flip'),mirror);on($('outline'),marked);
    $('target').setAttribute('aria-label',txt('target'));
    select($('target'),[
        ['both',txt(workshop?'works':'turn')],['0',workshop?txt('room'):unitTitle(0)],['1',workshop?txt('second'):unitTitle(1)]
    ],who);
    const list=choices();
    select($('clip'),list,mode==='battle'?group:['outpost','marks'].includes(mode)?clipId:0);
    $('clip').hidden=list.length===1;
    keys($('owner'),['red','blue','plain'],owner);
    keys($('ground'),['sky','dark','grid'],backdrop);
    select($('rate'),[.25,.5,1,1.5,2].map(n=>[n,String(n)+'×']),pace);
    const cards=bank.units.map((unit,i)=>{
        const id=unit.name.toLowerCase()+'-large';
        const el=button('',()=>focusUnit(who===String(i)?'both':String(i)),unitTitle(i));
        const pic=make('img');pic.alt='';pic.src=pictures[id].src;
        el.append(pic,make('span','',unitTitle(i)));
        on(el,who==='both'||who===String(i));
        return el;
    });
    $('profiles').replaceChildren(...cards);
    function values(u){return [u.attack,u.defense,u.damage.min+'–'+u.damage.max,u.hitPoints,u.speed,u.cost.gold,u.cost.crystal,u.rate+'%'];}
    const left=values(bank.units[0]),right=values(bank.units[1]);
    $('statistics').replaceChildren(...meters.map((s,i)=>{
        const row=make('div');row.append(make('b','',left[i]),make('span','',txt(s)),make('b','',right[i]));
        return row;
    }));
    detailPanel();
}
function focusUnit(v){
    if(mode==='outpost'||(mode==='marks' && ['shared','valve'].includes(clipId)))mode='battle';
    who=v;panels();replaceSources();
}
function detailPanel(){
    const icons=[who==='1'?'MawGilt':'MawBase','Mechanical','MineGuard',null];
    $('crests').replaceChildren(...icons.map((n,i)=>{
        const tip=txt(infoNames[i]);
        const el=button('',()=>{info=i;detailPanel();},tip);
        if(n){const pic=make('img');pic.alt='';pic.src=pictures[n].src;el.append(pic);}
        else el.append(make('span','rank-label',tag('King III','Царь III')));
        on(el,info===i);return el;
    }));
    const comments=[
      tag('A living one-hex stack returns unharmed on the holder’s second normal turn. Its own Attack and Defense fall by 50% for this battle, then by 75% total on a repeat. Hero bonuses stay intact.',
          'Живой отряд на одной клетке вернётся без потерь во второй обычный ход захватчика. До конца боя его базовые атака и защита снизятся на 50%, при повторе на 75% от исходных. Бонусы героя сохранятся.'),
      tag('Mechanics and Engineers can repair both machines. Morale has no effect. Ordinary Resurrection cannot restore them.',
          'Обе машины могут чинить механики и инженеры. Боевой дух на них не действует. Обычным воскрешением их не вернуть.'),
      tag('These machines cross land mines without triggering them. Other obstacles and fire spells have their usual effects.',
          'Обе машины проходят по минам без взрыва. Остальные препятствия и огненные заклинания действуют как обычно.'),
      tag('This is the original tier-seven King classification used by Slayer. It gives the enemy an Expert Slayer bonus against this target.',
          'Обе машины сохраняют ранг исходных существ 7-го уровня. Против них действует заклинание «Убийца» экспертного уровня.')
    ];
    $('description').replaceChildren(make('b','',txt(infoNames[info])+'  '),document.createTextNode(comments[info]));
}
function notes(){
    let n='';
    if(mode==='battle'){
        if(group===31)n=tag('Front capture. Choose “Release” to see the same group with the two steam jets.','Захват спереди. Выберите «Выпуск с паром» для просмотра с паровыми струями.');
        else if(group===-31)n=tag('Both jets play on automatic release. The workshop preview combines two animation clocks. Save each layer separately below.','При автоматическом выпуске видны две струи. Просмотр совмещает две частоты кадров. Слои можно сохранить отдельно.');
        else if([18,24,25].includes(group))n=tag('This animation slot is available in the file. The viewer does not trigger a battle ability.','Эта группа есть в файле. Просмотр не запускает боевую способность.');
        else if(group===0)n=tag('A full cycle covers two hexes. One step takes five frames.','Полный цикл занимает две клетки. На одну клетку приходится пять кадров.');
        else if(group===1)n=tag('The taller frame keeps both steam plumes in view.','Увеличенная по высоте область показывает оба клубка пара.');
        else n=tag('Choose a group above. Use the arrow keys to inspect one frame at a time.','Выберите группу и разберите движение по кадрам с помощью стрелок.');
    }else if(mode==='adventure')n=tag('Adventure-map sprites. The left and right encounter pictures are under Portraits & icons.','Графика карты приключений. Картинки боя слева и справа находятся в разделе портретов.');
    else if(mode==='town')n=tag('Follow one lamp from the first moving tread to the rack behind the shutter.','Проследите за фонарём от нижней ступени до держателя за дверцами.');
    else if(mode==='outpost')n=clipId==='key'?tag('Small dwelling icon for the kingdom view.','Малый значок жилища для обзора королевства.'):tag('The flag uses 42 reserved pixels. The selected owner colour is illustrative.','Под флаг отведено 42 пикселя. Цвет владельца показан для примера.');
    else if(clipId==='shared')n=tag('Mechanical and mine immunity apply to both machines. Only the Couatls here can fly.', 'Обе машины невосприимчивы к минам. Значок полёта относится к коатлям.');
    else n=clipId==='mask'?tag('Hover graphics from the mod. The game uses the installed Factory hit areas.','Контуры подсветки из мода. Активные области берутся из установленной Фабрики.'):tag('Each PNG is available in its original size.','Каждый PNG можно сохранить в исходном размере.');
    $('note').textContent=n;
}

function indexed(key){
    const sheet=sprites[key],id=mode==='battle'?Math.abs(group):0;
    const base=sheet.groups.get(id);guard(base,key+' '+id);
    const seq=valveMode()?Array.from({length:Math.max(bank.steam.length,Math.ceil(base.length*1.45))},
         (_,f)=>base[Math.min(base.length-1,Math.floor(f/1.45))]):base;
    return {key,sheet,seq,base,file:bank.defs[key],w:sheet.width,h:sheet.height};
}
function valveMode(){return mode==='battle' && group===-31;}
function jetRecord(){return bank.steam[Math.min(cel,bank.steam.length-1)];}
function bitmap(key){
    const file=bank.images[key];
    return {key,file,w:file.w,h:file.h};
}
function sourceKeys(){
    if(mode==='outpost')return [flagNames[clipId==='build'?0:1]];
    const choices=mode==='marks'?assets[clipId]:changes[mode];
    if(choices.length===2 && who!=='both')return [choices[Number(who)]];
    return choices;
}
function replaceSources(){
    current=sourceKeys().map(mode==='marks'?bitmap:indexed);
    frames=current[0].seq?.length||1;
    guard(current.every(t=>(t.seq?.length||1)===frames),'paired sequence');
    cel%=frames;
    phase=frames===1?0:mode==='town'||mode==='outpost'?4500:mode==='adventure'?5550:rates[Math.abs(group)];
    elapsed=phase*cel/frames;
    const bar=$('scrub');
    bar.max=frames-1;
    for(const k of ['back','play','step','rate','scrub'])$(k).disabled=frames===1;
    $('clock').textContent=frames===1?txt('native'):pad(frames)+' × '+Math.round(phase/frames/pace)+' ms';
    playingStatus();
    notes();files();
    const h=mode==='battle' && group===1?302:180;
    if(screen.height!==h)screen.height=h;
    measure(true);draw();
}
function mark(record){
    if(mode==='battle' && marked)return 'outline';
    if(record.key==='AVGdread')return owner;
    return '';
}
function visibleImage(record,plain=false){
    return record.sheet?record.sheet.surface(record.seq[cel],plain?'':mark(record)):pictures[record.key];
}
function draw(){
    const w=screen.width,h=screen.height;
    const pair=current.length>1;
    ctx.imageSmoothingEnabled=false;
    if(backdrop==='sky'){
        ctx.drawImage(terrain,0,0,416,302,0,h-302,416,302);
    }else{
        ctx.fillStyle=backdrop==='dark'?'#171818':'#383635';
        ctx.fillRect(0,0,w,h);
        if(backdrop==='grid'){
            ctx.fillStyle='#484543';
            for(let y=0;y<h;y+=8)for(let x=(y%16)?8:0;x<w;x+=16)ctx.fillRect(x,y,8,8);
        }
    }
    const names=[];
    for(const [i,t] of current.entries()){
        const img=visibleImage(t);
        const facing=(mode==='battle'||mode==='adventure') && i===1;
        const reversed=mode!=='marks' && Boolean(facing)!==mirror;
        let x=pair?Math.round((i+.5)*w/current.length):w/2;
        let y=round((h-t.h)/2),anchor=round(t.w/2);
        if(mode==='battle'){
            anchor=218;y=h-36-252;
            if(pair)x=i?306:110;
        }
        if(mode==='adventure'){
            if(pair)x=i?258:158;
            y=h-30-t.h;
        }
        if(mode==='town'){
            if(pair)x=i?297:110;
            y=h-6-t.h;
        }
        if(mode==='outpost')y=h-t.h-28;
        ctx.save();ctx.translate(x,y);
        if(reversed)ctx.scale(-1,1);
        ctx.drawImage(img,-anchor,0);
        ctx.restore();
        if(valveMode()){
            // Native two-hex caster centre. The atmospheric layer is independent
            // of the direction of the underlying mirrored creature.
            const id=jetRecord();
            ctx.drawImage(pictures[id],x-64,y+225-36);
            if(i===0){
                const file=bank.images[id];
                $('jetName').textContent='Purge/'+file.name;
                $('jetHash').textContent=file.sha.slice(0,12);
                $('jetHash').title='SHA-256 · '+file.sha;
                $('jetIndex').textContent=txt('frame')+' '+pad(Math.min(cel+1,bank.steam.length))+' / '+bank.steam.length;
                names.push(file.name);
            }
        }
        const label=$('fr'+i);
        if(t.sheet && label){
            const f=t.seq[cel];
            label.textContent=f.name+' · '+f.sw+'×'+f.sh+' (+'+f.left+', +'+f.top+')';
            names.push(f.name);
        }else names.push(t.file.name);
    }
    $('position').value=pad(cel+1)+' / '+pad(frames);
    $('scrub').value=cel;
    $('scrub').setAttribute('aria-valuetext',txt('frame')+' '+(cel+1)+' / '+frames);
    screen.setAttribute('aria-label',names.join(' · '));
    assay.draw();
    changed=false;
}
const round=Math.round;
function measure(reset=false){
    const ap=$('aperture'),width=ap.clientWidth;
    const scale=zoom||width/screen.width;
    const w=round(screen.width*scale),h=round(screen.height*scale);
    screen.style.width=w+'px';
    screen.style.height=h+'px';
    ap.style.minHeight=Math.min(h,160)+'px';
    for(const [i,k] of ['fit','one','two','three','four'].entries())on($(k),i===zoom);
    if(reset){
        ap.scrollLeft=(w-width)/2;
        ap.scrollTop=h>ap.clientHeight?(h-ap.clientHeight)*(mode==='battle'?.73:.5):0;
    }
}
function playingStatus(){
    const go=frames>1 && playing;
    $('playIcon').setAttribute('href',go?'#pause':'#start');
    label($('play'),txt(go?'pause':'play'));
    on($('play'),go);
}
function freeze(to){
    playing=false;
    cel=(to+frames)%frames;
    elapsed=phase*cel/frames;
    draw();playingStatus();
}
function switchPlayback(){
    if(frames===1)return;
    playing=!playing;playingStatus();
}
let stamp=0;
function tick(now){
    const dt=stamp?Math.min(150,now-stamp):0;stamp=now;
    if(playing && phase && !document.hidden){
        elapsed=(elapsed+dt*pace)%phase;
        const n=Math.floor(elapsed*frames/phase);
        if(n!==cel){cel=n;changed=true;}
    }
    if(changed)draw();
    if(!sound.paused)$('needle').style.left=((sound.currentTime/(sound.duration||1))*100)+'%';
    requestAnimationFrame(tick);
}
function save(blob,filename){
    const a=make('a');
    const u=URL.createObjectURL(blob);
    a.href=u;a.download=filename;
    document.body.append(a);a.click();a.remove();
    setTimeout(()=>URL.revokeObjectURL(u),30000);
}
function raw(file){
    const ext=file.name.split('.').pop().toLowerCase();
    const mime={png:'image/png',wav:'audio/wav',def:'application/octet-stream'}[ext];
    save(new Blob([binary(file.data)],{type:mime}),file.name);
}
function exportCel(item){
    const el=visibleImage(item,true);
    const f=item.seq[cel];
    // Always use the actual unmirrored, unselected, full-size source.
    el.toBlob(blob=>save(blob,item.key+'-'+pad(f.id)+'-'+pad(f.j)+'.png'),'image/png');
}
function downloadButton(text,fn,name){
    const btn=button(text,fn,txt('download')+' '+name);
    btn.insertAdjacentHTML('afterbegin','<svg aria-hidden="true"><use href="#save"/></svg>');
    return btn;
}
function files(){
    $('sources').replaceChildren(...current.map((r,i)=>{
        const el=make('div','source'),slot=make('div','file'),header=make('strong','',r.file.name);
        const hash=make('i','',r.file.sha.slice(0,12));
        hash.title='SHA-256 · '+r.file.sha;
        header.append('  ',hash);
        const line=make('span','',r.w+'×'+r.h);
        if(r.sheet)line.textContent+='  ·  '+txt('group')+' '+pad(r.seq[0].id)+'  ·  '+r.base.length;
        slot.append(header,line);
        if(r.sheet){
            const id=make('span');id.id='fr'+i;slot.append(id);
        }
        el.append(slot);
        if(r.sheet)el.append(downloadButton('PNG',()=>exportCel(r),r.file.name+' · PNG'));
        el.append(downloadButton(r.sheet?'DEF':'PNG',()=>raw(r.file),r.file.name));
        return el;
    }));
    if(valveMode()){
        const el=make('div','source'),slot=make('div','file'),header=make('strong');
        const title=make('b'),hash=make('i'),index=make('span');
        title.id='jetName';hash.id='jetHash';index.id='jetIndex';
        header.append(title,'  ',hash);
        slot.append(header,make('span','',txt('release')+' · 128×72'),index);
        el.append(slot,downloadButton('PNG',()=>raw(bank.images[jetRecord()]),txt('release')+' · PNG'));
        $('sources').append(el);
    }
}
function infoText(){
    $('hints').replaceChildren(...[
        tag('Press Space for play or pause, ← and → for single frames, M for mirror and O for the selection edge. Drag the slider or tap the arrows. Pick a portrait to isolate a machine.',
            'Пробел запускает или останавливает цикл. Стрелки ← и → меняют кадр, M отражает изображение, O включает контур выделения. Выберите портрет для просмотра одной машины.'),
        tag('At 1× each native pixel occupies one CSS pixel. Fit adapts the stage to the window. At higher scales, scroll inside the stage to see its edges. The painted Wasteland is an original study for this viewer.',
            'В масштабе 1× каждому пикселю кадра соответствует один CSS-пиксель. Размер по ширине зависит от окна. Прокручивайте увеличенное изображение для просмотра краёв. Фон Пустоши нарисован для этой страницы.'),
        tag('Each frame is decoded from its actual DEF offsets and palette. PNG exports use the full unmirrored canvas with transparent margins and shadow. The background, selection outline and player tint are preview options. The DEF and WAV buttons save the original files unchanged.',
            'Кадры читаются из DEF с исходной палитрой и смещениями. Экспорт PNG сохраняет целый кадр без отражения, с прозрачными полями и тенью. Фон, выделение и цвет игрока служат для просмотра. Кнопки DEF и WAV сохраняют файлы без изменений.'),
        tag('This viewer has its own playback clock. It does not simulate VCMI combat, pauses, pathfinding or event timing. The game shares the front group between capture and release. Only automatic release adds the low steam jets. A separate pose in the Blender film illustrates the occupied mechanism.',
            'Проигрыватель использует собственные интервалы. Он не моделирует бой, паузы, поиск пути и время событий VCMI. В игре захват и выпуск используют общую анимацию. Струи пара снизу появляются только при автоматическом выпуске. Отдельная поза в фильме Blender показывает занятый механизм.'),
        tag('The sounds can be auditioned separately. Audio stays off until you press the speaker. This page works offline and contains no retail game data.',
            'Звуки можно прослушать по отдельности. Для воспроизведения нажмите кнопку динамика. Страница работает без интернета и не содержит файлов коммерческой игры.')
    ].map(n=>make('p','',n)));
}

const sound=new Audio();
function showAudio(){
    const file=bank.sounds[cue];
    if(sound.dataset.cue!==cue){
        sound.pause();sound.src='data:audio/wav;base64,'+file.data;
        sound.dataset.cue=cue;sound.preload='metadata';
    }
    const a=make('span','',file.name+' · '+file.seconds.toFixed(2)+' s');
    $('sample').replaceChildren(a,make('span','','22.05 kHz · mono'));
    label($('wav'),txt('download')+' '+cue+'.wav');
    const sel=$('sounds');
    select(sel,Object.keys(bank.sounds).map(k=>{
        const parts=k.split('.');
        return [k,parts.length===1?txt(k):unitTitle(Number(parts[0]==='copperjaw'))+' · '+txt(parts[1])];
    }),cue);
    const audio=binary(file.data),dv=new DataView(audio.buffer);
    let at=12,read=0;
    while(at+8<=audio.length){
        const len=dv.getUint32(at+4,true);
        if(dv.getUint32(at,false)===0x64617461){read=len;at+=8;break;}
        at+=8+len+(len%2);
    }
    guard(read>=2 && at+read<=audio.length,'sound');
    const points=read/2;const signal=$('signal'),wave=signal.getContext('2d');
    wave.clearRect(0,0,signal.width,signal.height);
    wave.fillStyle='#946744';wave.fillRect(0,signal.height/2,signal.width,1);
    wave.fillStyle='#dca166';
    for(let i=0;i<signal.width;i+=3){
        let max=0,min=0;
        const top=Math.floor((i+3)*points/signal.width);
        for(let j=Math.floor(i*points/signal.width);j<Math.min(points,top);j++){
            const t=dv.getInt16(at+j*2,true)/32768;
            max=Math.max(max,t);min=Math.min(min,t);
        }
        wave.fillRect(i,round(36-34*max),2,Math.max(1,round(34*(max-min))));
    }
    audioStatus();
}
function audioStatus(){
    const active=!sound.paused;
    $('audioIcon').setAttribute('href',active?'#stop':'#audio');
    $('needle').style.display=active?'block':'none';
    on($('listenBtn'),active);label($('listenBtn'),txt(active?'stop':'listen'));
}
async function audition(){
    if(!sound.paused){sound.pause();sound.currentTime=0;return;}
    sound.currentTime=0;
    try{await sound.play();}
    catch(e){if(e.name!=='AbortError')$('sample').textContent=tag('Use the WAV download to listen.','Сохраните WAV для прослушивания.');}
    audioStatus();
}
function locale(v){
    language=v;document.documentElement.lang=language?'ru':'en';
    document.title=unitTitle(0)+tag(' & ',' и ')+unitTitle(1)+' · RusMermaid';
    document.querySelector('h1').replaceChildren(document.createTextNode(unitTitle(0)+' '),
        make('i','',tag('&','и')),document.createTextNode(' '+unitTitle(1)));
    for(const node of document.querySelectorAll('[data-k]'))node.textContent=txt(node.dataset.k);
    for(const id of ['flip','outline','clip','target','owner','rate','ground','scrub','sounds'])label($(id),txt(id));
    label($('step'),txt('next'));label($('back'),txt('prev'));
    $('tabs').setAttribute('aria-label',tag('Views','Разделы'));
    $('subtitle').textContent=txt(bank.study?'draft':'subtitle');
    $('version').textContent='VCMI 1.8  /  v'+bank.version;
    on($('en'),!language);on($('ru'),!!language);
    assay.localise();infoText();showAudio();panels();replaceSources();
}
$('flip').onclick=()=>{mirror=!mirror;on($('flip'),mirror);draw();};
$('outline').onclick=()=>{marked=!marked;on($('outline'),marked);draw();};
$('owner').onchange=e=>{owner=e.target.value;draw();};
$('ground').onchange=e=>{backdrop=e.target.value;draw();};
$('play').onclick=switchPlayback;
$('rate').onchange=e=>{pace=+e.target.value;replaceSources();};
$('scrub').oninput=e=>freeze(+e.target.value);
$('back').onclick=()=>freeze(cel-1);
$('step').onclick=()=>freeze(cel+1);
$('target').onchange=e=>focusUnit(e.target.value);
$('clip').onchange=e=>{
    if(mode==='battle')group=+e.target.value;else clipId=e.target.value;
    cel=0;panels();replaceSources();
};
$('sounds').onchange=e=>{cue=e.target.value;showAudio();};
$('listenBtn').onclick=audition;
$('wav').onclick=()=>raw(bank.sounds[cue]);
sound.addEventListener('play',audioStatus);sound.addEventListener('pause',audioStatus);sound.addEventListener('ended',audioStatus);
$('en').onclick=()=>locale(0);$('ru').onclick=()=>locale(1);
for(const [i,id]of ['fit','one','two','three','four'].entries())$(id).onclick=()=>{zoom=i;measure(true);};
window.addEventListener('resize',()=>measure());
document.addEventListener('visibilitychange',()=>{stamp=0;if(document.hidden)sound.pause();});
document.addEventListener('keydown',e=>{
    if(e.ctrlKey||e.altKey||e.metaKey||e.shiftKey||e.target.matches('input,select,textarea'))return;
    if(e.code==='Space' && !e.target.matches('button,summary'))switchPlayback();
    else if(e.code==='ArrowRight'&&frames>1)freeze(cel+1);
    else if(e.code==='ArrowLeft'&&frames>1)freeze(cel-1);
    else if(e.code==='KeyM'&&!$('flip').hidden)$('flip').click();
    else if(e.code==='KeyO'&&mode==='battle')$('outline').click();
    else return;
    e.preventDefault();
});
const assay=createSampler();
imageReady.then(()=>{
    locale(0);
    document.body.dataset.ready='true';
    requestAnimationFrame(tick);
}).catch(err=>{
    $('note').textContent=err.message;
    $('note').style.color='#ff9473';
    throw err;
});
