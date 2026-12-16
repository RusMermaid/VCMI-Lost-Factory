(function(){
'use strict';
/* Studio viewer. Every detent comes from its own rendered camera or rig pose.
   Each pair changes together. At most a short look-ahead is kept decoded. */
const by=id=>document.getElementById(id);
const ui=JSON.parse(by('dataset').textContent);
by('dataset').remove();
const strings={
  pressure:['Drive','Привод'],driveStudy:['Inspect the drive cycle','Разобрать цикл привода'],
  driveNote:['Each curve uses its own range. Drag either one to move both cameras. Devourer shows the mean local height of eleven bubbles in Blender units. Copperjaw shows travel along the near piston’s axis and the crank angle measured from the rig.','Масштабы графиков разные. Перемещайте указатель на любой кривой, чтобы менять оба кадра. У удильщика-пожирателя показана средняя локальная высота одиннадцати пузырьков в единицах Blender. У удильщика-медночелюста видны ход ближнего поршня по его оси и угол поворота кривошипа.'],
  bubbles:['Bubble height','Высота пузырьков'],stroke:['Piston travel','Ход поршня'],
  pressureTip:['Drag to follow a turn of the crank. Choose one machine to hear it alone.','Потяните для прокрутки. Выберите одну машину, чтобы услышать её отдельно.'],
  driveTime:['3.2 s','3,2 с'],
  series:['Factory · 7B','Фабрика · 7Б'],
  motion:['Motion','Движение'],actionSound:['Original sound for the selected view','Звук выбранной модели'],
  motionTip:['Drag to scrub. Use the cues to jump to a pose.','Потяните для прокрутки. Кнопки ведут к нужным фазам движения.'],
  running:['frames','кадров'],duration:['15.67 s','15,67 с'],pose:['Rig frame','Кадр сцены'],
  Stand:['Idle','Покой'],Lift:['Lift','Подъём'],Travel:['Walk','Шаг'],Stop:['Settle','Посадка'],
  Chomp:['Bite','Укус'],Engulf:['Devour','Поглощение'],Loaded:['Hold','Удержание'],Open:['Release','Выпуск'],
  spin:['Turntable','Вращение'],album:['Photographs','Снимки'],works:['Gantry','Стапель'],
  rigStudy:['Inspect the gait and jaw motion','Разбор шага и движения челюстей'],
  lift:['Body height','Высота корпуса'],spread:['Jaw opening','Раскрытие пасти'],
  swing:['Lantern tilt','Наклон фонаря'],ground:['Feet down','На земле'],
  foreLeft:['Front left','Передняя Л'],foreRight:['Front right','Передняя П'],
  rearLeft:['Rear left','Задняя Л'],rearRight:['Rear right','Задняя П'],
  stride:['One walking cycle','Цикл шага'],
  treadNote:['Select a column to see that step. A gold bar marks a foot on the ground. Body height is the change from frame 1 at the hull pivot. Positive tilt points toward the teeth. Left and right follow the Blender bone names.','Выберите столбец, чтобы увидеть фазу шага. Золотая полоса означает опору на землю. Высота корпуса измерена в точке подвески относительно первого кадра. Положительный наклон фонаря направлен к зубам. Обозначения Л и П соответствуют именам костей в Blender.'],
  controls:['Controls and image notes','Управление и съёмка'],
  credit:['Private fan project · RusMermaid','Частный фанатский проект · RusMermaid'],
  base:['Base','Базовый'],upgrade:['Upgraded','Улучшенный'],pair:['Both','Вместе'],
  plant:['Gantry','Стапель'],annex:['Upgraded Gantry','Улучшенный стапель'],
  names:['Devourer & Copperjaw','Удильщик-пожиратель и Удильщик-медночелюст'],
  nameWorks:['Lantern works','Сборка фонарей'],
  prev:['Previous','Назад'],next:['Next','Вперёд'],play:['Play','Пуск'],pause:['Pause','Пауза'],
  sound:['Sound','Звук'],soundTitle:['Gantry sound · original studio mix','Звук цеха · студийная запись'],
  zoom:['Magnify','Увеличить'],home:['Reset view','Сбросить вид'],full:['Expand view','Развернуть'],small:['Exit expanded view','Свернуть'],
  orbit:['Viewing angle','Угол поворота'],steps:['Loading cycle','Цикл подачи'],mode:['Machines','Машины'],cameras:['View','Вид'],
  position:['Frame','Кадр'],err:['An embedded frame could not be decoded.','Не удалось прочитать кадр.'],
  soundErr:['This browser could not play the sound.','Браузер не смог воспроизвести звук.'],
  preview:['Camera test','Пробная съёмка'],offline:['Offline studio','Офлайн-студия'],
  spinTip:['Drag to turn. Double-click to inspect.','Потяните для поворота. Двойной щелчок увеличит изображение.'],
  slideTip:['Drag across the steps to follow the load.','Проведите по ступеням, чтобы проследить путь фонаря.'],
  photoTip:['Choose a view or swipe between photographs.','Выберите ракурс или пролистайте снимки.'],
  zoomTip:['Drag to pan both views. Reset to see the whole model.','Потяните, чтобы сдвинуть обе камеры. Сброс покажет всю модель.'],
  mobileTip:['Drag across the image. Double tap to zoom.','Проведите по изображению. Двойное касание увеличит его.'],
  note1:['The left and right arrow keys advance one step. Space starts or pauses motion. Use the plus and minus keys to zoom, 0 to reset the camera and F to expand the stage. Escape returns to the standard view.','Стрелки влево и вправо переключают кадры. Пробел включает и останавливает движение. Плюс и минус меняют масштаб, 0 возвращает камеру в исходное положение, F разворачивает просмотр. Esc возвращает обычный вид.'],
  note2:['Each angle comes from a separate Blender render. The photographs keep their original pixel dimensions in WebP. Select one machine to give it the full stage. The turntable starts at the lantern side of the front view.','Каждый ракурс отрисован отдельно в Blender. Размеры снимков в WebP сохранены в исходных пикселях. Выберите одну машину, чтобы развернуть её на всю ширину. Начальный ракурс показывает переднюю часть с фонарём.'],
  note3:['The Gantry runs one 4.5-second loading cycle at the town animation cadence. Motion plays the unit sounds, with Devourer on the left and Copperjaw on the right when paired. Switch to one machine to hear it alone. The studio sequence shows the rig. The separate game viewer reads the packed sprites.','Цикл подачи в цехе длится 4,5 секунды в темпе городской анимации. На вкладке движения в паре слева звучит удильщик-пожиратель, справа удильщик-медночелюст. Выберите одну машину, чтобы услышать её отдельно. В студии показана анимация моделей. Игровые спрайты открываются в отдельном просмотрщике.'],
  turns:['angles','ракурсов'],loads:['steps','кадров'],four:['4.5 s','4,5 с'],six:['6 s','6 с'],
  stamp:['Model study','Детали модели'],legend:['A full revolution','Полный оборот'],
  wild:['One pressure tank','Один резервуар'],gold:['Steam drive','Паровой привод'],
  foot:['Steam feed','Паровая подача'],wheel:['Flywheel drive','Привод с маховиком'],
  Cycle:['Loading cycle','Подача'],Town:['Town view','Из города'],Front:['Front','Спереди'],Rear:['Rear','Сзади'],
  Reveal:['Portrait','Портрет'],Plan:['Top','Сверху'],Side:['Side','Сбоку'],Intake:['Intake','Пасть'],
  Regulator:['Far side','Дальний борт'],Mouth:['Bite','Укус'],Valve:['Drive','Привод'],
  Lens:['Optics','Оптика'],Lamp:['Lantern','Фонарь'],Wireframe:['Wireframe','Сетка']
};
const essays={
  pressure:[
    ['Gel and steam','The gel moves behind the glass while the pump idles. On Copperjaw the crank pin pulls a connecting rod and the slider follows it. Watch for two revolutions as the camera changes angle. The soundtrack plays through two camera passes.'],
    ['Слизь и пар','Пока насос работает вхолостую, за стеклом движется вязкая слизь. У удильщика-медночелюста палец кривошипа ведёт шатун и ползун. За один проход камеры вал делает два оборота. Звуковая дорожка рассчитана на два прохода.']],
  motion:[
    ['From the first step to release','The body rises before the feet advance and settles after the last step. Watch the brief strands between Devourer’s teeth. Copperjaw stays dry. The loaded pose is a studio demonstration. The game tracks captivity in its turn order and log.'],
    ['От первого шага до выпуска','Корпус приподнимается перед первым шагом и проседает после остановки. Между зубами удильщика-пожирателя ненадолго тянутся нити слизи. У удильщика-медночелюста их нет. Поза удержания видна только в студии. В бою за поглощением можно следить по очереди ходов и журналу.']],
  spin:[
    ['Only one tank','Turn both models until the opposite flank comes into view. Devourer carries its gel on one side. On Copperjaw a crank and piston drive the steam chest in the same space.'],
    ['Только один резервуар','Поверните обе машины противоположным бортом. У удильщика-пожирателя сосуд со слизью стоит с одной стороны. У удильщика-медночелюста его место занял паровой механизм с кривошипом и поршнем.']],
  Reveal:[
    ['Warm glass, dark iron','The black lip follows the lower jaw around the hinge. A separate warm lamp hangs from the truss, high enough for the jaws to close below it.'],
    ['Тёплое стекло и тёмное железо','Чернёный обод нижней челюсти огибает шарнир. Над пастью на ферме висит тёплый фонарь. Под ним достаточно места для движения челюстей.']],
  Plan:[
    ['Four fitted plates','Two copper panels cross two gold ones. Steel joins run between them on Devourer. Follow the darker seams along Copperjaw’s reinforced cheeks.'],
    ['Четыре подогнанные пластины','Две медные панели расположены по диагонали, как и две золотые. У удильщика-пожирателя между ними видна сталь. У удильщика-медночелюста тёмные швы продолжаются вдоль усиленных щёк.']],
  Side:[
    ['The load path','The wide stance leaves space for the belly to drop as the machine settles. The short rods on the knees travel with the feet.'],
    ['Опора корпуса','Широко поставленные ноги оставляют место под корпусом. Он опускается, когда машина останавливается. Короткие тяги на коленях движутся вместе со стопами.']],
  Front:[
    ['Room to close','Look across the two ranks of teeth. Opposing points are offset so they can pass one another as the jaws shut.'],
    ['Смыкание челюстей','Рассмотрите два ряда зубов. Острия верхних и нижних зубов смещены. Каждый зуб проходит в промежуток противоположного ряда.']],
  Intake:[
    ['Down the throat','The upgrade has a small pocket of banked heat deep in the mouth. The light stays behind the jaws throughout the bite.'],
    ['В глубине пасти','У улучшенной машины в глубине пасти чуть видны тлеющие угли. Их свет остаётся за челюстями на протяжении всего укуса.']],
  Regulator:[
    ['Opposite fittings','The far side carries the regulator. Compare the joint housings and the braces between the forelegs and the pivot.'],
    ['Другой борт','На дальнем борту виден регулятор. Сравните корпуса шарниров и распорки между передними ногами и осью челюстей.']],
  Rear:[
    ['Paired exhausts','The stacks lean clear of the centre truss. The base has darker steel collars. Reinforced gold bands circle the upgraded copper stacks.'],
    ['Парные трубы','Трубы стоят по сторонам от центральной фермы. У базовой машины манжеты из тёмной стали. Медные трубы улучшенной машины стянуты золотыми кольцами.']],
  Valve:[
    ['Under pressure','The sealed gel vessel feeds the bite through short lines. Its replacement exposes a moving crank, a bright sliver of the steam chamber and dark bearing faces.'],
    ['Под давлением','Короткие трубки ведут от герметичного сосуда со слизью к челюсти. На его месте у улучшенной машины видны кривошип, светлая кромка паровой камеры и тёмные опоры.']],
  Mouth:[
    ['Halfway through a bite','Two short strands pull between Devourer’s teeth. Ten teeth carry gold tips and ten keep their steel finish. Copperjaw has twenty gold teeth and a blackened rim.'],
    ['Во время укуса','Между зубами удильщика-пожирателя тянутся две нити слизи. На десяти зубах золотые наконечники, остальные десять стальные. У удильщика-медночелюста все двадцать зубов золотые, а обод чернёный.']],
  Lens:[
    ['A ring around the light','A recessed bezel separates the bright mantle from its segmented reflector. On the battlefield that ring leaves a dark edge around a tiny bright point.'],
    ['Кольцо вокруг огня','Утопленная оправа отделяет яркий центр от секций отражателя. В бою вокруг крошечной светлой точки остаётся тёмная кромка.']],
  Lamp:[
    ['Light on a hinge','Copper ribs carry the orange glass. A blackened frame protects the first lamp, and gold braces protect the second. Both lamps swing on their own pivots.'],
    ['Фонарь на шарнире','Внутри клетки находится источник тёплого света. Медь сочетается с чернёной оправой у первого фонаря и золотыми распорками у второго. Оба фонаря качаются на собственных осях.']],
  Wireframe:[
    ['Editable metalwork','The scene keeps the jaws, feet, truss and lamp on separate controls. The two Blender masters include the joints, mesh bevels, surface maps and animation curves.'],
    ['Устройство модели','У челюстей, ног, фермы и фонаря отдельные элементы управления. В сценах Blender сохранены шарниры, фаски, карты поверхностей и кривые анимации.']],
  Cycle:[
    ['Watch the top landing','The carrier rises on a level tread. A comb takes the cage at the upper landing. The shutter receives it and the magazine indexes as the next light enters below.'],
    ['Следите за верхней площадкой','Фонарь поднимается на горизонтальной ступени. Наверху гребёнка подхватывает клетку и передаёт её за створки. Накопитель поворачивается, внизу появляется новый фонарь.']],
  Town:[
    ['A covered loading bay','The projecting bays keep the full incline visible from the town camera. The repeating curved roofs mark the space above the landing where lanterns wait for assembly.'],
    ['Крытый погрузочный пролёт','Из города виден весь наклонный путь. Под выступающими сводами над верхней площадкой фонари ждут сборки.']],
  WorksFront:[
    ['Keeping the treads level','The paired chains carry eighteen platforms around the loop. A lantern can stand upright all the way to the upper gate.'],
    ['Горизонтальные ступени','Две цепи несут восемнадцать площадок по замкнутому пути. Фонарь стоит ровно до самых верхних ворот.']],
  WorksRear:[
    ['Behind the magazine','Follow the drive back from the landing. The upgraded workshop adds a flywheel, taller stacks and a reinforced frame around the machinery.'],
    ['За накопителем','Проследите за приводом от верхней площадки. У улучшенного цеха появились маховик, высокие трубы и усиленная рама вокруг механизма.']]
};
const stage=by('stage'),rail=by('frame'),motor=by('motor');
const figures=[by('left'),by('right')];
const panels=figures.map(f=>f.querySelector('.panel'));
const forAll=(sel,fn)=>document.querySelectorAll(sel).forEach(fn);
const clamp=(v,b)=>Math.max(-b,Math.min(b,v)),wrap=(i,n)=>((i%n)+n)%n;
let lang=0,scene='spin',mode=innerWidth<600?0:2,rotation=0,album=0,room=0,tick=0;
let zoom=0,dx=0,dy=0,motion=false,sound=false,soundReady=false,full=false,lastTick=0;
let pointer=null,lastTap=null,serial=0,soundSerial=0,request=0;
const levels=[1,1.5,2,3,4];
const t=k=>strings[k][lang],sides=()=>mode===2?[0,1]:[mode];
const dwelling=()=>scene==='works';
const action=()=>scene==='motion';
const drive=()=>scene==='pressure';
let spinValve=0;
const playable=()=>action()||drive()||(dwelling()&&room===0);
const gallery=new Map(ui.poses.map(row=>[row[0],row]));
const sequence=ui.edit.map(key=>gallery.get(key));
const cuts={Stand:0,Lift:24,Travel:33,Stop:93,Chomp:103,Engulf:142,Loaded:162,Open:194};
const mixKeys=['Devourer','Copperjaw','Pair'];
let take=0;
function phase(){
  const f=sequence[take][0];
  return f<=24?'Stand':f<55?'Lift':f<75?'Travel':f<85?'Stop':f<129?'Chomp':f<185?'Engulf':f<201?'Loaded':'Open';
}
function setFrame(pos){
  if(drive())spinValve=pos;
  else if(action())take=pos;
  else if(dwelling())tick=pos;
  else rotation=pos;
}
const moving=()=>scene==='spin'||playable();
const list=()=>drive()?ui.chamber:scene==='spin'?ui.spin:action()?sequence:dwelling()?ui.drive:ui.album;
const index=()=>drive()?spinValve:scene==='spin'?rotation:action()?take:dwelling()?(room===0?tick:room-1):album;
const row=()=>dwelling()&&room>0?ui.works[room-1]:list()[index()];
const length=()=>moving()?list().length:dwelling()?1+ui.works.length:ui.album.length;
const rate=()=>drive()?30:scene==='spin'?20:action()?15:20/3;
const creatureName=i=>lang?(i?'Удильщик-медночелюст':'Удильщик-пожиратель'):(i?'Copperjaw':'Devourer');
const label=i=>dwelling()?t(i?'annex':'plant'):creatureName(i);
const view=()=>drive()?'pressure':moving()?(scene==='spin'?'spin':action()?'motion':'Cycle'):row()[0];
const choose=(el,yes)=>el.setAttribute('aria-pressed',String(yes));
function name(id,key){const el=by(id);el.title=t(key);el.setAttribute('aria-label',el.title)}
function button(id,fn){by(id).addEventListener('click',fn)}
function fault(k){by('fault').hidden=!k;if(k)by('fault').textContent=t(k)}
function pan(x=0,y=0){
  const scale=levels[zoom];
  const p=panels[sides()[0]],lens=p.parentElement;
  const maxX=Math.max(0,(scale*p.offsetWidth-lens.clientWidth)/2);
  const maxY=Math.max(0,(scale*p.offsetHeight-lens.clientHeight)/2);
  dx=clamp(x,maxX);dy=clamp(y,maxY);
  panels.forEach(panel=>panel.style.transform='translate('+dx+'px,'+dy+'px) scale('+scale+')');
}
function changeZoom(z,point){
  let ratio=levels[z]/levels[zoom];
  const x=point?point.x:0,y=point?point.y:0;
  zoom=z;
  stage.classList.toggle('zoom',!!z);
  by('plus').querySelector('span').textContent=levels[zoom]+'×';
  pan(dx*ratio+x*(1-ratio),dy*ratio+y*(1-ratio));
  hint()
}
function hint(){
  const compact=matchMedia('(pointer: coarse)').matches;
  by('instruction').textContent=t(zoom?'zoomTip':compact?'mobileTip':!moving()?'photoTip':scene==='spin'?'spinTip':action()?'motionTip':drive()?'pressureTip':'slideTip');
}
function theater(value){
  full=value;
  document.body.classList.toggle('theater',full);choose(by('expand'),full);
  name('expand',full?'small':'full');
  if(full&&document.documentElement.requestFullscreen){
    document.documentElement.requestFullscreen().catch(()=>{});
  }else if(!full&&document.fullscreenElement)document.exitFullscreen().catch(()=>{});
  window.scrollTo(0,0);pan(dx,dy)
}
document.addEventListener('fullscreenchange',()=>{if(full&&!document.fullscreenElement)theater(false)});
addEventListener('resize',()=>pan(dx,dy));

/* Blob URLs keep large payloads out of DOM attributes. */
const urls=new Map(),warm=new Map();
function local(src,mime){
  const bytes=atob(src),a=new Uint8Array(bytes.length);
  for(let i=0;i<a.length;i++)a[i]=bytes.charCodeAt(i);
  return URL.createObjectURL(new Blob([a],{type:mime}));
}
function origin(key){
  if(!urls.has(key))urls.set(key,local(ui.media[key][1],'image/webp'));
  return urls.get(key)
}
function get(key){
  let task=warm.get(key);
  if(task)warm.delete(key);
  else{
    const img=new Image();
    img.draggable=false;img.decoding='async';
    img.src=origin(key);
    task=img.decode().then(()=>{
      if(img.naturalWidth!==ui.media[key][0])throw Error(key);
      return img
    });
    task.catch(()=>{})
  }
  warm.set(key,task);
  while(warm.size>16)warm.delete(warm.keys().next().value);
  return task
}
function nextFew(){
  if(!moving()||length()<2)return;
  for(let k of (motion?[1,2,3]:[1,-1]))for(let side of sides()){
    get(list()[wrap(index()+k,length())][side+1])
  }
}
const footKeys=['foreLeft','foreRight','rearLeft','rearRight'];
const walk=Array.from({length:20},(_,i)=>55+i);
const ground=(side,f)=>ui.rig[mixKeys[side]][f][3];
const node=(type,cls,content)=>{
  const el=document.createElement(type);
  if(cls)el.className=cls;
  if(content!==undefined)el.textContent=content;
  return el
};
function footChart(side,name){
  const box=node('section','stepMap');
  box.append(node('h4','',t('stride')+' · '+name));
  const bars=node('div','steps');
  for(let h=0;h<2;h++){
    const part=node('div','ten');
    const labels=node('div','legLabels');
    labels.append(node('span','',t('position')),...footKeys.map(k=>node('span','',t(k))));
    part.append(labels);
    for(let f of walk.slice(h*10,h*10+10)){
      const feet=ground(side,f);
      const marks=footKeys.filter((k,i)=>feet&(1<<i));
      const btn=node('button','sample');
      btn.dataset.rigFrame=f;
      btn.title=t('pose')+' '+f+' · '+marks.map(t).join(', ');
      btn.setAttribute('aria-label',btn.title);btn.setAttribute('aria-pressed','false');
      btn.addEventListener('click',()=>seek(sequence.findIndex(a=>a[0]===f)));
      btn.addEventListener('keydown',e=>{
        if(e.key!=='ArrowLeft'&&e.key!=='ArrowRight')return;
        e.stopPropagation();e.preventDefault();
        const next=55+wrap(f-55+(e.key==='ArrowLeft'?-1:1),20);
        const peer=bars.querySelector('[data-rig-frame="'+next+'"]');
        peer.focus({preventScroll:true});peer.click()
      });
      btn.append(node('span','',String(f)));
      for(let i=0;i<4;i++)btn.append(node('i',feet&(1<<i)?'down':''));
      part.append(btn)
    }
    bars.append(part)
  }
  box.append(bars);
  return box
}
function rigLayout(){
  by('rigStudy').hidden=!action();
  if(!action())return;
  const readings=by('rigReadings'),charts=by('rigTread');
  readings.replaceChildren();charts.replaceChildren();
  for(const id of sides()){
    const box=node('section','gauge');
    const head=node('h3','',label(id));
    const position=node('span','');
    position.id='pose'+id;head.append(position);
    box.append(head);
    const fields=node('dl','');
    for(const name of ['lift','spread','swing','ground']){
      const row=node('div',''),val=node('dd','');
      val.id=name+id;row.append(node('dt','',t(name)),val);
      fields.append(row)
    }
    box.append(fields);
    readings.append(box)
  }
  if(mode===2&&walk.every(f=>ground(0,f)===ground(1,f)))charts.append(footChart(0,t('names')));
  else for(const id of sides())charts.append(footChart(id,label(id)))
}
function rigReadings(f){
  if(!action())return;
  const fmt=(v,signed=false)=>(v<0?'−':v>0&&signed?'+':'')+Math.abs(v).toFixed(1).replace('.',lang?',':'.');
  for(const side of sides()){
    const [lift,angle,tilt,pads]=ui.rig[mixKeys[side]][f];
    by('pose'+side).textContent=t('pose')+' '+String(f).padStart(3,'0');
    by('lift'+side).textContent=fmt(lift,true)+'%';
    by('spread'+side).textContent=fmt(angle)+'°';
    by('swing'+side).textContent=fmt(tilt,true)+'°';
    const legs=footKeys.filter((k,i)=>pads&(1<<i));
    const text=legs.map(t).join(', ');
    const cell=by('ground'+side);
    cell.textContent=legs.length+' / 4';cell.title=text;
    cell.setAttribute('aria-label',text)
  }
  forAll('#rigTread button',b=>choose(b,Number(b.dataset.rigFrame)===f))
}
let liveCurves=[];
function driveLayout(){
  const root=by('chamberReadings');
  by('driveStudy').hidden=!drive();
  root.replaceChildren();liveCurves=[];
  if(!drive())return;
  const vector=(kind,css)=>{
    const el=document.createElementNS('http://www.w3.org/2000/svg',kind);
    if(css)el.setAttribute('class',css);
    return el
  };
  for(const side of sides()){
    const family=node('section','pressurePlot'),title=label(side);
    const curve=node('div','curve'),header=node('div'),gauge=node('output'),plot=node('div','cursorRail');
    const tag=t(side?'stroke':'bubbles');
    family.append(node('h3',null,title),curve);
    if(side===0)curve.style.setProperty('--tone','#cbd68c');
    header.append(node('span',null,tag),gauge);curve.append(header,plot);
    const data=ui.chamber.map(([i])=>ui.gauges[i][side?2:0]);
    const high=Math.max(...data),low=Math.min(...data);
    const ys=data.map(v=>86-76*(v-low)/Math.max(high-low,1e-8));
    const n=Math.max(1,data.length-1),xs=data.map((_,i)=>100*i/n);
    const svg=vector('svg'),path=vector('polyline','trace'),line=vector('line','cursor');
    svg.setAttribute('preserveAspectRatio','none');
    svg.setAttribute('viewBox','0 0 100 96');svg.setAttribute('aria-hidden','true');
    path.setAttribute('points',xs.map((x,i)=>x+','+ys[i]).join(' '));
    line.setAttribute('y1',0);line.setAttribute('y2',96);
    svg.append(path,line);
    const dot=node('div','dot'),control=node('input');control.type='range';
    control.min=0;control.max=data.length-1;control.step=1;
    control.setAttribute('aria-label',title+' · '+tag);
    control.addEventListener('input',()=>seek(Number(control.value)));
    control.addEventListener('keydown',e=>{
      if(['ArrowRight','ArrowLeft','ArrowDown','ArrowUp','Home','End'].includes(e.key))e.stopPropagation()
    });
    plot.append(svg,dot,control);root.append(family);
    liveCurves.push({side,line,dot,control,gauge,xs,ys})
  }
}
function driveReadings(frame){
  if(!drive())return;
  const values=ui.gauges[frame],number=(v,d)=>v.toFixed(d).replace('.',lang?',':'.');
  for(const {side,line,dot,control,gauge,xs,ys} of liveCurves){
    const x=xs[spinValve];
    line.setAttribute('x1',x);line.setAttribute('x2',x);
    dot.style.left=x+'%';dot.style.top=(100*ys[spinValve]/96)+'%';
    gauge.textContent=side?number(values[2],4)+' · '+number(values[1],1)+'°':number(values[0],4);
    control.value=spinValve;
    control.setAttribute('aria-valuetext',String(spinValve+1)+' / '+length()+' · '+gauge.textContent)
  }
}
function readings(){
  if(!moving())return;
  const i=index(),count=length();
  rail.value=i;
  rail.style.setProperty('--point',(100*i/Math.max(1,count-1)).toFixed(2)+'%');
  by('spot').textContent=scene==='spin'?(3*ui.spin[rotation][0])+'°':String(i+1).padStart(2,'0')+' / '+count;
  if(action()){
    const which=phase();
    const track=by('shelf');
    for(const btn of track.children){
      const yes=btn.dataset.view===which;
      if(yes&&track.dataset.active!==which){
        if(!track.hidden&&track.clientWidth>0){
          const x=btn.offsetLeft-track.offsetLeft;
          if(x<track.scrollLeft||x+btn.offsetWidth>track.scrollLeft+track.clientWidth){
            track.scrollLeft=x-(track.clientWidth-btn.offsetWidth)/2
          }
        }
        track.dataset.active=which
      }
      choose(btn,yes)
    }
    const id=t('pose')+' '+String(row()[0]).padStart(3,'0');
    by('stat').textContent='1152 × 1152 · '+id+' · '+t('duration');
    rail.title=t(which)+' · '+id;
  }else if(drive()){
    const id=t('pose')+' '+String(1+row()[0]%48*.5).replace('.',lang?',':'.');
    by('stat').textContent='960 × 960 · '+id+' · '+t('driveTime');
    rail.title=id
  }else rail.title=t(dwelling()?'steps':'orbit');
  rail.setAttribute('aria-valuetext',by('spot').textContent+(action()||drive()?' · '+rail.title:''))
}
function paint(){
  const target=row(),token=++serial,ids=sides();
  readings();
  stage.setAttribute('aria-busy','true');
  Promise.all(ids.map(side=>get(target[side+1]))).then(images=>{
    if(serial!==token)return;
    images.forEach((img,i)=>{
      const side=ids[i],panel=panels[side];
      img.id=side?'b':'a';img.alt=label(side)+' · '+t(view());img.dataset.key=target[side+1];
      if(panel.firstElementChild!==img)panel.replaceChildren(img);
    });
    rigReadings(target[0]);driveReadings(target[0]);stage.setAttribute('aria-busy','false');stage.dataset.ready=String(token);
    nextFew();
  }).catch(()=>{if(serial===token){stop();fault('err');stage.setAttribute('aria-busy','false')}})
}
function audioButtons(){
  choose(by('audio'),sound);name('audio',action()||drive()?'actionSound':'soundTitle');
  by('audio').querySelector('span').textContent=t('sound')
}
function playButton(){
  name('play',motion?'pause':'play');by('play').querySelector('use').setAttribute('href',motion?'#sym-pause':'#sym-go');
  choose(by('play'),motion)
}
function stop(){
  motion=false;soundReady=false;soundSerial++;motor.pause();cancelAnimationFrame(request);playButton()
}
function sync(){
  let mark=++soundSerial;
  soundReady=false;motor.pause();
  if(!motion||!playable()||!sound)return;
  const key=drive()?'Drive-'+mixKeys[mode]:action()?mixKeys[mode]:'Gantry';
  if(motor.dataset.track!==key){
    const tag='sound/'+key;
    if(!urls.has(tag))urls.set(tag,local(drive()?ui.engine[mixKeys[mode]]:action()?ui.mixes[key]:ui.sound,'audio/wav'));
    motor.src=urls.get(tag);motor.dataset.track=key;
  }
  motor.currentTime=index()/rate();
  motor.play().then(()=>{if(mark===soundSerial)soundReady=true}).catch(()=>{
    if(mark===soundSerial){sound=false;audioButtons();fault('soundErr')}
  })
}
function run(now){
  if(!motion)return;
  const n=length();
  const to=soundReady?Math.floor(motor.currentTime*rate()+.0001)%n:Math.floor((now-lastTick)*rate()/1000)%n;
  // A slow device gets a complete matched pair before another is requested.
  if(to>=0&&to!==index()&&stage.getAttribute('aria-busy')!=='true'){
    setFrame(to);
    paint()
  }
  request=requestAnimationFrame(run)
}
function toggle(){
  if(!moving()||length()<=1)return;
  if(motion){stop();return}
  motion=true;lastTick=performance.now()-index()*1000/rate();playButton();nextFew();sync();
  request=requestAnimationFrame(run)
}
function clickSound(){
  if(!playable())return;
  sound=!sound;audioButtons();fault(null);
  if(sound&&!motion)toggle();
  else{lastTick=performance.now()-index()*1000/rate();sync()}
}
function seek(pos){
  stop();
  let i=wrap(pos,length());
  if(moving()){setFrame(i);paint()}
  else {if(dwelling())room=i;else album=i;layout(true)}
}
function step(n){seek((!moving()&&dwelling()?room:index())+n)}
function camera(k){stop();if(dwelling())room=k;else album=k;layout(true)}
function reset(){
  stop();zoom=0;dx=dy=0;
  if(scene==='spin')rotation=0;
  if(action())take=0;
  if(drive())spinValve=0;
  if(dwelling()&&room===0)tick=0;
  layout(false)
}
function shelf(reveal){
  const wrap=by('shelf');
  wrap.hidden=scene==='spin'||drive();
  const keys=action()?Object.keys(cuts):dwelling()?['Cycle',...ui.works.map(a=>a[0])]:ui.album.map(a=>a[0]);
  const old=wrap.querySelector('button:focus');
  const active=action()?keys.indexOf(phase()):dwelling()?room:album;
  if(wrap.dataset.scene!==scene){
    wrap.replaceChildren();
    wrap.dataset.scene=scene;wrap.dataset.active='';
    keys.forEach((key,i)=>{
      let btn=document.createElement('button');
      btn.dataset.view=key;btn.addEventListener('click',()=>action()?seek(cuts[key]):camera(i));wrap.append(btn)
    })
  }
  Array.from(wrap.children).forEach((btn,i)=>{btn.textContent=t(keys[i]);choose(btn,i===active)});
  if(!wrap.hidden){
    let btn=wrap.children[active];
    if(old&&old!==btn&&reveal)btn.focus({preventScroll:true});
    if(btn.offsetLeft-wrap.offsetLeft<wrap.scrollLeft||btn.offsetLeft-wrap.offsetLeft+btn.offsetWidth>wrap.scrollLeft+wrap.clientWidth){
      wrap.scrollLeft=btn.offsetLeft-wrap.offsetLeft-(wrap.clientWidth-btn.offsetWidth)/2
    }
  }
}
function layout(reveal){
  fault(null);
  document.documentElement.lang=lang?'ru':'en';
  forAll('[data-t]',el=>el.textContent=t(el.dataset.t));
  forAll('[data-scene]',el=>choose(el,el.dataset.scene===scene));
  choose(by('ru'),lang===1);choose(by('en'),lang===0);
  by('name').textContent=t(dwelling()?'nameWorks':'names');
  by('edition').textContent=t(ui.pilot?'preview':'offline');
  by('tail').textContent=dwelling()?(lang?'Стапель · 7Б':'Gantry · 7B'):creatureName(0)+' · '+creatureName(1);
  document.title=by('name').textContent+' · RusMermaid · '+(lang?'Студия':'Studio');
  by('shelf').setAttribute('aria-label',t('cameras'));
  by('pick').setAttribute('aria-label',t(dwelling()?'works':'mode'));
  forAll('[data-mode]',el=>{
    const i=Number(el.dataset.mode);choose(el,i===mode);
    el.textContent=i===2?t('pair'):dwelling()?t(i?'upgrade':'base'):label(i)
  });
  shelf(reveal);rigLayout();driveLayout();
  stage.classList.toggle('solo',mode!==2);
  stage.setAttribute('aria-label',t(view()));
  figures.forEach((fig,i)=>{
    fig.hidden=mode!==2&&mode!==i;
    fig.querySelector('strong').textContent=label(i);
    fig.querySelector('em').textContent=t(dwelling()?(i?'wheel':'foot'):(i?'gold':'wild'))
  });
  const key=view(),story=dwelling()&&['Front','Rear'].includes(key)?'Works'+key:key;
  const text=essays[story][lang];
  by('topic').textContent=text[0];by('remark').textContent=text[1];
  by('notesText').replaceChildren(...['note1','note2','note3'].map(k=>{const p=document.createElement('p');p.textContent=t(k);return p}));
  by('audio').hidden=!(playable()&&length()>1);
  by('info').hidden=moving();
  by('info').textContent=moving()?'':t(key)+' · '+(dwelling()?room+1:album+1)+' / '+length();
  by('rail').hidden=by('play').hidden=!moving();
  by('play').disabled=by('previous').disabled=by('next').disabled=length()<=1;
  rail.disabled=length()<=1;rail.max=Math.max(1,length()-1);
  name('frame',action()||drive()?'position':dwelling()?'steps':'orbit');name('previous','prev');name('next','next');
  name('plus','zoom');name('home','home');name('expand',full?'small':'full');audioButtons();playButton();
  let edges=Array.from(new Set(sides().map(side=>ui.media[row()[side+1]][0])));
  let stat=edges.map(e=>e+' × '+e).join(' / ');
  if(moving())stat+=' · '+length()+' '+t(action()||drive()?'running':dwelling()?'loads':'turns')+(ui.pilot?'':' · '+t(drive()?'driveTime':action()?'duration':dwelling()?'four':'six'));
  by('stat').textContent=stat;
  if(reveal){dx=dy=0;zoom=0}
  changeZoom(zoom);paint()
}
forAll('[data-scene]',btn=>btn.addEventListener('click',()=>{
  stop();scene=btn.dataset.scene;layout(true)
}));
forAll('[data-mode]',btn=>btn.addEventListener('click',()=>{
  mode=Number(btn.dataset.mode);layout(false);
  if((action()||drive())&&motion&&sound){lastTick=performance.now()-index()*1000/rate();sync()}
}));
button('en',()=>{lang=0;layout(false)});button('ru',()=>{lang=1;layout(false)});
button('previous',()=>step(-1));button('next',()=>step(1));button('play',toggle);
button('audio',clickSound);button('plus',()=>changeZoom((zoom+1)%levels.length));button('home',reset);
button('expand',()=>theater(!full));rail.addEventListener('input',()=>seek(Number(rail.value)));
document.addEventListener('visibilitychange',()=>{if(document.hidden)stop()});
stage.addEventListener('pointerdown',e=>{
  const el=e.target.closest('.lens');
  if(!el||!e.isPrimary||e.button!==0)return;
  stop();stage.focus({preventScroll:true});
  pointer={id:e.pointerId,el,x:e.clientX,y:e.clientY,dx,dy,first:index(),moved:false};
  stage.setPointerCapture(e.pointerId);stage.classList.add('drag')
});
stage.addEventListener('pointermove',e=>{
  if(!pointer||pointer.id!==e.pointerId)return;
  let x=e.clientX-pointer.x,y=e.clientY-pointer.y;
  if(Math.abs(x)+Math.abs(y)>6)pointer.moved=true;
  if(zoom)pan(pointer.dx+x,pointer.dy+y);
  else if(moving()){
    let steps=Math.round(-x*length()/Math.max(260,pointer.el.clientWidth*1.32));
    let i=wrap(pointer.first+steps,length());
    if(i!==index())seek(i)
  }
});
function release(e,canceled){
  if(!pointer||pointer.id!==e.pointerId)return;
  let down=pointer;pointer=null;stage.classList.remove('drag');
  if(canceled)return;
  let x=e.clientX-down.x;
  if(down.moved){
    lastTap=null;
    if(!moving()&&!zoom&&Math.abs(x)>Math.max(32,down.el.clientWidth*.08))step(x<0?1:-1);
    return
  }
  const now=performance.now();
  if(lastTap&&now-lastTap.time<340&&Math.hypot(e.clientX-lastTap.x,e.clientY-lastTap.y)<28){
    const r=down.el.getBoundingClientRect();
    changeZoom(zoom?0:2,{x:e.clientX-(r.left+r.right)/2,y:e.clientY-(r.top+r.bottom)/2});
    lastTap=null
  }else lastTap={time:now,x:e.clientX,y:e.clientY}
}
stage.addEventListener('pointerup',e=>release(e,false));
stage.addEventListener('pointercancel',e=>release(e,true));
stage.addEventListener('lostpointercapture',e=>release(e,true));
document.addEventListener('keydown',e=>{
  if(e.altKey||e.metaKey||e.ctrlKey)return;
  let k=e.key;
  if(k==='Escape'){if(full)theater(false);else if(zoom)changeZoom(0);else stop();return}
  if(k===' '&&e.target.closest('button,summary'))return;
  if(k==='ArrowLeft'||k==='ArrowRight')step((k==='ArrowRight'?1:-1)*(e.shiftKey&&moving()?5:1));
  else if(k===' '&&moving())toggle();
  else if(k==='+'||k==='=')changeZoom(Math.min(levels.length-1,zoom+1));
  else if(k==='-')changeZoom(Math.max(0,zoom-1));
  else if(k==='Home'||k==='0')reset();
  else if(k==='f'||k==='F')theater(!full);
  else return;
  e.preventDefault()
});
layout(false);
})();
