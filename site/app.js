'use strict';
const S=window.SCENE,ORG=window.ORG||{},MF=window.MEDIA||{stills:[],clips:[]},$=q=>document.querySelector(q),R=document.documentElement;
const LOOK={dawn:'새벽과 아침',day:'낮',dusk:'노을',night:'밤'},calm=matchMedia('(prefers-reduced-motion:reduce)').matches;
const COL={B:'#5db4ee',C:'#74d38f',D:'#ffa14a',A:'#ff6b62',K:'#5db4ee',KDI:'#d9b36a',KRIHS:'#b6d96a',KIPF:'#e39a7a',KLRI:'#7fd6c8',EPIS:'#a9c46c'};
const B={ // 동 이름은 설계 도면의 구분을 따른다
 A:{n:'A동',sub:'연구지원동',p:'경제·인문사회연구회와 국가과학기술연구회가 있습니다. 대강당과 회의실도 이 건물에 모여 있습니다.',fx:0},
 B:{n:'B동',sub:'과학인프라동',p:'교통, 과학기술, 환경을 연구하는 세 기관이 층을 나눠 쓰고 있습니다.',fx:-.02},
 C:{n:'C동',sub:'경제정책동',p:'세계 경제와 산업, 노동을 연구하는 세 기관이 층을 나눠 쓰고 있습니다.',fx:-.02},
 D:{n:'D동',sub:'사회정책동',p:'보건복지, 청소년, 직업능력을 연구하는 세 기관이 층을 나눠 쓰고 있습니다.',fx:.08},
 /* 단지 밖: 건물 하나를 한 기관이 쓴다 */
 KRIHS:{n:'국토연구원',one:'KRIHS'},KIPF:{n:'한국조세재정연구원',one:'KIPF'},KLRI:{n:'한국법제연구원',one:'KLRI'},KDI:{n:'한국개발연구원',one:'KDI'},EPIS:{n:'농림수산식품교육문화정보원',one:'EPIS'},K:{n:'국가기후위기적응센터',one:'KACCC'}};
const has=(t,n)=>MF[t].includes(n);
const OUTER=['KRIHS','KIPF','KLRI','KDI','EPIS','K'].filter(b=>has('stills',b)),NAV=['home','A','B','C','D','city'],ORDER=[...NAV,...OUTER],NAME={home:'단지 전체',city:'반곡동'};
for(const k in S.inst){const q=S.inst[k];q.ready=q.ready&&has('stills',k+'_0');if(q.labs){const n=q.labs.findIndex((_,i)=>!has('stills',`${k}_${i}`));if(n>=0)q.labs.length=Math.max(n,q.ready?1:q.labs.length)}}            // 화면이 준비된 곳만 연다
const el=(t,p={},...c)=>{const e=document.createElement(t);for(const k in p)k==='on'?Object.entries(p.on).forEach(([a,f])=>e.addEventListener(a,f)):k==='css'?Object.entries(p.css).forEach(([a,v])=>e.style.setProperty(a,v)):k in e&&k!=='style'?e[k]=p[k]:e.setAttribute(k,p[k]);e.append(...c);return e};
const svg=(t,p={},...c)=>{const e=document.createElementNS('http://www.w3.org/2000/svg',t);for(const k in p)e.setAttribute(k,p[k]);e.append(...c);return e};

/* ---------- 시간: 세종의 해 뜨고 지는 시각으로 네 가지 빛을 고른다 ---------- */
function sun(d=new Date()){ // NOAA 근사식, 한국 표준시 기준 분
  const k=new Date(d.getTime()+(540+d.getTimezoneOffset())*6e4),n=Math.floor((k-new Date(k.getFullYear(),0,0))/864e5),g=2*Math.PI/365*(n-1),r=Math.PI/180,la=36.495*r;
  const eq=229.18*(.000075+.001868*Math.cos(g)-.032077*Math.sin(g)-.014615*Math.cos(2*g)-.040849*Math.sin(2*g)),de=.006918-.399912*Math.cos(g)+.070257*Math.sin(g)-.006758*Math.cos(2*g)+.000907*Math.sin(2*g);
  const h=Math.acos(Math.cos(90.833*r)/(Math.cos(la)*Math.cos(de))-Math.tan(la)*Math.tan(de))/r,c=720-4*127.3047-eq+540;
  return{now:k.getHours()*60+k.getMinutes(),up:c-4*h,down:c+4*h}}
const SUN=sun(),Z=[['night',0],['dawn',SUN.up-50],['day',SUN.up+110],['dusk',SUN.down-75],['night',SUN.down+35]];
const lookAt=m=>Z.filter(z=>z[1]<=m).pop()[0];
const FIX=new URLSearchParams(location.search).get('t'),KEEP=(()=>{try{return sessionStorage.getItem('look')}catch{}})();let look=LOOK[FIX]?FIX:LOOK[KEEP]?KEEP:lookAt(SUN.now),auto=!LOOK[FIX]&&!LOOK[KEEP]; // ?t=night 처럼 붙이면 시간대를 고정해 볼 수 있다

const wait=ms=>new Promise(r=>setTimeout(r,ms));
/* ---------- 상태 ---------- */
let at={stop:'home'},busy=false,pend=null,goal=null,cur=null,intro=null,lost=false;     // intro 켜질 때의 움직임, pend 이동 중에 고른 다음 곳, goal 지금 가는 곳, cur 지금 이동을 방문 기록에 남길지
const stillOf=s=>s.inst?`${s.inst}_${s.lab}`:s.stop,key=s=>s.inst?`${s.stop}/${s.inst}/${s.lab+1}`:s.stop;
const insts=b=>Object.entries(S.inst).filter(([,q])=>q.b===b).sort((a,c)=>c[1].fl[0]-a[1].fl[0]),ft=q=>q.ko==='한국교통연구원'?'지하 1층~4층':q.ft,floor=q=>B[q.b].one?q.ft||'반곡동':`${q.b}동 ${ft(q)}`;
/* 방에 들어서면 동작을 이 순간(초)부터 시작한다. 그때의 정지 화면은 <방>s. blender/ride.py 의 AT 와 같아야 한다. 옆방에서 변형으로 이어질 때는 처음(0초)부터 */
const START={NYPI_0:2.7},entryOf=(a,b)=>{const n=b.inst?`${b.inst}_${b.lab}`:'';return START[n]&&has('stills',n+'s')&&a.inst!==b.inst?START[n]:0},stillTo=(a,b)=>stillOf(b)+(entryOf(a,b)?'s':'');let entry=0;
const instOf=s=>s.inst||(B[s.stop]||{}).one||null;
const pubs=(k,i)=>((window.PUBS||{})[k]||{})[i]||[];
const labName=l=>{if(l.tab)return l.tab;const n=l.names&&l.names.length?l.names:[l.name];return n[0]+(n.length>1?` 외 ${n.length-1}`:'')};

/* ---------- 그림과 영상 ---------- */
/* 작은 화면과 데이터 절약 모드는 작은 그림(s/)을 쓰고 미리 받는 양도 줄인다 */
const LITE=matchMedia('(max-width:760px),(max-height:480px)').matches||!!(navigator.connection&&navigator.connection.saveData);
/* 화면 화소가 1920 안팎이면 그 크기로 미리 줄여 둔 그림이 더 또렷하다. 더 큰 화면은 2560 원본 */
const FULL=!LITE&&Math.max(innerWidth,innerHeight*16/9)*(devicePixelRatio||1)>2050;
const VER=MF.v?'?v='+MF.v:'',url=(n,l=look)=>`media/${l}/${FULL?'':'s/'}${n}.jpg${VER}`,FMT={mp4:'video/mp4; codecs="avc1.640028"',webm:'video/webm; codecs="av01.0.08M.08"'},can=t=>!!document.createElement('video').canPlayType(FMT[t]);
/* H.264 는 거의 모든 그래픽카드가 풀어 준다. AV1 을 CPU 로 풀면 느린 PC 에서 끊긴다 */
let ext=can('mp4')?'mp4':'webm';

const img=src=>new Promise(r=>{const i=new Image();i.decoding='async';i.onload=()=>(i.decode?i.decode():Promise.resolve()).then(()=>r(i),()=>r(i));i.onerror=()=>{if(i.dataset.b)return r(null);i.dataset.b=1;i.src=src.includes('/s/')?src.replace('/s/','/'):src.replace(/([^/]+)$/,'s/$1')};i.src=src;i.alt=''});
const cache=new Map(),grab=src=>{if(!cache.has(src)){cache.set(src,img(src).then(i=>i||wait(400).then(()=>img(src))).then(i=>{if(!i)cache.delete(src);return i}));if(cache.size>40)cache.delete(cache.keys().next().value)}return cache.get(src)};      // 못 받은 그림은 한 번 더 받고, 실패는 남겨 두지 않는다
async function show(box,src,t=.9,dir=0){const base=await grab(src);if(!base)return;box=$(box);if(box.dataset.src===src)return;box.dataset.src=src;const i=base.cloneNode();i.decoding='sync';box.style.setProperty('--t',t+'s');box.append(i);if(i.decode)await i.decode().catch(()=>{});if(!i.isConnected)return;i.getBoundingClientRect();if(dir&&!calm){i.style.transition='none';sweep(i,t,dir)}i.className='on';const old=[...box.children],k=old.indexOf(i);old.length=Math.max(0,k);setTimeout(()=>old.forEach(o=>o.remove()),t*1000+80)}
/* 시간이 바뀔 때: 세로 빛줄기가 지나간 자리부터 새 빛으로 바뀐다. 화면에 보이는 폭 안에서만 움직인다 */
const EASE='cubic-bezier(.62,.04,.3,1)';
function sweep(i,t,dir){const r=$('#stage').getBoundingClientRect(),a=-r.left/r.width*100,b=(innerWidth-r.left)/r.width*100,f=dir>0?[`inset(0 ${100-a}% 0 0)`,`inset(0 ${100-b}% 0 0)`]:[`inset(0 0 0 ${b}%)`,`inset(0 0 0 ${a}%)`];i.animate({clipPath:f},{duration:t*1000,easing:EASE})}
function beam(t,dir){if(calm)return;const e=$('#beam');e.getAnimations().forEach(a=>a.cancel());const x=dir>0?['0vw','100vw']:['100vw','0vw'];e.animate({transform:x.map(v=>`translateX(${v})`),opacity:[0,1,1,1,0]},{duration:t*1000,easing:EASE})}
const pool=new Map(),dud=v=>!!(v.error||v.dataset.bad),fail=v=>{v.dataset.bad=1;v.badAt=performance.now()};      // 못 받거나 중간에 끊긴 영상은 15초 동안 다시 부르지 않는다
function vid(n,rev,l=look){const k=`media/${l}/${n}${rev?'_r':''}.${ext}${VER}`;if(pool.has(k)){const v=pool.get(k);pool.delete(k);if(!dud(v)||performance.now()-(v.badAt||0)<15e3){pool.set(k,v);return v}v.remove()}
  const v=el('video',{muted:true,playsInline:true,preload:'auto',tabIndex:-1});v.addEventListener('error',()=>fail(v));v.src=k;v.load();$('#video').append(v);pool.set(k,v);
  for(const[a,o]of pool){if(pool.size<=12)break;if(!o.classList.contains('on')){o.removeAttribute('src');o.load();o.remove();pool.delete(a)}}return v}
