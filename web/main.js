import * as THREE from 'three';
import {OrbitControls} from 'three/addons/controls/OrbitControls.js';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {DRACOLoader} from 'three/addons/loaders/DRACOLoader.js';
import {Sky} from 'three/addons/objects/Sky.js';
import {EffectComposer} from 'three/addons/postprocessing/EffectComposer.js';
import {RenderPass} from 'three/addons/postprocessing/RenderPass.js';
import {DepthAOPass} from './ao.js';
import {UnrealBloomPass} from 'three/addons/postprocessing/UnrealBloomPass.js';
import {OutputPass} from 'three/addons/postprocessing/OutputPass.js';
import {SMAAPass} from 'three/addons/postprocessing/SMAAPass.js';

const $=s=>document.querySelector(s), touch=matchMedia('(pointer:coarse)').matches, V3=THREE.Vector3;
const still=matchMedia('(prefers-reduced-motion:reduce)').matches;
const R=new THREE.WebGLRenderer({antialias:false,powerPreference:'high-performance',logarithmicDepthBuffer:false});
R.setPixelRatio(Math.min(devicePixelRatio,touch?1.25:1.5));R.toneMapping=THREE.ACESFilmicToneMapping;
R.shadowMap.enabled=true;R.shadowMap.type=THREE.PCFShadowMap;R.shadowMap.autoUpdate=false;document.body.prepend(R.domElement);
const scene=new THREE.Scene(), cam=new THREE.PerspectiveCamera(46,1,1,9000);scene.fog=new THREE.FogExp2(0xffffff,.00034);
const ctl=new OrbitControls(cam,R.domElement);Object.assign(ctl,{enableDamping:true,dampingFactor:.07,maxPolarAngle:1.53,minDistance:4,maxDistance:1500,zoomToCursor:true});

// ---- light
const sun=new THREE.DirectionalLight(0xffffff,3);sun.castShadow=true;sun.shadow.mapSize.set(touch?2048:4096,touch?2048:4096);sun.shadow.normalBias=.25;sun.shadow.bias=-.0004;scene.add(sun,sun.target);
const hemi=new THREE.HemisphereLight(0xbfd4ee,0x5b5348,.4);scene.add(hemi);
const sky=new Sky();sky.scale.setScalar(8000);scene.add(sky);const SU=sky.material.uniforms;SU.rayleigh.value=1.3;if(SU.cloudCoverage)SU.cloudCoverage.value=.22;SU.mieCoefficient.value=.008;SU.mieDirectionalG.value=.8;
const dim={value:1},hzU={value:new THREE.Color()};sky.material.onBeforeCompile=s=>{s.uniforms.uDim=dim;s.uniforms.uHz=hzU;s.fragmentShader='uniform float uDim;uniform vec3 uHz;\n'+s.fragmentShader.replace(/gl_FragColor\s*=\s*vec4\(\s*(\w+)\s*,\s*1\.0\s*\)\s*;/,'gl_FragColor=vec4(mix(uHz,mix(vec3(.010,.017,.040),$1*.55,uDim),smoothstep(-.01,.16,normalize(vWorldPosition-cameraPosition).y)),1.);')};
const pm=new THREE.PMREMGenerator(R), envScene=new THREE.Scene(), envSky=new THREE.Mesh(new THREE.SphereGeometry(50,24,12),new THREE.ShaderMaterial({side:THREE.BackSide,uniforms:{a:{value:new THREE.Color()},b:{value:new THREE.Color()},c:{value:new THREE.Color()}},vertexShader:'varying vec3 p;void main(){p=normalize(position);gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',fragmentShader:'varying vec3 p;uniform vec3 a,b,c;void main(){float h=normalize(p).y;gl_FragColor=vec4(h>0.?mix(b,a,pow(h,.5)):mix(b,c,min(1.,-h*5.)),1.);}'}));envScene.add(envSky);let env;

