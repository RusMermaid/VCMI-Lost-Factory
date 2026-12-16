/* Independent little-endian decoder for the format-1 sprites shipped here.
   Decoding uses the packed row offsets, not a second set of images.
   All data are in the document. No network or browser storage is needed. */
"use strict";
const binary = text => {
    const s = atob(text), a = new Uint8Array(s.length);
    for(let i=0;i<s.length;i++) a[i]=s.charCodeAt(i);
    return a;
};
function guard(condition, tag){
    if (!condition) throw new Error('Invalid DEF · '+tag);
}
class H3Sprite {
    constructor(file){
        this.name = file.name;
        const b=this.bytes=binary(file.data);
        const size=b.length;
        const dv=this.dv=new DataView(b.buffer);
        const u=(p)=>dv.getUint32(p,true);
        const w=this.width=u(4), h=this.height=u(8), n=u(12);
        this.kind=u(0);
        guard(size===file.size && w*h<=180000 && w*h>0 && n>0 && n<=64,this.name);
        this.palette=b.subarray(16,784);
        const groups=this.groups=new Map();
        const all=[];
        let p=784;
        for(let i=0;i<n;i++){
            const id=u(p), count=u(p+4);
            guard(count>0 && count<=99 && !groups.has(id) && !u(p+8) && !u(p+12),'group');
            p+=16;
            const frames=[];
            for(let j=0;j<count;j++){
                let name='';
                for (let k=0;k<13 && b[p+k];k++) name+=String.fromCharCode(b[p+k]);
                guard(/^[0-9A-Za-z_-]+\.PCX$/.test(name),'frame name '+name);
                frames.push({name,id,j});
                p+=13;
            }
            for(const f of frames){
                f.header=u(p);p+=4;
                all.push(f);
            }
            groups.set(id,frames);
        }
        for(const f of all){
            const left=f.left=u(p+24),top=f.top=u(p+28),sw=f.sw=u(p+16),sh=f.sh=u(p+20);
            guard(f.header===p && u(p+4)===1 && u(p+8)===w && u(p+12)===h,'header');
            guard(sw>0 && sh>0 && left+sw<=w && top+sh<=h,'bounds');
            f.start=p+32; f.end=f.start+u(p);
            guard(f.end<=size && u(f.start)===4*sh,'offset');
            p=f.end;
        }
        guard(p===size,'trailing data');
        this.count=all.length;
    }
    indices(f){
        const {sw,sh,start,end,left,top}=f;
        const u=(p)=>this.dv.getUint32(p,true);
        const b=this.bytes,w=this.width, a=new Uint8Array(w*this.height);
        for(let y=0;y<sh;y++){
            let p=start+u(start+4*y);
            const stop=(y===sh-1)?end:start+u(start+4*y+4);
            let j=(y+top)*w+left;
            const last=j+sw;
            guard(p>=start+sh*4 && stop<=end && stop>p,f.name);
            while(p<stop){
                const c=b[p++], n=b[p++]+1;
                guard(j+n<=last,'row overflow');
                if(c===255){
                    a.set(b.subarray(p,p+n),j); p+=n;
                }else{
                    a.fill(c,j,j+n);
                }
                j+=n;
            }
            guard(p===stop && j===last,'row length');
        }
        return a;
    }
    pixels(f,mark=''){
        const data=this.indices(f), colors=new Uint8ClampedArray(1024);
        for(let i=0;i<8;i++) colors[i*4+3]=[0,64,64,128,128,0,127,63][i];
        for(let i=8;i<256;i++){
            colors.set(this.palette.subarray(3*i,3*i+3),4*i);
            colors[4*i+3]=255;
        }
        if(mark==='outline'){
            for(let i=5;i<8;i++)colors.set([255,232,0,255],4*i);
        }else if(mark==='red')colors.set([218,14,19,255],20);
        else if(mark==='blue')colors.set([47,91,224,255],20);
        const table=new Uint32Array(colors.buffer);
        const out=new ImageData(this.width,this.height);
        const buf=new Uint32Array(out.data.buffer);
        for(let i=0;i<buf.length;i++)buf[i]=table[data[i]];
        return out;
    }
    surface(f,mark=''){
        // Keep only the current frame to bound memory during a long review.
        const prev=this.prev;
        if(prev && prev.f===f && prev.mark===mark)return prev.el;
        const el=document.createElement('canvas');
        el.width=this.width; el.height=this.height;
        el.getContext('2d').putImageData(this.pixels(f,mark),0,0);
        this.prev={f,mark,el};
        return el;
    }
}
const bank=JSON.parse(document.getElementById('payload').textContent);
const sprites=Object.fromEntries(Object.entries(bank.defs).map(([k,v])=>[k,new H3Sprite(v)]));
