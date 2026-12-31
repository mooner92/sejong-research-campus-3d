"""단지 조경과 광장: 포장, 대계단, 인공 지반(데크), 구름다리 지붕, 뜰, 물, 정자, 표석, 나무, 가로등
===============================================================================
build(parts=None)   전부 만든다. parts 또는 환경변수 LAND 로 일부만: ground(땅·주차장·앞뜰), garden(집현원), deck(계단·데크·상점), street(가로수)
after()             campus.build 가 땅·길·나무·어린이집을 놓은 뒤에 부른다: 단지 남동쪽 끝(s 180)에서 한누리대로 보도까지의 잔디밭(roadside), 4로로 가는 보행로의 동쪽 갈래(eastwalk).
                    둘 다 놓인 길 메시에서 보도 높이를 읽어 잇으므로 길을 다시 구워도 고칠 것이 없다. 비탈 위에 놓을 때는 DZ(높이 함수)를 걸면 pave·lawn·flat·sweep·T·bed 가 그 면을 따라간다
                    모든 물체는 facade.put 으로 놓고 b='land' 로 묶인다(컬렉션 T_land). k 는 land·tree·rail·panel·roof·col·bay·room, u 는 대계단에서 바깥으로 퍼지는 순서
[다른 모듈이 쓸 것]
  H(s,t)            그 자리의 바닥 높이(m). 사람·차를 놓을 때 쓴다. build() 뒤에 불러야 계단과 잔디 둔덕 높이까지 맞다
  STALLS            주차 칸 가운데 [(s,t,방향)]. 방향은 앞머리가 보는 각(s,t 좌표)
  ZD=4.02           데크 바닥. B동 1층 로비와 만난다.  HH=5.5 다목적홀 옥상
  tree(kind,var,leaf)   나무 메시(원점은 밑동, 높이 m). zelkova 느티나무 7.4~9.6, fringe 이팝나무 5.6~6.9, bloom 꽃 핀 이팝나무, maple 단풍나무 3.4~4.6, pine 소나무 5.6~7.8, bansong 반송 1.9
                        leaf='l_leafr' 붉은 단풍. 거리의 가로수나 숲에도 그대로 놓을 수 있다(인스턴스). 먼저 plantmats()
  plant(kind,var,..)    hedge(L,W,H) azalea(R,H) azaler(R,H) reed(R,H) lirio(R) turf(S)
[자리] (s,t). 앞 도로 s<-38 | 앞 보도 | 맞이마당 잔디 s -32..8, t 45..82(물 마당 t 63..77, 표석 -20.5,53.6) | A동 앞 야외 주차장 s -31..13, t -25..32(가장자리 한 줄씩, 가운데 등 맞댄 두 줄) | 단지 진입로 t -47.6..-37
  아래 광장 s 9..44 | 대계단 s 30..44, t 35..58(27단, 참 2곳) | 데크 밑 통로 s 44..52, t 58..65 | 다목적홀 s 36..72, t 65.3..90.7(B동 벽까지), 앞뜰 s 24..36 | 데크 s 44..100, t 30..90 | 선큰 정원 s 54..71, t 43.5..61.5 | 상점과 구름다리 지붕 s 88..101, t 24..90
  정원 쪽 계단 t 53..59.4 | 옆 계단 s 89.6..97.2, t 17.8..30.2 | 지하 주차장 출입구 s 103..123, t 34..42 | 정자 137,45 | 물 s 133..143, t 51..76 | 집현원 s 101..180, t 25..120
[나무] 가지는 빈 자리를 채워 가며 자라는 방식(space colonization)으로 뻗고, 잎은 한 장씩 메시다(느티나무 약 5만 장). 만든 결과는 CACHE 에 남겨 다시 쓴다. 모양을 바꾸면 VER 를 올린다
[포장] 블록 하나가 면 하나다. 색은 면 속성 tc, 줄눈과 모서리는 재질이 그린다. pave(영역, 색 함수, 줄 간격, 블록 길이, 엇갈림, 각도)
===============================================================================
"""
from lib import *
import facade as K, exterior as X, os
from assets import pbr, PH
CACHE='/srv/render/ext2/landbake'; VER='a5'
rng=np.random.RandomState
# ================================================================ 식물: 가지 뼈대와 잎
def unit(v): return v/np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1e-9)
def npmesh(name,V,F,mi,mats,uv=None,face=None,smooth=None):
    """numpy 배열로 사각형 메시를 만든다. V(n,3) F(m,4) mi(m) uv(m,4,2) face={속성이름:(m,)}"""
    me=bpy.data.meshes.new(name); m=len(F); me.vertices.add(len(V)); me.vertices.foreach_set('co',np.asarray(V,'f4').ravel()); me.loops.add(m*4); me.loops.foreach_set('vertex_index',np.asarray(F,'i4').ravel()); me.polygons.add(m); me.polygons.foreach_set('loop_start',np.arange(0,m*4,4)); me.polygons.foreach_set('material_index',np.asarray(mi,'i4'))
    if uv is not None: me.uv_layers.new(name='UVMap').data.foreach_set('uv',np.asarray(uv,'f4').ravel())
    for k,a in(face or {}).items(): me.attributes.new(k,'FLOAT','FACE').data.foreach_set('value',np.asarray(a,'f4'))
    for q in mats: me.materials.append(M[q] if isinstance(q,str) else q)
    if smooth is not None: me.polygons.foreach_set('use_smooth',np.asarray(smooth,bool))
    me.update(calc_edges=True); return me
def colonize(A,P0,par0,D,di,dk,rs,trop=(0,0,.12),jit=.10,it=160):
    """공간 채우기 성장: 빈 자리(A)를 향해 가지가 뻗고, 닿은 자리는 지운다"""
    P=[np.array(p,float) for p in P0]; par=list(par0); A=np.array(A,float); near=np.full(len(A),1e9); nid=np.zeros(len(A),int); new=list(range(len(P))); kids={}
    for _ in range(it):
        if not len(A): break
        Q=np.array([P[i] for i in new])
        for c in range(0,len(Q),400):
            d=np.linalg.norm(A[:,None]-Q[None,c:c+400],axis=2); j=d.argmin(1); m=d[np.arange(len(A)),j]; u=m<near; near[u]=m[u]; nid[u]=np.array(new)[c+j[u]]
        kp=near>dk; A,near,nid=A[kp],near[kp],nid[kp]; ac=near<di
        if not ac.any(): break
        ids,iv=np.unique(nid[ac],return_inverse=True); S=np.zeros((len(ids),3)); PP=np.array([P[i] for i in ids]); np.add.at(S,iv,unit(A[ac]-PP[iv])); S=unit(unit(S)+np.array(trop)+rs.normal(0,jit,S.shape)); new=[]
        for i,s in zip(ids,S):
            q=P[i]+s*D
            if any(np.linalg.norm(P[k]-q)<.45*D for k in kids.get(i,())): continue
            kids.setdefault(i,[]).append(len(P)); new.append(len(P)); P.append(q); par.append(int(i))
        if not new: break
    return np.array(P),np.array(par)
def radii(P,par,tip,e,trunk=None):
    n=len(P); a=np.zeros(n); kid=np.zeros(n,int)
    for i in range(n):
        if par[i]>=0: kid[par[i]]+=1
    for i in range(n-1,-1,-1):
        if kid[i]==0: a[i]=tip**e
        if par[i]>=0: a[par[i]]+=a[i]
    r=a**(1/e)
    if trunk: k=(trunk/r[0]); w=np.clip((r-tip)/(r[0]-tip),0,1); r=r*(1+(k-1)*w)
    return r,kid
def wood(P,par,r,rs,rmin=0.,smooth=2,flare=1.35,uvs=.55):
    """뼈대 → 둥근 가지 메시(굵기에 따라 면 수를 달리함). uv: 둘레·길이(m)/uvs"""
    n=len(P); ch=[[] for _ in range(n)]
    for i in range(n):
        if par[i]>=0: ch[par[i]].append(i)
    V=[];F=[];UV=[];off=0; st=[0]+[i for i in range(1,n) if par[i]<0]; stack=[(s,None) for s in st]
    while stack:
        i,pr=stack.pop(); L=[pr] if pr is not None else []; q=i
        while True:
            L.append(q); k=[c for c in ch[q] if r[c]>=rmin]
            if not k: break
            k.sort(key=lambda c:-r[c]); stack+=[(c,q) for c in k[1:]]; q=k[0]
        if len(L)<2: continue
        X_=P[L].copy(); R=r[L].copy()
        if pr is not None: R[0]=min(R[0],R[1]*1.25)
        for _ in range(smooth):
            if len(X_)>2: X_[1:-1]=.25*X_[:-2]+.5*X_[1:-1]+.25*X_[2:]
        if pr is None and X_[0][2]<.05: R[0]*=flare; R[1]*=1+(flare-1)*.25
        s=12 if R.max()>.07 else 8 if R.max()>.03 else 5 if R.max()>.012 else 3; T=unit(np.gradient(X_,axis=0)); u=np.cross(T[0],[.31,.87,.38]); u/=np.linalg.norm(u); a=np.arange(s+1)*2*np.pi/s; ln=np.r_[0,np.cumsum(np.linalg.norm(np.diff(X_,axis=0),axis=1))]; W=[]
        for k in range(len(X_)):
            u=u-T[k]*(u@T[k]); u/=np.linalg.norm(u); w=np.cross(T[k],u); W.append(X_[k]+R[k]*(np.cos(a[:s])[:,None]*u+np.sin(a[:s])[:,None]*w))
        V.append(np.concatenate(W)); m=len(X_); j=np.arange(s); jn=(j+1)%s; c=2*np.pi*max(R.mean(),.01)
        for k in range(m-1): F.append(np.stack([j+k*s,jn+k*s,jn+(k+1)*s,j+(k+1)*s],1)+off); UV.append(np.stack([np.stack([j/s*c,np.full(s,ln[k])],1),np.stack([(j+1)/s*c,np.full(s,ln[k])],1),np.stack([(j+1)/s*c,np.full(s,ln[k+1])],1),np.stack([j/s*c,np.full(s,ln[k+1])],1)],1)/uvs)
        off+=m*s
    return np.concatenate(V),np.concatenate(F),np.concatenate(UV)
def shoots(P,par,r,kid,rs,n,rmax,ln=(.18,.36),side=.7,droop=.16,follow=.6):
    """잎이 달리는 잔가지: 가는 가지의 마디에서 비스듬히 나와 살짝 처진다 → 시작, 방향, 길이"""
    c=np.nonzero((r<rmax)&(par>=0))[0]; w=np.where(kid[c]==0,3.,1.); i=c[rs.choice(len(c),n,p=w/w.sum())]; d=unit(P[i]-P[par[i]]); q=rs.normal(0,1,(n,3)); q[:,2]*=.45; q=unit(q); d=unit(d*follow+q*side+np.array([0,0,-droop])); o=P[par[i]]+(P[i]-P[par[i]])*rs.rand(n)[:,None]; return o,d,rs.uniform(*ln,n)
def sprays(o,d,L,rs,step,size,asp=.5,ang=52,flat=.30,curl=.18,every=1.):
    """잔가지를 따라 두 줄로 어긋나게 달린 잎(마디마다 좌우 교대). 잎 하나 = 접힌 사각형 둘 → V,F,끝쪽 정도"""
    k=np.maximum(2,(L/step).astype(int)); I=np.repeat(np.arange(len(L)),k); j=np.concatenate([np.arange(q) for q in k]); t=(j+.6)/k[I]
    if every<1: m=rs.rand(len(I))<every; I,j,t=I[m],j[m],t[m]
    n=len(I); D=d[I]; up=np.array([0,0,1.]); s=unit(np.cross(up,D)+rs.normal(0,.05,(n,3))); g=np.where(j%2==0,1.,-1.)[:,None]; a=np.radians(ang+rs.normal(0,14,n))[:,None]*(1-.45*t[:,None]); ax=unit(D*np.cos(a)+s*g*np.sin(a)+np.stack([np.zeros(n),np.zeros(n),rs.normal(-.12,.2,n)],1)); nr=unit(np.cross(ax,s*g)*g*0+up+rs.normal(0,flat,(n,3))); w=unit(np.cross(nr,ax)); nr=np.cross(ax,w)
    base=o[I]+D*(L[I]*t)[:,None]-up*(.10*(L[I]*t)**2/np.maximum(L[I],.01))[:,None]; z=(size*rs.uniform(.72,1.22,n)*(1-.25*np.abs(t-.45)))[:,None]; b=z*asp*.5; c=z*curl
    V=np.stack([base,base+ax*z*.30+w*b*.92+nr*b*.38,base+ax*z*.70+w*b*.74+nr*(b*.22-c*.35),base+ax*z-nr*c,base+ax*z*.70-w*b*.74+nr*(b*.22-c*.35),base+ax*z*.30-w*b*.92+nr*b*.38],1).reshape(-1,3); f=np.arange(n)[:,None]*6; F=np.stack([f+np.array([0,3,2,1]),f+np.array([0,5,4,3])],1).reshape(-1,4); return V,F,np.repeat(t,2)
def stars(o,d,L,rs,step,size):
    """단풍잎: 다섯 갈래(가운데가 길고 양옆이 짧음). 갈래 하나 = 사각형 하나"""
    k=np.maximum(2,(L/step).astype(int)); I=np.repeat(np.arange(len(L)),k); t=(np.concatenate([np.arange(q) for q in k])+.6)/k[I]; n=len(I); up=np.array([0,0,1.]); s=unit(np.cross(up,d[I])); g=np.where(rs.rand(n)<.5,1.,-1.)[:,None]; ax=unit(d[I]*.5+s*g*.8+rs.normal(0,.25,(n,3))+up*-.25); nr=unit(up+rs.normal(0,.32,(n,3))); w=unit(np.cross(nr,ax)); nr=np.cross(ax,w); base=o[I]+d[I]*(L[I]*t)[:,None]; z=size*rs.uniform(.75,1.2,n); V=[]
    for a,l in((0,1.),(48,.86),(-48,.86),(98,.56),(-98,.56)):
        c,q=math.cos(math.radians(a)),math.sin(math.radians(a)); u=ax*c+w*q; v=w*c-ax*q; e=(z*l)[:,None]; V.append(np.stack([base,base+u*e*.45-v*e*.15,base+u*e-nr*e*.16,base+u*e*.45+v*e*.15],1))
    V=np.stack(V,1).reshape(-1,3); return V,np.arange(len(V)).reshape(-1,4),np.repeat(t,5)
def needles(o,d,rs,n,ln=.10,w=.0032,sl=.11):
    """솔잎 다발: 짧은 가지 둘레에 앞으로 벌어진 바늘잎 n 개"""
    m=len(o); I=np.repeat(np.arange(m),n); k=len(I); t=rs.rand(k)**.8; D=d[I]; e=unit(np.cross(D,rs.normal(0,1,(k,3)))); a=np.radians(rs.uniform(22,68,k)*(1.12-.5*t))[:,None]; ax=unit(D*np.cos(a)+e*np.sin(a)+np.array([0,0,.25])); b=o[I]+D*(sl*t)[:,None]; L=(ln*rs.uniform(.75,1.15,k))[:,None]; s=unit(np.cross(ax,rs.normal(0,1,(k,3))))*w*.5; V=np.stack([b-s,b+s,b+ax*L+s*.45,b+ax*L-s*.45],1).reshape(-1,3); return V,np.arange(k*4).reshape(-1,4),np.repeat(rs.rand(m),n)
def petals(o,rs,n,r=.075,ln=.026,w=.0055):
    """이팝나무 꽃송이: 가늘고 흰 꽃잎이 소복이 모인 뭉치"""
    m=len(o); I=np.repeat(np.arange(m),n); k=len(I); q=unit(rs.normal(0,1,(k,3)))*np.array([1,1,.75]); b=o[I]+q*(r*rs.rand(k)**.45)[:,None]; ax=unit(q+rs.normal(0,.6,(k,3))+np.array([0,0,-.25])); s=unit(np.cross(ax,rs.normal(0,1,(k,3))))*w*.5; L=ln*rs.uniform(.7,1.3,k)[:,None]; V=np.stack([b-s,b+s,b+ax*L+s*.6,b+ax*L-s*.6],1).reshape(-1,3); return V,np.arange(k*4).reshape(-1,4),np.repeat(rs.rand(m),n)
def crown(rs,n,z0,z1,rad,seed,lump=.24,hole=-.16,sc=.75,base=.35):
    """수관 안의 점: 높이별 반지름 rad(h)에 굴곡을 주고, 노이즈로 빈틈을 만들어 뭉게뭉게 나뉜 덩어리로"""
    out=[]
    while len(out)<n:
        q=rs.rand(4000,4); h=q[:,0]; a=q[:,1]*2*np.pi; z=z0+(z1-z0)*h
        for i in range(4000):
            R=rad(h[i])*(1+lump*noise.noise(Vector((math.cos(a[i])*1.3+seed*7.1,math.sin(a[i])*1.3,z[i]*.55)))*1.6); p=(math.cos(a[i])*R*(base+(1-base)*q[i,2])**.6,math.sin(a[i])*R*(base+(1-base)*q[i,2])**.6,z[i])
            if noise.noise(Vector((p[0]*sc,p[1]*sc,p[2]*sc*1.25+seed*3.3)))>hole: out.append(p)
            if len(out)>=n: break
    return np.array(out)
def stem(rs,h,lean=.05,bend=.06,D=.2):
    """줄기: 바닥에서 h 까지 조금 휘어 오르는 마디"""
    m=max(2,int(h/D)); a=rs.rand()*6.28; t=np.linspace(0,1,m+1); x=lean*h*t+bend*np.sin(t*3.1+rs.rand()*2)*t; y=bend*np.sin(t*4.3+rs.rand()*6)*t; return np.stack([x*math.cos(a)-y*math.sin(a),x*math.sin(a)+y*math.cos(a),t*h],1)
def limbs(P,par,rs,n,at,ln,up,D=.2,rise=.02,phase=0.):
    """굵은 가지 n 개를 미리 심는다. up: 세운 각도(수직에서 벌어진 도)"""
    for i in range(n):
        j=at[i%len(at)]; a=phase+i*2.4+rs.uniform(-.35,.35); th=math.radians(up*rs.uniform(.75,1.25)); d=np.array([math.sin(th)*math.cos(a),math.sin(th)*math.sin(a),math.cos(th)]); q=P[j].copy(); k=j
        for _ in range(int(ln*rs.uniform(.8,1.15)/D)): d=unit(d+rs.normal(0,.075,3)+np.array([0,0,rise])); q=q+d*D; P.append(q); par.append(k); k=len(P)-1
def grow(kind,var,lod=0):
    """나무 한 그루의 (V,F,재질번호,uv,g). 재질 0 껍질, 1 잎, 2 꽃"""
    rs=rng(hash_(kind,var)); r_=lambda a,b:rs.uniform(a,b); flower=None
    if kind=='zelkova':                                       # 느티나무: 낮은 갈래에서 부챗살처럼 벌어지는 수관
        H=(7.4,8.6,9.6)[var%3]; f=r_(1.9,2.3); W=H*.40; T=stem(rs,f,.03,.05); P=list(T); par=[-1]+list(range(len(T)-1)); n=len(T); limbs(P,par,rs,6,[n-1,n-1,n-2,n-1,n-3,n-2],H*.36,30,rise=.035)
        A=crown(rs,3000,f+.4,H,lambda h:W*(.46+.95*h-.90*h**2.5),var+1.,.40,-.10,.60); P,par=colonize(A,P,par,.17,1.5,.27,rs,(0,0,.06)); r,kid=radii(P,par,.0033,2.35,.0105*H)
        o,d,L=shoots(P,par,r,kid,rs,8200,.0085,(.20,.42),.78,.18); leaf=sprays(o,d,L,rs,.036,.092,.50,50,.34)
    elif kind=='fringe' or kind=='bloom':                     # 이팝나무: 곧은 줄기, 달걀꼴 수관, 두껍고 큰 잎(bloom 은 흰 꽃이 핀 것)
        H=(6.2,6.9,5.6)[var%3]; f=r_(1.9,2.2); W=H*.31; T=stem(rs,H*.72,.02,.07); P=list(T); par=[-1]+list(range(len(T)-1)); n=len(T); at=[int(n*q) for q in(.42,.5,.56,.62,.7,.78,.86,.47,.66)]; limbs(P,par,rs,9,at,H*.22,48,rise=.05)
        A=crown(rs,2300,f,H,lambda h:W*(.60+1.70*h-2.05*h*h),var+11.,.34,-.13,.80); P,par=colonize(A,P,par,.16,1.3,.25,rs,(0,0,.10)); r,kid=radii(P,par,.004,2.35,.0105*H)
        o,d,L=shoots(P,par,r,kid,rs,4300 if kind=='fringe' else 2900,.0095,(.16,.30),.8,.02,.7); leaf=sprays(o,d,L,rs,.036,.098,.50,56,.42,.12)
        if kind=='bloom': e=o+d*L[:,None]; out=np.hypot(e[:,0],e[:,1])/W+np.clip((e[:,2]-f)/(H-f),0,1); s=np.argsort(-(out+rs.rand(len(e))*.5))[:1700]; flower=petals(e[s]+np.array([0,0,.04]),rs,44,.095,.034,.0075)
    elif kind=='maple':                                       # 단풍나무: 밑에서 갈라진 여러 줄기, 옆으로 층진 잎
        H=(3.9,4.6,3.4)[var%3]; T=stem(rs,.5,.02,.03,.12); P=list(T); par=[-1]+list(range(len(T)-1)); n=len(T); limbs(P,par,rs,4,[n-1,n-2,n-1,n-2],H*.42,30,.12,.0); W=H*.52
        A=crown(rs,1700,H*.32,H,lambda h:W*(.72+.75*h-1.15*h*h),var+21.,.25,-.12,1.1); A[:,2]=.5*A[:,2]+.5*(np.round(A[:,2]/.55)*.55)+rs.normal(0,.10,len(A)); P,par=colonize(A,P,par,.12,1.0,.19,rs,(0,0,.0)); r,kid=radii(P,par,.0028,2.35,.014*H)
        o,d,L=shoots(P,par,r,kid,rs,4400,.007,(.12,.26),.85,.06); leaf=stars(o,d,L,rs,.042,.070)
    elif kind=='pine' or kind=='bansong':                     # 소나무: 굽은 붉은 줄기, 층층이 뜬 솔잎 구름. bansong 은 밑동부터 갈라진 둥근 소나무
        if kind=='pine':
            H=(6.6,7.8,5.6)[var%3]; m=int(H/.2); t=np.linspace(0,1,m+1); a=rs.rand()*6.28; b=H*.055; x=b*np.sin(t*5.2+rs.rand()*3)*t**.7+t*H*r_(.02,.09); y=b*np.cos(t*4.1+rs.rand()*3)*t; T=np.stack([x*math.cos(a)-y*math.sin(a),x*math.sin(a)+y*math.cos(a),t*H*.92],1); T-=T[0]; P=list(T); par=[-1]+list(range(len(T)-1)); A=[]
            for i in range(11):                               # 솔잎 층: 줄기를 감아 오르며 위로 갈수록 짧다
                q=.46+.50*i/10; c=T[min(int(q*m),m)]; g=i*2.4+rs.uniform(-.4,.4); R=H*.28*(1.12-.80*((q-.46)/.54)**1.4)*r_(.7,1.12); zc=r_(-.10,.28)
                for u in range(3): w=(R*.30+.24)*r_(.8,1.15); e=g+rs.uniform(-.55,.55); ctr=c+np.array([math.cos(e)*R*r_(.45,.95),math.sin(e)*R*r_(.45,.95),zc+r_(-.06,.08)]); z=unit(rs.normal(0,1,(75,3)))*rs.rand(75)[:,None]**.4; A.append(ctr+z*np.array([w,w,.13+.06*w]))
            A.append(T[-1]+unit(rs.normal(0,1,(170,3)))*np.array([.7,.7,.28])); A=np.concatenate(A); tr=.0145*H
        else:
            H=1.7; P=[np.array([0,0,0.]),np.array([0,0,.12])]; par=[-1,0]; limbs(P,par,rs,8,[1],.9,42,.1,.03); z=unit(rs.normal(0,1,(1500,3))); z[:,2]=np.abs(z[:,2]); A=z*(rs.rand(1500)[:,None]**.25)*np.array([1.35,1.35,1.5])+np.array([0,0,.15]); tr=.09
        P,par=colonize(A,P,par,.13,1.6 if kind=='pine' else .8,.17,rs,(0,0,.05)); r,kid=radii(P,par,.005,2.3,tr); e=np.nonzero(kid==0)[0]; o,d,L=shoots(P,par,r,kid,rs,2100 if kind=='pine' else 1250,.012,(.08,.18),.55,-.95,.4)
        leaf=needles(np.concatenate([P[e],o+d*L[:,None]*.6]),np.concatenate([unit(P[e]-P[par[e]]+np.array([0,0,1.1])),d]),rs,44,.115)
    v,f,uv=wood(P,par,r,rs,.0 if kind!='zelkova' else .0036,uvs=.8 if 'pine' in kind else .55); V=[v];F=[f];mi=[np.zeros(len(f),int)];UV=[uv];G=[np.zeros(len(f))]
    for k,q in((1,leaf),(2,flower)):
        if q is None: continue
        a,b,g=q; F.append(b+sum(map(len,V))); V.append(a); mi.append(np.full(len(b),k)); UV.append(np.zeros((len(b),4,2))); z=a[b[:,0]]; G.append(np.clip(.55*g+.45*np.clip((z[:,2]-z[:,2].min())/np.ptp(z[:,2]),0,1),0,1))
    return np.concatenate(V),np.concatenate(F),np.concatenate(mi),np.concatenate(UV),np.concatenate(G)
def hash_(*k): import hashlib; return int(hashlib.md5(repr(k).encode()).hexdigest()[:8],16)
def baked(key,fn):
    """만드는 데 오래 걸리는 식물 메시는 디스크에 남긴다"""
    p=f'{CACHE}/{VER}_'+'_'.join(map(str,key))+'.npz'
    if os.path.exists(p): z=np.load(p); return [z[k] for k in('V','F','mi','uv','g')]
    q=fn(); os.makedirs(CACHE,exist_ok=True); t=f'{p}.{os.getpid()}.npz'; np.savez(t,V=q[0].astype('f4'),F=q[1].astype('i4'),mi=q[2].astype('i1'),uv=q[3].astype('f4'),g=q[4].astype('f4')); os.replace(t,p); return q