// ---- materials, matched to the Blender ones by name
const TL=new THREE.TextureLoader(), night={value:0},late={value:0}, mats={};
const tex=(f,srgb,rep=true)=>{const t=TL.load('./assets/tex/'+f);t.flipY=false;t.anisotropy=8;if(srgb)t.colorSpace=THREE.SRGBColorSpace;if(rep)t.wrapS=t.wrapT=THREE.RepeatWrapping;return t};
const GRID={apt:[4,2,.3],off:[8,2,.3],glass:[8,4,.3],res:[4,2,.3],ryo:[4,2,.62],gres:[2,1,.3],gshop:[4,1,.5]};
const FLAT={arcade:[0xe8e8e2,.45,.3],wood:[0x59412f,.6,0],wire:[0x222222,.6,0],iron:[0x59595b,.42,0],vermil:[0xcd583d,.45,.06],bronze:[0xffffff,.52,.03],gold:[0xe8bf74,.34,.10],lacquer:[0xcb5236,.38,.10],enamel:[0xe6e6e3,.35,0],cloth:[0xffffff,.92,0],collide:[0xffffff,1,0],water:[0x3d4640,.10,0]};
const GLOW={lamp:[0xffeed6,.80],lantern:[0xff9a4d,1.0],rlamp:[0xff8a70,1.25],shoji:[0xffd9a0,.80]},ALIAS={willow:'leaf',rock:'conc',plaster:'conc',stone:'conc',hall:'washi',bamboo:'washi',paper:'washi',shoji:'washi',lamp:'washi',lantern:'washi',rlamp:'washi'};
const tinted=(m,n,k)=>{m.onBeforeCompile=s=>{s.fragmentShader=s.fragmentShader.replace('#include <emissivemap_fragment>','#include <emissivemap_fragment>\n totalEmissiveRadiance*='+k+';')};m.customProgramCacheKey=()=>'t'+n};
function material(n){
  if(mats[n])return mats[n];let m;
  if(FLAT[n]){const[c,r,e]=FLAT[n];m=new THREE.MeshStandardMaterial({color:c,roughness:r,vertexColors:true,side:THREE.DoubleSide});m.userData.e=e;if(e)m.emissive.set(n=='gold'?0xb07a2c:n=='lacquer'?0xa02408:0xffe6bd);if(n=='gold')m.metalness=.75;if(n=='bronze')m.metalness=.3}
  else if(n=='ground'){m=new THREE.MeshStandardMaterial({map:tex('ground.jpg',1,0),roughness:1});const an=tex('asph_n.jpg'),ar=tex('asph_r.jpg');for(const t of[an,ar])t.repeat.set(1311.9/2.4,1220.5/2.4);m.normalMap=an;m.normalScale.set(1,-1);m.roughnessMap=ar;const g=tex('glow_now.jpg',1,0),d=tex('conc_c.jpg',0);
    m.onBeforeCompile=s=>{Object.assign(s.uniforms,{uN:night,tG:{value:g},tD:{value:d},tA:{value:tex('asph_c.jpg',1)},tL:{value:tex('lane.jpg',0,0)}});s.fragmentShader='uniform float uN;uniform sampler2D tG,tD,tA,tL;float lane;\n'+s.fragmentShader.replace('#include <map_fragment>',`#include <map_fragment>
      vec2 q=vMapUv*vec2(1311.9,1220.5);float dt=texture2D(tD,q/3.1).g*.6+texture2D(tD,q/.83).g*.4;diffuseColor.rgb*=mix(1.,dt/.62,.30);lane=texture2D(tL,vMapUv).r;vec2 qa=vMapUv*vec2(546.6,508.5);diffuseColor.rgb=mix(diffuseColor.rgb,texture2D(tA,qa).rgb*1.3*(.95+.10*texture2D(tD,q/9.7).g),lane);`).replace('#include <roughnessmap_fragment>','#include <roughnessmap_fragment>\nroughnessFactor=mix(.93,roughnessFactor,lane);').replace('#include <normal_fragment_maps>','vec3 n0=normal;\n#include <normal_fragment_maps>\nnormal=normalize(mix(n0,normal,lane));').replace('#include <emissivemap_fragment>','totalEmissiveRadiance+=texture2D(tG,vMapUv).rgb*diffuseColor.rgb*uN*mix(3.2,2.0,lane);')}}
  else if(n=='eground'){m=new THREE.MeshStandardMaterial({map:tex('eground.jpg',1,0),normalMap:tex('soil_n.jpg'),roughness:.95});m.normalMap.repeat.set(1570/2.6,1520/2.6);m.normalScale.set(.7,-.7);const g=tex('glow_edo.jpg',1,0),d=tex('soil_c.jpg',0);
    m.onBeforeCompile=s=>{Object.assign(s.uniforms,{uN:night,tG:{value:g},tD:{value:d}});s.fragmentShader='uniform float uN;uniform sampler2D tG,tD;\n'+s.fragmentShader.replace('#include <map_fragment>',`#include <map_fragment>
      vec2 q=vMapUv*vec2(1570.,1520.);float dt=texture2D(tD,q/2.6).g*.5+texture2D(tD,q/.9).g*.3+texture2D(tD,q/11.).g*.2;diffuseColor.rgb*=mix(1.,dt/.43,.8);`).replace('#include <emissivemap_fragment>','totalEmissiveRadiance+=texture2D(tG,vMapUv).rgb*diffuseColor.rgb*uN*2.3;')};m.customProgramCacheKey=()=>'eground'}
  else if(n=='sign'){m=new THREE.MeshStandardMaterial({map:tex('sign.jpg',1),roughness:.85,vertexColors:true,side:THREE.DoubleSide,emissive:0xffb066});m.emissiveMap=m.map;m.userData.e=.22;tinted(m,n,'vColor.rgb')}
  else if(n=='folk'){m=new THREE.MeshStandardMaterial({roughness:.85,vertexColors:true,side:THREE.DoubleSide,emissive:0xffb066});m.userData.e=.05;tinted(m,n,'vColor.rgb')}
  else if(n=='face')m=new THREE.MeshStandardMaterial({map:tex('face.jpg',1),roughness:.52,vertexColors:true,side:THREE.DoubleSide});
  else if(n=='hakage')m=new THREE.MeshStandardMaterial({map:tex('hakage.png',1),alphaTest:.34,roughness:.9,vertexColors:true,side:THREE.DoubleSide});
  else if(n=='today'||n=='todayl'){m=new THREE.MeshStandardMaterial({map:tex('today.jpg',1,0),roughness:.8,vertexColors:true,side:THREE.DoubleSide});if(n=='todayl'){m.emissive.set(0xffffff);m.emissiveMap=m.map;m.userData.e=.85}else{m.emissive.set(0xffc890);m.emissiveMap=m.map;m.userData.e=.10}}
  else if(n=='sakura'){m=new THREE.MeshStandardMaterial({map:tex('sakura.png',1),alphaTest:.28,roughness:.9,vertexColors:true,side:THREE.DoubleSide,emissive:0xffb9b4});m.emissiveMap=m.map;m.userData.e=.06;m.userData.d=.34}
  else if(n=='roof')m=new THREE.MeshStandardMaterial({map:tex('ortho.jpg',1,0),roughness:.88,side:THREE.DoubleSide});
  else{const al=ALIAS[n]||n,r=tex(al+'_r.jpg');m=new THREE.MeshStandardMaterial({map:tex(al+'_c.jpg',1),normalMap:tex(al+'_n.jpg'),roughnessMap:r,roughness:1,metalness:0,vertexColors:true,side:n=='leaf'?THREE.FrontSide:THREE.DoubleSide});m.normalScale.set(.8,-.8);
    if(GLOW[n]){m.emissive.set(GLOW[n][0]);m.userData.e=GLOW[n][1];m.emissiveMap=m.map;tinted(m,n,'vColor.rgb')}
    if(/^(timber|hall|plaster|shikkui|shitami)$/.test(n)){m.emissive.set(n=='hall'?0xffc27a:0xffb066);m.userData.e=n=='hall'?.34:n=='timber'?.12:.07;m.emissiveMap=m.map;tinted(m,n,'vColor.rgb')}   // stands in for light bouncing around the lane
    if(/^(res|ryo|apt|off|glass|gres|gshop|gryo)$/.test(n)){m.emissiveMap=tex(n+'_e.jpg',1);m.emissive.set(0xffffff);m.userData.e=n=='gryo'?1.1:n=='glass'?.6:.9;const g=GRID[n];if(g)m.onBeforeCompile=s=>{s.uniforms.uLate=late;s.fragmentShader='uniform float uLate;\n'+s.fragmentShader.replace('#include <emissivemap_fragment>',`#include <emissivemap_fragment>
 vec2 wc=floor(vec2(vEmissiveMapUv.x,1.-vEmissiveMapUv.y)*vec2(${g[0]}.,${g[1]}.));float sd=floor(vColor.r*4000.+.5)*.37;totalEmissiveRadiance*=step(fract(sin(dot(vec3(wc,sd),vec3(12.9898,78.233,37.719)))*43758.5453),${g[2]}*(1.-${n=='ryo'?'.45':'.80'}*uLate));`)};m.customProgramCacheKey=()=>n}}
  if(/^(apt|off|gshop)$/.test(n))m.color.setScalar(1.5);if(/^(res|gres)$/.test(n))m.color.setScalar(1.3);   // today's walls, lifted towards daylight photographs
  return mats[n]=m;
}

// crowd copies of a material: jointed figures (same motion as scripts/pose.py), and a little warm light bounces back at night
// uv1.x = signed arm weight (1 upper arm, 2 forearm), 1-uv1.y = 1 head, 2/4 right/left leg, 6 carried thing, 0 body
const RIG=`attribute vec4 pA,pB,pC,pD;
vec2 rot2(vec2 q,float a){float c=cos(a),s=sin(a);return vec2(q.x*c-q.y*s,q.x*s+q.y*c);}
void rig(inout vec3 P,inout vec3 N){vec3 v=vec3(P.x,-P.z,P.y),n=vec3(N.x,-N.z,N.y);float x=uv1.x,z=1.-uv1.y,sc=pD.z,dz=pD.w,rg=step(abs(z-2.),.5),lg=step(abs(z-4.),.5);
 float q=clamp((.88*sc-v.z)/(.83*sc),0.,1.05);vec2 f=pA.xy*rg+pA.zw*lg;v.y+=f.x*q+1.6*f.y*sin(3.14159*clamp(q,0.,1.));v.z+=f.y*q;
 if(dz>.12){float lo=rg*pB.x+lg*pB.y,ya=rg*pB.z+lg*pB.w;vec2 c=vec2((rg-lg)*.072*sc,f.x*q+.02);v.xy=c+rot2(v.xy-c,ya*q);n.xy=rot2(n.xy,ya*q);v.x+=lo*q;}      // the courtesan on high clogs: pB carries the outward sweep and turn of the feet, her arms being folded
 if(dz>-.1&&abs(z)<.5&&abs(x)<.01&&v.z<.86*sc){float w=clamp(v.x*6.5,-1.,1.)*.5+.5;v.y+=mix(pA.z,pA.x,w)*.86*pow(clamp((.86*sc-v.z)/(.80*sc),0.,1.),1.15);if(dz>.12)v.x+=mix(pB.y,pB.x,w)*.45*clamp((.70*sc-v.z)/(.70*sc),0.,1.);}
 float r=step(0.,x),w=abs(x),ar=step(dz,.12),e=ar*clamp(w-1.,0.,1.)*mix(pB.w,pB.z,r),a=ar*clamp(w,0.,1.)*mix(pB.y,pB.x,r);vec2 o=vec2(-.018*sc,1.04*sc+dz),h=vec2(-.012*sc,1.252*sc+dz);
 v.yz=o+rot2(v.yz-o,e);v.yz=h+rot2(v.yz-h,a);n.yz=rot2(n.yz,e+a);
 float hd=z>.02&&z<1.5?min(z,1.):0.;vec2 k=vec2(-.01*sc,1.36*sc+dz);v.yz=k+rot2(v.yz-k,-pD.x*hd);n.yz=rot2(n.yz,-pD.x*hd);v.xy=rot2(v.xy,pC.w*hd);n.xy=rot2(n.xy,pC.w*hd);
 float t=smoothstep(.90*sc+dz,1.22*sc+dz,v.z)*pC.x;v.xy=rot2(v.xy,t);n.xy=rot2(n.xy,t);
 float bw=-pD.y*smoothstep(.86*sc+dz,1.08*sc+dz,v.z);vec2 b=vec2(0.,.92*sc+dz);v.yz=b+rot2(v.yz-b,bw);n.yz=rot2(n.yz,bw);
 float u=clamp(v.z/.9,0.,1.);v.x+=pC.y*u;v.z+=pC.z*u*(1.-rg)*(1.-lg);P=vec3(v.x,v.z,-v.y);N=vec3(n.x,n.z,-n.y);}
`;
function crowdMat(k){const id=k+'C';if(mats[id])return mats[id];const m=material(k).clone();if(!m.userData.e){m.emissive.set(0xffb066);m.emissiveMap=m.map;m.userData.e=k=='face'?.24:.20}
  m.onBeforeCompile=s=>{s.vertexShader=(/attribute vec2 uv1/.test(s.vertexShader)?'':'attribute vec2 uv1;\n')+RIG+s.vertexShader.replace('#include <beginnormal_vertex>','#include <beginnormal_vertex>\n vec3 rigP=position;rig(rigP,objectNormal);').replace('#include <begin_vertex>','vec3 transformed=rigP;');s.fragmentShader=s.fragmentShader.replace('#include <emissivemap_fragment>','#include <emissivemap_fragment>\n totalEmissiveRadiance*=vColor.rgb;')};m.customProgramCacheKey=()=>'crowd3';return mats[id]=m}

