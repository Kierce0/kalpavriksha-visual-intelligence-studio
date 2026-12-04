"use strict";
const $=id=>document.getElementById(id),data=ARCHIVE,rows=data.rows;
const styles=["Gond","Kalighat","Kangra","Kerala mural","Madhubani","Mandana","Pichwai","Warli"];
// Eight independent boughs. Coordinates in the drawing's 1000 x 650 design space.
const crowns=[[153,255,140,66],[292,147,140,74],[488,98,125,78],[687,143,145,69],[842,248,143,72],[797,387,154,78],[322,412,114,65],[172,369,132,53]];
const c=$("treeCanvas"),ctx=c.getContext("2d"),back=document.createElement("canvas"),atlas=new Image();
const W=1000,H=650;back.width=2000;back.height=1300;
let view="tree",selected=Math.max(0,rows.findIndex(r=>r.title==="Annapurna and Shiva")),positions=[],cluster=-1,seed=0,page=0,zoom=1,pan=[0,0],scale=1,ox=0,oy=0,drag=null,queued=false;
const node=(tag,text)=>{const x=document.createElement(tag);x.textContent=text;return x};
function btn(t,fn){const b=node("button",t);b.onclick=fn;return b}
function link(t,url){const a=node("a",t);a.href=url;a.target="_blank";a.rel="noopener noreferrer";return a}
const img=i=>{const a=new Image();a.src="previews/"+rows[i].id+".jpg";a.alt=rows[i].title;return a};
const metric=()=>$("metric").value;
const allowed=r=>(!$("dated").checked||r.date_sort_key!==null)&&($("trad").selectedIndex===0||r.tradition===$("trad").value);
const hits=()=>data.neighbors[metric()][selected].slice(0,+$("k").value);
function scatter(s,n){
  // A rippled ellipse clipped to a lattice produces dense, discrete picture tiles.
  const [cx,cy,rx,ry]=crowns[s];let pitch=Math.sqrt(Math.PI*rx*ry/Math.max(n,1))*.91;
  let spots=[];
  while(spots.length<n){
    spots=[];
    for(let y=-ry*1.13;y<=ry*1.13;y+=pitch)for(let x=-rx*1.13;x<=rx*1.13;x+=pitch){
      const angle=Math.atan2(y/ry,x/rx),length=Math.hypot(x/rx,y/ry);
      const bound=1+.065*Math.sin(5*angle+s)+.033*Math.cos(7*angle-s);
      if(length<=bound)spots.push({x:cx+x,y:cy+y,depth:length/bound,size:pitch*.95});
    }
    if(spots.length<n)pitch*=.93;
  }
  spots.sort((a,b)=>a.depth-b.depth);spots=spots.slice(0,n);
  // Ascending distance from the trunk. The contiguous suffix holds undated works.
  return spots.sort((a,b)=>Math.hypot(a.x-500,a.y-490)-Math.hypot(b.x-500,b.y-490))
}
function stroke(g,points,width,color){
 g.beginPath();g.moveTo(...points[0]);g.bezierCurveTo(...points[1],...points[2],...points[3]);
 g.lineWidth=width;g.strokeStyle=color;g.lineCap="round";g.stroke()
}
function rebuild(){
 const g=back.getContext("2d");g.setTransform(2,0,0,2,0,0);g.clearRect(0,0,W,H);
 positions=Array(rows.length).fill(null);
 // Tapered roots and intertwined trunk fibres.
 for(let j=0;j<55;j++){
   const side=j%2?1:-1,u=(j+1)/55,dx=side*(45+300*u);
   stroke(g,[[500+side*9,470],[497+side*25,565],[500+dx*.39,580+18*Math.sin(j)],[500+dx,585+29*Math.sin(j*2)]],.7+4*(1-u),"#8e6745");
   stroke(g,[[500+dx*.43,571],[500+dx*.65,596],[500+dx*.84,588],[500+dx*1.12,609+12*Math.sin(j)]],.8,"#a48362");
 }
 styles.forEach((style,s)=>{
   const [x,y]=crowns[s],dir=x<500?-1:1;
   const ids=data.raster.filter(i=>rows[i].tradition===style&&allowed(rows[i]));
   ids.sort((a,b)=>(rows[a].date_sort_key??Infinity)-(rows[b].date_sort_key??Infinity)||a-b);
   const start=500+(s-3.5)*3;
   // Widen the root flare, then taper each bough into its crown.
   g.beginPath();g.moveTo(start-28,558);
   g.bezierCurveTo(start+6,536,start-22,490,start-10,446);
   g.bezierCurveTo(start-9,371,x-dir*64,y+71,x,y);
   g.bezierCurveTo(x-dir*45,y+57,start+22,365,start+15,461);
   g.bezierCurveTo(start+12,508,start+3,542,start+39,561);
   g.bezierCurveTo(start+16,553,start-9,552,start-28,558);
   g.fillStyle=s%2?"#886848":"#947351";g.fill();
   for(let t=0;t<5;t++){
     const spread=(t-2)*2;
     stroke(g,[[start+spread*3,551],[start+spread*2-14,426],[510+dir*70+spread,y+85],[x+spread*2,y]],1.25,t%2?"#6e513c":"#b18e67");
   }
   const spots=scatter(s,ids.length);
   ids.forEach((i,j)=>{
     const p=spots[j];p.i=i;positions[i]=p;
     g.save();g.translate(p.x,p.y);g.rotate(.065*Math.sin(i*13.1));
     const v=p.size;g.fillStyle="#f7e8cf";g.fillRect(-v/2,-v/2,v,v);
     if(atlas.complete&&atlas.naturalWidth)g.drawImage(atlas,i%48*64,Math.floor(i/48)*64,64,64,-v/2+.5,-v/2+.5,v-1,v-1);
     g.restore();
   });
   if(ids.length){
     const ly=y-crowns[s][3]+3;
     g.font="italic 17px Georgia";g.textAlign="center";g.lineWidth=5;g.strokeStyle="#fbf4e7";
     g.strokeText(style,x,ly);g.fillStyle="#342a21";g.fillText(style,x,ly);
     const undated=ids.filter(i=>rows[i].date_sort_key===null).length;
     if(undated){g.font="10px system-ui";const label=undated+" undated";g.strokeText(label,x,ly+13);g.fillText(label,x,ly+13)}
   }
 });
 const visible=positions.filter(Boolean).length;
 $("count").textContent=visible.toLocaleString()+(data.sample?" sample patterns":" images")+" · "+new Set(rows.filter(allowed).map(r=>r.tradition)).size+" traditions";
 $("empty").hidden=visible!==0;schedule()
}
function schedule(){if(!queued){queued=true;requestAnimationFrame(()=>{queued=false;draw()})}}
function draw(){
 const w=c.clientWidth,h=c.clientHeight;if(!w||!h)return;
 const d=Math.min(2,devicePixelRatio||1);
 if(c.width!==Math.round(w*d)||c.height!==Math.round(h*d)){c.width=Math.round(w*d);c.height=Math.round(h*d)}
 scale=Math.min(w/W,h/H)*zoom;ox=(w-W*scale)/2+pan[0];oy=(h-H*scale)/2+pan[1];
 ctx.setTransform(d,0,0,d,0,0);ctx.clearRect(0,0,w,h);ctx.translate(ox,oy);ctx.scale(scale,scale);ctx.drawImage(back,0,0,W,H);
 const p=positions[selected];if(!p)return;
 if($("arcs").checked)for(const [j,score] of hits()){
   const q=positions[j];if(!q)continue;
   ctx.beginPath();ctx.moveTo(p.x,p.y);ctx.quadraticCurveTo((p.x+q.x)/2,(p.y+q.y)/2-38,q.x,q.y);
   ctx.strokeStyle="#b8206266";ctx.lineWidth=1.4;ctx.stroke();
   if(zoom>1.6){ctx.font="9px system-ui";ctx.fillStyle="#7f2046";ctx.fillText(score.toFixed(3),q.x+q.size/2,q.y)}
   ctx.strokeStyle="#bc245f";ctx.strokeRect(q.x-q.size/2,q.y-q.size/2,q.size,q.size)
 }
 ctx.strokeStyle="#e22b79";ctx.lineWidth=3;ctx.strokeRect(p.x-p.size/2-1,p.y-p.size/2-1,p.size+2,p.size+2)
}
function near(x,y){
 const a=(x-ox)/scale,b=(y-oy)/scale;let p=null,best=Infinity;
 for(const q of positions)if(q){const d=Math.hypot(q.x-a,q.y-b);if(d<best&&d<q.size*.82){best=d;p=q}}
 return p
}
function hideFan(){cluster=-1;$("fan").classList.remove("open")}
function fan(p){
 if(!p||cluster===p.i)return;cluster=p.i;
 const group=positions.filter(q=>q&&rows[q.i].tradition===rows[p.i].tradition).sort((a,b)=>
 Math.hypot(a.x-p.x,a.y-p.y)-Math.hypot(b.x-p.x,b.y-p.y)).slice(0,6);
 const f=$("fan");f.replaceChildren(...group.map(q=>{const b=btn("",()=>pick(q.i));b.title=rows[q.i].title;b.append(img(q.i));return b}));
 f.classList.add("open");
 f.style.left=Math.max(0,Math.min(c.clientWidth-f.offsetWidth,ox+p.x*scale-f.offsetWidth/2))+"px";
 f.style.top=Math.max(0,Math.min(c.clientHeight-f.offsetHeight,oy+p.y*scale-f.offsetHeight+3))+"px";
}
function at(e){const r=c.getBoundingClientRect();return [e.clientX-r.left,e.clientY-r.top]}
c.onpointerdown=e=>{const [x,y]=at(e);drag={x,y,px:pan[0],py:pan[1],moved:false};c.setPointerCapture(e.pointerId)};
c.onpointermove=e=>{const [x,y]=at(e);if(drag){if(Math.hypot(x-drag.x,y-drag.y)>4)drag.moved=true;
 if(drag.moved){hideFan();pan=[drag.px+x-drag.x,drag.py+y-drag.y];schedule()}return}
 const p=near(x,y);if(p)fan(p);else hideFan()};