/* n=3 은 틀 수 있을 때, n=4 는 끝까지 끊기지 않고 틀 만큼 받아졌을 때. 느린 회선에서는 화질을 낮추지 않고 잠깐 더 기다린다 */
const ready=(v,ms,n=3)=>dud(v)?Promise.resolve(false):v.readyState>=n?Promise.resolve(true):new Promise(r=>{const e=n>3?'canplaythrough':'canplay',t=setTimeout(()=>r(v.readyState>=3),ms);v.addEventListener(e,()=>{clearTimeout(t);r(true)},{once:true});v.addEventListener('error',()=>{clearTimeout(t);r(false)},{once:true})});
/* 클립 하나 재생. 끝나면 같은 장면의 정지 그림 위에서 사라진다 */
/* 영상을 맨 앞으로 되감고, 첫 장이 실제로 준비된 뒤에만 내놓는다. 한 번 쓴 영상은 끝 장에 멈춰 있어서, 그냥 보이면 다음 장면이 먼저 번쩍인다 */
const head=(v,t=0)=>new Promise(r=>{let d=0;const ok=()=>{if(!d){d=1;r()}};if(Math.abs(v.currentTime-t)<.02&&!v.seeking)return ok();v.addEventListener('seeked',ok,{once:true});setTimeout(ok,900);v.pause();v.currentTime=t});
const shown=v=>new Promise(r=>{let d=0;const ok=()=>{if(!d){d=1;r()}};setTimeout(ok,450);v.requestVideoFrameCallback?v.requestVideoFrameCallback(ok):requestAnimationFrame(()=>requestAnimationFrame(ok))});
const rest=v=>{v.pause();v.loop=false;v.playbackRate=1;if(v.currentTime>.02)v.currentTime=0};      // 쓰고 난 영상은 미리 되감아 둔다
/* soft: 방에서 곧바로 비행 영상으로 넘어갈 때 스며들게 한다. 영상이 1초 넘게 나아가지 않으면 그만두고 false 를 돌려주어 그림 전환으로 끝낸다 */
async function run(n,rev,rate,end,tick,D,soft){
  if(calm||!has('clips',n))return false;const v=vid(n,rev);if(dud(v)||v.readyState<3)return false;grab(end);
  v.className='';v.style.zIndex=0;v.loop=false;await head(v);if(loopV)loopV.pause();v.playbackRate=rate;const s1=shown(v);try{await Promise.race([v.play(),wait(1300).then(()=>{throw 0})])}catch{v.pause();if(loopV)loopV.play().catch(()=>{});return false}await s1;
  if(soft){v.style.transition='opacity .5s linear';getComputedStyle(v).opacity;setTimeout(()=>v.style.transition='',560)}
  document.querySelectorAll('#video .on').forEach(o=>o!==v&&o!==loopV&&(o.className=''));v.className='on';unloop();
  /* 세게 굴리면 한 번만 빨라진다. 재생 속도를 자꾸 바꾸면 그때마다 멈칫한다 */
  const ok=await new Promise(r=>{let c=-1,t0=performance.now();const f=()=>{const n=performance.now();if(v.currentTime!==c){c=v.currentTime;t0=n}else if(n-t0>1100&&!v.ended)return r(false);if(D&&!D.fast&&D.boost>1.1){D.fast=1;v.playbackRate=rate*1.7}tick&&tick(v.duration?v.currentTime/v.duration:0);if(v.ended||v.paused)return r(true);requestAnimationFrame(f)};f();v.addEventListener('ended',()=>r(true),{once:true})});
  if(!ok){fail(v);v.pause();return false}
  await show('#still',end,.01);await new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r)));return v}
const drop=v=>{if(v&&v.className==='on'){v.className='off';setTimeout(()=>{if(v.className==='off'){v.className='';rest(v)}},320)}};

/* ---------- 멈춰 있을 때: 카메라가 맴도는 반복 영상 ---------- */
let loopV=null;const loopOf=s=>s.inst?`${s.inst}_loop${s.lab}`:`${s.stop}_loop`;
/* 움직이는 곳만 뚫린 정지 화면을 영상 위에 한 번 얹는다. 나머지는 정지 화면 그대로라 또렷하고, 영상에 직접 가림(mask)을 걸면 장마다 다시 그리느라 절반이 버려진다 */
async function hole(v,n){const b=(window.MEDIA.acts||{})[n],i=b&&await grab(url(stillOf(at)));if(!i)return null;const W=i.naturalWidth,H=i.naturalHeight,c=el('canvas',{width:W,height:H,className:'hole'}),h=el('canvas',{width:480,height:270}),f=.016,x=h.getContext('2d');
  const g=(a,z,w,t)=>{const q=t?x.createLinearGradient(0,0,0,270):x.createLinearGradient(0,0,480,0);q.addColorStop(0,a>.001?'transparent':'#000');if(a>.001){q.addColorStop(a,'transparent');q.addColorStop(a+f,'#000')}if(z<.999){q.addColorStop(z-f,'#000');q.addColorStop(z,'transparent')}q.addColorStop(1,z<.999?'transparent':'#000');x.fillStyle=q;x.fillRect(0,0,480,270)};
  g(b[0],b[2]);x.globalCompositeOperation='destination-in';g(b[1],b[3],0,1);const y=c.getContext('2d');y.drawImage(i,0,0);y.globalCompositeOperation='destination-out';y.imageSmoothingQuality='high';y.drawImage(h,0,0,W,H);v.after(c);return c}
const fill=v=>{if(v&&v.cv){v.cv.remove();v.cv=null}};
async function idle(t=0,dir=0){
  const n=loopOf(at),l=look;if(calm||busy||!has('clips',n))return;const v=vid(n,false,l);if(v===loopV)return;if(!await ready(v,9000))return;
  if(busy||loopOf(at)!==n||look!==l)return;const old=loopV,same=old&&old.dataset.n===n;v.dataset.n=n;v.className='';if(!same)await head(v,entry);else v.currentTime=old.currentTime;if(busy||loopOf(at)!==n||look!==l)return;v.loop=true;v.playbackRate=1;const s1=shown(v),c=await hole(v,n);if(busy||loopOf(at)!==n||look!==l)return c&&c.remove();try{await v.play()}catch{c&&c.remove();return}await s1;
  if(busy||look!==l){c&&c.remove();return v.pause()}fill(v);v.cv=c;loopV=v;document.querySelectorAll('#video video').forEach(o=>{o.style.zIndex=o===v?1:0;if(o.cv)o.cv.style.zIndex=o===v?1:0});if(c)c.classList.add('in');v.className='on';if(dir){sweep(v,t,dir);c&&sweep(c,t,dir)}
  if(old&&old!==v)setTimeout(()=>{if(old!==loopV){old.className='';old.pause();fill(old)}},t*1000+60)}
function unloop(){const v=loopV;if(!v)return;const c=v.cv;v.cv=null;loopV=null;v.style.zIndex=2;v.className='off';if(c){c.style.zIndex=2;c.className='hole out'}setTimeout(()=>{c&&c.remove();if(v!==loopV){v.className='';v.style.zIndex=0;rest(v)}},320)}

/* 반복 영상이 아직 없는 화면: 그림이 아주 천천히 다가가고 옆으로 흐른다 */
let drf=null,drfT=0;function drift(){const i=$('#still img:last-child');if(calm||!i||has('clips',loopOf(at))||at.stop&&!at.inst)return;const t=drf?drf.currentTime:drfT;if(drf&&drf.effect.target===i)return;drf=i.animate({transform:['scale(1) translate(0,0)','scale(1.045) translate(-1%,-.4%)','scale(1.075) translate(.9%,-.9%)','scale(1.03) translate(1.1%,.2%)','scale(1) translate(0,0)']},{duration:34000,iterations:Infinity,easing:'ease-in-out'});drf.currentTime=t}
function still0(){if(!drf)return;const e=drf.effect.target,m=getComputedStyle(e).transform;drfT=drf.currentTime;drf.cancel();e.style.transform=m;drf=null}

/* ---------- 이동 ----------
   스크롤 = 재생 막대: 굴린 만큼 진행하고, 손을 떼면 나머지는 저절로 끝난다. 도중에 거꾸로 굴리면 떠난 곳으로 되돌아간다. 누르면 짧게 한 번에 간다 */
