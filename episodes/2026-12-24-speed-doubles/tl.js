const lerp=(a,b,x)=>a+(b-a)*x;const sm=(a,b,x)=>{x=Math.min(1,Math.max(0,(x-a)/(b-a)));return x*x*(3-2*x);};const V=(x,y,z)=>new THREE.Vector3(x,y,z);
const popS=(t,a,d=0.3)=>{const x=Math.min(1,Math.max(0,(t-a)/d));if(x<=0)return 0.0001;const e=1-Math.pow(1-x,3);return e*(1+0.3*Math.sin(x*Math.PI));};
man.userData.long.visible=false;man.userData.tip.visible=false;man.userData.fg.visible=false;
const glowTex=(()=>{const c=document.createElement('canvas');c.width=c.height=128;const g=c.getContext('2d');const r=g.createRadialGradient(64,64,0,64,64,64);r.addColorStop(0,'rgba(255,255,255,1)');r.addColorStop(1,'rgba(255,255,255,0)');g.fillStyle=r;g.fillRect(0,0,128,128);return new THREE.CanvasTexture(c);})();
function glow(c,s,o=0.7){const sp=new THREE.Sprite(new THREE.SpriteMaterial({map:glowTex,color:c,transparent:true,opacity:o,depthWrite:false,blending:THREE.AdditiveBlending}));sp.scale.set(s,s,1);scene.add(sp);return sp;}
// ---------- ground world (scrolls along -x) ----------
const GROUND=new THREE.Group();scene.add(GROUND);
const grass=new THREE.Mesh(new THREE.PlaneGeometry(400,400),T(0x7cc96b));grass.rotation.x=-Math.PI/2;grass.receiveShadow=true;GROUND.add(grass);
function roadTex(){const c=document.createElement('canvas');c.width=256;c.height=64;const g=c.getContext('2d');g.fillStyle='#4a4f5c';g.fillRect(0,0,256,64);g.fillStyle='#f4f1e8';g.fillRect(0,4,256,3);g.fillRect(0,57,256,3);g.fillStyle='#ffd34a';g.fillRect(20,30,90,4);g.fillRect(148,30,90,4);const t=new THREE.CanvasTexture(c);t.wrapS=THREE.RepeatWrapping;t.colorSpace=THREE.SRGBColorSpace;t.repeat.set(40,1);return t;}
const RT=roadTex();const road=new THREE.Mesh(new THREE.PlaneGeometry(400,3.2),new THREE.MeshToonMaterial({map:RT,gradientMap:GM}));road.rotation.x=-Math.PI/2;road.position.y=0.01;road.receiveShadow=true;GROUND.add(road);
const PROPS=[];rs=11;
function tree(){const g=new THREE.Group();const tr=M(new THREE.CylinderGeometry(0.1,0.13,0.9,8),T(0x7a5235));tr.position.y=0.45;g.add(tr);const c=[0x3f9e55,0x58b765,0x2f8a4a][Math.floor(rnd()*3)];const l1=M(new THREE.ConeGeometry(0.7,1.4,10),T(c));l1.position.y=1.4;g.add(l1);const l2=M(new THREE.ConeGeometry(0.55,1.1,10),T(c));l2.position.y=2.0;g.add(l2);return g;}
function lamp(){const g=new THREE.Group();const p=M(new THREE.CylinderGeometry(0.04,0.05,2.6,8),T(0x3a3f4b),false);p.position.y=1.3;g.add(p);const a=M(new THREE.BoxGeometry(0.6,0.06,0.08),T(0x3a3f4b),false);a.position.set(0,2.6,0.25);a.rotation.y=Math.PI/2;g.add(a);const b=M(new THREE.SphereGeometry(0.1,10,8),T(0xfff2b0));b.position.set(0,2.55,0.5);g.add(b);return g;}
function house(){const g=new THREE.Group();const c=[0xffb3a7,0xfff0c2,0xbfe3ff,0xd9c7ff][Math.floor(rnd()*4)];const b=M(new THREE.BoxGeometry(2.2,1.6,1.8),T(c));b.position.y=0.8;g.add(b);const r=M(new THREE.ConeGeometry(1.75,1.0,4),T(0xd9584a));r.rotation.y=Math.PI/4;r.position.y=2.1;r.scale.z=0.8;g.add(r);const d=new THREE.Mesh(new THREE.PlaneGeometry(0.4,0.7),new THREE.MeshBasicMaterial({color:0x6b4a36}));d.position.set(0,0.35,0.91);g.add(d);return g;}
const SPAN=80;
for(let i=0;i<26;i++){const o=tree();o.userData.x0=-SPAN/2+i*SPAN/26+rnd()*1.5;o.position.z=-2.4-rnd()*2.5;GROUND.add(o);PROPS.push(o);}
for(let i=0;i<16;i++){const o=lamp();o.userData.x0=-SPAN/2+i*SPAN/16;o.position.z=-1.9;GROUND.add(o);PROPS.push(o);}
for(let i=0;i<10;i++){const o=house();o.userData.x0=-SPAN/2+i*SPAN/10+rnd()*2;o.position.z=-7-rnd()*4;o.rotation.y=(rnd()-0.5)*0.4;GROUND.add(o);PROPS.push(o);}

