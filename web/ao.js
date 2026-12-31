// Depth-only ambient occlusion: half-resolution spiral sampling, then a depth-aware 4x4 blur on composite.
import * as THREE from 'three';
import {Pass,FullScreenQuad} from 'three/addons/postprocessing/Pass.js';
const vs='varying vec2 vUv;void main(){vUv=uv;gl_Position=vec4(position.xy,1.,1.);}';
const common=`varying vec2 vUv;uniform sampler2D tD;uniform mat4 iP,P;uniform vec2 px;
vec3 pos(vec2 u){u=(floor(u/px+.25)+.5)*px;float d=texture2D(tD,u).r;vec4 p=iP*vec4(vec3(u,d)*2.-1.,1.);return p.xyz/p.w;}`;
export class DepthAOPass extends Pass{
  constructor(cam,radius=2.4,strength=1.25){super();this.cam=cam;const U=()=>({tD:{value:null},iP:{value:cam.projectionMatrixInverse},P:{value:cam.projectionMatrix},px:{value:new THREE.Vector2()}});
    this.rt=new THREE.WebGLRenderTarget(4,4);
    this.a=new FullScreenQuad(new THREE.ShaderMaterial({uniforms:{...U(),R:{value:radius},S:{value:strength}},vertexShader:vs,depthTest:false,depthWrite:false,fragmentShader:common+`uniform float R,S;
      void main(){float d=texture2D(tD,vUv).r;if(d>=1.){gl_FragColor=vec4(1.);return;}
        vec3 p=pos(vUv),x1=pos(vUv+vec2(px.x,0.))-p,x0=p-pos(vUv-vec2(px.x,0.)),y1=pos(vUv+vec2(0.,px.y))-p,y0=p-pos(vUv-vec2(0.,px.y));
        vec3 n=normalize(cross(abs(x1.z)<abs(x0.z)?x1:x0,abs(y1.z)<abs(y0.z)?y1:y0));
        float pr=clamp(R*P[1][1]*.5/-p.z,px.y*2.,.12),an=fract(52.9829189*fract(dot(floor(gl_FragCoord.xy),vec2(.06711056,.00583715))))*6.2832,o=0.;
        for(int i=0;i<14;i++){float r=(float(i)+.5)/14.,t=an+float(i)*2.39996;vec3 v=pos(vUv+vec2(cos(t)*px.x/px.y,sin(t))*pr*r)-p;float l=length(v);o+=max(0.,dot(v,n)/(l+.001)-.08-.0004*-p.z)*smoothstep(1.,0.,l/(R*2.));}
        gl_FragColor=vec4(vec3(clamp(1.-o/14.*S*2.4,.18,1.)),1.);}`}));
    this.b=new FullScreenQuad(new THREE.ShaderMaterial({uniforms:{...U(),tC:{value:null},tA:{value:this.rt.texture},night:{value:0}},vertexShader:vs,depthTest:false,depthWrite:false,fragmentShader:common+`uniform sampler2D tC,tA;
      void main(){vec4 c=texture2D(tC,vUv);float z=pos(vUv).z,s=0.,w=0.;for(int i=-2;i<2;i++)for(int j=-2;j<2;j++){vec2 u=vUv+(vec2(i,j)+.5)*px*2.;float k=exp(-abs(pos(u).z-z)/(.25+.01*abs(z)));s+=texture2D(tA,u).r*k;w+=k;}
        float a=w>.001?s/w:1.;float l=dot(c.rgb,vec3(.3,.6,.1));gl_FragColor=vec4(c.rgb*mix(a,1.,smoothstep(.8,2.,l)),c.a);}`}));}
  setSize(w,h){this.rt.setSize(Math.ceil(w/2),Math.ceil(h/2));for(const q of[this.a,this.b])q.material.uniforms.px.value.set(1/w,1/h)}
  render(r,write,read){for(const q of[this.a,this.b])q.material.uniforms.px.value.set(1/read.width,1/read.height);for(const q of[this.a,this.b])q.material.uniforms.tD.value=read.depthTexture;this.b.material.uniforms.tC.value=read.texture;
    r.setRenderTarget(this.rt);this.a.render(r);r.setRenderTarget(this.renderToScreen?null:write);this.b.render(r)}
  dispose(){this.rt.dispose();this.a.dispose();this.b.dispose()}
}