BARK=dict(zelkova='l_bark',fringe='l_bark2',bloom='l_bark2',maple='l_bark3',pine='l_barkp',bansong='l_barkp'); LEAF=dict(zelkova='l_leaf',fringe='l_leaf2',bloom='l_leaf2',maple='l_leafm',pine='l_needle',bansong='l_needle')
def tree(kind='zelkova',var=0,leaf=None):
    """나무 메시. kind: zelkova 느티나무, fringe 이팝나무, bloom 꽃 핀 이팝나무, maple 단풍나무, pine 소나무, bansong 반송. leaf 로 잎 재질을 바꾼다(l_leafr 붉은 단풍)"""
    k=('tree',kind,var,leaf)
    if k not in CA or CA[k].name not in bpy.data.meshes: V,F,mi,uv,g=baked(('tree',kind,var),lambda:grow(kind,var)); CA[k]=npmesh('_'.join(map(str,('l',)+k[1:3])),V,F,mi,[BARK[kind],leaf or LEAF[kind],'l_petal'],uv,dict(g=g),mi==0)
    return CA[k]
CA={}
# ---------------------------------------------------------------- 관목, 풀
def rosettes(p,nr,rs,n,size,asp=.42,open_=48,jit=.5):
    """가지 끝에 둥글게 모여 달린 잎 n 장(회양목·철쭉·사철나무)"""
    m=len(p); I=np.repeat(np.arange(m),n); k=len(I); N=unit(nr[I]+rs.normal(0,.28,(k,3))); e=unit(np.cross(N,rs.normal(0,1,(k,3)))); a=np.radians(rs.normal(open_,14,k))[:,None]; ax=unit(N*np.cos(a)+e*np.sin(a)); w=unit(np.cross(ax,N)+rs.normal(0,.12,(k,3))); nn=np.cross(w,ax); b=p[I]-N*(size*jit*rs.rand(k))[:,None]; z=(size*rs.uniform(.7,1.25,k))[:,None]; q=z*asp*.5
    V=np.stack([b,b+ax*z*.35+w*q*.9+nn*q*.35,b+ax*z*.74+w*q*.72+nn*q*.2,b+ax*z-nn*z*.06,b+ax*z*.74-w*q*.72+nn*q*.2,b+ax*z*.35-w*q*.9+nn*q*.35],1).reshape(-1,3); f=np.arange(k)[:,None]*6; return V,np.stack([f+np.array([0,1,2,3]),f+np.array([0,3,4,5])],1).reshape(-1,4),np.repeat(rs.rand(m),n*2)
def join(parts):
    V=[];F=[];MI=[];G=[];o=0
    for v,f,g,m in parts: V.append(v); F.append(np.asarray(f)+o); o+=len(v); MI.append(np.full(len(f),m)); G.append(np.broadcast_to(g,len(f)))
    F=np.concatenate(F); return np.concatenate(V),F,np.concatenate(MI),np.zeros((len(F),4,2)),np.concatenate(G)
def blob(rx,ry,h,nl=10,nh=6,k=.86,rs=None,z0=0.):
    """잎 안쪽을 어둡게 채우는 속 덩어리"""
    a=np.arange(nl)*2*np.pi/nl; t=np.linspace(0,1,nh); V=np.array([[rx*k*math.cos(b)*math.cos(q*1.45),ry*k*math.sin(b)*math.cos(q*1.45),z0+h*k*math.sin(q*1.45)] for q in t for b in a]); F=[(i+j*nl,(i+1)%nl+j*nl,(i+1)%nl+(j+1)*nl,i+(j+1)*nl) for j in range(nh-1) for i in range(nl)]; return V,np.array(F)
