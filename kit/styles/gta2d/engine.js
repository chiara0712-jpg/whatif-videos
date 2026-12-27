// Poster-comic 2D engine: ink outlines, cel shading, cut-out puppet, parallax. Everything is drawn in code.
const W=1080,H=1920,CV=document.getElementById('c');CV.width=W;CV.height=H;let X=CV.getContext('2d');
const INK='#15101c';
const lerp=(a,b,k)=>a+(b-a)*k,cl=(x,a=0,b=1)=>Math.min(b,Math.max(a,x));
const sm=(a,b,x)=>{x=cl((x-a)/(b-a));return x*x*(3-2*x)};
const pop=(u,a=0,d=.28)=>{const x=cl((u-a)/d);if(x<=0)return 0;const c=2.2;return 1+(c+1)*Math.pow(x-1,3)+c*Math.pow(x-1,2)};
const S=Math.sin,Co=Math.cos,PI=Math.PI;
function rng(s){return()=>{s=(s*16807)%2147483647;return s/2147483647}}
function at(x,y,s,r,fn){X.save();X.translate(x,y);if(r)X.rotate(r);if(s!==1)X.scale(s,s);fn();X.restore()}
const P=d=>typeof d==='string'?new Path2D(d):d;
function fill(d,c){X.fillStyle=c;X.fill(P(d))}
function line(d,w=6,c=INK){X.strokeStyle=c;X.lineWidth=w;X.lineCap='round';X.lineJoin='round';X.stroke(P(d))}
// cel(path, [base, shade, rim], {sx,sy,rw,lw}) : union-safe outline, two tones and a hard rim light on the right
function cel(d,c,o={}){const p=P(d),lw=o.lw??8;X.lineJoin='round';X.strokeStyle=INK;X.lineWidth=lw*2;X.stroke(p);
 X.save();X.clip(p);X.fillStyle=c[2]||c[1];X.fill(p);
 X.save();X.translate(-(c[2]?(o.rw??7):0),0);X.fillStyle=c[1];X.fill(p);X.restore();
 X.translate(-(o.sx??20),-(o.sy??8));X.fillStyle=c[0];X.fill(p);X.restore();}
function clipDo(d,fn){X.save();X.clip(P(d));fn();X.restore()}
// tapered capsule added to a path, always clockwise so unions never cancel
function cap(p,x1,y1,x2,y2,r1,r2=r1){const a=Math.atan2(y2-y1,x2-x1)+PI/2,cx=Co(a),sy=S(a);
 p.moveTo(x1+r1,y1);p.arc(x1,y1,r1,0,2*PI);p.moveTo(x2+r2,y2);p.arc(x2,y2,r2,0,2*PI);
 const q=[[x1+cx*r1,y1+sy*r1],[x1-cx*r1,y1-sy*r1],[x2-cx*r2,y2-sy*r2],[x2+cx*r2,y2+sy*r2]];
 let ar=0;for(let i=0;i<4;i++){const m=q[i],n=q[(i+1)%4];ar+=m[0]*n[1]-n[0]*m[1]}if(ar<0)q.reverse();
 p.moveTo(...q[0]);q.slice(1).forEach(k=>p.lineTo(...k));p.closePath();return p}
const caps=(...l)=>{const p=new Path2D();l.forEach(c=>cap(p,...c));return p};
const circ=(...l)=>{const p=new Path2D();l.forEach(([x,y,r])=>{p.moveTo(x+r,y);p.arc(x,y,r,0,2*PI)});return p};
const rrp=(x,y,w,h,r)=>{const p=new Path2D();p.roundRect(x,y,w,h,r);return p};
const poly=(...a)=>{const p=new Path2D();a.forEach((q,i)=>i?p.lineTo(...q):p.moveTo(...q));p.closePath();return p};
function lin(x0,y0,x1,y1,st){const l=X.createLinearGradient(x0,y0,x1,y1);st.forEach(([k,c])=>l.addColorStop(k,c));return l}
function glow(x,y,r,c,a=1){X.save();X.globalCompositeOperation='screen';X.globalAlpha=a;const q=X.createRadialGradient(x,y,0,x,y,r);q.addColorStop(0,c);q.addColorStop(1,'rgba(0,0,0,0)');X.fillStyle=q;X.fillRect(x-r,y-r,2*r,2*r);X.restore()}