let drive=null,arrive=0;
function steer(px){const D=drive;if(!D)return;px*=D.d;D.rv=px<0?D.rv-px:Math.max(0,D.rv-px*2);if(D.rv>36)D.back=true;else if(!D.rv)D.back=false;D.boost=Math.max(0,Math.min(1.9,D.boost+px*.004));D.t=performance.now();D.to=Math.min(1,Math.max(0,D.to+px*(D.ms>820?.0011:.0023)))}
function engine(d,ms=820){const D=drive={boost:0,rv:0,back:false,p:0,to:ms>820?.04:.1,d,ms,t:performance.now()};let l=D.t;(function f(){if(drive!==D)return;const n=performance.now(),dt=Math.min(50,n-l||16);l=n;if(n-D.t>140)D.to=Math.min(1,Math.max(0,D.to+(D.back?-1:1)*dt/D.ms));D.p+=(D.to-D.p)*(1-Math.exp(-dt/65));if(D.to>=1&&D.p>.99)D.p=1;if(D.to<=0&&D.p<.01)D.p=0;requestAnimationFrame(f)})();return D}
const again=D=>Object.assign(engine(D.d),{back:D.back});      // 영상이 안 되어 그림 전환으로 바꿀 때 처음부터
/* 그대로 되감는 전환의 배속(처음이 느긋한 것은 조금 당긴다). 따로 만든 거꾸로 영상은 1.1 */
const BACK={KEI_leg0:1.25,KDI_leg0:1.15,KLI_leg1:1.15,KIEP_leg0:1.15,STEPI_leg0:1.2,STEPI_leg1:1.25,KIHASA_leg0:1.15,KIHASA_leg1:1.2,KRIHS_leg0:1.12,NST_leg0:1.2,NST_leg1:1.2,NYPI_leg0:1.2,KDI_leg1:1.2,LOBBY_leg0:1.15,NYPI_leg1:1.2,KIPF_leg1:1.1,NRC_leg0:1.2,KRIVET_leg0:1.2,KRIVET_leg1:1.2,EPIS_leg0:1.15,EPIS_leg1:1.15,KIPF_leg0:1.1,KEI_leg3:1.15,NRC_leg1:1.2,KACCC_leg0:1.2};
/* 두 곳을 잇는 렌더 영상이 있으면 [이름, 거꾸로]. 없으면 null */
function clipOf(a,b){let c=null;
  if(a.inst&&a.inst===b.inst){const i=Math.min(a.lab,b.lab),j=Math.max(a.lab,b.lab);c=[j-i===1?`${a.inst}_leg${i}`:`${a.inst}_go${i}${j}`,b.lab<a.lab]}      /* 건너뛰면 사이 전환을 빠르게 이은 영상 */
  else if(a.inst&&b.inst&&a.stop===b.stop&&Math.abs(idx(a)-idx(b))===1){const d=idx(b)-idx(a);c=d>0?[`ride_${a.inst}_${b.inst}`,false]:[`ride_${b.inst}_${a.inst}`,true]}      /* 기관이 바뀌면 바닥을 지나 위아래 층으로 */
  else if(!a.inst&&b.inst&&a.stop===b.stop&&!b.lab)c=[`${b.inst}_in`,false];
  else if(a.inst&&!b.inst&&a.stop===b.stop&&!a.lab)c=[`${a.inst}_in`,true];
  else if(!a.inst&&!b.inst){const i=ORDER.indexOf(a.stop),j=ORDER.indexOf(b.stop);if(Math.abs(i-j)===1)c=[`${ORDER[Math.min(i,j)]}_${ORDER[Math.max(i,j)]}`,j<i]}
  return c&&has('clips',c[0])?c:null}
/* 방에서 나와 옆 건물로 갈 때(올라갈 때는 거꾸로)는 두 건물을 잇는 비행 영상을 쓴다 */
const hopOf=(a,b)=>a.stop!==b.stop&&!a.inst!==!b.inst&&(a.stop==='K')===(b.stop==='K')&&Math.abs(idx(a)-idx(b))===1,wayOf=(a,b)=>hopOf(a,b)?clipOf({stop:a.stop},{stop:b.stop}):clipOf(a,b);
/* 장면 넘기기: 한 번에 한 동작만, 경계선 없이.
   다가가기(dive): 카메라가 고른 층으로 밀고 들어가며 그 자리에서부터 안이 스며 나온다. 나올 때는 거꾸로 물러난다.
   미끄러지기(glide): 건물과 건물 사이. 앞으로 나아가며 다음 풍경으로 녹아든다.
   올라오기(rise): 같은 층의 방과 방 사이 */
const ST=(a,b,x)=>{x=Math.min(1,Math.max(0,(x-a)/(b-a)));return x*x*(3-2*x)};
const CURVE=t=>t<.5?8*t**4:1-Math.pow(-2*t+2,4)/2;
function slit(k){const w=innerWidth,h=innerHeight,q=at.inst?null:at.stop===S.inst[k].b&&S.inst[k].hull;
  if(!q||!q.length)return{l:0,r:0,t:h*.5,b:h*.5};const P=q.map(px),x=P.map(v=>v[0]),y=P.map(v=>v[1]),c=(Math.min(...y)+Math.max(...y))/2,g=(Math.max(...y)-Math.min(...y))*.16;return{l:Math.max(0,Math.min(...x)),r:Math.max(0,w-Math.max(...x)),t:c-g,b:h-c-g}}
const SLAB=.72,FALL=x=>{const h=(p,q,m,n,t)=>(2*t**3-3*t*t+1)*p+(t**3-2*t*t+t)*m*.5+(3*t*t-2*t**3)*q+(t**3-t*t)*n*.5;return x<.5?h(0,.5,0,.52,x*2):h(.5,1,.52,0,x*2-1)};      // 바닥 단면 띠의 높이(화면 높이의 몫), 단면 앞에서 잠깐 느려지는 낙하
async function pass(end,{kind,dir=1,box:o,ms=1000,D,back,tick,floor}){
  let slab=null;if(kind==='ride'){const q=await grab(`media/slab_${floor}.jpg${VER}`);if(q){slab=q.cloneNode();slab.className='slab'}else kind='rise'}
  const x=await grab(end);if(!x||calm)return false;const st=$('#still'),A=[...st.querySelectorAll('img:last-child'),...document.querySelectorAll('#video .on,#video .hole.in')],n=x.cloneNode(),w=innerWidth,h=innerHeight;let r,K;n.decoding='sync';
  n.className='on';n.style.cssText='opacity:1;transition:none;will-change:clip-path,transform';const wrap=el('div',{className:'pane'},n);wrap.style.visibility='hidden';$('#stage').append(wrap);if(n.decode)await n.decode().catch(()=>{});wrap.style.visibility='';
  /* 화면에 보이는 네모(왼,위,오른,아래 여백 px)를 무대 좌표의 잘라내기로 */
  const clip=(l,t,ri,b)=>`inset(${(t-r.top)*K}px ${(ri+r.right-w)*K}px ${(b+r.bottom-h)*K}px ${(l-r.left)*K}px)`;
  const set=e=>{r=$('#stage').getBoundingClientRect();K=$('#stage').offsetWidth/r.width;
    if(kind==='dive'){const u=back?1-e:e,cx=((o.l+w-o.r)/2-r.left)*K,cy=((o.t+h-o.b)/2-r.top)*K,org=`${cx}px ${cy}px`,In=back?A:[n],Out=back?[n]:A,R1=Math.hypot(w,h)*1.25*K,q=ST(.16,1,u)*R1,m=u<=.16?'linear-gradient(transparent,transparent)':u>=1?'none':`radial-gradient(ellipse ${q*1.25}px ${q*.8}px at ${org},#000 30%,transparent)`;
      In.forEach(v=>{v.style.transformOrigin=org;v.style.transform=`scale(${.965+.035*u})`;v.style.maskImage=v.style.webkitMaskImage=m});
      Out.forEach(v=>{v.style.transformOrigin=org;v.style.transform=`scale(${1+1.15*u*u})`})}
    else if(kind==='glide'){n.style.opacity=ST(.12,.88,e);n.style.transform=`scale(${dir>0?.965+.035*e:1.06-.06*e})`;A.forEach(v=>v.style.transform=`scale(${dir>0?1+.06*e:1-.035*e})`)}
    else if(kind==='ride'){const y=FALL(e)*(1+SLAB)*dir;n.style.transform=`translateY(${((1+SLAB)*dir-y)*100}%)`;slab.style.transform=`translateY(${((dir>0?1:-SLAB)-y)/SLAB*100}%)`;A.forEach(v=>v.style.transform=`translateY(${-y*100}%)`)}
    else{const y=(1-e)*h;wrap.style.clipPath=dir>0?clip(0,y,0,0):clip(0,0,0,y);n.style.transform=`translateY(${dir*(1-e)*6}%)`;A.forEach(v=>{v.style.transform=`translateY(${-dir*e*6}%)`;v.style.filter=`brightness(${1-.4*e})`})}};
  if(slab)wrap.append(slab);if(back)$('#stage').insertBefore(wrap,$('#still'));set(0);
  const wipe=()=>A.forEach(v=>['clipPath','transform','transformOrigin','filter','maskImage','webkitMaskImage'].forEach(q=>v.style[q]=''));
  if(await new Promise(res=>{let t=0,l=0;(function f(q){t+=l?Math.min(50,q-l):0;l=q;const u=D?D.p:Math.min(1,t/ms),e=D?u:CURVE(u);set(e);tick&&tick(e);if(D&&D.back&&u<=0)return res(true);u<1?requestAnimationFrame(f):res(false)})(performance.now())})){wipe();wrap.remove();return'undo'}
  if(back)$('#stage').append(wrap);{const v=loopV;loopV=null;if(v){v.pause();v.loop=false;fill(v)}}document.querySelectorAll('#video .on,#video .off').forEach(v=>{v.className='';v.style.zIndex=0});wipe();await show('#still',end,.01);await new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r)));wrap.remove();return true}
