/* 페이지의 시간을 멈추고 한 장씩 넘긴다. 타이머, rAF, CSS 전환, 영상이 모두 같은 시계를 따르므로 느린 컴퓨터에서도 끊김 없는 화면을 찍을 수 있다 */
(()=>{let now=0,id=1;const R=new Map(),T=new Map(),V=new Set(),S=new WeakMap(),VF=new WeakMap(),nap=window.setTimeout.bind(window);
performance.now=()=>now;
window.requestAnimationFrame=f=>{R.set(++id,f);return id};window.cancelAnimationFrame=i=>R.delete(i);
window.setTimeout=(f,ms=0,...a)=>{T.set(++id,{t:now+(+ms||0),f,a});return id};window.setInterval=(f,ms=0,...a)=>{T.set(++id,{t:now+(+ms||0),f,a,e:Math.max(1,+ms||0)});return id};window.clearTimeout=window.clearInterval=i=>{T.delete(i)};
const P=HTMLMediaElement.prototype,D=Object.getOwnPropertyDescriptor(P,'currentTime'),s=v=>{if(!S.has(v)){S.set(v,{on:false,t:0,rate:1,end:false,drawn:-1});V.add(v)}return S.get(v)};
const seek=v=>new Promise(r=>{const q=s(v);if(v.readyState<1||Math.abs(q.drawn-q.t)<1e-4)return r();q.drawn=q.t;let d=0;const ok=()=>{if(!d){d=1;v.removeEventListener('seeked',ok);r()}};v.addEventListener('seeked',ok);nap(ok,4000);D.set.call(v,Math.min(q.t,Math.max(0,v.duration-.004)))});
P.play=function(){const q=s(this);if(q.end||q.t>=this.duration-.001)q.t=0;q.on=true;q.end=false;return Promise.resolve()};P.pause=function(){s(this).on=false};
Object.defineProperty(P,'currentTime',{get(){return s(this).t},set(t){const v=this,q=s(v);q.t=+t;q.end=false;seek(v).then(()=>0)}});
Object.defineProperty(P,'paused',{get(){return!s(this).on}});Object.defineProperty(P,'ended',{get(){return s(this).end}});Object.defineProperty(P,'playbackRate',{get(){return s(this).rate},set(r){s(this).rate=r}});
HTMLVideoElement.prototype.requestVideoFrameCallback=function(f){if(!VF.has(this))VF.set(this,[]);VF.get(this).push(f);return 1};
const flush=()=>new Promise(r=>nap(r,0)),A=new WeakMap();
window.__tick=async dt=>{now+=dt;
  for(let g=0;g<40;g++){const L=[...T].filter(([,q])=>q.t<=now).sort((a,b)=>a[1].t-b[1].t);if(!L.length)break;for(const[i,q]of L){if(!T.has(i))continue;q.e?q.t+=q.e:T.delete(i);typeof q.f==='function'&&q.f(...q.a)}await flush()}
  const W=[],E=[];for(const v of V){const q=s(v);if(!v.isConnected&&!q.on){V.delete(v);continue}if(q.on&&v.duration){q.t+=dt/1000*q.rate;if(q.t>=v.duration){if(v.loop)q.t%=v.duration;else{q.t=v.duration;q.on=false;q.end=true;E.push(v)}}}if(q.on||q.end||v.className==='on'||v.className==='off')W.push(seek(v))}await Promise.all(W);
  for(const v of V){const L=VF.get(v);if(L&&L.length&&v.readyState>=2){VF.set(v,[]);L.forEach(f=>f(now,{}))}}E.forEach(v=>v.dispatchEvent(new Event('ended')));await flush();
  const L=[...R];R.clear();for(const[,f]of L)f(now);await flush();
  for(const a of document.getAnimations()){if(a.playState==='finished'||a.playState==='idle')continue;if(!A.has(a)){a.pause();A.set(a,0)}const t=A.get(a)+dt*(a.playbackRate||1),z=a.effect.getComputedTiming().endTime;A.set(a,t);if(t>=z)a.finish();else a.currentTime=t}
  await flush();return now}})();