// ===================== PUPPET =====================
// Origin = base of the neck, y down. Head is about 300 px tall at scale 1.
const HOST={skin:['#d9935f','#a65c3a','#ffc27a'],hair:['#33211f','#1a1016','#a0573a'],brow:'#1f1414',iris:'#6b3f1d',lip:'#b0603f',stubble:true,
 jacket:['#12a5a0','#0a6470','#8ff5dc'],lining:['#ff8a2b','#c4541a'],tee:['#fff6e6','#cdbfc4','#ffffff'],jeans:['#3b4a7c','#232b52','#7f93e0'],style:'curls',shades:true};
const mix=(a,b,k)=>{const h=s=>[1,3,5].map(i=>parseInt(s.substr(i,2),16)),p=h(a),q=h(b);return'rgb('+p.map((v,i)=>Math.round(lerp(v,q[i],k)))+')'};
function hand(type,sk,lw=7){const o={lw,sx:7,sy:4,rw:4};
 const fl=(...a)=>a.forEach(d=>line(d,4.5));
 if(type==='open'){cel(caps([-15,-8,-18,-55,24],[16,-8,18,-55,24],[-31,-60,-46,-122,11.5,10],[-11,-66,-16,-142,12,10.5],[11,-66,14,-138,12,10.5],[31,-58,43,-116,11,9.5],[-24,-22,-72,-66,14,11]),sk,o);fl('M-22 -62 L-25 -78','M0 -68 L-1 -84','M21 -64 L24 -80','M-18 -22 Q 4 -34 26 -26')}
 else if(type==='fist'){cel(rrp(-42,-82,84,84,26),sk,o);fl('M-20 -80 L-20 -44','M1 -82 L1 -44','M21 -80 L21 -46');cel(caps([-34,-34,20,-28,13,12]),sk,{...o,lw:5})}
 else if(type==='thumb'){cel(caps([-22,-58,-30,-138,17,14]),sk,o);cel(rrp(-46,-86,90,86,24),sk,o);for(let i=0;i<4;i++)cel(caps([4,-72+i*20,38,-72+i*20,11]),sk,{...o,lw:4.5,sx:3})}
 else if(type==='point'){cel(caps([-16,-64,-22,-158,13.5,11]),sk,o);cel(rrp(-40,-84,80,86,25),sk,o);fl('M2 -80 L2 -46','M22 -78 L22 -46');cel(caps([-32,-36,18,-30,13,12]),sk,{...o,lw:5})}
 else if(type==='cam'){ // finger straight at the viewer
  cel(rrp(-34,-92,92,90,32),sk,{...o,sx:12});
  for(const [x,y]of[[50,-62],[54,-37],[46,-13]])cel(caps([x-20,y,x-2,y+2,13.5]),sk,{...o,lw:4.5,sx:4});
  cel(caps([-22,-84,24,-92,13,12]),sk,{...o,lw:5});
  cel(caps([2,-58,-42,6,18,23]),sk,{...o,lw:6.5,sx:7,sy:6});line('M-22 -50 Q -6 -50 4 -34',3.5);
  X.globalAlpha=.65;fill('M-60 2 Q -60 -14 -44 -16 Q -54 -6 -55 8 Z','#ffe6c4');X.globalAlpha=1}
 else if(type==='grip'){cel(caps([-36,-40,-30,-74,15,12]),sk,o);cel(rrp(-34,-80,78,82,24),sk,o);for(let i=0;i<4;i++)cel(caps([-8,-68+i*20,36,-70+i*20,10.5]),sk,{...o,lw:4.5,sx:3})}
}
function arm(c,sd,a){const sx=sd*172,sy=62,[ex,ey]=a.e,[wx,wy]=a.w,ws=a.s??1;
 const p=caps([sx,sy,ex,ey,62,48],[ex,ey,wx,wy,48,38*ws]);cel(p,c.jacket,{sx:16,sy:10,rw:7});
 const an=Math.atan2(wy-ey,wx-ex);
 X.save();X.clip(p);at(ex,ey,1,an,()=>{line('M-30 -14 Q -4 4 -26 34',5);line('M-8 -30 Q 16 -6 2 22',5)});X.restore();
 at(wx,wy,1,an,()=>{const r=42*ws;cel(rrp(-16,-r,30,2*r,10),c.lining,{sx:0,sy:6,lw:6});for(let k=-3;k<4;k++)line(`M-10 ${k*r/4} L8 ${k*r/4}`,2.5)});
 if(a.prop&&a.pb)at(wx,wy,1,0,a.prop);
 at(wx,wy,1.12*ws,(a.a??0)*PI/180,()=>{X.translate(0,-10);X.save();X.scale(a.m?-1:1,1);hand(a.h,c.skin);X.restore()});
 if(a.prop&&!a.pb)at(wx,wy,1,0,a.prop);}