async function go(b,push=true,by=0){
  if(busy){if(!push)cur.push=false;pend={b,push};aim(b);return}
  if(key(b)===key(at)){fold();return}
  close();fold();const me=cur={push},a=at,end=url(stillTo(a,b)),had=kbd&&(lost||document.activeElement!==document.body),far_=(a.stop==='K')!==(b.stop==='K')&&!!window.warp&&!calm,hop=hopOf(a,b),c=calm?null:wayOf(a,b);busy=true;goal=b;plan(a,b);unsign();const nm=calm?null:sign(a,b),tick=u=>{step(u);nm&&nm.step(u)};
  const free_=()=>{busy=false;drive=goal=null;delete R.dataset.moving;const p=pend;pend=null;lost=had&&!!p&&key(p.b)!==key(at);if(p&&key(p.b)!==key(at))return go(p.b,p.push)},
    stay=()=>{at=a;arrive=performance.now();R.dataset.view=scene(a);focus();document.querySelectorAll('#video .on').forEach(v=>v!==loopV&&drop(v));if(!me.push&&!pend)log('replaceState',history.state,a);overlay();rails();const f=free_();if(!f){idle();drift()}return f};
  /* 다음 그림이 준비될 때까지는 지금 글을 그대로 둔다. 오래 걸리면 아래에 얇은 줄을 보이고, 끝내 못 받으면 떠나지 않는다 */
  const late=setTimeout(()=>R.dataset.wait='',400),pic=await Promise.race([grab(end),wait(12e3).then(()=>null)]);if(pic&&c)await ready(vid(...c),6000,4);clearTimeout(late);delete R.dataset.wait;if(intro){intro.updatePlaybackRate(5);await intro.finished.catch(()=>{})}if(!pic){nm&&nm.kill();return stay()}
  const go2=c&&c[0].includes('_go'),ride=c&&c[0].startsWith('ride_'),leg=c&&c[0].includes('_leg')||go2||ride,go_=()=>!by||calm?null:far_?(drive={d:by,rv:0,boost:0,to:0,ms:820,back:false}):engine(by,leg?2300:820);R.dataset.moving='';hot(null);
  let v=null,done=false,D=go_();
  if(hop&&c){still0();if(a.inst)done=!!(v=await run(c[0],c[1],1.5,end,tick,D,true));
    else if(await run(c[0],c[1],1.5,url(b.stop),u=>step(u*.6),D)){at={stop:b.stop};R.dataset.view='bld';focus();const o=slit(b.inst);done=await pass(end,{kind:'dive',box:o,ms:850,tick:u=>tick(.6+u*.4)});at=a}}
  else if(c)done=!!(v=await run(c[0],c[1],go2||ride?1:leg?c[1]&&BACK[c[0]]||1.1:1.3,end,tick,D));
  if(!done){still0();if(D&&c)D=again(D);const same=a.stop===b.stop,near=Math.abs(idx(a)-idx(b))===1,into=!a.inst&&b.inst&&(same||!near),out=a.inst&&!b.inst&&same;let o;
    if(out){at={stop:b.stop};R.dataset.view='bld';focus();o=slit(a.inst);at=a;R.dataset.view='lab'}
    if(far_)trace(1500,me);
    if(far_&&await warp($('#still img:last-child'),pic,{ms:1500,look,dir:b.stop==='K'?1:-1,mid:()=>{unloop();show('#still',end,.01)}}))await show('#still',end,.01);
    else{if(far_&&D)D=again(D);const r=await pass(end,{...(into?{kind:'dive',box:slit(b.inst),ms:1150}:out?{kind:'dive',back:true,box:o,ms:1000}:a.inst&&b.inst&&a.inst!==b.inst&&!B[b.stop].one?{kind:'ride',floor:b.stop,dir:idx(b)<idx(a)?-1:1,ms:1650}:{kind:a.inst&&b.inst?'rise':'glide',dir:idx(b)<idx(a)?-1:1,ms:950}),D,tick});if(r==='undo'){nm&&nm.kill();return stay()}if(!r){unloop();await show('#still',end,.3)}}}
  if(D&&D.back&&!pend)pend={b:a,push:true};                                                  // 영상 도중에 거꾸로 굴렸으면 닿자마자 되돌아간다
  at=b;entry=entryOf(a,b);drfT=0;if(nm)nm.show();view(!!nm);drop(v);if(nm)nm.land();arrive=performance.now();if(skip)await Promise.race([new Promise(r=>addEventListener('popstate',r,{once:true})),wait(400)]);if(me.push)log((history.state||{}).over?'replaceState':'pushState',null,at);
  const f=free_();if(f)return f;
  lost=false;if(had&&(at.stop==='home'||!document.activeElement.closest('footer'))){const t=at.stop==='home'?$('#dir .b'):[...document.querySelectorAll('#way .item.on,#index .on')].find(x=>x.offsetWidth);t&&t.focus({preventScroll:true})}      // 자판으로 옮겨 왔으면 초점도 데려온다
  warm();idle();drift()}

/* ---------- 기관이 바뀌는 순간의 이름표 ----------
   옮겨 가는 동안 새 기관의 이름을 크게 보이고, 층 눈금의 밝은 토막이 그 기관의 층으로 옮겨 간다. 닿으면 이름이 줄어들어 왼쪽 아래 글자리에 앉는다 */
let SIGN=null;const unsign=()=>{if(SIGN){SIGN.kill();SIGN=null}};
function sign(a,b){
  const k=b.inst;if(!k||k===instOf(a))return null;
  const q=S.inst[k],dir=idx(b)<idx(a)?-1:1,lo=x=>/지하|G/.test(x.ft||'')?0:x.fl[0],name=el('b',{},q.ko),L=B[b.stop].one?[]:insts(b.stop).map(x=>x[1]),x=el('div',{id:'sign','aria-hidden':'true',css:{'--c':COL[q.b],'--n':[...q.ko].length,'--d':dir}});let car=null,F=null,n=1,top=1;
  if(L.length>1){top=Math.max(...L.map(v=>v.fl[1]));const base=Math.min(...L.map(lo));n=top-base+1;const g=el('div',{className:'lad'});for(let f=0;f<n;f++)g.append(el('i',{css:{top:(f+.5)/n*100+'%'}}));car=el('u',{});g.append(car);x.append(g);const R_=v=>[top-v.fl[1],v.fl[1]-lo(v)+1],w=a.stop===b.stop&&a.inst?S.inst[a.inst]:null,z=R_(q);F=[w?R_(w):[z[0]+z[1]/2,0],z]}
  x.append(el('div',{className:'t'},el('p',{},floor(q)),el('strong',{},name)));document.body.append(x);
  const step=u=>{if(u>.2)me.show();if(car){const e=ST(.08,.8,u),[p,r]=F;car.style.top=(p[0]+(r[0]-p[0])*e)/n*100+'%';car.style.height=(p[1]+(r[1]-p[1])*e)/n*100+'%'}};
  let t0=0,dead=false;const me={step,show(){if(t0||dead)return;t0=performance.now();x.getBoundingClientRect();x.classList.add('in')},
    kill(){if(dead)return;dead=true;const w=$('#copy .who');if(w)w.style.opacity='';x.classList.add('gone');setTimeout(()=>x.remove(),260)},
    async land(){step(1);await wait(Math.max(260,1150-(performance.now()-t0)));if(dead)return;const w=$('#copy .who b'),c=$('#copy');if(!w)return me.kill();
      const r0=name.getBoundingClientRect(),r1=w.getBoundingClientRect(),m=new DOMMatrix(getComputedStyle(c).transform),f=parseFloat(getComputedStyle(w).fontSize)/parseFloat(getComputedStyle(name).fontSize);
      x.classList.add('land');const g=name.animate({transform:['none',`translate(${r1.left-m.e-r0.left}px,${(r1.top+r1.bottom)/2-m.f-(r0.top+r0.bottom)/2}px) scale(${f})`]},{duration:680,easing:'cubic-bezier(.62,.02,.16,1)',fill:'forwards'});await g.finished.catch(()=>{});if(dead)return;
      dead=true;w.parentNode.style.opacity='';x.remove();if(SIGN===me)SIGN=null}};
  step(0);return SIGN=me}

/* ---------- 길 ----------
   단지 전체에서 마지막 방까지 한 줄이다. 건물을 보고, 맨 위층 기관으로 들어가, 방을 하나씩 지나 아래층까지 내려온 뒤, 나와서 옆 건물로 간다.
   스크롤은 이 줄 위에서 한 칸 앞뒤로 움직일 뿐이라 올라가는 길이 내려온 길과 늘 같다. 양 끝에서는 멈춘다.
   새 기관은 B, COL, OUTER 에 넣으면 길과 메뉴에 저절로 들어간다 */
const TOWN=NAV.map(s=>({id:s,n:NAME[s]||s+'동',stops:s==='B'&&OUTER.includes('K')?['B','K']:s==='city'?['city',...OUTER.filter(b=>b!=='K')]:[s]}));
const live=s=>insts(s).filter(([,q])=>q.ready&&q.labs),townOf=s=>TOWN.find(t=>t.stops.includes(s));
const LINE=TOWN.flatMap(t=>t.stops.flatMap(s=>[{stop:s},...live(s).flatMap(([k,q])=>q.labs.map((_,lab)=>({stop:s,inst:k,lab})))])),NO=new Map(LINE.map((s,i)=>[key(s),i])),idx=s=>NO.get(key(s));
const toward=(d,a=at)=>LINE[idx(a)+d]||null,from=()=>busy?(pend?pend.b:goal):at;
function next(d,by){const b=toward(d,from());if(b)return go(b,true,by);if(!busy&&!calm)$('#stage').animate({translate:['0 0',`0 ${-d*14}px`,'0 0']},{duration:420,easing:'cubic-bezier(.3,.7,.3,1)'})}
/* PageDown, PageUp: 방을 건너뛰고 건물만 */
function page(d){const a=from(),F=LINE.filter(s=>!s.inst),i=F.findIndex(s=>s.stop===a.stop),b=d>0?F[i+1]:a.inst?F[i]:F[i-1];if(b)go(b)}
const nameOf=b=>b.inst?labName(S.inst[b.inst].labs[b.lab]):b.stop==='home'?'단지 전체':b.stop==='city'?'반곡동 전경':B[b.stop].n;

/* ---------- 메뉴 ----------
   오른쪽 아래 한 덩어리. 세로 줄은 지금 있는 기관의 방과 그 앞뒤, 가로 줄은 건물이다.
   앞뒤 곳에는 '올리면', '내리면'을 붙이고, 움직이는 동안 흰 금이 굴린 만큼 따라간다 */