c.onpointerup=e=>{if(!drag)return;const p=near(...at(e));if(!drag.moved&&p){pick(p.i);fan(p)}drag=null};
c.onpointercancel=()=>{drag=null};$("stage").onpointerleave=hideFan;
function zoomTo(z,x=c.clientWidth/2,y=c.clientHeight/2){
 const old=zoom;zoom=Math.min(5,Math.max(1,z));const r=zoom/old;
 pan=[(pan[0]+c.clientWidth/2-x)*r+x-c.clientWidth/2,(pan[1]+c.clientHeight/2-y)*r+y-c.clientHeight/2];
 if(zoom===1)pan=[0,0];$("home").textContent=zoom.toFixed(1)+"×";hideFan();schedule()
}
c.onwheel=e=>{e.preventDefault();zoomTo(zoom*Math.exp(-e.deltaY*.002),...at(e))};
$("plus").onclick=()=>zoomTo(zoom*1.4);$("minus").onclick=()=>zoomTo(zoom/1.4);$("home").onclick=()=>zoomTo(1);
c.onkeydown=e=>{const ids=data.raster.filter(i=>allowed(rows[i]));if(!ids.length)return;
 if(["ArrowLeft","ArrowRight"].includes(e.key)){e.preventDefault();const j=ids.indexOf(selected)+(e.key==="ArrowRight"?1:-1);pick(ids[(j+ids.length)%ids.length]);fan(positions[selected])}
 if(e.key==="Escape")hideFan();if(e.key==="Enter")$("hero").scrollIntoView({block:"nearest"})};