function hairBack(c){if(c.style==='long')cel('M-118 -60 C-150 60 -150 140 -120 190 L120 190 C150 140 150 60 118 -60 Z',c.hair);if(c.style==='bun')cel(circ([10,-182,58]),c.hair,{sx:14,sy:10})}
function hairFront(c,t,tx){const b=S(t*2.1)*1.5;
 if(c.style==='curls'){fill('M-109 -60 L-112 8 L-98 12 L-92 -58 Z',c.hair[1]);fill('M109 -60 L112 8 L98 12 L92 -58 Z',c.hair[1]);
  const L=[[-92,-88,34],[-104,-122,33],[-74,-158,40],[-34,-184,43],[12,-192,44],[56,-176,42],[92,-142,38],[104,-102,31],[-52,-126,36],[-10,-138,38],[34,-134,36],[70,-112,30],[-20,-112,24]].map(([x,y,r],i)=>[x+tx*8+b*(i%3-1),y+b*.6*(i%2),r]);
  cel(circ(...L),c.hair,{sx:10,sy:12,rw:8});
  L.forEach(([x,y,r],i)=>{if(i<11){X.strokeStyle=i%2?c.hair[2]:INK;X.globalAlpha=i%2?.55:.9;X.lineWidth=i%2?5:4;X.beginPath();X.arc(x-3,y+2,r*.6,PI*1.05+i*.4,PI*1.75+i*.4);X.stroke();X.globalAlpha=1}});}
 if(c.style==='bun'||c.style==='long')cel('M-116 6 C-128 -90 -90 -172 4 -172 C 96 -172 128 -90 116 6 C 104 -40 84 -80 40 -104 C -10 -84 -70 -66 -92 -40 C -104 -26 -110 -10 -116 6 Z',c.hair,{sx:14,sy:10});
 if(c.style==='short')cel('M-112 -20 C-122 -110 -84 -170 6 -172 C 92 -170 124 -108 112 -20 L98 -34 C 94 -70 84 -88 62 -98 C 10 -112 -46 -112 -78 -92 C -92 -76 -96 -50 -98 -34 Z',c.hair,{sx:14,sy:10});
 if(c.style==='cap'){cel('M-116 -58 C-116 -190 116 -190 116 -58 Q 0 -96 -116 -58 Z',c.cap);cel('M-120 -60 Q 0 -112 124 -56 Q 90 -22 0 -40 Q -90 -30 -120 -60 Z',[c.cap[1],INK])}
}
function shadesOnHead(tx){at(tx*10,-134,1,0,()=>{
 for(const s of[-1,1]){const p=`M${s*8} -14 Q ${s*50} -34 ${s*94} -14 Q ${s*96} 34 ${s*52} 38 Q ${s*12} 34 ${s*8} -14 Z`;X.strokeStyle=INK;X.lineWidth=17;X.lineJoin='round';X.stroke(P(p));X.strokeStyle='#f0c25a';X.lineWidth=8;X.stroke(P(p));fill(p,lin(0,-24,0,38,[[0,'#ff5f6d'],[.55,'#ffb347'],[1,'#7a2b58']]));clipDo(p,()=>{X.globalAlpha=.55;fill(poly([s*50-26,-40],[s*50-6,-40],[s*50-34,44],[s*50-54,44]),'#fff');X.globalAlpha=1})}
 line('M-8 -8 Q 0 -16 8 -8',12);line('M-8 -8 Q 0 -16 8 -8',5,'#f0c25a')})}
