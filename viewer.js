'use strict';
const canvas=document.querySelector('#view'), ctx=canvas.getContext('2d');
const status=document.querySelector('#status'), layers=['streets','water','buildings'];
const colors={streets:[255,198,75],water:[45,160,255],buildings:[255,85,95]};
let world, scale=1, ox=0, oy=0, w=0, h=0, drag=null, dirty=true;
const cache=new Map(), queue=[]; let running=0, failures=0;
function schedule(tile,layer){
  const key=tile.files[layer].path;
  if(cache.has(key)){const v=cache.get(key);cache.delete(key);cache.set(key,v);return v.image;}
  const entry={image:null};cache.set(key,entry);queue.push({key,layer,entry});pump();return null;
}
function pump(){
  while(running<8&&queue.length){
    const job=queue.shift();running++;
    const img=new Image();
    img.onload=()=>{
      if(job.layer==='art')job.entry.image=img;
      else{
        const c=document.createElement('canvas');c.width=img.width;c.height=img.height;
        const cx=c.getContext('2d');cx.drawImage(img,0,0);const data=cx.getImageData(0,0,c.width,c.height);
        const rgb=colors[job.layer];
        for(let i=0;i<data.data.length;i+=4){const a=data.data[i];data.data[i]=rgb[0];data.data[i+1]=rgb[1];data.data[i+2]=rgb[2];data.data[i+3]=a?105:0;}
        cx.putImageData(data,0,0);job.entry.image=c;
      }
      running--;dirty=true;pump();
    };
    img.onerror=()=>{failures++;job.entry.failed=true;running--;dirty=true;pump();};
    img.src='demo-tiles/'+encodeURIComponent(job.key);
  }
}
function resize(){
  const r=canvas.getBoundingClientRect(), d=window.devicePixelRatio||1;
  w=r.width;h=r.height;canvas.width=Math.round(w*d);canvas.height=Math.round(h*d);
  ctx.setTransform(d,0,0,d,0,0);dirty=true;
}
function fit(){if(!world)return;scale=Math.min(w/world.width,h/world.height)*.96;ox=(w-world.width*scale)/2;oy=(h-world.height*scale)/2;dirty=true;}
function draw(){
  if(!world||!dirty)return;dirty=false;
  ctx.clearRect(0,0,w,h);ctx.save();ctx.translate(ox,oy);ctx.scale(scale,scale);ctx.imageSmoothingEnabled=scale<1;
  const enabled=layers.filter(l=>document.querySelector('#'+l).checked);let visible=0;
  for(const t of world.tiles){
    if(ox+(t.x+t.width)*scale<0||oy+(t.y+t.height)*scale<0||ox+t.x*scale>w||oy+t.y*scale>h)continue;
    visible++;const [sx,sy]=t.core;
    for(const layer of ['art',...enabled]){
      const img=schedule(t,layer);if(img)ctx.drawImage(img,sx,sy,t.width,t.height,t.x,t.y,t.width,t.height);
    }
    if(document.querySelector('#grid').checked){ctx.strokeStyle='#ffda86';ctx.lineWidth=1/scale;ctx.strokeRect(t.x,t.y,t.width,t.height);}
  }
  ctx.restore();status.textContent=`${world.width} × ${world.height} · ${visible} visible tiles · ${Math.round(scale*100)}% · ${failures} failed loads`;
  // Bound memory while zooming around large maps. Keep pending entries until loaded.
  if(cache.size>1200)for(const [key,v] of cache){if(cache.size<=1000)break;if(v.image||v.failed)cache.delete(key);}
}
function frame(){draw();requestAnimationFrame(frame);}
canvas.addEventListener('pointerdown',e=>{drag=[e.clientX,e.clientY,ox,oy];canvas.setPointerCapture(e.pointerId);});
canvas.addEventListener('pointermove',e=>{if(drag){ox=drag[2]+e.clientX-drag[0];oy=drag[3]+e.clientY-drag[1];dirty=true;}});
for(const event of ['pointerup','pointercancel','lostpointercapture'])canvas.addEventListener(event,()=>{drag=null;});
canvas.addEventListener('wheel',e=>{e.preventDefault();const r=canvas.getBoundingClientRect(),x=e.clientX-r.left,y=e.clientY-r.top;
  const next=Math.max(.001,Math.min(8,scale*Math.exp(-e.deltaY*.001)));ox=x-(x-ox)*next/scale;oy=y-(y-oy)*next/scale;scale=next;dirty=true;
},{passive:false});
document.querySelector('#fit').onclick=fit;
function zoomAtCenter(factor){
  const next=Math.max(.001,Math.min(8,scale*factor));
  ox=w/2-(w/2-ox)*next/scale;oy=h/2-(h/2-oy)*next/scale;scale=next;dirty=true;
}
document.querySelector('#zoom-in').onclick=()=>zoomAtCenter(1.5);
document.querySelector('#zoom-out').onclick=()=>zoomAtCenter(1/1.5);
canvas.addEventListener('keydown',e=>{
  const moves={ArrowLeft:[40,0],ArrowRight:[-40,0],ArrowUp:[0,40],ArrowDown:[0,-40]};
  if(moves[e.key]){e.preventDefault();ox+=moves[e.key][0];oy+=moves[e.key][1];dirty=true;}
  else if(e.key==='+'||e.key==='='){e.preventDefault();zoomAtCenter(1.5);}
  else if(e.key==='-'){e.preventDefault();zoomAtCenter(1/1.5);}
  else if(e.key==='Home'){e.preventDefault();fit();}
});
for(const l of [...layers,'grid'])document.querySelector('#'+l).onchange=()=>{dirty=true;};
window.addEventListener('resize',()=>{resize();fit();});resize();
fetch('demo-tiles/manifest.json').then(r=>{if(!r.ok)throw Error('Export demo-tiles first');return r.json();})
  .then(m=>{world=m;fit();frame();}).catch(e=>{status.textContent=e.message;});