def g_hedge(L,W,H,rs):
    """다듬은 생울타리 한 토막: 상자 모양이되 윗면이 조금 울퉁불퉁하고 새순이 삐져나온다"""
    A=[W*L,2*H*L,2*H*W]; n=int(sum(A)*560); q=rs.rand(n,3); f=rs.choice(3,n,p=np.array(A)/sum(A)); s=np.where(rs.rand(n)<.5,-1.,1.); z=np.zeros(n); P=np.zeros((n,3)); N=np.zeros((n,3)); top=f==0; a=f==1; b=f==2
    P[top]=np.stack([(q[top,0]-.5)*L,(q[top,1]-.5)*W,np.full(top.sum(),H)],1); N[top]=(0,0,1); P[a]=np.stack([(q[a,0]-.5)*L,s[a]*W/2,q[a,1]**.85*H],1); N[a]=np.stack([0*s[a],s[a],0*s[a]+.35],1); P[b]=np.stack([s[b]*L/2,(q[b,0]-.5)*W,q[b,1]**.85*H],1); N[b]=np.stack([s[b],0*s[b],0*s[b]+.35],1)
    c=np.array([L,W,2*H])/2-.10; ce=np.array([0,0,0]); d=P-ce; ov=np.maximum(np.abs(d)-c,0); m=(ov>0).sum(1)>1; P[m]=(np.sign(d)*np.minimum(np.abs(d),c)+unit(ov)*np.sign(d)*.10)[m]
    P+=unit(N)*np.array([.022*noise.noise(Vector((p[0]*4+L*9,p[1]*4,p[2]*4+H*5)))*2.2+abs(rs.normal(0,.014)) for p in P])[:,None]; v,fc,g=rosettes(P,unit(N),rs,6,.036,.46,46); g=np.clip(g*.6+np.repeat(np.clip(P[:,2]/H,0,1)*.4*(N[:,2]>.5),12),0,1)
    k=.075; x,y=L/2-(.0 if L>.7 else k),W/2-k; B=np.array([(-x,-y,0),(x,-y,0),(x,y,0),(-x,y,0),(-x,-y,H-k),(x,-y,H-k),(x,y,H-k),(-x,y,H-k)]); return join([(v,fc,g,0),(B,np.array([(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]),0.,1)])
def g_azalea(R,H,rs,dens=1.):
    """철쭉 무더기: 가는 줄기가 비치는 느슨한 덩어리, 가지 끝마다 잎이 모인다"""
    n=int(430*dens*R*R/.2); a=rs.rand(n)*6.283; h=rs.rand(n)**.62; z=H*(.22+.78*h)*(1-.28*rs.rand(n)**2); rr=R*np.sqrt(np.clip(1-(z/H-.38)**2*1.5,.05,1))*(.55+.45*rs.rand(n)**.5)*(1+.16*np.sin(a*3+R*40)+.1*np.sin(a*5+H*31)); P=np.stack([rr*np.cos(a),rr*np.sin(a),z*(1+.13*np.sin(a*2+rr*9))],1); N=unit(np.stack([np.cos(a)*.75,np.sin(a)*.75,.5+h],1)); v,f,g=rosettes(P,N,rs,7,.05,.36,54); g=np.clip(g*.5+np.repeat(h*.5,14),0,1)
    m=int(90*dens); i=rs.choice(n,min(m,n),replace=False); b=np.stack([P[i,0]*.28,P[i,1]*.28,np.zeros(len(i))],1); T=P[i]; md=(b+T)/2+np.stack([P[i,0]*.12,P[i,1]*.12,np.zeros(len(i))],1); s=unit(np.cross(T-b,rs.normal(0,1,(len(i),3))))*.0035; tv=np.stack([b-s*1.6,b+s*1.6,md+s,md-s,T+s*.5,T-s*.5],1).reshape(-1,3); q=np.arange(len(i))[:,None]*6; tf=np.concatenate([q+np.array([0,1,2,3]),q+np.array([3,2,4,5])]); bv,bf=blob(R,R,H*.8,10,5,.52,z0=H*.16); return join([(v,f,g,0),(tv,tf,0.,2),(bv,bf,0.,1)])
def blades(P,a,ln,w,rs,seg=2,lean=.5,bend=.9,tip=.12):
    """풀잎: 마디마다 더 숙는 가는 띠"""
    n=len(P); dx=np.stack([np.cos(a),np.sin(a),0*a],1); sd=np.stack([-np.sin(a),np.cos(a),0*a],1); th=lean*rs.rand(n); X_=[P]; p=P.copy()
    for k in range(seg): t=th+bend*((k+.5)/seg)**1.3*rs.uniform(.6,1.3,n); p=p+(dx*np.sin(t)[:,None]+np.array([0,0,1.])*np.cos(t)[:,None])*(ln/seg)[:,None]; X_.append(p)
    W=[w*(1-(1-tip)*(k/seg)**1.6) for k in range(seg+1)]; V=np.stack([q for k in range(seg+1) for q in(X_[k]-sd*np.asarray(W[k]).reshape(-1,1)/2,X_[k]+sd*np.asarray(W[k]).reshape(-1,1)/2)],1).reshape(-1,3); o=np.arange(n)[:,None]*(2*seg+2); F=np.stack([o+np.array([2*k,2*k+1,2*k+3,2*k+2]) for k in range(seg)],1).reshape(-1,4); g=np.repeat((ln-ln.min())/max(np.ptp(ln),1e-6),seg); return V,F,g
def g_reed(R,H,rs,n=230,plume=26):
    """억새·갈대 포기: 길게 휘는 잎과 은빛 이삭"""
    r=R*np.sqrt(rs.rand(n))*.6; b=rs.rand(n)*6.283; P=np.stack([r*np.cos(b),r*np.sin(b),0*r],1); a=b+rs.normal(0,.7,n); L=[(*blades(P,a,H*rs.uniform(.55,1.1,n),np.full(n,.011),rs,5,.30,1.15,.1),0)]
    if plume:
        i=rs.choice(n,plume); h=H*rs.uniform(1.05,1.35,plume); v,f,g=blades(P[i],a[i],h,np.full(plume,.006),rs,4,.14,.22,.6); L.append((v,f,g,0)); top=(v.reshape(plume,10,3)[:,8]+v.reshape(plume,10,3)[:,9])/2; m=70; I=np.repeat(np.arange(plume),m); t=rs.rand(plume*m); D=unit(top-(v.reshape(plume,10,3)[:,6]+v.reshape(plume,10,3)[:,7])/2); q=top[I]+D[I]*((t-.75)*.26)[:,None]; ax=unit(D[I]*1.1+unit(rs.normal(0,1,(len(I),3)))*.55+np.array([0,0,-.15])); s=unit(np.cross(ax,rs.normal(0,1,(len(I),3))))*.0022; e=q+ax*(.075*(1.1-t*.6))[:,None]; L.append((np.stack([q-s,q+s,e+s*.6,e-s*.6],1).reshape(-1,3),np.arange(len(I)*4).reshape(-1,4),t,3))
    return join(L)
def g_turf(S,rs,dens=5200,h=.034,w=.0050):
    """잔디 한 판(S x S m): 짧은 잎, 드문드문 웃자란 잎"""
    n=int(S*S*dens); P=np.stack([(rs.rand(n)-.5)*S,(rs.rand(n)-.5)*S,np.zeros(n)],1); q=np.array([noise.noise(Vector((p[0]*2.2+S,p[1]*2.2,3.))) for p in P[::4]]).repeat(4)[:n]; ln=h*(rs.uniform(.55,1.2,n)+.5*np.clip(q,-.4,1))*np.where(rs.rand(n)<.02,1.7,1.); a=rs.rand(n)*6.283; dx=np.stack([np.cos(a),np.sin(a)],1)*(ln*rs.uniform(.1,.85,n))[:,None]; sd=np.stack([-np.sin(a),np.cos(a)],1)*w/2; b=P.copy(); V=np.stack([np.c_[P[:,:2]-sd,P[:,2]-.008],np.c_[P[:,:2]+sd,P[:,2]-.008],np.c_[P[:,:2]+dx*.45+sd*.7,ln*.62],np.c_[P[:,:2]+dx,ln*.9]],1).reshape(-1,3); return V,np.arange(4*n).reshape(-1,4),np.zeros(n,int),np.zeros((n,4,2)),np.clip(rs.rand(n)*.7+q*.5+.1,0,1)
def g_cone(R,H,rs):
    """원뿔 모양으로 자란 작은 상록수(주차장 줄 끝)"""
    n=int(1500*R*H); a=rs.rand(n)*6.283; h=1-np.sqrt(rs.rand(n)); rr=R*(1-h)**.8*(1+.10*np.sin(a*5+h*9)+rs.normal(0,.05,n)); z=.10+h*(H-.10); P=np.stack([rr*np.cos(a),rr*np.sin(a),z],1); N=unit(np.stack([np.cos(a),np.sin(a),.75+0*a],1)); v,f,g=rosettes(P,N,rs,6,.055,.26,44); m=12; q=np.arange(m)*2*np.pi/m
    B=np.concatenate([np.stack([R*.86*np.cos(q),R*.86*np.sin(q),0*q+.12],1),np.stack([R*.5*np.cos(q),R*.5*np.sin(q),0*q+H*.45],1),np.stack([.02*np.cos(q),.02*np.sin(q),0*q+H*.93],1)]); F=np.array([(i+m*j,(i+1)%m+m*j,(i+1)%m+m*(j+1),i+m*(j+1)) for j in(0,1) for i in range(m)]); return join([(v,f,g,0),(B,F,0.,1)])
PL=dict(cone=['l_hedge','l_core','l_twig'],hedge=['l_hedge','l_core','l_twig'],azalea=['l_azal','l_core','l_twig'],azaler=['l_azalr','l_core','l_twig'],reed=['l_reed','l_core','l_twig','l_plume'],lirio=['l_lirio'],turf=['l_turf'])
def plant(kind,var=0,*a):
    """관목·풀 메시. hedge(L,W,H) 생울타리 토막, azalea/azaler(R,H) 철쭉(붉은 잎), reed(R,H) 억새, lirio(R) 맥문동, turf(S) 잔디 판"""
    k=(kind,var)+tuple(a)
    if k not in CA or CA[k].name not in bpy.data.meshes:
        rs=rng(hash_(k)); fn=dict(cone=lambda:g_cone(*a,rs),hedge=lambda:g_hedge(*a,rs),azalea=lambda:g_azalea(*a,rs),azaler=lambda:g_azalea(*a,rs,.8),reed=lambda:g_reed(*a,rs),lirio=lambda:join([(*blades(np.c_[(rs.rand(260,2)-.5)*a[0]*2.,np.zeros(260)],rs.rand(260)*6.283,rs.uniform(.16,.32,260),np.full(260,.009),rs,3,.5,1.4,.15),0)]),turf=lambda:g_turf(*a,rs))[kind]; V,F,mi,uv,g=baked(k,fn); CA[k]=npmesh('l_'+'_'.join(map(str,k)),V,F,mi,PL[kind],None,dict(g=g))
    return CA[k]
# ================================================================ 재질
def leafmat(name,c0,c1,c2,trans=.36,rough=.46,spec=.45,warm=1.25,jo=.06,big=0.):
    """잎: 장마다 색이 다르고(c0~c1) 가지 끝(g)은 새순 색(c2), 뒤에서 빛이 비친다"""
    if name in M: return M[name]
    m=mat(name,c0,rough,spec=spec); N,p=nt(m); G=N.n('ShaderNodeNewGeometry'); r=G.outputs['Random Per Island']; g=N.n('ShaderNodeAttribute',{'attribute_name':'g'}).outputs['Fac']; ob=N.n('ShaderNodeObjectInfo').outputs['Random']
    c=N.mix(r,hexc(c0),hexc(c1)); q=N.math('MULTIPLY',N.math('POWER',g,2.2),N.math('ADD',.35,N.math('MULTIPLY',N.math('FRACT',N.math('MULTIPLY',r,17.3)),.65))); c=N.mix(q,c,hexc(c2)); v=N.math('ADD',1-jo,N.math('MULTIPLY',ob,2*jo)); c=N.n('ShaderNodeHueSaturation',Hue=N.math('ADD',.5-.012,N.math('MULTIPLY',N.math('FRACT',N.math('MULTIPLY',ob,7.7)),.024)),Saturation=1.,Value=v,Color=c).outputs[0]
    if big: w=G.outputs['Position']; c=K._vm(N,'MULTIPLY',c,N.ramp(N.math('ADD',N.math('MULTIPLY',N.noise(w,.16,4.,.6),.6),N.math('MULTIPLY',N.noise(w,1.1,3.,.6),.4)),[(.34,1-big),(.50,1.),(.64,1+big*.8)]))      # 자리마다 조금씩 다른 잔디 색
    c=N.mix(N.math('MULTIPLY',G.outputs['Backfacing'],.35),c,N.n('ShaderNodeHueSaturation',Saturation=.72,Value=1.35,Color=c).outputs[0]); N.t.links.new(c,p.inputs['Base Color']); o=[n for n in N.t.nodes if n.type=='OUTPUT_MATERIAL'][0]
    if trans: tl=N.n('ShaderNodeBsdfTranslucent',Color=N.n('ShaderNodeHueSaturation',Hue=.488,Saturation=1.12,Value=warm,Color=c).outputs[0]); N.t.links.new(N.n('ShaderNodeMixShader',i0=trans,i1=p.outputs[0],i2=tl.outputs[0]).outputs[0],o.inputs[0])
    return m
def bark(name,tex,sat,val,top=None,tint=None):
    """껍질: 가지를 따라 감긴 uv. top 을 주면 위로 갈수록 그 색(소나무의 붉은 줄기)"""
    if name in M: return M[name]
    m=mat(name,'#ffffff',.8,spec=.25); N,p=nt(m); uv=N.n('ShaderNodeUVMap').outputs[0]; T=PH+'tex/'+tex
    def im(s,cs): x=N.n('ShaderNodeTexImage',Vector=uv); x.image=bpy.data.images.load(f'{T}_{s}.jpg',check_existing=True); x.image.colorspace_settings.name=cs; return x.outputs[0]
    c=N.n('ShaderNodeHueSaturation',Saturation=sat,Value=val,Color=im('diff','sRGB')).outputs[0]
    if tint: c=K._vm(N,'MULTIPLY',c,hexc(tint)[:3])
    if top: z=N.n('ShaderNodeSeparateXYZ',i0=N.n('ShaderNodeTexCoord').outputs['Object']).outputs[2]; f=N.n('ShaderNodeMapRange',Value=z,**{'From Min':1.6,'From Max':4.2}).outputs[0]; c=N.mix(N.math('MULTIPLY',f,.72),c,K._vm(N,'MULTIPLY',N.n('ShaderNodeHueSaturation',Saturation=.5,Value=2.1,Color=c).outputs[0],hexc(top)[:3]))
    N.t.links.new(c,p.inputs['Base Color']); h=N.n('ShaderNodeSeparateColor',i0=im('nor','Non-Color')).outputs[1]; N.t.links.new(N.n('ShaderNodeBump',Strength=.7,Distance=.012,Height=h).outputs[0],p.inputs['Normal']); return m
def plantmats():
    leafmat('l_leaf','#35541f','#527534','#7d9c48'); leafmat('l_leaf2','#2f5023','#4a6f33','#7a9a4a',.30,.36); leafmat('l_leafm','#4a6a2a','#6c8a38','#9aa84a',.42); leafmat('l_leafr','#4a1a18','#642822','#86402c',.38,.55,.22,warm=1.35); leafmat('l_needle','#2f4a25','#476433','#6d8a45',.12,.5)
    leafmat('l_petal','#e9e8dc','#f4f3ea','#fbfaf4',.45,.6,.3,1.); leafmat('l_hedge','#2c4a1c','#456a2a','#86a03f',.28,.34); leafmat('l_azal','#3d5a26','#5b7a34','#94a84c',.32,.42); leafmat('l_azalr','#5a3426','#7a4a30','#9a6a3c',.32,.45); leafmat('l_reed','#5f7a3c','#84974f','#a9a566',.35,.5); leafmat('l_plume','#c9b79a','#dccdb2','#e8dfc9',.45,.7,.2,1.1); leafmat('l_lirio','#2f4f24','#47682f','#5d7f3c',.25,.4)
    leafmat('l_turf','#5a6429','#7f8239','#a89d56',.30,.55,.35,jo=.015,big=.20); mat('l_core','#1b2811',1.,spec=0.); mat('l_twig','#6a5644',.85,spec=.2)
    bark('l_bark','japanese_zelkova_bark',.55,.62); bark('l_bark2','japanese_zelkova_bark',.35,.55); bark('l_bark3','trident_maple_bark',.55,1.9); bark('l_barkp','pine_bark',.75,1.05,'#c98a5e')
_vm=K._vm
def granite(name,c0,c1,grain=95.,rough=.62,spec=.4,dirt=.16,contrast=1.):
    """석재: 알갱이, 장마다 다른 색, 흘러내린 때"""
    if name in M: return M[name]
    m=mat(name,c0,rough,spec=spec); N,p=nt(m); h=K._hash(N); o=N.n('ShaderNodeTexCoord').outputs['Object']; w=N.n('ShaderNodeNewGeometry').outputs['Position']; k=N.ramp(N.noise(o,grain,2.,.75),[(.33,1-.40*contrast),(.5,1.),(.68,1+.20*contrast)]); d=N.ramp(N.noise(w,.55,5.,.65),[(.32,1-dirt),(.62,1.03)])
    N.t.links.new(_vm(N,'MULTIPLY',_vm(N,'MULTIPLY',N.mix(h[0],hexc(c0),hexc(c1)),k),d),p.inputs['Base Color']); N.t.links.new(N.n('ShaderNodeBump',Strength=.18,Distance=.002,Height=N.noise(o,grain*1.4,2.)).outputs[0],p.inputs['Normal']); return m
def woodmat(name,c0,c1,rough=.55,ax=(1.4,26.,26.)):
    if name in M: return M[name]
    m=mat(name,c0,rough); N,p=nt(m); h=K._hash(N); o=N.n('ShaderNodeTexCoord').outputs['Object']; v=N.n('ShaderNodeVectorMath',{'operation':'MULTIPLY'},i0=o); v.inputs[1].default_value=ax; g=N.ramp(N.noise(_vm(N,'ADD',v.outputs[0],_vm(N,'SCALE',N.n('ShaderNodeCombineXYZ',i0=h[0],i1=h[1],i2=h[2]).outputs[0],sc=30.)),1.,5.,.6),[(.3,.68),(.52,1.),(.72,1.2)]); N.t.links.new(_vm(N,'MULTIPLY',N.mix(h[1],hexc(c0),hexc(c1)),g),p.inputs['Base Color']); return m
def hardmats():
    # 바닥 블록: 면마다 적힌 색(tc) x 장마다 차이 x 알갱이 x 때. 줄눈과 깎인 모서리는 uv(블록 가운데서 잰 거리)와 hs(반폭)로 그린다
    m=mat('l_pave','#999999',.8,spec=.32); N,p=nt(m); G=N.n('ShaderNodeNewGeometry'); w=G.outputs['Position']; r=G.outputs['Random Per Island']; q=N.n('ShaderNodeSeparateXYZ',i0=N.n('ShaderNodeUVMap',{'uv_map':'UVMap'}).outputs[0]); h=N.n('ShaderNodeSeparateXYZ',i0=N.n('ShaderNodeUVMap',{'uv_map':'hs'}).outputs[0]); d=N.math('MINIMUM',N.math('SUBTRACT',h.outputs[0],N.math('ABSOLUTE',q.outputs[0])),N.math('SUBTRACT',h.outputs[1],N.math('ABSOLUTE',q.outputs[1])))
    J=N.n('ShaderNodeMapRange',{'interpolation_type':'SMOOTHSTEP'},Value=d,**{'From Min':.0015,'From Max':.0045}).outputs[0]; jit=N.math('ADD',.87,N.math('MULTIPLY',r,.24)); sp=N.ramp(N.noise(w,150.,2.,.75),[(.32,.76),(.5,1.),(.70,1.20)]); dt=N.ramp(N.noise(w,.33,6.,.62),[(.30,.80),(.50,.98),(.72,1.06)]); st_=N.ramp(N.noise(w,2.3,4.,.7),[(.26,.80),(.36,1.)])
    c=N.n('ShaderNodeAttribute',{'attribute_name':'tc'}).outputs['Color']; c=_vm(N,'SCALE',c,sc=jit); c=_vm(N,'MULTIPLY',_vm(N,'MULTIPLY',_vm(N,'MULTIPLY',c,sp),dt),st_); c=N.mix(J,_vm(N,'MULTIPLY',c,(.34,.31,.27)),c); N.t.links.new(c,p.inputs['Base Color'])
    hh=N.math('ADD',N.math('MULTIPLY',N.n('ShaderNodeMapRange',{'interpolation_type':'SMOOTHSTEP'},Value=d,**{'From Min':0.,'From Max':.009}).outputs[0],1.),N.math('MULTIPLY',N.noise(w,170.,2.),.22)); tl=_vm(N,'SCALE',_vm(N,'SUBTRACT',N.n('ShaderNodeTexWhiteNoise',{'noise_dimensions':'1D'},W=N.math('MULTIPLY',r,913.)).outputs[1],(.5,.5,.5)),sc=.022); b=N.n('ShaderNodeBump',Strength=.85,Distance=.005,Height=hh).outputs[0]; N.t.links.new(_vm(N,'NORMALIZE',_vm(N,'ADD',b,tl)),p.inputs['Normal']); N.t.links.new(N.math('ADD',.66,N.math('MULTIPLY',r,.16)),p.inputs['Roughness'])
    granite('l_gl','#b9b5ad','#c8c3b9'); granite('l_gb','#b3a797','#c3b8a8',90.,dirt=.24); granite('l_gbr','#93887a','#a59a8b',90.,dirt=.3); granite('l_gd','#4b4d50','#5c5e61',80.,.42); granite('l_gm','#7d7f80','#8f9090',85.,.5)
    pbr('l_asph','asphalt_02',3.2,rough=1.05,bump=1.2,sat=.25,val=1.05); pbr('l_soil','forest_ground_06',2.6,rough=1.1,bump=2.,sat=.75,val=1.05); pbr('l_peb','clean_pebbles',1.6,rough=.9,bump=2.5,sat=.35,val=.62); pbr('l_wall','japanese_stone_wall',2.6,rough=1.,bump=3.,sat=.5,val=1.5,tint='#e2d2bd')
    # 잔디 밑바탕: 실사 잔디 결에 큰 얼룩(풀잎이 없는 먼 곳에서는 이것만 보인다)
    m=mat('l_lawn','#5d7a35',.95,spec=.15); N,p=nt(m); w=N.n('ShaderNodeNewGeometry').outputs['Position']
    def im(s_,t): x=N.n('ShaderNodeTexImage',Vector=N.n('ShaderNodeMapping',Vector=w,Scale=(1/s_,)*3).outputs[0]); x.image=bpy.data.images.load(f'{PH}tex/{t}_diff.jpg',check_existing=True); return x.outputs[0]
    c=N.mix(N.ramp(N.noise(w,.4,4),[(.4,0.),(.6,1.)]),im(2.1,'leafy_grass'),im(3.7,'leafy_grass')); g=N.n('ShaderNodeSeparateColor',i0=c).outputs[1]; c=N.ramp(N.math('ADD',N.math('MULTIPLY',g,1.7),N.math('MULTIPLY',N.math('SUBTRACT',N.noise(w,.9,5.,.65),.5),.7)),[(.12,'#2a3112'),(.42,'#454c1d'),(.80,'#60622b')]); N.t.links.new(_vm(N,'MULTIPLY',c,N.ramp(N.noise(w,.12,5,.6),[(.3,.84),(.7,1.12)])),p.inputs['Base Color'])
    mat('l_line','#dcdbd4',.6); mat('l_yel','#c98a2e',.65); mat('l_blk','#15171a',.38,.3,spec=.4); mat('l_dgr','#2c2f33',.4,.4); mat('l_red','#a8261e',.4); K.metal('l_rail','#7d7a76',.36,.85,jit=.02,streak=0,tilt=.002,wave=0); mat('l_rubber','#1b1b1c',.8)
    woodmat('l_wood','#5c4033','#70503f'); woodmat('l_wood2','#4e2417','#66301e',.45,(26.,26.,1.2)); woodmat('l_post','#b07a45','#bd8850',.55,(20.,20.,1.)); woodmat('l_prop','#8b7357','#a48c6e',.8,(20.,20.,1.4)); mat('l_burlap','#8d7650',.95); granite('l_giwa','#33373c','#454a50',60.,.55,dirt=.3); mat('l_cream','#d9d3c4',.8); K.metal('l_seamm','#a9acac',.42,.55,jit=.03,streak=.1); pbr('l_mem','brushed_concrete',3.4,rough=1.1,bump=.3,sat=.10,val=2.1,tint='#ece6da'); mat('l_brick','#a06a4a',.85)
    
    for nm_,c_,see,cast in(('l_lens','#ffe0b0',15,520),('l_lampw','#ffe6c6',60,1500),('l_upl','#ffe2ba',14,1100)):                     # 눈에 보이는 밝기(see)와 주변을 비추는 세기(cast)를 따로 준다
        m=mat(nm_,c_,.4,emit=1.); N,p=nt(m); L_=N.n('ShaderNodeLightPath').outputs['Is Camera Ray']; N.t.links.new(N.math('ADD',cast,N.math('MULTIPLY',L_,see-cast)),p.inputs['Emission Strength']); m.cycles.emission_sampling='FRONT_BACK'
    # 물: 어두운 바닥이 비치는 잔잔한 수면
    m=mat('l_water','#0f1a17',.03,spec=.6); N,p=nt(m); w=N.n('ShaderNodeNewGeometry').outputs['Position']; N.t.links.new(N.n('ShaderNodeBump',Strength=.10,Distance=.05,Height=N.math('ADD',N.noise(w,1.7,3.),N.math('MULTIPLY',N.noise(w,7.,2.),.25))).outputs[0],p.inputs['Normal']); N.t.links.new(N.ramp(N.noise(w,.35,4.),[(.35,'#0c1512'),(.7,'#22301f')]),p.inputs['Base Color'])
    # 자연석: 실사 바위 결 + 누런 쇳물 얼룩
    pbr('l_rock','rock_boulder_dry',1.9,rough=1.,bump=2.2,sat=.35,val=1.25)
    for nm_,ir in(('l_stone',1.),('l_stoneb',2.3)):
     m=mat(nm_,'#b9b2a6',.72,spec=.3); N,p=nt(m); o=N.n('ShaderNodeTexCoord').outputs['Object']; x=N.n('ShaderNodeTexImage',{'projection':'BOX','projection_blend':.3},Vector=N.n('ShaderNodeMapping',Vector=o,Scale=(.42,)*3).outputs[0]); x.image=bpy.data.images.load(PH+'tex/rock_boulder_dry_diff.jpg',check_existing=True); tx=N.n('ShaderNodeHueSaturation',Saturation=.12,Value=1.0,Color=x.outputs[0]).outputs[0]
     c=N.mix(.46,N.ramp(N.noise(o,1.1,6.,.6),[(.3,'#a59e93'),(.55,'#bdb6aa'),(.75,'#cbc5ba')]),tx); z=N.n('ShaderNodeSeparateXYZ',i0=o).outputs; iron=N.math('MULTIPLY',N.ramp(N.noise(N.n('ShaderNodeMapping',Vector=o,Scale=(1.,1.,.42)).outputs[0],.95,4.,.55),[(.50,0.),(.66,1.)]),N.ramp(N.math('MULTIPLY',z[2],.25),[(.10,.85),(.50,.16)])); c=N.mix(N.math('MINIMUM',N.math('MULTIPLY',iron,ir),.85),c,N.mix(N.noise(o,3.,3.),hexc('#b98350'),hexc('#c9a27a'))); N.t.links.new(_vm(N,'MULTIPLY',c,N.ramp(N.noise(o,85.,3.,.7),[(.3,.84),(.6,1.06)])),p.inputs['Base Color']); N.t.links.new(N.n('ShaderNodeBump',Strength=.5,Distance=.02,Height=N.math('ADD',N.noise(o,5.5,6.,.65),N.math('MULTIPLY',N.noise(o,60.,3.),.12))).outputs[0],p.inputs['Normal'])
# ================================================================ 배치 도구 (s,t 좌표)
FST=Matrix.Translation((O[0],O[1],0))@Matrix.Rotation(ANG,4,'Z'); CTR=(52.,60.)
def uu(s,t): return min(math.hypot(s-CTR[0],t-CTR[1])/150.,1.)            # 조립 순서: 대계단에서 바깥으로 번진다
DZ=None                                                                       # 바닥이 기운 자리의 높이 함수 DZ(s,t). 걸어 두면 P() 로 놓는 것이 모두 그 면을 따른다
def _drape(me,s,t):
    """넓은 면(포장·잔디·흙·경계석)은 점마다 높이를 옮기고, 잔디 판과 생울타리는 기울인다"""
    n=me.name.split('.')[0]
    if n in('l_pv','l_flat','l_sw','l_lawn') and not me.users:
        c=np.empty(len(me.vertices)*3,'f4'); me.vertices.foreach_get('co',c); c=c.reshape(-1,3); c[:,2]+=DZ(s+c[:,0],t+c[:,1])-DZ(s,t); me.vertices.foreach_set('co',c.ravel()); me.update()
    elif n.startswith(('l_turf','l_hedge')): e=.6; return Vector((0,0,1)).rotation_difference(Vector((-float(DZ(s+e,t)-DZ(s-e,t))/2/e,-float(DZ(s,t+e)-DZ(s,t-e))/2/e,1)).normalized()).to_matrix().to_4x4()
def P(me,s,t,z=0.,rot=0.,k='land',u=None,sc=1.,lg=None,mx=None):
    tl=_drape(me,s,t) if DZ else None; z=z+float(DZ(s,t)) if DZ else z
    m=FST@Matrix.Translation((s,t,z))@Matrix.Rotation(rot,4,'Z')
    if tl is not None: m=FST@Matrix.Translation((s,t,z))@tl@Matrix.Rotation(rot,4,'Z')
    if mx is not None: m=m@mx
    if lg is None and any(q and q.name.split('.')[0] in('l_lens','l_lampw','l_upl') for q in me.materials): lg='city'      # 등은 시간대별 밝기를 따른다
    if sc!=1: m=m@(Matrix.Scale(sc,4) if not isinstance(sc,tuple) else Matrix.Diagonal((*sc,1)))
    return K.put(me,m,'land',0,k,uu(s,t) if u is None else u,lg=lg)
def E_(s0,t0,s1,t1): return K.Edge(st(s0,t0),st(s1,t1),'land',uu(s0,t0),uu(s1,t1))      # 바깥 = 진행 방향의 오른쪽
def clip(P_,ax,lim,keep):
    o=[]; n=len(P_)
    for i in range(n):
        a,b=P_[i],P_[(i+1)%n]; ia,ib=(a[ax]-lim)*keep>=0,(b[ax]-lim)*keep>=0
        if ia: o.append(a)
        if ia!=ib: q=(lim-a[ax])/(b[ax]-a[ax]); o.append((a[0]+(b[0]-a[0])*q,a[1]+(b[1]-a[1])*q))
    return o
def crect(P_,x0,x1,y0,y1):
    for ax,l,k in((0,x0,1),(0,x1,-1),(1,y0,1),(1,y1,-1)):
        P_=clip(P_,ax,l,k)
        if len(P_)<3: return []
    return P_
def pip(x,y,p):
    x=np.asarray(x,float); y=np.asarray(y,float); o=np.zeros(x.shape,bool); n=len(p)
    for i in range(n):
        a,b=p[i],p[(i+1)%n]
        if a[1]==b[1]: continue
        o^=((a[1]>y)!=(b[1]>y))&(x<(b[0]-a[0])*(y-a[1])/(b[1]-a[1])+a[0])
    return o
def pdist(x,y,p):
    """다각형 변까지의 거리"""
    x=np.asarray(x,float); y=np.asarray(y,float); D=np.full(x.shape,1e9)
    for i in range(len(p)):
        a,b=np.array(p[i],float),np.array(p[(i+1)%len(p)],float); d=b-a; L=d@d
        if L<1e-9: continue
        q=np.clip(((x-a[0])*d[0]+(y-a[1])*d[1])/L,0,1); D=np.minimum(D,np.hypot(x-a[0]-d[0]*q,y-a[1]-d[1]*q))
    return D
def area2(p): return sum(p[i][0]*p[(i+1)%len(p)][1]-p[(i+1)%len(p)][0]*p[i][1] for i in range(len(p)))
def ccw(p): p=[tuple(map(float,q)) for q in p]; return p if area2(p)>0 else p[::-1]
def arc(cx,cy,r,a0,a1,n=12,ry=None): return [(cx+r*math.cos(math.radians(a0+(a1-a0)*i/n)),cy+(ry or r)*math.sin(math.radians(a0+(a1-a0)*i/n))) for i in range(n+1)]
def rnd(p,r=1.,n=5):
    """모서리를 둥글린 다각형"""
    o=[]; p=ccw(p)
    for i in range(len(p)):
        a,b,c=[np.array(p[(i+j)%len(p)]) for j in(-1,0,1)]; u,v=a-b,c-b; q=min(r,np.linalg.norm(u)*.45,np.linalg.norm(v)*.45); A,C=b+u/np.linalg.norm(u)*q,b+v/np.linalg.norm(v)*q; o+=[tuple((1-t)**2*A+2*t*(1-t)*b+t*t*C) for t in np.linspace(0,1,n)]
    return o
def rect(s0,s1,t0,t1): return [(s0,t0),(s1,t0),(s1,t1),(s0,t1)]
_FP=None
def footst():
    """건물 바닥 외곽선(s,t). A동은 유리 상자·로비·별채"""
    global _FP
    if _FP is None: _FP={k:ccw([to_st(*q) for q in p]) for k,p in X.footprints().items()}; _FP['A1']=ccw([(26.4,-38.),(87.2,-41.2),(87.2,-16.6),(71.2,-16.6),(71.2,13.3),(26.4,13.3)]); _FP['A2']=rect(41.1,83.5,13.4,29.9)
    return _FP
def clear_of(s,t,m=2.):
    """건물에서 m 미터 이상 떨어졌는지(나무·시설 놓기). A동은 떠 있는 매스와 캐노피 밑도 비운다"""
    if (-4<s<24 and -8<t<16.5) or(18<s<42 and 12<t<32) or(21<s<89 and -43<t<14 and not(73<s<90 and t>-15)): return False
    return not any(bool(pip(s,t,p)) or float(pdist(s,t,p))<m for p in footst().values())
def facemesh(name,V,sizes,mats,mi=0,uv=None,uv2=None,tc=None,smooth=False):
    n=len(sizes); me=bpy.data.meshes.new(name); V=np.asarray(V,'f4'); L=len(V); me.vertices.add(L); me.vertices.foreach_set('co',V.ravel()); me.loops.add(L); me.loops.foreach_set('vertex_index',np.arange(L)); me.polygons.add(n); me.polygons.foreach_set('loop_start',np.r_[0,np.cumsum(sizes)[:-1]].astype('i4')); me.polygons.foreach_set('material_index',np.broadcast_to(np.asarray(mi,'i4'),n).copy())
    if uv is not None: me.uv_layers.new(name='UVMap').data.foreach_set('uv',np.asarray(uv,'f4').ravel())
    if uv2 is not None: me.uv_layers.new(name='hs').data.foreach_set('uv',np.asarray(uv2,'f4').ravel())
    if tc is not None: me.attributes.new('tc','FLOAT_COLOR','FACE').data.foreach_set('color',np.c_[np.asarray(tc,'f4'),np.ones(n,'f4')].ravel())
    for q in mats: me.materials.append(M[q])
    me.update(calc_edges=True); return me
PCOL={k:np.array(hexc(v)[:3]) for k,v in dict(L='#aeaba4',W='#c6c3bb',M='#858482',D='#5b5b5a',B='#b8977c',G='#9b9a97',T='#a39b90',N='#83866c').items()}
def pave(poly,col,w=.25,l=.5,bond=.5,ang=0.,z=.0,patch=8.,drop=True,k='land',seed=0,org=(0.,0.)):
    """블록 포장. poly (s,t) 영역, col(s,t,i,j,rs)→색 이름 배열. w 줄 간격(x), l 블록 길이(y), ang 돌린 각. 블록 하나 = 면 하나, patch m 마다 물체 하나"""
    poly=ccw(poly); c,s_=math.cos(ang),math.sin(ang); R=np.array([[c,s_],[-s_,c]]); q=[tuple(R@(np.array(p)-org)) for p in poly]; A=np.array(q); i0,i1=int(np.floor(A[:,0].min()/w))-1,int(np.ceil(A[:,0].max()/w))+1; j0,j1=int(np.floor(A[:,1].min()/l))-1,int(np.ceil(A[:,1].max()/l))+1
    I,J=np.meshgrid(np.arange(i0,i1),np.arange(j0,j1),indexing='ij'); I,J=I.ravel(),J.ravel(); of=np.where(I%2==1,bond*l,0.) if bond else 0*I; x0=I*w; y0=J*l+of; cx,cy=x0+w/2,y0+l/2; near=pdist(cx,cy,q)<math.hypot(w,l)/2+1e-6; ins=pip(cx,cy,q); keep=ins|near; I,J,x0,y0,cx,cy,near,ins=[a[keep] for a in(I,J,x0,y0,cx,cy,near,ins)]
    S_,T_=(R.T@np.stack([cx,cy]))+np.array(org)[:,None]
    if drop:
        k_=np.ones(len(I),bool)
        for p in footst().values(): k_&=~(pip(S_,T_,p)&(pdist(S_,T_,p)>math.hypot(w,l)))
        I,J,x0,y0,cx,cy,near,ins,S_,T_=[a[k_] for a in(I,J,x0,y0,cx,cy,near,ins,S_,T_)]
    rs=rng(seed+len(I)); C=np.asarray(col(S_,T_,I,J,rs)); tc=np.zeros((len(I),3)); 
    for n_ in np.unique(C): tc[C==n_]=PCOL[str(n_)]
    gx,gy=np.floor(S_/patch).astype(int),np.floor(T_/patch).astype(int); key=gx*10000+gy
    for g in np.unique(key):
        m=np.nonzero(key==g)[0]; f=m[~near[m]]; e=m[near[m]]; o=np.array([(gx[m[0]]+.5)*patch,(gy[m[0]]+.5)*patch]); V=np.stack([np.stack([x0[f]+a*w,y0[f]+b*l],1) for a,b in((0,0),(1,0),(1,1),(0,1))],1).reshape(-1,2); UV=np.tile(np.array([(-w/2,-l/2),(w/2,-l/2),(w/2,l/2),(-w/2,l/2)]),(len(f),1)); sz=[4]*len(f); tcs=[tc[f]]; vx=[V]; uvx=[UV]
        for i in e:
            r=crect(q,x0[i],x0[i]+w,y0[i],y0[i]+l)
            if len(r)<3 or abs(area2(r))<4e-4: continue
            r=np.array(r); vx.append(r); uvx.append(r-[cx[i],cy[i]]); sz.append(len(r)); tcs.append(tc[i:i+1])
        V=np.concatenate(vx); UV=np.concatenate(uvx)
        if not len(sz): continue
        W_=(R.T@V.T).T+np.array(org)-o; P(facemesh('l_pv',np.c_[W_,np.zeros(len(W_))],sz,['l_pave'],0,UV,np.tile([w/2,l/2],(len(UV),1)),np.concatenate(tcs)),o[0],o[1],z,k=k)
def flat(poly,mt,z=0.,patch=10.,k='land',thick=0.,u=None):
    """한 재질의 평평한 면(잔디 밑바탕, 아스팔트, 흙, 물). patch 로 나눈다"""
    poly=ccw(poly); A=np.array(poly); a,b=A.min(0),A.max(0); nx,ny=max(1,math.ceil((b[0]-a[0])/patch)),max(1,math.ceil((b[1]-a[1])/patch))
    for i in range(nx):
        for j in range(ny):
            x0,y0=a+(b-a)*[i/nx,j/ny]; x1,y1=a+(b-a)*[(i+1)/nx,(j+1)/ny]; r=crect(poly,x0,x1,y0,y1)
            if len(r)<3 or abs(area2(r))<1e-3: continue
            c=np.mean(r,0); V=[(p[0]-c[0],p[1]-c[1],0) for p in r]; me=bpy.data.meshes.new('l_flat'); n=len(V)
            if thick: me.from_pydata(V+[(p[0],p[1],-thick) for p in V],[],[tuple(range(n))]+[(q,q+n,(q+1)%n+n,(q+1)%n) for q in range(n)])
            else: me.from_pydata(V,[],[tuple(range(n))])
            me.materials.append(M[mt]); P(me,c[0],c[1],z,k=k,u=u)
def sweep(path,prof,mt,z=0.,piece=1.,closed=False,gap=.004,run=14,k='land',u=None,cap=True):
    """단면을 길을 따라 이어 붙인다(경계석·배수로·갓돌). path (s,t), prof [(바깥쪽 거리, 높이)..] 반시계. 조각 piece m 마다 줄눈"""
    Q=[np.array(p[:2],float) for p in path]; Q=[q for i,q in enumerate(Q) if i==0 or np.linalg.norm(q-Q[i-1])>1e-4]
    if closed and np.linalg.norm(Q[0]-Q[-1])<1e-4: Q=Q[:-1]
    n=len(Q); m=n if closed else n-1; D=[unit(Q[(i+1)%n]-Q[i]) for i in range(m)]; nr=lambda d:np.array([d[1],-d[0]]); mit=[]
    for i in range(n):
        a=D[(i-1)%m] if closed or i>0 else D[0]; b=D[i%m] if closed or i<n-1 else D[-1]; v=unit(nr(a)+nr(b)); mit.append(v/max(v@nr(a),.35))
    seg=[]
    for i in range(m):
        a,b=Q[i],Q[(i+1)%n]; L=np.linalg.norm(b-a); c=max(1,round(L/piece)); A,B=mit[i],mit[(i+1)%n]; N_=nr(D[i])
        for j in range(c): u0,u1=j/c,(j+1)/c; seg.append((a+(b-a)*u0+D[i]*gap*(j>0 or L>piece*.6),a+(b-a)*u1-D[i]*gap*(j<c-1 or L>piece*.6),A if j==0 else N_,B if j==c-1 else N_))
    h=len(prof)
    for g in range(0,len(seg),run):
        S=seg[g:g+run]; o=(S[0][0]+S[-1][1])/2; k_=K.Kit()
        for a,b,A,B in S: k_.add([(*(a+A*x-o),y) for x,y in prof]+[(*(b+B*x-o),y) for x,y in prof],[(i,i+h,(i+1)%h+h,(i+1)%h) for i in range(h)]+([tuple(range(h)),tuple(range(2*h-1,h-1,-1))] if cap else []),mt)
        P(k_.mesh('l_sw',False,''),o[0],o[1],z,k=k,u=u)
CURB=lambda w=.15,h=.09,c=.008:[(-w/2,-.12),(w/2,-.12),(w/2,h-c),(w/2-c,h),(-w/2+c,h),(-w/2,h-c)]
def curb(path,w=.15,h=.09,mt='l_gl',closed=True,z=0.,piece=1.): sweep(path,CURB(w,h),mt,z,piece,closed)
TURF=[]                                                                       # 잔디밭 목록(높이 함수 포함)
def lawn(poly,z=.05,mound=0.,D=5.,turf=True,edge=True,w=.15,mt='l_gl',skip=(),seed=0,smin=.75,pit=()):
    """잔디밭: 밑바탕 면, 풀잎 판, 경계석. mound 가운데가 솟은 높이. skip: 풀을 비울 다각형(화단·물)"""
    poly=ccw(poly); A=np.array(poly); hz=lambda s,t:z+(mound*(lambda q:q*q*(3-2*q))(np.clip(pdist(s,t,poly)/D,0,1)) if mound else 0.); h0_=hz; hz=(lambda s,t:np.where(np.any([pip(s,t,p)&(pdist(s,t,p)>.12) for p in pit],0),.0,h0_(s,t))) if pit else hz; TURF.append((poly,(lambda s,t,h=hz,d=DZ:h(s,t)+d(s,t)) if DZ else hz)); step=1.25 if mound else 8.; a,b=A.min(0),A.max(0); nx,ny=math.ceil((b[0]-a[0])/step),math.ceil((b[1]-a[1])/step); big=8 if mound else 1
    for I in range(0,nx,big):
        for J in range(0,ny,big):
            v=[];f=[]
            for i in range(I,min(nx,I+big)):
                for j in range(J,min(ny,J+big)):
                    r=crect(poly,a[0]+i*step,a[0]+(i+1)*step,a[1]+j*step,a[1]+(j+1)*step)
                    if len(r)>2 and abs(area2(r))>1e-3: f.append(tuple(range(len(v),len(v)+len(r)))); v+=r
            if not f: continue
            v=np.array(v); c=v.mean(0); zz=np.broadcast_to(hz(v[:,0],v[:,1]),len(v)); me=bpy.data.meshes.new('l_lawn'); U_,iv=np.unique(np.round(np.c_[v-c,zz],3),axis=0,return_inverse=True); iv=iv.ravel(); me.from_pydata(U_.tolist(),[],[tuple(dict.fromkeys(iv[list(q)].tolist())) for q in f]); me.materials.append(M['l_lawn']); me.polygons.foreach_set('use_smooth',[bool(mound)]*len(me.polygons)); P(me,c[0],c[1],0.)
    if edge: curb(poly,w,.09,mt)
    if not turf: return hz
    r=random.Random(seed+len(poly)*7+int(A.sum())); S=1.5 if mound and D<4 else 3.; fit=abs(area2(poly))/2/max((b[0]-a[0])*(b[1]-a[1]),1e-6)>.9; a1,b1=(a+.05,b-.05) if fit else (a,b); nx,ny=[max(1,math.ceil((b1[q]-a1[q])/S-.15)) for q in(0,1)]; F_=np.array([(b1[0]-a1[0])/nx,(b1[1]-a1[1])/ny]) if fit else np.array([S,S]); C=np.array([a1+F_*(i+.5,j+.5) for i in range(nx) for j in range(ny)]); G9=np.array([(i,j) for i in(-.5,0,.5) for j in(-.5,0,.5)])
    if len(poly)==4 and not skip and not mound:
        q=np.array(poly); e0,e1=np.linalg.norm(q[1]-q[0])+np.linalg.norm(q[2]-q[3]),np.linalg.norm(q[3]-q[0])+np.linalg.norm(q[2]-q[1]); nx,ny=max(1,math.ceil(e0/2/3-.15)),max(1,math.ceil(e1/2/3-.15)); f_=lambda u,v:q[0]*(1-u)*(1-v)+q[1]*u*(1-v)+q[2]*u*v+q[3]*(1-u)*v
        for i in range(nx):
            for j in range(ny):
                u,v=(i+.5)/nx,(j+.5)/ny; c=f_(u,v); du=f_((i+1)/nx,v)-f_(i/nx,v); dv=f_(u,(j+1)/ny)-f_(u,j/ny); big=np.linalg.norm(dv)>np.linalg.norm(du); g=math.atan2(dv[1],dv[0])-math.pi/2 if big else math.atan2(du[1],du[0]); w_,h_=(abs(du[0]*math.cos(g)+du[1]*math.sin(g)),np.linalg.norm(dv)) if big else (np.linalg.norm(du),abs(-dv[0]*math.sin(g)+dv[1]*math.cos(g)))
                P(plant('turf',r.randrange(3),3.),c[0],c[1],z,g,mx=Matrix.Diagonal((max(w_-.03,.1)/3,max(h_-.0,.1)/3,1,1))@RZ(r.randrange(2)*math.pi))
        return hz
    while len(C) and S>=smin-.01:                                                  # 큰 판부터 채우고, 가장자리는 반씩 잘게
        cs=(C[:,None]+G9[None]*F_*.996).reshape(-1,2); ins=pip(cs[:,0],cs[:,1],poly)&(pdist(cs[:,0],cs[:,1],poly)>.01); bl=np.zeros(len(cs),bool)
        for p in skip: bl|=pip(cs[:,0],cs[:,1],p)
        ins,bl=ins.reshape(-1,9),bl.reshape(-1,9); full=ins.all(1)&~bl.any(1); D_=pdist(C[:,0],C[:,1],poly); sc=(F_[0]/S*1.02,F_[1]/S*1.02,1.)
        for x,y in C[full]:
            e=.4; h0=float(hz(x,y)); mx=Matrix(); v=RZ(r.randrange(2)*math.pi)
            if mound: gx=float(hz(x+e,y)-hz(x-e,y))/2/e; gy=float(hz(x,y+e)-hz(x,y-e))/2/e; mx=Vector((0,0,1)).rotation_difference(Vector((-gx,-gy,1)).normalized()).to_matrix().to_4x4()
            P(plant('turf',r.randrange(3),S),x,y,h0+(.016 if mound else 0.),0.,mx=mx@Matrix.Diagonal((*sc,1))@v)
        nx_=C[~full&(ins.any(1)|(D_<S*.75))&~bl.all(1)]; C=(nx_[:,None]+np.array([(i,j) for i in(-.25,.25) for j in(-.25,.25)])[None]*F_).reshape(-1,2); S/=2; F_=F_/2
    return hz
def poisson(poly,d,seed=0,m=.0,mx=4000):
    rs=rng(seed+int(abs(area2(poly))*10)%9999); A=np.array(poly); a,b=A.min(0),A.max(0); n=min(mx*8,int(abs(area2(poly))/2/d/d*30)+60); q=a+(b-a)*rs.rand(n,2); q=q[pip(q[:,0],q[:,1],poly)&(pdist(q[:,0],q[:,1],poly)>m)]; g={}; out=[]
    for p in q:
        i,j=int(p[0]//d),int(p[1]//d)
        if any((p[0]-o[0])**2+(p[1]-o[1])**2<d*d for u in(-1,0,1) for v in(-1,0,1) for o in g.get((i+u,j+v),())): continue
        g.setdefault((i,j),[]).append(p); out.append(p)
    return out
def bed(poly,kind='azalea',d=.72,z=.05,edge=True,soil=True,seed=0,hz=None,sc=(.85,1.2),mt='l_gl',m=.30,red=0.):
    """관목 화단: 흙 + 무더기 심기. kind azalea|azaler|reed|lirio, d 포기 간격, red 붉은 포기가 섞이는 비율"""
    poly=ccw(poly); rs=rng(seed+7)
    if soil: flat(poly,'l_soil',z-.02 if hz is None else z+.012,8.)
    if edge: curb(poly,.12,.09,mt)
    for p in poisson(poly,d,seed,m):
        kd='azaler' if kind=='azalea' and rs.rand()<red else kind; v=rs.randint(3); a=dict(azalea=(.55,.62),azaler=(.55,.56),reed=(.5,1.5),lirio=(.4,))[kd]; P(plant(kd,v,*a),p[0],p[1],(z if hz is None else float(hz(p[0],p[1])))-.02,rs.rand()*6.28,'tree',sc=rs.uniform(*sc))
def hedge(path,W=.6,H=.65,z=.02,closed=False,seed=0):
    """다듬은 생울타리 줄"""
    r=random.Random(seed+len(path)); Q=[np.array(p,float) for p in path]+([np.array(path[0],float)] if closed else [])
    for a,b in zip(Q,Q[1:]):
        L=np.linalg.norm(b-a); n=max(1,round(L/1.2)); w=L/n; g=math.atan2(b[1]-a[1],b[0]-a[0])
        for i in range(n): c=a+(b-a)*(i+.5)/n; P(plant('hedge',r.randrange(3),1.2,.55,.55),c[0],c[1],z,g+(math.pi if r.random()<.5 else 0),'tree',sc=(w/1.2*1.02,W/.55,H/.55*r.uniform(.97,1.03)))
def prop():
    """새로 심은 나무의 삼각 지주목: 통나무 세 개, 감은 마대, 고무줄"""
    def f(k):
        for i in range(3):
            a=i*2.094+.3; k.rod((math.cos(a)*.92,math.sin(a)*.92,-.05),(math.cos(a+.10)*.07,math.sin(a+.10)*.07,1.62),.028,M['l_prop'],8)
        k.lathe((0,0,1.30),[(.10,0),(.115,.02),(.112,.26),(.095,.28)],M['l_burlap'],14); [k.lathe((0,0,z),[(.118,0),(.126,.01),(.118,.02)],M['l_rubber'],14) for z in(1.36,1.42,1.50)]
    return K.cached(('l_prop',),f,True,'')
TREES=[]; STEPS=[]
def T(kind,s,t,z=.05,sc=1.,var=None,support=True,rot=None,leaf=None,m=1.2,k='tree'):
    """나무 한 그루(건물에서 m 미터 안이면 심지 않는다)"""
    if not clear_of(s,t,m): return
    r=random.Random(f'{s:.1f}{t:.1f}{kind}'); v=(2 if leaf else r.randrange(2)) if kind=='maple' else r.randrange(1 if kind in('bloom','bansong') else 3) if var is None else var; P(tree(kind,v,leaf),s,t,z-.03,r.random()*6.28 if rot is None else rot,k,None,sc*r.uniform(.92,1.08)); TREES.append((s,t,kind,sc))
    if support and kind in('zelkova','fringe','bloom'): P(prop(),s,t,z,r.random()*6.28,'tree',sc=sc)
# ================================================================ 시설물
RZ=lambda a:Matrix.Rotation(a,4,'Z')
def bollard():
    """원뿔형 볼라드 조명: 아래가 넓고 허리가 잘록한 검은 몸통, 위는 가로 살이 겹친 등갓"""
    def f(k):
        B=M['l_blk']; k.lathe((0,0,0),[(.105,0),(.105,.012),(.088,.02),(.078,.18),(.056,.50),(.052,.60),(.058,.70),(.072,.80),(.074,.815),(.0,.815)],B,20); k.lathe((0,0,.815),[(.034,0),(.040,.05),(.046,.20),(.0,.20)],M['l_lens'],14)
        for i in range(9): z=.822+i*.024; r=.070+.0016*i*1.25; k.lathe((0,0,z),[(r-.018,.010),(r,.0),(r,.003),(r-.018,.014)],M['k_mull'],18)
        for i in range(3): a=i*2.094; k.at(RZ(a)); k.cb(.066,.082,-.010,.010,.80,1.045,'l_blk',.002)
        k.at(); k.lathe((0,0,1.038),[(.0,0),(.092,0),(.095,.010),(.090,.022),(.0,.034)],B,20)
    return K.cached(('l_boll',),f,True,'')
def lamp(h=6.,kind=0):
    """공원등. 0: 검은 밑동에 나무 기둥과 처마등·작은 태양광판, 1: 아연도금 기둥의 도로형 등"""
    def f(k):
        if kind==0:
            k.b(-.16,.16,-.16,.16,-.05,.03,'l_blk'); k.lathe((0,0,0),[(.085,.03),(.085,1.5),(.075,1.52)],M['l_blk'],16); k.lathe((0,0,0),[(.074,1.52),(.070,h-1.1)],M['l_post'],16); k.lathe((0,0,0),[(.076,h-1.1),(.076,h),(.0,h+.02)],M['l_blk'],16)
            k.rod((0,0,h-.25),(1.05,0,h-.18),.028,M['l_blk'],10); k.rod((.95,0,h-.19),(.95,0,h-.42),.012,M['l_blk'],8); k.lathe((.95,0,h-.62),[(.21,.0),(.20,.03),(.10,.12),(.05,.20),(.0,.21)],M['l_blk'],20); k.add([(.95+.17*math.cos(-6.283*i/16),.17*math.sin(-6.283*i/16),h-.612) for i in range(16)],[tuple(range(16))],'l_lampw')
        else:
            k.b(-.2,.2,-.2,.2,-.05,.04,'l_gm'); k.lathe((0,0,.04),[(.11,0),(.10,.4),(.055,h-.5)],M['k_galv'],14); k.rod((0,0,h-.5),(.35,0,h-.02),.04,M['k_galv'],10); k.rod((.35,0,h-.02),(1.5,0,h+.05),.036,M['k_galv'],10); k.cb(1.35,2.0,-.13,.13,h+.0,h+.09,'k_galv',.02); k.add([(1.42,-.1,h-.003),(1.42,.1,h-.003),(1.93,.1,h-.003),(1.93,-.1,h-.003)],[(0,1,2,3)],'l_lampw')
            k.cb(-.11,.11,-.02,.04,.75,1.15,'k_galv',.01)
    return K.cached(('l_lamp',h,kind),f,True,'')
def cube(): return K.cached(('l_cube',),lambda k:[k.cb(-.225,.225,-.225,.225,-.02,.44,'l_gm',.008),[k.b(x-.008,x+.008,y0,y1,.07,.40,'l_gd') for x in(-.1,-.05,0,.05,.1) for y0,y1 in((-.2265,-.2),(.2,.2265))]],False,'')
def flatbench():
    """평상 의자: 굵은 네 다리에 나무 널"""
    def f(k):
        for i in range(9): k.cb(-.95,.95,-.60+i*.134,-.60+i*.134+.122,.38,.42,'l_wood',.004)
        for x in(-.95,.89): k.cb(x,x+.06,-.6,.6,.28,.378,'l_wood',.005)
        for y in(-.6,.54): k.cb(-.89,.89,y,y+.06,.28,.378,'l_wood',.005)
        for x in(-.82,.82):
            for y in(-.47,.47): k.cb(x-.06,x+.06,y-.06,y+.06,.05,.30,'l_wood',.006); k.cb(x-.05,x+.05,y-.05,y+.05,0,.05,'l_blk',.004)
    return K.cached(('l_flatb',),f,False,'')
def backbench():
    def f(k):
        for i in range(4): k.cb(-.9,.9,-.20+i*.105,-.20+i*.105+.09,.42,.45,'l_wood',.004)
        for i in range(3): k.at(Matrix.Translation((0,.24,.55+i*.125))@Matrix.Rotation(-.22,4,'X')); k.cb(-.9,.9,-.012,.018,0,.10,'l_wood',.004)
        k.at()
        for x in(-.72,.72): k.cb(x-.03,x+.03,-.2,.24,.36,.42,'l_blk',.005); k.cb(x-.03,x+.03,-.19,-.13,0,.38,'l_blk',.005); k.cb(x-.03,x+.03,.17,.23,0,.42,'l_blk',.005); k.rod((x,.2,.4),(x,.32,.92),.022,M['l_blk'],8); k.cb(x-.04,x+.04,-.24,.28,0,.02,'l_blk',.004)
    return K.cached(('l_backb',),f,False,'')
def pergola():
    """휴게 틀: 둥근 모서리의 짙은 철제 틀 두 줄, 안쪽 나무 살, 위의 작은 태양광판, 아래 탁자와 의자"""
    def f(k):
        W,H,R=2.6,2.55,.42; pts=[(-W,0),(-W,H-R)]+[(-W+R-R*math.cos(a),H-R+R*math.sin(a)) for a in np.linspace(0,math.pi/2,8)[1:]]+[(W-R+R*math.sin(a),H-R+R*math.cos(a)) for a in np.linspace(0,math.pi/2,8)]+[(W-.62,0)]; D_=[unit(np.array(b)-np.array(a)) for a,b in zip(pts,pts[1:])]; n=[unit(np.array([-(D_[max(i-1,0)]+D_[min(i,len(D_)-1)])[1],(D_[max(i-1,0)]+D_[min(i,len(D_)-1)])[0]])) for i in range(len(pts))]
        for y0,y1 in((-.75,-.67),(.67,.75)):
            for i in range(len(pts)-1):
                a,b=np.array(pts[i]),np.array(pts[i+1]); a1,b1=a-n[i]*.13,b-n[i+1]*.13; v=[(q[0],y,q[1]) for y in(y0,y1) for q in(a,b,b1,a1)]; k.add(v,[(0,1,2,3),(7,6,5,4),(0,4,5,1),(3,2,6,7)],'l_dgr')
        L=[]                                                  # 나무 살: 틀 안쪽을 따라 촘촘히
        for i in range(len(pts)-1):
            a,b=np.array(pts[i]),np.array(pts[i+1]); m=max(1,int(np.linalg.norm(b-a)/.085)); L+=[(a+(b-a)*(j+.5)/m-n[i]*.065,D_[i]) for j in range(m)]
        for q,d in L:
            if q[1]>.75 or q[0]>0: k.at(Matrix.Translation((q[0],0,q[1]))@Matrix.Rotation(-math.atan2(d[1],d[0]),4,'Y')); k.cb(-.028,.028,-.66,.66,-.012,.012,'l_wood',.003)
        k.at(Matrix.Translation((0,0,H+.34))@Matrix.Rotation(.32,4,'X')); k.cb(-.95,.95,-.5,.5,0,.035,'k_pvf',.004); k.quad([(-.92,-.47,.037),(.92,-.47,.037),(.92,.47,.037),(-.92,.47,.037)],'k_pv',[(0,0),(12,0),(12,6),(0,6)]); k.at()
        for x in(-.6,.6): k.rod((x,.2,H),(x,.2,H+.42),.02,M['l_dgr'],8); k.rod((x,-.3,H),(x,-.3,H+.24),.02,M['l_dgr'],8)
        for i in range(5): k.cb(-.8,.8,-.36+i*.146,-.36+i*.146+.134,.70,.735,'l_wood',.004)
        for x in(-.72,.72): k.cb(x-.03,x+.03,-.33,.33,.64,.70,'l_dgr',.004); [k.cb(x-.03,x+.03,y-.03,y+.03,0,.64,'l_dgr',.004) for y in(-.3,.3)]
        for y in(-.72,.72):
            for x in(-.42,.42): k.cb(x-.30,x+.30,y-.17,y+.17,.42,.455,'l_wood',.004); [k.cb(x+u-.02,x+u+.02,y+v-.02,y+v+.02,0,.42,'l_dgr',.003) for u in(-.26,.26) for v in(-.13,.13)]
        k.lathe((1.45,0,0),[(.17,.0),(.18,.02),(.18,.62),(.0,.62)],M['l_dgr'],18); [k.cb(1.45+.178*math.cos(a)-.012,1.45+.178*math.cos(a)+.012,.178*math.sin(a)-.012,.178*math.sin(a)+.012,.08,.56,'l_wood',.002) for a in np.linspace(0,6.283,17)[:-1]]
    return K.cached(('l_perg',),f,False,'')
def tableset(red=True):
    c='l_wood'
    def f(k):
        k.lathe((0,0,.71),[(0,0),(.46,0),(.47,.012),(.46,.028),(0,.028)],M[c],24); k.cyl((0,0,0),.035,.71,M['l_dgr'],10); k.lathe((0,0,0),[(0,.0),(.28,0),(.28,.015),(.04,.04)],M['l_dgr'],20)
        for a in(.4,1.97,3.54,5.11):
            k.at(RZ(a)@Matrix.Translation((.82,0,0))); [k.cb(-.21+i*.107,-.21+i*.107+.095,-.21,.21,.43,.452,c,.004) for i in range(4)]; [k.cb(.20,.222,-.21,.21,.58+i*.12,.58+i*.12+.095,c,.004) for i in range(3)]; [k.rod((x,y,0),(x,y,.43 if x<0 else .92),.013,M['l_dgr'],6) for x in(-.19,.21) for y in(-.19,.19)]
        k.at()
    return K.cached(('l_tab',),f,False,'')
def bin_(): return K.cached(('l_bin',),lambda k:[k.cb(-.32,.32,-.2,.2,.06,.92,'l_dgr',.01),k.b(-.27,-.03,-.201,-.19,.70,.84,'k_dark'),k.b(.03,.27,-.201,-.19,.70,.84,'k_dark'),[k.cb(-.30+i*.0755,-.30+i*.0755+.068,-.212,-.2,.12,.64,'l_wood',.003) for i in range(8)],k.b(-.28,.28,-.16,.16,0,.06,'k_dark')],False,'')
def pylon(): return K.cached(('l_pyl',),lambda k:[k.cb(-.32,.32,-.06,.06,.06,2.1,'l_dgr',.006),k.cb(-.36,.36,-.14,.14,-.02,.07,'l_gd',.006),k.cb(-.26,.26,-.066,-.06,1.55,1.95,'k_fin',.002),[k.b(-.24,.02+.1*(i%3),-.0615,-.059,1.36-i*.11,1.385-i*.11,'l_line') for i in range(7)]],False,'')
def hydrant():
    def f(k):
        R=M['l_red']; k.lathe((0,0,0),[(.13,0),(.13,.03),(.08,.04),(.075,.42),(.10,.43),(.10,.47),(.08,.48),(.08,.56),(.06,.64),(.03,.67),(.03,.71),(.0,.71)],R,18)
        for a in(0,math.pi): k.at(RZ(a)); k.cyl((.06,0,.5),.045,.09,R,12,axis=Vector((1,0,0))); k.cyl((.14,0,.5),.055,.025,M['k_sus'],8,axis=Vector((1,0,0)))
        k.at(); k.cyl((0,-.06,.42),.055,.10,R,12,axis=Vector((0,-1,0)))
    return K.cached(('l_hyd',),f,True,'')
def fountain(): return K.cached(('l_fnt',),lambda k:[k.cb(-.2,.2,-.2,.2,0,.86,'l_gm',.008),k.cb(-.62,-.2,-.2,.2,.50,.62,'l_gm',.008),k.cb(-.52,-.28,-.12,.12,.615,.625,'k_dark',.002),k.rod((-.05,0,.86),(-.05,0,.93),.012,M['k_sus'],8),k.rod((-.05,0,.93),(-.14,0,.95),.010,M['k_sus'],8)],False,'')
def lounger():
    """돌로 깎은 누운 의자"""
    def f(k):
        pr=[(-1.1,.0),(-1.1,.30),(-.9,.42),(-.45,.40),(.15,.33),(.55,.42),(.78,.78),(.95,1.18),(1.12,1.20),(1.10,.80),(.98,.40),(1.14,.0),(.92,.0),(.72,.17),(.3,.20),(-.3,.20),(-.7,.17),(-.88,.0)]
        for i in range(7): y=-.42+i*.12; n=len(pr); k.add([(x,y,z) for x,z in pr]+[(x,y+.108,z) for x,z in pr],[(i_,(i_+1)%n,(i_+1)%n+n,i_+n) for i_ in range(n)]+[tuple(range(n-1,-1,-1)),tuple(range(n,2*n))],'l_gl')
    return K.cached(('l_lng',),f,False,'')
def grate(L=3.,w=.24):
    """선형 배수로 덮개: 스테인리스 틀과 구멍 줄"""
    def f(k):
        k.b(-L/2,L/2,-w/2,w/2,-.05,-.02,'k_dark'); n=int(L/.04)
        for y in(-w/2,w/2-.018): k.cb(-L/2+.002,L/2-.002,y,y+.018,-.03,.004,'k_galv',.002)
        for i in range(n): x=-L/2+L*(i+.5)/n; k.b(x-.011,x+.011,-w/2+.018,w/2-.018,-.03,.002,'k_galv')
        k.cb(-L/2+.002,L/2-.002,-.012,.012,-.03,.003,'k_galv',.002)
    return K.cached(('l_grt',L,w),f,False,'')
def drain(s0,t0,s1,t1,z=.0,w=.24):
    a,b=np.array([s0,t0],float),np.array([s1,t1],float); L=np.linalg.norm(b-a); n=max(1,round(L/3)); g=math.atan2(b[1]-a[1],b[0]-a[0])
    for i in range(n): c=a+(b-a)*(i+.5)/n; P(grate(3.,w),c[0],c[1],z+.004,g,sc=(L/n/3,1,1))
def tactile(L=3.,dots=False):
    def f(k):
        n=round(L/.3)
        for i in range(n):
            x=-L/2+.3*i; k.cb(x+.002,x+.298,-.148,.148,-.03,.003,'l_yel',.002)
            if dots: [k.lathe((x+.025+.05*a,-.125+.05*b,.003),[(.017,0),(.012,.004),(0,.005)],M['l_yel'],8) for a in range(6) for b in range(6)]
            else: [k.cb(x+.012,x+.288,-.12+.075*j,-.12+.075*j+.032,.002,.007,'l_yel',.002) for j in range(4)]
    return K.cached(('l_tac',L,dots),f,False,'')
def guide_(s0,t0,s1,t1,z=.0,dots=False):
    a,b=np.array([s0,t0],float),np.array([s1,t1],float); L=np.linalg.norm(b-a); n=max(1,round(L/3)); g=math.atan2(b[1]-a[1],b[0]-a[0])
    for i in range(n): c=a+(b-a)*(i+.5)/n; P(tactile(3.,dots),c[0],c[1],z,g,sc=(L/n/3,1,1))
def upl():
    """나무·돌을 아래에서 비추는 투광등(땅에 박힌 검은 원통)"""
    return K.cached(('l_upl',),lambda k:[k.cyl((0,0,-.02),.012,.12,M['l_blk'],8),k.cyl((0,-.05,.13),.055,.16,M['l_blk'],14,axis=Vector((0,.5,.86))),k.cyl((0,.037,.268),.05,.004,M['l_upl'],14,axis=Vector((0,.5,.86)))],True,'')
def steplight(): return K.cached(('l_stl',),lambda k:[k.cb(-.13,.13,-.012,.01,-.045,.045,'k_sus',.003),k.quad([(-.11,-.013,-.03),(.11,-.013,-.03),(.11,-.013,.03),(-.11,-.013,.03)],'l_lens')],False,'')
def tgrate(): 
    """가로수 보호 덮개(네모, 가운데 구멍)"""
    def f(k):
        for i in range(-9,10):
            x=i*.075
            for a,b in(((-.72,-.22),(.22,.72)) if abs(x)<.22 else ((-.72,.72),)): k.cb(x-.022,x+.022,a,b,-.02,.006,'l_dgr',.002)
        k.b(-.72,.72,-.72,.72,-.06,-.03,'l_soil'); [k.cb(*q,-.03,.008,'l_dgr',.002) for q in((-.76,-.72,-.76,.76),(.72,.76,-.76,.76),(-.72,.72,-.76,-.72),(-.72,.72,.72,.76))]
    return K.cached(('l_tg',),f,False,'')
def manhole(): return K.cached(('l_mh',),lambda k:[k.lathe((0,0,0),[(.0,.004),(.30,.004),(.31,.002),(.34,.004),(.36,-.01)],M['l_dgr'],28),[k.cb(x-.03,x+.03,y-.03,y+.03,.003,.007,'l_dgr',.002) for x in np.arange(-.24,.25,.08) for y in np.arange(-.24,.25,.08) if x*x+y*y<.07]],False,'')
def rail(a,b,k_=None,z0=0.,z1=0.,h=1.05,ends=True,rails=4):
    """난간: a,b 는 (s,t), z0,z1 은 두 끝 바닥 높이(기울면 계단 난간). 기둥 1.4 m, 굵은 손잡이, 가로대"""
    a,b=np.array(a,float),np.array(b,float); L=float(np.linalg.norm(b-a)); g=math.atan2(b[1]-a[1],b[0]-a[0]); dz=z1-z0; key=('l_rail',round(L,2),round(dz,2),h,ends,rails)
    def f(k):
        S=M['l_rail']; n=max(1,round(L/1.4)); zz=lambda x:dz*(x/L)
        for i in range(n+1): x=.05+(L-.1)*i/n; k.cb(x-.022,x+.022,-.008,.008,zz(x)-.02,zz(x)+h-.02,'l_rail',.003); k.cb(x-.05,x+.05,-.045,.045,zz(x)-.005,zz(x)+.012,'l_rail',.003)
        k.rod((0,0,h),(L,0,dz+h),.027,S,12); [k.rod((0,0,.16+(h-.30)*j/(rails-1)),(L,0,dz+.16+(h-.30)*j/(rails-1)),.010,S,6) for j in range(rails)]
        if ends and abs(dz)>.1:
            for x,z,d in((0,h,-1),(L,dz+h,1)): k.rod((x,0,z),(x+d*.32,0,z),.027,S,12); k.sph((x,0,z),.027,S,8); k.sph((x+d*.32,0,z),.027,S,8); k.rod((x+d*.32,0,z),(x+d*.32,0,z-h+.0),.027,S,12)
    me=K.cached(key,f,True,''); q=a; P(me,q[0],q[1],z0,g,'rail')
def stairs(s,t,rot,W,n,rise,tread,land=(),z=0.,mt='l_gb',piece=1.3):
    """넓은 돌계단. (s,t) 맨 아래 가운데, rot 오르는 방향, land={단 번호:참 길이}. 단마다 물체 하나라 한 단씩 쌓인다. 디딤돌·논슬립 홈·챌판"""
    land=dict(land); y=0.; c,sn=math.cos(rot),math.sin(rot)
    def step(d):
        def f(k):
            m=max(1,round(W/piece)); r=random.Random(int(d*100)+n)
            for i in range(m):
                a,b=-W/2+W*i/m+.002,-W/2+W*(i+1)/m-.002; k.cb(-.022,min(d,1.2)+.02,a,b,-.045,0,mt,.006); k.cb(0,.05,a,b,-rise-.02,-.0455,'l_gbr',.003)
                for x in(.035,.065): k.b(x,x+.014,a+.03,b-.03,-.002,.0012,'l_gd')
            if d>1.3: 
                q=max(1,round((d-1.2)/.6))
                for j in range(q):
                    x0=1.224+(d-1.224)*j/q
                    for i in range(m): k.cb(x0+.002,x0+(d-1.224)/q-.002,-W/2+W*i/m+.002,-W/2+W*(i+1)/m-.002,-.045,0,mt,.004)
        return K.cached(('l_step',round(W,2),round(d,3),round(rise,4),mt,piece),f,False,'')
    pos=[]
    for i in range(1,n+1):
        d=land.get(i,tread); P(step(d),s+c*y,t+sn*y,z+i*rise,rot,'land',.02+.35*i/n); pos.append((y,z+i*rise)); y+=d
    STEPS.append((s,t,rot,W,y,z,pos)); return y,pos
def rock(seed=0,n=5,sq=(1.,.8,.62),amp=.32,mt='l_rock',cut=5):
    """자연석: 정이십면체를 노이즈와 깎인 면으로 다듬는다"""
    k=('l_rock',seed,n,sq,amp,mt)
    if k not in CA or CA[k].name not in bpy.data.meshes:
        import bmesh; bm=bmesh.new(); bmesh.ops.create_icosphere(bm,subdivisions=n,radius=1.); rs=rng(seed+50); pl=[(unit(rs.normal(0,1,3)),rs.uniform(.62,.9)) for _ in range(cut*2)]
        for v in bm.verts:
            p=np.array(v.co); f=1+amp*noise.noise(Vector(p*1.1+seed*3.7))*1.5+amp*.35*noise.noise(Vector(p*2.9+seed*1.7))+amp*.10*noise.noise(Vector(p*8.+seed)); q=p*f
            for nr,d in pl: e=q@nr-d; q=q-nr*e*.82 if e>0 else q
            v.co=Vector(q*np.array(sq))
        zm=min(v.co.z for v in bm.verts)
        for v in bm.verts: v.co.z-=zm
        me=bpy.data.meshes.new('l_rock'); bm.to_mesh(me); bm.free(); me.materials.append(M[mt]); me.polygons.foreach_set('use_smooth',[True]*len(me.polygons)); me.update(); CA[k]=me
    return CA[k]
def monument(s,t,rot):
    """단지 표석: 넓적한 받침돌 위에 얹힌 큰 자연석, 앞면에 새긴 단지 이름. rot 앞면이 보는 방향"""
    import bmesh; from mathutils.bvhtree import BVHTree
    def blk(name,prof,thick,seed,amp,z0,n=6,flat=.0,knob=(),mt='l_stone'):
        """앞에서 본 윤곽 prof(x,z) 을 따라 부풀린 돌. 앞면(+y)은 조금 평평하게"""
        bm=bmesh.new(); bmesh.ops.create_icosphere(bm,subdivisions=n,radius=1.); pr=np.array(prof); pr=pr*np.array([-1,1]); c=np.array([(pr[:,0].min()+pr[:,0].max())/2,(pr[:,1].min()+pr[:,1].max())/2]); a=np.arctan2(pr[:,1]-c[1],pr[:,0]-c[0]); r=np.hypot(*(pr-c).T); o=np.argsort(a); a,r=a[o],r[o]; a=np.r_[a[-1]-2*np.pi,a,a[0]+2*np.pi]; r=np.r_[r[-1],r,r[0]]
        for v in bm.verts:
            x,y,z=v.co; q=math.atan2(z,x); w=math.hypot(x,z); R=float(np.interp(q,a,r)); e=w**.80 if w>0 else 0; yy=math.copysign(abs(y)**(.62 if y>0 else .85),y)*thick; p=Vector((c[0]+R*e*math.cos(q),yy,c[1]+R*e*math.sin(q))); d=amp*noise.noise(p*.75+Vector((seed,0,0)))*1.2+amp*.42*noise.noise(p*1.9+Vector((0,seed,0)))+amp*.13*noise.noise(p*5.5)+amp*.05*noise.noise(p*14.); f=.45 if y>.35 and w<.85 else 1.; p+=v.co.normalized()*d*f
            for kx,kz,kr,kh in knob: g=math.exp(-((p.x-kx)**2+(p.z-kz)**2)/kr**2); p.y+=kh*g*(1 if y>0 else 0)
            v.co=p
        me=bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); me.materials.append(M[mt]); me.polygons.foreach_set('use_smooth',[True]*len(me.polygons)); me.update(); return me
    base=blk('l_base',[(-1.95,-.45),(-1.75,.45),(-1.4,1.08),(-.7,1.30),(.6,1.28),(1.25,1.1),(1.6,.6),(2.3,.1),(2.45,-.4)],1.05,3.1,.13,0,mt='l_stoneb'); top=blk('l_top',[(-2.75,2.35),(-2.55,1.75),(-1.75,1.22),(-.6,1.12),(.9,1.12),(1.75,1.35),(2.15,1.9),(2.95,2.62),(2.6,2.95),(1.75,3.35),(1.2,3.78),(.55,3.92),(-.5,3.65),(-1.7,3.35),(-2.45,2.95)],.86,8.3,.17,0,6,0,((-.75,3.45,.28,.10),))
    a=rot-math.pi/2; mx=FST@Matrix.Translation((s,t,0))@RZ(a); K.put(base,mx,'land',0,'land',.55); K.put(top,mx,'land',0,'rail',.60)
    V=[v.co.copy() for v in top.vertices]; B=BVHTree.FromPolygons(V,[tuple(p.vertices) for p in top.polygons])
    cu=bpy.data.curves.new('l_sign','FONT'); cu.body='세종국책연구단지'; cu.font=bpy.data.fonts.load('/usr/share/fonts/truetype/unfonts-core/UnGungseo.ttf'); cu.size=.62; cu.align_x='CENTER'; cu.offset=.008; cu.resolution_u=5; cu.space_character=1.06; o=bpy.data.objects.new('l_sign',cu); bpy.context.scene.collection.objects.link(o); bpy.context.view_layer.update(); me=bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(o)
    bm=bmesh.new(); bm.from_mesh(me); bmesh.ops.triangulate(bm,faces=bm.faces); [bmesh.ops.subdivide_edges(bm,edges=[e for e in bm.edges if e.calc_length()>.05],cuts=1) for _ in range(3)]; bmesh.ops.triangulate(bm,faces=bm.faces)
    for v in bm.verts:
        x,z=-v.co.x,v.co.y+2.28; h_=B.ray_cast(Vector((x-.12,5,z)),Vector((0,-1,0)))[0]; v.co=Vector((x-.12,(h_.y if h_ else .9)+.004,z))
    bm.to_mesh(me); bm.free(); me.materials.clear(); me.materials.append(mat('l_ink','#17181a',.7)); K.put(me,mx,'land',0,'rail',.62)
# ================================================================ 구조물
def wall(s0,t0,s1,t1,z0,z1,mt='k_alu',ph=.62,pw=1.55,u=None,y=0.):
    """금속 패널 벽. 진행 방향의 오른쪽이 바깥"""
    e=E_(s0,t0,s1,t1); n=max(1,round((z1-z0)/ph)); zs=[(z1-z0)*i/n for i in range(n+1)]; m=max(1,round(e.L/pw/2)); w=e.L/m
    for i in range(m): c=w*(i+.5); q=e.p(c); K.put(K.panels(round(w,2),2,zs,mt),e.mx(c,z0,y,w/round(w,2)),'land',0,'panel',e.u(c)*.5+.1 if u is None else u)
    return e
def jeongja():
    """육각 정자 → 메시 여러 장(바닥·기둥·처마·기와). 겹처마 서까래 끝은 흰 칠, 기와골과 추녀마루까지"""
    A=3.55; H=2.05; Z=3.02; c30,s30=math.cos(math.pi/6),math.sin(math.pi/6); tn=math.tan(math.pi/6)
    ap=lambda v:A*(1-v)+.14*v
    zf=lambda v,q:Z+H*(.46*v+.54*v*v)+.30*abs(q)**3*(1-v)**2                          # v 처마(0)→꼭대기(1), q 모서리 쪽(±1)
    def base(k):
        for i in range(6):
            a=i*math.pi/3; k.at(RZ(a)); x=2.05; k.lathe((x,0,0),[(.25,0),(.24,.05),(.19,.32),(.17,.34),(.0,.34)],M['l_gl'],16); k.lathe((x,0,0),[(.125,.33),(.13,1.4),(.12,2.72)],M['l_wood2'],16)
            k.at(RZ(a+math.pi/6)); q=2.05*c30; w=2.05*s30; k.cb(q-.06,q+.06,-w,w,2.50,2.72,'l_wood2',.006); k.cb(q-.05,q+.05,-w,w,.42,.58,'l_wood2',.006); k.cb(q-.045,q+.045,-w,w,2.30,2.40,'l_wood2',.005); k.cb(q-.13,q+.13,-w-.1,w+.1,2.72,2.90,'l_wood2',.006); [k.cb(q-.05,q+.05,y-.05,y+.05,2.40,2.50,'l_wood2',.004) for y in(-.5,0,.5)]
            if i!=4:                                                                  # 계자난간(한쪽은 드나드는 곳)
                k.cb(q-.03,q+.03,-w+.1,w-.1,.60,.68,'l_wood2',.004); k.cb(q-.02,q+.02,-w+.1,w-.1,.68,.90,'l_wood',.003); [k.b(q-.022,q+.022,y-.13,y+.13,.75,.83,'k_dark') for y in(-.55,0,.55)]; k.cb(q-.03,q+.05,-w+.1,w-.1,.90,.95,'l_wood2',.004)
                for y in np.linspace(-w+.2,w-.2,6): k.rod((q+.03,y,.93),(q+.12,y,1.05),.024,M['l_wood2'],6); k.rod((q+.12,y,1.05),(q+.16,y,1.16),.022,M['l_wood2'],6)
                k.rod((q+.17,-w-.02,1.18),(q+.17,w+.02,1.18),.036,M['l_wood2'],10)
            else: k.cb(q+.05,q+.38,-.6,.6,.0,.20,'l_gl',.008); k.cb(q+.02,q+.10,-.6,.6,.2,.40,'l_wood2',.006)
        k.at(); n=22
        for j in range(n):                                                            # 마루널
            y0=-1.74+3.48*j/n; y1=y0+3.48/n-.006; x=2.0-abs(y0+y1)/2*tn; k.cb(-x,x,y0,y1,.52,.56,'l_wood',.003)
        for i in range(6): a=i*math.pi/3; k.at(RZ(a)); k.cb(.3,1.95,-.04,.04,.42,.52,'l_wood2',.004)
        k.at(); k.lathe((0,0,2.75),[(.0,0),(.16,.02),(.18,.2),(.12,.35),(.0,.4)],M['l_wood2'],12)
    def eave(k):
        for i in range(6):
            k.at(RZ(i*math.pi/3+math.pi/6))
            for q in np.linspace(-.94,.94,15):                                       # 서까래: 처마에서 안으로, 끝은 흰 칠
                y=q*tn*(A-.16); x0=A-.16; z0=zf(.04,q)-.17; y1=q*tn*1.5; k.rod((x0,y,z0),(1.5,y1,zf(.55,0)-.30),.046,M['l_wood2'],7); k.rod((x0+.003,y,z0),(x0-.03,y,z0),.047,M['l_cream'],9)
            m=14
            for j in range(m):                                                       # 평고대와 지붕 밑널
                a,b=-1+2*j/m,-1+2*(j+1)/m; k.add([(A-.06,a*tn*(A-.06),zf(0,a)-.10),(A-.06,b*tn*(A-.06),zf(0,b)-.10),(A-.06,b*tn*(A-.06),zf(0,b)-.02),(A-.06,a*tn*(A-.06),zf(0,a)-.02)],[(0,1,2,3)],'l_wood2')
                for v0,v1 in((.02,.3),(.3,.62)): k.add([(ap(v0),a*tn*ap(v0),zf(v0,a)-.09),(ap(v1),a*tn*ap(v1),zf(v1,a)-.12),(ap(v1),b*tn*ap(v1),zf(v1,b)-.12),(ap(v0),b*tn*ap(v0),zf(v0,b)-.09)],[(0,1,2,3)],'l_wood')
        k.at()
    def tiles(k):
        for i in range(6):
            k.at(RZ(i*math.pi/3+math.pi/6)); m,nv=14,9
            for j in range(m):
                for g in range(nv):
                    a,b=-1+2*j/m,-1+2*(j+1)/m; v0,v1=g/nv,(g+1)/nv; k.add([(ap(v0),a*tn*ap(v0),zf(v0,a)),(ap(v0),b*tn*ap(v0),zf(v0,b)),(ap(v1),b*tn*ap(v1),zf(v1,b)),(ap(v1),a*tn*ap(v1),zf(v1,a))],[(0,1,2,3)],'l_giwa')
            sp=.235; J=int(tn*A/sp)
            for j in range(-J,J+1):                                                  # 수키와: 기왓장마다 조금씩 겹친다
                y=j*sp; vm=1-(max(abs(y)/tn,.14)-.14)/(A-.14)-.02; L=(A*vm)/.30; n=max(1,int(L*1.12))
                for g in range(n):
                    v0,v1=vm*g/n,vm*(g+1)/n; p=[(ap(v),y,zf(v,min(1,abs(y)/tn/ap(v)))) for v in(v0,v1)]; r0,r1=.070,.058; ang=np.linspace(-.25,math.pi+.25,6); vs=[(p[0][0],p[0][1]+r0*math.cos(q),p[0][2]+r0*math.sin(q)) for q in ang]+[(p[1][0],p[1][1]+r1*math.cos(q),p[1][2]+r1*math.sin(q)) for q in ang]; k.add(vs,[(q,q+1,q+7,q+6) for q in range(5)]+[(5,4,3,2,1,0)],'l_giwa')
                z=zf(0,min(1,abs(y)/tn/A)); k.cyl((A+.0,y,z+.012),.066,.022,M['l_gm'],12,axis=Vector((1,0,-.12)))
                if j<J: y2=y+sp/2; z2=zf(0,min(1,abs(y2)/tn/A)); k.add([(A+.02,y2-.075,z2+.0),(A+.02,y2-.05,z2-.05),(A+.02,y2+.05,z2-.05),(A+.02,y2+.075,z2+.0)],[(0,1,2,3)],'l_gm')
            k.at(RZ(i*math.pi/3)); n=11                                              # 추녀마루
            pt=[(ap(v)/c30,0,zf(v,1)) for v in np.linspace(-.01,.97,n+1)]
            for g in range(n):
                p,q=pt[g],pt[g+1]
                for w,z0,z1 in((.10,.0,.06),(.085,.065,.12),(.075,.125,.17)): k.add([(x,y*w,z+h) for x,_,z in(p,q) for h in(z0,z1) for y in(-1,1)],[(0,2,6,4),(1,5,7,3),(2,3,7,6),(0,1,3,2)],'l_giwa')
                vs=[(x,.062*math.cos(a),z+.17+.062*math.sin(a)) for x,_,z in(p,q) for a in np.linspace(0,math.pi,6)]; k.add(vs,[(a,a+1,a+7,a+6) for a in range(5)],'l_giwa')
            p=pt[0]; k.lathe((p[0]+.0,0,p[2]+.05),[(.0,0),(.10,.02),(.10,.18),(.06,.28),(.0,.31)],M['l_giwa'],10)
        k.at(); k.lathe((0,0,zf(1,0)-.02),[(.34,0),(.30,.12),(.20,.16),(.24,.28),(.27,.40),(.20,.55),(.10,.66),(.05,.80),(.0,.86)],M['l_giwa'],20)
    return [K.cached(('l_jj',n),f,True,'') for n,f in(('b',base),('e',eave),('t',tiles))]
def minwall():
    """기와 얹은 낮은 담장 조각"""
    def f(k):
        for j in range(5): k.cb(-.9+.0,.9,-.16,.16,.02+j*.085,.02+j*.085+.075,'l_brick',.004)
        for x in np.arange(-.98,1.,.19):
            for sg in(-1,1): vs=[(x+.05*math.cos(a),sg*y,z+.05*math.sin(a)) for y,z in((.02,.66),(.30,.50)) for a in np.linspace(0,math.pi,6)]; k.add(vs,[(a,a+1,a+7,a+6) for a in range(5)],'l_giwa'); k.cyl((x,sg*.30,.515),.05,.012,M['l_gm'],10,axis=Vector((0,sg,0)))
        for sg in(-1,1): k.add([(-1.02,0,.66),(1.02,0,.66),(1.02,sg*.31,.49),(-1.02,sg*.31,.49)],[(0,1,2,3)],'l_giwa')
        k.b(-1.0,1.0,-.2,.2,.44,.50,'l_giwa'); k.cb(-1.02,1.02,-.07,.07,.66,.74,'l_giwa',.01); k.rod((-1.06,0,.76),(1.06,0,.76),.065,M['l_giwa'],12)
    return K.cached(('l_mw',),f,True,'')
def kiosk(s0,s1,t0,t1):
    """지하 주차장 출입구: 땅에서 솟아 굽어 오르는 금속 지붕, 옆은 유리"""
    L=s1-s0; W=t1-t0; prof=lambda x:(lambda q:.55+2.95*q*q*(3-2*q)*.35+2.95*q*.65)(min(x/(L*.70),1))             # x: s1(낮은 쪽)에서 잰 거리
    n=18; X_=[L*i/n for i in range(n+1)]
    def roof(k):
        for i in range(n):
            a,b=X_[i],X_[i+1]; za,zb=prof(a),prof(b); m=6
            for j in range(m): y0,y1=-W/2-.35+(W+.7)*j/m+.006,-W/2-.35+(W+.7)*(j+1)/m-.006; k.add([(-a-.004,y0,za),(-a-.004,y1,za),(-b+.004,y1,zb),(-b+.004,y0,zb)],[(3,2,1,0)],'l_seamm')
            for sg in(-1,1):                                                          # 흰 테두리
                y=sg*(W/2+.36); k.add([(-a-.003,y,za-.34),(-b+.003,y,zb-.34),(-b+.003,y,zb+.10),(-a-.003,y,za+.10)],[(0,1,2,3)],'k_alu2'); k.add([(-a,y,za+.10),(-b,y,zb+.10),(-b,y-sg*.16,zb+.10),(-a,y-sg*.16,za+.10)],[(0,1,2,3)],'k_alu2'); k.add([(-a,y-sg*.16,za+.10),(-b,y-sg*.16,zb+.10),(-b,y-sg*.16,zb-.0),(-a,y-sg*.16,za-.0)],[(0,1,2,3)],'k_alu2')
            k.add([(-a,-W/2-.35,za-.34),(-a,W/2+.35,za-.34),(-b,W/2+.35,zb-.34),(-b,-W/2-.35,zb-.34)],[(0,1,2,3)],'k_sof')
    def side(k):
        for sg in(-1,1):
            for i in range(n):
                a,b=X_[i],X_[i+1]; za,zb=prof(a)-.34,prof(b)-.34
                if zb<.5: continue
                y=sg*W/2; k.add([(-a-.02,y,.32),(-b+.02,y,.32),(-b+.02,y,zb),(-a-.02,y,max(za,.33))],[(0,1,2,3)],'k_glass'); k.cb(-b-.025,-b+.025,min(y,y-sg*.12),max(y,y+sg*.03) if sg>0 else y+.12,.3,zb,'k_mull',.003)
            k.cb(-L,-.6,sg*W/2-.12,sg*W/2+.12,0,.34,'l_gl',.01)
        k.b(-L,-L+.1,-W/2,W/2,3.0,prof(L)-.34,'k_alu2')
    m=RZ(0); P(K.cached(('l_kr',L,W),roof,False,''),s1,(t0+t1)/2,0,k='roof',u=.6); P(K.cached(('l_ks',L,W),side,False,''),s1,(t0+t1)/2,0,k='panel',u=.4)
ZD=4.02; HH=5.5                                                               # 인공 지반, 다목적홀 지붕의 높이
def deck():
    """인공 지반: 옆벽, 위 포장, 다목적홀, 선큰 정원, 상점, 구름다리 지붕, 뒤쪽 계단식 화단"""
    Z=ZD; hole=rect(54,71,43.5,61.5)
    # 옆벽(금속 패널)과 갓돌
    for a in((44,34.9,44,30.2),(83.8,30.2,100,30.2),(100,30.2,100,90),(100,90,72.4,90)): wall(*a,0,Z-.12)
    sweep([(83.7,30.2),(100,30.2),(100,90),(72.2,90)],[(-.35,-.12),(.06,-.12),(.06,-.004),(.052,.02),(-.35,.02)],'l_gl',Z,1.2)
    # 대계단
    n=27; ln={9:2.4,18:2.4}; W=22.6; s0=44-((n-2)*.36+2*2.4)+.36; y,pos=stairs(s0,46.5,0.,W,n,Z/n,.36,ln); S0=s0
    seg=[(0,8),(9,17),(18,26)]
    for t in(35.35,42.6,50.2,57.65):                                          # 난간: 계단참마다 끊어서 기울인다
        for a,b in seg: p,q=pos[a],pos[b]; rail((s0+p[0]+.05,t),(s0+q[0]+.3,t),None,p[1],q[1],.92,True)
        for a in(8,17): p,q=pos[a],pos[a+1]; rail((s0+p[0]+.62,t),(s0+q[0]-.27,t),None,p[1],p[1],.92,False)
    guide_(s0-.55,35.4,s0-.55,57.6,.012,True); guide_(44.6,35.4,44.6,57.6,Z+.012,True)
    for t in(34.95,58.05):                                                           # 계단 옆 돌 난간벽: 계단을 따라 꺾여 오른다
        e=[(s0-.5,.0,.42)]+[(s0+pos[a][0]-.2,pos[a][1]-Z/n,.42) for a in(0,)]+[(s0+pos[a][0],pos[a][1],.42) for a in(8,9,17,18,26)]+[(44.4,Z,.42)]
        k=K.Kit(); x0=s0
        for (a,za,h),(b,zb,_) in zip(e,e[1:]):
            m=max(1,round((b-a)/1.2))
            for i in range(m): u0,u1=i/m,(i+1)/m; xa,xb=a+(b-a)*u0+.003,a+(b-a)*u1-.003; ya,yb=za+(zb-za)*u0+h,za+(zb-za)*u1+h; k.add([(xa,-.26,0),(xb,-.26,0),(xb,.26,0),(xa,.26,0),(xa,-.26,ya),(xb,-.26,yb),(xb,.26,yb),(xa,.26,ya)],[(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],'l_gl')
        P(k.mesh('l_cheek',False,''),0,t,0,k='panel',u=.3)
    for a in range(1,27,3): p,z=pos[a]; P(steplight(),s0+p+.2,34.95+.27,z+.22,math.pi,'light',.4); P(steplight(),s0+p+.2,58.05-.27,z+.22,0,'light',.4)
    # 다목적홀: B동 벽까지 이어진 흰 금속 패널 덩어리. 앞면 아래는 어두운 유리이고 B동 쪽 끝에서 유리가 비스듬히 높아진다
    H0,H1,T0,T1,HZ=36.,72.,65.3,90.7,HH; wall(H0,T0,52,T0,0,HZ,'k_alu2'); wall(52,T0,H1,T0,Z,HZ,'k_alu2'); wall(H1,T0,H1,T1,Z,HZ-1.2,'k_alu2')
    e=E_(H0,T1,H0,T0); K.edge_run(e,0,'lobby',y=-.38,z=.02,top=3.98,rooms_=True,bandon=False,depth=5.,kinds=('lounge','corr','pantry'),lit=(.7,.35))
    def face(k):
        n=17; w=e.L/n; c=e.L/2; g=.007; ln=lambda a:3.95-(a-3.2)*.32; X_=lambda a:-(a-c)
        def poly(a0,a1,z0,z1):
            q=[(a0,z0),(a1,z0),(a1,z1),(a0,z1)]
            if z1>3.96 or a0>w*(n-1)-.1: return q
            o=[]
            for i in range(4):
                a,b=q[i],q[(i+1)%4]; fa,fb=a[1]-ln(a[0]),b[1]-ln(b[0])
                if fa>=0: o.append(a)
                if (fa>=0)!=(fb>=0): u=fa/(fa-fb); o.append((a[0]+(b[0]-a[0])*u,a[1]+(b[1]-a[1])*u))
            return o
        zs=[0,.8,1.6,2.35,3.15,3.95,4.72,HZ]
        for i in range(n):
            for z0,z1 in zip(zs,zs[1:]):
                if z1<2.4 and i<n-1: continue
                a=poly(w*i+g,w*(i+1)-g,z0+g,z1-g); b=poly(w*i,w*(i+1),z0,z1)
                if len(b)>2: k.add([(X_(x),-.014,z) for x,z in b],[tuple(range(len(b)))[::-1]],'k_seal')
                if len(a)>2: m=len(a); k.add([(X_(x),0.,z) for x,z in a]+[(X_(x),-.03,z) for x,z in a],[tuple(range(m))[::-1]]+[(j,(j+1)%m,(j+1)%m+m,j+m) for j in range(m)],'k_alu2')
        L_=[(0,3.95),(3.2,3.95),(8.2,2.35),(w*(n-1),2.35),(w*(n-1),0)]                    # 패널 밑면과 기둥 옆면
        for a,b in zip(L_,L_[1:]): k.quad([(X_(a[0]),0,a[1]),(X_(b[0]),0,b[1]),(X_(b[0]),-.42,b[1]),(X_(a[0]),-.42,a[1])],'k_alu2')
    K.put(K.cached(('l_hallf',),face,False,''),e.mx(e.L/2,0),'land',0,'panel',.3); P(K.cached(('l_hallk',),lambda k:k.b(.0,.3,-(T1-T0)/2,(T1-T0)/2,3.9,HZ,'k_dark'),False,''),H0+.45,(T0+T1)/2,0,k='panel')
    K.put(K.door(2.8,2.3,H=3.28),e.mx(2.3,.02,-.30),'land',0,'bay',.4)
    # 대계단과 홀 사이: 데크 밑으로 들어가는 통로
    wall(52,58.1,44,58.1,0,Z-.9); wall(44,T0,44,58.1,Z-.95,Z-.12,'k_alu2'); sweep([(44,T0),(44,58.1)],[(-.35,-.12),(.06,-.12),(.06,-.004),(.052,.02),(-.35,.02)],'l_gl',Z,1.2); rail((44.3,58.3),(44.3,65.1),None,Z,Z,1.1,False,5)
    P(K.cached(('l_pasc',),lambda k:k.b(0,8.,-3.6,3.6,-.1,0,'k_sof'),False,''),44.1,61.7,Z-.86); pave(rect(44,51.7,58.3,65.2),lambda S,T_,I,J,r:arr('LLLMDDDMLLLLDDDMMLLL')[np.floor((S+40)/.75).astype(int)%20],.25,.5,ang=math.pi/2)
    e=E_(51.8,65.2,51.8,58.2); K.edge_run(e,0,'lobby',z=.02,top=3.0,rooms_=False,bandon=False); P(K.cached(('l_pasb',),lambda k:k.b(0,.05,-3.6,3.6,0,3.2,'k_dark'),False,''),52.02,61.7,0); [P(K.cached(('l_pasl',),lambda k:k.b(-.07,.07,-1.2,1.2,-.03,0,'k_lamp'),False,''),x,61.7,Z-.965,0,'light',lg='city') for x in(46.,49.)]
    sweep([(H0,T1),(H0,T0),(H1,T0)],[(-.30,-.02),(.05,-.02),(.05,.06),(-.30,.06)],'k_alu2',HZ,1.6)
    def boards(s0_,s1_,t0_,t1_,z,along='t'):
        def f(k):
            L=(t1_-t0_) if along=='t' else (s1_-s0_); w=(s1_-s0_) if along=='t' else (t1_-t0_); n=round(w/.145); r=random.Random(n)
            for i in range(n):
                a=-w/2+w*i/n; c=-L/2; 
                while c<L/2-.01: d=min(L/2,c+r.choice([1.8,2.4,3.0,3.6])); d=L/2 if L/2-d<.6 else d; q=(a+.003,a+w/n-.003,c+.002,d-.002); k.quad([(q[0],q[2],0),(q[1],q[2],0),(q[1],q[3],0),(q[0],q[3],0)] if along=='t' else [(q[2],q[0],0),(q[3],q[0],0),(q[3],q[1],0),(q[2],q[1],0)],'k_deck'); c=d
        P(K.cached(('l_bd',round(s1_-s0_,2),round(t1_-t0_,2),along),f,False,''),(s0_+s1_)/2,(t0_+t1_)/2,z,k='land',u=.35)
    flat(rect(H0+.2,H1-.1,T0+.2,T1-.2),'k_dark',HZ-.06,12.,u=.3)
    for a in((H0+.3,38.6,T0+.3,T1-.3),(67.,H1-1.7,T0+.3,T1-.3)): boards(*a,HZ)
    boards(38.6,67.,T0+.3,69.9,HZ,'s'); boards(38.6,67.,89.,T1-.3,HZ,'s'); lawn(rect(38.7,66.9,70.0,88.9),HZ,mt='l_gm')
    for i in range(4): boards(H1-1.7+i*.42,H1-1.7+(i+1)*.42,T0+.3,T1-.3,HZ-(i+1)*.30); P(K.cached(('l_rs',round(T1-T0-.6,1)),lambda k:k.b(-.02,0,-(T1-T0-.6)/2,(T1-T0-.6)/2,-.30,-.002,'l_wood'),False,''),H1-1.7+i*.42,(T0+T1)/2,HZ-i*.30,k='land',u=.3)
    for a,b in(((H0+.12,T0+.12),(H1-1.8,T0+.12)),((H0+.12,T0+.12),(H0+.12,T1-.12)),((H0+.12,T1-.12),(H1-1.8,T1-.12))):
        L=math.dist(a,b); m=round(L/6)
        for i in range(m): f=lambda q:(a[0]+(b[0]-a[0])*q,a[1]+(b[1]-a[1])*q); rail(f(i/m),f((i+1)/m),None,HZ+.06,HZ+.06,1.1,False,5)
    for i in range(4): P(backbench(),44+i*6.2,69.2,HZ,math.pi)
    # 선큰 정원: 유리벽, 바닥 정원, 위로 솟은 나무
    for a in((54,43.5,54,61.5),(54,61.5,71,61.5),(71,61.5,71,43.5),(71,43.5,54,43.5)):
        e=E_(*a); K.edge_run(e,0,'lobby',z=.1,top=3.05,rooms_=False,bandon=False); K.put_run(e,0,3.13,0,e.L,lambda L,x,y:K.band(L,.80,.12,'k_alu2',x,y),'panel',3.2)
        for i in range(m:=max(1,round(e.L/3.2))): c=e.L*(i+.5)/m; K.put(K.cached(('l_bk',),lambda k:[k.b(-1.6,1.6,-1.9,-1.8,0,3.1,'k_sof'),k.b(-1.2,1.2,-1.7,-1.5,2.9,3.0,'k_lamp')]),e.mx(c,.05),'land',0,'room',e.u(c),lg='city')
    sweep([(54,43.5),(71,43.5),(71,61.5),(54,61.5)],[(-.05,-.1),(.40,-.1),(.40,.10),(-.05,.10)],'l_gl',Z,1.2,True)
    pave(hole,lambda S,T_,I,J,r:np.where(r.rand(len(S))<.08,'M','L'),.3,.6,z=.06,drop=False); lawn(rnd(rect(57,68,46.5,58.5),1.2),.12,.35,4.)
    for s,t,q in((59.5,49,'zelkova'),(65.5,48.6,'maple'),(62.6,53.2,'zelkova'),(59.,56.4,'maple'),(66.2,56.,'fringe')): T(q,s,t,.4,1.0,support=False)
    for a,b in(((53.8,43.3),(71.2,43.3)),((71.2,43.3),(71.2,61.7)),((71.2,61.7),(53.8,61.7)),((53.8,61.7),(53.8,43.3))):
        m=3
        for i in range(m): f=lambda q:(a[0]+(b[0]-a[0])*q,a[1]+(b[1]-a[1])*q); rail(f(i/m),f((i+1)/m),None,Z+.08,Z+.08,1.1,False,5)
    # 위 포장: 색 띠 조각보, 점자 띠, 배수로
    def mix(p): return lambda S,T_,I,J,r:np.where(r.rand(len(S))<p,'D','W')
    def quilt(S,T_,I,J,r): q=np.floor(T_/1.2).astype(int); return np.array(['L','B','W','L','B','G','W','B'])[q%8]
    side=lambda S,T_,I,J,r:np.array(['D','L','L','M','L','L','L','D','L','M'])[np.floor(T_/1.8).astype(int)%10]
    D=lambda S,T_,I,J,r:np.array(['D']*len(S))
    pave(rect(92.5,99.7,30.4,89.7),mix(.10),.25,.5,z=Z,ang=math.pi/2); pave(rect(90.3,92.2,30.4,89.7),D,.3,.3,0,z=Z); pave(rect(83.4,90.0,30.4,89.7),quilt,.3,.3,0,z=Z); pave(rect(82,83.4,30.4,89.7),D,.3,.3,0,z=Z); pave(rect(76,82,30.4,89.7),side,.3,.3,0,z=Z); pave(rect(74.6,76,30.4,89.7),D,.3,.3,0,z=Z)
    pave(rect(72,74.6,30.4,89.7),quilt,.3,.3,0,z=Z); pave(rect(44.4,72,30.4,43.2),side,.3,.3,0,z=Z); pave(rect(44.4,53.6,43.2,65.2),lambda S,T_,I,J,r:np.array(['W','L','D','L'])[np.floor(S/1.5).astype(int)%4],.3,.3,0,z=Z); pave(rect(53.6,72,61.8,65.2),side,.3,.3,0,z=Z)
    guide_(90.15,31.5,90.15,89.5,Z+.001); drain(92.35,31.5,92.35,89.5,Z,.24)
    # 화단과 휴게 틀
    for i,t in enumerate(np.arange(34.6,88,6.1)):
        if 57<t<61: continue
        if i%2==0: bed(rnd(rect(76.6,81.4,t-1.5,t+1.5),.25,3),'azalea',.68,Z+.06,seed=i,red=.12,sc=(.95,1.15))
        else: P(pergola(),79,t,Z); hedge([(76.4,t-1.75),(81.6,t-1.75)],.55,.55,Z,seed=i); hedge([(76.4,t+1.75),(81.6,t+1.75)],.55,.55,Z,seed=i+9)
    for t in(37.6,49.8,62,74.2,86.4): P(lamp(5.4),82.7,t,Z,math.pi)
    for a in((84.,30.35,89.6,30.35),(98.2,30.35,99.8,30.35),(99.85,30.4,99.85,33.6),(99.8,89.85,72.4,89.85)):
        L=math.dist(a[:2],a[2:]); m=max(1,round(L/4.5)); f=lambda q:(a[0]+(a[2]-a[0])*q,a[1]+(a[3]-a[1])*q); [rail(f(i/m),f((i+1)/m),None,Z,Z,1.1,False,5) for i in range(m)] if L>1 else None
    for s,t in((46.2,38.5),(50.8,46),(50.8,59.5)): bed(rnd(arc(s,t,1.5,0,340,16),.1,2),'azalea',.6,Z+.42,seed=int(t)); curb(arc(s,t,1.62,0,345,18),.18,.46,'l_gl',True,Z,.6); T('maple' if t<40 else 'fringe',s,t,Z+.4,.85,support=False)
    for s,t in((73.2,45),(73.2,51),(73.2,57)): P(backbench(),s,t,Z,-math.pi/2)
    P(bin_(),91.4,41,Z,math.pi/2); P(pylon(),84,33.2,Z,math.pi/2); P(pylon(),46.5,34,Z,math.pi/2)
    # 상점 두 동
    for a,b in((34,52),(60.6,86.6)):
        e=E_(94.6,b,94.6,a); K.edge_run(e,1,'lobby',z=Z,top=3.25,kinds=('lounge','pantry','corr'),lit=(1.,.35),depth=4.6,bandon=False); K.put_run(e,1,Z+3.3,0,e.L,lambda L,x,y:K.band(L,.45,.10,'k_alu2',x,y),'panel',3.2)
        for c in(3.5,e.L-4): K.put(K.door(2.8,2.3,H=3.28),e.mx(c,Z,.04),'land',0,'bay',.4)
        e2=E_(100.05,a,100.05,b); m=round(e2.L/4.4)
        wall(100.05,a,100.05,b,Z,Z+3.7,'k_alu2',.92,1.5,y=.02)
        for i in range(m): c=e2.L*(i+.5)/m; K.put(K.glazing(2.4,2,[(.9,1.9,'v'),(1.9,2.8,'v')],i%4,yg=.03,vcap=(.05,.09,'k_mull'),blinds=.4,opens=0),e2.mx(c,Z,.05),'land',0,'bay',.45,lit=(.9,.4)); K.put(K.room('lounge' if i%2 else 'pantry',3.2,i%3,2.2),e2.mx(c,Z,-.05,.75),'land',0,'room',.45,lit=(.9,.4))
        for t0_,t1_,q in((a,a,0),(b,b,1)): wall(*((94.6,a,100.05,a) if q==0 else (100.05,b,94.6,b)),Z,Z+3.7,'k_alu2',.92,1.5)
    # 구름다리 지붕: 둥근 기둥, 처마 패널, 앞뒤 테두리, 위는 밝은 방수 바닥
    s0_,s1_,t0_,t1_,zb,zt=87.9,101.,24.4,90.2,Z+3.72,Z+4.52; e=E_(s0_,t1_,s0_,t0_); K.put_soffit(e,0,e.L,-(s1_-s0_)+.05,-.05,zb,0,'k_sof',1,6.4)
    for a in((s0_,t1_,s0_,t0_),(s0_,t0_,s1_,t0_),(s1_,t0_,s1_,t1_),(s1_,t1_,s0_,t1_)):
        q=E_(*a); m=max(1,round(q.L/1.65/2)); [K.put(K.panels(round(q.L/m,2),2,[0,.42,zt-zb+.12],'k_alu2'),q.mx(q.L*(i+.5)/m,zb-.02,0,(q.L/m)/round(q.L/m,2)),'land',0,'roof',q.u(q.L*(i+.5)/m)) for i in range(m)]
    sweep([(s0_,t0_),(s1_,t0_),(s1_,t1_),(s0_,t1_)],[(-.32,-.02),(.04,-.02),(.04,.05),(-.32,.05)],'k_alu2',zt+.12,2.2,True,k='roof'); flat(rect(94.4,s1_-.3,t0_+.3,t1_-.3),'l_mem',zt-.02,12.,k='roof',u=.5)
    m=round((t1_-t0_-.6)/6); w=(t1_-t0_-.6)/m
    for i in range(m):
        c=t0_+.3+w*(i+.5); P(K.cached(('l_seam',round(w,2)),lambda k:[(k.quad([(-3.08,-w/2+w*j/13,0),(3.08,-w/2+w*j/13,0),(3.08,-w/2+w*(j+1)/13-.001,0),(-3.08,-w/2+w*(j+1)/13-.001,0)],'l_seamm'),k.cb(-3.08,3.08,-w/2+w*j/13-.012,-w/2+w*j/13+.012,0,.04,'l_seamm',.003)) for j in range(13)],False,''),s0_+.3+3.1,c,zt+.02,k='roof',u=.6)
        P(K.cached(('l_lap',round(w,2)),lambda k:[[k.quad([(-3.1,y,0),(3.1,y,0),(3.1,y+.06,.003),(-3.1,y+.06,.003)],'k_flash') for y in(-w/2+w/3*q for q in range(3))],[k.cb(-.28,.28,-w/2+.65*q+.04,-w/2+.65*q+.60,.0,.04,'l_gm',.006) for q in range(int(w/.65))]],False,''),97.8,c,zt-.012,k='roof',u=.7)
    for i in range(12):
        t=t0_+2.2+i*(t1_-t0_-4.4)/11; z=Z if t>31.2 else 0.; P(K.round_col(.27,zb-z,row=1.9),88.7,t,z,k='col',u=.25); 
        if t<31 or 52.5<t<60: P(K.round_col(.27,zb-z,row=1.9),98.6,t,z,k='col',u=.25)
    for i,t in enumerate((30,43,56,69,82)): P(K.cached(('l_vent',),lambda k:[k.cb(-.6,.6,-.45,.45,.15,.85,'k_galv',.02),k.lathe((0,0,.85),[(.34,0),(.36,.05),(.30,.08),(0,.08)],M['k_flash'],20),[k.cb(-.55,.55,-.46,-.45,.25+j*.09,.30+j*.09,'k_flash',.003) for j in range(6)],[k.cb(x-.05,x+.05,-.5,.5,0,.15,'k_dark',.003) for x in(-.4,.4)]],False,''),95.5+(i%2)*2.4,t,zt-.02,.0,'roof',.8)
    # 정원 쪽 계단과 계단식 화단(자연석 벽)
    n2=27; sb=100+n2*.34+1.6*2; yy,p2=stairs(sb-.02,56.2,math.pi,6.4,n2,Z/n2,.34,{9:1.94,18:1.94})
    for t in(53.1,59.3):
        for a,b in((0,8),(9,17),(18,26)): p,q=p2[a],p2[b]; rail((sb-p[0]-.05,t),(sb-q[0]-.3,t),None,p[1],q[1],.92,True)
    for (t0_,t1_) in((44.,52.7),(59.7,86.5)):
        for i,(x0,x1,z0,z1) in enumerate(((100.1,104.4,0,2.75),(104.4,108.6,0,1.4))):
            for a in((x1,t0_,x1,t1_),(x1,t1_,x0,t1_),(x0,t0_,x1,t0_)):
                L=math.dist(a[:2],a[2:]); g=math.atan2(a[3]-a[1],a[2]-a[0]); m=max(1,round(L/3)); h=z1-z0
                for j in range(m): P(K.cached(('l_rw',round(L/m,2),h),lambda k,w=L/m:k.b(-w/2,w/2,0,.36,0,h,'l_wall'),False,''),a[0]+(a[2]-a[0])*(j+.5)/m,a[1]+(a[3]-a[1])*(j+.5)/m,z0,g,'panel',.35)
            sweep([(x0,t0_+.0),(x1,t0_),(x1,t1_),(x0,t1_)],[(-.36,-.0),(.05,-.0),(.05,.09),(-.36,.09)],'l_gl',z1,1.1); pl=rect(x0,x1-.38,t0_+.38,t1_-.38); lawn(pl,z1-.02,edge=False,turf=False); bed(rect(x1-1.7,x1-.4,t0_+.4,t1_-.4),'azalea',.70,z1,False,seed=i,red=.25)
            for j,t in enumerate(np.arange(t0_+2.2,t1_-1.5,5.4)): T(('bansong','maple','pine')[(j+i)%3],x0+1.3,t,z1,.8 if (j+i)%3 else 1.,support=False,leaf='l_leafr' if (j+i)%6==1 else None)
    # A동과 C동 사이로 내려가는 옆 계단
    tb=30.2-.34*27-3.2; ys,p3=stairs(93.4,tb+.02,math.pi/2,7.4,27,Z/27,.34,{9:1.94,18:1.94})
    for s in(90.0,93.4,96.8):
        for a,b in((0,8),(9,17),(18,26)): p,q=p3[a],p3[b]; rail((s,tb+p[0]+.05),(s,tb+q[0]+.3),None,p[1],q[1],.92,True)
    for s in(89.6,97.2):
        k=K.Kit(); e=[(tb-.4,0.)]+[(tb+p3[a][0],p3[a][1]) for a in(0,8,9,17,18,26)]+[(30.2,Z)]
        for (a,za),(b,zb_) in zip(e,e[1:]): k.add([(-.13,a,0),(.13,a,0),(.13,b,0),(-.13,b,0),(-.13,a,za+.12),(.13,a,za+.12),(.13,b,zb_+.12),(-.13,b,zb_+.12)],[(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],'l_gl')
        P(k.mesh('l_ck2',False,''),s,0,0,k='panel',u=.4)
    guide_(89.8,tb-.4,97.0,tb-.4,.012,True)
    return S0
# ================================================================ 배치
sR=lambda t:float(np.interp(t,(-48,-38,77,109,132),(-38.1,-38.2,-41.2,-45.1,-45.2)))      # 앞 도로(시청대로) 가장자리
STALLS=[]                                                                    # 주차 칸 (s,t,방향) : life.py 가 차를 놓을 자리
def H(s,t):
    """그 자리의 바닥 높이(사람·차를 놓을 때)"""
    for a,b,g,W,L,z,ps in STEPS:                                                  # 계단: 딛는 단의 높이
        x=(s-a)*math.cos(g)+(t-b)*math.sin(g); y=-(s-a)*math.sin(g)+(t-b)*math.cos(g)
        if 0<=x<L and abs(y)<W/2: return max([z]+[q for p,q in ps if p<=x])
    if 44<=s<=100 and 30.2<=t<=90: return 0.06 if 54<s<71 and 43.5<t<61.5 else HH if s<72 and t>65.3 else 0. if s<52 and t>58.3 else ZD
    if 36<=s<=72 and 65.3<t<90.7: return HH
    for p,f in TURF:
        if bool(pip(s,t,p)): return float(f(s,t))
    return 0.
arr=lambda v:np.array(list(v))
def bands(axis,seq,w=1.5,off=0.):
    q=arr(seq); return lambda S,T_,I,J,r:q[np.floor(((S if axis=='s' else T_)-off)/w).astype(int)%len(q)]
def speck(base,dark,p): return lambda S,T_,I,J,r:np.where(r.rand(len(S))<p,dark,base)
def pathpat(S,T_,I,J,r): return arr('LLLLLLMMMDDDMMMDDLLLLMMDDD')[I%26]                       # 산책로: 줄마다 굵기가 다른 회색 띠
def ground():
    """땅: 앞 보도, 아래 광장, A동 앞, 주차장, A·C 사이 길, B·D 사이 길"""
    # 밑바탕(포장·잔디 아래. 부지 전체를 덮는다)
    edge=[(sR(t),t) for t in(-48,-38,0,40,77,109,132)]; flat(edge+[(180,132),(180,-30),(152,-30),(152,-48)],'l_lawn',-.035,14.);      # s 152 밖 t -30 아래는 운동장(sur_land.field) 자리라 비운다
    
    [sweep(q,[(-.1,-.42),(.1,-.42),(.1,.0),(-.1,.0)],'l_gl',0,2.) for q in([(180,-30),(180,14)],[(180,126),(180,132),edge[-1]])]; sweep([edge[0],(152,-48)],[(-.1,-.42),(.1,-.42),(.1,.0),(-.1,.0)],'l_gl',0,2.)
    # 앞 보도
    fr=[(sR(t),t) for t in(-40.6,-33.4,0,40,77,109,132)]; pave(fr+[(-39.6,132),(-39.4,109),(-35.6,81),(-30.8,80.8),(-30.8,46.),(-32.4,45.8),(-32.5,-40.6)],lambda S,T_,I,J,r:np.where((np.floor(T_/.9).astype(int)%6==0)|(r.rand(len(S))<.05),'M','L'),.3,.3,0)
    for a in([(sR(t),t) for t in(-40.6,-33.4,0,40,77,109,132)],): sweep(a[::-1],[(-.0,-.35),(.18,-.35),(.18,.0),(.17,.01),(-.0,.01)],'l_gl',.0,1.)
    # 차 들어오는 길과 주차장
    flat([(sR(-47.6),-47.6),(99.6,-47.6),(99.6,-42.4),(24.6,-42.4),(22.2,-40.),(22.2,-37.2),(-26,-37.2),(-29.6,-40.6),(sR(-40.6),-40.6)],'l_asph',.0,12.); [sweep([(a,-47.75),(b,-47.75)],CURB(.15,.13),'l_gl',0.) for a,b in((sR(-47.7),9.3),(17.1,74.2),(81.0,99.7))]      # 9.3~17.1 은 주차 건물(sur_deck) 출입구, 74.2~81 은 남동쪽 길 어귀
    curb([(99.6,-42.25),(24.65,-42.25),(22.35,-40.),(22.35,12.75),(13.55,12.75)],.15,.13,'l_gl',False); curb([(-32.5,-40.45),(-29.65,-40.45),(-26.05,-37.05),(11.35,-37.05),(11.35,-25.55),(-31.1,-25.55),(-31.1,32.55),(13.55,32.55),(13.55,12.75)],.15,.13,'l_gl',False)
    def line(s0,s1,t0,t1,mt='l_line',z=.006): P(K.cached(('l_ln',round(s1-s0,2),round(t1-t0,2),mt),lambda k:k.quad([(-(s1-s0)/2,-(t1-t0)/2,0),((s1-s0)/2,-(t1-t0)/2,0),((s1-s0)/2,(t1-t0)/2,0),(-(s1-s0)/2,(t1-t0)/2,0)],mt),False,''),(s0+s1)/2,(t0+t1)/2,z)
    # A동 앞 야외 주차장: 통로는 아스팔트, 칸은 풀이 섞인 밝은 블록. 도로 쪽·남서쪽·북동쪽에 한 줄씩, 가운데에 등 맞댄 두 줄
    flat([(11.5,-37.2),(22.2,-37.2),(22.2,-20.4),(11.5,-20.4)],'l_asph',.0,12.); flat([(-26,-20.4),(22.2,-20.4),(22.2,12.6),(13.4,12.6),(13.4,27.4),(-26,27.4)],'l_asph',.0,12.)
    stop=K.cached(('l_stop',),lambda k:[k.cb(-.85,.85,-.07,.07,0,.10,'l_rubber',.02),[k.b(x-.09,x+.09,-.072,.072,.02,.101,'l_yel') for x in(-.6,-.2,.2,.6)]],False,''); W2=2.5
    grs=lambda S,T_,I,J,r:np.where((I+J)%2==0,np.where(r.rand(len(S))<.55,'N','T'),np.where(r.rand(len(S))<.25,'G','T'))      # 잔디블록
    def stalls(a0,n,b0,b1,ax,nose):
        """주차 칸 한 줄. ax='s' 면 칸이 s 를 따라 늘어선다. b0~b1 칸의 길이 방향, nose 앞머리가 향하는 쪽(+1: b1, -1: b0)"""
        R=lambda a,b,c,d:(a,b,c,d) if ax=='s' else (c,d,a,b); L_=n*W2; pave(rect(*R(a0,a0+L_,b0,b1)),grs,.25,.25,0,z=.012)
        for i in range(n+1): line(*R(a0+i*W2-.06,a0+i*W2+.06,b0+.1,b1-.1),z=.018)
        q=b0 if nose>0 else b1; line(*R(a0,a0+L_,q-.06,q+.06),z=.018)
        for i in range(n):
            c=a0+W2*(i+.5); e=(b1-.75) if nose>0 else (b0+.75); g=(math.pi/2 if nose>0 else -math.pi/2) if ax=='s' else (0. if nose>0 else math.pi)
            STALLS.append((c,(b0+b1)/2,g) if ax=='s' else ((b0+b1)/2,c,g)); P(stop,*((c,e) if ax=='s' else (e,c)),.012,0. if ax=='s' else math.pi/2)
    stalls(-25.6,14,-25.4,-20.4,'s',-1); stalls(-22.1,14,27.4,32.4,'s',1); stalls(-18.6,18,-31.,-26.,'t',-1); stalls(-12.5,12,-19.6,-14.6,'t',1); stalls(-12.5,12,-14.6,-9.6,'t',-1)
    def isle(p,trees=(),seed=0):
        """줄 끝의 화단: 잔디에 원뿔 상록수와 낮은 관목"""
        lawn(p,.10,edge=False,smin=.75); curb(p,.15,.13,'l_gl'); [P(plant('cone',i%3,.55,1.9),s_,t_,.08,i*1.3,'tree',sc=.9+.08*((i*7)%4)) for i,(s_,t_) in enumerate(trees)]
    isle(rnd(rect(-19.6,-9.6,-15.1,-12.6),.9,5),((-17.6,-13.9),(-14.6,-13.8),(-11.6,-13.9))); isle(rnd(rect(-19.6,-9.6,17.6,20.1),.9,5),((-17.6,18.9),(-14.6,18.8),(-11.6,18.9)))
    isle(rect(-31.,-25.7,-25.4,-18.7),((-29.6,-24),(-29.6,-20.4),(-27.,-24.))); isle(rect(-31.,-22.2,26.5,32.4),((-29.4,31),(-29.4,28),(-26.2,31.),(-23.6,31))); isle(rect(9.5,11.3,-25.4,-20.5),((10.4,-24.4),(10.4,-21.6)))
    pave(rect(12.9,13.4,27.4,32.4),speck('L','M',.2),.25,.5)
    for a,b in((-23.2,-13.),(-23.2,-2.),(-23.2,9.),(-6.4,-13.),(-6.4,4.)):                    # 통로의 화살표
        g=1 if a<-10 else -1; P(K.cached(('l_arw',),lambda k:[k.quad([(-.08,-1.5,0),(.08,-1.5,0),(.08,.6,0),(-.08,.6,0)],'l_line'),k.add([(-.32,.6,0),(.32,.6,0),(0,1.5,0)],[(0,1,2)],'l_line')],False,''),a,b,.008,0. if g>0 else math.pi)
    # 진입로와 주차장 사이: 나무 띠와 보도
    lawn([(-25.8,-36.9),(11.1,-36.9),(11.1,-30.6),(-31.8,-30.6),(-31.8,-39.6),(-29.8,-39.9)],.05,edge=False,seed=2); bed(rect(-25,10.4,-36.5,-35.),'azalea',.74,.05,False,red=.12); hedge([(-31,-30.9),(11,-30.9)],.5,.55,.05,seed=3); [T(('fringe','zelkova','pine')[i%3],-27.+i*7.2,-33.,.05,.82) for i in range(6)]
    pave(rect(-31.8,11.25,-30.5,-25.65),speck('L','M',.14),.3,.6); [line(-28+i*4.,-26+i*4.,-42.6,-42.5,'l_yel') for i in range(13)]; [line(11.9+i*1.05,12.4+i*1.05,-30.2,-26.2,z=.008) for i in range(10)]
    for s,t,a in((-30.3,-10.,0.),(-30.3,16.,0.),(-14.6,-14.6,math.pi/2),(-14.6,19.6,-math.pi/2),(40,-41.7,-math.pi/2),(70,-41.7,-math.pi/2)): P(lamp(8.,1),s,t,.05,a)
    P(pylon(),-33.4,-39.6,0,math.pi/2); bed(rect(-32.4,-31.2,-25.4,35.6),'azalea',.72,.05,red=.15,m=.2); pave([(24.7,-42.1),(26.3,-42.1),(26.3,13),(22.45,13),(22.45,-40.)],speck('L','M',.12),.3,.6)
    # 주차장과 맞이마당 사이: 풀 띠와 낮은 생울타리, 둥근 반송 네 그루
    pave([(-31.1,36.1),(13.6,36.1),(13.6,12.9),(41,12.9),(41,35),(14,35),(14,46.2),(-32.4,46.2),(-32.4,36.1)],lambda S,T_,I,J,r:np.where((S>13.5)&(T_<36),np.where(r.rand(len(S))<.09,'D','T'),arr('LLMDLLLMDDLM')[np.floor(S/1.25).astype(int)%12]),.25,.5,ang=math.pi/2)
    lawn(rect(-31.,13.4,32.7,36.),.05,seed=5); hedge([(-30.4,35.3),(12.8,35.3)],.6,.62,.05,seed=6); bed(rect(-30.4,12.8,33.1,34.4),'azalea',.72,.05,False,red=.2)
    for i in range(4):
        s=-16.+i*7.8; p=arc(s,38.9,1.05,0,342,18); lawn(p,.06,edge=False,turf=False); bed(arc(s,38.9,.95,0,342,12),'lirio',.40,.07,False,seed=i,m=.12); sweep(p,[(-.0,-.1),(.14,-.1),(.14,.07),(-.0,.07)],'l_gl',0,.6,True); T('bansong',s,38.9,.06,1.05)
    for t in(16,20,24): P(cube(),15.4,t,0,.0)
    # 맞이마당 잔디와 물 마당
    W_=[(-29.0,64.2),(-15.0,62.4),(-14.3,76.8),(-28.6,77.8)]; lw=rnd(rect(-32,8.4,45.2,81.6),1.2,6); reed=rnd(W_,1.6,6); hz=lawn(lw,.05,.38,9.,skip=[reed,rect(-11.4,-9.9,44,83),rect(1.4,2.7,44,83)],pit=[reed],smin=.375)
    for a,b in((-11.3,-10.),(1.5,2.6)):                                      # 잔디를 가로지르는 돌띠
        n=36
        for i in range(n): t=45.6+(i+.5)*35.6/n; P(K.cached(('l_slab',round(b-a,2)),lambda k:k.cb(-(b-a)/2,(b-a)/2,-.485,.485,-.12,.05,'l_gl',.008),False,''),(a+b)/2,t,float(hz((a+b)/2,t))+.012,0,mx=Matrix.Rotation(math.atan2(float(hz((a+b)/2,t+.4)-hz((a+b)/2,t-.4)),.8),4,'X')@Matrix.Diagonal((1,35.6/n/.985,1,1)))
    flat(rnd([(-28.6,64.6),(-15.4,62.8),(-14.7,76.4),(-28.2,77.4)],1.4,6),'l_water',.36,30.); sweep(rnd([(-28.8,64.4),(-15.2,62.6),(-14.5,76.6),(-28.4,77.6)],1.4,6),[(-.25,-.4),(.10,-.4),(.10,.06),(-.25,.06)],'l_gl',.40,.9,True); flat(reed,'l_soil',.34,30.)
    rs=rng(9); ip=rnd([(-28.4,64.8),(-15.6,63),(-14.9,76.2),(-28.,77.2)],1.4,6)
    for p in poisson(ip,.62,4,.1):
        d=float(pdist(p[0],p[1],ip)); nz=noise.noise(Vector((p[0]*.23,p[1]*.23,2.)))
        if d<1.5+2.6*max(nz,0) and (nz>-.25 or p[1]>74): P(plant('reed',rs.randint(3),.5,1.5),p[0],p[1],.33,rs.rand()*6.28,'tree',sc=rs.uniform(.8,1.25))
    for i in range(9): a=rs.rand()*6.28; P(rock(i%4,4),-21.6+6.2*math.cos(a),70.2+5.7*math.sin(a),.22,rs.rand()*6,sc=rs.uniform(.25,.6))
    monument(-20.5,53.6,math.pi*1.0+.10); [P(upl(),-23.6,t,float(hz(-23.6,t)),-math.pi/2,'light',.75) for t in(52.,55.2)]
    for i in range(6): P(bollard(),-30+i*7.4,44.3); P(bollard(),-30+i*7.4,82.5)
    for i in range(4): P(bollard(),-14+i*6.6,47.4,float(hz(-14+i*6.6,47.4)))
    # 아래 광장: 띠 포장, 돌 무대, 계단 앞
    lo=[(7.2,46.2),(14,46.2),(14,35),(41,35),(41,30.2),(44,30.2),(44,65.4),(28.2,65.5),(26.4,66.5),(25.2,70),(24.3,76),(24.1,82),(24.8,87.95),(-20,99.6),(-38,105.5),(-37.6,96),(-35.6,81.05),(-30.8,80.85),(-30.8,80.4),(7.2,80.4)]
    pave(lo,lambda S,T_,I,J,r:arr('LLLMDDDMLLLLDDDMMLLL')[np.floor((S+40)/.75).astype(int)%20],.25,.5,ang=math.pi/2)
    st_=[(9.6,48),(13.9,48),(13.9,79),(9.6,79)]; P(K.cached(('l_stage',),lambda k:[k.cb(-2.15+1.075*i+.003,-2.15+1.075*(i+1)-.003,-15.5+1.55*j+.003,-15.5+1.55*(j+1)-.003,-.05,.45,'l_gl',.008) for i in range(4) for j in range(20)],False,''),11.75,63.5); [P(K.cached(('l_stp',),lambda k:[k.cb(-.2,.2,-6+1.5*j+.003,-6+1.5*(j+1)-.003,-.02,.225,'l_gl',.008) for j in range(8)],False,''),14.1,t) for t in(56,72)]
    P(pylon(),12.4,36.4,0,math.pi/2); P(hydrant(),39.4,33.4); P(lamp(5.4),20.5,45.5,0,0.); P(lamp(5.4),20.5,84,0,-1.2); P(lamp(5.4),4,84.4,0,-1.4); P(lamp(5.4),-22,84.6,0,-1.4); P(manhole(),18.5,60.); P(manhole(),4.4,86.)
    drain(26.6,35.4,26.6,65.6); drain(-31,83.4,8.,83.4)
    # 다목적홀 앞뜰: 잔디, 나무 일곱 그루, 둥근 관목, 홀 문으로 가는 굽은 디딤길
    pt=[(35.55,89.2),(31.,88.),(27.4,86.2),(24.5,85.4),(24.4,84.),(27.8,84.7),(31.6,86.5),(35.55,87.7)]; ga=[(35.6,65.7),(28.3,65.7),(26.6,66.7),(25.4,70.1),(24.5,76),(24.3,82),(25.,87.75),(27,87.35),(33.4,87.15),(33.4,89.3),(35.6,89.6)]; h5=lawn(ga,.05,.10,3.,skip=[pt],seed=77); pave(pt,speck('L','M',.2),.25,.5,z=.13)
    for q in([(27.6,67.),(30.6,66.5),(30.2,68.),(27.6,70.6),(26.4,70.6)],[(25.5,75.),(27.2,74.6),(27.4,80.4),(25.3,80.6)],[(28.6,82.6),(30.2,82.8),(29.8,84.4),(28.,83.9)]): bed(rnd(q,.6,4),'azalea',.66,.10,False,hz=h5,seed=int(q[0][1]),m=.1,sc=(1.,1.35))
    [T(k_,s,t,float(h5(s,t)),c,m=.8,leaf=l) for k_,s,t,c,l in(('maple',33.2,68.2,1.05,None),('zelkova',30.6,71.2,.58,None),('fringe',33.4,74.2,.72,None),('maple',30.,77.2,1.1,None),('zelkova',33.2,79.8,.56,None),('fringe',28.,81.8,.7,None),('pine',33.,83.8,.62,None))]
    # B동 발치 화단: 느티나무와 붉은 단풍
    bd=[(33.4,87.2),(33.4,89.2),(31.5,89.6),(-20.5,102.6),(-20.5,98.9),(27,87.4)]; lawn(bd,.05,edge=True,smin=.75); bed([(31.5,88.),(31.5,89.3),(-20,102.2),(-20,100.4)],'azalea',.72,.06,False,red=.12)
    for i in range(10): s=-17.5+i*5.1; t=np.interp(s,(-20,28),(99.9,88.4)); T(('zelkova','maple','fringe','zelkova','fringe')[i%5],s,t,.05,(1.0,.95,1.05,1.,.98)[i%5],m=1.,leaf='l_leafr' if i%5==1 else None)
    # B동 왼쪽 끝과 뒤
    ll_=rnd([(-39.2,106),(-23.4,101.2),(-23.4,131.6),(-39.4,131.6)],1.5); hz2=lawn(ll_,.05,.7,6.); [T('pine',s,t,float(hz2(s,t)),1.) for s,t in((-34.5,109.5),(-29.5,107.4),(-30.5,113.6),(-35.6,116.2),(-28.6,120.4),(-34,125))]; bed(rnd([(-33,111),(-28,109),(-27,117),(-32,119)],1.5),'azalea',.75,.3,False,hz=hz2,red=.3); [P(rock(i,4),s,t,float(hz2(s,t))-.15,i,sc=c) for i,(s,t,c) in enumerate(((-27.2,108.6,.7),(-32.4,121.2,.6),(-36.6,112.8,.5)))]
    lawn([(-22.6,126.6),(66,120.8),(72,120.4),(72,131.6),(-22.6,131.6)],.05,.15,3.); hedge([(-22,131),(71.4,131)],.6,.75,.05,seed=8); [T(('zelkova','fringe')[i%2],-17+i*7.7,129.2,.1,.9,m=1.5) for i in range(12)]
    # B 와 D 사이
    pave([(72.4,90.4),(100.2,90.4),(100.2,131.8),(72.4,131.8)],lambda S,T_,I,J,r:arr('LLLLMDDML')[np.floor(T_/1.2).astype(int)%9],.25,.5)
    m1=rnd(rect(80.6,91.4,97.5,112),2.2,8); hz3=lawn(m1,.34,.40,4.,edge=False); [T(k,s,t,float(hz3(s,t)),c,leaf=l) for k,s,t,c,l in(('maple',83.6,101,1.,None),('maple',88.4,104.4,.95,'l_leafr'),('pine',84.6,108,.8,None),('bansong',88.6,100.2,1.,None))]; bed(rnd(rect(82,87,102.5,106.5),1.2),'azalea',.72,.6,False,hz=hz3)
    m2=rnd(rect(80.6,91.4,117,130),2.2,8); hz4=lawn(m2,.06,.55,4.); [T('zelkova',s,t,float(hz4(s,t)),.95) for s,t in((84,120.5),(88.4,126))]; sweep(m1,[(-.28,-.1),(.12,-.1),(.12,.42),(-.28,.42)],'l_gl',0,1.,True); sweep(m1,[(-.36,.42),(.18,.42),(.18,.48),(-.36,.48)],'l_wood',0,1.6,True); [P(cube(),78.4,t) for t in np.arange(94,130,3.2)]; [P(bollard(),94.2,t) for t in np.arange(95,131,7)]; P(lamp(5.4),78,114.4,0,0)
    lawn([(101,122.2),(126.6,122.6),(140,131.6),(101,131.6)],.05,.3,4.); [T('zelkova',s,t,.2,.9,m=2.) for s,t in((106,126.4),(114,127),(122,126.6))]; hedge([(101.6,131),(138,131)],.6,.75,.05,seed=4)
    # A 와 C 사이: 흰 블록 길이 굽어 흐르고 가장자리는 블록 단위로 들쭉날쭉
    def flow(S,T_,I,J,r):
        c=93.6-6.5*np.exp(-((T_+2)/11.)**2); d=np.abs(S-c)+(r.rand(len(S))-.5)*1.3; q=np.where(d<4.4,'W','D'); return np.where((d<4.4)&(r.rand(len(S))<.10),'L',np.where((d>=4.4)&(r.rand(len(S))<.22),'M',q))
    pave([(71.5,-16.3),(87.4,-16.3),(87.4,-42.2),(101.6,-42.2),(101.6,22.8),(100.9,22.8),(100.9,30.1),(83.7,30.1),(83.7,13.4),(71.5,13.4)],flow,.3,.9,.5)
    for i,(s,t,a,b) in enumerate(((97.4,-9,1.9,4.6),(97.4,-29,1.7,4.6),(77.6,-2.,2.4,5.4))): p=arc(s,t,a,0,342,20,b); lawn(p,.42,.25,2.,edge=False); sweep(p,[(-.30,-.1),(.10,-.1),(.10,.42),(-.30,.42)],'l_gm',0,.9,True); sweep(p,[(-.36,.42),(.16,.42),(.16,.49),(-.36,.49)],'l_wood',0,1.5,True); T(('zelkova','maple','fringe')[i],s,t-1.6,.55,.8,support=False,m=1.5); bed(rnd(arc(s,t+1.6,1.4,0,345,12,2.),.1,2),'azalea',.66,.5,False,seed=i,red=.4)
    drain(88.,-41.5,88.,13.); [P(cube(),s,-41.4) for s in np.arange(89,100,2.4)]; P(lamp(5.4),73.4,9.5,0,0.); P(lamp(5.4),98.9,-20,0,math.pi); [P(bollard(),99.2,t) for t in(-40,-35,-22,-16,0,8)]
def garden():
    """집현원: C동과 D동 사이의 뜰. 띠 모양 잔디와 길, 물, 정자"""
    # 양옆의 넓은 길(가로 띠), 가운데 길들
    pave(rect(101,179.6,24.7,31.8),pathpat,.2,.3)
    pave([(101,90.0),(101,86.9),(141,86.9),(179.6,112),(179.6,119.4),(140,92.0),(139,90.2)],pathpat,.2,.3)
    pave(rect(101,114.6,31.8,44),speck('W','L',.25),.3,.6); pave([(114.6,31.8),(123.0,31.8),(125.2,86.9),(114.6,86.9)],speck('W','L',.25),.3,.6); pave(rect(108.9,114.6,59.6,86.9),speck('W','L',.25),.3,.6); pave(rect(108.9,114.6,44,52.8),speck('W','L',.25),.3,.6); pave(rect(112.2,114.6,52.8,59.6),speck('W','L',.25),.3,.6)
    k=-.05; ln=lambda s,t:s+k*(t-58)*-1.; inner=lambda s:float(np.interp(s,(101,141,179.6),(86.9,86.9,112)))
    def strip(s0,s1,t0=31.2,t1=None): f=lambda s:min(inner(s),t1 or 999); return [(ln(s0,t0),t0),(ln(s1,t0),t0),(ln(s1,f(s1)),f(s1)),(ln(s0,f(s0)),f(s0))]
    paths=((128.6,131.6),(143.6,145.8),(151.2,152.7),(158.4,160.6),(166.2,167.6)); 
    for i,(a,b) in enumerate(paths): pave(strip(a-.35,b+.35,31.8),(lambda S,T_,I,J,r:arr('WWWDMLWWMD')[np.floor(T_/1.1).astype(int)%10]) if i==0 else speck('W','L',.3),.3,.6,ang=0. if i==0 else k*0)
    lw=((123.6,128.4),(131.8,143.4),(146,151.),(152.9,158.2),(160.8,166.),(167.8,174.6)); pond=[(ln(139.4,52),52),(ln(142.6,51),51.5),(ln(142.9,66),66),(ln(142.3,74.6),74.6),(ln(140.4,76.5),76.5),(ln(139.2,75),75)]; court=[(ln(132,37),37),(ln(142.6,37),37),(ln(142.6,50),50),(ln(139.2,50.6),50.6),(ln(132,50.6),50.6)]; pool=[(ln(133.,51),51),(ln(138.7,51),51),(ln(138.7,76.5),76.5),(ln(133.,76.5),76.5)]
    HZ=[]
    for i,(a,b) in enumerate(lw):
        for j,(t0,t1) in enumerate(((31.5,46.6),(48.,73.2),(74.6,None)) if i!=1 else ((31.5,None),)):
            p=strip(a,b,t0,t1); p=[(s,t) if t<999 else(s,inner(s)-.3) for s,t in p]
            hz=lawn(p,.05,0. if i!=1 else .22,2.6,skip=[pond,court,pool] if i==1 else [],pit=[pond,court,pool] if i==1 else [],seed=i*10+j,mt='l_gl'); HZ.append((ccw(p),hz)); 
            if i!=1 and j<2: pave(rect(ln(a,t1+.7)-.05,ln(b,t1+.7)+.05,t1-.3,t1+1.7),speck('W','L',.3),.3,.6,z=.004)
            if i!=1: hedge([(p[1][0]-.45,t0+.5),(p[2][0]-.45,p[2][1]-.6)] if j%2 else [(p[0][0]+.45,t0+.5),(p[3][0]+.45,p[3][1]-.6)],.42,.38,.05,seed=i*5+j)
    ht=lambda s,t:next((float(h(s,t)) for p,h in HZ if bool(pip(s,t,p))),.02)
    kinds=['zelkova','fringe','zelkova','maple','zelkova','pine','fringe','zelkova']; r=random.Random(5); q=0
    for i,(a,b) in enumerate(lw):
        if i==1: continue
        m=(a+b)/2; tt=34.5+(i%2)*3.4
        while tt<inner(m)-2:
            if not(46<tt<48.6 or 72.8<tt<75.) and r.random()<.93: k_=kinds[q%8]; T(k_,ln(m,tt)+r.uniform(-1.,1.),tt,ht(ln(m,tt),tt),r.uniform(.82,1.02),leaf='l_leafr' if k_=='maple' and q%3==0 else None)
            tt+=r.uniform(6.2,7.8); q+=1
    for i in(2,4,5): a,b=lw[i]; [bed(rnd([(ln(a+.8,t),t),(ln(b-1.4,t),t),(ln(b-1.4,t+5),t+5),(ln(a+.8,t+5),t+5)],1.6,6),'azalea',.74,.25,False,hz=ht,seed=i,red=.25 if t>60 else 0.) for t in((38,62,80) if i!=4 else (52,88))]
    # 정자, 물, 바위
    pave(court,speck('L','M',.18),.3,.6,z=.13,drop=False); curb(court,.15,.05,'l_gl',True,.10)
    x,y=ln(135.6,45.4),45.4; [P(me,x,y,.14,math.radians(12),'land' if i==0 else 'roof',(uu(x,y)+.03*i)) for i,me in enumerate(jeongja())]
    P(K.cached(('l_jl',),lambda k:[k.cyl((0,0,2.55),.16,.16,M['l_wood2'],6),k.cyl((0,0,2.50),.14,.05,M['l_lampw'],6)],False,''),x,y,.14,0,'light',.7)
    P(K.cached(('l_pad',),lambda k:k.lathe((0,0,0),[(2.75,-.1),(2.75,.12),(2.72,.14),(.0,.14)],M['l_gl'],6),False,''),x,y,.0,math.radians(12))
    flat(pool,'l_water',.50,40.); sweep(pool,[(-.05,-.3),(.38,-.3),(.38,.56),(-.05,.56)],'l_gd',0,1.4,True); sweep(pool,[(-.10,.56),(.44,.56),(.44,.63),(-.10,.63)],'l_gd',0,1.4,True)
    flat(rnd(pond,1.2,5),'l_soil',.06,40.); flat(rnd(pond,1.2,5),'l_water',.16,40.); rs=rng(3); pb=rnd(pond,1.2,5)
    for i in range(46):
        a,b=pb[i*len(pb)//46],pb[(i*len(pb)//46+1)%len(pb)]; s,t=np.array(a)*.5+np.array(b)*.5+rs.uniform(-.25,.25,2); P(rock(i%6,4),s,t,-.10,rs.rand()*6.28,sc=float(rs.choice([.22,.3,.36,.5,.7],p=[.2,.3,.25,.17,.08])))
    for i in range(26): t=rs.uniform(53,75); s=ln(rs.choice([139.9,142.2])+rs.uniform(-.2,.2),t); P(plant('reed' if i%3 else 'lirio',i%3,*((.5,1.5) if i%3 else (.4,))),s,t,.08,rs.rand()*6,'tree',sc=rs.uniform(.45,.8))
    for t,a in((39.,.1),(42.2,.0),(48.,.2)): P(flatbench(),ln(140.8,t),t,.14,math.pi/2+a)
    P(minwall(),ln(143.0,79.),79.,.2,math.pi/2-.05); P(minwall(),ln(134.4,34.4),34.4,.15,.1); P(fountain(),ln(132.4,38.6),38.6,.13,math.pi); P(lounger(),ln(148.4,55),55,.32,math.pi/2); P(lounger(),ln(148.6,58.4),58.4,.32,math.pi/2-.2); P(lounger(),ln(163,41),41,.3,1.3)
    # 앞쪽 쉼터: 탁자, 둥근 나무 화분
    for i,(s,t) in enumerate(((112.4,63.4),(111.9,68.2),(117.6,65.6),(112.6,73.4),(118.8,71.2),(116.2,76.6),(111.8,79.6),(119.6,79.8),(119.,47.2),(116.4,49.8))): P(tableset(),s,t,0,i*.7)
    for s,t,q in((121,58.6,'bansong'),(121.2,67.6,'maple'),(117.,83.4,'zelkova'),(111.6,48.,'bansong')): p=arc(s,t,1.55,0,342,20); sweep(p,[(-.30,-.1),(.05,-.1),(.05,.42),(-.30,.42)],'l_gl',0,.8,True); lawn(arc(s,t,1.4,0,342,16),.36,.12,1.,edge=False,turf=False); bed(arc(s,t,1.32,0,342,14),'lirio',.42,.42,False,seed=int(t),m=.15); T(q,s,t,.42,.9,support=False)
    [P(lamp(5.4),s,t,0,a) for s,t,a in((114.8,45.4,.5),(115.2,61.,.2),(121.8,74.6,2.6),(110.2,76.,.0))]
    kiosk(103.4,122.8,34.4,42.); flat(rect(103.5,121.6,34.6,41.8),'k_dark',.02,30.)
    for i,(a,b) in enumerate(paths[1:]): [P(backbench(),ln(b+.55,t),t,.12,math.pi/2) for t in((36.5,40.5,80.) if i%2 else (55,59,64,82))]
    for i in range(10): P(bollard(),104+i*8.2,31.75); P(bollard(),104+i*8.2,24.6)
    for i in range(9): s=106+i*8.8; P(bollard(),s,inner(s)-.65); 
    for s,t,a in((127.,33,0),(149.6,46.9,math.pi),(149.6,74,0),(164.6,46.9,math.pi),(164.2,74,0),(126.4,84.6,-1.)): P(lamp(5.4),s,t,0,a)
    drain(101.5,30.95,179,30.95); P(pylon(),125.6,30.2,0,0); P(manhole(),110,28.); P(manhole(),150,28.6)
    # C동 쪽 화단과 D동 쪽 화단, 뒤 가장자리
    lawn([(101,23.2),(158.6,24.2),(179.6,18.4),(179.6,24.4),(159,24.9),(101,24.9)],.05,smin=.75); bed([(104,23.3),(157,24.),(157,24.7),(104,24.6)],'azalea',.72,.05,False,m=.25,red=.2); [T(('fringe','maple','fringe')[i%3],163+i*7.4,21.2+.3*i,.05,.85,m=1.6) for i in range(2)]
    dd=[(141,93.2),(179.6,120.0),(179.6,122.4),(141.4,95.)]; lawn([(140.4,92.6),(179.6,119.9),(179.6,123.4),(140.6,93.9)],.05,smin=.75); hedge([(143.,94.7),(178,119.9)],.5,.5,.05,seed=6); [T(('maple','fringe')[i%2],*(np.array([147,97.6])+np.array([.823,.568])*i*7.6-np.array([-.568,.823])*.2),.05,.72,m=1.0) for i in range(5)]
    pave([(101,90.),(139,90.2),(140.4,92.4),(140,92.7),(101,92.7)],speck('L','M',.1),.3,.6)
    pave(strip(174.9,177.,31.8,111.),speck('W','L',.3),.3,.6); lawn([(ln(177.2,31.9),31.9),(179.85,31.9),(179.85,111.6),(ln(177.2,110.4),110.4)],.05,edge=False,smin=.75)
    # C동 바깥쪽 뜰: 별동(bld_c.annex, s 108~141.5, t -35~-21)과 C동 사이의 길, 별동 옆 포장 마당과 C동을 따라 가는 길, 나머지는 풀밭과 솔숲. s 151.5 밖 t -30 아래는 운동장(sur_land) 자리
    pave([(101.9,-20.8),(142.,-20.8),(142.,-16.9),(101.9,-16.3)],speck('M','D',.25),.3,.6)
    pave([(142.,-36.2),(151.5,-36.2),(151.5,-29.7),(179.7,-29.9),(179.7,-22.6),(151.5,-19.8),(142.,-16.9)],bands('s','LMMLMMML',1.2),.3,.6); curb([(179.7,-22.45),(151.5,-19.65),(142.,-16.75),(101.9,-16.15)],.15,.09,'l_gl',False); curb([(151.65,-36.2),(151.65,-29.9),(179.7,-30.05)],.15,.09,'l_gl',False)
    lawn([(101.9,-15.),(104,-14.2),(150,-12.4),(179.6,-19.4),(179.6,-22.3),(151.4,-19.5),(142.,-16.6),(101.9,-16.)],.05,edge=False,smin=.75); [T(('fringe','maple','zelkova')[i%3],154.5+i*5.4,-16.9-i*.75,.05,.8,m=1.8) for i in range(5)]
    pw=[to_st(x,y) for x,y in EL]+[to_st(x,y) for x,y in ER[::-1]]; b=[(101.9,-20.9),(108.2,-20.9),(115.8,-35.3),(141.9,-35.3),(141.9,-36.3),(151.6,-36.3),(151.6,-47.6),(101.9,-47.6)]; h2=lawn(b,.05,.10,5.,edge=False,skip=[pw],seed=2)
    off=lambda s,t:not bool(pip(s,t,pw)) and float(pdist(s,t,pw))>2.4
    [T(k_,s,t,float(h2(s,t)),c,m=2.) for k_,s,t,c in(('pine',124,-39.4,.95),('zelkova',130.5,-41.8,.9),('pine',136.4,-39.6,1.),('pine',134.,-45.6,.9),('fringe',142.,-41.4,.95),('zelkova',147.4,-44.4,.95),('pine',148.,-39.2,.85),('fringe',105.6,-42.6,.8)) if off(s,t)]
    for s,t in((128.,-37.4),(139.,-38.4),(145.,-46.)): bed(rnd([(s-3.,t-1.),(s+3.,t-1.),(s+3.,t+1.),(s-3.,t+1.)],.8,5),'azalea',.74,.12,False,seed=int(s),red=.3)
    for t in(-24.6,-28.8,-33.): P(backbench(),143.,t,0.,-math.pi/2)
    P(lamp(5.4),141.4,-18.6,0,math.pi/2); P(lamp(5.4),152.6,-28.6,0,math.pi); P(lamp(5.4),170.,-21.8,0,-math.pi/2); [P(bollard(),142.6+i*1.6,-35.9) for i in range(6)]
def streettrees():
    """앞 보도 가로수와 가로등. 정면 시야(t 38~84)는 비워 둔다"""
    for t in list(np.arange(-30,38,7.6))+list(np.arange(88,131,7.6)): s=sR(t)+1.7; P(tgrate(),s,t,.006); T('zelkova',s,t,.0,1.0)
    for t in(-26,2,28,92,116): P(lamp(8.,1),sR(t)+.75,t,0,math.pi)
    hedge([(-32.15,-39.4),(-32.15,-26)],.5,.6,seed=12); [P(cube(),-33.6,t) for t in np.arange(46,82,3.)]
def night():
    """나무 밑 투광등: 뜰과 광장의 큰 나무 몇 그루"""
    r=random.Random(3); n=0
    for s,t,k_,sc in list(TREES):
        if k_ in('zelkova','maple','fringe','bloom','pine') and(101<s<174 and 32<t<112 or -34<s<30 and 85<t<104 or -33<s<-6 and 17<t<44 or 78<s<93 and t>95) and r.random()<.42: a=r.random()*6.28; P(upl(),s+math.sin(a)*1.1,t-math.cos(a)*1.1,.06,a,'light',lg='city'); n+=1
    print('투광등',n)
# ================================================================ 단지 밖으로 이어지는 자리(배경 땅과 길을 놓은 뒤)
EL=[(-49.4,-60),(-49.9,-66),(-49.6,-70),(-48,-80),(-46.8,-90),(-45.8,-100),(-46.6,-110),(-48,-118),(-53,-124.5),(-58,-129.5),(-61.6,-135),(-63.4,-142),(-64.2,-149)]      # 보행로 동쪽 갈래의 밝은 띠: 서쪽 가장자리와 동쪽 가장자리(월드 좌표, 위성사진에서 잼)
ER=[(-45.,-60),(-45.,-66),(-44.4,-70),(-42.2,-80),(-40.4,-90),(-39.6,-100),(-38.4,-110),(-38,-118),(-41.4,-124.5),(-49,-130),(-56.4,-135),(-59,-142),(-60,-149)]
class Meshes:
    """놓인 메시들의 면을 상자 안에서만 읽는다: 높이(z), 재질 이름"""
    def __init__(g,names,box):
        from mathutils.bvhtree import BVHTree; g.F=[]; V=[]; F=[]
        for o in names:
            o=bpy.data.objects.get(o) if isinstance(o,str) else o
            if o is None or o.type!='MESH': continue
            m=o.data; n=len(m.vertices); c=np.empty(n*3,'f4'); m.vertices.foreach_get('co',c); c=c.reshape(-1,3); W=np.array(o.matrix_world,'f8'); c=c@W[:3,:3].T+W[:3,3]; k=(c[:,0]>box[0])&(c[:,0]<box[1])&(c[:,1]>box[2])&(c[:,1]<box[3]); nf=len(m.polygons); a=np.empty(nf,'i4'); t=np.empty(nf,'i4'); mi=np.empty(nf,'i4'); m.polygons.foreach_get('loop_start',a); m.polygons.foreach_get('loop_total',t); m.polygons.foreach_get('material_index',mi); l=np.empty(len(m.loops),'i4'); m.loops.foreach_get('vertex_index',l); nm=[q.name.split('.')[0] if q else '' for q in m.materials] or ['']
            for i in np.nonzero(k[l[a]])[0]:
                q=l[a[i]:a[i]+t[i]]
                if k[q].all(): F.append(tuple(range(len(V),len(V)+len(q)))); V+=[tuple(map(float,c[j])) for j in q]; g.F.append(nm[mi[i]])
        g.V=np.array(V).reshape(-1,3); g.P=F; g.B=BVHTree.FromPolygons(V,F) if F else None
    def z(g,x,y):
        h=g.B.ray_cast(Vector((float(x),float(y),200.)),Vector((0,0,-1)))if g.B else (None,)*4; return (h[0].z,g.F[h[2]]) if h[0] is not None else (None,None)
def sink(inside,zf,keep=()):
    """배경 땅과 길섶을 새 바닥(zf) 밑으로 누른다. keep 재질(보도·차도)의 점은 그대로. 풀 무더기와 길가 관목은 치운다"""
    for nm in('Land','Roads','RoadApron','Road_hedge'):
        o=bpy.data.objects.get(nm)
        if o is None or o.type!='MESH': continue
        m=o.data; n=len(m.vertices); c=np.empty(n*3,'f4'); m.vertices.foreach_get('co',c); c=c.reshape(-1,3); i=np.nonzero(inside(c[:,0].astype(float),c[:,1].astype(float)))[0]
        if nm=='Road_hedge': c[i,2]=-60
        else:
            if keep and nm=='Roads' and len(i):
                nf=len(m.polygons); a=np.empty(nf,'i4'); t=np.empty(nf,'i4'); mi=np.empty(nf,'i4'); m.polygons.foreach_get('loop_start',a); m.polygons.foreach_get('loop_total',t); m.polygons.foreach_get('material_index',mi); l=np.empty(len(m.loops),'i4'); m.loops.foreach_get('vertex_index',l); bad=np.isin(mi,[j for j,q in enumerate(m.materials) if q and q.name.split('.')[0] in keep]); hold=np.zeros(n,bool); hold[l[np.repeat(bad,t)]]=True; i=i[~hold[i]]
            c[i,2]=np.minimum(c[i,2],zf(c[i,0].astype(float),c[i,1].astype(float))-.35)
        if len(i): m.vertices.foreach_set('co',c.ravel()); m.update()
        print('   단지 밖 자리의',nm,'점',len(i),flush=True)
    for o in bpy.data.objects:
        if o.type!='MESH' or not o.name.startswith(('WeedG','WeedS')) or len(o.data.vertices)%4: continue
        m=o.data; n=len(m.vertices); c=np.empty(n*3,'f4'); m.vertices.foreach_get('co',c); c=c.reshape(-1,4,3); q=c.mean(1).astype(float); i=inside(q[:,0],q[:,1])
        if i.any(): c[i,:,2]=-60; m.vertices.foreach_set('co',c.ravel()); m.update()
def st_(x,y): dx,dy=np.asarray(x,float)-O[0],np.asarray(y,float)-O[1]; return dx*U[0]+dy*U[1],dx*V[0]+dy*V[1]
def roadside():
    """집현원의 남동쪽 끝(s 180)에서 한누리대로 보도까지: 완만한 풀밭, 길과 나란한 흰 산책로 두 줄과 가로 길, 줄무늬 보행로 두 줄, 드문드문 선 나무"""
    global DZ
    if bpy.data.objects.get('Roads') is None: print('   길이 없어 길가 풀밭을 건너뜀'); return
    G_=Meshes(['Roads'],(60,150,-125,25)); T0,T1=12.,133.; tt=np.arange(T0,T1+.1,1.); iw=[i for i,q in enumerate(G_.F) if q in('r_walk','r_bike','r_kerb','r_plant')]; vi=np.array(sorted({j for i in iw for j in G_.P[i]})); v=G_.V[vi]; S,T_=st_(v[:,0],v[:,1]); ok=(S>193)&(S<234); S,T_,Zv=S[ok],T_[ok],v[ok,2]; se=[];ze=[]
    for t in tt: k=np.nonzero(abs(T_-t)<1.1)[0]; j=k[np.argmin(S[k])] if len(k) else None; se.append(S[j] if j is not None else np.nan); ze.append(Zv[j] if j is not None else np.nan)
    se,ze=[np.interp(tt,tt[~np.isnan(q)],np.array(q)[~np.isnan(q)]) for q in(np.array(se),np.array(ze))]; md=lambda q,n:np.median(np.stack([np.pad(q,n,'edge')[i:i+len(q)] for i in range(2*n+1)]),0); av=lambda q,n:np.convolve(np.pad(q,n,'edge'),np.ones(2*n+1)/(2*n+1),'valid'); sm_=av(md(se,3),2); se=np.where(abs(se-sm_)<.5,se,sm_); ze=av(md(ze,3),2)
    sE=lambda t:np.interp(t,tt,se); zE=lambda t:np.interp(t,tt,ze); E3=lambda q:np.clip(q,0,1)**2*(3-2*np.clip(q,0,1)); print('   길가 풀밭: 보도 안쪽 s',se.min().round(1),se.max().round(1),'높이',ze.min().round(2),ze.max().round(2),flush=True)
    import sur_land as SL; gs=np.arange(178,240,1.); A,B=np.meshgrid(gs,tt); q=np.array([O[0]+U[0]*A+V[0]*B,O[1]+U[1]*A+V[1]*B]); hh=SL.HH(q[0],q[1])
    def bil(s,t): i=np.clip((s-gs[0]),0,len(gs)-1.001); j=np.clip(t-T0,0,len(tt)-1.001); a,b=i.astype(int),j.astype(int); u,w=i-a,j-b; return hh[b,a]*(1-u)*(1-w)+hh[b,a+1]*u*(1-w)+hh[b+1,a]*(1-u)*w+hh[b+1,a+1]*u*w
    def zf(s,t):
        s,t=np.asarray(s,float),np.asarray(t,float); u=np.clip((s-180)/(sE(t)-180),0,1); z=(zE(t)-.02)*(.55*u+.45*u*u*(3-2*u)); k=E3((t-T0)/6)*E3((T1-t)/5)*(1.) ; k=np.maximum(k,E3((u-.8)/.2)); return z*k+(bil(s,t)+.03)*(1-k)
    ed=lambda t0,t1,o=.08,n=2.:[(float(sE(t))+o,float(t)) for t in np.linspace(t0,t1,max(2,round(abs(t1-t0)/n)))]
    zone=[(180.02,T0)]+ed(T0,T1)+[(180.02,T1)]; za=np.array(zone); ins=lambda x,y:pip(*st_(x,y),zone); sink(ins,lambda x,y:zf(*st_(x,y)),('r_walk','r_bike','r_kerb','r_plant','r_gutter','asphalt_sur','asphalt_jn','r_seal','r_tactile'))
    try: import campus; campus.clear_lot([st(*p) for p in zone],'길가 풀밭')
    except Exception as e: print('  나무 치우기 건너뜀',repr(e)[:100])
    DZ=zf
    try:
        flat(zone,'l_lawn',-.01,2.5)
        k=(tt>28)&(tt<114); pf=np.polyfit(tt[k],se[k],1); pf[1]+=float(np.percentile(se[k]-np.polyval(pf,tt[k]),12)); W1=lambda t:np.polyval(pf,t)-6.6; W2=lambda t:np.polyval(pf,t)-12.6; GP=lambda t:187.2-(t-76)*.055; tb=[25.2,31.4]
        pave([(180.05,24.7),*ed(24.7,31.8,.05),(180.05,31.8)],pathpat,.2,.3,z=.03); pave([(179.7,112.),*ed(112.,119.4,.05),(179.7,119.4)],pathpat,.2,.3,z=.03)
        ln_=lambda f,w,a,b,n=2.5:[(float(f(t))-w,float(t)) for t in np.linspace(a,b,round((b-a)/n))]+[(float(f(t))+w,float(t)) for t in np.linspace(b,a,round((b-a)/n))]
        for f,w,c,sd in((W1,.8,speck('W','L',.3),1),(W2,.8,speck('W','L',.3),2),(GP,1.,speck('M','L',.2),3)): pave(ln_(f,w,31.9,111.9),c,.3,.6,z=.035,seed=sd)
        cr=lambda t0,t1,w=.8:[(177.2,t0-w),(180.1,t0-w),(float(sE(t1))+.05,t1-w),(float(sE(t1))+.05,t1+w),(180.1,t0+w),(177.2,t0+w)]      # 가로 길
        for a,b in((86.5,93.),(37.,34.6)): pave(cr(a,b),speck('W','L',.3),.3,.6,z=.07)
        cs=lambda s,a,b:a+(b-a)*(s-180)/36.
        L_=[]                                                                       # 잔디: 산책로 사이사이
        for f,g,o0,o1 in((lambda t:180.1,GP,.0,1.05),(GP,W2,1.05,.85),(W2,W1,.85,.85),(W1,lambda t:sE(t)-1.6,.85,.0)):
            for a,b in((32.,'A'),('A','B'),('B',111.8)):
                q0=lambda s:a if a!='A' and a!='B' else cs(s,37.,34.6)+.9 if a=='A' else cs(s,86.5,93.)+.9; q1=lambda s:b if b!='A' and b!='B' else cs(s,37.,34.6)-.9 if b=='A' else cs(s,86.5,93.)-.9
                m0,m1=(q0(f(60))+q0(g(60)))/2,(q1(f(60))+q1(g(60)))/2; ts=np.linspace(m0,m1,max(2,round((m1-m0)/3)))
                fit=lambda s,t,i:min(max(t,q0(s)),q1(s)); lf=[(float(f(t))+o0,t) for t in ts]; rt=[(float(g(t))-o1,t) for t in ts]
                lf=[(s,q0(s) if i==0 else q1(s) if i==len(lf)-1 else t) for i,(s,t) in enumerate(lf)]; rt=[(s,q0(s) if i==0 else q1(s) if i==len(rt)-1 else t) for i,(s,t) in enumerate(rt)]
                if m1-m0>1.5: L_.append(lawn([p for i,p in enumerate(lf+rt[::-1])],.05,.02,3.,edge=False,smin=.75,seed=len(L_)))
        lawn([(180.1,119.7),*ed(119.7,131.8,-1.6),(183.4,131.8),(183.4,127.),(181.8,125.6),(180.1,124.4)],.05,.02,3.,edge=False,smin=.75,seed=41)
        lawn([(181.,17.6),(193.6,14.2),*ed(14.2,24.5,-1.6),(180.1,24.5)],.05,.02,3.,edge=False,smin=.75,seed=42)
        for a,b in((13.4,24.4),(36.2,91.6),(94.4,111.6),(119.8,131.6)):                             # 보도 옆: 낮은 관목 띠와 어린 나무
            q=[(float(sE(t))-1.5,float(t)) for t in np.linspace(a,b,round((b-a)/2.5))]+[(float(sE(t))-.2,float(t)) for t in np.linspace(b,a,round((b-a)/2.5))]; bed(q,'azalea',.72,.05,False,seed=int(a),m=.2,red=.12)
            for t in np.arange(a+2.5,b-1,8.4): T('zelkova' if int(t)%3 else 'fringe',float(sE(t))-3.1,float(t),.05,.62,m=1.5)
        r=random.Random(12)
        for f,o,t0,k_ in((GP,2.6,40.,('zelkova','fringe','pine')),(GP,-2.9,44.,('fringe','zelkova','maple')),(W2,2.6,46.,('zelkova','pine','fringe'))):
            for i,t in enumerate(np.arange(t0,108,11.2)):
                t+=r.uniform(-1.6,1.6); s=float(f(t))+o+r.uniform(-.5,.5)
                if min(abs(t-cs(s,37.,34.6)),abs(t-cs(s,86.5,93.)))>2.2 and s>181.5: T(k_[i%3],s,t,.05,r.uniform(.7,.95),m=2.)
        for s,t,q,c in((184.6,122.6,'zelkova',.95),(191.,126.4,'pine',.9),(188.4,21.4,'pine',.9),(197.,18.4,'zelkova',.95),(205.,20.8,'fringe',.9)): T(q,s,t,.05,c,m=1.8)
        for t in(48,72,100): P(lamp(5.4),float(W1(t))-1.5,t,.03,math.pi); P(backbench(),float(W2(t+5))+1.35,t+5,.04,-math.pi/2)
    finally: DZ=None
def eastwalk():
    """4로 교차로로 가는 공공보행통로의 동쪽 갈래. 서쪽 갈래(bld_nuri.walkway)와 같은 높이로 오르고 사이는 풀 섬으로 잇는다"""
    if bpy.data.objects.get('Roads') is None: return
    c=bpy.data.collections.get('T_nuri'); N_=[o for o in(c.objects if c else ()) if o.name.split('.')[0].startswith('nuri') and o.data.name.split('.')[0] in('nr_walk','nr_ebank','nr_apron')]; box=(-85,-18,-165,-50); W_=Meshes([o for o in N_ if o.data.name.startswith('nr_walk')],box); G_=Meshes(['Roads','Land'],box)
    ys=np.arange(-61.,-149.1,-1.); ix=lambda P_,y:np.interp(-y,[-p[1] for p in P_],[p[0] for p in P_]); a,b=ix(EL,ys),ix(ER,ys); av=lambda q,n:np.convolve(np.pad(q,n,'edge'),np.ones(2*n+1)/(2*n+1),'valid'); a,b=av(a,2),av(b,2)
    gz=np.array([[(lambda q:q if q is not None else -.3)(G_.z(x,y)[0]) for x in np.linspace(p-1.,q+1.,7)] for p,q,y in zip(a,b,ys)]); on=np.array([G_.z((p+q)/2,y)[1] in('r_walk','r_bike','r_kerb','asphalt_sur','asphalt_jn','r_plant','r_gutter') for p,q,y in zip(a,b,ys)]); on&=ys<-120; n=int(np.argmax(on)) if on.any() else len(ys); ys,a,b,gz=ys[:n],a[:n],b[:n],gz[:n]
    zend=G_.z((a[-1]+b[-1])/2,ys[-1]-1.2)[0] or gz[-1].max(); s0,t0=st_((a+b)/2,ys); u=np.clip((ys[0]-6-ys)/(ys[0]-6-ys[-1]),0,1); zl=.035+(zend-.02)*u; wx=[]; wz=[]
    for y in ys:                                                                   # 서쪽 갈래의 동쪽 끝과 그 높이
        h=[(x,W_.z(x,y)[0]) for x in np.arange(-72,-44,.25)]; h=[q for q in h if q[1] is not None]; wx.append(h[-1][0] if h else np.nan); wz.append(h[-1][1] if h else np.nan)
    wx,wz=np.array(wx),np.array(wz); ok=~np.isnan(wz); z=np.where(ok,np.nan_to_num(wz),zl) if ok.any() else zl; z=av(z,4); z[:6]=np.linspace(.035,z[6],6) if n>6 else z[:6]; z[-5:]+=(zend-.01-z[-1])*np.linspace(0,1,5); z=np.maximum(z,av(gz.max(1),3)+.04); z=np.maximum(z,gz[:,1:-1].max(1)+.02); print('   보행로 동쪽 갈래:',n,'줄, 높이',z[0].round(2),z[len(z)//2].round(2),z[-1].round(2),'서쪽 갈래와 맞댄 줄',int(ok.sum()),flush=True)
    V_=[];F_=[];MI=[]; cols=[]
    m1,m2=('nr_walk','nr_walkd') if 'nr_walk' in M else ('l_gl','l_gd'); D_=1.0; bk=4.
    for i,y in enumerate(ys):
        w=wx[i] if ok[i] and wx[i]<a[i]-D_-.25 else a[i]-D_-(.3 if not ok[i] else .02); zw=wz[i] if ok[i] and wx[i]<a[i]-D_-.25 else z[i]-(.0 if ok[i] else .12); xs=[w,(w+a[i]-D_)/2,a[i]-D_,a[i]]+[a[i]+(b[i]-a[i])*q for q in(.25,.5,.75)]+[b[i],b[i]+D_]+[b[i]+D_+bk*q for q in(.3,.65,1.)]; g=G_.z(xs[-1],y)[0]; g=min(g if g is not None else -.05,z[i]+1.5) if y<-73 else max(g if g is not None else 0.,.0); zz=[zw-.01,(zw+z[i])/2+.10*min(1,(a[i]-D_-w)/2),z[i]-.01]+[z[i]]*6+[z[i]+(g+.02-z[i])*q for q in(.22,.62,1.)]; V_+=[(x,y,h) for x,h in zip(xs,zz)]
    q=12; col=[2,2,1,0,0,0,0,1,2,2,2]
    for i in range(n-1):
        for j in range(q-1): F_.append((i*q+j,(i+1)*q+j,(i+1)*q+j+1,i*q+j+1)); MI.append(col[j])
    me=bpy.data.meshes.new('l_ewalk'); me.from_pydata([tuple(map(float,v)) for v in V_],[],F_); [me.materials.append(M[k]) for k in(m1,m2,'l_lawn')]; me.polygons.foreach_set('material_index',MI); me.polygons.foreach_set('use_smooth',[True]*len(F_)); me.update(); sum(f.normal.z for f in me.polygons)<0 and me.flip_normals(); K.put(me,Matrix(),'land',0,'land',.9)
    k=K.Kit()                                                                       # 밝은 띠 양옆의 경계석
    for e in(a,b):
        for i in range(n-1): p,q_=Vector((e[i],ys[i],z[i])),Vector((e[i+1],ys[i+1],z[i+1])); d=(q_-p); s=Vector((-d.y,d.x,0)).normalized()*.07; u_=Vector((0,0,.03)); k.add([p-s-u_*8,q_-s-u_*8,q_-s+u_,p-s+u_,p+s-u_*8,q_+s-u_*8,q_+s+u_,p+s+u_],[(0,1,2,3),(7,6,5,4),(3,2,6,7)],'l_gl')
    K.put(k.mesh('l_ewcurb',False,''),Matrix(),'land',0,'land',.9)
    zone=[(float(x),float(y)) for x,y in zip(a-D_,ys)]+[(float(x),float(y)) for x,y in zip(b[::-1]+D_,ys[::-1])]; zi=lambda x,y:np.interp(-np.asarray(y),-ys,z); sink(lambda x,y:pip(x,y,zone),zi,('r_walk','r_bike','r_kerb','r_plant','r_gutter','asphalt_sur','asphalt_jn'))
    try: import campus; campus.clear_lot(zone,'보행로 동쪽 갈래')
    except Exception as e: print('  나무 치우기 건너뜀',repr(e)[:100])
    m=0
    for o in list(c.objects) if c else ():                                          # 서쪽 갈래의 비탈에 심은 것 가운데 이 길 위에 선 나무·관목
        if o.get('k')=='tree' and bool(pip(o.matrix_world.translation.x,o.matrix_world.translation.y,zone)): bpy.data.objects.remove(o); m+=1
    r=random.Random(31); k_=0                                                        # 풀 섬과 동쪽 비탈의 관목, 나무
    for i in range(8,n-4):
        w=wx[i] if ok[i] else a[i]-D_; g=a[i]-D_-w
        if g>1.1 and r.random()<.7: x=w+g*r.uniform(.3,.7); K.put(plant('azalea',r.randrange(3),.55,.62),Matrix.Translation((x,float(ys[i]),(z[i]+wz[i])/2-.02))@RZ(r.random()*6.28)@Matrix.Scale(r.uniform(.8,1.15),4),'land',0,'tree',.9); k_+=1
        if g>2.6 and i%6==0: K.put(tree('fringe',i%3),Matrix.Translation((w+g*.5,float(ys[i]),(z[i]+wz[i])/2-.03))@RZ(r.random()*6.28)@Matrix.Scale(.72,4),'land',0,'tree',.9)
        if r.random()<.35 and ys[i]<-72: x=b[i]+D_+r.uniform(.8,3.2); h=z[i]+((G_.z(b[i]+D_+bk,ys[i])[0] or 0)-z[i])*((x-b[i]-D_)/bk); K.put(plant('azalea',r.randrange(3),.55,.62),Matrix.Translation((x,float(ys[i]),float(h)-.05))@RZ(r.random()*6.28)@Matrix.Scale(r.uniform(.8,1.2),4),'land',0,'tree',.9)
    print('   치운 나무·관목',m,'풀 섬 관목',k_,flush=True)
def after():
    import time; K.mats(); plantmats(); hardmats(); c=bpy.data.collections.get('T_land') or bpy.data.collections.new('T_land'); K.CO['land']=c; sc=bpy.context.scene.collection.children
    if c.name in sc: sc.unlink(c)
    for f in(roadside,eastwalk):
        t=time.time()
        try: f()
        except Exception as e: import traceback; traceback.print_exc(); print('  건너뜀 land.'+f.__name__,repr(e)[:120],flush=True)
        print('land',f.__name__,round(time.time()-t,1),flush=True)
    sc.link(c)
PARTS=dict(night=night,ground=ground,garden=garden,deck=deck,street=streettrees)
def build(parts=None):
    import time; K.mats(); plantmats(); hardmats(); TURF.clear(); STALLS.clear(); TREES.clear(); STEPS.clear(); ps=(os.environ.get('LAND') or parts or 'ground,garden,deck,street,night'); ps=ps.split(',') if isinstance(ps,str) else ps
    c=bpy.data.collections.get('T_land') or bpy.data.collections.new('T_land'); K.CO['land']=c; sc=bpy.context.scene.collection.children      # 장면에 걸지 않은 채로 채우고 마지막에 건다(물체가 많을 때 훨씬 빠르다)
    if c.name in sc: sc.unlink(c)
    for p in ps: t=time.time(); PARTS[p](); print('land',p,round(time.time()-t,1),flush=True)
    sc.link(c)