// h: {tilt,tx,ty,open,look:[x,y],bl,br (brow raise), ba (brow anger), smile, mouth, round}
function head(c,h,t){const k=h.tx||0,ox=k*20,oy=(h.ty||0)*14,sk=c.skin;
 at(0,-170,1,(h.tilt||0)*PI/180,()=>{X.translate(0,0);hairBack(c);
 for(const s of[-1,1]){const p=`M${s*98} -22 C ${s*130} -44 ${s*142} 4 ${s*122} 32 C ${s*114} 46 ${s*100} 40 ${s*96} 28 Z`;cel(p,s<0?sk:[sk[1],sk[1],sk[2]],{sx:4,sy:4});line(`M${s*108} -10 Q ${s*126} -8 ${s*112} 20`,4)}
 const j=c.soft?0:1,F=`M-106 -50 C-110 0 -106 44 ${-88-j*2+k*4} 84 L ${-52+k*10} 132 Q ${-30+k*12} 156 ${k*14} 156 Q ${30+k*12} 156 ${52+k*10} 132 L ${88+j*2+k*4} 84 C 106 44 110 0 106 -50 C 104 -120 60 -152 0 -152 C -60 -152 -104 -120 -106 -50 Z`;
 cel(F,sk,{sx:0,sy:0,rw:0});
 clipDo(F,()=>{ // planes of the face
  fill(poly([64+ox,-160],[72+ox,-52],[94+ox*.5,-6],[62+ox,34],[72+ox*.6,78],[34+ox,160],[150,160],[150,-160]),sk[1]);
  fill(`M-110 -160 L110 -160 L110 -72 Q 40 -92 0 -84 Q -60 -92 -100 -52 L-110 -30 Z`,sk[1]);
  fill(poly([-104,10],[-72+ox*.4,48],[-86,70],[-120,60]),mix(sk[0],sk[1],.45));
  if(c.stubble){X.globalAlpha=.22;fill(`M-104 30 Q ${-70+ox} 62 ${-44+ox} 72 Q ${ox} 60 ${44+ox} 72 Q ${70+ox} 62 104 30 L110 170 L-110 170 Z`,'#3a2430');X.globalAlpha=1}
  X.save();X.beginPath();X.rect(60,-60,90,240);X.clip();X.strokeStyle=sk[2];X.lineWidth=16;X.stroke(P(F));X.restore();
 });
 X.translate(ox,oy);
 if(c.blush){X.globalAlpha=.4;fill(circ([-62,42,20],[60,42,20]),'#ff6a5a');X.globalAlpha=1}
 // nose
 fill('M4 -34 L28 38 Q 26 54 8 56 L-2 48 Z',sk[1]);line('M-20 44 Q -24 56 -10 56',5);line('M6 58 Q 24 58 25 40',5.5);line('M-9 57 Q -1 62 6 58',4.5);line('M9 -26 L15 0',4);
 // eyes
 const op=cl(h.open??1,0,1.5);for(const s of[-1,1]){at(s*49,-10,1,0,()=>{X.scale(s,1);const up=-21*op,p=`M-25 4 C -14 ${up} 10 ${up-3} 29 -3 C 18 ${10+3*op} -8 ${13+3*op} -25 4 Z`;
  fill(`M-32 -16 Q 2 -40 36 -14 L30 -4 L-26 2 Z`,s>0?mix(sk[1],'#000000',.12):sk[1]);
  if(op>.15){fill(p,s>0?'#dfd3e6':'#fff8ee');clipDo(p,()=>{const lx=(h.look?h.look[0]:0)*9*s,ly=(h.look?h.look[1]:0)*6;fill(circ([lx+1,ly-3,13.5]),INK);fill(circ([lx+1,ly-3,11]),c.iris);fill(circ([lx+1,ly-3,5.5]),INK);fill(circ([lx-3*s,ly-8,3.6]),'#fff');X.globalAlpha=.35;fill(`M-30 -30 L34 -30 L34 ${up*.5} Q 0 ${up*.55-4} -30 0 Z`,'#2a1830');X.globalAlpha=1});
   line(`M-26 4 C -14 ${up} 10 ${up-3} 32 -5`,c.lash?9:7.5);line(`M-14 ${10+2*op} Q 6 ${15+2*op} 24 2`,3.2);if(c.lash)line('M30 -4 L42 -13',6)}
  else{line('M-26 3 Q 2 14 30 0',7.5)}
  if(c.age){line('M36 6 L48 12',3);line('M36 0 L50 2',3);line('M-16 24 Q 4 32 22 22',3)}
 });
  const r=(s<0?h.bl:h.br)||0,an=(h.ba||0);at(s*50,-50-r*17,1,s*(an*.32-r*.08),()=>{X.scale(s,1);const th=c.lash?.75:1;fill(`M-34 ${6*th} Q -6 ${-16*th} 38 ${-2} Q 8 ${-3*th} -30 ${17*th} Z`,c.brow);line(`M-34 ${6*th} Q -6 ${-16*th} 38 ${-2} Q 8 ${-3*th} -30 ${17*th} Z`,3,c.brow)})}
 if(c.glasses)for(const s of[-1,1]){line(circ([s*49,-6,38]),7,c.glasses);if(s>0)line('M-12 -8 Q 0 -16 12 -8',6,c.glasses)}
 // mouth
 const m=cl(h.mouth||0),sl=h.smile??.4,rd=h.round||0,mw=lerp(43,25,rd)*(m>.05?1:1.02),my=92;
 X.globalAlpha=.5;line(`M-54 54 Q -62 74 ${-52} ${88}`,3.5,INK);line(`M54 54 Q 62 74 52 88`,3.5,INK);X.globalAlpha=1;
 if(m<.08){const q=12*sl;line(`M${-mw} ${my-q} Q 0 ${my+q*1.3} ${mw} ${my-q*1.25}`,7);line(`M${-mw-4} ${my-q-5} Q ${-mw-7} ${my-q+3} ${-mw} ${my-q+5}`,4);line(`M${mw+4} ${my-q*1.25-5} Q ${mw+7} ${my-q+1} ${mw} ${my-q+4}`,4);X.globalAlpha=.75;fill(`M-22 ${my+10} Q 0 ${my+24} 22 ${my+10} Q 0 ${my+15} -22 ${my+10} Z`,sk[1]);X.globalAlpha=1}
 else{const ho=9+m*40,q=10*sl,M0=`M${-mw} ${my-q} C ${-mw*.5} ${my-q-10} ${mw*.5} ${my-q-10} ${mw} ${my-q} C ${mw*.85} ${my+ho} ${-mw*.85} ${my+ho} ${-mw} ${my-q} Z`;
  X.strokeStyle=c.lip;X.lineWidth=17;X.lineJoin='round';X.stroke(P(M0));fill(M0,'#4a1026');clipDo(M0,()=>{fill(circ([0,my+ho+4,22+m*8]),'#e0566a');fill(`M-60 ${my-40} L60 ${my-40} L60 ${my-q+8} Q 0 ${my-q+13} -60 ${my-q+8} Z`,'#fffaf0')});line(M0,5.5)}
 X.translate(-ox,-oy);hairFront(c,t,k);if(c.shades)shadesOnHead(k);
 });}