const NARROW=matchMedia('(max-width:820px),(orientation:portrait)');
/* 줄의 끝에 놓인 곳이 지금 있는 곳과 어떤 사이인지 */
function where(b,a){
  if(!b.inst)return b.stop==='home'?'':b.stop==='city'?(a.stop==='D'?'단지 밖으로':''):b.stop===a.stop?'건물 밖으로':b.stop==='K'?'별관으로':B[b.stop].one?'다음 기관':a.stop==='home'?'첫 건물':a.stop==='K'?'별관 밖으로':'옆 건물';
  if(b.stop!==a.stop)return(b.stop==='K'?'별관 ':B[b.stop].one?'':b.stop+'동 ')+S.inst[b.inst].ko;
  return a.inst?(idx(b)>idx(a)?'아래층 ':'위층 ')+S.inst[b.inst].ko:'안으로'}
/* 지금 있는 곳이 든 토막: 한 기관의 방들. 한 기관이 쓰는 건물은 건물 앞까지 한 토막이다 */
function part(s){let a=idx(s),b=a;const one=B[s.stop]&&B[s.stop].one,same=x=>x&&(one?x.stop===s.stop:!!s.inst&&x.inst===s.inst);while(same(LINE[a-1]))a--;while(same(LINE[b+1]))b++;return[a,b]}
let PART='';
function rails(){const w=$('#way'),i=idx(at),[a,b]=part(at);
  if(PART!==a+'-'+b){PART=a+'-'+b;const L=[];
    for(let j=Math.max(0,a-1);j<=Math.min(LINE.length-1,b+1);j++){const s=LINE[j],out=j<a||j>b,q=out?where(s,at):'',n=out&&s.inst&&!at.inst&&s.stop===at.stop?S.inst[s.inst].ko:nameOf(s);
      L.push(el('button',{type:'button',className:'item'+(out?' out':''),'data-i':j,'data-n':(q?q+' ':'')+n,on:{click:()=>go(LINE[j]),pointerenter:()=>hot(!at.inst&&s.inst&&s.stop===at.stop?s.inst:null),pointerleave:()=>hot(null)}},el('em',{}),...(q?[el('span',{},q)]:[]),el('b',{},n)))}
    if(b===LINE.length-1)L.push(el('button',{type:'button',className:'item out fin','data-n':'여기가 끝입니다. 처음으로',on:{click:()=>go({stop:'home'})}},el('span',{},'여기가 끝입니다'),el('b',{},'처음으로')));
    w.replaceChildren(el('i',{className:'mk'}),...(b>a?[el('div',{className:'seg','aria-hidden':'true'},...LINE.slice(a,b+1).map((_,j)=>el('i',{'data-i':a+j})))]:[]),...L);if(!calm)w.animate({opacity:[0,1]},{duration:320})}
  w.classList.remove('gone');document.querySelectorAll('#way .to,#index .to').forEach(e=>e.classList.remove('to'));
  w.querySelectorAll('.seg i').forEach(e=>e.classList.toggle('on',+e.dataset.i===i));
  w.querySelectorAll('.item').forEach(e=>{const d='i'in e.dataset?+e.dataset.i-i:9,t=NARROW.matches?['이전','다음']:['올리면','내리면'];e.classList.toggle('on',!d);e.classList.toggle('prev',d===-1);e.classList.toggle('next',d===1);d?e.removeAttribute('aria-current'):e.setAttribute('aria-current','true');
    e.setAttribute('aria-label',(d===-1?'스크롤을 올리면 ':d===1?'스크롤을 내리면 ':'')+e.dataset.n);const m=e.querySelector('em');m&&m.replaceChildren(...(Math.abs(d)===1?[t[d>0?1:0],el('i',{})]:[]))});
  const z=w.querySelector('.fin');z&&z.classList.toggle('now',i===LINE.length-1);
  const T=townOf(at.stop).id;document.querySelectorAll('#index button').forEach(e=>{const on=e.dataset.t===T;e.classList.toggle('on',on);on?e.setAttribute('aria-current','true'):e.removeAttribute('aria-current')});
  const n=toward(1);if(n&&n.inst&&!at.inst){const e=$(`#lift button[data-k="${n.inst}"]`);e&&e.classList.add('nxt')}
  trip=null;mark('#way',spot($('#way .item.on')));mark('#index',spot($('#index .on')))}
/* 금의 자리: 세로 줄은 [위, 높이], 가로 줄은 [왼쪽, 폭] */
const spot=e=>e&&(e.closest('#way')?[e.offsetTop+6,e.offsetHeight-12]:[e.offsetLeft+12,e.offsetWidth-24]);
function mark(q,p){const m=$(q+' .mk');if(!m||!p)return;const h=q==='#index';m.style.transform=h?`translateX(${p[0]}px)`:`translateY(${p[0]}px)`;m.style[h?'width':'height']=p[1]+'px'}
let trip=null;
/* 갈 곳을 메뉴에 먼저 표시한다 */
function aim(b){const w=$('#way'),x=$('#index'),i=w.querySelector(`.item[data-i="${idx(b)}"]`),t=x.querySelector(`[data-t="${townOf(b.stop).id}"]`);document.querySelectorAll('#way .to,#index .to').forEach(e=>e.classList.remove('to'));i&&i.classList.add('to');t.classList.add('to');return[i,t]}
function plan(a,b){const[i,t]=aim(b),me=$('#way .item.on'),T=$('#index .on');$('#way').classList.toggle('gone',!i);trip={v:i&&me?[spot(me),spot(i)]:null,h:T&&T!==t?[spot(T),spot(t)]:null}}
function step(u){if(!trip)return;const f=([p,q])=>p.map((v,i)=>v+(q[i]-v)*u);trip.v&&mark('#way',f(trip.v));trip.h&&mark('#index',f(trip.h))}
function trace(ms,me){const t0=performance.now();(function f(){if(cur!==me||!busy)return;const u=Math.min(1,(performance.now()-t0)/ms);step(CURVE(u));u<1&&requestAnimationFrame(f)})()}

/* 건물 이름에 마우스를 올리거나 손가락으로 누르면 그 건물의 기관과 방이 모두 나온다 */
let OPEN=null,src=null,mt=0,mute=null,finger=false,kbd=false,slid=false,lx=null,ly=0;
addEventListener('pointermove',e=>{slid=lx!==null&&(e.clientX!==lx||e.clientY!==ly);lx=e.clientX;ly=e.clientY},true);
function menu(id,at_,kb){if(busy)return;const p=$('#pop'),t=TOWN.find(q=>q.id===id),here=key(at);clearTimeout(mt);if(finger)hold();OPEN=id;src=at_;R.dataset.open='';
  const to=(b,cls,...x)=>{const on=key(b)===here&&!(cls==='ins'&&b.inst);return el('button',{type:'button',className:cls+(on?' on':''),...(on?{'aria-current':'true'}:{}),on:{click:()=>on?away():go(b)}},...x)};
  const L=t.stops.filter(s=>B[s]).flatMap(s=>live(s).map(([k,q])=>el('section',{css:{'--c':COL[q.b]}},to(B[s].one?{stop:s}:{stop:s,inst:k,lab:0},'ins',el('b',{},q.ko),el('span',{},s==='K'?'별관':B[s].one?'':ft(q))),...q.labs.map((l,lab)=>to({stop:s,inst:k,lab},'rm',labName(l))))));
  p.classList.toggle('two',L.length>3);p.replaceChildren(to({stop:t.stops[0]},'top',el('b',{},id==='city'?'반곡동 전경':t.n+' 전경'),el('span',{},B[id]?B[id].sub:'단지 밖 기관')),el('div',{},...L));p.hidden=false;p.scrollTop=0;
  const r=at_.getBoundingClientRect(),pad=parseFloat(getComputedStyle($('#brand')).left)||18,up=NARROW.matches&&!at_.closest('#index')?10:Math.max(10,innerHeight-r.top+(NARROW.matches?6:0));p.style.maxHeight=innerHeight-up-(NARROW.matches?60:12)+'px';p.style.bottom=up+'px';
  if(NARROW.matches)p.style.left='';else{const w=p.offsetWidth;p.style.left=Math.max(pad-8,Math.min(innerWidth-pad+8-w,(r.left+r.right)/2-w/2))+'px'}
  document.querySelectorAll('[aria-controls=pop]').forEach(e=>e.setAttribute('aria-expanded',e===at_));{const o=p.querySelector('.rm.on,.ins.on');if(o)p.scrollTop=o.offsetTop-p.clientHeight/2}
  if(kb)(p.querySelector('.on')||p.querySelector('button')).focus()}
/* 접기. away 는 사람이 닫을 때: 휴대폰에서 뒤로 가기용으로 넣어 둔 기록도 함께 되돌린다 */
function fold(back){tfold();clearTimeout(mt);if(!OPEN)return false;OPEN=null;delete R.dataset.open;$('#pop').hidden=true;document.querySelectorAll('[aria-controls=pop]').forEach(e=>e.setAttribute('aria-expanded','false'));if(back===true&&src&&src.isConnected)src.focus({preventScroll:true});return true}
const away=back=>{if(fold(back))free()};
/* 조직 창과 휴대폰 목록은 뒤로 가기로도 닫힌다 */
let skip=false;const log=(how,st,s)=>{try{history[how](st,'','#'+key(s))}catch{}},      // 짧은 사이 너무 많이 남기면 브라우저가 막는다. 이동은 이어 간다
  hold=()=>{if(skip)addEventListener('popstate',()=>(OPEN||'sheet'in R.dataset)&&hold(),{once:true});else if(!(history.state||{}).over)log('pushState',{over:1},at)},free=()=>{if((history.state||{}).over){skip=true;history.back()}};
/* 마우스와 자판은 다르다: 마우스는 올리면 펼치고 누르면 그 건물로, 손가락과 자판은 누르면 펼친다 */
function press(e,id){const t=e.currentTarget;if(id==='home')return go({stop:'home'});if(finger||!e.detail)return OPEN===id?away(true):menu(id,t,!e.detail);mute=t;fold();go({stop:TOWN.find(q=>q.id===id).stops[0]})}
const leave=e=>{if(e.pointerType!=='mouse')return;clearTimeout(mt);mt=setTimeout(fold,260)};

