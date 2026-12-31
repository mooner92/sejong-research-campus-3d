"""숲과 나무(배경): 산의 이어진 수관, 숲 가장자리, 강가 버드나무와 갈대, 가로수, 아파트 단지 녹지, 빈 땅의 덤불
===============================================================================
build(parts=None)   전부 만든다. parts 또는 환경변수 WOOD 로 일부만: forest(산), river(강가), street(가로수), town(단지 녹지), waste(빈 땅), scrub(깎은 비탈의 덤불·덩굴)
[짜임]
  숲은 육각 조각(tile)으로 깐다. 조각 하나에 나무 9~50 그루가 심겨 있고, 땅 기울기에 맞춰 기울여(전단) 놓아 나무는 늘 곧게 선다. 60도씩 돌리고 뒤집어 반복이 보이지 않는다
  거리에 따라 세 단계: 1(가까운 산, 잎 뭉치 .38 m) 2(.75 m) 3(먼 산, 1.4 m). 조각이 온전히 들어가지 않는 숲 가장자리는 나무를 한 그루씩 놓는다
  놓는 일은 지오메트리 노드 점 인스턴스(inst)로 한다. bpy 물체는 묶음마다 하나뿐이라 가볍다. 인스턴스마다 tint(0 마른 능선 ~ 1 물기 많은 골짜기)를 재질이 읽는다
  숲의 자리와 소나무·참나무의 비율은 위성사진에서 분포만 읽는다(maps). 결과는 CACHE 에 남긴다. 모양을 바꾸면 VER 를 올린다
[다른 모듈이 쓸 것]
  MTN, SCRUB, BARE_ 위성사진에서 눈으로 딴 선: 괴화산 서쪽 숲의 가장자리, 큰 나무가 없는 덤불 비탈, 나무를 심지 않을 자리(운동장, 보행로, 주차장)
  maps()            dict(F 숲, W 물가 숲, P 소나무 비율 0..1, has 위성사진이 있는 곳) — 2 m 칸, D.mask 와 같은 배열 모양
  single(kind,var,lod)  나무 한 그루 메시. kind oak 참나무, pine 소나무, chest 밤나무, willow 버드나무, ginkgo 은행나무, shrub 덤불. lod 1 가까이, 2 멀리
===============================================================================
"""
from lib import *
import os,area,sur_data as D,facade as K,land as L
from land import unit
from PIL import Image,ImageFilter
CACHE='/srv/render/sur_cache/wood'; VER='w8'
rng=np.random.RandomState
EYES=((20.,10.,30.),(-217.,157.,54.),(-213.,689.,350.))                      # 가까움을 재는 눈: 단지, 첫 화면(강가 쪽), 북쪽 하늘
def cache(key,fn):
    p=f'{CACHE}/{VER}_{key}.npz'
    if os.path.exists(p): z=np.load(p); return [z[f'a{i}'] for i in range(len(z.files))]
    q=fn(); os.makedirs(CACHE,exist_ok=True); t=f'{p}.{os.getpid()}.npz'; np.savez(t,**{f'a{i}':np.asarray(v) for i,v in enumerate(q)}); os.replace(t,p); return list(q)
# ================================================================ 나무 모양: (V, F, 재질, g 밝은 끝, t 나무마다, cn 수관 법선)
def cards(P,N,C,size,rs,asp=.62,tilt=.5,long=None,lj=.35):
    """잎 뭉치: 마름모꼴로 접힌 작은 면. N 은 바라보는 쪽, C 는 음영에 쓸 수관 법선, long 을 주면 그 방향으로 길다"""
    m=len(P); nr=unit(N+rs.normal(0,tilt,(m,3))); u=rs.normal(0,1,(m,3)) if long is None else long+rs.normal(0,lj,(m,3))
    if long is not None: nr=np.cross(u,rs.normal(0,1,(m,3))*.6+np.cross(N,u)); nr=unit(nr)
    u=unit(u-nr*(u*nr).sum(1)[:,None]); w=np.cross(nr,u); s=(size*rs.uniform(.6,1.35,m))[:,None]; j=rs.uniform(.7,1.3,(m,4,1)); d=nr*s*.13
    V=np.stack([P-u*s*.5*j[:,0]-d,P+w*s*asp*.5*j[:,1]+d,P+u*s*.5*j[:,2]-d,P-w*s*asp*.5*j[:,3]+d],1).reshape(-1,3); return V,np.arange(4*m).reshape(-1,4),C
def tube(pts,r,n=5):
    """굵기가 변하는 줄기"""
    pts=np.array(pts,float); r=np.broadcast_to(np.asarray(r,float),len(pts)); a=np.arange(n)*2*np.pi/n; T=unit(np.gradient(pts,axis=0)); u=unit(np.cross(T,[.31,.87,.38])); w=np.cross(T,u); V=(pts[:,None]+r[:,None,None]*(np.cos(a)[None,:,None]*u[:,None]+np.sin(a)[None,:,None]*w[:,None])).reshape(-1,3); i=np.arange(n); F=np.concatenate([np.stack([i+k*n,(i+1)%n+k*n,(i+1)%n+(k+1)*n,i+(k+1)*n],1) for k in range(len(pts)-1)]); return V,F,unit(np.repeat(0*pts[:-1]+[0,0,1.],n,0)*0+(V[F].mean(1)-np.repeat((pts[:-1]+pts[1:])/2,n,0)))
def ball(c,r,nl=8,nh=5):
    """수관 속을 어둡게 채우는 덩어리"""
    a=np.arange(nl)*2*np.pi/nl; t=np.linspace(-1.2,1.45,nh); V=np.array([[r[0]*math.cos(b)*math.cos(q),r[1]*math.sin(b)*math.cos(q),r[2]*math.sin(q)] for q in t for b in a]); F=np.array([(i+j*nl,(i+1)%nl+j*nl,(i+1)%nl+(j+1)*nl,i+(j+1)*nl) for j in range(nh-1) for i in range(nl)]); C=unit(V[F].mean(1)); return V+np.array(c),F,C
def pack(parts):
    """[(V,F,C,재질,g)] → 한 덩어리"""
    o=0;V=[];F=[];M_=[];G=[];C=[]
    for v,f,c,m,g in parts: V.append(v); F.append(f+o); o+=len(v); M_.append(np.full(len(f),m)); G.append(np.broadcast_to(np.asarray(g,float),len(f))); C.append(c)
    return [np.concatenate(q) for q in(V,F,M_,G,C)]
def sph(rs,n): return unit(rs.normal(0,1,(n,3)))
LEAFM={'oak':0,'pine':1,'chest':0,'willow':2,'ginkgo':3,'shrub':2}; CORE,BK,BKP,CAT,UND=4,5,6,7,8
WMATS=['w_oak','w_pine','w_willow','w_ginkgo','w_core','w_bark','w_barkp','w_cat','w_under']
def crown_(rs,cs,r,axis,n,size,c0,low=-.35,asp=.62,tilt=.5,flat=1.,out=.45,droop=None,bump=.16,upw=.25):
    """엽층 덩어리(중심 cs, 반지름 r)들의 겉에 잎 뭉치를 붙인다. 다른 덩어리 속에 묻힌 것은 버린다"""
    ns=len(cs); w=r**2/np.sum(r**2); I=rs.choice(ns,int(n*2.6),p=w); d=sph(rs,len(I)); ld=unit(cs-np.asarray(c0)); d=unit(d+ld[I]*.35+np.array([0,0,upw])); d=d[(k:=d[:,2]>low-.25*rs.rand(len(I)))]; I=I[k]
    kv=rs.normal(0,3.2,(ns,3,3)); ph=rs.rand(ns*3).reshape(ns,3)*6.28; q=np.einsum('ni,nki->nk',d,kv[I])+ph[I]; rr=r[I]*(1+bump*np.sin(q).sum(1)/1.7-.20*rs.rand(len(I))**2+np.where(rs.rand(len(I))<.14,rs.uniform(0,.42,len(I)),0)); e=d*rr[:,None]; e[:,2]*=flat; p=cs[I]+e
    dd=(p[:,None]-cs[None])/np.array([1,1,flat]); dd=np.linalg.norm(dd,axis=2)/r[None]; dd[np.arange(len(p)),I]=9; k=dd.min(1)>.82; p,d,I=p[k][:n],d[k][:n],I[k][:n]
    o=unit((p-np.asarray(c0))/np.asarray(axis)); cn=unit(d*(1-out)+o*out+np.array([0,0,.12])); g=np.clip(.45+.40*d[:,2]+.25*o[:,2]-.08+rs.normal(0,.10,len(p)),0,1)
    lg=None if droop is None else unit(d*droop[0]+np.array([0,0,droop[1]])); return (*cards(p,d,cn,size,rs,asp,tilt,lg),g)
def inner(rs,c,ax,n,size,m,lod):
    """수관 속: 그늘진 안쪽 잎과, 하늘이 새지 않게 막는 작은 속 덩어리"""
    ax=np.array(ax); d=sph(rs,max(n,12)); p=np.array(c)+d*ax*rs.uniform(.72,1.05,(len(d),1)); return [(*cards(p,d,unit(d+[0,0,.2]),size*1.35,rs,.7,.6),m,.0),(*ball(c,ax*.62,7 if lod<3 else 5,5 if lod<3 else 4),CORE,.0)]
def twigs(rs,cs,r,c0,k=(5,8),f=(.36,.56)):
    """큰 덩어리의 겉에 작은 덩어리를 붙여 뭉게뭉게 나뉜 수관을 만든다 → (작은 덩어리 중심, 반지름)"""
    C=[];Q=[]
    for c,q in zip(cs,r):
        n=rs.randint(*k); d=unit(sph(rs,n)+unit(c-np.asarray(c0))*.75+np.array([0,0,.30])); e=q*rs.uniform(*f,n); C.append(c+d*(q-e*.45)[:,None]*np.array([1,1,.9])); Q.append(e)
    return np.concatenate(C),np.concatenate(Q)