function torso(c,t){
 cel('M-168 440 L-176 1100 L-14 1100 L0 640 L14 1100 L176 1100 L168 440 Z',c.jeans);line('M0 470 L0 640',6);cel(rrp(-172,444,344,40,8),['#6b3a22','#3c1d18']);cel(rrp(-26,440,52,48,8),['#ffd05a','#b9791f'],{lw:5,sx:6});
 // neck
 cel('M-52 -96 L-60 0 L-96 30 L96 30 L60 0 L52 -96 Z',c.skin);fill('M-52 -64 Q 6 -10 54 -72 L54 -96 L-52 -96 Z',c.skin[1]);
 cel('M-84 6 Q 0 74 84 6 L120 40 L104 470 L-104 470 L-120 40 Z',c.tee,{sx:26});line('M-78 14 Q 0 84 78 14',5);line('M-40 210 Q -10 240 -34 300',4);line('M50 300 Q 20 340 44 390',4);
 const L='M-74 -14 C-120 8 -190 18 -218 74 C-232 150 -214 330 -204 470 L-92 470 C-100 330 -96 170 -62 46 Z',Rr='M74 -14 C120 8 190 18 218 74 C232 150 214 330 204 470 L92 470 C100 330 96 170 62 46 Z';
 cel(L,c.jacket,{sx:-14,sy:10});cel(Rr,[c.jacket[1],c.jacket[1],c.jacket[2]],{rw:10});clipDo(Rr,()=>fill('M60 40 C 90 60 130 30 150 60 C 120 160 120 300 118 480 L80 480 C 96 300 92 160 60 40 Z',c.jacket[0]));
 cel('M-74 -14 L-62 46 C-96 170 -100 330 -92 470 L-116 470 C-122 330 -118 160 -92 30 Z',c.lining,{sx:6});cel('M74 -14 L62 46 C96 170 100 330 92 470 L116 470 C122 330 118 160 92 30 Z',[c.lining[1],c.lining[1]]);
 for(const s of[-1,1]){line(`M${s*196} 250 Q ${s*160} 270 ${s*150} 310`,5);line(`M${s*140} 330 L${s*176} 380`,7);cel(poly([s*100,436],[s*206,436],[s*204,484],[s*98,484]),s<0?c.lining:[c.lining[1],c.lining[1]],{sx:0,sy:8,lw:7});for(let k=1;k<6;k++)line(`M${s*(100+k*17)} 440 L${s*(100+k*17)} 480`,3)}
}
function collar(c){if(c.nocollar)return;for(const s of[-1,1])cel(`M${s*50} -46 C ${s*78} -40 ${s*98} -18 ${s*100} 16 L ${s*66} 52 C ${s*68} 10 ${s*60} -14 ${s*42} -22 Z`,s<0?c.lining:[c.lining[1],c.lining[1]],{sx:4,sy:6,lw:7})}
// pose arms are absolute points: e elbow, w wrist, h hand type, a hand angle (deg), s wrist scale, m mirror
const POSES={
 cam:{L:{e:[-262,300],w:[-196,470],h:'fist',a:170},R:{e:[244,276],w:[142,214],h:'cam',a:0,s:1.62},hd:{tilt:-5,tx:.25,bl:.2,br:.7,smile:.9}},
 shrug:{L:{e:[-262,262],w:[-338,74],h:'open',a:-52,m:1},R:{e:[262,262],w:[338,74],h:'open',a:52},hd:{tilt:8,bl:.9,br:.9,smile:.1,ty:-.1}},
 crossed:{L:{e:[-236,300],w:[84,268],h:'none'},R:{e:[236,306],w:[-92,232],h:'open',a:-74,m:1},hd:{tilt:-4,tx:-.2,bl:-.1,br:.7,ba:.35,smile:.55}},
 thumbs:{L:{e:[-256,290],w:[-214,470],h:'fist',a:170},R:{e:[262,270],w:[226,92],h:'thumb',a:8},hd:{tilt:6,tx:.2,bl:.5,br:.5,smile:1}},
 gasp:{L:{e:[-250,226],w:[-206,-20],h:'open',a:-6,m:1},R:{e:[250,226],w:[206,-20],h:'open',a:6},hd:{mouth:.45,round:.7,open:1.45,bl:1.2,br:1.2,smile:-.4,ty:.1}},
 no:{L:{e:[-250,300],w:[-190,460],h:'fist',a:175},R:{e:[256,250],w:[236,40],h:'point',a:-4},hd:{tilt:0,ba:.9,bl:-.2,br:-.2,smile:-.7,open:.85}},
 think:{L:{e:[-236,310],w:[60,300],h:'none'},R:{e:[210,300],w:[150,96],h:'point',a:-26},hd:{tilt:9,tx:-.3,look:[.7,-.9],bl:.9,br:.1,smile:-.1}},
 facepalm:{L:{e:[-250,300],w:[-196,470],h:'fist',a:170},R:{e:[236,190],w:[128,-120],h:'open',a:-58},hd:{tilt:12,ty:.5,open:0,ba:.3,smile:-.5}},
 hold:{L:{e:[-256,290],w:[-206,470],h:'fist',a:170},R:{e:[262,268],w:[196,120],h:'grip',a:-6},hd:{tilt:5,tx:.3,bl:.3,br:.6,smile:.7}},
 sideR:{L:{e:[-250,300],w:[-196,470],h:'fist',a:170},R:{e:[286,232],w:[392,120],h:'open',a:62},hd:{tilt:-4,tx:.4,look:[.5,.1],bl:.5,br:.5,smile:.8}},
 sideL:{L:{e:[-286,232],w:[-392,120],h:'open',a:-62,m:1},R:{e:[250,300],w:[196,470],h:'fist',a:-170},hd:{tilt:4,tx:-.4,look:[-.5,.1],bl:.5,br:.5,smile:.8}},
};
// puppet(cfg, poseName|pose, {t,u,talk,x,y,s,flip,hd:{overrides}})
function puppet(c,pn,o){const p=typeof pn==='string'?POSES[pn]:pn,t=o.t,u=o.u??9,k=o.still?1:pop(u,0,.3),br=S(t*2.6)*3,tk=o.talk||0,vo=o.vo||0;
 X.save();X.translate(o.x,o.y);X.scale(o.s*(o.flip?-1:1),o.s);X.rotate((1-k)*-.05+S(t*1.7)*.006);{const ph=(((t/DATA.beat)%1)+1)%1,b=ph<.18?ph/.18:Math.pow(1-(ph-.18)/.82,2);X.scale(1+.007*b,1-.012*b);X.translate(0,(1-k)*46+9*b)}
 const q=a=>{const j=S(t*5.2)*5*Math.min(1,tk*3);return{...a,e:[a.e[0]*lerp(.9,1,k),a.e[1]+(1-k)*70+br],w:[a.w[0]*lerp(.72,1,k)+j,a.w[1]+(1-k)*130+br-j]}};
 torso(c,t);if(c.outfit)c.outfit(t);
 const hd={...p.hd,...(o.hd||{})};const bk=((t+.9)%2.9);let op=(hd.open??1)*(bk<.07?1-bk/.07:bk<.15?(bk-.07)/.08:1);
 X.save();X.translate(0,br*.5-tk*5);head(c,{...hd,open:op,tilt:(hd.tilt||0)*k+S(t*3.4)*1.6*Math.min(1,tk*2)+S(t*1.3)*1.2,ty:(hd.ty||0)+tk*.12,mouth:o.mute?(hd.mouth||0):Math.max(tk,hd.mouth||0),round:hd.round??vo},t);X.restore();
 collar(c);if(c.scarf)c.scarf(t);
 if(p.L.h!=='gone')arm(c,-1,q({...p.L,...(o.L||{})}));if(p.R.h!=='gone')arm(c,1,q({...p.R,...(o.R||{})}));X.restore();}