const enter=k=>S.inst[k].ready&&go({stop:S.inst[k].b,inst:k,lab:0}),scene=s=>s.inst?'lab':s.stop==='home'?'home':s.stop==='city'?'city':'bld';
/* 곧 갈 만한 곳을 미리 받아 둔다 */
/* 급한 것부터 하나씩: 지금 방의 동작 → 다음 곳(그림, 가는 영상, 그 방의 동작) → 이전 곳 → 그다음 곳 → 고를 만한 곳의 그림. 한꺼번에 부르면 회선을 나눠 써서 정작 바로 볼 것이 늦는다 */
let wq=0;async function warm(){const me=++wq,a=at,go_on=()=>me===wq&&!busy,V=[],pic=n=>()=>grab(url(n)),mov=(n,r)=>()=>{const v=vid(n,r);return ready(v,25e3,4)};
  const loop=b=>b&&has('clips',loopOf(b))&&!calm&&V.push(mov(loopOf(b),false)),way=(p,q)=>{if(!q)return;V.push(pic(stillTo(p,q)));if(calm)return;const c=wayOf(p,q);if(c)V.push(mov(...c));if(hopOf(p,q)&&q.inst&&c)V.push(pic(q.stop))};
  const n=toward(1),b=toward(-1),n2=n&&LINE[idx(n)+1];loop(a);way(a,n);loop(n);way(a,b);if(!LITE&&n2){way(n,n2);loop(n2)}
  const L=a.stop==='home'?(LITE?[]:Object.keys(S.inst).filter(k=>S.inst[k].ready).map(k=>({stop:S.inst[k].b,inst:k,lab:0}))):a.inst?(LITE?[]:S.inst[a.inst].labs.map((_,lab)=>({...a,lab}))):live(a.stop).slice(0,LITE?1:9).map(([k])=>({stop:a.stop,inst:k,lab:0}));
  for(const f of V){if(!go_on())return;await f()}
  for(let i=0;i<L.length;i+=4){if(!go_on())return;await Promise.all(L.slice(i,i+4).filter(q=>has('stills',stillOf(q))).map(q=>grab(url(stillTo(a,q)))))}}

/* ---------- 화면 ---------- */
const box=()=>{const w=innerWidth,h=innerHeight,W=Math.max(w,h*16/9),H=Math.max(h,w*9/16),fx=parseFloat(R.style.getPropertyValue('--fx'))||0;return{x:(w-W)/2+fx,y:(h-H)/2,W,H}};
const px=p=>{const b=box();return[b.x+p[0]*b.W,b.y+p[1]*b.H]};
/* 무대를 화면에 꼭 맞게, 정수 화소로 놓는다. 1920 화면에서는 그림과 영상의 화소가 화면 화소와 하나씩 맞아 가장 또렷하다 */
function fit(){const w=innerWidth,h=innerHeight,W=2*Math.ceil(Math.max(w,h*16/9)/2),H=2*Math.ceil(Math.max(h,w*9/16)/2),t=$('#stage').style;t.width=W+'px';t.height=H+'px';t.left=Math.round((w-W)/2)+'px';t.top=Math.round((h-H)/2)+'px'}
function focus(){fit();const w=innerWidth,W=Math.max(w,innerHeight*16/9),room=(W-w)/2,f=at.inst?0:at.stop==='home'?(innerWidth<innerHeight?-.21:0):(B[at.stop]||{}).fx||0;R.style.setProperty('--fx',Math.round(Math.max(-room,Math.min(room,f*W)))+'px')}
const rise=(L,d=0)=>!calm&&[...L].forEach((e,i)=>e.animate({opacity:[0,1],transform:['translateY(22px)','none'],clipPath:['inset(0 0 100% 0)','inset(-10% -20% -20% -5%)']},{duration:560,delay:d+i*45,easing:'cubic-bezier(.16,.84,.24,1)',fill:'backwards'}));
/* 왼쪽 위 이름: 단지 안의 기관은 열쇠 로고와 기관 로고, 단지 밖의 기관은 자기 로고만, 그 밖에는 단지 이름 */
let BR='';function brand(){const k=instOf(at),L=k&&(window.LOGO||{})[k],out=!!(B[at.stop]||{}).one,id=L?k:'';if(id===BR)return;BR=id;const b=$('#brand');b.classList.toggle('own',!!L&&out);b.setAttribute('aria-label',(L?S.inst[k].ko+'. ':'')+'세종국책연구단지 전체 보기');
  const n=L?el('span',{className:'nm lg',css:{'--w':L.w+'px','--h':L.h+'px'}}):el('span',{className:'nm'},'세종국책연구단지');if(L)n.innerHTML=L.s;b.querySelector('.nm').replaceWith(n);if(!calm)b.animate({opacity:[0,1]},{duration:420})}
function view(landing){
  R.dataset.view=scene(at);focus();brand();
  const c=$('#copy');c.replaceChildren();document.title=(at.inst?[S.inst[at.inst].labs[at.lab],S.inst[at.inst]].map((x,i)=>i?x.ko:labName(x)).join(', ')+' | ':at.stop==='home'?'':nameOf(at)+' | ')+'세종국책연구단지';
  if(at.inst){const q=S.inst[at.inst],l=q.labs[at.lab],N=l.names&&l.names.length?l.names:[l.name||q.ko];R.style.setProperty('--c',COL[q.b]);
    c.append(el('p',{className:'who inst',...(landing?{css:{opacity:0}}:{})},el('b',{},q.ko),el('span',{},floor(q))),el('h2',{className:N.length>1?'multi':''},...N.map(n=>el('span',{},n))));
    if(l.short||l.desc)c.append(el('p',{},l.short||l.desc));if((ORG[at.inst]||{}).note)c.append(el('p',{className:'note'},ORG[at.inst].note));const P=pubs(at.inst,at.lab);if(P.length)c.append(el('ul',{className:'pubs','aria-label':'최근 연구'},...P.slice(0,2).map(p=>el('li',{},el('a',{href:p.u,target:'_blank',rel:'noopener noreferrer',title:p.w||p.t},p.ko||p.t),el('span',{},p.s?'진행 과제':(p.o?'':'기관 자료 ')+p.y.slice(0,4))))));
    if(ORG[at.inst])c.append(el('button',{type:'button',className:'org',on:{click:e=>sheet(at.inst,e.currentTarget)}},P.length?'이 기관의 조직과 최근 연구':'이 기관의 조직과 연구'))}
  else if(at.stop==='city')c.append(el('h2',{},'반곡동'),el('p',{},OUTER.length?'단지 밖에도 연구기관이 이어집니다. 연구원 이름을 누르면 그 기관으로 갑니다.':'단지 밖에도 연구기관이 이어집니다. 다른 기관도 차례로 문을 엽니다.'));
  else if(B[at.stop]&&B[at.stop].one){const k=B[at.stop].one;c.append(el('p',{className:'who'},at.stop==='K'?'한국환경연구원 별관':'반곡동'),el('h2',{},B[at.stop].n),el('p',{className:'sub'},S.inst[k].tag||''));if(ORG[k])c.append(el('button',{type:'button',className:'org',on:{click:e=>sheet(k,e.currentTarget)}},'이 기관의 조직과 연구'))}
  else if(at.stop!=='home')c.append(el('h2',{},B[at.stop].n),el('p',{className:'sub'},`${B[at.stop].sub}. ${B[at.stop].p}`));
  rise([...c.children].filter(e=>!(landing&&e.classList.contains('who'))),40);if(at.stop==='home')rise($('#dir').children,120);overlay();rails()}