// ---- time of day
const L3=(a,b,t)=>a.clone().lerp(b,t), C=(r,g,b)=>new THREE.Color(r,g,b), sm=THREE.MathUtils.smoothstep, dir=new V3();
let shadowDirty=true, sunUp=1;
function setTime(h){
  const a=(h-12)/12*Math.PI, lat=35.72*Math.PI/180, dec=.10;                 // early-spring sun over Tokyo
  const el=Math.asin(Math.sin(lat)*Math.sin(dec)+Math.cos(lat)*Math.cos(dec)*Math.cos(a));
  const az=Math.atan2(Math.sin(a),Math.cos(a)*Math.sin(lat)-Math.tan(dec)*Math.cos(lat))+Math.PI;   // from north, clockwise
  dir.set(Math.sin(az)*Math.cos(el),Math.sin(el),-Math.cos(az)*Math.cos(el));
  const e=el*180/Math.PI, day=sm(e,-5,9), warm=1-sm(e,2,28), n=1-sm(e,-3,9);sunUp=day;
  SU.sunPosition.value.copy(dir);dim.value=day;night.value=n;
  const moon=e<-2;if(moon)dir.set(-.45,.75,.48).normalize();
  sun.color.copy(moon?C(.6,.72,1):L3(C(1,.93,.83),C(1,.52,.24),warm));sun.intensity=moon?.22:5.2*sm(e,-2,10);
  hemi.intensity=.10+(era=='now'?.34:.08)*day;hemi.color.copy(L3(C(.22,.32,.6),C(.75,.85,1),day));
  const hz=L3(C(.028,.040,.082),L3(C(.72,.92,1.18),C(.80,.50,.33),warm*.8),day);scene.fog.color.copy(hz);hzU.value.copy(hz);far.material.color.copy(C(.16,.165,.17));
  const u=envSky.material.uniforms;u.a.value.copy(L3(C(.02,.035,.09),C(.30,.48,.85),day));u.b.value.copy(hz);u.c.value.copy(L3(C(.02,.02,.022),C(.20,.19,.175),day));
  env?.dispose();env=pm.fromScene(envScene,0,.1,100);scene.environment=env.texture;scene.environmentIntensity=.85-(era=='now'?.12:.33)*day;
  R.toneMappingExposure=.80+.35*n+.48*warm*(1-n);bloom.strength=.06+.24*n;
  for(const m of Object.values(mats))if(m.userData.e)m.emissiveIntensity=m.userData.e*n+(m.userData.d||0)*day;
  hour=h;shadowDirty=true;late.value=sm(h,21.5,26);const H=Math.floor(h)%24,nx=h>=24?'翌':'';$('#clock').textContent=`${nx}${H}:${String(Math.round((h%1)*60)).padStart(2,'0')}`;$('#time').setAttribute('aria-valuetext',$('#clock').textContent);
}
const far=new THREE.Mesh(new THREE.PlaneGeometry(16000,16000),new THREE.MeshStandardMaterial({roughness:1}));far.rotation.x=-Math.PI/2;far.position.y=-1;scene.add(far);

// ---- post
const comp=new EffectComposer(R,new THREE.WebGLRenderTarget(4,4,{type:THREE.HalfFloatType,depthTexture:new THREE.DepthTexture(4,4,THREE.FloatType)}));comp.addPass(new RenderPass(scene,cam));
if(!touch)comp.addPass(new DepthAOPass(cam));
const bloom=new UnrealBloomPass(new THREE.Vector2(4,4),.2,.45,.92);comp.addPass(bloom);comp.addPass(new OutputPass());comp.addPass(new SMAAPass());
function size(){const w=innerWidth,h=innerHeight;cam.aspect=w/h;cam.updateProjectionMatrix();R.setSize(w,h);comp.setPixelRatio(R.getPixelRatio());comp.setSize(w,h)}addEventListener('resize',size);size();

// ---- world: two periods on the same coordinates, each loaded when first shown
const draco=new DRACOLoader().setDecoderPath('./vendor/draco/'),ERA={};let era=null,E=null;
const solidMap=f=>new Promise((ok,ng)=>{const im=new Image();im.onload=()=>{const c=document.createElement('canvas');c.width=im.width;c.height=im.height;const x=c.getContext('2d',{willReadFrequently:true});x.drawImage(im,0,0);const a=x.getImageData(0,0,im.width,im.height).data,d=new Uint8Array(im.width*im.height);for(let i=0;i<d.length;i++)d[i]=a[i*4];ok({w:im.width,h:im.height,d})};im.onerror=ng;im.src='./assets/tex/'+f});
const get=(f,k)=>fetch('./assets/'+f).then(r=>{if(!r.ok)throw Error(f);return r[k]()});
const load=n=>ERA[n]??=Promise.all([new GLTFLoader().setDRACOLoader(draco).loadAsync(`./assets/${n}.glb`),get(n+'.json','json'),get(n+'_h.bin','arrayBuffer'),solidMap(`solid_${n}.png`)]).then(([g,data,h,solid])=>{
  const figs={};g.scene.traverse(o=>{if(!o.isMesh)return;const k=o.material.name,pm=/^([hp])(\d\d)_/.exec(o.name);if(pm){(figs[pm[1]+ +pm[2]]??=[]).push([k,o.geometry]);o.visible=false;return}o.material=material(k);o.castShadow=!/^(ground|eground|wire|lamp|lantern|rlamp|shoji|cloth|iron|hall|bamboo|collide|water)$/.test(k);o.receiveShadow=true;if(k=='collide')o.visible=false});
  g.scene.visible=false;scene.add(g.scene);return{root:g.scene,crowd:data.people?makeCrowd(data.people,figs,g.scene):null,data,m:data.m,hw:data.h[0],hh:data.h[1],hgt:new Int16Array(h),solid,LF:[...data.fronts.map(f=>[...f,1]),...data.lamps.map(f=>[...f,0])]}}).catch(e=>{delete ERA[n];throw e});
const uvOf=(x,z)=>{const m=E.m;return[m[0]*x-m[1]*z+m[2],m[3]*x-m[4]*z+m[5]]};
const heightAt=(x,z)=>{const[p,q]=uvOf(x,z),W=E.hw,H=E.hh,u=THREE.MathUtils.clamp(p*(W-1),0,W-1.01),v=THREE.MathUtils.clamp(q*(H-1),0,H-1.01),i=u|0,j=v|0,a=u-i,b=v-j,g=(x,y)=>E.hgt[y*W+x]/100;return(g(i,j)*(1-a)+g(i+1,j)*a)*(1-b)+(g(i,j+1)*(1-a)+g(i+1,j+1)*a)*b};

