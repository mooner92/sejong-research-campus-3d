/* 워프: 정지 그림 두 장을 잇는 화면 전환 (WebGL2, 라이브러리 없음)
   window.warp(fromImg, toImg, {ms=1900, look='day', dir=1, mid}) → Promise<boolean>

   생각: 그림은 화면에 붙은 얇은 막이다. 출발하면 막 한가운데가 멀리 빨려 들어가 깔때기가 되고,
   막의 둘레는 터널 벽으로 길게 늘어난다. 그래서 터널은 따로 그린 무늬가 아니라 두 그림의 색이다.
   도착 그림은 같은 막이 멀리서 되돌아와 평평해지는 과정이라, 마지막 프레임이 원래 그림과 정확히 겹친다.

   - 캔버스는 #stage 바로 뒤에 놓여 글자와 단추를 가리지 않고, 매 프레임 #stage 의 실제 위치를 따라간다.
   - mid: 화면이 완전히 덮였고 도착 그림은 아직 보이지 않을 때 한 번 부른다. 여기서 밑의 그림을 바꾸면 된다.
     Promise 를 돌려주면 끝날 때까지(최대 1.5초) 도착 화면을 붙들고 기다린다.
   - Promise 는 도착 그림이 제자리에 멈춘 순간 풀린다. 캔버스는 그 뒤 HOLD 만큼 남았다가 투명해지며 사라진다.
     true = 끝까지 감, false = 뒤따른 호출이 이어받음.
   - 시험용: clock(진행률 0~1 을 돌려주는 함수), force(소프트웨어 렌더링에서도 WebGL 사용), fade(0 이면 처음부터 불투명) */
