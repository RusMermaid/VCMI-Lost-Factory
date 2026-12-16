/* The material inspector works on unmirrored indices in the four DEFs only.
   It neither repaints the main stage nor samples the displayed background. */
function createSampler(){
    let scope='all',selected=1,index=-1,point=null,stamp='',selectedFrame=null;
    const sheet=$('sampleCanvas'),metal=$('metal');
    const dry=sheet.getContext('2d',{alpha:true});
    const buttons={};
    const inside=(k,a,b)=>k>=a && k<b;
    const family=k=>inside(k,8,40)?'gold':inside(k,40,67)?'copper':k<8?'control':'local';
    const rgb=(p,k)=>Array.from(p.subarray(k*3,k*3+3));
    const html=c=>'#'+c.map(x=>x.toString(16).padStart(2,'0')).join('').toUpperCase();
    const equal=(a,b)=>a.every((v,i)=>b[i]===v);
    let lastCombo='';
    function swatch(k) {
        const btn=button('',()=>{
            point=null;index=k;scope='chip';freeze(cel);
        });
        buttons[k]=btn;btn.dataset.index=k;
        return btn
    }
    for(let k=8;k<67;k++)$(k<40?'goldList':'copperList').append(swatch(k));
    for(const key of ['DEVOUR','COPJAW','ADEVOUR','ACOPJAW']){
        guard(equal(sprites.DEVOUR.palette.subarray(8*3,67*3),sprites[key].palette.subarray(8*3,67*3)),'metal register');
    }
    function localise(){
        $('sampleTitle').textContent=tag('Metal colours  ·  Pixel inspector','Металлы  ·  Проверка пикселей');
        $('showAll').textContent=tag('Full colour','Все цвета');
        $('showCopper').textContent=tag('Copper','Медь');
        $('showYellow').textContent=tag('Gold','Золото');
        label($('sampleWho'),tag('Inspect a creature','Выбрать существо'));
        label($('sampleBack'),txt('prev'));label($('sampleStep'),txt('next'));
        label(sheet,tag('Select a pixel. Arrow keys move the sample.','Выберите пиксель. Стрелки перемещают указатель.'));
        $('sampleHelp').textContent=tag(
            'Pick a sprite pixel or a colour below. A dot marks a shade used in this frame. Select Gold or Copper to isolate the matching pixels.',
            'Выберите пиксель или цвет в палитре. Точка отмечает оттенки в этом кадре. Кнопки «Золото» и «Медь» выделяют соответствующие цвета.');
        $('sampleNote').textContent=tag(
            'The 32 gold shades match Juggernaut. The 27 copper shades come from Dreadnought and Automaton. Counts use palette indices. Reflections and blended edges can have their own colours. The source frame keeps its original facing, without the background or separate effects.',
            '32 оттенка золота сверены с джаггернаутом. 27 медных оттенков взяты у дредноута и автоматона. Числа показывают индексы палитры и количество пикселей. У бликов и сглаженных краёв могут быть свои цвета. Кадр показан в исходном направлении, без фона и отдельных эффектов.');
    }
    function title(id,name,total,body) {
        const value=tag(name[0],name[1]);
        const pct=(100*total/body).toFixed(1);
        $(id).replaceChildren(make('strong','',value),make('span','',total+' px  ·  '+(language?pct.replace('.',','):pct)+'%'));
    }
    function draw(){
        metal.hidden=!['battle','adventure'].includes(mode);
        if(metal.hidden || !metal.open)return;
        const unit=who==='both'?selected:Number(who);
        const key=changes[mode][unit];
        const sp=sprites[key];
        const item=current.find(r=>r.key===key);
        guard(item,'assay unit');
        const f=item.seq[cel];
        const labelText=key+' / '+f.id+' / '+f.j;
        const combo=who+' '+language;
        if(combo!==lastCombo){
            select($('sampleWho'),bank.units.map((u,i)=>[i,unitTitle(i)]).filter(([i])=>who==='both'||i===unit),unit);
            $('sampleWho').disabled=who!=='both';
            lastCombo=combo;
        }
        $('sampleBack').disabled=$('sampleStep').disabled=frames<=1;
        $('sampleFrame').textContent=pad(f.id)+'  ·  '+pad(f.j+1)+' / '+pad(item.base.length);
        if(!selectedFrame||stamp!==labelText){
            const ids=sp.indices(f);
            const histogram=new Uint32Array(256);
            for(const k of ids)histogram[k]++;
            const [x,y,w,h]=mode==='adventure'?[0,0,96,64]:f.id===1?[148,4,168,284]:[148,120,168,168];
            let source=new Uint8Array(w*h);
            for(let j=0;j<h;j++)source.set(ids.subarray((y+j)*sp.width+x,(y+j)*sp.width+x+w),j*w);
            const body=histogram.subarray(8).reduce((a,b)=>a+b,0);
            guard(source.reduce((n,k)=>n+(k>=8),0)===body && body>0,'assay bounds');
            if(selectedFrame&&(selectedFrame.key!==key||selectedFrame.f.id!==f.id)){
                point=null;if(scope!=='chip')index=-1;
            }
            selectedFrame={key,f,sp,p:sp.palette,source,histogram,x,y,w,h,body};
            stamp=labelText;
            sheet.width=w;sheet.height=h;
            $('sampleImage').style.maxWidth=w*(mode==='adventure'?5:h===284?2:3)+'px';
        }
        const {source,histogram,w,h,x,y,p,body}=selectedFrame;
        if(index===-1&&!point){
            const skip=scope==='copper'?40:8,stop=scope==='copper'?67:40;
            index=skip;
            for(let k=skip+1;k<stop;k++)if(histogram[k]>histogram[index])index=k;
        }
        if(point)index=source[point[1]*w+point[0]];
        const im=new ImageData(w,h),bytes=im.data;
        for(let j=0;j<source.length;j++){
            const k=source[j];
            if(k<8){bytes[4*j+3]=[0,64,64,128,128,0,127,63][k];continue}
            const use=scope==='all'||scope===family(k)||(scope==='chip'&&k===index);
            if(use){
                bytes[j*4]=p[k*3];bytes[j*4+1]=p[k*3+1];bytes[j*4+2]=p[k*3+2];
            }else{
                const grey=20+Math.round(.045*p[k*3]+.1*p[k*3+1]+.015*p[k*3+2]);
                bytes[j*4]=bytes[j*4+1]=bytes[j*4+2]=grey;
            }
            bytes[j*4+3]=255;
        }
        dry.putImageData(im,0,0);
        for(const [t,k]of [['showYellow','gold'],['showCopper','copper'],['showAll','all']])on($(t),scope===k);
        const sum=(a,b)=>histogram.subarray(a,b).reduce((c,v)=>c+v,0);
        title('yellowTitle',['Gold','Золото'],sum(8,40),body);
        title('bronzeTitle',['Copper','Медь'],sum(40,67),body);
        for(let k=8;k<67;k++){
            const chip=buttons[k];
            const colour=html(rgb(p,k));
            const count=histogram[k];
            chip.style.background=colour;
            chip.classList.toggle('used',count>0);
            on(chip,k===index);label(chip,colour+'   ·   '+count+' px   ·   '+tag('Index ','Индекс ')+k);
        }
        let type=family(index);
        const slot=$('sampleCursor');
        slot.hidden=!point;
        if(point){
            slot.style.left=(100*(point[0]+.5)/w)+'%';
            slot.style.top=(100*(point[1]+.5)/h)+'%';
        }
        const colour=rgb(p,index);
        const names={gold:['Gold','Золото'],copper:['Copper','Медь'],local:['Other sprite colour','Другой цвет'],control:['Control index','Служебный индекс']};
        const freq=histogram[index];
        const coord=point?'  ·  x '+(point[0]+x)+'  y '+(point[1]+y):'';
        $('sampleBlock').style.background=type==='control'?'repeating-linear-gradient(45deg, #352e26, #352e26 4px, #615849 4px, #615849 8px)':html(colour);
        $('sampleRGB').textContent=type==='control'?(index===0?tag('Transparent','Прозрачность'):tag('Shadow or edge','Тень или контур')):
            html(colour)+'  ·  '+colour.join(' ');
        $('sampleMeta').textContent=txtFrom(names[type])+'  ·  '+tag('Index ','Индекс ')+index+(type==='control'?'':'  ·  '+freq+' px');
        $('sampleAt').textContent=key+'.def'+coord;
        function txtFrom(t){return t[language];}
    }
    metal.ontoggle=()=>{if(metal.open&&!metal.hidden)freeze(cel)};
    function chooseType(s){scope=s;index=-1;point=null;freeze(cel)}
    $('showAll').onclick=()=>chooseType('all');
    $('showCopper').onclick=()=>chooseType('copper');
    $('showYellow').onclick=()=>chooseType('gold');
    $('sampleBack').onclick=()=>freeze(cel-1);
    $('sampleStep').onclick=()=>freeze(cel+1);
    $('sampleWho').onchange=()=>{selected=+$('sampleWho').value;freeze(cel)};
    function sample(x,y){
        const {w,h}=selectedFrame;
        point=[Math.max(0,Math.min(w-1,x)),Math.max(0,Math.min(h-1,y))];
        scope='all';freeze(cel);
    }
    sheet.onclick=event=>{
        const rect=sheet.getBoundingClientRect();
        sample(Math.floor((event.clientX-rect.left)*sheet.width/rect.width),Math.floor((event.clientY-rect.top)*sheet.height/rect.height));
    };
    sheet.onkeydown=e=>{
        const movement={ArrowLeft:[-1,0],ArrowRight:[1,0],ArrowUp:[0,-1],ArrowDown:[0,1]}[e.key];
        if(!movement)return;
        const [x,y]=point||[sheet.width>>1,sheet.height>>1];
        e.preventDefault();e.stopPropagation();
        sample(x+movement[0],y+movement[1]);
    };
    return {draw,localise};
}