// ===================== LETTERING / OVERLAY =====================
function txt(s,x,y,size,o={}){X.save();X.translate(x,y);if(o.r)X.rotate(o.r);if(o.skew!==0)X.transform(1,0,o.skew??-.1,1,0,0);if(o.k)X.scale(o.k,o.k);X.font=`${size}px Anton`;X.textAlign=o.al||'center';X.textBaseline='middle';X.lineJoin='round';
 if(o.sh!==0){X.fillStyle=X.strokeStyle=INK;X.lineWidth=size*(o.st??.2);X.save();X.translate(size*.05,size*.075);X.strokeText(s,0,0);X.restore();X.strokeText(s,0,0)}
 X.fillStyle=o.c||'#fff';X.fillText(s,0,0);X.restore()}
function tw(s,size){X.font=`${size}px Anton`;return X.measureText(s).width}
function pill(s,u,bg,o={}){const k=pop(u,0,.24);if(k<=0)return;let z=o.size||84;while(tw(s,z)>860)z-=3;const w=tw(s,z)+80,h=z*1.42;at(o.x??540,o.y??372,k,(o.r??-3)*PI/180,()=>{const p=poly([-w/2-14,-h/2],[w/2+14,-h/2],[w/2-14,h/2],[-w/2-34,h/2]);X.save();X.translate(9,12);fill(p,INK);X.restore();X.lineJoin='round';X.strokeStyle=INK;X.lineWidth=16;X.stroke(p);X.fillStyle=bg;X.fill(p);clipDo(p,()=>{X.globalAlpha=.16;for(let i=0;i<14;i++)for(let j=0;j<6;j++)fill(circ([w/2-i*17,h/2-j*17+(i%2)*8,7.5-i*.55]),'#000');X.globalAlpha=1});txt(s,-10,4,z,{st:.12,skew:-.08,c:o.c||'#fff'})})}
function captions(t,CH,DISP){for(let i=0;i<CH.length;i++){const c=CH[i],nx=i+1<CH.length?CH[i+1][2]:c[3]+.35;if(t<c[2]-.03||t>=Math.min(nx-.03,c[3]+.35))continue;
 let s=c[1];DISP.forEach(([a,b])=>s=s.replace(a,b));const ws=s.toUpperCase().split(' '),wt=ws.map(w=>w.length+2),tot=wt.reduce((a,b)=>a+b);let acc=c[2],k=0;ws.forEach((w,j)=>{if(t>=acc-.02)k=j;acc+=(c[3]-c[2])*wt[j]/tot});
 const z=96,L=[[]];let cw=0;ws.forEach((w,j)=>{const q=tw(w+' ',z);if(cw+q>880&&L.at(-1).length){L.push([]);cw=0}L.at(-1).push(j);cw+=q});
 const pg=Math.floor(L.findIndex(l=>l.includes(k))/2),V=L.slice(pg*2,pg*2+2);V.forEach((ln,r)=>{const sp=26,full=ln.reduce((a,j)=>a+tw(ws[j],z)+sp,-sp);let x=540-full/2;ln.forEach(j=>{const w=tw(ws[j],z),on=j===k;txt(ws[j],x+w/2,1400+r*122,z,{c:on?'#ffd23f':'#fff',k:on?1.07:1,skew:-.06});x+=w+sp})});return}}