// ---- the crowd: figures drawn as instances, walkers on closed loops, only those near the viewer
let hour=10;const share=h=>h<6?.12:h<9?.3:h<12?.6:h<17?.8:h<23?1:h<25?.4:.12, open_=h=>h>=12&&h<16||h>=18&&h<24;   // day and evening showing hours
const NEAR=12,NEARD=(touch?7:15)**2;
function makeCrowd({st,loops,tp},figs,root){
  const cap={},P=[];let rs=1;const rnd=()=>(rs=rs*16807%2147483647)/2147483647;
  for(const[t,x,y,z,h,k]of st)P.push({t,x,y:z,z:-y,h,sit:k,r:rnd()});
  for(const l of loops){const n=l.p.length,X=new Float32Array(n),Y=new Float32Array(n),Z=new Float32Array(n),c=new Float32Array(n+1);l.p.forEach((p,i)=>{X[i]=p[0];Y[i]=p[2];Z[i]=-p[1]});for(let i=0;i<n;i++){const j=(i+1)%n;c[i+1]=c[i]+Math.hypot(X[j]-X[i],Z[j]-Z[i])}
    const T=c[n];for(const[t,s,off=0]of l.w){let gap=T;for(const[,o]of l.w)if(o!=s)gap=Math.min(gap,((s-o)%T+T)%T);      // a pause never lets the next person catch up
      const r=l.pro?0:rnd(),q=l.pro?0:Math.min(3.5+rnd()*4.5,(gap-1)/l.v);P.push({t,s,off,l:{n,X,Y,Z,c,v:l.v},r,pro:l.pro,sit:0,q:q<2.4?0:q,T:26+rnd()*34})}}
  for(const p of P){const m=tp[p.t];p.k=m[0];p.sc=m[1];p.dz=m[2];p.dr=m[3];p.dl=m[4];p.fem=m[5];p.o=rnd();p.hachi=p.pro&&p.dz>.12;if(p.sit>1){p.up=p.sit==3;p.sit=0;p.see=1;p.r=0}p.st=p.pro?.55:p.fem?.84:1;p.bow=/^(m|w|keep|bench|benchw)$/.test(p.k)&&p.o<.55?1:0}
  for(const p of P)cap[p.t]=(cap[p.t]||0)+1;
  const I={},A={};for(const t in cap)for(const q of['h','p']){const N_=q=='h'?Math.min(cap[t],NEAR):cap[t],a=[4,4,4,4,16].map(k=>{const b=new THREE.InstancedBufferAttribute(new Float32Array(N_*k),k);b.setUsage(THREE.DynamicDrawUsage);return b});A[q+t]=a;
    I[q+t]=(figs[q+t]||[]).map(([k,g])=>{g=g.clone();['pA','pB','pC','pD'].forEach((n,i)=>g.setAttribute(n,a[i]));const m=new THREE.InstancedMesh(g,crowdMat(k),N_);m.instanceMatrix=a[4];m.frustumCulled=false;m.receiveShadow=true;m.count=0;root.add(m);return m})}
  const bg=new THREE.CircleGeometry(.46,16);bg.rotateX(-Math.PI/2);const bc=new Float32Array(bg.attributes.position.count*4);bc[3]=.5;bg.setAttribute('color',new THREE.BufferAttribute(bc,4));
  const bl=new THREE.InstancedMesh(bg,new THREE.MeshBasicMaterial({vertexColors:true,transparent:true,depthWrite:false,polygonOffset:true,polygonOffsetFactor:-2,polygonOffsetUnits:-2}),P.length);bl.frustumCulled=false;bl.count=0;root.add(bl);
  return{P,I,A,bl,shown:0}}
const ss=(a,b,x)=>{x=Math.min(1,Math.max(0,(x-a)/(b-a)));return x*x*(3-2*x)},iss=x=>x<=0?0:x>=1?x-.5:x*x*x-x*x*x*x/2,RP=.7;
// distance walked at time t and how much of full pace it is: everyone but the procession stops now and then, then makes up for it
function stride(p,t){const v=p.l.v;if(!p.q)return[p.s+v*t,1,-1];const u=t+p.o*p.T,n=Math.floor(u/p.T),x=u-n*p.T,M=x-RP*iss(x/RP)+RP*iss((x-p.q+RP)/RP);
  return[p.s+v*(p.T*n+p.T*M/(p.T-p.q+RP)-p.o*p.T),1-ss(0,RP,x)+ss(p.q-RP,p.q,x),x<p.q?x/p.q:-1]}
const foot=(u,a)=>{u-=Math.floor(u);if(u<.6)return[a*(1-2*u/.6),0];const t=(u-.6)/.4;return[a*(-1+2*t*t*(3-2*t)),.055*Math.sin(Math.PI*t)]};
const swing=u=>{u-=Math.floor(u);return u<.6?0:Math.sin(Math.PI*(u-.6)/.4)**2};     // soto-hachimonji: the free foot goes round the outside before it is set down in front
const PZ=new Float32Array(16);
function pose(p,d,m,g){const o=PZ,t=clock+p.o*90;o.fill(0);o[14]=p.sc;o[15]=p.dz;if(still)return o;
  if(p.l&&m>.001){const a=.3*p.st,ph=d/p.st+p.o,R_=foot(ph,a),L_=foot(ph+.5,a),k=p.fem?.22:.29,s=R_[0]/a;o[0]=R_[0]*m;o[1]=R_[1]*m;o[2]=L_[0]*m;o[3]=L_[1]*m;
    o[4]=-k*s*p.dr*m;o[5]=k*s*p.dl*m;o[6]=(.16+.14*Math.max(-s,0))*p.dr*m;o[7]=(.16+.14*Math.max(s,0))*p.dl*m;o[8]=.07*s*m;o[9]=.012*Math.sin(2*Math.PI*(ph-.05))*m;o[10]=(-.016+.016*Math.cos(4*Math.PI*(ph-.55)))*m;o[11]=-.05*s*m;
    if(p.hachi){const A_=swing(ph),B_=swing(ph+.5);o[4]=.185*A_*m;o[5]=-.185*B_*m;o[6]=(-.10-.42*A_)*m;o[7]=(.10+.42*B_)*m;o[1]*=.55;o[3]*=.55;o[8]=.045*s*m;o[9]=.030*Math.sin(2*Math.PI*(ph-.05))*m;o[11]=-.02*s*m}}
  if(m<1){const w=1-m;let yaw,bow=0;                             // standing: breathe, shift weight, look round, sometimes a small bow
    if(p.l){yaw=Math.sin(g*Math.PI*2)*.62*(p.o<.5?1:-1);if(p.bow){bow=ss(.30,.45,g)*(1-ss(.58,.75,g));yaw*=1-ss(.18,.30,g)*(1-ss(.75,.9,g))}}
    else{const T=15+p.o*11,x=(t%T)/T,c=Math.floor(t/T)%3;yaw=.5*(ss(.10,.17,x)-ss(.34,.41,x))-.42*(ss(.55,.62,x)-ss(.80,.87,x));if(p.o>.5)yaw=-yaw;if(p.bow&&c==0){bow=ss(.44,.48,x)*(1-ss(.51,.56,x))}}
    o[8]+=w*(.035*Math.sin(t*.43)+yaw*.18);o[9]+=w*(p.sit||p.dz<-.1?.003:.011)*Math.sin(t*.37);o[10]+=w*.0025*Math.sin(t*1.5);o[11]+=w*yaw;o[12]=w*(.03*Math.sin(t*.61)+bow*.20);o[13]=w*bow*.36;o[4]+=w*(.03*Math.sin(t*.5)+bow*.30)*p.dr;o[5]+=w*(-.03*Math.sin(t*.47)+bow*.30)*p.dl;o[6]+=w*.10*p.dr;o[7]+=w*.10*p.dl}
  return o}