def tree1(kind,var,lod):
    """나무 한 그루. 바닥 z=0. lod 0: 약 350 m 안, 1: 850 m 안, 2: 2 km 안, 3: 그 밖. oake 는 숲 가장자리의 가지가 낮은 참나무"""
    rs=rng(L.hash_(kind,var)%2**31); U_=rs.uniform; q=(1.7,.76,.26,.066)[lod]; sz=(.28,.44,.78,1.48)[lod]; X_=[]; nt=(8,6,4,3)[lod]; edge_=kind=='oake'; kind='oak' if edge_ else kind
    if kind in('oak','chest'):                               # 참나무: 뭉게뭉게 나뉜 둥근 수관
        H=U_(9.5,13.); R=U_(3.0,4.3)*(1.12 if kind=='chest' else 1); H*=.86 if edge_ else 1; z0=H*(U_(.10,.20) if edge_ else U_(.26,.38)); hc=(H-z0)/2; c0=np.array([U_(-.5,.5),U_(-.5,.5),z0+hc*.80]); n=rs.randint(13,19) if lod<3 else 8; i=np.arange(n); z=1-(i+.5)/n*(1.62 if edge_ else 1.35); a=i*2.399+U_(0,6.28)+rs.normal(0,.35,n); s=np.sqrt(np.clip(1-z*z,.02,1)); r=R*U_(.32,.56,n)*(1 if lod<3 else 1.25); ax=np.array([R-r.mean()*.8,R-r.mean()*.8,hc*1.02-r.mean()*.35]); cs=c0+np.stack([s*np.cos(a)*ax[0]*U_(.55,1.2,n),s*np.sin(a)*ax[1]*U_(.55,1.2,n),z*ax[2]*U_(.72,1.12,n)],1); bs=cs
        if lod<3: cs,r=twigs(rs,cs,r,c0)
        v,f,c,g=crown_(rs,cs,r,(R,R,hc),int(4300*q*(R/3.6)**2),sz,c0,flat=.86,tilt=.65); X_=[(v,f,c,0,g),*inner(rs,c0,(R*.66,R*.66,hc*.70),int(560*q),sz*1.15,0,lod)]
        if kind=='chest': k=rs.choice(len(f),int(len(f)*.34),replace=False); k=k[g[k]>.45]; m=v[f[k]].mean(1); X_.append((*cards(m+c[k]*.12*sz/.4,c[k],c[k],sz*.85,rs,.26,.4,unit(c[k]+rs.normal(0,.5,c[k].shape))),CAT,.8))       # 밤꽃
        T=[(0,0,-.6),(0,0,z0*.5),(c0[0]*.6,c0[1]*.6,z0+hc*.4)]; X_.append((*tube(T,[.20,.15,.10],nt),BK,0.))
        if lod<3: X_+=[(*tube([np.array(T[1])*(1-u)+np.array(T[2])*u,(np.array(T[2])*(1-u)*.5+bs[k]*(.5+.5*u)),bs[k]],[.075,.055,.03],3),BK,0.) for k,u in zip(rs.choice(n,min(6,n),replace=False),U_(.15,.9,6))]
    elif kind=='pine':                                       # 소나무: 붉은 줄기 위에 층층이 뜬 납작한 솔잎 뭉치
        H=U_(9.5,13.5); R=U_(2.3,3.3); zb=H*U_(.42,.55); b=U_(.1,.5); a0=U_(0,6.28); t=np.linspace(0,1,7); T=np.stack([b*np.sin(t*4.+a0)*t,b*np.cos(t*3.3+a0)*t,-.6+(H*.97+.6)*t],1); at=lambda z:np.array([np.interp(z,T[:,2],T[:,k]) for k in(0,1)]+[z]); n=rs.randint(17,25) if lod<3 else 9; i=np.arange(n); u=(i+.5)/n; z=zb+(H-zb)*u**.85; rad=R*(1.08-.86*u**1.5)*U_(.55,1.,n); rad[-1]=.1; a=i*2.399+a0+rs.normal(0,.35,n); r=R*(.42-.10*u)*U_(.85,1.2,n)*(1 if lod<3 else 1.35); cs=np.stack([at(q_) for q_ in z])+np.stack([rad*np.cos(a),rad*np.sin(a),rad*.10],1); c0=np.array([*at(zb)[:2],zb+(H-zb)*.25])
        v,f,c,g=crown_(rs,cs,r,(R,R,H-zb),int(3600*q*(R/2.8)**2),sz*.98,c0,-.25,.34,.6,.52,.30,(.75,.75),.12,.35); X_=[(v,f,c,1,g),*inner(rs,(c0[0],c0[1],zb+(H-zb)*.45),(R*.42,R*.42,(H-zb)*.42),int(430*q),sz*1.15,1,lod)]
        X_.append((*tube(T if lod<3 else T[::3],np.linspace(.19,.05,7)[::1 if lod<3 else 3],nt),BKP,0.))
        if lod<3: X_+=[(*tube([at(max(cs[k][2]-.7,zb*.9)),(at(cs[k][2]-.2)+cs[k])/2,cs[k]],[.06,.045,.025],3),BKP,0.) for k in range(0,n,2 if lod==1 else 4)]
    elif kind=='willow':                                     # 버드나무(왕버들): 낮게 퍼진 부드러운 덩어리, 아래로 처지는 가지
        H=U_(6.5,9.5); R=U_(3.4,4.8); n=rs.randint(12,18) if lod<3 else 7; i=np.arange(n); z=1-(i+.5)/n*1.5; a=i*2.399+U_(0,6.28); s=np.sqrt(np.clip(1-z*z,.02,1)); c0=np.array([0,0,H*.48]); r=R*U_(.34,.55,n); cs=c0+np.stack([s*np.cos(a)*(R*.62)*U_(.7,1.2,n),s*np.sin(a)*(R*.62)*U_(.7,1.2,n),z*H*.33],1)
        if lod<3: cs,r=twigs(rs,cs,r,c0,(3,6),(.42,.62))
        v,f,c,g=crown_(rs,cs,r,(R,R,H*.5),int(5200*q*(R/4)**2),sz*1.05,c0,-.75,.33,.5,.95,.4,(.45,-.75),.18,.12); X_=[(v,f,c,2,g),*inner(rs,c0,(R*.68,R*.68,H*.36),int(620*q),sz*1.15,2,lod)]+[(*tube([(0,0,-.5),(x*.4,y*.4,H*.2),(x*1.4,y*1.4,H*.5)],[.18,.14,.06],nt),BK,0.) for x,y in rs.normal(0,.9,(3 if lod<3 else 1,2))]
    elif kind=='ginkgo':                                     # 은행나무: 곧은 줄기, 비스듬히 선 가지, 원뿔꼴
        H=U_(7.5,9.5); R=U_(1.7,2.3); zb=1.9; n=rs.randint(24,31) if lod<3 else 8; i=np.arange(n); u=(i+.5)/n; rad=R*(1.-.90*u**1.15)*U_(.35,.80,n); a=i*2.399+rs.normal(0,.3,n); r=R*(.40-.16*u)*U_(.85,1.25,n); cs=np.stack([rad*np.cos(a),rad*np.sin(a),zb+.6+(H-zb-.9)*u+rad*.25],1); c0=np.array([0,0,H*.45])
        if lod<2: cs,r=twigs(rs,cs,r,c0,(5,8),(.42,.66))
        v,f,c,g=crown_(rs,cs,r,(R,R,H*.55),int(2900*q*(R/2)**2*(2.3 if lod<2 else 1)),sz*(.58 if lod<2 else .80),c0,-.6,.70,.7,1.2,.35,None,.16,.1); X_=[(v,f,c,3,g),*inner(rs,(0,0,H*.52),(R*.50,R*.50,H*.33),int(700*q),sz*.8,3,lod),(*tube([(0,0,-.4),(0,0,H*.5),(0,0,H*.95)],[.12,.08,.03],nt),BK,0.)]
    elif kind=='shrub':                                      # 덤불: 싸리, 찔레, 칡이 엉킨 낮은 덩어리
        H=U_(1.1,2.4); R=U_(1.0,2.0); n=rs.randint(5,9); a=rs.rand(n)*6.28; rad=R*.62*np.sqrt(rs.rand(n)); r=R*U_(.32,.55,n); cs=np.stack([rad*np.cos(a),rad*np.sin(a),np.maximum(H-r*.8-rad*.35,r*.4)*U_(.55,1.,n)],1); v,f,c,g=crown_(rs,cs,r,(R,R,H),int(900*q**.8*(R/1.5)**2),sz*.78,(0,0,H*.2),-.35,.5,.6,.9,.3,None,.2,.2); X_=[(v,f,c,2,g),(*ball((0,0,H*.3),(R*.62,R*.62,H*.42),6,4),CORE,.3)]
    V,F,mi,g,c=pack(X_); g=g*(.5 if lod==3 else 1); return V.astype('f4'),F.astype('i4'),mi.astype('i1'),g.astype('f4'),np.full(len(F),rs.rand(),'f4'),c.astype('f4')
def mesh(name,q,soft=.64):
    """배열 → 메시. 메모리를 아끼려고 수관 법선은 정점 법선에 섞어 넣고, g(가지 끝)와 t(나무마다)는 한 속성 gt 에 담는다(정수부 t, 소수부 g)"""
    V,F,mi,g,t,c=q; us=np.unique(mi); lut=np.zeros(16,int); lut[us]=np.arange(len(us)); n=unit(np.cross(V[F[:,2]]-V[F[:,0]],V[F[:,3]]-V[F[:,1]])); f=(n*c).sum(1)<0; F=np.where(f[:,None],F[:,[0,3,2,1]],F); n=np.where(f[:,None],-n,n); n=unit(n*(1-soft)+c*soft); N_=np.zeros((len(V),3))
    for k in range(4): np.add.at(N_,F[:,k],n)
    me=L.npmesh(name,V,F,lut[mi],[WMATS[i] for i in us],None,dict(gt=np.floor(np.clip(t,0,.999)*32)+np.clip(g,0,.98)),np.ones(len(F),bool)); me.attributes.new('custom_normal','FLOAT_VECTOR','POINT').data.foreach_set('vector',unit(N_).astype('f4').ravel()); me.update(); return me
def single(kind,var,lod): return got(('one',kind,var,lod),lambda:tree1(kind,var,lod))
MES={}
def got(k,fn):
    n='w_'+'_'.join(map(str,k))
    if n not in MES or MES[n] not in bpy.data.meshes: mesh(n,cache(n,fn)); MES[n]=n
    return bpy.data.meshes[n]