function overlay(){
  const o=$('#over'),l=$('#lift'),p=$('#pins');o.replaceChildren();l.replaceChildren();p.replaceChildren();if(at.inst)return;
  if(at.stop==='home'){for(const b in S.home){const[x,y]=px(S.home[b]);if(x<30||x>innerWidth-30||y>$('#dir').getBoundingClientRect().top-6)continue;p.append(el('button',{type:'button',css:{left:x+'px',top:y+'px'},on:{click:()=>go({stop:b})}},el('b',{},b+'동')))}return}
  if(at.stop==='city'&&innerWidth<=820){OUTER.filter(x=>x!=='K').forEach(b=>l.append(el('button',{type:'button',css:{'--c':COL[b]},on:{click:()=>go({stop:b})}},el('b',{},B[b].n))));return}      // 좁은 화면에서는 지도 이름표 대신 목록
  if(at.stop==='city'){const Q=S.city.filter(c=>c.p).map(c=>{const[x,y]=px(c.p),me=c.id==='SNRC'||OUTER.includes(c.id);return{c,x,y,me,t:me?'':c.status==='reserved'?'2029년 준공 예정':['KRIHS','KIPF','KLRI','KDI','EPIS'].includes(c.id)?'준비 중':''}}).filter(c=>c.x>40&&c.x<innerWidth-40).sort((a,b)=>b.y-a.y),done=[];
    Q.forEach(({c,x,y,me,t})=>{const e=el(me?'button':'div',{className:me?'':'quiet',css:{left:x+'px',top:y+'px','--h':'26px'},...(me?{type:'button',on:{click:()=>go({stop:c.id==='SNRC'?'home':c.id})}}:{})},el('b',{},c.name.split('·')[0].replace('세종국책연구단지 제2','제2'),t?el('span',{},t):''));p.append(e);
      const w=e.offsetWidth/2+6,h=e.firstChild.offsetHeight+6;let k=26,hit=1;while(hit&&k<420){const bt=y-k,tp=bt-h;hit=done.find(d=>x-w<d.r&&x+w>d.l&&tp<d.b&&bt>d.t);if(hit)k=y-hit.t+4}
      e.style.setProperty('--h',k+'px');done.push({l:x-w,r:x+w,t:y-k-h,b:y-k})});return}
  if(B[at.stop].one){if(!NARROW.matches)return;const k=B[at.stop].one,q=S.inst[k];                 // 한 기관이 쓰는 건물: 방은 메뉴의 세로 줄에 있다. 좁은 화면에서만 따로 늘어놓는다
    (q.labs||[]).forEach((x,i)=>l.append(el('button',{type:'button',className:'room',css:{'--c':COL[q.b]},on:{click:()=>go({stop:at.stop,inst:k,lab:i})}},el('b',{},labName(x)))));return}
  const L=insts(at.stop).filter(([,q])=>q.quads.length);if(!L.length)return;
  const P=q=>q.map(v=>`${(v[0]*1600).toFixed(1)},${(v[1]*900).toFixed(1)}`).join(' ');
  const D=svg('defs');o.append(D);
  L.forEach(([k,q])=>{
    const m=svg('mask',{id:'m'+k,maskUnits:'userSpaceOnUse',x:-40,y:-40,width:1680,height:980}),c=svg('clipPath',{id:'c'+k});m.append(svg('rect',{x:-40,y:-40,width:1680,height:980,fill:'#fff'}));
    q.quads.forEach(v=>{m.append(svg('polygon',{points:P(v),fill:'#000'}));c.append(svg('polygon',{points:P(v)}))});D.append(m,c);
    o.append(svg('rect',{class:'dim','data-k':k,x:-40,y:-40,width:1680,height:980,mask:`url(#m${k})`}));
    const g=svg('g',{class:'band','data-k':k,style:`--c:${COL[q.b]}`});g.append(svg('rect',{class:'fill',width:1600,height:900,'clip-path':`url(#c${k})`}));
    q.lines.forEach(r=>r.forEach(v=>g.append(svg('polyline',{class:'ln',points:P(v)}))));o.append(g)});
  L.forEach(([k,q])=>{const h=svg('g',{class:'hit'});q.quads.forEach(v=>h.append(svg('polygon',{points:P(v)})));h.addEventListener('pointerenter',()=>hot(k));h.addEventListener('pointerleave',()=>hot(null));h.addEventListener('click',()=>enter(k));o.append(h)});
  const PD=parseFloat(getComputedStyle($('#brand')).left)||24,X=innerWidth-PD-Math.min(250,innerWidth*.24),H=innerHeight;let py=-1e9;
  L.forEach(([k,q],i)=>{const r=Math.max(...q.hull.map(v=>v[0])),e=q.hull.filter(v=>v[0]>r-.06),m=[Math.max(...e.map(v=>v[0])),(Math.min(...e.map(v=>v[1]))+Math.max(...e.map(v=>v[1])))/2],[x,y]=px(m),Y=H<=480?50+i*54:Math.max(Math.min(y,H*.6),py+84,H*.2);py=Y;
    const dx=X-x,dy=Y-y;if(dx>10)l.append(el('div',{className:'lead','data-k':k,css:{'--c':COL[q.b],left:x+'px',top:y+'px',width:Math.hypot(dx,dy)+'px',transform:`rotate(${Math.atan2(dy,dx)}rad)`}}));
    l.append(el('button',{type:'button','data-k':k,disabled:!q.ready,css:{'--c':COL[q.b],left:X+'px',top:Y+'px'},on:{pointerenter:()=>hot(k),pointerleave:()=>hot(null),focus:()=>hot(k),blur:()=>hot(null),click:()=>enter(k)}},el('b',{},q.ko),el('span',{},[ft(q),q.ready?'':'준비 중'].filter(Boolean).join(', '))))})}
function hot(k){for(const b of['#over','#lift']){$(b).classList.toggle('hot',!!k);document.querySelectorAll(b+' [data-k]').forEach(e=>{const on=e.dataset.k===k;e.classList.toggle('on',on);if(e.classList.contains('dim'))e.style.opacity=k?(on?'':0):''})}}

/* 첫 화면의 기관 목록 */
const far=b=>el('button',{type:'button',className:'far',on:{click:()=>go({stop:b})}},B[b].n,...(b==='K'?[el('small',{},'별관')]:[]));
const links=b=>b==='city'?OUTER.filter(x=>x!=='K').map(far):[...insts(b).map(([k,q])=>el('button',{type:'button',disabled:!q.ready,on:{click:()=>enter(k)}},q.ko)),...(b==='B'&&OUTER.includes('K')?[far('K')]:[])];
function build_nav(){const pop={'aria-haspopup':'true','aria-expanded':'false','aria-controls':'pop'};
  ['A','B','C','D'].forEach(b=>$('#dir').append(el('div',{css:{'--c':COL[b]}},el('button',{type:'button',className:'b',...pop,on:{click:e=>press(e,b)}},b+'동',...(b==='A'?[el('span',{className:'sign'},NARROW.matches?'다음':'내리면 여기로',el('i',{}))]:[])),...links(b))));
  if(OUTER.some(x=>x!=='K'))$('#dir').append(el('div',{className:'outer',css:{'--c':'rgba(255,255,255,.4)'}},el('button',{type:'button',className:'b',...pop,on:{click:e=>press(e,'city')}},'반곡동'),...links('city')));
  $('#index').append(el('i',{className:'mk'}),...TOWN.map(t=>el('button',{type:'button','data-t':t.id,...(t.id==='home'?{}:pop),on:{click:e=>press(e,t.id),
    /* 마우스가 실제로 움직여 올라왔을 때만 펼친다. 화면이 바뀌어 저절로 밑에 놓인 것은 치지 않는다 */
    pointermove:e=>{if(e.pointerType!=='mouse'||!slid||mute===e.currentTarget||OPEN===t.id)return;const b=e.currentTarget;clearTimeout(mt);if(t.id==='home'){mt=setTimeout(fold,160);return}mt=setTimeout(()=>menu(t.id,b),OPEN?170:110)},pointerleave:e=>{mute=null;leave(e)}}},t.n)));
  const p=$('#pop');p.addEventListener('pointerenter',()=>clearTimeout(mt));p.addEventListener('pointerleave',leave);p.addEventListener('focusout',e=>{if(e.relatedTarget&&!e.relatedTarget.closest('#pop,[aria-controls=pop]'))away()})}

/* ---------- 조직 보기: 공식 조직도에서 확인한 이름만 ---------- */
let back=null;
function sheet(k,from){const o=ORG[k],d=$('#sheet'),q=S.inst[k];if(!o)return;back=from||null;const now=new Set(at.inst===k?(q.labs[at.lab].names||[]):[]);
  const U=o.units.map(u=>el('li',{className:now.has(u.n)||u.s.some(n=>now.has(n))?'now':''},el('h3',{},u.n,...(u.off?[el('em',{},u.off)]:[])),...(u.d?[el('p',{},u.d)]:[]),...(u.s.length?[el('p',{className:'subs'},...u.s.map(n=>el('span',{className:now.has(n)?'now':''},n)))]:[])));
  d.replaceChildren(el('div',{className:'top'},el('h2',{id:'sheet-t'},o.ko),el('button',{type:'button',className:'x','aria-label':'닫기',on:{click:shut}},'닫기')),el('p',{className:'mission'},o.mission),
    ...(at.inst===k?[[(q.labs[at.lab].tab?'이 방 부서들':labName(q.labs[at.lab]))+'의 연구',r=>r.o],['함께 볼 기관 자료',r=>!r.o]].flatMap(([t,f])=>{const L=pubs(k,at.lab).filter(f);return L.length?[el('h4',{},t),el('ul',{className:'reports'},...L.map(r=>el('li',{},el('a',{href:r.u,target:'_blank',rel:'noopener noreferrer'},r.t),...(r.w?[el('p',{},r.w)]:[]),el('span',{},[r.y,r.k].filter(Boolean).join(', ')))))]:[]}):[]),el('h4',{},o.head||'연구조직'),el('ul',{className:'units'},...U),el('h4',{},'기관의 최근 보고서'),el('ul',{className:'reports'},...o.reports.slice(0,6).map(r=>el('li',{},el('a',{href:r.u,target:'_blank',rel:'noopener noreferrer'},r.t),el('span',{},[r.y,r.o,r.soon].filter(Boolean).join(', '))))),
    el('p',{className:'src'},el('a',{href:o.url,target:'_blank',rel:'noopener noreferrer'},'공식 조직도'),` 기준, 2026년 12월 ${OUTER.includes(q.b)&&q.b!=='K'?30:29}일 확인. 발간물은 담당 부서 표기를 따랐고, 표기가 없으면 저자의 소속이나 부서의 업무를 보고 연결했습니다. 연구실의 모습과 위치는 창작입니다.`));
  d.style.setProperty('--c',COL[q.b]);hold();d.hidden=false;d.scrollTop=0;d.getBoundingClientRect();R.dataset.sheet='';d.querySelector('.x').focus({preventScroll:true})}
const shut=()=>{if(close()){free();return true}return false};
function close(){if(!('sheet'in R.dataset))return false;delete R.dataset.sheet;const d=$('#sheet');setTimeout(()=>{if(!('sheet'in R.dataset))d.hidden=true},420);back&&back.isConnected&&back.focus({preventScroll:true});back=null;return true}

/* ---------- 시간: 접속한 시각의 빛으로 보여 주고, 때가 되면 저절로 바뀐다 ---------- */
async function relight(l){if(busy||l===look)return;const T=Object.keys(LOOK),d=(T.indexOf(l)-T.indexOf(look)+4)%4,dir=d===3?-1:1,t=1.3,a=url(stillOf(at),l);look=l;
  await grab(a);if(look!==l)return;R.dataset.look=l;wish=null;clock();beam(t,dir);const lv=loopV;await Promise.all([lv?idle(t,dir).then(()=>show('#still',a,.01)):show('#still',a,t,dir)]);if(!lv){idle();drift()}warm()}
setInterval(()=>auto&&relight(lookAt(sun().now)),3e4);
/* 오른쪽 위 시간대: 아이콘 하나를 누르면 나머지 아이콘이 아래로 나온다. 지금 시각과 같은 것을 고르면 다시 시각을 따라가고, 다른 것을 고르면 이 탭을 닫을 때까지 남는다 */
const RAY=(r0,r1,A)=>A.map(a=>{const c=Math.cos(a*Math.PI/180),n=-Math.sin(a*Math.PI/180),f=v=>v.toFixed(1);return`M${f(12+c*r0)} ${f(CY+n*r0)}L${f(12+c*r1)} ${f(CY+n*r1)}`}).join('');let CY=12;
const ICON={day:'<circle cx="12" cy="12" r="4.2"/><path d="'+RAY(7.4,9.8,[0,45,90,135,180,225,270,315])+'"/>',night:'<path d="M19.6 14.4A8.2 8.2 0 1 1 9.6 4.4a6.6 6.6 0 0 0 10 10z"/>',
  dawn:(CY=16.5,'<path d="M7.6 16.5a4.4 4.4 0 0 1 8.8 0M2.8 16.5h2M19.2 16.5h2M5 20.6h14'+RAY(7.4,9.8,[40,90,140])+'"/>'),dusk:'<path d="M6.4 13.6a5.6 5.6 0 0 1 11.2 0M3 13.6h18M6.2 17.2h11.6M9.4 20.8h5.2"/>'};