function hud(clock,sub,t,dur,lab,al=1){X.save();X.globalAlpha=al;fill(rrp(50,66,980,14,7),'rgba(0,0,0,.45)');fill(rrp(50,66,Math.max(14,980*t/dur),14,7),'#ffd23f');
 txt(clock,56,158,104,{al:'left',st:.16});X.font='40px Anton';const w=tw(lab,40)+44;fill(poly([1030-w,122],[1036,122],[1024,184],[1018-w,184]),INK);txt(lab,1030-w/2-6,155,40,{sh:0,c:'#ffd23f',skew:-.08});
 if(sub){const q=tw(sub,42)+42;fill(poly([56,226],[56+q+8,226],[48+q,288],[48,288]),'rgba(21,16,28,.88)');txt(sub,68,258,42,{al:'left',sh:0,skew:-.06})}X.restore()}
function abCard(L,a,b,x,u,c){const k=pop(u,0,.26);if(k<=0)return;at(x,430,k,(L==='A'?-2:2)*PI/180,()=>{const p=rrp(-235,-108,470,216,26);X.save();X.translate(9,12);fill(p,INK);X.restore();X.strokeStyle=INK;X.lineWidth=16;X.stroke(p);fill(p,c);fill(circ([-165,0,58]),INK);txt(L,-165,5,88,{sh:0,c:'#ffd23f'});let z=60;while(Math.max(tw(a,z),tw(b,z))>290)z-=2;txt(a,70,-36,z,{st:.14});txt(b,70,40,z,{st:.14})})}
// grain + halftone, pre-rendered
const GR=[];for(let k=0;k<3;k++){const c=document.createElement('canvas');c.width=360;c.height=640;const q=c.getContext('2d'),d=q.createImageData(360,640),r=rng(77+k*13);for(let i=0;i<d.data.length;i+=4){const v=r()*255;d.data[i]=d.data[i+1]=d.data[i+2]=v;d.data[i+3]=17}q.putImageData(d,0,0);GR.push(c)}
const HT=document.createElement('canvas');HT.width=W;HT.height=H;{const q=HT.getContext('2d');q.fillStyle=INK;for(let y=0,j=0;y<H;y+=15,j++)for(let x=(j%2)*7.5;x<W;x+=15){const e=Math.max(cl((y-1180)/900),cl((x+y*.25-1150)/420)*.7,cl((330-y)/520)*.8);if(e>.03){q.beginPath();q.arc(x,y,e*8.2,0,7);q.fill()}}}
function finish(f){X.save();X.globalAlpha=.3;X.drawImage(HT,0,0);X.globalAlpha=1;X.globalCompositeOperation='overlay';X.drawImage(GR[f%3],0,0,W,H);X.restore()}
// parallax helper: d = depth (0 far .. 1 at the host)
function plane(cam,d,fn){X.save();const z=1+(cam.z-1)*d;X.translate(540,900);X.scale(z,z);X.translate(-540-cam.x*d,-900-cam.y*d);fn();X.restore()}
// diagonal ink wipe: k 0..1, a = old scene, b = new scene
function wipe(k,a,b,col){a();const x=lerp(-500,1700,k);X.save();X.clip(poly([-10,-10],[x+260,-10],[x-260,H+10],[-10,H+10]));b();X.restore();const q=poly([x+190,-10],[x+330,-10],[x-190,H+10],[x-330,H+10]);fill(q,INK);fill(poly([x+215,-10],[x+300,-10],[x-220,H+10],[x-305,H+10]),col)}
function rays(cx,cy,c1,c2,t,n=18){X.fillStyle=c1;X.fillRect(-300,-300,W+600,H+600);for(let i=0;i<n;i++){const a=i/n*2*PI+t*.25,b=a+PI/n;fill(poly([cx,cy],[cx+Co(a)*2600,cy+S(a)*2600],[cx+Co(b)*2600,cy+S(b)*2600]),c2)}}