def thin(kind,var,lod):
    """단지 조경의 나무(land.tree)를 멀리서 쓰도록 잎을 솎고 그만큼 키운다. 모양은 가까운 나무와 같다"""
    V,F,mi,uv,g=L.baked(('tree',kind,var),lambda:L.grow(kind,var)); rs=rng(var+7); lf=np.nonzero(mi==1)[0]; needle=kind in('pine','bansong'); k=dict(maple=5).get(kind,1 if needle else 2); n=len(lf)//k; keep={1:6000,2:1500}[lod]; G=lf.reshape(n,k)[rs.choice(n,min(n,keep),replace=False)]; Q=V[F[G]].reshape(len(G),-1,3); b=Q[:,:1]; sc=1. if needle else min(math.sqrt(n/min(n,keep))*1.04,5.2); q=b+(Q-b)*(sc*rs.uniform(.75,1.25,len(G)))[:,None,None]
    if needle:                                               # 솔잎은 가늘어 뭉치로 바꾼다
        m=Q.mean(1); c0=np.array([0,0,V[:,2].max()*.55]); c=unit(unit(m-c0)+np.array([0,0,.5])); v,f,c=cards(m,c,c,.36 if lod==1 else .56,rs,.34,.6,unit(c+np.array([0,0,.5]))); X_=[(v,f,c,1,np.clip(g[G[:,0]]*.8+.1,0,1))]
    else:
        c0=np.array([0,0,V[:,2].max()*.45]); m=q.mean(1); c=unit(unit(m-c0)*.7+np.array([0,0,.55])); nv=q.shape[1]; v=q.reshape(-1,3); f=np.arange(len(v)).reshape(-1,4); X_=[(v,f,np.repeat(c,nv//4,0),{'fringe':9,'bloom':9,'maple':10}.get(kind,9),np.repeat(g[G[:,0]],nv//4))]
    w=np.nonzero(mi==0)[0]; A=V[F[w]]; r=np.linalg.norm(A[:,0]-A[:,1],axis=1)                                                       # 굵은 가지만
    e=w[r>(.030 if lod==1 else .055)]; X_.append((V[F[e]].reshape(-1,3),np.arange(4*len(e)).reshape(-1,4),unit(V[F[e]].mean(1)*[1,1,0]+1e-6),BKP if needle else BK,0.)); v,f,mi_,g_,c=pack(X_); return v.astype('f4'),f.astype('i4'),mi_.astype('i1'),g_.astype('f4'),np.full(len(f),rs.rand(),'f4'),c.astype('f4')
WMATS+=['w_street','w_maple']
def street(kind,var,lod):
    """가로수·조경수 메시. lod 0 은 단지 조경의 나무를 그대로 함께 쓴다"""
    if kind in('ginkgo','willow'): return single(kind,var,lod)
    return L.tree(kind,var) if lod==0 else got(('thin',kind,var,lod),lambda:thin(kind,var,lod))
# ================================================================ 숲 조각
TA={0:10.,1:12.,2:16.,3:36.}; TN={0:2,1:3,2:3,3:2}; MIX={'O':dict(oak=.80,chest=.07,pine=.13),'M':dict(oak=.46,chest=.05,pine=.49),'P':dict(oak=.13,chest=.0,pine=.87),'W':dict(willow=.68,oak=.10,shrub=.22),'Y':dict(oak=.52,shrub=.34,pine=.14)}
DK=dict(pine=.80,willow=1.10,shrub=.55)
def inhex(x,y,a): x,y=abs(x),abs(y); return y<=a*.8660 and x*.8660+y*.5<=a*.8660
def layout(ty,var,lod):
    """조각 안의 나무 자리: [x,y,종류,변형,크기,돌림]"""
    a=TA[lod]; rs=rng(L.hash_('lay',ty,var,lod)%2**31); s0={0:5.4,1:5.4,2:5.5,3:6.0}[lod]; P=[]; kinds=list(MIX[ty]); pr=np.array(list(MIX[ty].values()))
    for _ in range(9000):
        x,y=rs.uniform(-a,a,2)
        if not inhex(x,y,a-s0*.36): continue
        k=kinds[rs.choice(3,p=pr)]; s=rs.uniform(.72,1.18)*(1 if rs.rand()>.12 else 1.18); d=s0*DK.get(k,1.02)*s
        if all((x-q[0])**2+(y-q[1])**2>((d+q[6])/2)**2 for q in P): P.append((x,y,k,int(rs.randint(5 if k!='chest' else 2)),s,rs.rand()*6.283,d))
    return P
def tile(ty,var,lod):
    a=TA[lod]; rs=rng(L.hash_('tile',ty,var,lod)%2**31); O_=[];o=0
    for x,y,k,v,s,r,_ in layout(ty,var,lod):
        V,F,mi,g,t,c=tree1(k,v,lod) if lod>1 else cache(f'w_one_{k}_{v}_{lod}',lambda:tree1(k,v,lod)); cs,sn=math.cos(r),math.sin(r); R=np.array([[cs,-sn,0],[sn,cs,0],[0,0,1.]]); O_.append((V@R.T*np.array([s,s,s*rs.uniform(.9,1.1)])+np.array([x,y,0]),F+o,mi,g,np.full(len(F),rs.rand()),c@R.T)); o+=len(V)
    n=int(2.598*a*a*{0:4.,1:1.7,2:.7,3:.26}[lod]); x=rs.uniform(-a,a,(n*2,2)); x=x[[inhex(*q,a) for q in x]][:n]; m=len(x); up=np.tile([0,0,1.],(m,1)); v,f,c=cards(np.c_[x,rs.uniform(.3,2.4,m)],up,up,{0:.52,1:.9,2:1.7,3:2.8}[lod],rs,.75,.45); O_.append((v,f+o,np.full(m,UND),rs.rand(m),rs.rand(m),unit(c+rs.normal(0,.3,c.shape))))      # 밑의 어두운 떨기나무
    V,F,mi,g,t,c=[np.concatenate(q) for q in zip(*O_)]; mi=np.where(mi==0,13,np.where(mi==1,14,mi)) if lod==3 else mi; return V.astype('f4'),F.astype('i4'),mi.astype('i1'),g.astype('f4'),t.astype('f4'),c.astype('f4')
def tilemesh(ty,var,lod): return got(('tile',ty,var,lod),lambda:tile(ty,var,lod))
# ================================================================ 재질
def leafm(name,c0,c1,tip,trans=.30,warm=1.2,dry='#7d7a45',var=.10):
    """잎: c0~c1 나무마다, tip 가지 끝. 빛의 음영은 메시에 넣어 둔 수관 법선을 쓴다. tint 는 인스턴스의 물기, 넓은 얼룩은 땅 위치로"""
    if name in M: return M[name]
    m=mat(name,c0,.55,spec=.28); N,p=nt(m); A=lambda n,ty='GEOMETRY':N.n('ShaderNodeAttribute',{'attribute_name':n,'attribute_type':ty}).outputs; G=N.n('ShaderNodeNewGeometry'); isl=G.outputs['Random Per Island']; ob=N.n('ShaderNodeObjectInfo').outputs['Random']; F_=lambda x,k:N.math('FRACT',N.math('MULTIPLY',x,k)); gt=A('gt')['Fac']
    t=N.math('FRACT',N.math('ADD',N.math('MULTIPLY',N.math('FLOOR',gt),1/32),ob)); g=N.math('FRACT',gt); w=N.noise(G.outputs['Position'],.011,3.,.55); q=N.math('ADD',N.math('MULTIPLY',t,.75),N.math('MULTIPLY',N.math('SUBTRACT',w,.5),1.5)); c=N.mix(N.n('ShaderNodeClamp',Value=q).outputs[0],hexc(c0),hexc(c1)); c=N.mix(N.math('MULTIPLY',N.math('POWER',g,1.8),N.math('ADD',.25,N.math('MULTIPLY',F_(isl,17.3),.55))),c,hexc(tip))
    c=N.mix(N.math('MULTIPLY',N.math('SUBTRACT',1.,A('tint','INSTANCER')['Fac']),.26),c,hexc(dry)); v=N.math('ADD',1-var-.05,N.math('ADD',N.math('MULTIPLY',F_(t,7.7),var*2),N.math('MULTIPLY',isl,.12))); c=N.n('ShaderNodeHueSaturation',Hue=N.math('ADD',.485,N.math('MULTIPLY',F_(t,3.3),.03)),Saturation=1.,Value=N.math('MULTIPLY',v,N.math('ADD',.80,N.math('MULTIPLY',N.noise(G.outputs['Position'],.0042,2.,.5),.40))),Color=c).outputs[0]; N.t.links.new(c,p.inputs['Base Color'])      # 산비탈마다 조금씩 다른 밝기
    x=N.n('ShaderNodeVectorMath',{'operation':'SCALE'},i0=G.outputs['Normal']); N.t.links.new(N.math('SUBTRACT',1.,N.math('MULTIPLY',G.outputs['Backfacing'],2.)),x.inputs['Scale']); N.t.links.new(x.outputs[0],p.inputs['Normal'])      # 뒷면에서 뒤집히는 법선을 되돌린다
    tl=N.n('ShaderNodeBsdfTranslucent',Color=N.n('ShaderNodeHueSaturation',Hue=.488,Saturation=1.1,Value=warm,Color=c).outputs[0]); o=[n for n in N.t.nodes if n.type=='OUTPUT_MATERIAL'][0]; N.t.links.new(N.n('ShaderNodeMixShader',i0=trans,i1=p.outputs[0],i2=tl.outputs[0]).outputs[0],o.inputs[0]); return m
def mats():
    L.plantmats()
    leafm('w_oak','#3f582c','#647b40','#81945a'); leafm('w_pine','#21341d','#33492b','#586c40',.12,1.1,'#4f5633'); leafm('w_willow','#475b31','#5e723f','#7f8f58',.28,1.1); leafm('w_ginkgo','#56712f','#708a40','#94a852',.38); leafm('w_street','#3a5626','#547236','#84994e',.34); leafm('w_maple','#4a6a2a','#6c8a38','#9aa84a',.40); leafm('w_cat','#b9b27a','#cdc795','#e0dab0',.30,1.05,'#c4bb86')
    leafm('w_reed','#4a5a33','#64713f','#878a58',.24,1.05); leafm('w_dry','#7d6e52','#948463','#a39474',.18,1.05,'#8d7d5c'); leafm('w_oakf','#3c5230','#4a6039','#5f7547',.12,1.05); leafm('w_pinef','#2e4229','#3a5032','#52663f',.08,1.05); mat('w_core','#1c2614',.9,spec=.1); leafm('w_under','#2f3b1e','#47502b','#5c6236',.2,1.1); mat('w_bark','#5d5347',.9,spec=.15); m=mat('w_barkp','#6b5444',.9,spec=.15); N,p=nt(m); z=N.n('ShaderNodeSeparateXYZ',i0=N.n('ShaderNodeTexCoord').outputs['Object']).outputs[2]; N.t.links.new(N.mix(N.n('ShaderNodeMapRange',Value=z,**{'From Min':2.,'From Max':6.}).outputs[0],hexc('#574a40'),hexc('#80583f')),p.inputs['Base Color'])
def vinetone():
    """비탈을 덮은 덩굴의 색: 숲의 잎과 같은 재질을 쓰면 한낮에 잔디밭처럼 고르게 밝아서, 더 짙고 누런 얼룩이 섞인 잎으로 바꾼다. campus.build 가 심은 뒤에 부른다(이 구역은 고쳐도 다시 심지 않는다)"""
    a=leafm('w_vine0','#2c4126','#69693c','#76804c',.20,1.05,'#8a7648',.16); b=leafm('w_vine1','#37492b','#5d6738','#6f794a',.20,1.05,'#8a7648',.16); n=0
    for m in bpy.data.meshes:
        if not m.name.startswith(('w_kudzu','w_vine')): continue
        for i,q in enumerate(m.materials):
            if q and q.name.split('.')[0] in('w_oak','w_willow'): m.materials[i]=a if q.name.startswith('w_oak') else b; n+=1
    print('  덩굴 색',n)
# ================================================================ 놓기
_SL=[]
def hv(x,y):
    """땅 높이(배열). 땅 팀의 실제 높이(sur_land.HH)가 있으면 2 m 칸으로 한 번 떠 두고 읽는다"""
    if not _SL:
        try:
            if os.environ.get('WOODH')=='0': raise ImportError
            import sur_land as S; v=np.arange(D.NM+1)*D.PX-D.R0; _SL.append(np.concatenate([np.asarray(S.HH(*np.meshgrid(v,v[i:i+400])),'f4') for i in range(0,len(v),400)])); _SL.append(S.HH)
        except Exception as e: print('  땅 높이는 area.h 로:',type(e).__name__); _SL.append(None)
    if _SL[0] is None: return hv0(x,y)
    x,y=np.asarray(x,float),np.asarray(y,float); H=_SL[0]; f=lambda v:np.clip((v+D.R0)/D.PX,0,D.NM-.001); fx,fy=f(x),f(y); i,j=fx.astype(int),fy.astype(int); u,v=fx-i,fy-j; z=H[j,i]*(1-u)*(1-v)+H[j,i+1]*u*(1-v)+H[j+1,i]*(1-u)*v+H[j+1,i+1]*u*v; o=(np.abs(x)>D.R0)|(np.abs(y)>D.R0)
    if o.any(): z=np.where(o,hv0(x,y),z) if x.ndim==0 else z; (z.__setitem__(o,_SL[1](x[o],y[o])) if x.ndim else None)
    return z
def hv0(x,y):
    H=area.Hg; f=lambda v:np.clip((np.asarray(v,float)+area.E0)/area.STEP,0,area.N-1.001); fx,fy=f(x),f(y); i,j=fx.astype(int),fy.astype(int); u,v=fx-i,fy-j; return H[j,i]*(1-u)*(1-v)+H[j,i+1]*u*(1-v)+H[j+1,i]*(1-u)*v+H[j+1,i+1]*u*v
def eye(x,y,z=None): z=hv(x,y) if z is None else z; return np.min([np.sqrt((x-a)**2+(y-b)**2+(z-c)**2) for a,b,c in EYES],0)
def rd(a,x,y):
    """2 m 칸 배열을 자리에서 읽는다(밖은 0)"""
    i=((np.asarray(x)+D.R0)/D.PX).astype(int); j=((np.asarray(y)+D.R0)/D.PX).astype(int); ok=(i>=0)&(j>=0)&(i<D.NM)&(j<D.NM); return np.where(ok,a[np.clip(j,0,D.NM-1),np.clip(i,0,D.NM-1)],0)
def bl(m,s): return np.asarray(Image.fromarray((np.clip(m,0,1)*255).astype('uint8')).filter(ImageFilter.GaussianBlur(s))).astype('f4')/255
def grow_(m,r):
    """반지름 r m 만큼 넓힌 마스크(가로세로 누적합이라 넓어도 빠르다)"""
    k=max(1,int(round(r/D.PX))); a=np.asarray(m)>0
    for ax in(0,1): c=np.cumsum(np.pad(a.astype('i4'),[(k+1,k) if i==ax else (0,0) for i in(0,1)]),axis=ax); n=a.shape[ax]; a=(np.take(c,np.arange(n)+2*k+1,ax)-np.take(c,np.arange(n),ax))>0
    return a
REC=None
def inst(name,protos,tm,idx,tint):
    """protos: 메시 목록, tm (n,4,4) 월드 행렬(기울임 포함), idx 메시 번호, tint 0..1 → 점 인스턴스 물체 하나"""
    n=len(tm)
    if not n: return
    if REC is not None: REC.append((name,[m.name for m in protos],np.asarray(tm,'f4'),np.asarray(idx,'i4'),np.asarray(np.broadcast_to(tint,n),'f4')))
    co=bpy.data.collections.new('WP_'+name)
    for i,me in enumerate(protos): co.objects.link(bpy.data.objects.new(f'WP_{name}_{i:03d}',me))
    me=bpy.data.meshes.new('W_'+name); me.vertices.add(n); me.vertices.foreach_set('co',np.asarray(tm[:,:3,3],'f4').ravel()); A=me.attributes; A.new('tm','FLOAT4X4','POINT').data.foreach_set('value',np.asarray(tm,'f4').transpose(0,2,1).ravel()); A.new('idx','INT','POINT').data.foreach_set('value',np.asarray(idx,'i4')); A.new('tint','FLOAT','POINT').data.foreach_set('value',np.clip(np.asarray(tint,'f4'),0,1)); me.update()
    g=bpy.data.node_groups.new('WI_'+name,'GeometryNodeTree'); g.interface.new_socket('Geometry',in_out='INPUT',socket_type='NodeSocketGeometry'); g.interface.new_socket('Geometry',in_out='OUTPUT',socket_type='NodeSocketGeometry'); N=NT(g); gi,go=g.nodes.new('NodeGroupInput'),g.nodes.new('NodeGroupOutput'); at=lambda nm,ty:N.n('GeometryNodeInputNamedAttribute',{'data_type':ty},Name=nm).outputs['Attribute']
    ci=N.n('GeometryNodeCollectionInfo'); ci.inputs['Collection'].default_value=co; ci.inputs['Separate Children'].default_value=True; ci.inputs['Reset Children'].default_value=True; ip=N.n('GeometryNodeInstanceOnPoints',Points=gi.outputs[0],Instance=ci.outputs[0],Pick_Instance=True,Instance_Index=at('idx','INT')); se=N.n('GeometryNodeSetInstanceTransform',Instances=ip.outputs[0],Transform=at('tm','FLOAT4X4')); g.links.new(se.outputs[0],go.inputs[0])
    o=bpy.data.objects.new('Wood_'+name,me); o.modifiers.new('inst','NODES').node_group=g; bpy.context.scene.collection.objects.link(o); print(f'  wood {name}: 인스턴스 {n}, 모양 {len(protos)}',flush=True); return o
def mx(x,y,z,rot,s,sz=None,gx=0.,gy=0.,flip=None):
    """돌림·크기·기울임(전단) 행렬 여러 개"""
    n=len(x); c,q=np.cos(rot),np.sin(rot); s=np.broadcast_to(s,n); sz=s if sz is None else np.broadcast_to(sz,n); fl=np.ones(n) if flip is None else flip; T=np.zeros((n,4,4)); T[:,0,0]=c*s*fl; T[:,0,1]=-q*s; T[:,1,0]=q*s*fl; T[:,1,1]=c*s; T[:,2,2]=sz; T[:,2,0]=gx*T[:,0,0]+gy*T[:,1,0]; T[:,2,1]=gx*T[:,0,1]+gy*T[:,1,1]; T[:,0,3],T[:,1,3],T[:,2,3],T[:,3,3]=x,y,z,1; return T
class Bag:
    """종류별로 모았다가 한 번에 놓는다: add(메시함수 열쇠, 자리..)"""
    def __init__(s): s.k={}; s.r=[]
    def add(s,key,x,y,rot,sc,sz=None,tint=.5,dz=-.25,z=None): n=len(x); s.r.append((np.full(n,s.k.setdefault(key,len(s.k))),x,y,rot,np.broadcast_to(sc,n),np.broadcast_to(sc if sz is None else sz,n),np.broadcast_to(tint,n),np.broadcast_to(dz,n),hv(x,y) if z is None else z))
    def put(s,name):
        if not s.r: return
        i,x,y,r,sc,sz,t,dz,z=[np.concatenate(q) for q in zip(*s.r)]; P=[k[0](*k[1:]) for k in s.k]; inst(name,P,mx(x,y,z+dz,r,sc,sz),i,t)
def fgrid(s,seed,R=None):
    """넓은 얼룩(-1..1 쯤): 난수 칸을 부드럽게 키운 두 겹 노이즈를 자리에서 읽는다. s 는 얼룩 크기(m)"""
    R=R or area.E0+60; n=int(4*R/s)+4; r=rng(int(seed*10)+3); up=lambda k:np.asarray(Image.fromarray(r.normal(0,1,(k,k)).astype('f4')).resize((1024,1024),Image.BICUBIC)); Z=up(n//2)*.42+up(n)*.21
    def f(x,y): fx,fy=np.clip((x+R)/(2*R)*1023,0,1022.99),np.clip((y+R)/(2*R)*1023,0,1022.99); i,j=fx.astype(int),fy.astype(int); u,v=fx-i,fy-j; return Z[j,i]*(1-u)*(1-v)+Z[j,i+1]*u*(1-v)+Z[j+1,i]*(1-u)*v+Z[j+1,i+1]*u*v
    return f
# ---------------------------------------------------------------- 자리 지도
HILL_E=[(397,228),(372,197),(352,177),(330,172),(310,162),(285,152),(269,139),(268,122),(275,104),(270,86),(258,68),(255,48),(247,28),(245,8),(244,-20),(242,-50),(243,-80),(244,-118),(252,-140),(256,-160),(261,-188),(280,-216),(316,-226),(344,-250),(355,-285),(355,-306),(330,-323),(295,-341),(262,-359),(246,-370),(230,-396),(214,-414),(190,-432),(158,-422),(142,-400),(128,-370),(102,-349),(66,-346)]      # 괴화산 서쪽 숲의 가장자리: 북쪽 끝 → 5로 동쪽 → 교구청 둘레 → 농정원 남쪽(위성사진)
HILL_W=[(66,-346),(30,-346),(6,-356),(3,-392),(14,-420),(38,-436),(50,-462),(66,-500),(92,-522),(130,-592)]             # 한누리대로 쪽 자락의 숲 가장자리
MTN=HILL_E+HILL_W[1:]+[(420,-592),(420,-60),(388,40),(388,190)]                                                # 이 안은 빈틈없는 숲(옛 텃밭 자리도 메운다)
SCRUB=[HILL_E[:26]+[(318,-300),(286,-318),(225,-300),(176,-296),(150,-287),(135,-262),(140,-235),(160,-185),(190,-120),(205,-70),(222,0),(236,40),(212,60),(225,90),(270,160),(330,205),(393,236)],      # 5로 동쪽 비탈과 교구청 북쪽: 깎아 고른 비탈이라 큰 나무가 없다
       HILL_E[24:37]+[(104,-338),(124,-345),(140,-368),(160,-396),(180,-408),(205,-402),(226,-372),(235,-352),(286,-322),(318,-300)],
       HILL_W+[(105,-592),(60,-548),(22,-522),(12,-492),(-2,-458),(-24,-432),(-44,-412),(-38,-380),(-16,-340),(4,-322),(30,-334)]]                                   # 교구청 남쪽을 두른 비탈, 한누리대로 쪽 자락
BARE_=[[(-7,-101),(31,-130),(-11,-182),(-48,-152)],[(35,-128),(48,-140),(2,-198),(-14,-184)],[(-37,-62),(-10,-86),(-19,-99),(-42,-81)],[(-268,-430),(-180,-293),(-144,-330),(-204,-489)],[st(178,14),st(223,14),st(223,30),st(206,106),st(200,133),st(178,133)]]      # 운동장, 테니스장, C동 별동, 법제연 옆 주차장, 단지 남동쪽 끝(land.py 가 잔디와 나무를 놓는다)
WALKS=[([(-52,-60),(-57,-76),(-64,-110),(-72,-157)],9),([(-49,-60),(-42,-85),(-42,-110),(-52,-132),(-64,-152)],10)]      # C동에서 4로로 가는 보행로 두 갈래(가운뎃선, 비울 폭)
UNDER=[[(26,-233),(56,-178),(80,-134),(102,-95),(115,-71),(128,-47),(142,-21),(156,4),(170,30)],[(203,82),(212,98),(219,110),(226,121),(233,132),(240,144),(262,165),(285,181),(310,198),(340,213),(370,225),(400,236)]]      # 한누리대로 가운데(지하차도와 그 위의 잔디섬)
FRONT=[(-62,157),(-77,136),(-109,91),(-141,46),(-173,0),(-205,-45),(-214,-58)]                                         # 단지 앞 시청대로: 중앙분리대가 없는 구간
def poly(P,w=None):
    """다각형들(w 를 주면 꺾은선과 폭 m)을 2 m 칸 마스크로"""
    from PIL import ImageDraw
    im=Image.new('L',(D.NM,D.NM)); d=ImageDraw.Draw(im); q=lambda p:[((x+D.R0)/D.PX,(y+D.R0)/D.PX) for x,y in p]; [d.polygon(q(p),fill=255) if w is None else d.line(q(p),fill=255,width=max(1,int(round(w/D.PX))),joint='curve') for p in P]; return np.asarray(im)>0
def away(x,y,line):
    """꺾은선까지의 거리(m)"""
    P=np.asarray(line,float); o=np.full(len(x),1e9)
    for a,b in zip(P,P[1:]): u=b-a; l=float(u@u); t=np.clip(((x-a[0])*u[0]+(y-a[1])*u[1])/l,0,1); o=np.minimum(o,np.hypot(x-a[0]-t*u[0],y-a[1]-t*u[1]))
    return o
_MP={}
def maps():
    """위성사진에서 숲의 자리와 소나무 비율만 읽는다(색이나 그림은 쓰지 않는다)"""
    if _MP: return _MP
    D.load()
    def fn():
        NM=D.NM; v=np.arange(NM)*D.PX-D.R0+D.PX/2; X_,Y_=np.meshgrid(v,v); H=hv0(X_,Y_); gy,gx=np.gradient(H,D.PX); sl=np.hypot(gx,gy)
        zz,x0,y0=map(int,open(area.DD+'sat_ref_meta.txt').read().split()); k=2**zz; a=np.asarray(Image.open(area.DD+'sat_ref_z17.png').convert('RGB').filter(ImageFilter.GaussianBlur(1.6))).astype('f4'); lo=127.3047+v/(111320*math.cos(math.radians(36.495))); la=np.radians(36.495+v/110950); px=(((lo+180)/360*k-x0)*256).astype(int); py=(((1-np.arcsinh(np.tan(la))/math.pi)/2*k-y0)*256).astype(int); ok=(px>=0)&(px<a.shape[1]); oy=(py>=0)&(py<a.shape[0]); S=np.zeros((NM,NM,3),'f4'); S[np.ix_(oy,ok)]=a[np.ix_(py[oy],px[ok])]; has=np.zeros((NM,NM),bool); has[np.ix_(oy,ok)]=True
        R,G,B=S[...,0],S[...,1],S[...,2]; lum=S.mean(-1); hill=(H>12)&((H>22)|(sl>.10)); F=has&(bl(hill&(lum<92),3)>.5); gr=(G>R+7)&(G>B+8)&(lum<100)&(lum>18); near=grow_(F,60)&(H>2)&((sl>.05)|(H>8)); F=F|(has&near&(bl((lum<74)&(G>R-6),2.5)>.5)); town=grow_(D.mask('bld'),26); W=has&~F&~town&(bl(gr,1.3)>.5); P=bl(np.clip((G-R+2)/16,0,1)*(lum<75),4)
        bad=grow_(D.mask('road'),3)|grow_(D.mask('bld'),5)|(D.mask('water')>0)|grow_(D.mask('site'),4)|grow_(D.mask('camp'),4); return (F&~bad),(W&~bad),(P*255).astype('uint8'),has
    F,W,P,has=cache('maps',fn); S=poly(SCRUB); T=poly(BARE_)|poly([p for p,_ in WALKS],10); no=grow_(D.mask('road'),3)|grow_(D.mask('bld'),5)|(D.mask('water')>0)|grow_(D.mask('site'),4); F=((F|(poly([MTN])&~no))&~S)&~T; W=W&~S&~T; _MP.update(F=F,W=W,P=P.astype('f4')/255,has=has,S=S&~T); return _MP
def lay(tag,wood,types,wetf,rings,rs,tree_s=(.78,1.),full_=.82,hsf=None,veto=None):
    """wood(x,y) 가 참인 곳을 육각 조각으로 덮는다. rings {lod:(가까운 거리, 먼 거리)}, types(x,y) → 조각 종류 글자. 다 들어가지 않는 가장자리는 한 그루씩(EDGE)"""
    E=area.E0-30; cov=np.zeros((D.NM,D.NM),bool); big=fgrid(260.,2.)
    for lod,d0,d1,fill in [(l,*q,False) for l,q in rings.items()]+([(2,rings[max(rings)][0],9e9,True)] if veto is not None else []):      # 마지막 고리에서 길·건물이 걸린 큰 조각은 빼고 작은 조각으로 다시 메운다
        a=TA[lod]; dx,dy=1.5*a,math.sqrt(3)*a; ni,nj=int(2*E/dx)+1,int(2*E/dy)+2; I,J=np.meshgrid(np.arange(ni),np.arange(nj)); x=(-E+I*dx).ravel().astype(float); y=(-E+(J+(I%2)*.5)*dy).ravel(); k=(np.abs(x)<E)&(np.abs(y)<E); x,y=x[k],y[k]; d=eye(x,y); last=d1>1e8; k=(d>=d0-60)&(d<d1+60); x,y=x[k],y[k]; k=wood(x,y); k|=wood(x+a*.8,y)|wood(x-a*.8,y)|wood(x,y+a*.8)|wood(x,y-a*.8); x,y=x[k],y[k]
        S=np.array([(0,0)]+[(q*a*math.cos(t),q*a*math.sin(t)) for q,n in((.45,6),(.88,12)) for t in np.arange(n)*2*np.pi/n]); ok=np.stack([wood(x+p,y+q)&~(rd(cov,x+p,y+q)>0) for p,q in S],1).mean(1); d=eye(x,y); full=(ok>(.62 if fill else .55 if last else full_))&(d>=d0)&(d<d1)
        if veto is not None and last: full&=~np.stack([rd(veto,x+p,y+q)>0 for p,q in S],1).any(1)&(~np.zeros(len(x),bool) if not fill else (np.abs(x)<D.R0-20)&(np.abs(y)<D.R0-20))
        for X_,Y_ in zip(x[full],y[full]):                                                                              # 덮은 자리를 표시
            i0,i1=[int((X_+s*a+D.R0)/D.PX) for s in(-1,1)]; j0,j1=[int((Y_+s*a*.866+D.R0)/D.PX) for s in(-1,1)]; i0,j0=max(i0,0),max(j0,0); yy,xx=np.mgrid[j0:max(j0,min(j1+1,D.NM)),i0:max(i0,min(i1+1,D.NM))]
            if xx.size: xx=np.abs(xx*D.PX-D.R0+1-X_); yy=np.abs(yy*D.PX-D.R0+1-Y_); cov[j0:min(j1+1,D.NM),i0:min(i1+1,D.NM)]|=(yy<=a*.866)&(xx*.866+yy*.5<=a*.866)
        X_,Y_=x[full],y[full]; n=len(X_)
        if n:
            h=a*.6; z=hv(X_,Y_); zs=[hv(X_+h,Y_),hv(X_-h,Y_),hv(X_,Y_+h),hv(X_,Y_-h)]; gx,gy=(zs[0]-zs[1])/(2*h),(zs[2]-zs[3])/(2*h); cur=(hv(X_+30,Y_)+hv(X_-30,Y_)+hv(X_,Y_+30)+hv(X_,Y_-30))/4-z; ty=types(X_,Y_); us=sorted(set(ty)); keys=[(t,vv) for t in us for vv in range(TN[lod])]; idx=np.searchsorted(us,ty)*TN[lod]+rs.randint(TN[lod],size=n); hs=np.clip(.92+cur*.045+.30*big(X_*1.7,Y_*1.7),.66,1.32) if hsf is None else hsf(X_,Y_)
            inst(f'{tag}{lod}'+('f' if fill else ''),[tilemesh(*q,lod) for q in keys],mx(X_,Y_,(z+sum(zs))/5-.35,rs.randint(6,size=n)*np.pi/3,1.,hs,np.clip(gx,-1.1,1.1),np.clip(gy,-1.1,1.1),np.where(rs.rand(n)<.5,-1.,1.)),idx,wetf(X_,Y_,cur,ty))
        if last: continue
        part=(ok>0)&~full&(d>=d0)&(d<d1)
        for X0,Y0,p in zip(x[part],y[part],types(x[part],y[part])):
            r=rs.randint(6)*math.pi/3; c,s=math.cos(r),math.sin(r); ly=layout_(p,int(rs.randint(TN[lod])),lod); q=np.array([(l[0]*c-l[1]*s+X0,l[0]*s+l[1]*c+Y0) for l in ly]); o=wood(q[:,0],q[:,1])&~(rd(cov,q[:,0],q[:,1])>0); EDGE.extend((*xy,l[2],l[3],l[4]*rs.uniform(*tree_s),lod) for xy,l,g in zip(q,ly,o) if g)
def graves(rs):
    """산자락의 묘지 터: 남쪽을 보는 완만한 비탈에 잔디를 깎은 자리와 봉분, 상석. → [(x,y,반지름)]"""
    Q=maps(); x,y=rs.uniform(-1250,1880,60000),rs.uniform(-1520,1580,60000); h=9.; z=hv0(x,y); gx,gy=(hv0(x+h,y)-hv0(x-h,y))/(2*h),(hv0(x,y+h)-hv0(x,y-h))/(2*h); sl=np.hypot(gx,gy); k=(rd(Q['F'],x,y)>0)&(gy>.05)&(sl>.10)&(sl<.36)&(z>6)&(z<75)&(rd(bl(Q['F'],7),x,y)>.80); S=[]
    for a,b in zip(x[k],y[k]):
        if len(S)<15 and all(math.hypot(a-c,b-d)>190 for c,d,_ in S): S.append((a,b,rs.uniform(8.5,13.)))
    B=MB(); T=leafm('w_turf','#6f7d3c','#8a8f4c','#9aa058',.12,1.05,'#a39a62'); st_=mat('w_stone','#a7a59c',.8,spec=.3); n=22
    for a,b,r in S:
        ph=rs.rand()*6.28; g=np.array([(hv(a+h,b)-hv(a-h,b))/(2*h),(hv(a,b+h)-hv(a,b-h))/(2*h)]); up=g/np.linalg.norm(g); V_=[(a,b,float(hv(a,b))+.16)]; F_=[]
        for j,q in enumerate((.35,.7,.92,1.,1.12)):
            for i in range(n): t=i*2*math.pi/n; e=r*q*(1+.13*math.sin(3*t+ph)+.07*math.sin(5*t+ph*2)); u,v=a+e*math.cos(t),b+e*math.sin(t); V_.append((u,v,float(hv(u,v))+(.16 if j<3 else .10 if j==3 else -.5)))
        F_+=[(0,1+i,1+(i+1)%n) for i in range(n)]+[(1+j*n+i,1+(j+1)*n+i,1+(j+1)*n+(i+1)%n,1+j*n+(i+1)%n) for j in range(4) for i in range(n)]; B.add(V_,F_,T); m=rs.randint(2,6)
        for i in range(m):                                   # 봉분은 두 줄로, 상석은 아래쪽
            sd=np.array([-up[1],up[0]]); c=np.array([a,b])+sd*((i%3)-(min(m,3)-1)/2)*4.3+up*(2.6-(i//3)*5.2); z=float(hv(*c)); R=rs.uniform(1.6,2.1); B.lathe((*c,z-.35),[(R*math.sin(w)+1e-3,1.55*math.cos(w)*R/1.9) for w in np.linspace(math.pi/2,0,6)],T,14); e=c-up*(R+.75); ang=math.atan2(sd[1],sd[0]); zz=float(hv(*e)); B.box((*e,zz+.18),(1.25,.75,.4),st_,ang)
            if i==0: e=e+sd*1.35; B.box((*e,float(hv(*e))+.65),(.52,.2,1.5),st_,ang)
    o=B.obj('Wood_graves',smooth=True); print('  묘지 터',len(S)); return S
def forest():
    """산: 가까운 곳부터 조각을 깔고, 조각이 맞지 않는 가장자리는 한 그루씩"""
    Q=maps(); F=Q['F']&~grow_(taken(),3); rs=rng(11); gr=graves(rng(77)); yy,xx=np.mgrid[0:D.NM,0:D.NM]; xx=xx*D.PX-D.R0+1; yy=yy*D.PX-D.R0+1
    for a,b,r in gr: F&=~(np.hypot(xx-a,yy-b)<r+2.5)
    big=fgrid(260.,2.); clr=fgrid(90.,8.); bad=grow_(D.mask('road'),4)|grow_(D.mask('bld'),7)|(D.mask('water')>0)|grow_(D.mask('site'),5)
    def wood(x,y):                                           # 숲인가: 사진이 있는 곳은 지도, 없는 곳은 높이
        z=hv0(x,y); inn=(np.abs(x)<D.R0-2)&(np.abs(y)<D.R0-2); return np.where(rd(Q['has'],x,y)>0,rd(F,x,y)>0,(z>17+9*big(x,y))&(clr(x,y)<.62)&~(inn&(rd(bad,x,y)>0)))
    pf=lambda x,y:np.where(rd(Q['has'],x,y)>0,rd(Q['P'],x,y)*1.05,.42+.55*big(x+900,y-300)+.0016*(hv0(x,y)-60))
    def types(x,y): v=pf(x,y)+rs.normal(0,.10,len(x)); return np.where(v>.60,'P',np.where(v>.30,'M','O'))
    lay('forest',wood,types,lambda x,y,cur,ty:np.clip(.5+cur*.10+rs.normal(0,.14,len(x))-.25*(ty=='P'),0,1),{0:(0,380),1:(380,880),2:(880,2050),3:(2050,9e9)},rs,veto=grow_(D.mask('road')|D.mask('bld')|D.mask('water'),5)); edge(rs,'edge')
    skirt(rs,F,bad)
def skirt(rs,F,bad):
    """숲 둘레를 두르는 떨기나무와 덩굴: 가장자리가 줄기만 보이지 않게 한다"""
    out=~F&grow_(F,4)&~grow_(bad,1); x,y=ingrid(-1300,1920,-1570,1630,3.9,rs); k=(rd(out,x,y)>0)&(eye(x,y)<1150)&(rs.rand(len(x))<.74); x,y=x[k],y[k]; e=eye(x,y); m=len(x); h=3.; sx,sy=(hv(x+h,y)-hv(x-h,y))/(2*h),(hv(x,y+h)-hv(x,y-h))/(2*h); sc=rs.uniform(.42,.74,m); l=np.where(e<420,1,2); inst('skirt',[thicket(v,q) for q in(1,2) for v in range(5)],mx(x,y,hv(x,y)-.15,rs.rand(m)*6.283,sc,sc*rs.uniform(1.0,1.9,m),sx,sy,np.where(rs.rand(m)<.5,-1.,1.)),(l-1)*5+rs.randint(5,size=m),rs.uniform(.4,.95,m))
EDGE=[]; _LY={}
def layout_(*k):
    if k not in _LY: _LY[k]=layout(*k)
    return _LY[k]
def edge(rs,tag):
    B=Bag(); G={}
    for x,y,k,v,s,l in EDGE: G.setdefault((single,'oake' if k=='oak' and l<2 else k,v%(3 if l==0 else 4) if k!='chest' else v%2,l),[]).append((x,y,s))
    for k,p in G.items(): p=np.array(p); n=len(p); B.add(k,p[:,0],p[:,1],rs.rand(n)*6.283,p[:,2],p[:,2]*rs.uniform(.85,1.05,n),rs.uniform(.3,.8,n))
    B.put(tag); EDGE.clear()
# ---------------------------------------------------------------- 물가, 길, 단지, 빈 땅
LODS=(230.,480.)                                                              # 단지 나무를 그대로 쓰는 거리, 솎은 나무를 쓰는 거리
OPEN=[(-124.,112.,17.),(-125.,99.,14.),(-105.,101.,12.),(-90.,75.,10.),(-152.,126.,10.)]     # 카메라가 서거나 지나는 자리(x, y, 비울 반지름)
def ingrid(x0,x1,y0,y1,d,rs,j=.42): a,b=np.meshgrid(np.arange(x0,x1,d),np.arange(y0,y1,d*.866)); a=a+(np.arange(a.shape[0])%2)[:,None]*d*.5; return (a+rs.uniform(-j,j,a.shape)*d).ravel(),(b+rs.uniform(-j,j,b.shape)*d*.866).ravel()
def stvec(x,y): q=np.stack([np.asarray(x)-O[0],np.asarray(y)-O[1]],-1); return q@U,q@V
def clear(x,y):
    """카메라 앞과 단지 정면(A동 앞 시야)을 비운다"""
    s_,t_=stvec(x,y); k=~((s_>-125)&(s_<-30)&(t_>26)&(t_<96))
    for a,b,r in OPEN: k&=np.hypot(x-a,y-b)>r
    return k
def plantby(B,kinds,prob,x,y,rs,sc=(.8,1.15),tint=(.35,.8),lodk=LODS,dz=-.12,mul=1.,z=None,nvar=dict(chest=2,pine=3,zelkova=3,fringe=3,maple=2,ginkgo=3,bloom=1)):
    """자리마다 종류를 뽑아 거리에 맞는 메시로 놓는다"""
    n=len(x)
    if not n: return
    k=rs.choice(len(kinds),size=n,p=np.array(prob)/sum(prob)) if not isinstance(prob,np.ndarray) else prob; d=eye(x,y); l=np.digitize(d,lodk); vv=rs.randint(1000,size=n); r=rs.rand(n)*6.283; s=rs.uniform(*sc,n)*mul; t=rs.uniform(*tint,n)
    for i,kd in enumerate(kinds):
        w=kd in('oak','chest','willow','shrub'); m=nvar.get(kd,4)
        for lod in range(3):
            for v in range(m):
                q=(k==i)&(l==lod)&(vv%m==v)
                if q.any(): B.add((single,kd,v,max(lod,1) if kd=='chest' else lod) if w else (street,kd,v,lod),x[q],y[q],r[q],s[q],s[q]*rs.uniform(.92,1.08,q.sum()),t[q],dz,None if z is None else z[q])
def river():
    """강가: 위성사진의 물가 숲 자리에 버드나무, 물가 둘레에 갈대와 물억새"""
    Q=maps(); rs=rng(23); B=Bag(); wat=D.mask('water')>0; nw=grow_(wat,150); tk=grow_(taken(),3)|grow_(D.mask('bld'),4); gz=fgrid(70.,31.)
    ty=lambda x,y:np.where(rd(nw,x,y)>0,'W','Y'); wood=lambda x,y:(rd(Q['W'],x,y)>0)&(hv0(x,y)>-20.5)&~(rd(tk,x,y)>0); lay('grove',wood,ty,lambda x,y,cur,ty:np.clip(np.where(ty=='W',.75,.55)+rs.normal(0,.15,len(x)),0,1),{0:(0,330),1:(330,880),2:(880,9e8)},rs,(.6,1.),.80,lambda x,y:np.clip(.78+.25*gz(x,y)+rs.normal(0,.06,len(x)),.5,1.1)); edge(rs,'bank')
    x,y=ingrid(-D.R0,D.R0,-D.R0,D.R0,6.4,rs); k=(rd(Q['has'],x,y)==0)&(rd(grow_(wat,60),x,y)>0)&(rd(grow_(wat,3),x,y)==0)&(hv(x,y)>-19.8)&(gz(x,y)>.10)&(rd(tk,x,y)==0)&(rd(grow_(D.mask('road'),4),x,y)==0); x,y=x[k],y[k]; plantby(B,('willow','shrub'),(.7,.3),x,y,rs,(.6,1.1),(.5,1.),(0.,820.),-.3); B.put('river')      # 사진 밖의 강변: 물에서 60 m 안쪽에 무리 지어
    x,y=ingrid(-1500,2000,-1600,1700,4.6,rs); e=eye(x,y); wt=rd(wat,x,y)>0; bank=(rd(grow_(wat,8),x,y)>0)&~wt&(gz(x*2.3+400,y*2.3)>-.30); mead=(rd(grow_(wat,170),x,y)>0)&~wt&(hv(x,y)<-9)&(gz(x*1.9,y*1.9)>.12)&(rs.rand(len(x))<.36); k=(bank|mead)&(rd(tk,x,y)==0)&(e<1500)&(hv(x,y)>-20.4)&(rd(grow_(D.mask('road'),4),x,y)==0)&(rd(Q['W'],x,y)==0)&(rs.rand(len(x))<np.clip(1.5-e/1300,.25,1)); x,y=x[k],y[k]; n=len(x); B=Bag(); s=rs.uniform(.8,1.25,n); v=rs.randint(4,size=n)
    for i in range(4): q=v==i; B.add((reed,i),x[q],y[q],rs.rand(q.sum())*6.283,s[q],s[q]*rs.uniform(.75,1.15,q.sum()),np.clip(.5+.6*gz(x[q],y[q]),0,1),-.1)
    B.put('reed')
def reed(var):
    """갈대·물억새 한 무더기(지름 6 m 남짓): 새로 올라온 푸른 잎과 지난해의 마른 대"""
    def fn():
        rs=rng(90+var); n=760; R=3.2; b=rs.rand(n)*6.283; r=R*np.sqrt(rs.rand(n))*(1+.22*np.sin(b*3+var)+.12*np.sin(b*5+var*2)); P=np.stack([r*np.cos(b),r*np.sin(b),0*r],1); a=rs.rand(n)*6.283; pt=np.sin(P[:,0]*1.7+var)*np.sin(P[:,1]*1.9+var*3); old=rs.rand(n)<.28+.22*pt; h=np.where(old,rs.uniform(1.3,2.0,n),rs.uniform(.8,1.7,n))*(1.02-.35*(r/R)**2+.22*pt); v,f,g=L.blades(P,a,h,np.where(old,.04,.06),rs,3,.28,.8,.2); w=np.repeat(old,3); c=unit(v[f].mean(1)*[.2,.2,0]+[0,0,1.]); return v.astype('f4'),f.astype('i4'),np.where(w,12,11).astype('i1'),np.clip(g*.6+np.tile([0,.2,.4],n),0,1).astype('f4'),np.repeat(rs.rand(n),3).astype('f4'),c.astype('f4')
    return got(('reed',var),fn)
WMATS+=['w_reed','w_dry','w_oakf','w_pinef']
CITY=('tertiary','secondary','primary','residential','trunk')
def street_():
    """가로수: 큰길은 길 팀이 정한 화단 자리에, 주택가 길은 보도 바깥 녹지에. 길 이름마다 한 종류로 심는다"""
    Q=maps(); rs=rng(37); B=Bag(); G=roadgeo(); ks=('zelkova','fringe','ginkgo','bloom'); kn=lambda r:L.hash_(r['name'] or r['id'])%3; X_=[];Y_=[];K_=[]
    for r in D.ROADS:
        if r['cls'] not in CITY: continue
        p=np.array(r['p'],float); d=np.r_[0,np.cumsum(np.hypot(*np.diff(p,axis=0).T))]; u=np.arange(0,d[-1],12.); X_.append(np.interp(u,d,p[:,0])); Y_.append(np.interp(u,d,p[:,1])); K_.append(np.full(len(u),kn(r)))
    RX,RY,RK=map(np.concatenate,(X_,Y_,K_)); tk=taken(); near=grow_(D.mask('bld'),3)|(D.mask('water')>0)|grow_(D.mask('site'),1)|(D.mask('camp')>0)|Q['F']|tk; bcity=grow_(D.mask('bld'),70); ROW.update(x=np.zeros(0),y=np.zeros(0))
    def go(x,y,z,k,sc): k=np.where((k==1)&(rs.rand(len(x))<.16),3,k); plantby(B,ks,k,x,y,rs,sc,(.45,.8),z=z); ROW.update(x=np.r_[ROW['x'],x],y=np.r_[ROW['y'],y])
    if G is not None:
        x,y,z=G['trees'].T; k=clear(x,y)&fur_free(G,x,y)&(rs.rand(len(x))>.035); x,y,z=x[k],y[k],z[k]; i,_=nearest(x,y,RX,RY); yg=np.minimum(np.minimum(away(x,y,UNDER[0]),away(x,y,UNDER[1])),away(x,y,FRONT))<34; [go(x[q],y[q],z[q],RK[i][q],sc) for q,sc in((~yg,(.80,1.04)),(yg,(.52,.72))) if q.any()]      # 단지 앞길의 가로수는 아직 어리다
        x,y,h=medians(G); k=clear(x,y)&fur_free(G,x,y)&(np.minimum(away(x,y,UNDER[0]),away(x,y,UNDER[1]))>10)&(away(x,y,FRONT)>12); i,_=nearest(x[k],y[k],RX,RY); go(x[k],y[k],h[k],np.where(RK[i]==0,1,0),(.66,.84)); islands(B,G,rs)
    for r in D.ROADS:                                        # 화단이 없는 길
        if r['cls']!='residential' and(G is not None or r['cls'] not in CITY) or r['bridge'] or r['layer'] or r['name']=='국책연구원5로': continue      # 5로에는 가로수가 없다
        p=np.array(r['p'],float); d=np.r_[0,np.cumsum(np.hypot(*np.diff(p,axis=0).T))]; n=int((d[-1]-8)/8.6)
        if n<1: continue
        u=4+(d[-1]-8-(n-1)*8.6)/2+np.arange(n)*8.6; x,y=np.interp(u,d,p[:,0]),np.interp(u,d,p[:,1]); i=np.clip(np.searchsorted(d,u)-1,0,len(p)-2); t=unit(p[i+1]-p[i])
        for sd in(-1,1):
            done=np.zeros(n,bool)
            for e in(2.6,3.8,5.):
                a,b=x-t[:,1]*sd*(r['w']/2+e),y+t[:,0]*sd*(r['w']/2+e); k=~done&(rd(near,a,b)==0)&(rd(D.mask('road'),a,b)==0)&((rd(bcity,a,b)>0)|(np.hypot(a-60,b-10)<430))&clear(a,b)&(rs.rand(n)>.05); done|=k
                if k.any(): go(a[k],b[k],hv(a[k],b[k]),np.full(k.sum(),(kn(r)+1)%3),(.62,.86))
    B.put('street')
def fur_free(G,x,y):
    """정류장, 신호등, 표지판, 가로등, 보행 다리와 겹치는 나무를 뺀다"""
    k=np.ones(len(x),bool); R=dict(shelter=5.5,guide=4.,signal=3.2,sign=1.6,ped=1.6,lamp=1.5)
    for kd,r in R.items():
        p=np.array([[q[1],q[2]] for q in G['fur'] if q[0]==kd],float)
        if len(p): _,e=nearest(x,y,p[:,0],p[:,1]); k&=e>r
    for q in G['fur']:
        if q[0]=='brt': dx,dy=x-q[1],y-q[2]; c,s=math.cos(q[4]),math.sin(q[4]); k&=~((np.abs(dx*c+dy*s)<27)&(np.abs(-dx*s+dy*c)<7))
    for q in G['foot']:
        try: P=np.asarray(q['X'],float); _,e=nearest(x,y,P[:,0],P[:,1]); k&=e>float(q['w'])/2+3.
        except Exception: pass
    return k
def medians(G):
    """넓은 분리대 한가운데의 작은 나무 자리(x, y, 높이)"""
    m=G['mask']==120; T=G['trees']; X_=[]
    for p in G['med']:
        c=np.asarray(p,float); d=np.r_[0,np.cumsum(np.hypot(*np.diff(c,axis=0).T))]
        if d[-1]<40: continue
        u=np.arange(4,d[-1],1.5); q=np.stack([np.interp(u,d,c[:,0]),np.interp(u,d,c[:,1])],1); t=unit(np.stack([np.interp(u+1,d,c[:,0])-np.interp(u-1,d,c[:,0]),np.interp(u+1,d,c[:,1])-np.interp(u-1,d,c[:,1])],1)); s_=1 if np.sum(c[:-1,0]*c[1:,1]-c[1:,0]*c[:-1,1])>0 else -1; n=np.stack([-t[:,1],t[:,0]],1)*s_; w=np.zeros(len(u))
        for e in np.arange(.5,9,.5): w=np.where((w==e-.5)&(rd(m,*(q+n*(e+.4)).T)>0),e,w)           # 맞은편까지의 폭
        k=(w>=2.5)&(w<8.5); X_.append((q+n*(w*.5+.3)[:,None])[k])
    if not X_: return np.zeros(0),np.zeros(0),np.zeros(0)
    P=np.concatenate(X_); o=np.lexsort((P[:,1].round(-1),P[:,0].round(-1))); K_=[]; C={}
    for a,b in P:
        i,j=int(a//8),int(b//8)
        if all(math.hypot(a-u,b-v)>7.8 for x in(-1,0,1) for y in(-1,0,1) for u,v in C.get((i+x,j+y),())): C.setdefault((i,j),[]).append((a,b)); K_.append((a,b))
    P=np.array(K_); i,e=nearest(P[:,0],P[:,1],T[:,0],T[:,1]); k=e<26; return P[k,0],P[k,1],T[i[k],2]+.05
def islands(B,G,rs):
    """지하차도 덮개 위의 쐐기꼴 잔디섬: 넓은 곳에 큰 소나무 몇 그루, 좁은 곳에 둥글게 깎은 관목 한 줄(길 마스크의 분리대 칸에서 자리를 찾는다)"""
    m=G['mask']; T=G['trees']; S_=[]; PN=np.asarray(G.get('pine') if G.get('pine') is not None else np.zeros((0,4)),float).reshape(-1,4)      # 길 팀이 섬 안에 잡아 둔 소나무 자리(x y z 크기)
    for line,a,b in((UNDER[0],(115,-71),(165,20)),(UNDER[1],(208,92),(240,144))):
        a,b=np.array(a,float),np.array(b,float); L_=math.dist(a,b); P=np.asarray(line,float); d=np.r_[0,np.cumsum(np.hypot(*np.diff(P,axis=0).T))]; s=np.arange(0,d[-1],1.); c=np.stack([np.interp(s,d,P[:,0]),np.interp(s,d,P[:,1])],1); u=(b-a)/L_; t=(c-a)@u; c=c[(t>=1)&(t<=L_)]; v=np.array([-u[1],u[0]]); e=np.arange(-9,9.1,.5); on=np.stack([rd(m,*(c+v*q).T)==120 for q in e],1); W_=on.sum(1)*.5; mid=(on*e).sum(1)/np.maximum(on.sum(1),1); last=-9.; pines=0; q=c+v*mid[:,None]; e0=a if line is UNDER[0] else b; near_=PN[np.hypot(PN[:,0]-e0[0],PN[:,1]-e0[1])<30]; near_=near_[np.argsort(np.hypot(near_[:,0]-e0[0],near_[:,1]-e0[1]))][:6]; far=np.arange(len(c)) if line is UNDER[0] else np.arange(len(c))[::-1]
        if len(near_): S_+=[(*p[:2],1) for p in near_]; pines=9; last=float(np.hypot(near_[:,0]-e0[0],near_[:,1]-e0[1]).max())
        for k,i in enumerate(far):                                  # 터널 입구 쪽에서 시작한다
            if W_[i]>=4. and pines<5 and k-last>=(3.2 if pines%2 else 4.2): S_.append((*(q[i]+v*(W_[i]*.5-1.9)*(1 if pines%2 else -1)*.8),1)); last=k; pines+=1
            elif 1.6<=W_[i] and k-last>=(6. if last>=0 and S_ and S_[-1][2]==1 else 4.2): S_.append((*q[i],0)); last=k
    if not S_: return
    S_=np.array(S_); i,_=nearest(S_[:,0],S_[:,1],T[:,0],T[:,1]); z=roadz(S_[:,0],S_[:,1],T[i,2]); p=S_[:,2]>0; n=int(p.sum()); B.add((street,'pine',0,0),*S_[p][:,:2].T,rs.rand(n)*6.283,rs.uniform(1.12,1.38,n),tint=.6,dz=-.1,z=z[p]) if n else None
    n=int((~p).sum()); s=rs.uniform(.85,1.2,n); B.add((ballbush,0),*S_[~p][:,:2].T,rs.rand(n)*6.283,s,s*rs.uniform(.85,1.,n),rs.uniform(.6,.9,n),-.05,z[~p]) if n else None; print('  지하차도 위 잔디섬: 소나무',int(p.sum()),'둥근 관목',n)
def roadz(x,y,alt):
    """길 팀이 구운 보도·분리대의 높이. 빈칸이면 alt"""
    try:
        import re; q=open(ROOT+'/blender/sur_road.py').read(); Z=np.load(re.search(r"CACHE='([^']+)'",q)[1]+'geo_'+re.search(r"VER='([^']+)'",q)[1]+'_z.npy',mmap_mode='r'); o=np.asarray(rd(Z,x,y),float); return np.where(np.isfinite(o)&(np.abs(o-alt)<4),o,alt)
    except Exception as e: return np.asarray(alt,float)
def ballbush(var):
    """둥글게 깎은 관목(지름 1.7 m 남짓)"""
    def fn():
        rs=rng(700+var); d=sph(rs,1500); d=d[d[:,2]>-.55][:1000]; p=d*(.86+.07*np.sin(d@np.array([5.,3.,4.]))+rs.normal(0,.02,len(d)))[:,None]*[1,1,.88]+[0,0,.72]; v,f,c=cards(p,d,d,.17,rs,.62,.55); return tuple(np.asarray(q,ty) for q,ty in zip(pack([(v,f,c,0,np.clip(.35+.4*d[:,2]+rs.normal(0,.1,len(d)),0,1)),(*ball((0,0,.70),(.74,.74,.66),12,7),CORE,.0)]),('f4','i4','i1','f4','f4')))
    def pk(): V,F,mi,g,c=fn(); return V,F,mi,g,np.full(len(F),.5,'f4'),c
    return got(('ball',var),pk)
ROW={}
_RG={}
def roadgeo():
    """길 팀이 구워 둔 자료: mask(차도·보도·화단·분리대·길섶), trees(가로수 자리), pl(화단 다각형), med(분리대 다각형). 없으면 None"""
    if 'r' not in _RG:
        try:
            import re,pickle; q=open(ROOT+'/blender/sur_road.py').read(); c=re.search(r"CACHE='([^']+)'",q)[1]; v=re.search(r"VER='([^']+)'",q)[1]; f=f'{c}geo_{v}'; g=pickle.load(open(f+'.pkl','rb')); _RG['r']=dict(mask=np.asarray(Image.open(f+'_mask.png')),trees=np.load(f+'.npz')['trees'],pl=g.get('pl',[]),med=g.get('med',[]),fur=g.get('fur',[]),foot=g.get('foot',[]),pine=g.get('pine'))
        except Exception as e: print('  길 자료 없음:',type(e).__name__); _RG['r']=None
    return _RG['r']
def nearest(x,y,X,Y,k=1):
    """가장 가까운 점의 번호와 거리(나눠서 계산)"""
    I=[];E=[]
    for i in range(0,len(x),800): d=np.hypot(x[i:i+800,None]-X[None],y[i:i+800,None]-Y[None]); j=d.argmin(1); I.append(j); E.append(d[np.arange(len(j)),j])
    return np.concatenate(I),np.concatenate(E)
_TK={}
def taken():
    """다른 팀이 쓰는 자리(있는 자료만): 단지 안 길·놀이터, 운동장, 태양광 주차장, 공사장, 샛강"""
    if 'm' in _TK: return _TK['m']
    from PIL import ImageDraw
    im=Image.new('L',(D.NM,D.NM)); d=ImageDraw.Draw(im); px=lambda P:[((q[0]+D.R0)/D.PX,(q[1]+D.R0)/D.PX) for q in P]; n=0
    try:
        import sur_apt
        for _,p in sur_apt.pads():
            if len(p)>2: d.polygon(px(p),fill=255); n+=1
    except Exception as e: print('  단지 바닥 자료 없음:',type(e).__name__)
    try:
        import sur_land as SL
        for q in list(SL.COURT)+list(SL.SOLAR)+list(getattr(SL,'LOT',())):
            if isinstance(q,tuple) and len(q)>1 and q[1]=='farm': continue                       # 텃밭은 실제로 없다(숲으로 채운다)
            q=q[0] if isinstance(q,tuple) else q; d.polygon(px(q),fill=255); n+=1
        import sur_hill; [d.polygon(px(q),fill=255) for q in sur_hill.zone()]                     # 정자 언덕과 둘레 길, 정원
        d.polygon(px(SL.YARD),fill=255); p,_=SL.stream(); d.line(px(p),fill=255,width=9)
    except Exception as e: print('  땅 자료 없음:',type(e).__name__)
    r=roadgeo(); im=(np.asarray(im)>0)|poly(BARE_)
    for p,w in WALKS: im=im|poly([p],w)
    if r is not None: im=im|(r['mask']>0)
    print('  비켜 갈 자리',n); _TK['m']=im; return im
def town():
    """아파트 단지와 학교·상가 둘레의 지상 녹지"""
    Q=maps(); rs=rng(41); B=Bag(); g1=fgrid(38.,51.); im=np.zeros((D.NM,D.NM),'uint8')
    from PIL import ImageDraw
    apt=Image.new('L',(D.NM,D.NM)); d=ImageDraw.Draw(apt); [d.polygon([((x+D.R0)/D.PX,(y+D.R0)/D.PX) for x,y in b['p']],fill=255) for b in D.BLDS if b['ty'] in('apartments','dormitory')]; apt=np.asarray(apt)>0
    bad=grow_(D.mask('bld'),4)|grow_(D.mask('road'),2)|(D.mask('water')>0)|grow_(D.mask('site'),3)|grow_(D.mask('camp'),2)|Q['F']|Q['W']; pd=grow_(taken(),1)|Q['S']; za=grow_(apt,34); zb=grow_(D.mask('bld'),20)&~za
    x,y=ingrid(-1700,2300,-2100,1300,4.7,rs); fr=np.clip(1.25-eye(x,y)/1150,.34,1); a=rd(za,x,y)>0; b=rd(zb,x,y)>0; n=g1(x,y); p=np.where(a,np.clip(.58+.7*n,.15,.92),np.where(b,np.clip(.12+.5*n,0,.4),0)); k=(rs.rand(len(x))<p*fr)&(rd(bad,x,y)==0)&(rd(pd,x,y)==0)&clear(x,y); x,y=x[k],y[k]
    if len(ROW.get('x',())): c={(int(q//4),int(w//4)) for q,w in zip(ROW['x'],ROW['y'])}; k=np.array([(int(q//4),int(w//4)) not in c for q,w in zip(x,y)]); x,y=x[k],y[k]
    plantby(B,('zelkova','fringe','pine','maple','ginkgo','oak'),(.24,.20,.24,.18,.08,.06),x,y,rs,(.62,1.08),(.45,.85),mul=np.clip(eye(x,y)/1150-.05,1,1.28)); print('  단지 나무',len(x)); belt(B,rs,bad|pd,g1)
    x,y=ingrid(-1700,2300,-2100,1300,3.1,rs); e=eye(x,y); k=(rd(grow_(apt,22),x,y)>0)&(rd(grow_(D.mask('bld'),2),x,y)==0)&(rd(bad&~grow_(D.mask('bld'),4),x,y)==0)&(rd(pd,x,y)==0)&(rs.rand(len(x))<np.clip(.55-e/2400,.0,.5)*(1+g1(x*2,y*2)))&(e<760)&clear(x,y); x,y=x[k],y[k]; plantby(B,('shrub',),(1.,),x,y,rs,(.35,.62),(.5,.9),(0.,330.)); B.put('town')
def belt(B,rs,bad,g1):
    """연구단지 바깥 둘레의 조경 숲: 길과 단지 사이 비탈에 소나무와 느티나무 무리, 밑에는 떨기나무"""
    c=D.mask('camp')>0; z=grow_(c,34)&~grow_(c,3); x,y=ingrid(-190,260,-220,250,5.2,rs); n=g1(x*1.3+90,y*1.3); k=(rd(z,x,y)>0)&(rd(bad&~grow_(c,2),x,y)==0)&(rs.rand(len(x))<np.clip(.42+.95*n,.06,.92))&clear(x,y); x,y=x[k],y[k]; i,e=nearest(x,y,ROW['x'],ROW['y']) if len(ROW.get('x',())) else (None,np.full(len(x),99.)); x,y=x[e>4.2],y[e>4.2]; plantby(B,('pine','zelkova','fringe','maple'),(.38,.26,.20,.16),x,y,rs,(.72,1.12),(.5,.85))
    x,y=ingrid(-190,260,-220,250,2.6,rs); k=(rd(z,x,y)>0)&(rd(bad&~grow_(c,2),x,y)==0)&(rs.rand(len(x))<np.clip(.10+.85*g1(x*1.3+90,y*1.3),0,.6))&clear(x,y); x,y=x[k],y[k]; plantby(B,('shrub',),(1.,),x,y,rs,(.34,.70),(.45,.9),(0.,330.)); print('  단지 둘레 떨기나무',len(x))
def thicket(var,lod):
    """덤불 숲 한 무더기(지름 9 m 남짓): 크고 작은 덤불 6~9 그루와 사이의 웃자란 풀"""
    def fn():
        rs=rng(300+var); O_=[]; o=0; n=rs.randint(11,17); R=4.0
        for i in range(n):
            a=i*2.399+rs.normal(0,.4); r=R*math.sqrt((i+.3)/n)*rs.uniform(.7,1.05); s=rs.uniform(.6,1.25)*(1.2-.5*r/R); V,F,mi,g,t,c=tree1('shrub',int(rs.randint(6)),lod); O_.append((V*s+np.array([r*math.cos(a),r*math.sin(a)*.8,0]),F+o,mi,g,np.full(len(F),rs.rand()),c)); o+=len(V)
        m=int({1:800,2:200}[lod]); b=rs.rand(m)*6.283; r=(R+1.2)*np.sqrt(rs.rand(m)); P=np.stack([r*np.cos(b),r*np.sin(b)*.8,0*r],1); v,f,g=L.blades(P,rs.rand(m)*6.283,rs.uniform(.3,.8,m),np.full(m,{1:.045,2:.11}[lod]),rs,2,.45,.6,.2); O_.append((v,f+o,np.where(np.repeat(rs.rand(m)<.4,2),12,11),np.clip(g,0,1),np.repeat(rs.rand(m),2),np.tile([0,0,1.],(len(f),1))))
        V,F,mi,g,t,c=[np.concatenate(q) for q in zip(*O_)]; return V.astype('f4'),F.astype('i4'),mi.astype('i1'),g.astype('f4'),t.astype('f4'),c.astype('f4')
    return got(('thicket',var,lod),fn)
def waste():
    """빈 땅과 길섶: 무리 지은 덤불, 어린 나무"""
    Q=maps(); rs=rng(53); B=Bag(); g1=fgrid(64.,71.); g2=fgrid(17.,72.); bad=grow_(D.mask('bld'),9)|grow_(D.mask('road'),7)|(D.mask('water')>0)|grow_(D.mask('site'),7)|grow_(D.mask('camp'),7)|Q['F']|Q['W']|Q['S']|grow_(taken(),5); za=grow_(D.mask('bld'),24)
    x,y=ingrid(-2000,2300,-2200,2200,8.6,rs); e=eye(x,y); n=g1(x,y)+.55*g2(x,y); k=(e<1600)&(n>.30)&(rs.rand(len(x))<np.clip((n-.15)*1.5,0,.85))&(rd(bad,x,y)==0)&(rd(za,x,y)==0)&(hv0(x,y)>-18.5)&clear(x,y)
    x,y,n,e=x[k],y[k],n[k],e[k]; h=4.; sx,sy=(hv(x+h,y)-hv(x-h,y))/(2*h),(hv(x,y+h)-hv(x,y-h))/(2*h); m=len(x); lod=np.where(e<520,1,2); keys=[(l,v) for l in(1,2) for v in range(5)]; sc=rs.uniform(.6,1.35,m)*np.clip(.75+n*.35,.8,1.2); inst('thicket',[thicket(v,l) for l,v in keys],mx(x,y,hv(x,y)-.12,rs.rand(m)*6.283,sc,sc*rs.uniform(.7,1.15,m),sx,sy,np.where(rs.rand(m)<.5,-1.,1.)),(lod-1)*5+rs.randint(5,size=m),rs.uniform(.05,.75,m))
    q=rs.rand(m)<np.clip((n-.55)*1.1,0,.42); xx,yy=x[q]+rs.uniform(-2,2,q.sum()),y[q]+rs.uniform(-2,2,q.sum()); plantby(B,('oak','pine','willow'),(.45,.3,.25),xx,yy,rs,(.32,.72),(.2,.7),(0.,600.),-.2); B.put('waste')
def vine(var,lod):
    """칡과 덩굴이 뒤덮은 바닥 한 자락(지름 8 m 남짓): 낮고 울퉁불퉁한 녹색 덮개. 군데군데 줄기가 위로 솟는다"""
    def fn():
        rs=rng(840+var); R=4.4; q=rs.uniform(-1,1,(7,2))*R*.75; h=rs.uniform(.10,.48,7); w=rs.uniform(1.1,2.4,7); f=rs.uniform(1.3,3.4,(4,2)); ph=rs.rand(4)*6.28
        def Z(x,y): return np.maximum(.04,(.14+np.max([a*np.exp(-(((x-b[0])**2+(y-b[1])**2)/c**2)**1.4) for a,b,c in zip(h,q,w)],0)+.045*sum(np.sin(x*a[0]+y*a[1]+b) for a,b in zip(f,ph)))*np.clip(1.3-(np.hypot(x,y)/R)**2.4,0,1))
        n={1:2700,2:560}[lod]; a=rs.rand(n)*6.283; r=R*np.sqrt(rs.rand(n))*(1+.08*np.sin(a*3+var)); x,y=r*np.cos(a),r*np.sin(a); e=.2; up=rs.rand(n)**3*.42*(np.sin(x*1.3+ph[0])*np.sin(y*1.5+ph[1])>-.2); N=unit(np.stack([-(Z(x+e,y)-Z(x-e,y))/(2*e),-(Z(x,y+e)-Z(x,y-e))/(2*e),np.ones(n)],1)+rs.normal(0,.35,(n,3))); X_=[(*cards(np.stack([x,y,Z(x,y)+up],1),N,unit(N+[0,0,.6]),{1:.27,2:.64}[lod],rs,.74,.75),np.where(rs.rand(n)<.6,0,2),np.clip(.16+.9*up+.35*Z(x,y)+rs.normal(0,.14,n),0,1))]
        m=9; u=np.linspace(-R,R,m); gx,gy=np.meshgrid(u,u); V=np.stack([gx.ravel(),gy.ravel(),(Z(gx.ravel(),gy.ravel())-.12)],1); i=np.arange(m-1); I,J=np.meshgrid(i,i); F=np.stack([I+J*m,I+1+J*m,I+1+(J+1)*m,I+(J+1)*m],-1).reshape(-1,4); F=F[np.hypot(*V[F].mean(1)[:,:2].T)<R*.93]; X_.append((V,F,np.tile([0,0,1.],(len(F),1)),UND,.2))
        o=0; V=[];F=[];M_=[];G=[];C=[]
        for v,f_,c,mi,g in X_: V.append(v); F.append(f_+o); o+=len(v); M_.append(np.broadcast_to(mi,len(f_))); G.append(np.broadcast_to(np.asarray(g,float),len(f_))); C.append(c)
        V,F,mi,g,c=[np.concatenate(k) for k in(V,F,M_,G,C)]; return V.astype('f4'),F.astype('i4'),mi.astype('i1'),g.astype('f4'),np.full(len(F),rs.rand(),'f4'),c.astype('f4')
    return got(('kudzu',var,lod),fn)
def slope(x,y,h=3.): return (hv(x+h,y)-hv(x-h,y))/(2*h),(hv(x,y+h)-hv(x,y-h))/(2*h)
def scrub():
    """깎아 고른 산자락 비탈: 덩굴이 바닥을 덮고 무릎~가슴 높이 덤불이 무리 지으며 억새와 어린 나무가 드물게 선다"""
    Q=maps(); rs=rng(67); B=Bag(); g1=fgrid(46.,81.); g2=fgrid(15.,82.); no=grow_(D.mask('bld'),4)|grow_(taken(),2)|(D.mask('road')>0)|grow_(D.mask('site'),2); z=(Q['S']&~Q['F']&~no); zf=(Q['S']|(grow_(Q['S'],9)&Q['F']))&~no; F6=grow_(Q['F'],7); fl=lambda m:np.where(rs.rand(m)<.5,-1.,1.); lodn=lambda x,y:np.where(eye(x,y)<430,1,2)
    x,y=ingrid(-60,420,-600,260,5.0,rs,.42); k=rd(zf,x,y)>0; x,y=x[k],y[k]; m=len(x); l=lodn(x,y); sx,sy=slope(x,y); s=rs.uniform(.78,1.2,m); inst('vine',[vine(v,q) for q in(1,2) for v in range(5)],mx(x,y,hv(x,y)-.05,rs.rand(m)*6.283,s,s*rs.uniform(.7,1.5,m),sx,sy,fl(m)),(l-1)*5+rs.randint(5,size=m),np.clip(.85+.35*g1(x,y)+rs.normal(0,.10,m),.35,1))
    x,y=ingrid(-60,420,-600,260,4.6,rs); e=g1(x*1.3+50,y*1.3)+.7*g2(x,y); k=(rd(zf,x,y)>0)&(rs.rand(len(x))<np.clip(.44+.95*e+.35*(rd(F6,x,y)>0),.10,.92)); x,y,e=x[k],y[k],e[k]; m=len(x); l=lodn(x,y); sx,sy=slope(x,y); s=rs.uniform(.38,.92,m)*np.clip(1+.35*e,.8,1.25); inst('scrub',[thicket(v,q) for q in(1,2) for v in range(5)],mx(x,y,hv(x,y)-.12,rs.rand(m)*6.283,s,s*rs.uniform(.75,1.25,m),sx,sy,fl(m)),(l-1)*5+rs.randint(5,size=m),np.clip(.78+.3*e+rs.normal(0,.13,m),.25,1)); print('  덤불 비탈: 덤불',m)
    x,y=ingrid(-60,420,-600,260,5.6,rs); k=(rd(z,x,y)>0)&(rs.rand(len(x))<np.clip(.02+.7*g2(x+300,y-200),0,.38)); x,y=x[k],y[k]; v=rs.randint(4,size=len(x)); s=rs.uniform(.38,.72,len(x))
    for i in range(4): q=v==i; B.add((reed,i),x[q],y[q],rs.rand(q.sum())*6.283,s[q],s[q]*rs.uniform(.8,1.15,q.sum()),.8,-.1)
    x,y=ingrid(-60,420,-600,260,9.5,rs); k=(rd(z,x,y)>0)&(rs.rand(len(x))<np.where(rd(grow_(Q['F'],14),x,y)>0,.34,np.where((y<-122)&(y>-225)&(x<262),.20,.05))); x,y=x[k],y[k]; plantby(B,('oak','pine','willow'),(.5,.28,.22),x,y,rs,(.26,.50),(.4,.85),(0.,520.),-.15); B.put('sapling'); print('  덤불 비탈: 어린 나무',len(x))
PARTS=dict(forest=forest,river=river,street=street_,town=town,waste=waste,scrub=scrub)
def stamp():
    """배치가 기대는 것들의 도장: 이 파일, 지도, 땅·길·아파트 팀의 자료가 바뀌면 다시 심는다"""
    import hashlib,glob,re; h=hashlib.md5()
    for f in('sur_wood.py','sur_data.py','area.py','sur_apt.py'): p=__file__ if f=='sur_wood.py' else f'{ROOT}/blender/{f}'; q=open(p).read() if os.path.exists(p) else '-'; h.update(re.sub(r'(?s)# =+ 재질\n.*?# =+ 놓기\n','',q).encode())      # 색만 바꾸면 다시 심지 않는다
    if os.path.exists(p:=f'{ROOT}/blender/sur_land.py'): q=open(p).read(); h.update(''.join(re.findall(r"(?m)^(?:YARD|COURT|SOLAR|LOT|VER|CACHE)[^\n]*",q)).encode())
    try: import sur_land as SL; h.update(repr([getattr(SL,k,None) for k in('YARD','COURT','SOLAR','LOT','VER')]).encode())      # 여러 줄에 걸친 목록까지
    except Exception: pass
    r=roadgeo(); [h.update(q if isinstance(q,bytes) else np.ascontiguousarray(q).tobytes()) for q in((r['mask'],np.round(r['trees'],1),*[np.round(m,1) for m in r['med']],repr([list(map(str,q[:5])) for q in r['fur']]).encode()) if r else ())]; [h.update(f'{os.path.basename(f)}{os.path.getsize(f)}'.encode()) for f in sorted(glob.glob(f'{os.path.dirname(CACHE)}/land/h_*.npz'))[-1:]]
    import sur_hill; h.update(repr(sur_hill.zone()).encode())                                  # 정자 언덕의 자리가 바뀌면 다시 심는다
    h.update(os.environ.get('WOODH','').encode()); return h.hexdigest()[:12]
def proto(n):
    """이름 → 메시(배치를 되살릴 때)"""
    q=n.split('.0')[0] if n.startswith('w_') else n
    if q.startswith('w_'): return got(tuple(q[2:].split('_')),lambda:(_ for _ in()).throw(RuntimeError('메시 없음 '+q)))
    k=q.split('_'); return L.plant('hedge',int(k[2]),1.2,.55,.55) if k[1]=='hedge' else L.tree(k[1],int(k[2][0]))
def build(parts=None):
    import time,pickle; global REC
    if area.Hg is None: area.ground()
    D.load(); mats(); EDGE.clear(); MES.clear(); ps=os.environ.get('WOOD') or parts or ','.join(PARTS); ps=ps.split(',') if isinstance(ps,str) else ps; k=stamp()
    for p in ps:
        t=time.time(); f=f'{CACHE}/place_{p}_{k}.pkl'
        if os.path.exists(f):
            try:
                R=pickle.load(open(f,'rb')); [inst(n,[proto(m) for m in ms],a,i,q) for n,ms,a,i,q in R]; (graves(rng(77)) if p=='forest' else None); [ROW.update(x=a[:,0,3].astype(float),y=a[:,1,3].astype(float)) for n,_,a,_,_ in R if n=='street']; print('wood',p,'(저장본)',round(time.time()-t,1),'초',flush=True); continue
            except Exception as e: print('  저장본을 못 써 다시 심는다:',e)
        REC=[]; PARTS[p]()
        import glob; os.makedirs(CACHE,exist_ok=True)
        for q in glob.glob(f'{CACHE}/place_{p}_*.pkl'):          # 하루 넘은 옛 배치는 지운다
            try: (os.remove(q) if time.time()-os.path.getmtime(q)>86400 else None)
            except OSError: pass
        if len(ps)==len(PARTS): pickle.dump(REC,open(f+f'.{os.getpid()}','wb'),4); os.replace(f+f'.{os.getpid()}',f)
        REC=None; print('wood',p,round(time.time()-t,1),'초',flush=True)
if __name__=='__main__': print('시험은 campus.py 의 ONLY=sur_wood 로')