const icon=l=>`<svg viewBox="0 0 24 24" aria-hidden="true">${ICON[l]}</svg>`;let wish=null;
async function choose(l){const now=lookAt(sun().now);auto=l===now;wish=l;try{auto?sessionStorage.removeItem('look'):sessionStorage.setItem('look',l)}catch{}tfold(true);clock();while(busy){await wait(80);if(wish!==l)return}if(wish===l)relight(l)}
function clock(){const b=$('#time>button'),v=wish||look;b.innerHTML=icon(v);b.setAttribute('aria-label',`시간대 바꾸기. 지금은 ${LOOK[v]}`)}
function tfold(back){const m=$('#time .list');if(!m||m.hidden)return false;m.hidden=true;const b=$('#time>button');b.setAttribute('aria-expanded','false');if(back===true)b.focus({preventScroll:true});return true}
function topen(kb){const m=$('#time .list'),v=wish||look;fold();m.replaceChildren(...Object.keys(LOOK).filter(l=>l!==v).map(l=>{const b=el('button',{type:'button',role:'menuitem',title:LOOK[l],'aria-label':LOOK[l],on:{click:()=>choose(l)}});b.innerHTML=icon(l);return b}));m.hidden=false;$('#time>button').setAttribute('aria-expanded','true');if(kb)m.firstChild.focus()}
{const t=$('#time');t.querySelector('button').addEventListener('click',e=>$('#time .list').hidden?topen(!e.detail):tfold());
  t.addEventListener('keydown',e=>{const m=$('#time .list');if(m.hidden)return;const L=[...m.children],i=L.indexOf(document.activeElement),d={ArrowDown:1,ArrowUp:-1,ArrowRight:1,ArrowLeft:-1}[e.key];if(e.key==='Escape')tfold(true);else if(d)L[(i+d+L.length)%L.length].focus();else if(e.key==='Tab'){tfold();return}else return;e.preventDefault();e.stopPropagation()});
  addEventListener('pointerdown',e=>{if(!e.target.closest('#time'))tfold()},true)}

/* ---------- 입력 ---------- */
addEventListener('pointerdown',e=>{finger=e.pointerType!=='mouse';kbd=false;if(OPEN&&!e.target.closest('#pop,[aria-controls=pop]'))away()},true);
/* 굴림 한 번에 한 칸. 도착한 뒤에도 이어지는 굴림은 점점 약해지면 관성으로 보아 버리고, 다시 세지거나 0.6초 넘게 같은 세기로 이어지면 다음 칸으로 받는다 */
let acc=0,wt=0,tail=false,m0=0,low=0,sg=0,op=0;
addEventListener('wheel',e=>{if(e.ctrlKey||e.target.closest('#pop,#time .list'))return;if('sheet'in R.dataset){if(!e.target.closest('#sheet'))e.preventDefault();return}e.preventDefault();
  const t=performance.now(),dy=e.deltaMode?e.deltaY*18:e.deltaY,m=Math.abs(dy),gap=t-wt;if(!m)return;wt=t;kbd=false;
  if(busy){tail=true;m0=op=0;sg=Math.sign(dy);steer(dy);return}
  if(e.timeStamp<arrive+120){if(!tail)sg=Math.sign(dy);tail=true;m0=op=0;return}
  if(tail){if(gap<240&&Math.sign(dy)!==sg){op+=m;if(op<=24)return;acc=op*Math.sign(dy)-dy}else if(gap<240){op=0;if(!m0)m0=low=m;low=Math.min(low,m);const s=t-arrive;if(!(s>160&&m>low*1.8+6||s>620&&m>=4&&m>=m0*.85))return;acc=0}else acc=0;tail=false}
  if(gap>260)acc=0;acc+=dy;if(Math.abs(acc)>24){const d=sg=Math.sign(acc);acc=op=0;tail=true;m0=0;next(d,d)}},{passive:false});
/* 손가락 하나로 밀 때만. 둘이면 확대라서 브라우저에 맡긴다 */
let ty=null;const zoomed=()=>window.visualViewport&&visualViewport.scale>1.05;
addEventListener('touchstart',e=>{ty=e.touches.length>1||zoomed()||e.target.closest('#sheet,#pop,#time .list')||'sheet'in R.dataset?null:{x:e.touches[0].clientX,y:e.touches[0].clientY,l:0,on:false}},{passive:true});
addEventListener('touchmove',e=>{if(e.touches.length>1)ty=null;if(!ty)return;const x=ty.x-e.touches[0].clientX,y=ty.y-e.touches[0].clientY,m=Math.abs(x)>Math.abs(y)?x:y;if(!ty.on&&!busy&&Math.abs(m)>12){ty.on=true;ty.l=m;next(Math.sign(m),Math.sign(m))}else if(!ty.on&&drive&&Math.abs(m)>12){ty.on=true;ty.l=0}if(ty.on&&drive){steer((m-ty.l)*2.2);ty.l=m}},{passive:true});addEventListener('touchend',()=>ty=null,{passive:true});
addEventListener('keydown',e=>{if(e.altKey||e.ctrlKey||e.metaKey)return;kbd=true;finger=false;
  if('sheet'in R.dataset){if(e.key==='Escape')shut();else if(e.key==='Tab'){const f=[...$('#sheet').querySelectorAll('button,a')],i=f.indexOf(document.activeElement);if(e.shiftKey&&i<=0){e.preventDefault();f[f.length-1].focus()}else if(!e.shiftKey&&i===f.length-1){e.preventDefault();f[0].focus()}}return}
  const d={ArrowDown:1,ArrowRight:1,ArrowUp:-1,ArrowLeft:-1}[e.key],P={PageDown:1,PageUp:-1}[e.key];
  if(OPEN&&e.key==='Escape')return away(true);
  if(OPEN&&d&&$('#pop').contains(document.activeElement)){e.preventDefault();const L=[...$('#pop').querySelectorAll('button')];(L[L.indexOf(document.activeElement)+d]||document.activeElement).focus();return}
  if(d||P){e.preventDefault();if(!(e.repeat&&busy))d?next(d):page(P)}
  else if(e.key==='Escape')go(at.inst?{stop:at.stop}:{stop:'home'});
  else if(e.code==='KeyT'){const T=Object.keys(LOOK);choose(T[(T.indexOf(wish||look)+1)%4])}});
let W0=innerWidth;addEventListener('resize',()=>{const t=innerWidth!==W0;W0=innerWidth;focus();if(!busy){if(!finger||t)away();overlay();rails()}});
const parse=()=>{const[s,k,l]=location.hash.slice(1).split('/');if(!ORDER.includes(s))return{stop:'home'};const q=S.inst[k];return q&&q.ready&&q.b===s?{stop:s,inst:k,lab:Math.min(q.labs.length-1,Math.max(0,(Math.trunc(l)||1)-1))}:{stop:s}};
addEventListener('popstate',()=>{if(skip){skip=false;return}close();fold();go(parse(),false)});$('#veil').addEventListener('click',shut);$('#brand').addEventListener('click',()=>go({stop:'home'}));

/* ---------- 시작 ---------- */
(async()=>{if((history.state||{}).over)history.replaceState(null,'');R.dataset.look=look;R.dataset.boot='';at=goal=parse();entry=entryOf({},at);cur={};busy=true;build_nav();clock();view();$('#load span').style.setProperty('--p','40%');
  await Promise.all([show('#still',url(stillTo({},at)),.01),Promise.race([document.fonts.load('640 20px Pretendard','세종').catch(()=>{}),wait(1500)])]);$('#load span').style.setProperty('--p','100%');await wait(80);
  const x=$('#still img:last-child'),p=pend;R.dataset.moving='';document.body.classList.add('ready');overlay();busy=false;pend=goal=null;
  if(!calm&&x)intro=x.animate({transform:['scale(1.09)','none'],filter:['brightness(.3)','none']},{duration:1700,easing:'cubic-bezier(.16,.84,.24,1)'});if(p)go(p.b,p.push);
  if(intro){await intro.finished.catch(()=>{});intro=null}delete R.dataset.boot;if(busy)return;delete R.dataset.moving;view();warm();idle();drift()})();
window.APP={go,LINE,key,toward,next,sheet,shut,menu,fold,get at(){return at},get busy(){return busy},relight,hot};
/* 주소에 ?stat 을 붙이면 화면과 영상이 초마다 몇 장 그려지고 몇 장을 버리는지 보인다 */
if(new URLSearchParams(location.search).has('stat')){const o=el('div',{css:{position:'fixed',top:'76px',right:'14px','z-index':9,font:'600 14px/1.5 Pretendard',color:'#fff',background:'rgba(8,11,16,.72)',padding:'6px 10px','border-radius':'4px','white-space':'pre'}});document.body.append(o);let n=0,t0=performance.now(),P=new Map();(function f(){n++;const t=performance.now();if(t-t0>1000){let a=0,b=0;document.querySelectorAll('#video .on').forEach(v=>{if(!v.getVideoPlaybackQuality)return;const q=v.getVideoPlaybackQuality(),p=P.get(v)||[0,0];a+=q.totalVideoFrames-p[0];b+=q.droppedVideoFrames-p[1];P.set(v,[q.totalVideoFrames,q.droppedVideoFrames])});o.textContent=`화면 ${Math.round(n*1000/(t-t0))}장/초\n영상 ${a}장/초, 버림 ${b}\n${innerWidth}x${innerHeight} 배율 ${devicePixelRatio} ${ext}`;n=0;t0=t}requestAnimationFrame(f)})()}