const OI=new THREE.Vector3(1e6,0,0),dochu=h=>h>=16&&h<20;      // from the hour of the monkey (Yoshiwara junitoki) until about the fifth bell of the evening
const M4=new THREE.Matrix4();let clock=0;
function whereNow(){const p=E.crowd.P.find(p=>p.hachi),l=p.l,T=l.c[l.n],s=((stride(p,clock)[0]%T)+T)%T;let i=0;while(l.c[i+1]<=s)i++;const j=(i+1)%l.n,f=(s-l.c[i])/(l.c[i+1]-l.c[i]),a=(i+l.n-3)%l.n,b=(i+4)%l.n;OI.set(l.X[i]+(l.X[j]-l.X[i])*f,l.Y[i]+(l.Y[j]-l.Y[i])*f,l.Z[i]+(l.Z[j]-l.Z[i])*f);return Math.atan2(l.X[a]-l.X[b],l.Z[a]-l.Z[b])}
function people(dt){const C_=E.crowd;if(!C_)return;if(!still)clock+=dt;const c=walk?cam.position:ctl.target,far_=walk?(touch?60:125):(touch?110:230),F2=far_*far_,sh_=share(hour),op=open_(hour);
  if(!walk&&cam.position.distanceTo(ctl.target)>620){for(const t in C_.I)for(const m of C_.I[t])m.count=0;C_.bl.count=C_.shown=0;return}
  const N={};let nb=0,tot=0;for(const p of C_.P){if(p.sit?!op:p.r>sh_)continue;if((p.pro||p.see)&&!dochu(hour))continue;let x=p.x,y=p.y,z=p.z,h=p.h,d=0,mv=0,gs=-1;
    if(p.l){const l=p.l,T=l.c[l.n],D_=stride(p,clock),s=((D_[0]%T)+T)%T;d=D_[0];mv=D_[1];gs=D_[2];let i=Math.min(l.n-1,Math.floor(s/T*l.n));while(l.c[i]>s)i--;while(l.c[i+1]<=s)i++;const j=(i+1)%l.n,f=(s-l.c[i])/(l.c[i+1]-l.c[i]);x=l.X[i]+(l.X[j]-l.X[i])*f;z=l.Z[i]+(l.Z[j]-l.Z[i])*f;if((x-c.x)**2+(z-c.z)**2>F2&&!p.hachi)continue;y=l.Y[i]+(l.Y[j]-l.Y[i])*f;
      const i0=(i+l.n-1)%l.n,k0=(i+2)%l.n,k1=(i+3)%l.n,dx=(l.X[k0]+(l.X[k1]-l.X[k0])*f)-(l.X[i0]+(l.X[i]-l.X[i0])*f),dz=(l.Z[k0]+(l.Z[k1]-l.Z[k0])*f)-(l.Z[i0]+(l.Z[i]-l.Z[i0])*f);h=Math.atan2(-dx,-dz);if(p.off){x+=Math.cos(h)*p.off;z-=Math.sin(h)*p.off}if(p.hachi){OI.set(x,y,z);OI.h=h}}
    else if((x-c.x)**2+(z-c.z)**2>F2)continue;
    if(p.see){const ox=OI.x-x,oz=OI.z-z,w=1-ss(9,17,Math.hypot(ox,oz)),a=Math.atan2(-ox,-oz)-h;h+=w*Math.atan2(Math.sin(a),Math.cos(a))}      // onlookers turn to the procession as it passes
    if(p.hachi&&(x-c.x)**2+(z-c.z)**2>F2)continue;
    if(walk&&(x-c.x)**2+(z-c.z)**2<(p.pro?1:2.2))continue;                 // never fills the whole view
    const e2=(x-cam.position.x)**2+(z-cam.position.z)**2+(y-cam.position.y)**2,id=(e2<NEARD&&(N['h'+p.t]||0)<NEAR?'h':'p')+p.t,n=N[id]??=0;M4.makeRotationY(h);M4.setPosition(x,y,z);const A=C_.A[id],o=pose(p,d,mv,gs);if(!p.pro&&!p.sit&&p.dz>-.1&&dochu(hour)&&!still){const ox=OI.x-x,oz=OI.z-z,w=1-ss(5,11,Math.hypot(ox,oz)),a=Math.atan2(-ox,-oz)-h;o[11]+=w*THREE.MathUtils.clamp(Math.atan2(Math.sin(a),Math.cos(a)),-1,1);if(p.up)o[12]+=.30*w}      // heads turn after her, as in Eisen's print
    M4.toArray(A[4].array,n*16);for(let i=0;i<4;i++)for(let j=0;j<4;j++)A[i].array[n*4+j]=o[i*4+j];N[id]++;tot++;
    if(p.l){M4.makeTranslation(x,y+.03,z);C_.bl.setMatrixAt(nb++,M4)}}
  for(const t in C_.I){const n=N[t]||0;for(const m of C_.I[t])m.count=n;if(n)for(const a of C_.A[t]){a.clearUpdateRanges();a.addUpdateRange(0,n*a.itemSize);a.needsUpdate=true}}
  C_.bl.count=nb;C_.bl.instanceMatrix.needsUpdate=true;C_.shown=tot}

// ---- warm light from the nearest frontages
const LN=touch?4:8,lights=[...Array(LN)].map(()=>{const l=new THREE.PointLight(0xffa85c,0,12,1.6);scene.add(l);return l});
const NOWC=new THREE.Color(0xffd2a0),EDOC=new THREE.Color(0xffa04e);
function lamps(){const n=night.value*(1-.25*late.value);if(!n){lights.forEach(l=>l.intensity=0);return}const c=walk?cam.position:ctl.target,LF=E.LF,near=LF.map(f=>[(f[0]-c.x)**2+(-f[1]-c.z)**2,f]).sort((a,b)=>a[0]-b[0]).slice(0,LN+1),edge=Math.sqrt(near[LN][0]);
  lights.forEach((l,i)=>{const[d,f]=near[i],hi=era=='now'?5.1:f[5]?1.75:1.75;l.color.copy(era=='now'?NOWC:EDOC);l.distance=era=='now'?20:12;l.position.set(f[0]+(f[5]?-f[3]*2.7:.45),f[2]+hi,-(f[1]+(f[5]?-f[4]*2.7:.45)));l.intensity=n*(era=='now'?f[5]?9:30:f[5]?8:4.5)*THREE.MathUtils.clamp((edge-Math.sqrt(d))/3,0,1)})}