(()=>{'use strict';
const HOLD=140,OUT=180,CAP=2,DOTS=3.2e6; // 도착 뒤 머무는 시간, 사라지는 시간, 화소 밀도 상한, 터널 구간의 화소 수 상한
const HOT={dawn:'#ffc2a1',day:'#ffffff',dusk:'#ffb36b',night:'#ffd88a'},SHADE={dawn:[30,34,58],day:[12,38,62],dusk:[48,20,18],night:[4,8,20]};
const root=document.documentElement,stage=()=>document.getElementById('stage')||document.querySelector('[data-stage]');
const clamp=(x,a=0,b=1)=>Math.min(b,Math.max(a,x)),ss=(a,b,x)=>{x=clamp((x-a)/(b-a));return x*x*(3-2*x)},sleep=ms=>new Promise(r=>setTimeout(r,ms));

const VS=`#version 300 es
void main(){vec2 p=vec2(gl_VertexID==1?3.:-1.,gl_VertexID==2?3.:-1.);gl_Position=vec4(p,0,1);}`;
const FS=`#version 300 es
precision highp float;precision highp int;
uniform sampler2D uA,uB;
uniform vec4 uRA,uRB;      // 그림이 놓인 자리 x,y,w,h (캔버스 화소, 왼쪽 위 기준)
uniform vec4 uCA,uCB;      // cover 로 잘린 비율 x,y / 원본 가로, 위아래 뒤집힘(1)
uniform vec4 uWA,uWB;      // 막의 모양: 한가운데 거리 m, m^k-1, k, 번짐
uniform vec2 uRes,uO;      // 캔버스 크기, 소실점
uniform float uFront;      // 도착 공간이 열린 반지름
uniform float uEnv,uRay,uGo,uHaze,uDisp,uTwist,uAlpha;
uniform vec3 uHot,uShade;uniform int uN;
out vec4 o;
#define TAU 6.28318530718

uint H(uvec3 v){v=v*1664525u+1013904223u;v.x+=v.y*v.z;v.y+=v.z*v.x;v.z+=v.x*v.y;v^=v>>16u;v.x+=v.y*v.z;v.y+=v.z*v.x;v.z+=v.x*v.y;return v.x^(v.z<<7);}
float h1(ivec3 p){return float(H(uvec3(p+4096))>>8)/16777215.;}
vec4 h4(ivec3 p){uint a=H(uvec3(p+4096)),b=a*747796405u+2891336453u;b^=b>>15u;return vec4(uvec4(a,a>>16u,b,b>>16u)&65535u)/65535.;}
float vn(vec3 p){ivec3 i=ivec3(floor(p));vec3 f=fract(p);f=f*f*(3.-2.*f);ivec2 e=ivec2(0,1);
  return mix(mix(mix(h1(i),h1(i+e.yxx),f.x),mix(h1(i+e.xyx),h1(i+e.yyx),f.x),f.y),mix(mix(h1(i+e.xxy),h1(i+e.yxy),f.x),mix(h1(i+e.xyy),h1(i+e.yyy),f.x),f.y),f.z);}
vec3 lin(vec3 c){return mix(c/12.92,pow((c+.055)/1.055,vec3(2.4)),step(.04045,c));}
vec3 enc(vec3 c){c=clamp(c,0.,1.);return mix(c*12.92,1.055*pow(c,vec3(1./2.4))-.055,step(.0031308,c));}

/* 막을 통해 본 그림. 반지름 방향으로 여러 번 읽어 번지게 하고, 읽는 자리마다 빛깔을 달리해 색을 살짝 가른다.
   한가운데는 실제 빠르기만큼만 번져 또렷하고, 벽으로 늘어난 곳은 길게 이어진 결이 된다.
   제자리(rest)에서는 브라우저가 그림을 그리는 방식(내림한 밉맵 한 단계 + 이중선형)을 그대로 따라 원래 화면과 겹친다.
   rgb = 선형 색, a = 벽으로 늘어난 정도 */
float edge(vec2 d,vec4 R){return 1./length(d/mix(uO-R.xy,R.xy+R.zw-uO,step(0.,d)));}
vec4 film(sampler2D t,vec4 R,vec4 C,vec4 W,vec2 v,float dit){
  float rho=max(length(v),1e-3),lod0=log2(C.z*C.x/R.z),rest=max(0.,floor(lod0+1e-3));vec2 dir=v/rho;vec3 sum=vec3(0),ws=vec3(0);
  float E0=edge(dir,R),k0=pow(rho/E0,W.z)*W.y,wall=k0/(1.+k0),B=W.w+uEnv*.75*smoothstep(.35,1.,wall);
  int N=B>1e-4?uN:1;
  for(int i=0;i<N;i++){
    float u=N>1?(float(i)+dit)/float(N):.5,q=rho*exp(B*(u-.6)),x=q/E0,k=pow(x,W.z)*W.y,g=W.x*x/pow(1.+k,1./W.z),D=g/x,w=k/(1.+k),E=E0;
    vec2 d=dir;if(N>1){float a=uTwist*log(D);d=mat2(cos(a),sin(a),-sin(a),cos(a))*dir;E=edge(d,R);}
    vec2 uv=(uO+d*E*g-R.xy)/R.zw;uv=.5+(uv-.5)*C.xy;if(C.w>.5)uv.y=1.-uv.y;
    vec3 c=lin(textureLod(t,uv,mix(rest,max(0.,lod0+log2(D)*.85+w*1.4*uEnv),clamp(uEnv*6.+log2(D)*3.,0.,1.))).rgb);
    c*=1.+uEnv*w*2.7*pow(max(c.r,max(c.g,c.b)),4.); // 빛 강조는 벽에만. 그림 자체의 색은 끝까지 그대로 둔다
    vec3 h=mix(vec3(1),max(vec3(0),1.-abs(u-vec3(.2,.5,.8))*vec3(2.6)),uDisp);
    sum+=c*h;ws+=h;}
  return vec4(sum/ws,wall);}

/* 빛줄기: 소실점을 둘러싼 여러 겹의 원통 위에 놓인 빛. 깊이 z=반지름/r 이라 가까울수록 빠르고 길고 굵다.
   겹마다 성격이 다르다: 안쪽 겹은 드물고 굵은 빛띠, 바깥 겹은 가늘고 잔잔한 실 */
vec3 rays(vec2 v,float r){
  float rho=length(v),a=(atan(v.y,v.x)+uTwist*log(r))/TAU+1.5,px=max(1.,uRes.y/900.);vec3 c=vec3(0);
  for(int l=0;l<4;l++){
    int m=26+l*l*13;float n=float(m),u=a*n;int id=int(floor(u))%m;
    vec4 h=h4(ivec3(id,l,7)),g=h4(ivec3(id,l,19));
    float far=float(l)/3.,cw=TAU*rho/n,lw=mix(.07,.03,far)*(.25+h.y*h.y)*cw,k=max(lw,.95*px);
    float dx=(fract(u)-.5-(h.z-.5)*.3)*cw,line=min(1.,lw/k*1.4)*(exp(-dx*dx/(k*k))+.16*exp(-abs(dx)/(k*3.5)))*smoothstep(.5,.3,abs(fract(u)-.5));
    float z=mix(.3,1.1,far)*(.7+.6*h.x)/r,per=mix(9.,4.,far)*(.7+.6*h.w);
    vec3 f=fract((z*(1.+vec3(-1,0,1)*.02)+uGo*(.8+.5*g.x))/per+g.y);
    float aa=max(.03,z/rho/per*2.);
    vec3 run=smoothstep(0.,aa,f)*exp(-f*mix(4.,9.,g.z))*smoothstep(1.,.7,f);
    c+=run*line*(.15+3.2*g.w*g.w*g.w*g.w)*smoothstep(16.,5.,z);}
  return c;}

void main(){
  vec2 px=vec2(gl_FragCoord.x,uRes.y-gl_FragCoord.y),v=px-uO;float R=.5*length(uRes),r=max(length(v)/R,1e-4);vec2 d=normalize(v+1e-4);
  float dit=fract(52.9829189*fract(dot(floor(gl_FragCoord.xy),vec2(.06711056,.00583715))));
  /* 도착 공간이 열리는 가장자리는 결을 따라 들쭉날쭉하다 */
  float open=0.;if(uFront>0.){float n=vn(vec3(d*9.,1.))*.6+vn(vec3(d*31.,5.))*.4;float e=r*(1.45-.9*n);open=1.-smoothstep(uFront*.55,uFront,e);}
  vec4 a=open<1.?film(uA,uRA,uCA,uWA,v,dit):vec4(0),b=open>0.?film(uB,uRB,uCB,uWB,v,dit):vec4(0);
  vec4 f=mix(a,b,open);vec3 c=f.rgb;
  if(uEnv>0.){
    float ta=uTwist*log(r);d=mat2(cos(ta),sin(ta),-sin(ta),cos(ta))*d;
    float W=f.a*uEnv,z=1./r,near=smoothstep(.12,1.05,r);
    /* 벽의 결: 둘레로는 촘촘하고 깊이로는 길게 흐르는 밝고 어두운 줄 */
    float s=vn(vec3(d*11.,z*.2+uGo*.14))*.5+vn(vec3(d*37.,z*.1+uGo*.09+9.))*.32+vn(vec3(d*110.,3.))*.18;
    /* 벽을 타고 지나가는 넓은 빛: 원근대로 간격이 벌어져 깊이가 읽힌다 */
    float g=vn(vec3(d*1.3,z*.42+uGo*.33))*.65+vn(vec3(d*2.9,z*.8+uGo*.5+4.))*.35;
    float lit=(.10+1.5*pow(smoothstep(.24,.8,s),1.4))*mix(.2,1.7,smoothstep(.32,.72,g))*mix(1.1,.6,near);
    float l=dot(c,vec3(.2126,.7152,.0722));vec3 paint=max(vec3(0),mix(vec3(l),c,1.75));
    /* 그늘은 검정이나 회색이 아니라 그 시간대의 그늘색으로 가라앉는다 */
    vec3 dusk=uShade/max(max(uShade.r,uShade.g),uShade.b);
    c=mix(c,paint*lit*mix(dusk*1.15,vec3(1),smoothstep(.1,.9,lit))+uShade*(.35+1.1*g*(1.-near)),W);
    /* 먼 곳의 빛: 벽이 멀어지는 끝에만 고인다. 도착 그림이 보이면 그 둘레로 물러난다 */
    float fog=1.-exp(-uHaze*(1.5*exp(-r*7.)+.5*exp(-r*2.6))*mix(1.,.5+vn(vec3(d*9.,uGo*.12)),smoothstep(0.,.08,r)));
    fog*=mix(1.-open*.85*smoothstep(.15,.9,uFront),1.,f.a*f.a);
    c=c*(1.-.8*fog)+uHot*fog*(.52+.75*exp(-r*22.));
    vec3 y=rays(v,r)*mix(uHot*1.15,normalize(paint+.03)*1.4,.16)*uRay*mix(.04,1.,f.a*f.a);c+=y;
    vec3 t=.5+.44*(1.-exp(-(c-.5)/.44));c=mix(c,mix(c,t,step(.5,c)),min(1.,uEnv*3.)*clamp(f.a*1.6+fog*2.+max(y.r,max(y.g,y.b))*2.,0.,1.));}
  o=vec4(enc(c)+(uEnv>0.?(dit-.5)/255.:0.),1)*uAlpha;}`;

/* ---------- 진행률 → 모양 ---------- */
const lnM=Math.log(26);
function shape(p){ // p: 0 = A 가 제자리, 1 = B 가 제자리
  const la=t=>lnM*Math.pow(clamp(t/.5),2.6),lb=t=>lnM*Math.pow(1-clamp((t-.36)/.64),3.1),dv=(f,t)=>Math.abs(f(clamp(t+.004))-f(clamp(t-.004)))/.008;
  const env=ss(.05,.36,p)*(1-ss(.62,.97,p)),A=Math.exp(la(p)),B=Math.exp(lb(p)),kA=1.15,kB=1.9;
  const blur=(f,on)=>on?Math.min(.5,dv(f,p)*.022):0;
  return{A:[A,Math.pow(A,kA)-1,kA,blur(la,p>0)],B:[B,Math.pow(B,kB)-1,kB,blur(lb,p<1)],front:p<.36?0:2.4*Math.pow(clamp((p-.36)/.3),1.7),
    env,ray:1.7*ss(.16,.42,p)*(1-ss(.56,.9,p)),go:46*(ss(.0,1.05,p)),haze:.9*ss(.16,.4,p)*(1-ss(.42,.8,p)),disp:.42*ss(.02,.2,p)*(1-ss(.8,1,p)),twist:.13*env}}

/* ---------- WebGL 준비 ---------- */
let G=null,dead=false;
const NAMES='uA uB uRA uRB uCA uCB uWA uWB uRes uO uFront uEnv uRay uGo uHaze uDisp uTwist uAlpha uHot uShade uN'.split(' ');
function boot(force){
  if(G&&!G.gl.isContextLost())return G;if(dead&&!force)return null;G=null;
  const c=document.createElement('canvas');c.setAttribute('aria-hidden','true');c.dataset.warp='';c.width=c.height=1;
  c.style.cssText='position:fixed;left:0;top:0;width:100%;height:100%;pointer-events:none;display:block';
  const gl=c.getContext('webgl2',{alpha:true,premultipliedAlpha:true,antialias:false,depth:false,stencil:false,powerPreference:'high-performance',failIfMajorPerformanceCaveat:!force});
  if(!gl){dead=true;return null}
  const sh=(t,s)=>{const x=gl.createShader(t);gl.shaderSource(x,s);gl.compileShader(x);return x},v=sh(gl.VERTEX_SHADER,VS),f=sh(gl.FRAGMENT_SHADER,FS),P=gl.createProgram();
  gl.attachShader(P,v);gl.attachShader(P,f);gl.linkProgram(P);
  const g={c,gl,P,f,par:gl.getExtension('KHR_parallel_shader_compile'),u:null,job:null};
  c.addEventListener('webglcontextlost',e=>{e.preventDefault();if(G===g)G=null;g.job&&g.job.lose()});
  return G=g}
async function linked(g){ // 셰이더 컴파일이 화면을 붙잡지 않게 기다린다
  if(g.u)return true;const{gl,P}=g;
  if(g.par)for(let i=0;i<200&&!gl.isContextLost()&&!gl.getProgramParameter(P,g.par.COMPLETION_STATUS_KHR);i++)await sleep(8);
  if(gl.isContextLost())return false;
  if(!gl.getProgramParameter(P,gl.LINK_STATUS)){console.warn('warp:',gl.getShaderInfoLog(g.f)||gl.getProgramInfoLog(P));dead=true;G=null;return false}
  g.u={};NAMES.forEach(n=>g.u[n]=gl.getUniformLocation(P,n));gl.useProgram(P);gl.bindVertexArray(gl.createVertexArray());gl.uniform1i(g.u.uA,0);gl.uniform1i(g.u.uB,1);return true}
async function pixels(i){if(!i)return null;try{if(!i.complete||!i.naturalWidth)await i.decode();const lim=4096,k=Math.min(1,lim/Math.max(i.naturalWidth,i.naturalHeight));
  return await createImageBitmap(i,k<1?{resizeWidth:Math.round(i.naturalWidth*k),resizeHeight:Math.round(i.naturalHeight*k),resizeQuality:'high'}:undefined)}catch{return i.naturalWidth?i:null}}
function texture(gl,src){const t=gl.createTexture();gl.activeTexture(gl.TEXTURE2);gl.bindTexture(gl.TEXTURE_2D,t);
  if(src)gl.texImage2D(gl.TEXTURE_2D,0,gl.RGBA8,gl.RGBA,gl.UNSIGNED_BYTE,src);else gl.copyTexImage2D(gl.TEXTURE_2D,0,gl.RGBA8,0,0,gl.drawingBufferWidth,gl.drawingBufferHeight,0);
  gl.generateMipmap(gl.TEXTURE_2D);[[gl.TEXTURE_WRAP_S,gl.CLAMP_TO_EDGE],[gl.TEXTURE_WRAP_T,gl.CLAMP_TO_EDGE],[gl.TEXTURE_MIN_FILTER,gl.LINEAR_MIPMAP_LINEAR],[gl.TEXTURE_MAG_FILTER,gl.LINEAR]].forEach(a=>gl.texParameteri(gl.TEXTURE_2D,...a));
  return{t,w:src?src.width||src.naturalWidth:gl.drawingBufferWidth,h:src?src.height||src.naturalHeight:gl.drawingBufferHeight,flip:src?0:1}}

/* ---------- 자리 ---------- */
function where(){const e=stage();if(e){const r=e.getBoundingClientRect();if(r.width>1&&r.height>1){
    const s=getComputedStyle(e),d=devicePixelRatio||1,fit=v=>{v=parseFloat(v)*d;return v>1?Math.round(v)/v:1}; // 브라우저는 확대하기 전 상자를 화소에 맞춰 반올림해 그린다
    return[r.left,r.top,r.width*fit(s.width),r.height*fit(s.height),r.width/r.height]}}
  const w=innerWidth,h=innerHeight,W=Math.max(w,h*16/9),H=Math.max(h,w*9/16);return[(w-W)/2,(h-H)/2,W,H,W/H]}
const mount=n=>{const old=[...document.querySelectorAll('body>[data-warp]')].pop(),e=old||stage();e&&e.parentNode===document.body?e.after(n):document.body.append(n)};
const line=v=>v.map(c=>(c/=255)<=.04045?c/12.92:Math.pow((c+.055)/1.055,2.4));
function tone(look){ // 사이트의 --hot, --shade 를 읽고, 다른 시간대를 부탁받았으면 같은 값을 적어 둔 표를 쓴다
  const st=root.dataset.look===look?getComputedStyle(root):null,css=n=>st?st.getPropertyValue(n).trim():'',v=css('--hot'),s=/^#([\da-f]{3}|[\da-f]{6})$/i.test(v)?v:HOT[look]||HOT.day,h=s.length===4?s.replace(/[^#]/g,'$&$&'):s,d=css('--shade').split(',').map(Number);
  return{hot:line([1,3,5].map(i=>parseInt(h.slice(i,i+2),16))),shade:line(d.length===3&&d.every(isFinite)?d:SHADE[look]||SHADE.day)}}

/* ---------- 크로스페이드: 움직임을 줄이라는 설정이거나 WebGL2 를 쓸 수 없을 때 ---------- */
async function soft(to,ms,mid){
  const i=new Image();i.alt='';i.src=to.currentSrc||to.src;try{await i.decode()}catch{}
  const put=()=>{const[x,y,w,h]=where();i.style.cssText=`position:fixed;left:${x}px;top:${y}px;width:${w}px;height:${h}px;max-width:none;object-fit:cover;pointer-events:none`};
  put();i.setAttribute('aria-hidden','true');i.dataset.warp='';mount(i);let on=true;(function f(){if(!on)return;put();requestAnimationFrame(f)})();
  await i.animate({opacity:[0,1]},{duration:ms,easing:'linear'}).finished.catch(()=>{});
  if(mid)await mid();
  const bye=async()=>{await sleep(HOLD);await i.animate({opacity:[1,0]},{duration:OUT,fill:'forwards'}).finished.catch(()=>{});on=false;i.remove()};bye();return true}

/* ---------- 본체 ---------- */
let seq=0,job=null;
async function warp(from,to,{ms=1900,look=root.dataset.look||'day',dir=1,mid,clock,force=false,fade}={}){
  const me=++seq,call=(()=>{let done=false;return()=>{if(done||!mid)return;done=true;return mid()}})();
  if(matchMedia('(prefers-reduced-motion:reduce)').matches&&!force)return soft(to,320,call);
  const g=boot(force),ok=g?await Promise.all([linked(g),pixels(from),pixels(to)]):[];
  if(me!==seq)return false;
  if(!ok[0]||!ok[2]||g.gl.isContextLost()){job&&job.stop();return soft(to,420,call)}
  const{gl,c,u}=g,home=root.dataset.view==='home';let A,live=where(),ra=live,snap=false;
  /* 앞선 워프가 아직 날아가는 중이면 지금 보이는 화면을 출발 그림으로 삼아 끊김 없이 이어 간다 */
  if(job&&job.flying&&!job.done){job.draw(1);A=texture(gl);ra=null;snap=true}else if(ok[1])A=texture(gl,ok[1]);else return soft(to,420,call);
  if(job)job.stop(true);
  const B=texture(gl,ok[2]);[ok[1],ok[2]].forEach(b=>b&&b.close&&b.close());
  if(fade==null)fade=snap?0:home?220:60;
  return new Promise(res=>{
    const hue=tone(look);let t=0,last=0,q=1,slow=0,swapped=false,ready=!mid,wait=0,over=0,raf=0,seen=0,fin=false,settle=v=>{if(!fin){fin=true;res(v)}};
    const J=job={flying:true,done:false,
      draw(al){
        if(gl.isContextLost())return;const p=clamp(clock?clock():t/ms),P=dir<0?1-p-.07*Math.sin(Math.PI*p):p,k=shape(P);
        const dpr=Math.min(CAP,devicePixelRatio||1),cw=c.clientWidth||innerWidth,ch=c.clientHeight||innerHeight,calm=k.env>.55?Math.min(q,Math.sqrt(DOTS/(cw*ch*dpr*dpr))):1,W=Math.max(1,Math.round(cw*dpr*calm)),H=Math.max(1,Math.round(ch*dpr*calm));
        if(c.width!==W||c.height!==H){c.width=W;c.height=H}gl.viewport(0,0,W,H);
        const sx=W/cw,sy=H/ch,o=c.getBoundingClientRect(),now=where(),px=r=>[(r[0]-o.left)*sx,(r[1]-o.top)*sy,r[2]*sx,r[3]*sy,r[4]];
        if(!swapped&&!snap)ra=now; // 밑 그림이 바뀌기 전까지는 출발 그림도 무대를 따라간다
        const rF=snap?[0,0,W,H,W/H]:px(ra),rT=px(now),cov=(T,r)=>{const a=T.w/T.h,b=Math.abs(r[4]/a-1)<1e-3?a:r[4];return[a>b?b/a:1,a>b?1:a/b,T.w,T.flip]};
        const S=dir<0?[[B,rT],[A,rF]]:[[A,rF],[B,rT]];
        S.forEach(([T,r],i)=>{const n=i?'B':'A';gl.activeTexture(gl.TEXTURE0+i);gl.bindTexture(gl.TEXTURE_2D,T.t);gl.uniform4f(u['uR'+n],...r.slice(0,4));gl.uniform4f(u['uC'+n],...cov(T,r));gl.uniform4f(u['uW'+n],...k[n])});
        gl.uniform2f(u.uRes,W,H);gl.uniform2f(u.uO,W/2,H/2);gl.uniform1f(u.uFront,k.front);gl.uniform1f(u.uEnv,k.env);gl.uniform1f(u.uRay,k.ray);gl.uniform1f(u.uGo,k.go);gl.uniform1f(u.uHaze,k.haze);gl.uniform1f(u.uDisp,k.disp);gl.uniform1f(u.uTwist,k.twist);
        gl.uniform1f(u.uAlpha,al);gl.uniform3f(u.uHot,...hue.hot);gl.uniform3f(u.uShade,...hue.shade);gl.uniform1i(u.uN,q<1?12:18);gl.drawArrays(gl.TRIANGLES,0,3);return p},
      stop(keep){J.flying=false;cancelAnimationFrame(raf);removeEventListener('visibilitychange',vis,true);settle(false);if(!gl.isContextLost()){gl.deleteTexture(A.t);gl.deleteTexture(B.t)}if(!keep){c.remove();c.width=c.height=1}if(job===J)job=g.job=null},
      async lose(){J.flying=false;cancelAnimationFrame(raf);c.remove();if(job===J)job=g.job=null;removeEventListener('visibilitychange',vis,true);if(fin)return;await soft(to,300,call);settle(true)}};
    const vis=()=>{if(document.hidden&&!clock)t=ms}; // 다른 탭으로 넘어가면 기다리지 않고 끝낸다
    const frame=n=>{
      const dt=last?n-last:0;last=n;if(!J.flying)return;
      if(over){ // 도착한 뒤: 밑 그림이 준비될 동안 머물렀다가 투명해진다
        over+=clock?0:dt;const al=1-clamp((over-HOLD)/OUT);if(al<=0)return J.stop();J.draw(al)}
      else{
        t+=Math.min(dt,++seen<8?50:160); // 첫머리의 멈칫거림은 건너뛰지 않고, 줄곧 느린 기기에서는 시간을 지킨다
        slow=dt>24?slow+1:Math.max(0,slow-.5);if(slow>=4&&q>.5){q=q>.75?.7:.5;slow=0}
        const p=J.draw(fade?clamp(t/fade):1);
        if(!swapped&&p>=(dir<0?.28:.35)&&(clock||t>=fade)){swapped=true;const ok=()=>{ready=true};try{Promise.resolve(call()).then(ok,e=>{console.error(e);ok()})}catch(e){console.error(e);ok()}}
        if(p>=1&&(ready||(wait+=dt)>1500)){J.done=true;settle(true);over=1e-3}}
      raf=requestAnimationFrame(frame)};
    g.job=J;addEventListener('visibilitychange',vis,true);if(!c.isConnected)mount(c);raf=requestAnimationFrame(frame)})}

/* 한가할 때 셰이더를 미리 만들어 첫 전환이 멈칫하지 않게 한다 */
warp.prepare=()=>{if(matchMedia('(prefers-reduced-motion:reduce)').matches)return;const g=boot(false);g&&linked(g)};
window.warp=warp;
(window.requestIdleCallback||(f=>setTimeout(f,1500)))(warp.prepare,{timeout:4000});
})();