function tile(i,caption){
 const b=btn("",()=>pick(i));b.append(img(i),node("small",caption||rows[i].title));b.title=rows[i].title;return b
}
function pick(i){
 selected=i;hideFan();const r=rows[i];
 $("hero").src=img(i).src;$("hero").alt=r.title;$("title").textContent=r.title;$("style").textContent=r.tradition;
 const meta=$("meta");meta.replaceChildren();
 function field(k,v){meta.append(node("dt",k));const d=node("dd","");d.append(v);meta.append(d)}
 field("Artist",r.artist);field("Date",r.date_source?link(r.date_display,r.date_source):r.date_display);
 if(r.motifs.length)field("Documented motifs",r.motifs.join(", "));
 field("Catalogue",r.source_url?link(r.id+" · Source ↗",r.source_url):r.id+" · Generated sample");
 $("influences").replaceChildren();
 for(const edge of r.documented_influences){
   const j=rows.findIndex(q=>q.id===edge.target);
   $("influences").append(btn("Inspired by → "+rows[j].title,()=>pick(j)),link(edge.note+" ↗",edge.citation))
 }
 $("similar").replaceChildren(...hits().map(([j,v])=>tile(j,rows[j].tradition+" · "+v.toFixed(3))));
 $("status").textContent=(data.sample?"Illustrative sample. ":"")+
 (view==="tree"?"Hover to spread nearby tiles. Click to inspect. Drag to pan. ":"")+
 ($("arcs").checked&&view==="tree"?"Visual Resemblance ("+(metric()==="CLIP"?"CLIP":"Color/HOG")+" Cosine Score).":"");
 schedule()
}
function grid(){
 const ord=$("order").value;const ids=(ord==="Raster"?data.raster:ord==="Random"?data.shuffles[seed]:data.orders[metric()]).filter(i=>allowed(rows[i])&&
 (rows[i].title+" "+rows[i].artist+" "+rows[i].id).toLowerCase().includes($("search").value.toLowerCase()));
 const pages=Math.max(1,Math.ceil(ids.length/30));page=Math.max(0,Math.min(page,pages-1));
 $("tiles").replaceChildren(...ids.slice(page*30,page*30+30).map(i=>tile(i)));
 if(!ids.length)$("tiles").append(node("p","No matching works."));
 const prev=btn("← Previous",()=>{page--;grid()}),next=btn("Next →",()=>{page++;grid()});prev.disabled=!page;next.disabled=page+1>=pages;
 $("pages").replaceChildren(prev,node("span",(page+1)+" / "+pages),next)
}
function insights(){
 const {summary,examples,overlap}=data.insights;
 for(const [f,label] of Object.entries({palette:"Mean colour-histogram cosine",motifs:"Pairs sharing a documented motif",period:"Pairs with overlapping documented dates"})){
   const box=node("div","");box.className="comparison";box.append(node("h3",label));
   for(const kind of ["nearest","random"]){const v=summary[kind][f],line=node("div","");
     if(v.n){const bar=node("span","");bar.className="bar "+(kind==="random"?"control":"");bar.style.width=(v.mean*45)+"%";line.append(bar,kind+" · "+v.mean.toFixed(3)+" · "+v.n+" pairs")}
     else line.textContent=kind+" · insufficient documented pairs (0 eligible)";
     box.append(line)
   }$("charts").append(box)
 }
 if(overlap!=null)$("charts").append(node("p","Mean overlap between the two cross-tradition top-five lists: "+(100*overlap).toFixed(1)+"%."));
 $("cases").append(node("h3","Cross-tradition pairs"));
 for(const e of examples.slice(0,3)){const div=node("div","");div.className="pair";
 div.append(tile(e.i,rows[e.i].tradition+" · "+rows[e.i].id),tile(e.j,rows[e.j].tradition+" · CLIP "+e.clip.toFixed(3)));$("cases").append(div)}
}
function switchView(id){view=id;hideFan();for(const v of ["tree","grid","lab"])$(v).hidden=v!==id;
 document.querySelectorAll("[data-view]").forEach(b=>b.classList.toggle("active",b.dataset.view===id));
 document.querySelector("footer").hidden=id==="lab";if(id==="grid")grid();pick(selected)}
function filtered(){page=0;hideFan();rebuild();grid();const first=rows.findIndex(allowed);
 if(first>=0&&!allowed(rows[selected]))pick(first)}
styles.forEach(s=>$("trad").add(new Option(s)));document.querySelectorAll("[data-view]").forEach(b=>b.onclick=()=>switchView(b.dataset.view));
$("trad").onchange=$("dated").onchange=filtered;$("k").onchange=$("arcs").onchange=()=>pick(selected);
$("metric").onchange=()=>{pick(selected);grid()};$("search").oninput=$("order").onchange=()=>{page=0;grid()};
$("shuffle").onclick=()=>{seed=(seed+1)%data.shuffles.length;$("order").value="Random";page=0;grid()};
atlas.onload=rebuild;atlas.src="canopy.jpg";rebuild();insights();pick(selected);
new ResizeObserver(()=>{schedule();parent.postMessage({isStreamlitMessage:true,type:"streamlit:setFrameHeight",height:document.body.scrollHeight+5},"*")}).observe(document.body);
parent.postMessage({isStreamlitMessage:true,type:"streamlit:componentReady",apiVersion:1},"*");