// ---- views, in plan coordinates (a: from the great gate along Nakanocho, b: to the right on entering)
const w=(x,y,z)=>new V3(x,z,-y);
const ej=await get('edo.json','json'),fr=ej.frame,PO=fr.O,PU=fr.U,PV=fr.V;
const at=(a,b,z)=>w(PO[0]+PU[0]*a+PV[0]*b,PO[1]+PU[1]*a+PV[1]*b,z);
const VIEWS={'全景':[at(-255,-215,190),at(75,8,0)],'区画':[at(-60,60,120),at(85,-8,0)],'見返り柳':[at(-158,-60,0),at(-138,-36,5.6),1],'大門':[at(-62,-9.5,0),at(-43,.8,4.9),1],'仲之町':[at(-34,-3.6,0),at(10,-2.2,5.0),1],'江戸町一丁目':[at(1.2,24,0),at(-3.4,38,4.35),1],'張見世':[w(...ej.hari[0].slice(0,3)),w(...ej.hari[0].slice(3)),1],'水道尻':[at(203,-3.6,0),at(160,-1.6,5.2),1]};
const ONLY={'吉原神社':'now','吉原弁財天':'now','張見世':'edo','水道尻':'edo'};          // some views make sense in one period only
{const j=await get('now.json','json'),v=j.views;VIEWS['吉原神社']=[w(...v.shrine[0],0),w(...v.shrine[1]),1];VIEWS['吉原弁財天']=[w(...v.benten[0],0),w(...v.benten[1]),1]}
const DO='花魁道中',DOTXT='花魁道中：夕七つ（16時ごろ）から五つ（20時ごろ）。時刻・並び・下駄・髪飾り・帯は江戸後期の記録と錦絵の解説に合わせました。歩く速さ、着物の色、紋、見物の人数は推定・創作です。子どもの禿（かむろ）も付きましたが、ここでは表していません。';
let walk=false,fly=null,view='全景';const keys={},look={y:0,p:0};
let drop=null;
function go(n,now){if(n==DO){if(era!='edo'){setEra('edo').then(()=>era=='edo'&&go(n,now));return}if(!dochu(hour)){$('#time').value=18;setTime(18)}const h=whereNow(),f=[-Math.sin(h),-Math.cos(h)],s=[Math.cos(h),-Math.sin(h)];VIEWS[n]=[new V3(OI.x+f[0]*6.6+s[0]*2.15,OI.y,OI.z+f[1]*6.6+s[1]*2.15),new V3(OI.x,OI.y+1.7,OI.z),1]}
  $('#src').textContent=n==DO?DOTXT:TXT[era][2];const[p,t,wk]=VIEWS[n];drop=null;walk=!!wk;ctl.enabled=!walk;cam.near=walk?.15:1.5;cam.fov=walk?62:46;cam.updateProjectionMatrix();
  if(walk||now||still){cam.position.copy(p);if(walk)free();ctl.target.copy(t);cam.lookAt(t);fly=null;const e_=cam.position.clone();if(walk)e_.y=heightAt(e_.x,e_.z)+1.65;const d=t.clone().sub(e_).normalize();look.y=Math.atan2(-d.x,-d.z);look.p=Math.asin(d.y)}else fly={a:cam.position.clone(),b:p,c:ctl.target.clone(),d:t,k:0};
  view=n;document.querySelectorAll('#views button').forEach(b=>{b.setAttribute('aria-pressed',b.textContent==n);if(b.textContent==n)b.parentNode.scrollLeft=b.offsetLeft-b.parentNode.offsetLeft-(b.parentNode.clientWidth-b.offsetWidth)/2});shadowDirty=true;
  $('#hint').textContent=walk?'W A S D / 矢印キーで移動　ドラッグで見回す　Shiftで速く':'地名を押すとそこに降ります　ドラッグで回転　右ドラッグで移動　ホイールで拡大'}
for(const n of[...Object.keys(VIEWS).slice(0,5),DO,...Object.keys(VIEWS).slice(5)]){const b=document.createElement('button');b.type='button';b.textContent=n;if(ONLY[n])b.dataset.only=ONLY[n];b.onclick=()=>{go(n);b.blur()};$('#views').append(b)}
addEventListener('keydown',e=>{if(walk&&e.target.tagName!='INPUT'&&/^(Arrow|Key[WASD])/.test(e.code))e.preventDefault();keys[e.code]=e.target.tagName!='INPUT'});addEventListener('keyup',e=>keys[e.code]=false);addEventListener('blur',()=>{for(const k in keys)keys[k]=false});
let drag=null;const el=R.domElement;el.addEventListener('pointerdown',e=>{fly=null;if(walk){drag=[e.clientX,e.clientY,performance.now(),0];el.setPointerCapture(e.pointerId)}});
el.addEventListener('pointermove',e=>{if(!walk||!drag)return;const dx=e.clientX-drag[0],dy=e.clientY-drag[1];look.y+=dx*.0035;look.p=THREE.MathUtils.clamp(look.p+dy*.003,-1.2,1.2);drag[0]=e.clientX;drag[1]=e.clientY;drag[3]+=Math.abs(dx)+Math.abs(dy)});
let glide=0;el.addEventListener('pointerup',()=>{if(walk&&drag&&drag[3]<6)glide=2.2;drag=null});el.addEventListener('pointercancel',()=>drag=null);
// walls: a map of footprints keeps the walker outside
const blocked=(x,z)=>{const s=E.solid;for(const[a,b]of[[0,0],[.4,0],[-.4,0],[0,.4],[0,-.4]]){const[p,q]=uvOf(x+a,z+b),u=Math.floor(p*s.w),v=Math.floor(q*s.h);if(u<0||v<0||u>=s.w||v>=s.h||s.d[v*s.w+u]>127)return true}return false};
function free(){const c=cam.position,x=c.x,z=c.z;for(let r=0;r<40;r+=.5)for(let i=0;i<24;i++){const a=i/24*6.2832,u=x+Math.cos(a)*r,v=z+Math.sin(a)*r;if(!blocked(u,v)){c.x=u;c.z=v;return}}}
function step(dt){const f=(keys.KeyW||keys.ArrowUp?1:0)-(keys.KeyS||keys.ArrowDown?1:0)+(glide>0?1:0),s=(keys.KeyD||keys.ArrowRight?1:0)-(keys.KeyA||keys.ArrowLeft?1:0);glide-=dt;
  if(f||s){const v=(keys.ShiftLeft||keys.ShiftRight?7:2.6)*dt,d=new V3(-Math.sin(look.y)*f+Math.cos(look.y)*s,0,-Math.cos(look.y)*f-Math.sin(look.y)*s).normalize();const c=cam.position,n=Math.ceil(v/.25);for(let i=0;i<n;i++){const x=c.x+d.x*v/n,z=c.z+d.z*v/n;if(!blocked(x,c.z))c.x=x;if(!blocked(c.x,z))c.z=z}}
  cam.position.y=heightAt(cam.position.x,cam.position.z)+1.65;cam.rotation.set(look.p,look.y,0,'YXZ')}

// ---- loop
const lastS=new V3(1e9,0,0);let lastR=0;
function shadows(){const c=walk?cam.position:ctl.target,r=walk?95:THREE.MathUtils.clamp(cam.position.distanceTo(ctl.target)*1.05,120,800);
  if(!shadowDirty&&c.distanceTo(lastS)<r*.12&&Math.abs(r-lastR)<r*.12)return;lastS.copy(c);lastR=r;shadowDirty=false;
  sun.target.position.copy(c);sun.position.copy(c).addScaledVector(dir,1500);const s=sun.shadow.camera;s.left=s.bottom=-r;s.right=s.top=r;s.near=100;s.far=2600;s.updateProjectionMatrix();sun.shadow.normalBias=r/900;R.shadowMap.needsUpdate=true}
$('#time').oninput=e=>setTime(+e.target.value);
// ---- place names, drawn as page text over the picture
const box=$('#labels'),NOWL=[[...PT(-44,0),11,'大門跡'],[...PT(87,0),20,'仲之町通り'],[...PT(-155,60),13,'土手通り（日本堤跡）'],[...PT(0,80),20,'江戸町通り'],[...PT(87,80),20,'揚屋通り'],[...PT(87,-80),20,'角町通り'],[...PT(-52,120),22,'旧吉原の範囲'],[...PT(174,80),20,'京町通り'],
  [35,-29,34,'千束四丁目'],[-243,-258,34,'千束三丁目'],[-218,188,34,'竜泉三丁目'],[259,223,34,'日本堤一丁目'],[117,401,34,'日本堤二丁目'],[167,-385,34,'浅草五丁目'],[-88,-525,34,'浅草四丁目'],[-474,-380,34,'千束二丁目'],[-494,195,34,'竜泉二丁目'],[405,8,34,'東浅草二丁目'],[456,-238,34,'東浅草一丁目']];   // chome: scripts/chome.py
