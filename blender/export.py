"""페이지용 데이터 → site/scene.js : 층 띠, 기관·연구실, 미니맵, 이동 경로, 반곡동 기관 위치. 모두 렌더 카메라로 투영한다"""
import sys; sys.path.insert(0,'/srv/campus/blender')
from lib import *
import os, exterior as X, inst as Q, clips as C
AR=16/9; FH=X.FH
def cam(p,t,lens):
    p,t=np.array(p,'f8'),np.array(t,'f8'); f=t-p; f/=np.linalg.norm(f); r=np.cross(f,[0,0,1]); r/=np.linalg.norm(r); u=np.cross(r,f); k=lens/36
    def pr(q):
        d=np.array(q,'f8')-p; z=d@f
        return None if z<.05 else [round(float(.5+k*(d@r)/z),4),round(float(.5-k*AR*(d@u)/z),4)]
    return pr,p
def hull(P):
    P=sorted(set(map(tuple,P))); h=lambda Q_:[*__import__('functools').reduce(lambda a,q:(lambda b:b+[q])((lambda b:b)(trim(a,q))),Q_,[])]
    def trim(a,q):
        while len(a)>1 and (a[-1][0]-a[-2][0])*(q[1]-a[-2][1])-(a[-1][1]-a[-2][1])*(q[0]-a[-2][0])<=0: a=a[:-1]
        return a
    lo,up=h(P),h(P[::-1]); return [list(p) for p in lo[:-1]+up[:-1]]
out={'inst':{},'city':[],'home':{}}
# 기관이 쓰는 층 묶음: 보이는 벽면을 위아래로 이어 붙인 다각형
def faces(b,P,f0,f1,pr,cp,zz=lambda f:f*FH):
    """카메라에서 실제로 보이는 벽만(다른 벽에 가린 부분은 3 m 단위로 잘라 뺀다)"""
    n=len(P); E=[(np.array(P[i]),np.array(P[(i+1)%n])) for i in range(n)]; L=[]; c=cp[:2]
    def blocked(m,i):
        for j,(p,q) in enumerate(E):
            if j==i: continue
            r,s_=m-c,q-p; d=r[0]*s_[1]-r[1]*s_[0]
            if abs(d)<1e-9: continue
            t=((p-c)[0]*s_[1]-(p-c)[1]*s_[0])/d; v=((p-c)[0]*r[1]-(p-c)[1]*r[0])/d
            if 0<t<.995 and 0<v<1: return True
        return False
    for i,(a,q) in enumerate(E):
        d=q-a; l=np.linalg.norm(d); no=np.array([d[1],-d[0]])
        if l<1 or np.dot(c-a,no)<=0: continue
        no=no/l; k=max(1,int(l/3)); vis=[not blocked(a+d*(j+.5)/k,i) for j in range(k)]; j=0
        while j<k:
            if not vis[j]: j+=1; continue
            e=j
            while e<k and vis[e]: e+=1
            A,Q_=a+d*j/k+no*.4,a+d*e/k+no*.4; j=e; v=[pr((*A,zz(f0)+.35)),pr((*Q_,zz(f0)+.35)),pr((*Q_,zz(f1)+.1)),pr((*A,zz(f1)+.1))]
            if all(v): L.append((-float(np.linalg.norm((A+Q_)/2-c)),v))
    return [v for _,v in sorted(L,key=lambda t:t[0])]
labs=json.load(open(ROOT+'/data/labs.json')) if os.path.exists(ROOT+'/data/labs.json') else {}
def stop(b):
    """그 건물의 멈춤 구도. 단지 밖은 bld_<키>.py 의 STOP, 별관은 annex.STOP"""
    if b in C.STOP: return C.STOP[b]
    try: return importlib.import_module('annex' if b=='K' else 'bld_'+b.lower()).STOP
    except Exception as e: print('구도 없음',b,type(e).__name__); return None
import importlib,area; area.ground(); READY=Q.ready(); BA=None
if any(Q.INST[k]['b']=='A' for k in READY): BA=importlib.import_module('bld_a')
for k,q in Q.INST.items():
    b=q['b']; st_=stop(b); e=dict(ko=q['ko'],b=b,fl=q['fl'],ft=q.get('ft') if 'ft' in q else f"{q['fl'][0]}~{q['fl'][1]}층",ready=k in READY and st_ is not None,quads=[],lines=[],hull=[]); m=Q.module(k) if k in READY else None
    if st_ and b in('A','B','C','D'):
        pr,cp=cam(*st_); f0,f1=q['fl'][0]-1,q['fl'][1]; zz=lambda f:f*FH; P=Q.foot(b)
        if k=='LOBBY': F=Q.room(k).F; P=[tuple((F@Vector((x,y,0)))[:2]) for x,y in((0,0),(28,0),(28,17),(0,17))]; zz=lambda f:f*5.5
        elif b=='A': zz=lambda f:BA.floor_z(min(f+1,9))-.35+(4. if f+1>9 else 0)
        e['quads']=faces(b,P,f0,f1,pr,cp,zz); e['lines']=[[[v[0],v[1]] for v in faces(b,P,f,f+1,pr,cp,zz)] for f in range(f0+1,f1)]; e['hull']=hull([p for v in e['quads'] for p in v]) if e['quads'] else []
    if e['ready']:
        T=labs.get(k,{}); meta={x['id']:x for x in T.get('labs',[])}; e['tag']=T.get('tagline',''); e['labs']=[{'id':l[0],'name':'','names':[],'desc':'','descs':[],'parent':'','subs':[],**meta.get(l[0],{})} for l in m.LABS]
    out['inst'][k]=e
pr,_=cam(*C.STOP['city'])
for s in json.load(open(ROOT+'/data/sites.json')): out['city'].append(dict(id=s['id'],p=pr((*s['center'],s['floors']*4+16 if s['id']!='SNRC' else 72)),g=pr((*s['center'],s['floors']*4 if s['id']!='SNRC' else 52)),name=s['name'],status=s['status']))
pr,_=cam(*C.STOP['home']); out['home']={k:pr(q) for k,q in {'A':(*st(-6,2),46),'B':(*st(6,110),51),'C':(*st(103,14),51),'D':(*st(104,96),51)}.items()}      # 첫 화면 이름표 자리(지붕 앞쪽)
os.makedirs(ROOT+'/site',exist_ok=True); open(ROOT+'/site/scene.js','w').write('window.SCENE='+json.dumps(out,ensure_ascii=False,separators=(',',':'))+';\n'); print('ok',len(json.dumps(out)),[k for k in out['inst'] if out['inst'][k]['ready']],out['home'],[(c['id'],c['p']) for c in out['city']])
