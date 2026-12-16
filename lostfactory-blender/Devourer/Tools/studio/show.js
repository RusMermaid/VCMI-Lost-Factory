async ({art,stats,lamps}) => {
 const pictures={};
 for(const [k,url] of Object.entries(art)){let img=new Image;img.src=url;await img.decode();pictures[k]=img}
 let c=document.querySelector("canvas"), x=c.getContext('2d'),result={};
 function start(w,h){c.width=w;c.height=h;x.imageSmoothingEnabled=true;x.imageSmoothingQuality="high";x.fillStyle='#030303';x.fillRect(0,0,w,h)}
 function publish(p){result[p]=c.toDataURL('image/png').split(',')[1]}
 // Use the transparent Cycles pass to put studio steam behind the hull.
 // Sample only the paired exhaust plumes, well above the metal collars.
 function layer(w,h){
   const plate=document.createElement('canvas');plate.width=w;plate.height=h;
   const brush=plate.getContext('2d');brush.imageSmoothingQuality='high';return [plate,brush];
 }
 function workshop(id,left,top,size) {
   const clean=pictures[id+'-pose'];
   const [mat,p]=layer(650,600);
   p.drawImage(pictures[id+'-transparent'],370,56,650,600,0,0,650,600);
   p.globalCompositeOperation='destination-in';
   let mask=p.createLinearGradient(0,0,0,600);
   for(const [q,t] of [[0,0],[.24,1],[.66,1],[1,0]])mask.addColorStop(q,'rgba(0,0,0,'+t+')');
   p.fillStyle=mask;p.fillRect(0,0,650,600);
   mask=p.createLinearGradient(0,0,650,0);
   for(const [q,t] of [[0,0],[.18,1],[.83,1],[1,0]])mask.addColorStop(q,'rgba(0,0,0,'+t+')');
   p.fillStyle=mask;p.fillRect(0,0,650,600);
   const [atmos,q]=layer(c.width,c.height);
   q.translate(left,top);q.scale(size/1000,size/1000);
   function fog(cx,cy,w,h,rotation,opacity,blur) {
      q.save();q.translate(cx,cy);q.rotate(rotation);
      q.filter='blur('+blur*size/1000+'px)';q.globalAlpha=opacity;
      q.drawImage(mat,-w/2,-h/2,w,h);q.restore();
   }
   fog(421,444,1170,822, .22,.49,10);
   fog(657,452, 880,615, .70,.40, 5);
   fog(248,485, 654,580,-.93,.32, 3);
   fog(605,617,1014,553,-.42,.27, 6);
   fog(383,629, 730,533,-1.2,.23, 3);
   fog(470,815, 928,310, .05,.13,12);
   q.setTransform(1,0,0,1,0,0);
   x.save();
   x.globalCompositeOperation='screen';x.drawImage(atmos,0,0);
   x.globalCompositeOperation='source-over';
   x.drawImage(clean,left,top,size,size);
   // Centre the optical bloom at the projected light source in each pose.
   let [cx,cy]=lamps[id];cx=left+size*cx;cy=top+size*cy;
   x.globalCompositeOperation='screen';
   const r=.083*size,h=x.createRadialGradient(cx,cy,0,cx,cy,r);
   for (let [u,a] of [[0,.46],[.2,.27],[.48,.074],[.76,.018],[1,0]])
       h.addColorStop(u,'rgba(255,118,18,'+a+')');
   x.fillStyle=h;x.fillRect(cx-r,cy-r,2*r,2*r);
   x.restore();
 }
 for(const id of ['Glider','Sapper-Glider','Devourer','Copperjaw']){
   let img=pictures[id];start(2160,1260);
   if(id.includes('Glider')){
     // Only approved owner art in the central studio frame. Both typography bands are left out.
     x.drawImage(img,350,275,1460,772,186,121,1788,945);
   } else {
     workshop(id,414,-57,1332);
   }
   publish(id+'-Studio');
   if(id.includes('Glider'))continue;
   start(2160,1260);
   workshop(id,542,13,1076);
   x.save();x.globalCompositeOperation='lighten';
   x.drawImage(pictures.Glider,0,0,739,275,0,0,739,275);x.restore();
   // The first cap sits lower, like the two existing wordmarks.
   let name=id.toUpperCase(), top=1064, gold=x.createLinearGradient(0,top,0,top+91);
   for(const [q,t] of [[0,'#fff9bc'],[.25,'#f5d054'],[.45,'#d8ae37'],[.54,'#704511'],[.61,'#fff4c8'],[.82,'#fffdf3'],[1,'#ac8258']])gold.addColorStop(q,t);
   x.save(); x.textAlign='left';x.font='bold 108px "Liberation Serif", serif';
   const a=x.measureText(name[0]).width,b=x.measureText(name.slice(1)).width;
   x.translate(1080,0);x.scale(.795,1);x.translate(-(a+b)/2,0);
   x.shadowOffsetY=5;x.shadowBlur=7;x.shadowColor='#150e06';x.fillStyle=gold;
   x.save();x.scale(1,1.136);x.fillText(name[0],0,1156/1.136);x.restore();
   x.fillText(name.slice(1),a-1,1145);x.restore();
   publish('Lost-Factory-'+id+'-Reveal');
 }
 const bg=pictures.Comparison;
 start(2020,1146);x.drawImage(bg,0,0);
 function box(l,t,w,h,ink){x.fillStyle=ink;x.fillRect(l,t,w,h)}
 function tile(x0,y0,w,h){x.drawImage(bg,72,931,856,112,x0,y0,w,h)}
 function print(txt,l,y,font,ink='white',align='left'){
   x.font='bold '+font+'px "Liberation Sans"';x.textAlign=align;x.textBaseline='middle';
   x.fillStyle='#130906';x.fillText(txt,l+2,y+3);
   x.fillStyle=ink;x.fillText(txt,l,y);
 }
 const lime='#32CD32',amber='#f1cd54';
 for(let i=0;i<2;i++){
   let u=stats[i],name=u.name.singular,origin=i*1004;
   x.save();x.translate(origin,0);
   box(83,72,818,57,'#342317');print(name,506,103,57,amber,'center');
   x.imageSmoothingEnabled=false;x.drawImage(pictures.gantry,(i?290:410)-167,81-28,100,130,67,164,334,389);
   const fields=['Attack Skill','Defense Skill','Damage','Health','Speed','Move','Size','Growth','AI Value','Fight Value'];
   const get=a=>[a.attack,a.defense,a.damage.min+'–'+a.damage.max,a.hitPoints,a.speed,'Ground','2 hex',a.growth,a.aiValue,a.fightValue];
   let vals=get(u),base=get(stats[0]);
   for(let j=0;j<fields.length;j++){
     const y=165+j*65;
     const fill=j%2?'#332115':'#392719';
     box(486,y+2,458,59,fill);
     print(fields[j],493,y+33,37,(j>=5&&j<=7)?'white':amber);
     const color=i&&vals[j]!==base[j]?lime:'white';
     print(String(vals[j]),922,y+33,37,color,'right');
   }
   // Cost row with resources taken from the user's card and the live VCMI purchase box.
   box(72,585,320,168,'#352317');
   print('Cost',230,620,38,'white','center');
   x.save();x.globalCompositeOperation='lighten';
   x.drawImage(pictures.gantry,229-167,261-28,35,31,139,641,55,49);
   x.drawImage(pictures.gantry,276-167,261-28,35,31,255,641,55,49);x.restore();
   print(String(u.cost.gold),165,716,39,'white','center');
   print(String(u.cost.crystal),283,716,39,'white','center');
   tile(62,857,888,125);
   const chunks=[['Mechanical',amber],[', ', 'white'],['Devour',amber],[' (','white'],[String(u.abilities.devouring.val)+'%',i?lime:'white'],['), ','white'],['Mine immunity',amber],['.', 'white']];
   let originX=65;
   for(const [txt,ink] of chunks){
     print(txt,originX,891,40,ink);originX+=x.measureText(txt).width;
   }
   if(originX>954)throw Error('ability overflow '+originX);
   x.restore()
 }
 publish('Devourer-Comparison');
 return result;
}