function PT(a,b){return[PO[0]+PU[0]*a+PV[0]*b,PO[1]+PU[1]*a+PV[1]*b]}
// at street level: the name of each side street at its corner, and the main street in between
const KN=1.937,CORNER=[['江戸町一丁目','江戸町二丁目'],['揚屋町','角町'],['京町一丁目','京町二丁目']].flatMap(([a,b],i)=>[[...PT(i*45*KN,3*KN+3),6.6,a,1],[...PT(i*45*KN,-3*KN-3),6.6,b,1]]).concat([-12,22,67,105].map(a=>[...PT(a*KN,0),7.4,'仲之町',1]));
let tags=[];function setLabels(){box.replaceChildren();const L=era=='now'?NOWL.concat([[...E.data.shrine,'吉原神社'],[...E.data.benten,'吉原弁財天'],[...E.data.willow,11,'見返り柳']]):E.data.labels.concat(CORNER);tags=L.map(l=>{const go_=l[3]!='旧吉原の範囲',e=document.createElement(go_?'button':'span');e.textContent=l[3];if(go_){e.type='button';e.setAttribute('aria-label',l[3]+'に降りる')}box.append(e);const t={e,n:l[3],st:l[4],x:l[0],y:l[1],p:w(l[0],l[1],l[2])};if(go_)e.onclick=()=>{land(t);e.blur()};return t});
  if(era=='edo'){const e=document.createElement('button');e.type='button';e.textContent=DO;e.setAttribute('aria-label',DO+'を見に行く');e.onclick=()=>{go(DO);e.blur()};box.append(e);tags.unshift({e,n:DO,pro:1,p:new V3(),far:140})}}
box.addEventListener('wheel',e=>{e.preventDefault();el.dispatchEvent(new WheelEvent('wheel',e))},{passive:false});
// ---- coming down at a place name: where to stand and what to look at, in plan coordinates [a,b, a,b,height of the thing looked at above the ground]
const GK=KN,KB={p:85.1*KN,m:-74.1*KN},SIDE={'江戸町一丁目':[0,1],'揚屋町':[1,1],'京町一丁目':[2,1],'江戸町二丁目':[0,-1],'角町':[1,-1],'京町二丁目':[2,-1]},
  inari=(a,g)=>{const b=(g>0?87.5:77.5)*GK;return[a*GK-g*1.2,g*(b-3.2),a*GK,g*(b+6.5),1.5]},
  SPOT={'仲之町':t=>[t.a,-3.6,t.a+40,-2.4,2.2],'伏見町':[-17*GK,-22*GK,-17*GK,-60*GK,1.8],'浄念河岸（西河岸）':[45*GK,KB.p,100*GK,KB.p,1.6],'羅生門河岸':[45*GK,KB.m,100*GK,KB.m,1.6],
    '明石稲荷':inari(-19.5,-1),'榎本稲荷':inari(-19.5,1),'九郎助稲荷':inari(111,-1),'開運稲荷':inari(111,1),'大門':[-62,-9.5,-43,.8,2.4],'待合の辻':[-39,1.2,10,-1.5,2.4],'四郎兵衛会所':t=>[t.a+6,t.b*.12,t.a,t.b,1.8],'面番所':t=>[t.a+6,t.b*.12,t.a,t.b,1.8],
    'お歯黒どぶ':[62*GK,98.4*GK,50*GK,96*GK,-1.2],'水道尻':[107*GK,-3.6,113.4*GK,0,2.4],'五十間道':[-126,-39.5,-100,-36.5,2],'見返り柳':[-158,-60,-138,-36,2.6],'高札場':[-157.5,-28,-150.5,-25.5,1.8],'吉徳稲荷':[-142.5,-37,-140.5,-28,1.6],'衣紋坂':[-153,-37.5,-125,-39.5,.6],'日本堤':[-158,60,-158,-20,1.6],'山谷堀':[-169,-70,-180,-20,0],'浅草田圃':[200,250,40,70,3]},
  ab=(x,y)=>{const u=x-PO[0],v=y-PO[1],d=PU[0]*PV[1]-PU[1]*PV[0];return[(u*PV[1]-v*PV[0])/d,(PU[0]*v-PU[1]*u)/d]};
// no spot of its own: the open place nearby with the longest view down a street, or one that faces the thing
function opening(x,z,R,face){let best=null;const clear=(u,v,dx,dz,n)=>{let k=0;while(k<n&&!blocked(u+dx*(k+1),v+dz*(k+1)))k++;return k};
  for(let r=face?5:0;r<=R;r+=2.5)for(let i=0,n=Math.max(1,Math.round(r*1.6));i<n;i++){const a=i/n*6.2832,u=x+Math.cos(a)*r,v=z+Math.sin(a)*r;if(blocked(u,v))continue;
    if(face){const c=clear(u,v,-Math.cos(a),-Math.sin(a),Math.ceil(r))/r,q=c*20-Math.abs(r-9);if(!best||q>best.q)best={q,u,v,tx:x,tz:z};continue}
    for(let j=0;j<16;j++){const h=j*Math.PI/8,dx=Math.cos(h),dz=Math.sin(h),q=clear(u,v,dx,dz,60)+.35*clear(u,v,-dx,-dz,15)-r*.45;if(!best||q>best.q)best={q,u,v,tx:u+dx*30,tz:v+dz*30}}}
  return best||{u:x,v:z,tx:x+10,tz:z}}
function spot(t){[t.a,t.b]=ab(t.x,t.y);let s=null,p;
  if(era=='edo'){const d=SIDE[t.n];if(d){const c=d[0]*45*GK+1.3,g=d[1],L=(g>0?80:69)*GK,n=3*GK;s=t.st?[c,g*(n+1.5),c-1.3,g*(n+L*.6),1.8]:[c,g*(n+L*.32),c-1.3,g*(n+L*.95),1.8]}else s=SPOT[t.n];if(typeof s=='function')s=s(t)}
  else if(t.n=='仲之町通り')s=[t.a-60,0,t.a+40,0,3];
  else if(ONLY[t.n]=='now'){const V=VIEWS[t.n];p=V[0].clone();p.y=heightAt(p.x,p.z)+1.65;return[p,V[1].clone()]}
  let q,h;if(s){p=at(s[0],s[1],0);q=at(s[2],s[3],0);h=s[4]}else{const o=opening(t.p.x,t.p.z,/丁目/.test(t.n)?45:14,/神社|柳/.test(t.n));p=new V3(o.u,0,o.v);q=new V3(o.tx,0,o.tz);h=/神社|柳/.test(t.n)?2.6:2.4}
  for(let r=0;r<40&&blocked(p.x,p.z);r+=.5)for(let i=0;i<24;i++){const a=i/24*6.2832,u=p.x+Math.cos(a)*r,v=p.z+Math.sin(a)*r;if(!blocked(u,v)){p.x=u;p.z=v;r=99;break}}
  p.y=heightAt(p.x,p.z)+1.65;q.y=heightAt(q.x,q.z)+h;return[p,q]}
function afoot(p,y,pi){$('#src').textContent=TXT[era][2];drop=null;fly=null;walk=true;ctl.enabled=false;cam.near=.15;cam.fov=62;cam.updateProjectionMatrix();cam.position.copy(p);if(blocked(p.x,p.z))free();look.y=y;look.p=pi;shadowDirty=true;$('#hint').textContent='W A S D / 矢印キーで移動　ドラッグで見回す　Shiftで速く　上空へは「全景」'}
async function land(t){if(busy||drop)return;const[p,q]=spot(t),d=q.clone().sub(p).normalize(),y=Math.atan2(-d.x,-d.z),pi=THREE.MathUtils.clamp(Math.asin(d.y),-.5,.5);view=t.n;document.querySelectorAll('#views button').forEach(b=>b.setAttribute('aria-pressed','false'));
  if(still)return afoot(p,y,pi);
  if(walk){drop={wait:1};$('#fade').classList.add('on');await new Promise(r=>setTimeout(r,230));if(drop?.wait)afoot(p,y,pi);$('#fade').classList.remove('on');return}
  fly=null;ctl.enabled=false;drop={see:p.clone().add(new V3(-Math.sin(y)*30,0,-Math.cos(y)*30)),a:cam.position.clone(),b:p,qa:cam.quaternion.clone(),qb:new THREE.Quaternion().setFromEuler(new THREE.Euler(pi,y,0,'YXZ')),y,pi,k:0,T:THREE.MathUtils.clamp(1.6+cam.position.distanceTo(p)/260,1.8,3.2)}}