const HILLS=[];for(let i=0;i<8;i++){const h=M(new THREE.SphereGeometry(10+rnd()*8,20,12,0,6.28,0,Math.PI/2),T(0x6bb85d),false);h.userData.x0=-120+i*32;h.position.z=-45-rnd()*10;h.scale.y=0.5;GROUND.add(h);HILLS.push(h);}
// cheetah (generic spotted big cat)
const CAT=new THREE.Group();{const fur=T(0xf2b84b),dk=new THREE.MeshBasicMaterial({color:0x2a1d16});const body=M(new THREE.CapsuleGeometry(0.22,0.9,8,16),fur);body.rotation.z=Math.PI/2;body.position.y=0.75;CAT.add(body);
 const head=M(new THREE.SphereGeometry(0.2,16,12),fur);head.position.set(0.72,0.88,0);CAT.add(head);for(const s of[-1,1]){const e=M(new THREE.ConeGeometry(0.06,0.1,8),fur);e.position.set(0.7,1.08,s*0.1);CAT.add(e);}
 for(let i=0;i<14;i++){const sp=new THREE.Mesh(new THREE.CircleGeometry(0.035,8),dk);const a=(i%2?1:-1);sp.position.set(-0.5+i*0.075,0.75+0.12*Math.sin(i*2.1),a*0.2);sp.rotation.y=a>0?0:Math.PI;CAT.add(sp);}
 const legs=[];for(const [x,z] of[[0.45,0.12],[0.45,-0.12],[-0.45,0.12],[-0.45,-0.12]]){const l=new THREE.Group();l.position.set(x,0.65,z);const m=M(new THREE.CapsuleGeometry(0.05,0.5,6,10),fur);m.position.y=-0.3;l.add(m);CAT.add(l);legs.push(l);}
 const tail=M(new THREE.CapsuleGeometry(0.035,0.7,6,10),fur);tail.position.set(-0.85,0.85,0);tail.rotation.z=-1.0;CAT.add(tail);CAT.userData.legs=legs;}
scene.add(CAT);
// sonic boom cone + shock ring
const CONE=new THREE.Mesh(new THREE.ConeGeometry(0.9,2.6,32,1,true),new THREE.MeshBasicMaterial({color:0xffffff,transparent:true,opacity:0.45,side:THREE.DoubleSide,depthWrite:false}));CONE.rotation.z=Math.PI/2;scene.add(CONE);
const SHOCK=new THREE.Mesh(new THREE.TorusGeometry(1,0.06,8,48),new THREE.MeshBasicMaterial({color:0xffffff,transparent:true,opacity:0.8}));scene.add(SHOCK);
// plasma shell
const PLASMA=new THREE.Mesh(new THREE.SphereGeometry(1,24,16),new THREE.MeshBasicMaterial({color:0xff8a3a,transparent:true,opacity:0.35,depthWrite:false,blending:THREE.AdditiveBlending}));scene.add(PLASMA);
const PGLOW=glow(0xff7a2a,4,0.8);const TRAIL=new THREE.Mesh(new THREE.ConeGeometry(0.55,4,24,1,true),new THREE.MeshBasicMaterial({color:0xffb347,transparent:true,opacity:0.5,depthWrite:false,blending:THREE.AdditiveBlending,side:THREE.DoubleSide}));scene.add(TRAIL);
// clouds
const CLOUDS=[];for(let i=0;i<14;i++){const g=new THREE.Group();for(let k=0;k<5;k++){const s=M(new THREE.SphereGeometry(0.6+rnd()*0.5,14,10),T(0xffffff),false);s.position.set(k*0.6-1.2,rnd()*0.3,rnd()*0.4);g.add(s);}g.userData.p=V((rnd()-0.5)*14,2+rnd()*10,-2-rnd()*8);scene.add(g);CLOUDS.push(g);}
// space: earth, stars, probe, moon
const EARTH=new THREE.Group();{const oc=M(new THREE.SphereGeometry(30,64,48),T(0x3a8fd9),false);EARTH.add(oc);for(let i=0;i<22;i++){const l=M(new THREE.SphereGeometry(5+rnd()*6,16,12),T(0x6cc36a),false);const th=rnd()*6.28,ph=rnd()*3.14;l.position.setFromSphericalCoords(26.5,ph,th);l.scale.set(1,1,0.35);l.lookAt(0,0,0);EARTH.add(l);}
 for(let i=0;i<16;i++){const c=M(new THREE.SphereGeometry(3+rnd()*3,12,8),T(0xffffff),false);const th=rnd()*6.28,ph=rnd()*3.14;c.position.setFromSphericalCoords(29.6,ph,th);c.scale.set(1,1,0.2);c.lookAt(0,0,0);EARTH.add(c);}
 const atm=glow(0x8fd3ff,75,0.5);EARTH.add(atm);scene.remove(atm);EARTH.add(atm);}