// today's view keeps the outline of the old moat as a faint curtain
const old=(()=>{const k=fr.ken,a0=-25.8*k,a1=119*k,b0=-86.5*k,b1=97.5*k,q=[[a0,b0],[a1,b0],[a1,b1],[a0,b1],[a0,b0]],p=[],c=[];for(let i=0;i<4;i++){const A=PT(...q[i]),B=PT(...q[i+1]);for(const[P,h]of[[A,0],[B,0],[B,1],[A,0],[B,1],[A,1]]){p.push(P[0],2+h*16,-P[1]);c.push(1,.50,.14,h?.04:.62)}}const g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.Float32BufferAttribute(p,3));g.setAttribute('color',new THREE.Float32BufferAttribute(c,4));const m=new THREE.Mesh(g,new THREE.MeshBasicMaterial({vertexColors:true,transparent:true,side:THREE.DoubleSide,depthWrite:false,depthTest:false,fog:false}));m.renderOrder=5;scene.add(m);return m})();
const v_=new V3();function drawLabels(){old.visible=era=='now'&&!walk&&$('#names').checked;const on=$('#names').checked&&!(drop&&!drop.wait);box.hidden=!on;if(!on)return;const R_=[],seen={};const L_=walk?[...tags].sort((a,b)=>a.p.distanceToSquared(cam.position)-b.p.distanceToSquared(cam.position)):tags;if(tags[0]?.pro&&dochu(hour)){if(!walk&&cam.position.distanceTo(ctl.target)>620)whereNow();tags[0].p.set(OI.x,OI.y+3.5,OI.z)}
  for(const t of L_){if(walk&&ONLY[t.n]=='now'&&Math.hypot(t.p.x-cam.position.x,t.p.z-cam.position.z)<24||t.pro&&(!dochu(hour)||walk&&t.p.distanceTo(cam.position)<14)){t.e.style.visibility='hidden';continue}v_.copy(t.p);if(walk)v_.y=Math.min(v_.y,cam.position.y+3.4);const near=!walk||Math.hypot(t.p.x-cam.position.x,t.p.z-cam.position.z)<(t.far||95);v_.project(cam);const x=(v_.x+1)/2*innerWidth,y=(1-v_.y)/2*innerHeight,hw=t.e.offsetWidth/2+4;let ok=near&&(walk?!seen[t.n]:!t.st)&&v_.z<1&&x>hw&&x<innerWidth-hw&&y>(Math.abs(x-innerWidth/2)<hw+145?188:90)&&y<innerHeight-120;if(ok)for(const r of R_)if(Math.abs(r[0]-x)<r[2]+hw&&Math.abs(r[1]-y)<26){ok=false;break}t.e.style.visibility=ok?'visible':'hidden';if(ok){seen[t.n]=1;R_.push([x,y,hw]);t.e.style.transform=`translate(${x}px,${y}px) translate(-50%,-100%)`}}}
// ---- the switch: same place, same camera, other century
const TXT={now:['現在の吉原','東京都台東区千束四丁目 周辺','出典：国土交通省 Project PLATEAU（台東区 2025年度）、国土地理院 空中写真・標高タイルを加工して作成。歩道と車道の形は実データ、吉原神社と吉原弁財天は写真を参考に簡略化し、大きさと配置の一部は推定です。外壁・看板・樹木は推定、人物は創作です。'],edo:['江戸後期の新吉原','同じ場所の復元（春、桜の植えられた頃）','街区の寸法は「新吉原之図」（国立国会図書館蔵）を読み取り、今の道路に合わせました。建物の並び・間取り・色、堀の外側、田畑は推定です。遊女の多くは借金に縛られ、堀と大門で自由な外出を禁じられていました。人物と店は創作です。']};
let busy=false,frames=0;
async function setEra(n,first){if(busy||n==era)return;busy=true;document.querySelectorAll('#era button').forEach(b=>{b.setAttribute('aria-pressed',b.dataset.era==n);b.disabled=true});if(!first&&!ERA[n])$('#wait').hidden=false;
  try{const X=await load(n);if(!first&&!still){$('#fade').classList.add('on');await new Promise(r=>setTimeout(r,230))}if(E)E.root.visible=false;E=X;era=n;E.root.visible=true;document.body.dataset.era=n;if(n=='now')OI.set(1e6,0,0);document.querySelectorAll('#views [data-only]').forEach(b=>b.hidden=b.dataset.only!=n);$('#t').textContent=TXT[n][0];$('#s').textContent=TXT[n][1];$('#src').textContent=TXT[n][2];setLabels();setTime(+$('#time').value);for(const m of Object.values(mats))if(m.userData.e)m.emissiveIntensity=m.userData.e*night.value+(m.userData.d||0)*sunUp;if(walk&&blocked(cam.position.x,cam.position.z))free();shadowDirty=true;far.material.color.set(n=='edo'?0x4d5636:0x6f7072);await R.compileAsync(scene,cam)}
  catch(e){document.querySelectorAll('#era button').forEach(b=>b.setAttribute('aria-pressed',b.dataset.era==era));(first?$('#load'):$('#wait')).textContent='読み込みに失敗しました。もう一度お試しください。';if(first)throw e;setTimeout(()=>{$('#wait').hidden=true;$('#wait').textContent='読み込んでいます…'},3000);busy=false;document.querySelectorAll('#era button').forEach(b=>b.disabled=false);return}
  $('#wait').hidden=true;requestAnimationFrame(()=>$('#fade').classList.remove('on'));busy=false;document.querySelectorAll('#era button').forEach(b=>b.disabled=false)}
document.querySelectorAll('#era button').forEach(b=>b.onclick=()=>{setEra(b.dataset.era);b.blur()});
addEventListener('keydown',e=>{if(e.code=='KeyE'&&!e.repeat&&!e.metaKey&&!e.ctrlKey)setEra(era=='edo'?'now':'edo')});
const hq=new URLSearchParams(location.search);const h0=+hq.get('t')||10;$('#time').value=h0;await setEra(hq.get('e')=='now'?'now':'edo',true);setTime(h0);go(Object.keys(VIEWS)[+hq.get('v')||0],true);
let last=performance.now(),acc=0,cnt=0;
const tick=now=>{const raw=Math.max(0,now-last)/1000,dt=Math.min(raw,.1);last=now;
  if(fly){fly.k=Math.min(1,fly.k+dt/1.8);const e=fly.k*fly.k*(3-2*fly.k);cam.position.lerpVectors(fly.a,fly.b,e);ctl.target.lerpVectors(fly.c,fly.d,e);if(fly.k==1)fly=null}
  if(drop&&!drop.wait){const o=drop;o.k=Math.min(1,o.k+dt/o.T);const k=o.k,e=1-(1-k)**3,f=k*k*(3-2*k);cam.position.set(o.a.x+(o.b.x-o.a.x)*e,o.a.y+(o.b.y-o.a.y)*f*f,o.a.z+(o.b.z-o.a.z)*e);cam.lookAt(o.see);const q_=cam.quaternion.clone(),S=(a,b)=>THREE.MathUtils.smoothstep(k,a,b);cam.quaternion.slerpQuaternions(o.qa,q_,S(0,.35)).slerp(o.qb,S(.6,1));cam.fov=46+16*f;cam.updateProjectionMatrix();ctl.target.copy(o.b);if(k==1)afoot(o.b,o.y,o.pi)}   // straight down into the street at the end
  else if(walk)step(dt);else{ctl.update();const m=heightAt(cam.position.x,cam.position.z)+1.5;if(cam.position.y<m)cam.position.y=m}
  people(dt);lamps();shadows();drawLabels();comp.render(dt);if(frames>12&&raw<.2&&!document.hidden){acc+=raw;if(++cnt>=45||acc>1.5){const a=acc/cnt;acc=cnt=0;const p=R.getPixelRatio();if(a>.021&&p>.8){R.setPixelRatio(Math.max(.8,p*.88));size();comp.render(0)}}}if(++frames==2)$('#load').classList.add('done')};R.setAnimationLoop(tick);
window.__dbg={tick,land,spot,get tags(){return tags},get walk(){return walk},get drop(){return drop},stride,pose,foot,THREE,get clock(){return clock},set clock(v){clock=v},blocked,lights,comp,R,cam,ctl,go,setTime,setEra,scene,VIEWS,look,at,get E(){return E},get era(){return era}};