scene.add(EARTH);
const NS=1400;const sp=new Float32Array(NS*3);for(let i=0;i<NS;i++){const v=new THREE.Vector3(rnd()-0.5,rnd()-0.5,rnd()-0.5).normalize().multiplyScalar(60+rnd()*140);sp.set([v.x,v.y,v.z],i*3);}
const SG=new THREE.BufferGeometry();SG.setAttribute('position',new THREE.BufferAttribute(sp,3));const STARS=new THREE.Points(SG,new THREE.PointsMaterial({color:0xffffff,size:0.9,sizeAttenuation:true}));scene.add(STARS);
// warp streaks
const NW=500;const wp=new Float32Array(NW*6);const WSEED=[];for(let i=0;i<NW;i++){const a=rnd()*6.28,r=1.2+rnd()*9;WSEED.push([Math.cos(a)*r,Math.sin(a)*r,-rnd()*120]);}
const WG=new THREE.BufferGeometry();WG.setAttribute('position',new THREE.BufferAttribute(wp,3));const WARP=new THREE.LineSegments(WG,new THREE.LineBasicMaterial({color:0xcfe8ff,transparent:true,opacity:0.9}));scene.add(WARP);
const PROBE=new THREE.Group();{const b=M(new THREE.CylinderGeometry(0.35,0.35,0.5,8),T(0xd9b24a));PROBE.add(b);const sh=M(new THREE.CylinderGeometry(0.9,0.9,0.08,24),T(0xf4f1e8));sh.position.y=0.4;PROBE.add(sh);for(const s of[-1,1]){const p=M(new THREE.BoxGeometry(1.2,0.02,0.4),T(0x2f4c8a));p.position.set(s*0.9,-0.05,0);PROBE.add(p);}const an=M(new THREE.CylinderGeometry(0.02,0.02,0.6,6),T(0xb7bec7),false);an.position.y=-0.5;PROBE.add(an);}
scene.add(PROBE);
const MOON=M(new THREE.SphereGeometry(4,32,24),T(0xc9c6bd),false);{for(let i=0;i<10;i++){const c=M(new THREE.SphereGeometry(0.4+rnd()*0.5,10,8),T(0xa9a59b),false);const th=rnd()*6.28,ph=rnd()*3.14;c.position.setFromSphericalCoords(3.8,ph,th);c.scale.set(1,1,0.3);c.lookAt(0,0,0);MOON.add(c);}}scene.add(MOON);
const SPD=t=>5*Math.pow(2,Math.min(t,27.68));
// ---------- poses ----------
function runPose(t,f){const ph=t*f;const s=Math.sin(ph),c=Math.cos(ph);return {tx:0.25,axL:1.1*s,axR:-1.1*s,exL:-1.3,exR:-1.3,azL:-0.1,azR:0.1,lxL:-1.0*s,lxR:1.0*s,kxL:0.9+0.7*Math.max(0,c),kxR:0.9+0.7*Math.max(0,-c),dy:-0.04+0.05*Math.abs(c),nx:-0.15};}
const FLY={tx:0,axR:-3.0,exR:0,azR:0.05,axL:-0.2,azL:-0.15,exL:-0.3,lxL:0.05,lxR:-0.1,kxL:0.25,kxR:0.1,nx:-1.2};
const SEG=window.SEG||[];window.setSeg=s=>{SEG.length=0;s.forEach(x=>SEG.push(x));};
let shake=0;let rel=false;
window.renderAt=function(T0){
  let t=T0;const LOOP=33.35;let loopT=-1;if(t>=LOOP){loopT=t-LOOP;t=Math.max(0,loopT-0.45);} // tail returns to start
  [CAT,CONE,SHOCK,PLASMA,PGLOW,TRAIL,EARTH,STARS,WARP,PROBE,MOON,...CLOUDS].forEach(o=>o.visible=false);GROUND.visible=false;
  man.position.set(0,0,0);man.rotation.set(0,Math.PI/2,0);let p,cp,lk;rel=false;const v=SPD(t)/3.6;
  // scroll distance (capped visual speed)
  const vis=t<9?(5/3.6)/Math.log(2)*(Math.pow(2,Math.min(t,6))-1)+(t>6?(t-6)*(5/3.6)*64:0):0;
  if(t<10.5){
    GROUND.visible=true;const d=Math.min(vis, 99999);RT.offset.x=d/10;
    PROPS.forEach(o=>{let x=((o.userData.x0-d)%SPAN+SPAN*1.5)%SPAN-SPAN/2;o.position.x=x;});HILLS.forEach(h=>{h.position.x=((h.userData.x0-d*0.15)%256+384)%256-128;});
    const f=lerp(7,24,sm(0,5,t));p=runPose(t,f);
    if(t<4){cp=V(lerp(-0.2,0.4,t/4),1.05,4.4);lk=V(0.5,1.05,0);}
    else if(t<8){CAT.visible=t<7.8;const u=t-4;CAT.position.set(lerp(1.5,-6,sm(1.2,3.6,u)),0,-1.0);CAT.rotation.y=0;const ph=t*22;CAT.userData.legs.forEach((l,j)=>l.rotation.z=0.9*Math.sin(ph+(j<2?0:Math.PI)+(j%2)*0.3));
      cp=V(lerp(2.6,2.0,u/4),0.75,lerp(3.2,3.6,u/4));lk=V(-0.5,0.85,-0.4);}
    else{const u=t-8;const lift=sm(1.2,2.5,u);man.position.y=lift*1.5;if(lift>0.3)p=FLY;man.rotation.z=0;
      CONE.visible=true;CONE.position.set(-1.0,man.position.y+(lift>0.3?0.2:1.0),0);CONE.material.opacity=0.5*(1-sm(1.5,2.5,u))+0.15;
      SHOCK.visible=u<1.2;const k=sm(0,1.2,u);SHOCK.scale.setScalar(0.5+k*6);SHOCK.material.opacity=0.85*(1-k);SHOCK.position.set(-0.3,1.0,0);SHOCK.rotation.y=Math.PI/2;
      shake=(1-sm(0,0.8,u))*0.12;rel=true;cp=V(lerp(-3.4,-3.0,u/2.5)+shake*Math.sin(t*80),0.5+shake*Math.cos(t*70),lerp(2.6,3.4,lift));lk=V(0.2,0,0);}
    if(p===FLY){man.rotation.set(0,Math.PI/2,0);man.rotateX(Math.PI/2*0.9);}
  } else if(t<13){
    // rising flight over shrinking land, glow builds near 12.4
    const u=t-10.5;GROUND.visible=true;const alt=1.5+Math.pow(u,2.2)*6;GROUND.position.y=-alt;const d=vis+u*200;RT.offset.x=d/10;
    PROPS.forEach(o=>{o.position.x=((o.userData.x0-d)%SPAN+SPAN*1.5)%SPAN-SPAN/2;});
    p=FLY;man.rotation.set(0,Math.PI/2,0);man.rotateX(Math.PI/2*lerp(0.9,0.55,sm(0,2.5,u)));
    CLOUDS.forEach((c,j)=>{c.visible=true;const q=c.userData.p;c.position.set(((q.x-u*30-j*3)%30+45)%30-15,q.y-alt*0.6,q.z);});
    const g=sm(1.8,2.5,u);PLASMA.visible=PGLOW.visible=TRAIL.visible=g>0.01;PLASMA.scale.set(1.1,1.1,1.1);PLASMA.material.opacity=0.35*g;PGLOW.material.opacity=0.8*g;
    scene.background=new THREE.Color(0x8fd3ff).lerp(new THREE.Color(0x24357a),sm(0,2.5,u));
    rel=true;cp=V(lerp(-3.0,-3.4,u/2.5),lerp(0.6,-0.3,u/2.5),lerp(3.4,3.8,u/2.5));lk=V(0.3,0,0);
  } else if(t<17.5){
    const u=t-13;STARS.visible=true;EARTH.visible=true;p=FLY;
    const up=Math.pow(u,1.6)*2.2;EARTH.position.set(0,-31.5-up*1.0,-4);EARTH.rotation.y=t*0.05;
    man.rotation.set(-Math.PI/2*0.9,0,0);man.position.set(0,0,0);// flying up (+y)
    const g=1-sm(1.5,3.0,u);PLASMA.visible=PGLOW.visible=TRAIL.visible=g>0.02;PLASMA.material.opacity=0.38*g;PGLOW.material.opacity=0.85*g;
    scene.background=new THREE.Color(0x24357a).lerp(new THREE.Color(0x03040c),sm(0,2.5,u));
    rel=true;const w=sm(0,4.5,u);cp=V(lerp(2.0,2.8,w),lerp(1.4,3.2,w),lerp(3.4,5.4,w));lk=V(0,lerp(-0.2,-0.9,w),0);
  } else if(t<24.2){
    const u=t-17.5;STARS.visible=true;scene.background=new THREE.Color(0x03040c);p=FLY;man.rotation.set(0,Math.PI/2,0);man.rotateX(Math.PI/2*0.92);
    man.position.y=0.15*Math.sin(t*1.5);
    PROBE.visible=true;PROBE.position.set(lerp(6,-12,sm(0.2,2.6,u)),1.6,-2.2);PROBE.rotation.set(0.3,t*0.5,0.5);
    MOON.visible=true;MOON.position.set(lerp(40,-40,sm(1.8,6.6,u)),-3,-20);MOON.rotation.y=t*0.1;
    STARS.position.x=-u*2;
    rel=true;cp=V(lerp(0.5,-0.4,u/6.7),0.35,lerp(4.8,5.4,u/6.7));lk=V(0,0.05,0);
  } else if(t<27.68){
    const u=t-24.2;scene.background=new THREE.Color(0x03040c);STARS.visible=true;WARP.visible=true;p=FLY;
    man.rotation.set(0,0,0);man.rotateX(Math.PI/2*0.92);man.position.set(0,-0.6,0); // flying toward +z (camera)
    const L=0.5+Math.pow(2,u)*1.2;const sp2=40+Math.pow(2,u)*25;for(let i=0;i<NW;i++){const [x,y,z0]=WSEED[i];let z=((z0+t*sp2)%120+120)%120-115;wp.set([x,y,z,x,y,z-L],i*6);}WG.attributes.position.needsUpdate=true;
    shake=0.02*u;cp=V(shake*Math.sin(t*90),0.4+shake*Math.cos(t*77),lerp(3.6,2.8,u/3.5));lk=V(0,-0.3,0);
  } else {
    const u=t-27.68;scene.background=new THREE.Color(0x03040c);STARS.visible=true;p={...FLY,nx:-1.0,axL:-0.6,azL:-0.5};
    man.rotation.set(0,0,0);man.rotateX(Math.PI/2*0.5);man.position.set(0,0,0);
    rel=true;const an=lerp(-0.6,0.8,sm(0,5.6,u));cp=V(Math.sin(an)*3.8,0.5,Math.cos(an)*3.8);lk=V(0,0.15,0);
  }
  if(t<10.5&&!(t>=8&&man.position.y>0.4)){scene.background=new THREE.Color(0x8fd3ff);}
  if(t<10.5)GROUND.position.y=0;
  pose(man,p);man.updateMatrixWorld(true);
  const C=new THREE.Vector3();man.userData.torso.getWorldPosition(C);
  if(PLASMA.visible){PLASMA.position.copy(C);PGLOW.position.copy(C);const dir=t<13?V(-1,-0.4,0).normalize():V(0,-1,0);TRAIL.position.copy(C).addScaledVector(dir,2.3);TRAIL.quaternion.setFromUnitVectors(V(0,-1,0),dir.clone().negate());TRAIL.material.opacity=PLASMA.material.opacity*1.3;}
  if(rel){cp=C.clone().add(cp);lk=C.clone().add(lk);}
  // lighting
  const space=t>=13;hemi.color.set(space?0xbfcfff:0xffffff);hemi.groundColor.set(space?0x202030:0x8a8070);hemi.intensity=space?0.9:1.3;sun.color.set(0xfff4e0);sun.intensity=space?2.4:2.0;
  sun.position.set(-6,10,8);sun.target.position.set(0,0,0);const sc=sun.shadow.camera;sc.left=-8;sc.right=8;sc.top=8;sc.bottom=-8;sc.near=1;sc.far=40;sc.updateProjectionMatrix();
  cam.fov=t>=24.2&&t<27.68?lerp(46,70,sm(24.2,27.68,t)):44;cam.position.copy(cp);cam.lookAt(lk);cam.updateProjectionMatrix();
  R.render(scene,cam);return R.domElement.toDataURL('image/jpeg',0.94);
};
window.READY=true;
</script></body></html>
