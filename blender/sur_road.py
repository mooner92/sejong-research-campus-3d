"""길: 차도, 교차로, 보도, 중앙분리대, 노면 표시, 다리, 신호등·가로등·표지판·정류장, 달리는 차
===============================================================================
build()            전부 만든다(모양은 CACHE 에 구워 둔 것을 읽는다. 10~30초)
animate(t)         달리는 차를 t 초의 자리로. 8초마다 되풀이(animate(0)==animate(8)). life.animate 와 함께 프레임마다 부른다
[다른 팀이 쓸 것]  bpy 없이 읽을 수 있다
  CACHE/geo_<VER>_mask.png   2400x2400, 2 m 칸, D.mask 와 같은 배열(img[iy,ix], 아래에서 위로): 255 차도, 180 보도, 140 보도 화단, 120 중앙분리대, 90 길섶(비탈)
  CACHE/geo_<VER>_z.npy      2400x2400 길 바닥 높이(m, 길이 아닌 곳은 nan)
  CACHE/geo_<VER>.npz        trees (N,3) 가로수 심을 자리(보도 화단 가운데, 7.5 m 간격, z 는 흙 높이), lamps (N,6) 가로등 x y z 방향 큰것 거리
  CACHE/geo_<VER>.pkl        pl 보도 화단 다각형, med 중앙분리대 다각형, park 세운 차 자리, flows 차로 줄, br 다리, under 지하차도(가운데 선 M, 왼쪽 N, 가장자리 높이 zl zr, 바닥 fl, 깊이 dep, 입구 번호 iS iN, 반폭 hw), pine 덮인 자리 잔디섬의 소나무 자리 (N,4) x y z 크기. 이름과 모양은 다른 부품이 읽으니 바꾸지 않는다
[짜임]
  지도의 선을 이름과 방향으로 이어 붙이고(chains), 차로 구성(section)을 정한 뒤 모든 차도를 하나의 면으로 합친다. 교차로는 모퉁이를 둥글리고 선을 지운다
  높이는 땅보다 낮지 않으면서 기울기 한도를 지키는 가장 낮은 길이다. 땅과 벌어진 곳은 비탈이나 옹벽이 메운다. 강을 건너는 길은 상자 거더 다리
  밤의 가로등 빛은 점마다 구워 둔 값(pool)으로 길 바닥이 스스로 낸다(조명 그룹 city). 단지에서 REAL m 안의 가로등만 진짜 조명이다
  한누리대로 단지 앞의 간선급행버스 지하차도: 가운데 선(UM)과 여는 자리(u0 uP uA uB)를 special() 이 정한다. 파낸 자리는 단지 부지처럼 다른 면에서 빼고(camp 에 더한다), 바닥은 build2 가 길 메시에 넣어(땅이 저절로 그 밑으로 눌린다) 옹벽·입구·천장은 underpass() 가 놓는다
  시청대로 단지 앞(4로~절재로)은 분리대가 없는 한 차도다. 가운데 노란 겹선은 두 차도의 왼쪽 선이 붙어 된다(special)
[다시 굽기]  python sur_road.py bake   (지도와 땅을 bvenv 로 뽑고, 모양 계산은 shapely 가 있는 PYG 로 한다. 5~10분). 모양을 바꾸면 VER 를 올린다
==============================================================================="""
import sys,os
CACHE='/srv/render/sur_cache/road/'; VER='r5'; PYG='/opt/conda/envs/envhydro/bin/python'
if __name__=='__main__' and sys.argv[1:2]==['geo']:
    # ================================================================ 모양 계산(shapely)
    import json,math,heapq,time,sys,random,os
    import numpy as np, shapely as S
    from shapely.geometry import LineString,Polygon,Point,box,MultiPolygon
    from shapely.ops import unary_union
    from scipy.spatial import cKDTree
    from scipy import sparse
    T0=time.time()
    def log(*a): print(f'[{time.time()-T0:6.1f}]',*a,flush=True)
    U=np.array([.7715,-.6362]); V=np.array([.6362,.7715]); O=np.array([-107.,20.])
    st=lambda s,t:tuple(O+U*s+V*t); to_st=lambda p:((np.asarray(p)-O)@U,(np.asarray(p)-O)@V)
    DS=2.; VEH={'motorway':7,'trunk':6,'primary':5,'secondary':4,'tertiary':4,'residential':2,'unclassified':2,'living_street':2,'service':1,'busway':4,'track':0}
    def rank(c): r=VEH.get(c.replace('_link',''),None); return None if r is None else (r-.5 if '_link' in c else r)
    polys=lambda g:[q for q in(g.geoms if hasattr(g,'geoms') else [g]) if q.geom_type=='Polygon' and q.area>1e-4] if g is not None and not g.is_empty else []
    def plist(g):
        o=[]
        for q in(g.geoms if hasattr(g,'geoms') else [g]):
            if q.geom_type=='Polygon': o.append(q)
            elif hasattr(q,'geoms'): o+=plist(q)
        return o
    def gs(a,s,wrap=False):
        if s<.3: return a
        r=int(4*s)+1; k=np.exp(-np.arange(-r,r+1)**2/(2*s*s)); k/=k.sum(); n=len(a); a2=a.reshape(n,-1)
        if wrap: p=a2[np.arange(-r,n+r)%n]
        else:
            i=np.arange(-r,n+r); lo=np.clip(-i,0,n-1); hi=np.clip(2*(n-1)-i,0,n-1); p=np.where((i<0)[:,None],2*a2[0]-a2[lo],np.where((i>n-1)[:,None],2*a2[-1]-a2[hi],a2[np.clip(i,0,n-1)]))
        return np.stack([np.convolve(p[:,j],k,'valid') for j in range(a2.shape[1])],1).reshape(a.shape)
    class Ch: pass
    def chains(W):
        """이어지는 길을 하나로 묶는다"""
        key=lambda p:(round(p[0],1),round(p[1],1)); K=lambda w:(w['name'] or w['cls'].replace('_link','')+('L' if '_link' in w['cls'] else ''),w['oneway'],w['junction']); W=[dict(w,p=[tuple(q) for q in w['p']]) for w in W]
        ends={}
        for i,w in enumerate(W):
            for e in(0,-1): ends.setdefault((key(w['p'][e]),K(w)),[]).append((i,e))
        used=set(); out=[]
        def nxt(i,e):
            """i 번 길의 끝 e 에서 이어지는 길"""
            c=[q for q in ends[key(W[i]['p'][e]),K(W[i])] if q[0]!=i and q[0] not in used]
            if len(c)!=1 or len(ends[key(W[i]['p'][e]),K(W[i])])!=2: return None
            j,f=c[0]
            if W[i]['oneway'] and (e==f): return None
            a=np.subtract(W[i]['p'][e],W[i]['p'][1 if e==0 else -2]); b=np.subtract(W[j]['p'][1 if f==0 else -2],W[j]['p'][f]); q=a@b/(np.linalg.norm(a)*np.linalg.norm(b)+1e-9)
            return (j,f) if q>.45 else None
        for i in sorted(range(len(W)),key=lambda i:-rank(W[i]['cls'])):
            if i in used: continue
            used.add(i); P=list(W[i]['p']); B=[W[i]['bridge']]*(len(P)-1); L=[W[i]['layer']]*(len(P)-1); ids=[i]
            for e in(-1,0):
                cur=(i,e)
                while True:
                    q=nxt(*cur)
                    if q is None: break
                    j,f=q; used.add(j); ids.append(j); w=W[j]; p=w['p'] if (f==0)==(e==-1) else w['p'][::-1]; n=len(p)-1
                    if e==-1: P+=p[1:]; B+=[w['bridge']]*n; L+=[w['layer']]*n
                    else: P=p[:-1]+P; B=[w['bridge']]*n+B; L=[w['layer']]*n+L
                    cur=(j,-1 if f==0 else 0)
            c=Ch(); w=max((W[k] for k in ids),key=lambda w:(rank(w['cls']),len(w['p']))); c.cls=w['cls']; c.name=w['name']; c.oneway=w['oneway']; c.w=w['w']; c.lanes=w['lanes']; c.ring=w['junction']=='roundabout'; c.rank=rank(w['cls']); c.raw=np.array(P,float); c.B=np.array(B); c.lay=np.array(L); c.service=w['service']; out.append(c)
        return out
    def sample(c):
        P=c.raw; k=np.r_[True,np.linalg.norm(np.diff(P,axis=0),axis=1)>.05]; c.B=np.r_[c.B,False][k][:k.sum()-1]; P=P[k]; c.raw=P; d=np.linalg.norm(np.diff(P,axis=0),axis=1); L=np.r_[0,np.cumsum(d)]; n=max(2,int(round(L[-1]/DS))+1); u=np.linspace(0,L[-1],n); X=np.stack([np.interp(u,L,P[:,i]) for i in(0,1)],1); c.closed=np.linalg.norm(P[0]-P[-1])<.5 and L[-1]>20
        s={True:1.6,False:2.6 if c.rank>=4 else 1.4}[c.ring or c.closed]
        if c.closed: X[:-1]=gs(X[:-1],s,True); X[-1]=X[0]
        else: X=gs(X,min(s,n/9.))
        c.X=X; c.rs=L; c.S=np.r_[0,np.cumsum(np.linalg.norm(np.diff(X,axis=0),axis=1))]; c.len=c.S[-1]; t=np.gradient(X,axis=0)
        if c.closed: t[0]=t[-1]=X[1]-X[-2]
        c.T=t/np.maximum(np.linalg.norm(t,axis=1),1e-9)[:,None]; c.N=np.stack([-c.T[:,1],c.T[:,0]],1)      # N 왼쪽
        c.u0=u; bi=np.clip(np.searchsorted(L,u,'right')-1,0,len(P)-2); c.br=c.B[bi] if len(c.B) else np.zeros(n,bool); c.n=n; c.nodei=np.clip(np.round(L/L[-1]*(n-1)).astype(int),0,n-1)
    def at(c,off,i=None):
        """왼쪽 음수, 오른쪽 양수(진행 방향의 오른쪽이 +)"""
        i=slice(None) if i is None else i; return c.X[i]-c.N[i]*np.reshape(np.broadcast_to(off,(len(c.X[i]),)),(-1,1))
    def pairs(C):
        """마주 달리는 짝과의 거리 g"""
        by={}
        for c in C:
            c.g=np.full(c.n,1e3); c.pal=np.full((c.n,2),np.nan)
            if c.oneway and not c.ring: by.setdefault(c.name or c.cls,[]).append(c)
        for k,L in by.items():
            for c in L:
                q=[o for o in L if o is not c]
                if not q: continue
                X=np.concatenate([o.X for o in q]); T_=np.concatenate([o.T for o in q]); t=cKDTree(X); d,i=t.query(c.X,k=min(12,len(X))); d=d.reshape(c.n,-1); i=i.reshape(c.n,-1)
                v=X[i]-c.X[:,None]; lat=(v*c.N[:,None]).sum(-1); lon=(v*c.T[:,None]).sum(-1); ok=((T_[i]*c.T[:,None]).sum(-1)<-.6)&(lat>-.5)&(np.abs(lon)<4)&(d<60); j=np.where(ok,d,1e3).argmin(1); r=np.arange(c.n); m=ok[r,j]; c.g=np.where(m,np.maximum(lat[r,j],0),1e3); c.pal[m]=X[i[r,j]][m]
    def section(c):
        """차로 구성: c.L c.Rr(왼쪽·오른쪽 끝), c.ll=[(기준,값,종류)] 차선. 종류 dash 흰 점선, solid 흰 실선, yy 노란 겹실선, y 노란 실선, yd 노란 점선, blue 청색 실선"""
        n=c.n; one=np.ones(n); g=c.g; nm=c.name; c.med=0.; c.ll=[]; c.lc=[]; c.kerb=False; c.pair=c.oneway and (g<60).mean()>.4
        if nm=='시청대로' and c.oneway and not c.ring: c.R=5.85*one; c.L=-np.clip(g/2-1.3,0,3.25); c.ll=[(2.9,'dash'),(-.05,'dash')]; c.lc=[(4.2,2.6),(1.45,2.95),(-1.5,2.9)]
        elif nm=='시청대로' and not c.ring: c.R=5.85*one; c.L=-c.R; c.ll=[(2.95,'dash'),(-2.95,'dash'),(0,'yy')]; c.lc=[(4.25,2.6),(1.5,2.9),(-1.5,2.9),(-4.25,2.6)]
        elif nm=='한누리대로' and c.oneway and not c.ring: c.R=3.95*one; c.L=-np.clip(np.where(g<60,g/2-1.2,7.2),0,7.2); c.ll=[(0.05,'dash'),(-3.5,'blue')]; c.lc=[(1.8,3.5),(-1.7,3.5),(-5.2,3.3)]
        elif nm=='절재로' and c.oneway and not c.ring: s=np.clip((11.6-g)/2,0,5.8)*(g<60); c.R=5.45+s; c.L=-5.15+s; c.ll=[('s',1.9,'dash'),('s',-1.3,'dash')]; c.shift=s; c.lc=[(3.5,3.2),(.3,3.2),(-2.9,3.2)]
        elif nm=='절재로' and not c.ring: c.R=10.55*one; c.L=-c.R; c.med=.9; c.ll=[(4.15,'dash'),(7.25,'dash'),(-4.15,'dash'),(-7.25,'dash')]; c.lc=[(2.6,3.1),(5.7,3.1),(8.75,3.),(-2.6,3.1),(-5.7,3.1),(-8.75,3.)]
        else:
            h=c.w/2
            if c.ring: c.R=4.2*one; c.L=-3.2*one; c.lc=[(.4,6.)]
            elif c.oneway:
                c.R=h*one; c.L=-np.where(g<60,np.clip(g/2-1.,0,h),h); W=2*h-.9; k=max(1,int(round(W/3.35)));  c.ll=[(h-.45-W/k*(i+1),'dash') for i in range(k-1)]; c.lc=[(h-.45-W/k*(i+.5),W/k) for i in range(k)]
            elif c.rank>=3.4:
                c.R=h*one; c.L=-c.R; k=2 if (c.lanes>=4 or h>=6) else 1; lw=min((h-.6)/k,3.4); c.ll=[(0,'yy' if k>1 or c.rank>4 else 'y')]+[(q*lw*(i+1),'dash') for i in range(k-1) for q in(1,-1)]; c.lc=[(q*lw*(i+.5)+q*.1,lw) for i in range(k) for q in(1,-1)]
            elif c.rank>=1.4: c.R=h*one; c.L=-c.R; c.ll=[(0,'yd')]; c.lc=[(h/2,3.),(-h/2,3.)]
            else: c.R=h*one; c.L=-c.R; c.lc=[(0,h*2-.8)]
        c.W=c.R-c.L
    HW=5.3                                                                     # 지하차도 반폭(옹벽 바깥까지)
    def special(C):
        """실제에 맞춘 두 곳. ① 한누리대로 지하차도(33,-232)~(385,243) ② 분리대가 없는 시청대로 단지 앞.  c.nog 왼쪽 측구 없음, c.Rx 물매의 기준 오른쪽 끝, c.wz 짝과 높이를 고르는 세기, c.lcA 역마다의 차로 가운데"""
        for c in C: c.nog=np.zeros(c.n,bool); c.Rx=np.array(c.R,float); c.wz=np.zeros(c.n); c.lcA=np.tile(np.array([q[0] for q in c.lc],float),(c.n,1)); c.und=np.full(c.n,-1e3); c.jt=np.zeros(c.n,bool); c.chk=False
        two=lambda n,p,q,cl:next(c for c in C if c.name==n and c.oneway and not c.ring and np.linalg.norm(c.X-p,axis=1).min()<cl and c.T[np.linalg.norm(c.X-p,axis=1).argmin()]@np.array(q)>.5)
        # ① 지하차도
        nb=two('한누리대로',(114.,-91.),(.48,.87),3.); sb=two('한누리대로',(109.3,-64.),(-.48,-.87),3.); at_=lambda p:int(np.linalg.norm(nb.X-np.array(p,float),axis=1).argmin()); i0,i1=at_((0,-300)),at_((470,262))
        k=np.arange(i0,i1+1); m=(nb.X[k]+nb.pal[k])/2; ok=np.isfinite(m[:,0]); m=gs(np.stack([np.interp(k,k[ok],m[ok,j]) for j in(0,1)],1),3.); l=np.r_[0,np.cumsum(np.linalg.norm(np.diff(m,axis=0),axis=1))]; u=np.linspace(0,l[-1],int(l[-1]/.5)+1); m=gs(np.stack([np.interp(u,l,m[:,j]) for j in(0,1)],1),6.); l=np.r_[0,np.cumsum(np.linalg.norm(np.diff(m,axis=0),axis=1))]; t=np.gradient(m,axis=0); t/=np.linalg.norm(t,axis=1)[:,None]; n=np.stack([-t[:,1],t[:,0]],1); tr=cKDTree(m)
        def proj(p): p=np.asarray(p,float).reshape(-1,2); d,i=tr.query(p); return l[i],((p-m[i])*n[i]).sum(1),d
        U1=lambda x,y:float(proj((x,y))[0][0]); UP=dict(m=m,n=n,l=l,proj=proj,s0=U1(40,-228)+10.5,sP=U1(113.6,-75.),sA=U1(150,5),sB=U1(159,21),nB=U1(206,87),nA=U1(214,102),nP=U1(245.5,149.5),n0=U1(390,245)); q=UP
        hg=lambda v:np.interp(v,[q['s0'],q['sP']+3,q['sA'],q['sB'],q['nB'],q['nA'],q['nP']-3,q['n0']],[HW,HW,.9,0,0,.9,HW,HW]); ex=lambda v:np.interp(v,[q['sP'],q['sA'],q['sB'],q['sB']+18,q['nB']-18,q['nB'],q['nA'],q['nP']],[0,2.2,2.6,2.6,-2.6,-2.6,-2.2,0])
        for c,sg in((nb,1),(sb,-1)):
            v,w,d=proj(c.X); on=(v>=q['s0'])&(v<=q['n0'])&(d<16)&(np.abs(c.X[:,1]-10)<300); h_=hg(v); L=-(np.abs(w)+sg*ex(v)-h_)-.03; c.und[on]=v[on]; W=np.interp(v,[q['sB']-42,q['sB']-4,q['nB']+4,q['nB']+42],[0,1,1,0])*on; c.wz=W; c.wp=sb if c is nb else nb; c.L=np.where(on,L,c.L); c.Rx=np.where(on,c.R*(1-W)+(12.6+c.L)*W,c.Rx); c.nog=on&(v>q['sA']-1)&(v<q['nA']+1); c.jt|=on
            un=on; u2=(v>=q['s0']-30)&(v<=q['n0']+30)&(d<16)&(np.abs(c.X[:,1]-10)<300); c.ll=[(np.where(u2,np.nan,a[0]),a[1]) if a[1]=='blue' else a for a in c.ll]+[(np.where(un,b,np.nan),'dash') for b in(-3.45,-6.95)]; c.lcA=np.c_[c.lcA,np.where(un,-8.7,-99.)]; c.W=c.R-c.L
        C[0].__class__.UP=UP
        # ② 시청대로 단지 앞
        box_=lambda c:to_st(c.X); nb=two('시청대로',st(-46.3,50.),V,3.); sb=two('시청대로',st(-54.8,50.),-V,3.); tw=[c for c in C if c.name=='시청대로' and not c.oneway and np.linalg.norm(c.X-(-60.,160.),axis=1).min()<8][0]
        lens=lambda t_:1.05*np.interp(t_,[58,70,76,88],[0,1,1,0])
        for c,o in((nb,sb),(sb,nb)):
            s_,t_=box_(c); on=(s_>-66)&(s_<-38)&(t_>-119)&(t_<113)&(c.g<60); g=np.minimum(c.g,20.); L0=c.L.copy(); L=-(g/2)-.02+lens(t_); c.L=np.where(on,L,c.L); ext=np.clip((8.7-g)/2,0,4.4)
            if c is sb: c.R=np.where(on,c.R+ext,c.R); a=[-3.25+1.8,None]
            c.wz=np.clip(gs(on.astype(float),4.),0,1)*on; c.wp=o; c.nog=on; c.jt|=on; Lg=-(g/2)
            if c is nb: A_=np.stack([np.full(c.n,3.95),np.interp(Lg,[-4.5,0],[.5,4.25]),np.interp(Lg,[-4.5,0],[-2.75,1.5])],1); B_=[np.interp(Lg,[-4.5,0],[-1.12,2.95]),np.interp(Lg,[-4.5,-2.4,-2.3],[2.15,3.9,99.])]
            else: A_=np.stack([Lg+8.35,Lg+5.08,Lg+1.8],1); B_=[Lg+3.42,Lg+6.7]
            w=gs(on.astype(float),3.)[:,None]; old=np.array([[4.2,1.45,-1.5]]); c.lcA=np.where(w>.5,A_,np.broadcast_to(old,A_.shape)); c.ll=[(np.where(on,np.nan,a[0]),a[1]) for a in c.ll]+[(np.where(on,b,np.nan),'dash') for b in B_]; c.W=c.R-c.L; c.lens=on&(lens(t_)>.02)
        c=tw; e=int(np.linalg.norm(c.X-(-37.,187.),axis=1).argmin()); a,b=(c.S,1) if c.X[0,1]<c.X[-1,1] else (c.len-c.S,-1); se=a[e]; assert b==1; c.L=-np.interp(a,[0,se+12,a.max()],[10.22,10.22,5.85]); c.ll=[(2.95,'dash'),(-3.42,'dash'),(-6.7,'dash'),(0.,'yy')]; c.lc=[(4.25,2.6),(1.5,2.9),(-1.8,3.2),(-5.08,3.2),(-8.35,3.)]; c.lcA=np.maximum(np.tile(np.array([q[0] for q in c.lc]),(c.n,1)),(c.L+1.65)[:,None]); c.chk=True; c.W=c.R-c.L
        for c in C: c.ll=[q if len(q)==3 else ('a',*q) for q in c.ll]
    def quadstrip(a,b):
        """두 줄 사이를 덮는 사각형 묶음의 합집합"""
        r=Polygon(np.r_[a,b[::-1]])
        if r.is_valid: return r
        q=np.stack([a[:-1],b[:-1],b[1:],a[1:]],1); p=S.polygons(q); p=S.make_valid(p); p=[g for w in p for g in plist(w)]; return S.union_all(p,grid_size=1e-4)
    def run(m):
        """참인 구간들 [(i0,i1)] (끝 포함)"""
        m=np.r_[False,np.asarray(m,bool),False]; d=np.flatnonzero(np.diff(m.astype(int))); return [(a,b-1) for a,b in zip(d[::2],d[1::2])]
    def main(src='src.json',hg='hg.npz',dst='geo.npz'):
        G=json.load(open(src)); z=np.load(hg); Hg=z['H'].astype(float); E0,STEP=float(z['E0']),float(z['STEP']); N_=len(Hg)
        def h(p):
            p=np.asarray(p,float).reshape(-1,2); fx=np.clip((p[:,0]+E0)/STEP,0,N_-1.001); fy=np.clip((p[:,1]+E0)/STEP,0,N_-1.001); i=fx.astype(int); j=fy.astype(int); u=fx-i; v=fy-j; return Hg[j,i]*(1-u)*(1-v)+Hg[j,i+1]*u*(1-v)+Hg[j+1,i]*(1-u)*v+Hg[j+1,i+1]*u*v
        lp=os.path.dirname(os.path.abspath(hg))+f'/landh_{VER}.npy'; LH=np.load(lp).astype(float) if os.path.exists(lp) else None; h0=h
        def h(p):
            """땅 높이: 땅 부품(sur_land)이 실제로 만든 높이가 있으면 그것(2 m 칸)"""
            p=np.asarray(p,float).reshape(-1,2); a=h0(p)
            if LH is None: return a
            u=(p[:,0]+2399)/2.; v=(p[:,1]+2399)/2.; ok=(u>0)&(v>0)&(u<2398)&(v<2398); u=np.clip(u,0,2398.); v=np.clip(v,0,2398.); i=u.astype(int); j=v.astype(int); u-=i; v-=j; b=LH[j,i]*(1-u)*(1-v)+LH[j,i+1]*u*(1-v)+LH[j+1,i]*(1-u)*v+LH[j+1,i+1]*u*v; return np.where(ok,np.clip(b,a-6,a+3),a)
        camp=Polygon(G['camp']); W=[w for w in G['ways'] if rank(w['cls']) is not None and not w['tunnel'] and w['layer']>=0 and len(w['p'])>1]
        C=[c for c in chains(W)]
        for c in C: sample(c)
        C=[c for c in C if c.len>6]; pairs(C); [section(c) for c in C]; special(C); C.sort(key=lambda c:(-c.rank,-c.len)); [setattr(c,'i',i) for i,c in enumerate(C)]
        log('길',len(C),'총',round(sum(c.len for c in C)))
        # ---------------------------------------------------------- 높이: 땅보다 낮지 않고 기울기를 넘지 않는 가장 낮은 길
        idx=[]; off=0
        for c in C: c.o=off; off+=c.n
        X=np.concatenate([c.X for c in C]); z0=np.empty(off); gm=np.empty(off)
        for c in C:
            o=slice(c.o,c.o+c.n); e=1.5 if c.rank>=2 else .5; q_=[h(at(c,c.L+(c.R-c.L)*w_)) for w_ in np.linspace(0,1,5 if c.rank>=2 else 3)]+[h(at(c,c.L-e)),h(at(c,c.R+e))]+([h(at(c,c.R+4.5))-.15] if c.rank>=3.4 else []); z0[o]=np.max(q_,0)+.20; sl=np.abs(gs(np.gradient(h(c.X)),min(10,c.n/9.)))/DS; nr=((c.name=='절재로')&(np.hypot(*c.X.T)<900))|((c.name=='시청대로')&(np.hypot(*(c.X-np.array(st(-52,190))).T)<150)); gm[o]=np.where(nr,.045 if c.oneway and c.name=='절재로' else .07,np.maximum(.05 if c.rank>=4 else .09 if c.rank>=2 else .14,1.3*sl+.012))
            b=c.br; ov=h(c.X); z0[o]=np.where(b,np.where(ov<-14.5,-6.5,-99.),z0[o])
        fr=np.zeros(off,bool); s_,t_=to_st(X); fr=(t_>-52)&(t_<136)&(s_>-66)&(s_<-38)
        nodes={}
        for c in C:
            c.nk=[(round(p[0],1),round(p[1],1)) for p in c.raw]
            for k,i in zip(c.nk,c.nodei): nodes.setdefault(k,[]).append((c,i))
        # 다리 밑을 지나는 길 위로는 6 m 띄운다
        Lb=[(c,a,b) for c in C for a,b in run(c.br) if b>a]; gl=[(c,LineString(c.X)) for c in C]; tr=S.STRtree([q for _,q in gl])
        for c,a,b in Lb:
            ln=LineString(c.X[a:b+1])
            for j in tr.query(ln,predicate='intersects'):
                o,q=gl[j]
                if o is c: continue
                for p in [p for p in(lambda I:I.geoms if hasattr(I,'geoms') else [I])(ln.intersection(q)) if p.geom_type=='Point']:
                    p=np.array(p.coords[0]); i=a+int(np.linalg.norm(c.X[a:b+1]-p,axis=1).argmin()); k=int(np.linalg.norm(o.X-p,axis=1).argmin())
                    if o.br[k] or min(np.linalg.norm(p-c.X[a]),np.linalg.norm(p-c.X[b]))<3: continue
                    z0[c.o+max(a,i-4):c.o+min(b,i+4)+1]=np.maximum(z0[c.o+max(a,i-4):c.o+min(b,i+4)+1],h(p)[0]+6.0)
        E=[]; 
        for c in C: a=np.arange(c.o,c.o+c.n-1); E.append(np.stack([a,a+1],1))
        lk=[]
        for k,q in nodes.items():
            if len(q)>1:
                for c,i in q[1:]: lk.append((q[0][0].o+q[0][1],c.o+i))
        E=np.concatenate(E+[np.array(lk)]); d=np.linalg.norm(X[E[:,0]]-X[E[:,1]],axis=1); ge=np.minimum(gm[E[:,0]],gm[E[:,1]]); cost=d*ge; adj=[[] for _ in range(off)]
        for (a,b),w in zip(E.tolist(),cost.tolist()): adj[a].append((b,w)); adj[b].append((a,w))
        zz=z0.copy(); zz[fr]=np.minimum(zz[fr],-.10); H_=[(-v,i) for i,v in enumerate(zz)]; heapq.heapify(H_); done=np.zeros(off,bool)
        while H_:
            v,i=heapq.heappop(H_); v=-v
            if done[i] or v<zz[i]-1e-9: continue
            done[i]=True
            for j,w in adj[i]:
                if v-w>zz[j] : zz[j]=v-w; heapq.heappush(H_,(-zz[j],j))
        A_=sparse.coo_matrix((np.r_[1/np.maximum(d,.5),1/np.maximum(d,.5)],(np.r_[E[:,0],E[:,1]],np.r_[E[:,1],E[:,0]])),(off,off)).tocsr(); D_=np.asarray(A_.sum(1)).ravel(); Wn=sparse.diags(1/D_)@A_; lo=z0.copy(); zc=zz.copy(); fz=np.full(off,-.14)
        for k in range(260): zc=np.maximum(lo-.05,.5*zc+.5*(Wn@zc)) ; zc[fr]=-.14
        log('높이: 땅 위로 최대',round(float((zc-z0)[z0>-90].max()),1),'2m 넘게 뜬 길',int(((zc-h(X))>2.2).sum()*DS),'m')
        for c in C: c.z=zc[c.o:c.o+c.n].copy(); c.hg=h(c.X)
        for c,z_ in[(c,c.wp.z[cKDTree(c.wp.X).query(c.X)[1]].copy()) for c in C if c.wz.any()]: c.zn=c.z*(1-c.wz/2)+gs(z_,2.)*c.wz/2
        for c in C:
            if c.wz.any(): c.z=c.zn
        for c in C:                                                                # 땅에서 높이 뜬 길은 다리로 바꾼다
            if c.rank>=4: hi=(c.z-np.minimum(h(at(c,c.L)),h(at(c,c.R))))>3.4; b=c.br.copy(); near=gs(c.br.astype(float),12)>.02; b|=hi&near; c.br=b
        # ---------------------------------------------------------- 면
        for c in C:
            c.pl=at(c,c.L); c.pr=at(c,c.R); c.gr=~c.br; q=[]
            for a,b in run(c.gr):
                if b>a: q.append(quadstrip(c.pl[a:b+1],c.pr[a:b+1]))
            c.A=S.union_all(q) if q else Polygon()
        A=S.union_all([c.A for c in C]); log('차도 합집합',round(A.area))
        # ---------------------------------------------------------- 교차로
        def nm(c): return c.name or c.i
        J=[]                                                                     # (중심, [가지])
        for k,q in nodes.items():
            cs={c.i:(c,i) for c,i in q}
            if len(cs)<2 and not(len(q)>2): continue
            arms=sum(1 if i in(0,c.n-1) and not c.closed else 2 for c,i in cs.values())
            if arms<3: continue
            names={nm(c) for c,_ in cs.values()}
            if len(names)<2: continue
            J.append((np.array(k),list(cs.values())))
        if J:
            P=np.array([j[0] for j in J]); lab=np.arange(len(J)); t=cKDTree(P)
            def big(j): return sorted((c.rank for c,_ in j[1]),reverse=True)[1]>=2
            for a,b in t.query_pairs(34.):
                if big(J[a]) and big(J[b]) and np.linalg.norm(P[a]-P[b])<34: lab[lab==lab[b]]=lab[a]
        for c in C: c.J=np.zeros(c.n,bool); c.jc=np.full(c.n,-1)
        for (p,cs),lb in zip(J,lab):
            disk=Point(p).buffer(55,quad_segs=8)
            for c,i in cs:
                o=[q for q,_ in cs if q is not c]; mo=max(q.rank for q in o)
                if mo<2 and c.rank>mo: continue
                if c.rank>=5.5 and mo<=c.rank-1.6: continue
                ang=[abs(float(c.T[i]@q.T[k])) for q,k in cs if q is not c]
                if min(ang)>.82: continue
                ov=c.A.intersection(S.union_all([q.A for q in o])).intersection(disk)
                if ov.is_empty: continue
                xy=S.get_coordinates(ov); a=max(0,i-28); b=min(c.n,i+29); d_,k=cKDTree(c.X[a:b]).query(xy); lo_,hi_=k.min()+a,k.max()+a; e=int(round((3. if min(mo,c.rank)>=3.4 else 2. if min(mo,c.rank)>=1.4 else 0.)/DS)); c.J[max(0,lo_-e):hi_+e+1]=True; c.jc[max(0,lo_-e):hi_+e+1]=lb
        for c in C:                                                                # 회전교차로는 통째로 교차로 면이다(들고 나는 길과 높이가 이어진다)
            if c.ring: c.J[:]=True
        for c in C:                                                                # 가까운 두 교차 구간은 잇는다
            for a,b in run(~c.J):
                if a>0 and b<c.n-1 and (b-a)*DS<13: c.J[a:b+1]=True; c.jc[a:b+1]=c.jc[a-1]
        AP=[]                                                                      # 접근로: (묶음, 길, 자르는 자리, 바깥 방향 +1/-1)
        for c in C:
            for a,b in run(c.J):
                if a>3 and c.gr[a]: AP.append([int(c.jc[a]),c,a,-1])
                if b<c.n-4 and c.gr[b]: AP.append([int(c.jc[b]),c,b,1])
        for g in {q[0] for q in AP}:                                               # 나란한 두 길의 정지선 맞추기
            L=[q for q in AP if q[0]==g and q[1].rank>=3.4]
            for q in L:
                c=q[1]; d=c.T[q[2]]*q[3]
                for r in L:
                    if r is q or nm(r[1])!=nm(c): continue
                    e=r[1].T[r[2]]*r[3]
                    if d@e<.9: continue
                    x=(r[1].X[r[2]]-c.X[q[2]])@d
                    if 0<x<16: k=int(round(x/DS)); i=q[2]; j=int(np.clip(i+q[3]*k,0,c.n-1)); c.J[min(i,j):max(i,j)+1]=True; c.jc[min(i,j):max(i,j)+1]=g; q[2]=j
        log('교차로',len(J),'묶음',len(set(lab.tolist())),'접근로',len(AP))
        # 모퉁이 둥글리기
        F_=[A]; ta=S.STRtree([c.A for c in C])
        for g in set(lab.tolist()):
            k=lab==g; m=P[k].mean(0); rk=max(sorted((c.rank for c,_ in J[i][1]),reverse=True)[1] for i in np.flatnonzero(k)); r=9. if rk>=3.4 else 5.5 if rk>=1.4 else 3.2; D1=S.union_all([Point(p).buffer(26 if rk>=3.4 else 15) for p in P[k]]); Dx=D1.buffer(18); a=S.union_all([C[i].A.intersection(Dx) for i in ta.query(Dx,predicate='intersects')]); F_.append(a.buffer(r,quad_segs=10).buffer(-r,quad_segs=10).intersection(D1))
        # 중앙분리대
        Hh=[]; M=[]; bands=[]
        for g,c,i,sg in AP:
            if c.rank<1.9: continue
            a=np.clip(i+sg*np.array([-1,3]),0,c.n-1); bands.append(Polygon([*at(c,c.L[a]-6,a),*at(c,c.R[a]+1,a)[::-1]]).buffer(0))
        Jst=S.union_all([quadstrip(c.pl[a:b+1],c.pr[a:b+1]) for c in C if c.rank>=2 for a,b in run(c.J&c.gr) if b>a]); Jh=S.union_all([S.convex_hull(q.buffer(.5)) for q in plist(Jst.buffer(6).buffer(-6))]); Bd=S.union_all(bands)
        for c in C:
            if c.oneway and c.pair:
                ed=np.where(c.g<60,c.g+2*c.L,99); ok=((ed<9.5)|c.jt)&(c.g>.3)&(c.g<60)&c.gr
                for a,b in run(ok):
                    if b-a<3 or c.pal[a:b+1,0].mean()<c.X[a:b+1,0].mean(): continue
                    Hh.append(quadstrip(c.X[a:b+1],c.pal[a:b+1]))
            if c.med:
                for a,b in run(~c.J&c.gr): M.append(LineString(c.X[a:b+1]).buffer(c.med,cap_style='round')) if b-a>4 else 0
        rp=[c.X for c in C if c.ring]; rt=cKDTree(np.concatenate(rp)) if rp else None; isl=[]                                       # 회전교차로 가운데 섬
        for p in plist(A):
            for r_ in p.interiors:
                q=Polygon(r_)
                if rt is not None and 12<q.area<1800 and np.median(rt.query(S.get_coordinates(r_))[0])<6: isl.append(q)
        isl.append(Point(st(-21.6,-529.)).buffer(9.)); IS=S.union_all(isl);                          # 지도에 고리로 적히지 않은 회전교차로 하나
        log('회전교차로 섬',len(isl))
        Hh=S.union_all(Hh); q=C[0].UP; strip=lambda a,b,w:(lambda k:quadstrip(q['m'][k]+q['n'][k]*w,q['m'][k]-q['n'][k]*w))(np.flatnonzero((q['l']>=a)&(q['l']<=b))); cap=lambda u,sg:(lambda i:Polygon([q['m'][i]+q['n'][i]*HW*math.cos(a)+sg*np.array([q['n'][i][1],-q['n'][i][0]])*HW*math.sin(a) for a in np.linspace(0,math.pi,33)]).buffer(1e-3))(int(np.searchsorted(q['l'],u)))
        PIT=S.union_all([strip(q['s0'],q['sP'],HW),cap(q['sP'],1),strip(q['nP'],q['n0'],HW),cap(q['nP'],-1)]); PIT=S.MultiPolygon([Polygon(p.exterior) for p in plist(PIT)]); sbx=lambda s0,t0,s1,t1:Polygon([st(s0,t0),st(s1,t0),st(s1,t1),st(s0,t1)])
        NOM=S.union_all([PIT.buffer(.02),strip(q['s0']-14,q['s0']+.1,9),strip(q['n0']-.1,q['n0']+14,9),strip(q['sA'],q['nA'],9),sbx(-57.5,-126,-44,178)]); HT=Hh.difference(A).intersection(S.union_all([strip(q['sA']+.3,q['sB'],9),strip(q['nB'],q['nA']-.3,9),sbx(-57,56,-44,90)])).buffer(-.12).buffer(.06); HT=S.MultiPolygon([p for p in plist(HT) if p.area>2]); camp=S.union_all([camp,PIT]); C[0].__class__.HT=HT; C[0].__class__.PIT=PIT; log('지하차도',round(PIT.area),'빗금',[round(p.area) for p in HT.geoms],'교차로에서 떨어진 거리',[(round(q[a]),[round(float(v)) for c in C if (c.und>-1e2).any() for v in(c.und[c.J&(c.und>-1e2)].min(),c.und[c.J&(c.und>-1e2)].max())]) for a in('s0','n0')])
        M=S.union_all([Hh.difference(A),*M]).difference(Jh).difference(Bd).difference(NOM).union(IS).buffer(-.3).buffer(.3,quad_segs=4); M=MultiPolygon([q for q in plist(M) if q.area>5])
        F=S.union_all([*F_,Hh]).difference(M); F=F.buffer(.02).buffer(-.02).difference(camp.buffer(.01)); F=MultiPolygon([Polygon(q.exterior,[r for r in q.interiors if Polygon(r).area>4]) for q in plist(F) if q.area>4]); log('차도 면',round(F.area),'분리대',round(M.area))
        return G,C,J,lab,AP,A,F,M,h,camp,Hh,dict(X=X,zc=zc)
    MATS=['asphalt_sur','r_gutter','asphalt_jn','r_walk','r_bike','r_plant','r_med','r_kerb','r_verge','r_wall','r_white','r_yellow','r_blue','r_patch','r_seal','r_tactile','r_grate','r_manhole','r_conc','r_red','asphalt_br','r_slope']
    MI={k:i for i,k in enumerate(MATS)}
    class Buf:
        """면 모으기: 꼭짓점을 면마다 따로 두고 마지막에 합친다"""
        def __init__(s): s.V=[];s.n=[];s.m=[];s.uv=[];s.u2=[]
        def quads(s,P,m,uv=None,u2=None,k=4):
            """P (n,k,3)"""
            P=np.asarray(P,float).reshape(-1,k,3); n=len(P)
            if not n: return
            s.V.append(P.reshape(-1,3)); s.n.append(np.full(n,k)); s.m.append(np.broadcast_to(np.asarray(MI[m] if isinstance(m,str) else m),(n,)).copy()); s.uv.append((P[...,:2] if uv is None else np.asarray(uv,float)).reshape(-1,2)); s.u2.append(np.broadcast_to(np.array([9.,.5]) if u2 is None else np.asarray(u2,float),(n,k,2)).reshape(-1,2).copy())
        def out(s,weld=1e-3):
            V=np.concatenate(s.V); n=np.concatenate(s.n); m=np.concatenate(s.m); uv=np.concatenate(s.uv); u2=np.concatenate(s.u2); q=np.round(V/weld).astype(np.int64); key=(q[:,0]+4000000)*(1<<42)//(1<<0) if 0 else None
            w,inv=np.unique(q.view([('',q.dtype)]*3).ravel(),return_inverse=True); first=np.zeros(len(w),int); first[inv[::-1]]=np.arange(len(V))[::-1]; return dict(V=V[first].astype('f4'),L=inv.astype('i4'),n=n.astype('i1'),m=m.astype('i1'),uv=uv.astype('f4'),u2=u2.astype('f4'))
    def tris(g):
        """다각형 → 삼각형 (n,3,2), 반시계"""
        o=[]
        for p in plist(g):
            if p.area<1e-4: continue
            t=S.get_parts(S.constrained_delaunay_triangles(p)); c=S.get_coordinates(t).reshape(-1,4,2)[:,:3]; o.append(c)
        if not o: return np.zeros((0,3,2))
        t=np.concatenate(o); a=np.cross(np.pad(t[:,1]-t[:,0],((0,0),(0,1))),np.pad(t[:,2]-t[:,0],((0,0),(0,1))))[:,2]; t[a<0]=t[a<0][:,::-1]; return t[np.abs(a)>2e-5]
    def cells(g,size,fine=None,fsize=.8):
        """다각형을 격자로 잘라 삼각형으로. size(중심)→칸 크기. fine 근처는 잘게"""
        o=[]
        for p in plist(g):
            x0,y0,x1,y1=p.bounds; c=size((x0+x1)/2,(y0+y1)/2) if callable(size) else size
            if (x1-x0)>120 or (y1-y0)>120:                              # 큰 조각은 120 m 로 먼저 나눈다
                G_=120.; gx=np.arange(math.floor(x0/G_),math.ceil(x1/G_)); gy=np.arange(math.floor(y0/G_),math.ceil(y1/G_)); B=[box(a*G_,b*G_,(a+1)*G_,(b+1)*G_) for a in gx for b in gy]; S.prepare(p); B=[b for b in B if p.intersects(b)]; o+=[cells(p.intersection(b),size,fine,fsize) for b in B]; continue
            def cut(p,c):
                x0,y0,x1,y1=p.bounds; X,Y=np.meshgrid(np.arange(math.floor(x0/c),math.ceil(x1/c)),np.arange(math.floor(y0/c),math.ceil(y1/c))); B=S.box(X.ravel()*c,Y.ravel()*c,(X.ravel()+1)*c,(Y.ravel()+1)*c); S.prepare(p); k=S.intersects(p,B); return S.intersection(p,B[k])
            q=[g for g in cut(p,c) if not g.is_empty]
            if fine is not None:
                S.prepare(fine); w=[]; 
                for g_ in q: w+=[v for v in cut(g_,fsize)] if fine.intersects(g_) else [g_]
                q=w
            o.append(tris(S.GeometryCollection([x for g_ in q for x in plist(g_)])))
        o=[q for q in o if len(q)]; return np.concatenate(o) if o else np.zeros((0,3,2))
    _FN=[None,None,None]
    def _cw(b): return cells(S.from_wkb(b),*_FN)
    def pcells(g,size,fine=None,fsize=.8,nw=7):
        """cells 를 120 m 조각으로 나눠 여러 프로세스로"""
        import multiprocessing as mp
        G_=120.; t=[]
        for p in plist(g):
            x0,y0,x1,y1=p.bounds
            if x1-x0<130 and y1-y0<130: t.append(p); continue
            B=[box(a*G_,b*G_,(a+1)*G_,(b+1)*G_) for a in range(math.floor(x0/G_),math.ceil(x1/G_)) for b in range(math.floor(y0/G_),math.ceil(y1/G_))]; S.prepare(p); t+=[q for b in B if p.intersects(b) for q in plist(p.intersection(b))]
        _FN[:]=[size,fine,fsize]; ch=[t[i::nw*6] for i in range(nw*6)]
        with mp.get_context('fork').Pool(nw) as P: o=P.map(_cw,[S.to_wkb(S.GeometryCollection(q)) for q in ch if q])
        o=[q for q in o if len(q)]; return np.concatenate(o) if o else np.zeros((0,3,2))
    class IDW:
        def __init__(s,P,z,w=None,k=16,p=1.3,e=.02): s.t=cKDTree(P); s.z=np.asarray(z); s.w=np.ones(len(z)) if w is None else w; s.k=k; s.p=p; s.e=e
        def __call__(s,Q):
            Q=np.asarray(Q,float); d,i=s.t.query(Q.reshape(-1,2),k=s.k,workers=8); w=s.w[i]/(d*d+s.e*s.e)**s.p; return ((w*s.z[i]).sum(1)/w.sum(1)).reshape(Q.shape[:-1])
    def lines(g):
        o=[]
        for q in(g.geoms if hasattr(g,'geoms') else [g]):
            if q.geom_type in('LineString','LinearRing'): o.append(q) if q.length>.05 else 0
            elif hasattr(q,'geoms'): o+=lines(q)
        return o
    def dens(ln,ds):
        P=S.get_coordinates(S.segmentize(ln,ds)); k=np.r_[True,np.linalg.norm(np.diff(P,axis=0),axis=1)>1e-3]; return P[k]
    def normals(P):
        """꺾은선의 왼쪽 법선(모서리는 반각)과 연귀 배율"""
        cl=np.linalg.norm(P[0]-P[-1])<1e-6; d=np.diff(P,axis=0); d/=np.maximum(np.linalg.norm(d,axis=1),1e-9)[:,None]; a=np.r_[d[-1:] if cl else d[:1],d]; b=np.r_[d,d[:1] if cl else d[-1:]]; t=a+b; l=np.linalg.norm(t,axis=1); t=t/np.maximum(l,1e-6)[:,None]; m=1/np.clip(np.sqrt(np.clip((1+(a*b).sum(1))/2,0,1)),.55,1); return np.stack([-t[:,1],t[:,0]],1),m
    def ribbon(B,P,z,off,m,uvs=0.):
        """꺾은선을 따라 단면을 민다. off: [(옆 거리, 높이)] 또는 배열. P 의 왼쪽이 +"""
        N,mt=normals(P); s=uvs+np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]; R=[]; acc=0; U_=[]
        for j,(o,dz) in enumerate(off): o=np.broadcast_to(o,(len(P),)); R.append(np.c_[P+N*(o*mt)[:,None],z+dz]); acc+=0 if j==0 else float(np.mean(np.hypot(o-po,dz-pz))); po,pz=o,dz; U_.append(np.full(len(P),acc))
        for j in range(len(R)-1): a,b=R[j],R[j+1]; u,v=U_[j],U_[j+1]; mm=m[j] if isinstance(m,(list,tuple)) else m; B.quads(np.stack([a[:-1],b[:-1],b[1:],a[1:]],1)[:,::-1],mm,np.stack([np.c_[u,s][:-1],np.c_[v,s][:-1],np.c_[v,s][1:],np.c_[u,s][1:]],1)[:,::-1])
    def build2(R,dst='geo.npz'):
        G,C,J,lab,AP,A,F,M,h,camp,Hh,E=R; rs=np.random.RandomState(7); near=lambda x,y:np.hypot(x-20,y-10); csz=lambda x,y:4. if near(x,y)<650 else 7. if near(x,y)<1300 else 12.
        bldc=np.array([b['c'] for b in G['bld']]); bt=cKDTree(bldc); road,mark,conc=Buf(),Buf(),Buf(); FUR=[]
        BL=S.union_all([S.make_valid(Polygon(b['p'])).buffer(.4) for b in G['bld'] if b['ty']!='parking']); WT=S.union_all([S.make_valid(Polygon(w)) for w in G['water'] if len(w)>3]); SI=S.union_all([S.make_valid(Polygon(s)) for s in G['site']])
        for c in C:
            k=np.array([len(q) for q in bt.query_ball_point(c.X,150)]); c.urb=gs(((k>=3)|(near(*c.X.T)<560)).astype(float),min(12,c.n/9.))>.4
            if c.rank>=5: c.urb[:]=False
            c.near=near(*c.X.T).min(); st_=2 if c.near<700 else 3 if c.near<1300 else 4
            e=np.flatnonzero((np.diff(c.J.astype(int))!=0)|(np.diff(c.br.astype(int))!=0)|(np.abs(np.diff(c.L))>.3)|(np.diff(c.nog.astype(int))!=0)); K_=set(range(0,c.n,st_))|{0,c.n-1}|set(e.tolist())|set((e+1).tolist()); c.K=np.array(sorted(K_)); c.Sk=c.S[c.K]; c.kz=c.z[c.K]; c.KX=c.X[c.K]; c.KN=c.N[c.K]; c.KL=c.L[c.K]; c.KR=c.R[c.K]; c.KRx=c.Rx[c.K]
        def xs(c,off,L,R): return .015*((R-off) if c.oneway else (R-np.abs(off)))                    # 가로 기울기(물매)
        def pos(c,s,off):
            """길 위의 점(놓인 면과 똑같이 꺾인다)"""
            s=np.asarray(s,float); off=np.broadcast_to(np.asarray(off,float),s.shape); k=np.clip(np.searchsorted(c.Sk,s,'right')-1,0,len(c.Sk)-2); u=((s-c.Sk[k])/np.maximum(c.Sk[k+1]-c.Sk[k],1e-6)); o=[]
            for q in(k,k+1): o.append(np.concatenate([c.KX[q]-c.KN[q]*off[...,None],(c.kz[q]+xs(c,off,c.KL[q],c.KRx[q]))[...,None]],-1))
            return o[0]*(1-u[...,None])+o[1]*u[...,None]
        # ------------------------------------------------ 차로 면
        prev=[]; ptree=None; PRR=[]; Q=[];Qz=[]; rnd=random.Random(3)
        for c in C:
            w=c.KL.mean(); gut=.35 if c.urb.mean()>.3 and c.rank>=2 else 0.
            ln=[]
            for r_,v,t in c.ll: q=(np.broadcast_to(np.asarray(v,float),(c.n,))+(c.shift if r_=='s' else 0))[c.K]; ln.append(np.where(np.isfinite(q)&(q<c.KR),q,c.KL))
            if c.med: ln+=[c.KR*0+c.med+.3,c.KR*0-c.med-.3,c.KR*0+c.med,c.KR*0-c.med]
            ed=[c.KL]+([c.KL+gut] if gut else [])+[np.clip(q,c.KL+gut+.02,c.KR-gut-.02) for q in ln]+([c.KR-gut] if gut else [])+[c.KR]; ed=np.sort(np.stack(ed,1),1); nc=ed.shape[1]; c.gut=gut
            P3=np.stack([np.concatenate([c.KX-c.KN*ed[:,j:j+1],(c.kz+xs(c,ed[:,j],c.KL,c.KRx))[:,None]],1) for j in range(nc)],1)     # (stations, cols, 3)
            kJ=c.J[c.K]; kB=c.br[c.K]; free=~(kJ[:-1]&kJ[1:])                                                  # 교차로 구간의 면은 따로 만든다
            reg=[]
            for a,b in run(~c.J&c.gr):
                a2=max(a-1,0) if a>0 and c.gr[a-1] else a; b2=min(b+1,c.n-1) if b<c.n-1 and c.gr[b+1] else b
                if b2>a2: reg.append(quadstrip(c.pl[a2:b2+1],c.pr[a2:b2+1]))
            reg=S.union_all(reg) if reg else Polygon(); blk=[p for p in prev if p.intersects(reg)]; sub=S.union_all(blk) if blk else None; cut=[g for g in(sub,M if c.med else None,camp if c.near<200 or c.jt.any() else None) if g is not None and g.intersects(reg)]; cut=S.union_all(cut) if cut else None
            full=reg if cut is None else reg.difference(cut); c.reg=full; prev.append(full); PRR.append(full)
            j=np.arange(nc-1); lcs=np.array([q[0] for q in c.lc]) if c.lc else np.zeros(1)
            for br in(False,True):
                sel=free&((kB[:-1]&kB[1:])==br)&(~(kB[:-1]^kB[1:])|(not br))
                i=np.flatnonzero(sel)
                if not len(i): continue
                a=P3[i][:,:-1]; b=P3[i][:,1:]; c2=P3[i+1][:,1:]; d=P3[i+1][:,:-1]; q=np.stack([a,b,c2,d],2).reshape(-1,4,3)      # 진행 방향 오른쪽으로 b → 위에서 보면 시계? 아래에서 뒤집는다
                o0=ed[i][:,:-1]; o1=ed[i][:,1:]; e0=ed[i+1][:,:-1]; e1=ed[i+1][:,1:]; s0=np.repeat(c.Sk[i],nc-1); s1=np.repeat(c.Sk[i+1],nc-1); uv=np.stack([np.c_[o0.ravel(),s0],np.c_[o1.ravel(),s0],np.c_[e1.ravel(),s1],np.c_[e0.ravel(),s1]],1)
                mid=(o0+o1).ravel()/2; lA=np.repeat(c.lcA[c.K][i],nc-1,0); lc_=np.take_along_axis(lA,np.abs(mid[:,None]-lA).argmin(1)[:,None],1)[:,0]; lc0=lcs[np.minimum(np.abs(mid[:,None]-lA).argmin(1),len(lcs)-1)]; isg=np.zeros((len(i),nc-1),bool)
                if gut: isg[:,0]=~(c.nog[c.K][i]&c.nog[c.K][i+1]); isg[:,-1]=True
                if c.med: isg|=(np.abs((o0+o1)/2)<c.med+.32)
                isg=isg.ravel()&(~br); u2=np.stack([uv[...,0]-lc_[:,None],np.broadcast_to(((lc0*7.13+c.i*.37)%1)[:,None],(len(lc_),4))],-1); u2[isg]=(9.,.5)
                ar=np.abs((o1-o0)+(e1-e0)).ravel()*(s1-s0); k=ar>.02; q,uv,u2,isg=q[k],uv[k],u2[k],isg[k]; m=np.where(isg,MI['r_gutter'],MI['asphalt_br'] if br else MI['asphalt_sur'])
                if cut is not None and not br:
                    g=S.polygons(q[...,:2]); S.prepare(cut); hit=S.intersects(cut,g)
                    for n_ in np.flatnonzero(hit):
                        T=tris(S.make_valid(g[n_]).difference(cut))
                        if not len(T): continue
                        a_,b_,d_=q[n_,0],q[n_,1],q[n_,3]; Mx=np.stack([b_[:2]-a_[:2],d_[:2]-a_[:2]],1)
                        try: ab=np.linalg.solve(Mx,(T-a_[:2]).reshape(-1,2).T).T
                        except np.linalg.LinAlgError: continue
                        f=lambda A_:(A_[n_,0]+ab[:,:1]*(A_[n_,1]-A_[n_,0])+ab[:,1:]*(A_[n_,3]-A_[n_,0])); road.quads(np.c_[T.reshape(-1,2),f(q)[:,2]].reshape(-1,3,3),int(m[n_]),f(uv).reshape(-1,3,2),np.stack([f(u2)[:,0],np.full(len(ab),u2[n_,0,1])],1).reshape(-1,3,2),3)
                    q,uv,u2,m=q[~hit],uv[~hit],u2[~hit],m[~hit]
                road.quads(q,m,uv,u2)
            ks=np.flatnonzero((~c.J)&c.gr); nq=max(3,int(c.W.mean()/1.6)+1)
            for w_ in np.linspace(0,1,nq): o=c.L[ks]+(c.R-c.L)[ks]*w_; Q.append(at(c,o,ks)); Qz.append(c.z[ks]+xs(c,o,c.L[ks],c.Rx[ks]))
            ks=np.flatnonzero((gs(c.J.astype(float),1.2)>.995)&c.gr)[::2] if c.n>12 else np.zeros(0,int)
            if len(ks): Q.append(c.X[ks]); Qz.append(c.z[ks]+xs(c,0*c.L[ks],c.L[ks],c.Rx[ks])*.8)
            for a,b in run(c.br): Q.append(c.X[[a,b]]); Qz.append(c.z[[a,b]])
        for g,c,i,sg in AP:                                                        # 잘린 선에는 촘촘한 표본: 교차로 면이 차로 끝과 딱 맞는다
            o=np.arange(c.L[i],c.R[i]+.01,.35); ii=np.full(len(o),i); Q.append(at(c,o,ii)); Qz.append(c.z[i]+xs(c,o,c.L[i],c.Rx[i]))
        zF=IDW(np.concatenate(Q),np.concatenate(Qz),k=18,p=1.6,e=.01); PR=S.union_all([p for p in PRR if not p.is_empty]); log('차로 면',len(road.V))
        JP=F.difference(PR).buffer(-.004).buffer(.06,join_style='mitre'); JP=JP.difference(M).difference(camp); T=pcells(JP,lambda x,y:2.5 if near(x,y)<450 else csz(x,y)); PB=np.concatenate([dens(q,.35) for q in lines(PR.boundary)]); JV,Ji=np.unique(np.round(T.reshape(-1,2),3),axis=0,return_inverse=True); Ji=Ji.reshape(-1,3); jz=zF(JV); fx_=cKDTree(PB).query(JV,workers=6)[0]<.25
        e_=np.concatenate([Ji[:,[0,1]],Ji[:,[1,2]],Ji[:,[2,0]]]); A_=sparse.coo_matrix((np.ones(2*len(e_)),(np.r_[e_[:,0],e_[:,1]],np.r_[e_[:,1],e_[:,0]])),(len(JV),)*2).tocsr(); A_.data[:]=1; D_=sparse.diags(1/np.maximum(np.asarray(A_.sum(1)).ravel(),1))@A_
        for _ in range(500): z_=.15*jz+.85*(D_@jz); jz=np.where(fx_,jz,z_)
        Q.append(JV); Qz.append(jz); zF=IDW(np.concatenate(Q),np.concatenate(Qz),k=8,p=1.6,e=.01); JT=(JV[Ji],jz[Ji]-.004); road.quads(np.dstack(JT),'asphalt_jn',k=3); log('교차로 면',len(T))
        # ------------------------------------------------ 지하차도 바닥(두 입구 사이 덮인 구간까지 한 번에)
        q=C[0].UP; u=np.arange(q['s0'],q['n0']-1.2,2.); u=np.unique(np.r_[u[(np.abs(u-q['sP'])>1.2)&(np.abs(u-q['nP'])>1.2)],q['n0'],q['sP'],q['nP']]); pm=np.stack([np.interp(u,q['l'],q['m'][:,j]) for j in(0,1)],1); pn=np.stack([np.interp(u,q['l'],q['n'][:,j]) for j in(0,1)],1); pn/=np.linalg.norm(pn,axis=1)[:,None]; iS,iN=[int(np.abs(u-q[k]).argmin()) for k in('sP','nP')]
        ez=lambda o:gs(zF(pm+pn*o),1.2); zl,zr=ez(HW+.05),ez(-HW-.05); zl[[0,-1]],zr[[0,-1]]=zF(pm[[0,-1]]+pn[[0,-1]]*(HW+.05)),zF(pm[[0,-1]]-pn[[0,-1]]*(HW+.05)); zm=gs((zl+zr)/2,5.); zm[[0,-1]]=((zl+zr)/2)[[0,-1]]; e=np.minimum(u-u[0],u[-1]-u); D0=5.6; base=gs(zm,8.)-D0; fl=np.where(u<u[iS],np.interp(u,[u[0],u[iS]],[zm[0],base[iS]]),np.where(u>u[iN],np.interp(u,[u[iN],u[-1]],[base[iN],zm[-1]]),base)); w=np.clip(e/16,0,1); fl=np.minimum(fl*(1-w)+gs(fl,4.)*w,(zl+zr)/2); dep=(zl+zr)/2-fl; tl=np.clip(1-e/22,0,1)*(zl-zr)/2
        cols=np.array([-HW,-4.35,0.,4.35,HW]); zc_=lambda o:fl+tl*o/HW
        for a,b in zip(cols,cols[1:]): lc=-2.2 if (a+b)<0 else 2.2; A_=np.c_[pm+pn*a,zc_(a)]; B_=np.c_[pm+pn*b,zc_(b)]; road.quads(np.stack([A_[:-1],A_[1:],B_[1:],B_[:-1]],1),'asphalt_sur' if abs(a+b)<9 else 'r_gutter',np.stack([np.c_[0*u+a,u][:-1],np.c_[0*u+a,u][1:],np.c_[0*u+b,u][1:],np.c_[0*u+b,u][:-1]],1),np.stack([np.stack([0*u[1:]+v-lc,0*u[1:]+(.31 if lc<0 else .77)],1) for v in(a,a,b,b)],1))
        for o,w_,m in((-.16,.13,'r_yellow'),(.16,.13,'r_yellow'),(-4.12,.13,'r_white'),(4.12,.13,'r_white')): A_=np.c_[pm+pn*(o-w_/2),zc_(o-w_/2)+.006]; B_=np.c_[pm+pn*(o+w_/2),zc_(o+w_/2)+.006]; mark.quads(np.stack([A_[:-1],A_[1:],B_[1:],B_[:-1]],1),m,np.stack([np.c_[0*u,u][:-1],np.c_[0*u,u][1:],np.c_[0*u+w_,u][1:],np.c_[0*u+w_,u][:-1]],1))
        UND=dict(u=u,M=pm,N=pn,zl=zl,zr=zr,fl=fl,tl=tl,dep=dep,iS=iS,iN=iN,hw=HW); q['und']=UND; log('지하차도 바닥',[round(float(fl[i]),1) for i in(0,iS//2,iS,(iS+iN)//2,iN,(iN+len(u))//2,-1)],'길',[round(float(zm[i]),1) for i in(0,iS//2,iS,(iS+iN)//2,iN,(iN+len(u))//2,-1)],'기울기',round(float(np.abs(np.gradient(fl,u)).max()),3))
        # ------------------------------------------------ 횡단보도 자리, 턱낮춤
        CW=[]; top={g:sorted((c.rank for i in np.flatnonzero(lab==g) for c,_ in J[i][1]),reverse=True) for g in set(lab.tolist())}
        second={g:max(sorted((c.rank for c,_ in J[i][1]),reverse=True)[1] for i in np.flatnonzero(lab==g)) for g in top}
        for g,c,i,sg in AP:
            c.__dict__.setdefault('ends',[])
            cw=c.rank>=1.9 and second[g]>=1.9 and c.urb[i] and c.rank<5 and not c.ring; c.ends.append((i,sg,g,cw))
            if cw: s0=c.S[i]+sg*.9; CW.append((c,s0,s0+sg*4.,g,sg,True))
        ft=[LineString(w['p']) for w in G['ways'] if w['cls'] in('footway','cycleway','path') and len(w['p'])>1]; tr=S.STRtree(ft)                   # 보행로가 길을 건너는 자리
        for c in C:
            if c.rank<1.9 or c.rank>=5 or c.ring: continue
            ln=LineString(c.X)
            for j in tr.query(ln,predicate='intersects'):
                for p in(lambda I:I.geoms if hasattr(I,'geoms') else [I])(ln.intersection(ft[j])):
                    if p.geom_type!='Point': continue
                    i=int(np.linalg.norm(c.X-np.array(p.coords[0]),axis=1).argmin())
                    if c.J[max(0,i-9):i+10].any() or not c.gr[i] or c.jt[i] or any(q[0] is c and abs(q[1]-c.S[i])<20 for q in CW) or not c.reg.buffer(.1).contains(Point(p)): continue
                    CW.append((c,c.S[i]-2,c.S[i]+2,-1,1,False)); c.__dict__.setdefault('mid',[]).append(c.S[i])
        dz=[]; tac=[]
        for c,s0,s1,g,sg,_ in CW:
            for sd,X_ in((1,c.R),(-1,c.L)):
                if sd<0 and c.oneway and c.pair: continue
                r_=np.interp((s0+s1)/2,c.S,X_); p=pos(c,np.array([s0,s1]),r_)[:,:2]; dz.append(LineString(p)); tac.append((c,min(s0,s1),max(s0,s1),r_,sd))
        DZ=S.union_all(dz) if dz else Polygon(); dzt=S.STRtree(dz)
        # ------------------------------------------------ 보도
        zm=[];zs=[]
        for c in C:
            for a,b in run(c.urb&c.gr):
                if b-a<4: continue
                ln=LineString(c.X[a:b+1])
                if c.rank>=3.4: zm.append(ln.buffer(max(c.R.max(),-c.L.min() if not(c.oneway and c.jt.any()) else min(-c.L.min(),7.2))+5.6,cap_style='flat'))
                elif c.rank>=1.9: zs.append(ln.buffer(c.R.max()+2.6,cap_style='flat'))
        zm=S.union_all(zm); zs=S.union_all(zs); inner=S.union_all([M.buffer(.3),Hh]); no=S.union_all([BL,WT,SI.difference(F.buffer(3.4)),camp.buffer(.02),inner]); F0=F.buffer(.18,join_style='round',quad_segs=6); brg=S.union_all([quadstrip(c.pl[a:b+1],c.pr[a:b+1]) for c in C for a,b in run(c.br) if b>a and c.z[a:b+1].min()-c.hg[a:b+1].max()<3.2] or [Polygon()])
        ring=lambda d1,d2:F.buffer(d2,quad_segs=8).difference(F.buffer(d1,quad_segs=8) if d1>.2 else F0)
        SM=ring(.18,5.5).intersection(zm).difference(no).difference(brg); SS=ring(.18,2.3).intersection(zs).difference(no).difference(zm).difference(brg); clean=lambda g,a=1.5:S.MultiPolygon([q for q in plist(g.buffer(-.05).buffer(.05,join_style='mitre')) if q.area>a]); SM=clean(SM); SS=clean(SS); DZb=DZ.buffer(3.2); op=S.union_all([Point(p[0]).buffer(9 if second[l]<1.9 else 14) for p,l in zip(J,lab)])
        RV=Polygon([st(*p) for p in((-56,-106),(-75,-106),(-75,150),(-56,150))]); X_RV=RV; PL=clean(S.union_all([SM.intersection(F.buffer(1.45)).difference(RV),SM.intersection(F.buffer(3.)).intersection(RV)]).difference(DZb).difference(op),2.); BK=clean(SM.intersection(ring(1.45,3.05)).difference(RV),1.); WK=SM.difference(PL).difference(BK); log('보도',round(SM.area),round(SS.area),'화단',round(PL.area))
        bd=[]; [bd.append(dens(q,1.5)) for p in plist(F) for q in(p.exterior,*p.interiors)]; EP=np.concatenate(bd); zE=IDW(EP,zF(EP),k=5,p=1.5)
        def hk(Q_):                                                               # 경계석 높이 비율: 횡단보도 앞은 낮춘다
            Q_=np.asarray(Q_); p=S.points(Q_.reshape(-1,2)); o=np.ones(len(p)); i,d=dzt.query_nearest(p,max_distance=3.,return_distance=True,all_matches=False); x=np.clip((d-.1)/1.5,0,1); o[i[0]]=x*x*(3-2*x)*.88+.12; return o.reshape(Q_.shape[:-1])
        nfar=S.union_all([Point(20,10).buffer(900)]); fine=DZ.buffer(2.6).intersection(nfar)
        TS=[(m,pcells(g.simplify(.035),csz,fn)) for g,m,fn in((WK,'r_walk',fine),(BK,'r_bike',fine),(SS,'r_walk',fine),(PL,'r_plant',None))]
        # 보도 높이: 차도 가장자리 높이를 이웃끼리 고르게 풀어 모퉁이에서도 꺾이지 않는다
        SV=np.unique(np.round(np.concatenate([t.reshape(-1,2) for _,t in TS]),2),axis=0); sb=zE(SV); dk,ik=cKDTree(SV).query(SV,k=9,workers=6); okk=dk<7.; ii=np.repeat(np.arange(len(SV)),9)[okk.ravel()]; jj=ik.ravel()[okk.ravel()]; ww=1/(dk.ravel()[okk.ravel()]+.3); Gk=sparse.coo_matrix((ww,(ii,jj)),(len(SV),)*2).tocsr(); Gk=(Gk+Gk.T); Gk=sparse.diags(1/np.asarray(Gk.sum(1)).ravel())@Gk; fxs=zE.t.query(SV,workers=6)[0]<.35; s0=sb.copy()
        for _ in range(160): z_=.2*sb+.8*(Gk@sb); sb=np.where(fxs,s0,z_)
        zb=IDW(np.concatenate([SV,EP]),np.concatenate([sb,zE.z]),k=7,p=1.7,e=.01)
        def zS(Q_): Q_=np.asarray(Q_); k,_=zE.t.query(Q_.reshape(-1,2),workers=8); d=np.maximum(k.reshape(Q_.shape[:-1])-.6,0); return zb(Q_)+.15*hk(Q_)+.015*d
        for m,T in TS: road.quads(np.dstack([T,zS(T)-(.03 if m=='r_plant' else 0)]),m,k=3); log(m,len(T))
        T=pcells(M.buffer(-.17).simplify(.035),csz); road.quads(np.dstack([T,zE(T)+.13]),'r_med',k=3)
        # 경계석
        ks=S.union_all([SM,SS,M]).buffer(.24); S.prepare(F); kl=lines(F.boundary.intersection(ks)); kl=lines(S.line_merge(S.MultiLineString(kl))) if len(kl)>1 else kl; tot=0
        for ln in kl:
            rl=near(*ln.coords[len(ln.coords)//2]); P=dens(ln.simplify(.012 if rl<700 else .04),2.5 if rl<700 else 5. if rl<1300 else 9.)
            if len(P)<2: continue
            P=P if F.contains(Point((P[0]+P[1])/2+np.array([(P[1]-P[0])[1],-(P[1]-P[0])[0]])/np.linalg.norm(P[1]-P[0])*.04)) else P[::-1]; r=near(*P.mean(0)); H_=.15*hk(P) if r<1000 else .15; z=zE(P); P_=[(0.,-.06),(0.,H_*.86),(.018,H_),(.18,H_),(.18,H_-.05)] if r<900 else [(0.,-.06),(0.,H_),(.18,H_)]
            N_,mt=normals(P); s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]; Rr=[np.c_[P+N_*(o*mt)[:,None],z+q] for o,q in P_]; tot+=s[-1]; acc=0
            for a,b in zip(Rr,Rr[1:]): w=float(np.linalg.norm(a-b,axis=1).mean()); road.quads(np.stack([a[:-1],a[1:],b[1:],b[:-1]],1),'r_kerb',np.stack([np.c_[0*s+acc,s][:-1],np.c_[0*s+acc,s][1:],np.c_[0*s+acc+w,s][1:],np.c_[0*s+acc+w,s][:-1]],1)); acc+=w
        log('경계석',round(tot),'m')
        # ------------------------------------------------ 길섶과 비탈, 옹벽
        ALL=S.union_all([F,F0.intersection(ks),SM,SS,M,Hh.intersection(F0)]).buffer(.03).buffer(-.03); ALL=S.MultiPolygon([Polygon(q.exterior,[r for r in q.interiors if Polygon(r).area>1.5]) for q in plist(ALL)]); S.prepare(ALL); cb=camp.buffer(.6); S.prepare(cb); BLp=BL.buffer(.5); S.prepare(BLp); wall=[]; X_s=[]; bs=brg.buffer(1.); nskirt=0
        ends=S.union_all([Point(c.X[k]).buffer(max(c.R[k],-c.L[k])+.5) for c in C for a,b in run(c.br) for k in(a,b)] or [Polygon()])
        for ln in lines(ALL.boundary.difference(cb)):
            rr=near(*ln.coords[len(ln.coords)//2]); P=dens(ln.simplify(.02 if rr<700 else .06 if rr<1300 else .12),3. if rr<700 else 7. if rr<1300 else 14.)
            if len(P)<2: continue
            v=(P[1]-P[0])/np.linalg.norm(P[1]-P[0]); P=P if ALL.contains(Point((P[0]+P[1])/2+np.array([v[1],-v[0]])*.06)) else P[::-1]
            N_,mt=normals(P); on=zE.t.query(P,workers=4)[0]<.9; z=np.where(on,zF(P),zS(P)); g1=h(P+N_*1.2); dz_=z-g1; s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]; w=np.clip(dz_*1.7,.35,11.); ft_=S.points(P+N_*(w+1.)[:,None]); hi=(dz_>5.)|((dz_>1.2)&(S.contains(cb,ft_)|S.contains(BLp,ft_))); hi=gs(hi.astype(float),2 if len(hi)>8 else 0)>.3; hi&=~S.contains(ends,S.points(P)); w=np.where(hi,.4,w); ph=P[0,0]*.13+P[0,1]*.07; w=np.where(hi|(w<1.),w,w*(1+.16*np.sin(s/11.+ph)+.09*np.sin(s/4.3+ph*2))); foot=P+N_*((.45+w)*mt)[:,None]; zf=np.minimum(h(foot)-.35,z-.25)
            a=np.c_[P,z]; b=np.c_[P+N_*(.45*mt)[:,None],z-.03]; wl=hi[:-1]&hi[1:]; mt_=np.where(wl,MI['r_wall'],MI['r_verge']); uv=lambda x,y:np.stack([np.c_[0*s+x,s][:-1],np.c_[0*s+x,s][1:],np.c_[0*s+y,s][1:],np.c_[0*s+y,s][:-1]],1); q=lambda A_,B_:np.stack([A_[:-1],A_[1:],B_[1:],B_[:-1]],1); road.quads(q(a,b),mt_,uv(0,1)); nskirt+=len(P)
            ms_=np.where(wl,MI['r_wall'],MI['r_slope']); r_=near(*P.mean(0))
            if (hi|(w<1.6)).all() or r_>1300:                                              # 옹벽만 있거나 낮은 곳은 한 면
                c_=np.c_[foot,zf]; c_[hi]=np.c_[P[hi]+N_[hi]*.46,g1[hi]-.6]; road.quads(q(b,c_),ms_,uv(1,2))
            else:                                                                          # 비탈: 가운데가 조금 부르고 발치가 풀리는 단면. 옹벽 자리는 그대로 곧다
                pv=b; pu=1.
                for f_,g_ in((.30,.27),(.62,.64),(.86,.90),(1.16,1.0)):
                    n_=(.10*np.sin(s/3.1+ph+f_*7)+.07*np.sin(s/1.7+ph*3+f_*5))*np.clip(w/4,0,1)*(f_<1); fp=P+N_*((.45+w*f_)*mt)[:,None]; cz=b[:,2]+(zf+.30-b[:,2])*g_+n_; cz=np.minimum(cz,b[:,2]) if f_<1 else np.minimum(h(fp)-.30,cz); c_=np.c_[fp,cz]; c_[hi]=np.c_[P[hi]+N_[hi]*(.45+.01*g_),b[hi,2]+(g1[hi]-.6-b[hi,2])*g_]; road.quads(q(pv,c_),ms_,uv(pu,pu+.8*w.mean()*.3)); pu+=.8*w.mean()*.3; pv=c_
                if r_<760:
                    for k in np.flatnonzero((~hi)&(w>1.6)&(rs.rand(len(P))<1.5*np.clip(w/4,0,1.3)*(np.sin(s/13.+ph)+np.sin(s/5.1)>-.7))): f_=rs.uniform(.12,.95); X_s.append((*(P[k]+N_[k]*(.45+w[k]*f_)),b[k,2]+(zf[k]+.30-b[k,2])*f_-.12))
            for a_,b_ in run(hi):
                if b_-a_>2: wall.append(np.c_[P[a_:b_+1]+N_[a_:b_+1]*.2,z[a_:b_+1]])
        log('비탈',nskirt,'옹벽',len(wall))
        ctx=dict(G=G,C=C,J=J,lab=lab,AP=AP,F=F,M=M,h=h,camp=camp,pos=pos,zF=zF,zS=zS,zE=zE,CW=CW,tac=tac,SM=SM,SS=SS,PL=PL,WK=WK,road=road,mark=mark,conc=conc,FUR=FUR,near=near,second=second,wall=wall,xs=xs,PR=PR,JP=JP,Hh=Hh,DZ=DZ,rs=rs,BL=BL,ALL=ALL,JT=JT,slope=X_s,RV=RV)
        return ctx
    def marks(X):
        C,AP,F,M,J,lab=X['C'],X['AP'],X['F'],X['M'],X['J'],X['lab']; pos,zF,zS,near,rs,road,mk_=X['pos'],X['zF'],X['zS'],X['near'],X['rs'],X['road'],X['mark']; FUR=X['FUR']; sec=X['second']; LF=.006; r=random.Random(11)
        def rib(c,s,off,w,m,on=None,lift=LF):
            """길을 따라 폭 w 의 띠. on: 구간마다 그릴지"""
            if len(s)<2: return
            off=np.broadcast_to(np.asarray(off,float),s.shape); a=pos(c,s,off-w/2); b=pos(c,s,off+w/2); a[:,2]+=lift; b[:,2]+=lift; q=np.stack([a[:-1],b[:-1],b[1:],a[1:]],1); k=np.ones(len(q),bool) if on is None else on.copy()
            k&=(s[1:]-s[:-1])>.02; mid=q.mean(1)[:,:2]; i=np.clip(np.searchsorted(c.S,(s[1:]+s[:-1])/2),0,c.n-1); k&=c.br[i]|S.contains(c.rgb,S.points(mid)); u=np.stack([np.c_[0*s,s][:-1],np.c_[0*s+w,s][:-1],np.c_[0*s+w,s][1:],np.c_[0*s,s][1:]],1); mk_.quads(q[k],m,u[k])
        def cut(c,a,b,extra=()): e=np.asarray(extra,float); return np.unique(np.r_[a,b,c.Sk[(c.Sk>a)&(c.Sk<b)],e[(e>a)&(e<b)]])
        def solid(c,a,b,off,w,m,lift=LF): s=cut(c,a,b); rib(c,s,off(s) if callable(off) else off,w,m,None,lift)
        def dash(c,a,b,off,w,m,on=3.,gap=5.):
            k=np.arange(math.ceil(a/(on+gap)),math.floor(b/(on+gap))+1)*(on+gap); s=cut(c,a,b,np.r_[k,k+on]); md=(s[1:]+s[:-1])/2; rib(c,s,off(s) if callable(off) else off,w,m,(md%(on+gap))<on)
        ARW={'s':[[(-.08,0),(.08,0),(.08,3.1),(-.08,3.1)],[(-.42,3.),(.42,3.),(0,5.)]],
             'l':[[(-.08,0),(.08,0),(.08,2.9),(-.08,2.55)],[(.08,2.9),(-.62,3.75),(-.62,3.4),(-.08,2.55)],[(-.55,2.95),(-.55,4.2),(-1.2,3.58)]],
             'b':[[(.08,1.0),(.62,1.9),(.62,2.25),(.08,1.4)],[(.55,2.72),(.55,1.42),(1.18,2.07)]],
             'r':[[(-.08,0),(.08,0),(.08,2.55),(-.08,2.9)],[(-.08,2.9),(.08,2.55),(.62,3.4),(.62,3.75)],[(.55,4.2),(.55,2.95),(1.2,3.58)]]}
        def shape(c,s0,off,dr,parts,m):
            for p in parts:
                p=np.array(p,float); P=pos(c,s0+dr*p[:,1],off+dr*p[:,0]); P[:,2]+=LF
                if len(P)==4: mk_.quads(P[None],m)
                else: mk_.quads(P[None],m,k=3)
        cwm={}
        for c,s0,s1,g,sg,ap in X['CW']: cwm.setdefault(c.i,[]).append((min(s0,s1),max(s0,s1),g,sg,ap))
        # 횡단보도
        for c,s0,s1,g,sg,ap in X['CW']:
            a,b=min(s0,s1),max(s0,s1); i=int(np.clip(np.searchsorted(c.S,(a+b)/2),0,c.n-1)); L,R_=c.L[i]+.45,c.R[i]-.45; n=int((R_-L+.5)//1.); o0=(L+R_)/2-(n-.5)/2+.25-.0
            for k in range(n):
                o=o0+k*1.0
                if c.med and abs(o)<c.med+.0: pass
                P=pos(c,np.array([a,a,b,b]),np.array([o-.225,o+.225,o+.225,o-.225])); P[:,2]+=LF; mk_.quads(P[None],'r_white',np.array([[(0,a),(.45,a),(.45,b),(0,b)]]))
            X.setdefault('cwp',[]).append((c.i,a,b))
        AR=[]
        for c in C:
            S.prepare(c.reg); c.rgb=c.reg
            if c.rank<1.4 and not(c.near<350 and c.len>120): continue
            if c.ring: continue
            ends={}; [ends.__setitem__(e[0],e) for e in getattr(c,'ends',[])]
            for a,b in run(~c.J):
                if b-a<4: continue
                sa,sb=c.S[max(a-1,0)],c.S[min(b+1,c.n-1)]; ea,eb=ends.get(a-1),ends.get(b+1); fa=sa+(7.6 if ea and ea[3] else .8 if a>0 else 0); fb=sb-(7.6 if eb and eb[3] else .8 if b<c.n-1 else 0)
                if fb-fa<3: continue
                sp=[(fa,fb)]
                for q in cwm.get(c.i,[]):                                   # 길 가운데 횡단보도 앞뒤도 비운다
                    if q[4] or not(fa<q[0]<fb): continue
                    sp=[v for u in sp for v in(([(u[0],q[0]-2.6),(q[1]+2.6,u[1])]) if u[0]<q[0]<u[1] else [u])]
                    for dr,oo in((1,(0 if not c.oneway else c.L[a]+.5,c.R[a]-.5)),(-1,(c.L[a]+.5,0))):
                        if c.oneway and dr<0: continue
                        s=q[0]-2.4 if dr>0 else q[1]+2.4; solid(c,s-.2,s+.2,(oo[0]+oo[1])/2,oo[1]-oo[0],'r_white')
                        for m_ in(26,42):
                            for lo,lw in c.lc:
                                if c.oneway or lo*dr>0: shape(c,s-dr*m_,lo,dr,[[(-.75,0),(0,-2.5),(0,-1.9),(-.52,0)],[(0,-2.5),(.75,0),(.52,0),(0,-1.9)],[(.75,0),(0,2.5),(0,1.9),(.52,0)],[(0,2.5),(-.75,0),(-.52,0),(0,1.9)]],'r_white')
                for u0,u1 in sp:
                    if u1-u0<2: continue
                    inn=[]                                                          # 교차로로 들어가는 쪽 30 m 는 실선
                    if eb and eb[3] and abs(u1-fb)<.1: inn.append((max(u1-32,u0),u1,1))
                    if ea and ea[3] and abs(u0-fa)<.1: inn.append((u0,min(u0+32,u1),-1))
                    for r_,v,t in c.ll:
                        vv=np.broadcast_to(np.asarray(v,float),(c.n,))+(c.shift if r_=='s' else 0); f=(lambda s,vv=vv:np.interp(s,c.S,vv)); arr=np.ndim(v)>0
                        if c.oneway and (np.interp((u0+u1)/2,c.S,c.L)+1.9>f(np.array([(u0+u1)/2]))[0]): 
                            s=np.arange(u0,u1,4.); ok=(np.interp(s,c.S,c.L)+2.2<f(s))&(f(s)<np.interp(s,c.S,c.R)-1.6)
                            if not ok.any(): continue
                            k=s[ok]; w0,w1=k.min(),k.max()
                        else: w0,w1=u0,u1
 
                        if c.oneway or(c.chk and t=='dash'):
                            s=np.arange(w0,w1,4.); 
                            if len(s)<2: continue
                            ok=(np.interp(s,c.S,c.L)+2.2<f(s))&(f(s)<np.interp(s,c.S,c.R)-1.6)
                            if not ok.any(): continue
                            w0,w1=(w0 if ok[0] else s[ok].min()),(w1 if ok[-1] else s[ok].max())
                        if t=='dash':
                            a0,b0=w0,w1
                            for x0,x1,dr in inn:
                                if (c.oneway and dr>0) or(not c.oneway and not arr and v*dr>0):
                                    x0_,x1_=max(x0,w0),min(x1,w1)
                                    if x1_-x0_>1: solid(c,x0_,x1_,f,.13,'r_white'); a0,b0=(a0,min(b0,x0_)) if dr>0 else (max(a0,x1_),b0)
                            if b0-a0>3: dash(c,a0,b0,f,.13,'r_white')
                        elif t=='yy': [solid(c,w0,w1,q,.13,'r_yellow') for q in(-.14,.14)]
                        elif t=='y': solid(c,w0,w1,f,.14,'r_yellow')
                        elif t=='yd': dash(c,w0,w1,f,.13,'r_yellow',3.,3.); [solid(c,x0,min(x1,x0+14) if dr<0 else x1,f,.13,'r_yellow') if dr<0 else solid(c,max(x0,x1-14),x1,f,.13,'r_yellow') for x0,x1,dr in inn]
                        elif t=='blue': [solid(c,w0,w1,lambda s,q=q:f(s)+q,.13,'r_blue') for q in(-.13,.13)]
                    g_=.35 if c.gut else 0.
                    if c.rank>=3:
                        solid(c,u0,u1,lambda s:np.interp(s,c.S,c.R)-g_-.22,.13,'r_white')
                        if c.oneway: gl=np.where(c.nog,np.where(c.jt&(np.abs(c.g+2*c.L)<.2),.15,.12),g_+.22); solid(c,u0,u1,lambda s:np.interp(s,c.S,c.L+gl),.13,'r_yellow' if c.pair else 'r_white')
                        else: solid(c,u0,u1,lambda s:np.interp(s,c.S,c.L)+g_+.22,.13,'r_white')
                        if c.med: [solid(c,u0,u1,q*(c.med+.52),.13,'r_yellow') for q in(-1,1)]
                    elif c.rank>=1.4 and c.near<1500: [solid(c,u0,u1,(lambda s,q=q:q*(np.interp(s,c.S,c.R)-g_-.2)),.12,'r_white') for q in(-1,1)]
                for e,dr in((eb,1),(ea,-1)):                                         # 정지선, 화살표
                    if not e or not e[3] or (c.oneway and dr<0): continue
                    s=(fb if dr>0 else fa)-dr*.4; i=e[0]; L_,R_=c.L[i]+.5,c.R[i]-.5; o0,o1=(L_ if c.oneway else (c.med+.4 if c.med else .1),R_) if dr>0 else (L_,-(c.med+.4) if c.med else -.1); solid(c,s-.22,s+.22,(o0+o1)/2,o1-o0,'r_white')
                    ln_=sorted([float(lo) for lo in c.lcA[i] if c.oneway or lo*dr>0],key=lambda v:v*dr); ln_=[v for a_,v in enumerate(ln_) if a_==0 or abs(v-ln_[a_-1])>1.5]; ln_=[v+(c.shift[i] if hasattr(c,'shift') else 0) for v in ln_]; ln_=[v for v in ln_ if L_+.6<v<R_-.2]
                    if not ln_: continue
                    AR.append((c,e,dr,s,ln_))
                    if c.rank>=3:
                        for q,lo in enumerate(ln_):
                            kd=['l'] if q==0 and len(ln_)>1 else ['s','b'] if q==len(ln_)-1 else ['s']
                            for d_ in(11.,34.):
                                if fb-fa>d_+14 and (lambda w:np.interp(w,c.S,c.L)+1.1<lo<np.interp(w,c.S,c.R)-.8)(s-dr*d_): [shape(c,s-dr*(d_+0),lo-(.0),dr,ARW[t],'r_white') for t in kd]
        # 교차로 안: 좌회전 유도선, 정차금지 지대
        JT,Jz=X['JT']; jt=S.STRtree(S.polygons(JT))
        def zz(P,l=LF):
            """교차로 면(삼각형)에서 그대로 읽은 높이"""
            P=np.asarray(P,float); q=P.reshape(-1,2); z=zF(q)+.016; i,j=jt.query(S.points(q),predicate='intersects'); a,b,c=JT[j,0],JT[j,1],JT[j,2]; p=q[i]; d=(b[:,0]-a[:,0])*(c[:,1]-a[:,1])-(c[:,0]-a[:,0])*(b[:,1]-a[:,1]); u=((p[:,0]-a[:,0])*(c[:,1]-a[:,1])-(c[:,0]-a[:,0])*(p[:,1]-a[:,1]))/d; v=((b[:,0]-a[:,0])*(p[:,1]-a[:,1])-(p[:,0]-a[:,0])*(b[:,1]-a[:,1]))/d; z[i]=Jz[j,0]*(1-u-v)+Jz[j,1]*u+Jz[j,2]*v; return np.concatenate([P,(z+l).reshape(P.shape[:-1])[...,None]],-1)
        byg={}
        for q in AR: byg.setdefault(q[1][2],[]).append(q)
        for p in C[0].HT.geoms:                                                       # 노란 빗금(차도 사이가 벌어지는 자리)
            q=S.get_coordinates(p.minimum_rotated_rectangle)[:4]; e1=q[1]-q[0]; e2=q[2]-q[1]; e1=e1 if np.linalg.norm(e1)>np.linalg.norm(e2) else e2; e1=e1/np.linalg.norm(e1); d=np.array([e1[0]*.64-e1[1]*.77,e1[0]*.77+e1[1]*.64]); o=q.mean(0); T=cells(S.union_all([LineString([o+e1*k*1.55-d*9,o+e1*k*1.55+d*9]).buffer(.19,cap_style='flat') for k in range(-30,31)]).intersection(p.buffer(-.02)),1.25); mk_.quads(zz(T,.008),'r_yellow',k=3) if len(T) else 0
        for g,L in byg.items():
            big=[q for q in L if q[0].rank>=3.4]
            if sec[g]<3.4 and len(big)<2: continue
            outs=[]
            for c,i,sg,_g,cw in[(c,)+tuple(e) for c in C for e in getattr(c,'ends',[]) if e[2]==g]:
                if c.rank<3 : continue
                d=c.T[i]*sg; lo=[float(v) for v in c.lcA[i] if ((c.oneway and sg>0) or(not c.oneway and v*sg>0)) and c.L[i]+1.<v<c.R[i]-.9]
                if lo: v=min(lo,key=lambda v:v*sg)+(c.shift[i] if hasattr(c,'shift') else 0); outs.append((c,i,d,pos(c,np.array([c.S[i]]),np.array([v]))[0,:2]))
            for c,e,dr,s,ln_ in big:
                d=c.T[e[0]]*dr; p0=pos(c,np.array([c.S[e[0]]]),np.array([ln_[0]]))[0,:2]
                c_=[o for o in outs if d[0]*o[2][1]-d[1]*o[2][0]>.6]
                if not c_: continue
                o=min(c_,key=lambda o:np.linalg.norm(o[3]-p0)); d2=o[2]; p1=o[3]; k=np.linalg.solve(np.stack([d,d2],1),p1-p0); pc=p0+d*max(k[0],1.)
                for off in(-1.5,):
                    n0=np.array([-d[1],d[0]]); n2=np.array([-d2[1],d2[0]]); a,b,m=p0+n0*off,p1+n2*off,pc+(n0+n2)*off; u=np.linspace(0,1,60)[:,None]; B=(1-u)**2*a+2*u*(1-u)*m+u*u*b; ls=np.r_[0,np.cumsum(np.linalg.norm(np.diff(B,axis=0),axis=1))]
                    for q in np.arange(1.,ls[-1]-1.,1.5):
                        x=np.stack([np.interp([q,q+.75],ls,B[:,j]) for j in(0,1)],1); v=(x[1]-x[0])/max(np.linalg.norm(x[1]-x[0]),1e-6); n=np.array([-v[1],v[0]])*.07; P=np.stack([x[0]+n,x[0]-n,x[1]-n,x[1]+n]); mk_.quads(zz(P[None]),'r_white')
            cs=[q for q in X['C'] if (q.jc==g).any() and q.rank>=3.4]
            if sec[g]>=3.4 and len({q.name for q in cs})>1 and not any(q.ring and (q.jc==g).any() for q in X['C']) and not any(q.ring and np.hypot(*(q.X-cs[0].X[np.flatnonzero(cs[0].jc==g)[0]]).T).min()<30 for q in X['C']):                          # 정차금지 지대
                nm=[q for q in cs if not q.oneway] or cs; A_=S.union_all([q.reg.envelope if 0 else quadstrip(q.pl[a:b+1],q.pr[a:b+1]) for q in cs if q.name==nm[0].name for a,b in run(q.J&(q.jc==g)&q.gr) if b>a]); B_=S.union_all([quadstrip(q.pl[a:b+1],q.pr[a:b+1]) for q in cs if q.name!=nm[0].name for a,b in run(q.J&(q.jc==g)&q.gr) if b>a]); K_=A_.convex_hull.intersection(B_.convex_hull).buffer(-1.2)
                if 60<K_.area<650 and K_.geom_type=='Polygon' and near(*K_.centroid.coords[0])<1000:
                    K_=K_.minimum_rotated_rectangle.intersection(K_); q=S.get_coordinates(K_.minimum_rotated_rectangle)[:4]; e1=(q[1]-q[0])/np.linalg.norm(q[1]-q[0]); e2=np.array([-e1[1],e1[0]]); o=q.mean(0); g_=[K_.difference(K_.buffer(-.15))]
                    for sgn in(1,-1):
                        d=(e1+sgn*e2)/math.sqrt(2); n=np.array([-d[1],d[0]]); g_+=[LineString([o+n*k*3.6-d*60,o+n*k*3.6+d*60]).buffer(.07,cap_style='flat').intersection(K_) for k in np.arange(-9,10)]
                    T=cells(S.union_all(g_).intersection(F),1.25); mk_.quads(zz(T,.009),'r_yellow',k=3)
        log('노면 표시',len(mk_.V))
        # 때운 자국, 실금, 빗물받이, 맨홀, 점자블록
        def pick(c,i): i=min(i,c.n-1); j=r.randrange(len(c.lc)); v=c.lcA[i,:len(c.lc)]+(c.shift[i] if 0 else 0); ok=[k for k in range(len(c.lc)) if c.L[i]+1.3<v[k]<c.R[i]-1.1] or [0]; j=j if j in ok else ok[j%len(ok)]; return float(v[j]),c.lc[j][1]
        for c in C:
            if c.near>1300 or c.rank<1.4 or c.ring: continue
            per=26. if c.near<500 else 60.
            for _ in range(int(c.len/per)):
                s=r.uniform(0,c.len-8); i=int(np.searchsorted(c.S,s)); 
                if c.J[min(i,c.n-1)]: continue
                lo,lw=pick(c,i); L_=r.choice([2.,3.,5.,9.,16.,28.]); w=r.choice([lw*.96,lw*.96,1.1,1.6]); o=lo if w>2 else lo+r.uniform(-.7,.7); L_=min(L_,c.len-s-1)
                if any(c.J[max(0,i-1):min(c.n,int(np.searchsorted(c.S,s+L_))+1)]): continue
                ss=cut(c,s,s+L_); rib(c,ss,o,w,'r_patch',None,.0022)
                if c.near<500: [rib(c,ss,o+q*w/2,.05,'r_seal',None,.0036) for q in(-1,1)]; [rib(c,np.array([q,q+.05]),o,w,'r_seal',None,.0036) for q in(s,s+L_-.05)]
            if c.near<420:
                for _ in range(int(c.len/16)):                                     # 메운 실금
                    s=r.uniform(4,c.len-20); i=int(np.searchsorted(c.S,s)); L_=r.uniform(3,15)
                    if c.J[max(0,i-2):i+10].any(): continue
                    lo,lw=pick(c,i)
                    if r.random()<.65: ss=np.arange(s,s+L_,.7); o=lo+r.uniform(-1.4,1.4)+np.cumsum([r.uniform(-.09,.09) for _ in ss]); rib(c,ss,np.clip(o,lo-1.6,lo+1.6),.045,'r_seal',None,.0034)
                    else:
                        ox=np.arange(-lw/2,lw/2+.01,.45); sy=s+np.cumsum([r.uniform(-.16,.16) for _ in ox]); P=pos(c,sy,lo+ox); P[:,2]+=.0034; P2=pos(c,sy+.05,lo+ox); P2[:,2]+=.0034; mk_.quads(np.stack([P[:-1],P[1:],P2[1:],P2[:-1]],1),'r_seal')
            if c.near<900 and c.gut:
                for s in np.arange(6,c.len-4,17.):
                    i=int(np.searchsorted(c.S,s))
                    if c.J[i] or c.br[i]: continue
                    o=float(np.interp(s,c.S,c.R))-.19; P=pos(c,np.array([s,s,s+.9,s+.9]),np.array([o-.15,o+.15,o+.15,o-.15])); P[:,2]+=.004
                    if c.reg.contains(Point(P[:,:2].mean(0))): mk_.quads(P[None],'r_grate',np.array([[(0,0),(1,0),(1,3),(0,3)]]))
                for _ in range(int(c.len/38)):
                    s=r.uniform(5,c.len-5); i=int(np.searchsorted(c.S,s)); lo,lw=pick(c,i); o=lo+r.choice([-.1,.7,-.6]); 
                    if c.J[i] or not c.gr[i]: continue
                    a=np.arange(16)*2*math.pi/16; ce=pos(c,np.array([s]),np.array([o]))[0]
                    if not c.reg.contains(Point(ce[:2])): continue
                    q=.36; cs_=np.c_[np.cos(a),np.sin(a)]; pp=np.c_[ce[:2]+cs_*q,np.full(16,ce[2]+.0045)]
                    for k in range(0,14,2): mk_.quads(np.stack([pp[0],pp[k+1],pp[k+2],pp[(k+3)%16]])[None] if k+3<16 else np.stack([pp[0],pp[k+1],pp[k+2],pp[0]])[None],'r_manhole',np.stack([cs_[0],cs_[k+1],cs_[k+2],cs_[(k+3)%16]])[None] if k+3<16 else np.stack([cs_[0],cs_[k+1],cs_[k+2],cs_[0]])[None])
        for c,a,b,R_,sd in X['tac']:
            if near(*pos(c,np.array([a]),R_)[0,:2])>900: continue
            for o0,o1 in((.24,.84),):
                n=int(b-a); s=np.linspace(a,b,n*2+1); o=sd*np.array([o0,o1])+R_; P=pos(c,s,o[0])[:,:2],pos(c,s,o[1])[:,:2]; q=np.stack([P[0][:-1],P[1][:-1],P[1][1:],P[0][1:]],1)
                if sd<0: q=q[:,::-1]
                k=S.contains(X['SM'].union(X['SS']) if 0 else X['_side'],S.points(q.mean(1))); mk_.quads(np.dstack([q,zS(q)+.006])[k],'r_tactile')
        # 바닥 안내선(버스 정류장 파란 칸)은 build 에서
        X['AR']=AR; return X
    def furn(X):
        """가로등, 신호등, 표지판, 정류장, 방음벽, 가드레일, 다리, 가로수 자리"""
        C,F,pos,zS,zF,near,FUR=X['C'],X['F'],X['pos'],X['zS'],X['zF'],X['near'],X['FUR']; sec=X['second']; r=random.Random(5); h=X['h']; camp=X['camp']; CB=camp.buffer(1.5); S.prepare(CB); S.prepare(F); BL=X['BL']; S.prepare(BL); lamps=[]; trees=[]
        hd=lambda v:math.atan2(v[1],v[0])
        def side(c,s,o):
            p=pos(c,np.array([s]),np.array([o]))[0]; i=int(np.clip(np.searchsorted(c.S,s),0,c.n-1)); q=Point(p[:2]); return p,i,q
        for c in C:
            if c.ring: continue
            big=c.rank>=3.4; 
            if c.rank<1.9 or not(c.urb.mean()>.25 or c.near<700 or c.br.any()): continue
            sp=34. if big else 27.; sds=[1] if c.oneway or not big else [1,-1]
            for sd in sds:
                for s in np.arange(9+(sp/2 if sd<0 else 0),c.len-5,sp):
                    o=np.interp(s,c.S,c.R) if sd>0 else np.interp(s,c.S,c.L); p,i,q=side(c,s,o+sd*(.75 if not c.br[int(np.clip(np.searchsorted(c.S,s),0,c.n-1))] else -.05))
                    if c.J[i] or CB.contains(q) or(F.contains(q) and not c.br[i]) or not(c.urb[i] or c.br[i] or c.near<700) or X['DZ'].distance(q)<3 or BL.contains(q): continue
                    z=p[2]+.13 if not c.br[i] else p[2]+1.0; lamps.append((p[0],p[1],z,hd(c.N[i]*sd),1 if big else 0,near(p[0],p[1]))); FUR.append(['lamp',p[0],p[1],z,hd(c.N[i]*sd),1 if big else 0])
            if big or c.near<900:                                                        # 가로수 자리(화단 가운데)
                for sd in([1] if c.oneway else [1,-1]):
                    for s in np.arange(6,c.len-4,7.5):
                        o=(np.interp(s,c.S,c.R) if sd>0 else np.interp(s,c.S,c.L))+sd*.85; p,i,q=side(c,s,o); p,i,q=side(c,s,o+sd*.85) if X['RV'].contains(q) else (p,i,q)
                        if X['_pl'].contains(q): trees.append((p[0],p[1],p[2]+.12))
        for c,e,dr,s,ln_ in X['AR']:                                                       # 신호등: 들어오는 차로의 오른쪽
            g=e[2]
            if sec[g]<1.9 or max(q.rank for q in C if (q.jc==g).any())<3.4: continue
            i=e[0]; R_=c.R[i] if dr>0 else -c.L[i]; W=(R_-(c.L[i] if c.oneway else 0)); p,k,q=side(c,s+dr*1.2,dr*(R_+.95)); 
            if CB.contains(q): p,k,q=side(c,s+dr*1.2,dr*(R_+.55)) 
            if F.contains(q): continue
            d=c.T[i]*dr; FUR.append(['signal',p[0],p[1],float(zF(p[None,:2])[0])+.13,hd(d),round(float(W),2),1 if c.rank>=3.4 else 0,1 if c.rank>=3 else 0,c.name])
            if c.rank>=3 and near(p[0],p[1])<1500:
                p2,k2,q2=side(c,s-dr*62,dr*(np.interp(s-dr*62,c.S,c.R) if dr>0 else -np.interp(s-dr*62,c.S,c.L))+dr*.95)
                if not CB.contains(q2) and not F.contains(q2) and not c.J[k2]: FUR.append(['guide',p2[0],p2[1],p2[2]+.13,hd(d),round(float(W),2),r.randrange(3)])
        for (p,cs),l in zip(X['J'],X['lab']): pass
        for g in {q[0] for q in X['AP']}:                                                  # 보행 신호등: 횡단보도 양 끝
            pass
        for c,a,b,R_,sd in X['tac']:
            if near(*pos(c,np.array([a]),R_)[0,:2])>1100 or c.rank<3: continue
            p,i,q=side(c,b+.5,R_+sd*.55)
            if CB.contains(q) or F.contains(q): continue
            FUR.append(['ped',p[0],p[1],p[2]+.1,hd(-c.N[i]*-sd),0])
            for u in(a+.2,(a+b)/2,b-.2): 
                v,_,q=side(c,u,R_+sd*.95)
                if not F.contains(q) and not CB.contains(q) and near(v[0],v[1])<700: FUR.append(['bollard',v[0],v[1],v[2]+.05,0,0])
        for c in C:                                                                          # 속도 제한 등 작은 표지
            if c.rank<1.9 or c.near>1200 or c.ring: continue
            for sd in([1] if c.oneway else [1,-1]):
                for s in np.arange(70 if c.rank>=3 else 45,c.len-40,190.):
                    o=np.interp(s,c.S,c.R) if sd>0 else np.interp(s,c.S,c.L); p,i,q=side(c,s,o+sd*.6)
                    if c.J[i] or c.br[i] or CB.contains(q) or F.contains(q): continue
                    FUR.append(['sign',p[0],p[1],p[2]+.13,hd(c.T[i]*sd),r.randrange(4)])
        # 버스 정류장
        st0=[]
        for c in C:
            if c.rank<3.4 or c.rank>=5 or c.ring or c.urb.mean()<.3 or c.name=='한누리대로': continue
            for sd in([1] if c.oneway else [1,-1]):
                for e in getattr(c,'ends',[]):
                    i,sg,g,cw=e; s=c.S[i]+sg*46
                    if not cw or not 20<s<c.len-20 or sg*sd<0: continue
                    p,k,q=side(c,s,sd*0+(np.interp(s,c.S,c.R) if sd>0 else np.interp(s,c.S,c.L))+sd*2.3)
                    if c.J[max(0,k-12):k+13].any() or c.br[k] or CB.contains(q) or not X['_sm'].contains(q) or any(math.dist(p[:2],w[:2])<330 and w[3]==(c.name,sd) for w in st0): continue
                    st0.append((p[0],p[1],p[2],(c.name,sd))); FUR.append(['shelter',p[0],p[1],float(zS(p[None,:2])[0]),hd(-c.N[k]*-sd),0]); m=X['mark']; o=(np.interp(s,c.S,c.R) if sd>0 else np.interp(s,c.S,c.L))-sd*1.75
                    for u0,u1,w0,w1 in((-11,11,-1.3,-1.18),(-11,11,1.12,1.24),(-11,-10.88,-1.3,1.24),(10.88,11,-1.3,1.24)):
                        ss=np.unique(np.r_[s+u0,s+u1,c.Sk[(c.Sk>s+u0)&(c.Sk<s+u1)]]); a=pos(c,ss,o+w0); b=pos(c,ss,o+w1); a[:,2]+=.007; b[:,2]+=.007; m.quads(np.stack([a[:-1],b[:-1],b[1:],a[1:]],1),'r_blue')
        # 간선급행버스 정류장: 한누리대로 가운데
        for c in C:
            if c.name!='한누리대로' or not c.oneway: continue
            for sd,t0 in((0,-222.),(1,-322.)):
                s_,t_=to_st(c.X); i=int(np.abs(t_-t0).argmin())
                if abs(t_[i]-t0)>3 or np.hypot(*(c.X[i]-20))>900 or (c.T[i]@V>0)!=(sd==1): continue
                ed=c.g[i]+2*c.L[i]; p=pos(c,np.array([c.S[i]]),np.array([c.L[i]-ed/2]))[0]; FUR.append(['brt',p[0],p[1],p[2]+.15,hd(c.T[i]),round(float(ed),2)])
        for p0,d0 in(((545.,278.),(1.,.1)),((663.,305.),(-1.,-.1))):                        # 지하차도 북쪽 너머의 정류장 두 곳(위성사진 자리)
            q=[(float(np.linalg.norm(c.X-p0,axis=1).min()),c.i,c) for c in C if c.name=='한누리대로' and c.oneway and c.T[np.linalg.norm(c.X-p0,axis=1).argmin()]@np.array(d0)>.6]
            if not q: continue
            c=min(q,key=lambda v:v[:2])[2]; i=int(np.linalg.norm(c.X-p0,axis=1).argmin()); ed=c.g[i]+2*c.L[i]; log('정류장',p0,round(min(q)[0],1),'분리대 폭',round(float(ed),1))
            if ed<2.4 or ed>12 or c.J[max(0,i-13):i+14].any(): continue
            p=pos(c,np.array([c.S[i]]),np.array([c.L[i]-ed/2]))[0]; FUR.append(['brt',p[0],p[1],p[2]+.15,hd(c.T[i]),round(float(ed),2)])
        # 방음벽, 가드레일
        ab=[b for b in X['G']['bld'] if b['ty']=='apartments']; at_=cKDTree(np.array([q for b in ab for q in b['p']])); NB=[];GR=[]
        for c in C:
            if c.rank<3.4 or c.ring: continue
            for sd in([1] if c.oneway else [1,-1]):
                E=c.R+.9 if sd>0 else c.L-.9; P=at(c,E); d,_=at_.query(P); v=(at_.data[_]-c.X); left=(v*c.N).sum(1)*sd<0; ok=(d<48)&left&(~c.J)&c.gr&(c.rank>=4.6); ok=ok&~S.contains(CB,S.points(P)) if c.near<200 else ok
                for a,b in run(ok):
                    if (b-a)*DS>70: NB.append(np.c_[P[a:b+1],c.z[a:b+1]-.02,np.full(b-a+1,sd)])
                z=c.z; dzz=z-h(at(c,E+sd*3)); ok=((dzz>1.7)|((c.rank>=5)&(~c.urb)))&(~c.J)&c.gr&~S.contains(F,S.points(P)); ok&=~S.contains(CB,S.points(P))
                for a,b in run(ok):
                    if (b-a)*DS>14: GR.append(np.c_[P[a:b+1],c.z[a:b+1],np.full(b-a+1,sd)])
        X['NB']=NB; X['GR']=GR
        BR=[]
        for c in C:
            for a,b in run(c.br):
                if b-a<3: continue
                BR.append(dict(X=c.X[a:b+1],N=c.N[a:b+1],z=c.z[a:b+1],L=c.L[a:b+1],R=c.R[a:b+1],hg=c.hg[a:b+1],one=c.oneway,rank=c.rank,pair=bool(c.pair)))
        trees=np.array(trees); ok=np.ones(len(trees),bool)
        for k_,d_ in(('lamp',2.3),('signal',6.5),('guide',8.),('shelter',6.5),('sign',2.4),('ped',3.)):                     # 등, 신호등, 표지판, 정류장을 가리지 않게
            q=np.array([v[1:3] for v in FUR if v[0]==k_],float); ok&=cKDTree(q).query(trees[:,:2])[0]>d_
        trees=trees[ok]; X['BR']=BR; X['lamps']=np.array(lamps); X['trees']=trees; from collections import Counter; log('시설',Counter(q[0] for q in FUR),'가로수 자리',len(trees),'방음벽',len(NB),'가드레일',len(GR),'다리',len(BR)); return X
    def flows(X):
        """차가 다니는 길: (N,3) 점렬. 이어지는 길은 이름과 만나는 점으로 잇는다"""
        C,pos=X['C'],X['pos']; key=lambda p:(round(p[0],1),round(p[1],1)); by={}
        for c in C:
            if c.ring: continue
            by.setdefault(key(c.raw[0]),[]).append((c,1)); by.setdefault(key(c.raw[-1]),[]).append((c,-1))
        def lanes(c,d): q=[(lo,j) for j,(lo,_) in enumerate(c.lc) if c.oneway or lo*d>0]; return [j for _,j in sorted(q,key=lambda v:-v[0]*d)]              # 오른쪽 차로부터
        def line(c,d,k):
            l=lanes(c,d); 
            if not l: return None
            j=l[min(k,len(l)-1)]; s=np.linspace(0,c.len,max(2,int(c.len/3))); v=c.lcA[:,j].copy(); front=c.name=='시청대로' and c.oneway and c.jt.any() and c.lcA[c.jt][:,0].max()<4.; v=np.where(c.jt&(k==0),c.lcA[:,1],v) if front else v; o=np.interp(s,c.S,v)+(np.interp(s,c.S,c.shift) if hasattr(c,'shift') else 0)
            if c.oneway: o=np.maximum(o,np.minimum(np.interp(s,c.S,c.L)+1.7,np.interp(s,c.S,c.R)-1.6))
            if c.chk: o=np.clip(o,np.interp(s,c.S,c.L)+1.6,np.interp(s,c.S,c.R)-1.5)
            P=pos(c,s,o)
            if k==len(l)-1 and (c.und>-1e2).any():                               # 간선급행버스 차로는 지하차도로
                q=C[0].UP; U_=q['und']; v,w,_=q['proj'](P[:,:2]); on=np.interp(s,c.S,(c.und>-1e2).astype(float))>.5; sg=1 if np.median(w[on])>0 else -1; m=np.stack([np.interp(v,U_['u'],U_['M'][:,a]) for a in(0,1)],1)+np.stack([np.interp(v,U_['u'],U_['N'][:,a]) for a in(0,1)],1)*2.2*sg; P=np.where(on[:,None],np.c_[m,np.interp(v,U_['u'],U_['fl']+U_['tl']*2.2*sg/U_['hw'])],P)
            return P if d>0 else P[::-1]
        out=[];used=set(); r=random.Random(2)
        for c in C:
            if c.rank<1.9 or c.ring or c.len<120: continue
            for d in((1,) if c.oneway else (1,-1)):
                if (c.i,d) in used: continue
                ch=[(c,d)]; used.add((c.i,d))
                for fw in(True,False):
                    while True:
                        a,da=ch[-1] if fw else ch[0]; n=key(a.raw[-1 if (da>0)==fw else 0]); ta=(a.T[-1 if (da>0)==fw else 0])*da; best=None
                        for q,e in by.get(n,[]):
                            dq=e if fw else -e
                            if (q.i,dq) in used or q is a or (q.oneway and dq<0) or(q.name!=a.name) or not a.name: continue
                            tq=q.T[0 if e>0 else -1]*dq
                            if tq@ta>.4: best=(q,dq)
                        if best is None: break
                        used.add((best[0].i,best[1])); ch=ch+[best] if fw else [best]+ch
                n=max(len(lanes(q,dq)) for q,dq in ch); L=sum(q.len for q,_ in ch)
                if L<200: continue
                for k in range(n):
                    P=np.concatenate([v for v in(line(q,dq,k) for q,dq in ch) if v is not None]); k_=np.r_[True,np.linalg.norm(np.diff(P[:,:2],axis=0),axis=1)>.5]; P=P[k_]; l=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P[:,:2],axis=0),axis=1))]; m=int(l[-1]/3)+1; u=np.linspace(0,l[-1],m); P=np.stack([np.interp(u,l,P[:,j]) for j in range(3)],1); P=gs(P,min(3.2,m/9.)); out.append(dict(P=P,rank=ch[0][0].rank,name=c.name,k=k,n=n,near=float(X['near'](P[:,0],P[:,1]).min())))
        log('차로 흐름',len(out)); return out
    def plants(X):
        """분리대와 보도 화단의 낮은 생울타리·철쭉 자리: (x,y,z,방향,종류 0 생울타리 1 철쭉)"""
        zE,F,near=X['zE'],X['F'],X['near']; r=np.random.RandomState(9); tr=cKDTree(X['trees'][:,:2]); o=[]
        def row(ln,step,kind,z,cover=1.,seed=0):
            L=ln.length
            if L<step*1.5: return
            n=int(L//step); s=(np.arange(n)+.5)*L/n; p=S.get_coordinates(S.line_interpolate_point(ln,s)); q=S.get_coordinates(S.line_interpolate_point(ln,np.minimum(s+.3,L))); a=np.arctan2(*(q-p).T[::-1]); k=near(*p.T)<1700
            if cover<1: k&=(np.sin(s/17.+seed)+np.sin(s/6.3+seed*2))>1-2*cover
            if kind==0 and cover<1: k&=tr.query(p)[0]>.95
            p,a=p[k],a[k]; o.append(np.c_[p,zE(p)+z,a,np.full(len(p),kind)]) if len(p) else None
        for i,p in enumerate(plist(X['M'])):
            w=2*p.area/max(p.length,1e-6)
            if w<1.25: continue
            if w<2.1: 
                g=p.buffer(-w/2+.10); [row(S.LineString(S.get_coordinates(q.exterior)[:max(3,len(q.exterior.coords)//2)]),1.2,0,.10) for q in plist(g)]
            else:
                [row(q.exterior,1.2,0,.10) for q in plist(p.buffer(-.62))]
                if w>2.5: [row(q.exterior,1.05,1,.10,.75,i) for q in plist(p.buffer(-min(1.35,w/2-.12)))]
        ln=F.buffer(.92,quad_segs=8).boundary.intersection(X['PL'].difference(X['RV'].buffer(2)).buffer(-.25)); ln=lines(S.line_merge(S.MultiLineString(lines(ln))))
        for i,q in enumerate(ln): row(q,1.2,0,.10,.62,i)
        if X['slope']: q=np.array(X['slope']); o.append(np.c_[q,0*q[:,0],0*q[:,0]+1])
        X['hed']=np.concatenate(o).astype('f4'); log('생울타리',len(X['hed'])); return X
    def foots(X):
        """사람이 건너는 다리: 이응다리와 육교"""
        h=X['h']; o=[]
        for w in X['G']['ways']:
            if not w['bridge'] or w['cls'] not in('pedestrian','footway'): continue
            P=np.array(w['p']); l=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]; n=max(3,int(l[-1]/4)+1); u=np.linspace(0,l[-1],n); P=gs(np.stack([np.interp(u,l,P[:,j]) for j in(0,1)],1),min(2.2,n/9.)); z=h(P); a,b=max(z[0],-15.)+.4,max(z[-1],-15.)+.4; big=w['cls']=='pedestrian'; top=(-9.5 if w['layer']==0 else -4.5) if big else max(a,b,z.max()+5.8 if z.max()>-15 else -12); g=.05 if big else .10; Z=np.minimum(np.minimum(a+u*g,b+(u[-1]-u)*g),max(top,a,b)); Z=gs(np.maximum(Z,a+(b-a)*u/u[-1]),min(3.,n/9.)); o.append(dict(X=P,z=Z,hg=z,w=7. if big else 3.,big=big))
        X['foot']=o; return X
    def parks(X):
        """길가에 세운 차와 빨간불에 선 차 자리: (x,y,z,방향,종류 0 주차 1 신호 대기, 이름)"""
        C,pos=X['C'],X['pos']; r=random.Random(21); o=[]; hd=lambda v:math.atan2(v[1],v[0])
        for c in C:
            if not 1.4<=c.rank<3 or c.near>620 or c.ring or c.len<90: continue
            st_=[c.S[int(np.clip(k,0,c.n-1))] for k in np.flatnonzero(c.J)]; st_=np.array(st_) if st_ else np.array([-99.]); cw=[(a+b)/2 for i,a,b in X.get('cwp',[]) if i==c.i]
            for sd in(1,-1):
                s=12.; run_=0
                while s<c.len-12:
                    if run_<=0: s+=r.uniform(8,60); run_=r.randint(2,7)
                    run_-=1; s+=r.uniform(5.7,6.6)
                    if s>c.len-12 or np.abs(st_-s).min()<11 or any(abs(s-q)<10 for q in cw): continue
                    i=int(np.searchsorted(c.S,s)); 
                    if c.br[i] or not c.gr[i]: continue
                    p=pos(c,np.array([s]),np.array([sd*(c.R[i]-1.12)]))[0]
                    if not c.reg.contains(Point(p[:2])): continue
                    o.append((*p,hd(c.T[i]*sd)+r.uniform(-.02,.02),0,c.name or str(c.i)))
        for c,e,dr,s,ln_ in X['AR']:
            if not 1.4<=c.rank<3 or c.near>900: continue
            if max(q.rank for q in C if (q.jc==e[2]).any())<3.4: continue
            for lo in ln_:
                for k in range(r.choice([0,1,1,2,3])):
                    q=s-dr*(3.4+k*6.3+r.uniform(0,.5))
                    if 4<q<c.len-4: p=pos(c,np.array([q]),np.array([lo]))[0]; o.append((*p,hd(c.T[int(np.searchsorted(c.S,q))]*dr),1,c.name or str(c.i)))
        X['park']=o; log('세운 차',len(o)); return X
    def pines(X):
        """덮인 자리 잔디섬의 소나무(입구 바로 뒤에 모이고 끝으로 갈수록 성기다): (x,y,z,크기)"""
        q=X['C'][0].UP; r=random.Random(77); o=[]
        for a,b in((q['sP'],q['sA']),(q['nP'],q['nA'])):
            is_=[p for p in plist(X['M']) if p.intersects(LineString([np.array([np.interp(v,q['l'],q['m'][:,j]) for j in(0,1)]) for v in np.linspace(a,b,30)]))]; g=S.union_all(is_).buffer(-1.5); S.prepare(g)
            for _ in range(900):
                f=r.random()**1.7; v=a+(b-a)*f; w=r.uniform(-5,5); i=int(np.searchsorted(q['l'],v)); p=q['m'][min(i,len(q['l'])-1)]+q['n'][min(i,len(q['l'])-1)]*w
                if len(o)>200 or not g.contains(Point(p)) or any(math.dist(p,t[:2])<(3.3 if f<.35 else 5.5) for t in o): continue
                o.append((float(p[0]),float(p[1]),float(X['zE'](p[None])[0])+.12,r.uniform(.85,1.12)*(1.-.25*f)))
        log('소나무',len(o)); return np.array(o)
    def main3(src='src.json',hg='hg.npz',dst='geo.npz'):
        import pickle
        X=build2(main(src,hg)); C_=X['C']; X['_side']=S.union_all([X['WK'],X['SS'],X['PL']]).buffer(.3); S.prepare(X['_side']); X['_pl']=X['PL'].buffer(-.2); S.prepare(X['_pl']); X['_sm']=X['SM']; S.prepare(X['_sm'])
        marks(X); furn(X); plants(X); foots(X); parks(X); fl=flows(X); o=X['road'].out(); m=X['mark'].out(); la=X['lamps']; log('면',len(o['n']),len(m['n']),'점',len(o['V']))
        # 가로등 빛웅덩이(점마다)
        def pool(V):
            t=cKDTree(np.c_[la[:,0]+np.cos(la[:,3])*1.9,la[:,1]+np.sin(la[:,3])*1.9]); d,i=t.query(V[:,:2],k=5,distance_upper_bound=42,workers=8); ok=np.isfinite(d); i=np.where(ok,i,0); H_=np.where(la[i,4]>0,9.4,6.4); dz=np.abs(V[:,2:3]-la[i,2]); I=np.where(ok&(dz<7),(1+(d/H_)**2)**-2.4*np.where(la[i,4]>0,1.,.8),0); return I.sum(1).astype('f4')
        plat=[]                                                               # 버스 정류장 자리는 분리대 다각형에서 뺀다(나무가 지붕을 뚫지 않게)
        for q in X['FUR']:
            if q[0]=='brt': a=np.array([math.cos(q[4]),math.sin(q[4])]); b=np.array([-a[1],a[0]]); c=np.array(q[1:3],float); plat.append(Polygon([c+a*u*25+b*v*5 for u,v in((1,1),(1,-1),(-1,-1),(-1,1))]))
        med=[S.get_coordinates(p.exterior) for p in plist(X['M'].difference(S.union_all(plat)) if plat else X['M']) if p.area>12]
        tmp=os.path.dirname(os.path.abspath(dst))+'/wip_road.npz'; np.savez(tmp,mats=np.array(MATS),**{'r_'+k:v for k,v in o.items()},r_pool=pool(o['V']),**{'m_'+k:v for k,v in m.items()},m_pool=pool(m['V']),trees=X['trees'],lamps=la,hed=X['hed'])
        NBc=[p.tolist() for p in X['NB']]; pine=pines(X); pickle.dump(dict(under=C_[0].UP['und'],pine=pine,fur=X['FUR'],nb=X['NB'],gr=X['GR'],br=X['BR'],wall=X['wall'],foot=X['foot'],park=X['park'],flows=fl,med=med,pl=[S.get_coordinates(p.exterior) for p in plist(X['PL']) if p.area>6]),open(tmp+'.pkl','wb')); os.replace(tmp+'.pkl',dst.replace('.npz','.pkl')); os.replace(tmp,dst); log('저장',dst)
        # 다른 팀이 쓸 마스크(D.mask 와 같은 모양): 255 차도, 180 보도, 90 비탈
        from PIL import Image,ImageDraw
        im=Image.new('L',(2400,2400)); d=ImageDraw.Draw(im); px=lambda c:[((x+2400)/2,(y+2400)/2) for x,y in c]
        for g,v in((X['ALL'].buffer(2.),90),(X['ALL'],180),(X['M'],120),(X['PL'],140),(F_:=X['F'],255)):
            for p in plist(g):
                if len(p.interiors) and v!=255: 
                    t=Image.new('L',im.size); q=ImageDraw.Draw(t); q.polygon(px(p.exterior.coords),fill=255); [q.polygon(px(i.coords),fill=0) for i in p.interiors]; im.paste(v,None,t); continue
                if v==255:
                    t=Image.new('L',im.size); q=ImageDraw.Draw(t); q.polygon(px(p.exterior.coords),fill=255); [q.polygon(px(i.coords),fill=0) for i in p.interiors]; im.paste(v,None,t)
                else: d.polygon(px(p.exterior.coords),fill=v)
        pm_=Image.new('L',(2400,2400)); [ImageDraw.Draw(pm_).polygon(px(p.exterior.coords),fill=255) for p in C_[0].PIT.geoms]; im.paste(255,None,pm_); im.save(tmp+'.png'); os.replace(tmp+'.png',dst.replace('.npz','_mask.png')); m_=np.asarray(im); j,i=np.nonzero(m_>=90); q=np.c_[i*2.-2399,j*2.-2399]; zz=np.full(m_.shape,np.nan,'f4'); on=m_[j,i]>=250; zz[j,i]=np.where(on,X['zF'](q),X['zS'](q)); zz[m_==90]-=.1; q_=C_[0].UP; j,i=np.nonzero(np.asarray(pm_)>0); v,_,_=q_['proj'](np.c_[i*2.-2399,j*2.-2399]); zz[j,i]=np.interp(v,q_['und']['u'],q_['und']['fl']); np.save(tmp+'.npy',zz); os.replace(tmp+'.npy',dst.replace('.npz','_z.npy')); log('끝')
    main3(CACHE+f'src_{VER}.json',CACHE+f'hg_{VER}.npz',CACHE+f'geo_{VER}.npz'); sys.exit()
from lib import *
import time,pickle,facade as K
from facade import _vm
# ================================================================ 재질
def attr(N,n): return N.n('ShaderNodeAttribute',{'attribute_name':n})
def glow(N,p,c,k=1.):
    """가로등 빛웅덩이: 점마다 적어 둔 세기(pool) x 바탕색. 조명 그룹 city 라 낮에는 보이지 않는다"""
    N.t.links.new(_vm(N,'MULTIPLY',c,(1.,.92,.80)),p.inputs['Emission Color']); N.t.links.new(N.math('MULTIPLY',attr(N,'pool').outputs['Fac'],PK*k),p.inputs['Emission Strength'])
PK=.75
def tx(N,t,s,vec=None,rot=0.,suf='diff',cs='sRGB'):
    w=vec or N.n('ShaderNodeNewGeometry').outputs['Position']; x=N.n('ShaderNodeTexImage',Vector=N.n('ShaderNodeMapping',Vector=w,Scale=(1/s,)*3,Rotation=(0,0,rot)).outputs[0]); x.image=bpy.data.images.load(f'{ROOT}/assets/ph/tex/{t}_{suf}.jpg',check_existing=True); x.image.colorspace_settings.name=cs; return x.outputs[0]
def lum(N,c,lo=.6,hi=1.4,a=0.,b=1.): return N.n('ShaderNodeMapRange',Value=N.n('ShaderNodeSeparateColor',i0=c).outputs[1],**{'From Min':a,'From Max':b,'To Min':lo,'To Max':hi}).outputs[0]
MED=dict(asphalt_02=.095,concrete_floor_02=.141,concrete_wall_008=.238)
def tn(N,t,s,amp,rot=0.):
    """실사 결의 밝기 변화만: 가운데 값이 1"""
    m=MED[t]; return N.n('ShaderNodeMapRange',Value=N.n('ShaderNodeSeparateColor',i0=tx(N,t,s,rot=rot)).outputs[1],**{'From Min':0.,'From Max':2.5*m,'To Min':1-amp,'To Max':1+1.5*amp}).outputs[0]
def asphalt(name,col,lane=True,dark=1.):
    m=mat(name,col,.86,spec=.28); N,p=nt(m); w=N.n('ShaderNodeNewGeometry').outputs['Position']; g=N.math('MAXIMUM',tn(N,'asphalt_02',2.6,.42),.76); g2=tn(N,'asphalt_02',7.3,.07,.7)
    a=N.ramp(N.noise(w,.021,4.,.6),[(.30,.86),(.5,1.),(.72,1.15)]); b=N.ramp(N.noise(w,.22,5.,.62),[(.28,.88),(.52,1.),(.75,1.10)]); k=N.math('MULTIPLY',N.math('MULTIPLY',g,g2),N.math('MULTIPLY',a,b)); r=.86
    if lane:
        u=N.n('ShaderNodeSeparateXYZ',i0=N.n('ShaderNodeUVMap',{'uv_map':'lane'}).outputs[0]); v=N.n('ShaderNodeSeparateXYZ',i0=N.n('ShaderNodeUVMap',{'uv_map':'UVMap'}).outputs[0]).outputs[1]; ax=N.math('ABSOLUTE',u.outputs[0]); G=lambda c,s:N.math('EXPONENT',N.math('MULTIPLY',N.math('POWER',N.math('DIVIDE',N.math('SUBTRACT',ax,c),s),2.),-1.))
        n1=N.n('ShaderNodeTexNoise',{'noise_dimensions':'2D'},Vector=N.n('ShaderNodeCombineXYZ',i0=N.math('MULTIPLY',u.outputs[0],.6),i1=N.math('MULTIPLY',v,.035)).outputs[0],Scale=1.,Detail=3.).outputs[0]; oil=N.math('MULTIPLY',G(0.,.42),N.math('MULTIPLY',n1,.42)); wh=N.math('MULTIPLY',G(.88,.30),N.math('MULTIPLY',N.math('SUBTRACT',1.05,n1),.30))
        wn=N.n('ShaderNodeTexWhiteNoise',{'noise_dimensions':'2D'},Vector=N.n('ShaderNodeCombineXYZ',i0=N.math('MULTIPLY',u.outputs[1],91.),i1=N.math('FLOOR',N.math('ADD',N.math('DIVIDE',v,87.),N.math('MULTIPLY',u.outputs[1],7.)))).outputs[0]).outputs[0]
        k=N.math('MULTIPLY',k,N.math('MULTIPLY',N.math('ADD',N.math('SUBTRACT',1.,oil),wh),N.math('ADD',.90,N.math('MULTIPLY',wn,.20)))); N.t.links.new(N.math('SUBTRACT',.88,N.math('MULTIPLY',wh,.7)),p.inputs['Roughness'])
    else: N.t.links.new(N.math('MULTIPLY',N.math('ADD',.9,N.math('MULTIPLY',N.noise(w,.5,3.),.0)),1.),p.inputs['Roughness'])
    h=hexc(col); c=_vm(N,'SCALE',N.mix(N.noise(w,.07,3.),(h[0]*1.04,h[1],h[2]*.95,1),(h[0]*.97,h[1]*1.,h[2]*1.05,1)),sc=N.math('MULTIPLY',k,dark)); N.t.links.new(c,p.inputs['Base Color']); glow(N,p,c)
    N.t.links.new(N.n('ShaderNodeBump',Strength=.35,Distance=.006,Height=N.n('ShaderNodeSeparateColor',i0=tx(N,'asphalt_02',2.6,suf='nor',cs='Non-Color')).outputs[1]).outputs[0],p.inputs['Normal']); return m
def paint(name,col,wear=.5):
    """도막 표시: 닳아서 아스팔트가 비친다"""
    m=mat(name,col,.62,spec=.35); N,p=nt(m); w=N.n('ShaderNodeNewGeometry').outputs['Position']; g=lum(N,tx(N,'asphalt_02',2.6),0.,1.,.05,.20); a=N.noise(w,.35,4.,.65); f=N.ramp(N.math('ADD',N.math('MULTIPLY',g,.45),N.math('MULTIPLY',a,.62)),[(.36-.10*(1-wear),0.),(.62,1.)]); f=N.math('MAXIMUM',f,1-wear); h=hexc(col); c=N.mix(f,(.115,.112,.107,1),N.mix(N.noise(w,.9,4.),(h[0]*.80,h[1]*.79,h[2]*.76,1),h)); N.t.links.new(c,p.inputs['Base Color']); glow(N,p,c,1.1); return m
def ground(name,stops,s=2.4,mix=None,rough=.95):
    """풀과 흙: 실사 결의 밝기에 우리 색표를 입힌다"""
    m=mat(name,'#5d6a3a',rough,spec=.15); N,p=nt(m); w=N.n('ShaderNodeNewGeometry').outputs['Position']; g=N.n('ShaderNodeSeparateColor',i0=N.mix(N.ramp(N.noise(w,.4,4),[(.4,0.),(.6,1.)]),tx(N,'leafy_grass',s),tx(N,'leafy_grass',s*1.7,rot=.6))).outputs[1]; t=N.math('ADD',N.math('MULTIPLY',g,1.5),N.math('MULTIPLY',N.math('SUBTRACT',N.noise(w,.7,5.,.65),.5),.9)); c=N.ramp(t,stops)
    if mix: 
        so=tx(N,'forest_ground_06',2.2); so=N.n('ShaderNodeHueSaturation',Saturation=.6,Value=mix[2],Color=so).outputs[0]; e=N.n('ShaderNodeSeparateXYZ',i0=N.n('ShaderNodeUVMap',{'uv_map':'UVMap'}).outputs[0]).outputs[0]; f=N.ramp(N.math('ADD',N.math('MULTIPLY',N.noise(w,.55,5.,.68),mix[1]),N.math('MULTIPLY',N.math('SUBTRACT',mix[0],e),.45)) if mix[0] else N.noise(w,.55,5.,.68),[(.50,0.),(.60,1.)]); c=N.mix(f,c,so)
    c=_vm(N,'SCALE',c,sc=N.ramp(N.noise(w,.10,5.,.6),[(.3,.84),(.7,1.12)])); N.t.links.new(c,p.inputs['Base Color']); glow(N,p,c,.9); N.t.links.new(N.n('ShaderNodeBump',Strength=.6,Distance=.03,Height=g).outputs[0],p.inputs['Normal']); return m
def mats():
    K.mats(); 
    if 'asphalt_sur' in M:
        try: M['asphalt_sur'].name; return
        except ReferenceError:
            for q in[q for q in M if q[:2]=='r_' or q.startswith('asphalt_')]: del M[q]
    asphalt('asphalt_sur','#5b5a57'); asphalt('asphalt_jn','#585754',False); asphalt('asphalt_br','#5f5e5b')
    paint('r_white','#e4e3dc',.5); paint('r_yellow','#d79a1c',.55); paint('r_blue','#2f62ad',.5); paint('r_red','#a34a38',.5)
    # 때운 자국: 조각마다 짙거나 옅다
    m=asphalt('r_patch','#565552',False); N,p=nt(m); r=N.n('ShaderNodeNewGeometry').outputs['Random Per Island']; o=p.inputs['Base Color'].links[0].from_socket; c=_vm(N,'SCALE',o,sc=N.ramp(r,[(0.,.52),(.45,.78),(.62,1.12),(1.,1.35)])); N.t.links.new(c,p.inputs['Base Color']); N.t.links.new(_vm(N,'MULTIPLY',c,(1.,.92,.80)),p.inputs['Emission Color'])
    m=mat('r_seal','#1b1b1a',.55,spec=.4)
    # 측구 콘크리트, 경계석(1 m 마다 줄눈)
    for nm_,col,jw,L_ in(('r_gutter','#aaa79f',.012,6.),('r_kerb','#bdb9b1',.008,1.),('r_conc','#a9a69e',.0,1.)):
        m=mat(nm_,col,.8,spec=.3); N,p=nt(m); w=N.n('ShaderNodeNewGeometry').outputs['Position']; g=tn(N,'concrete_floor_02',3.1,.22); d=N.ramp(N.noise(w,.45,6.,.68),[(.30,.66),(.5,.95),(.7,1.08)]); k=N.math('MULTIPLY',g,d)
        if jw: v=N.n('ShaderNodeSeparateXYZ',i0=N.n('ShaderNodeUVMap',{'uv_map':'UVMap'}).outputs[0]).outputs[1]; f=N.math('FRACT',N.math('DIVIDE',v,L_)); k=N.math('MULTIPLY',k,N.math('SUBTRACT',1.,N.math('MULTIPLY',N.math('LESS_THAN',f,jw/L_),.62))); q=N.n('ShaderNodeTexWhiteNoise',{'noise_dimensions':'1D'},W=N.math('FLOOR',N.math('DIVIDE',v,L_))).outputs[0]; k=N.math('MULTIPLY',k,N.math('ADD',.93,N.math('MULTIPLY',q,.14)))
        c=_vm(N,'SCALE',N.n('ShaderNodeRGB').outputs[0],sc=k); N.t.nodes[-1].inputs[0].links[0].from_node.outputs[0].default_value=hexc(col); N.t.links.new(c,p.inputs['Base Color']); glow(N,p,c)
    # 보도블록: 20x10 cm, 장마다 색이 다르다. 자전거길은 붉은 투수 포장
    m=mat('r_walk','#a39d92',.85,spec=.25); N,p=nt(m); w=N.n('ShaderNodeNewGeometry').outputs['Position']; mp=N.n('ShaderNodeMapping',Vector=w,Rotation=(0,0,-ANG)).outputs[0]; br=N.n('ShaderNodeTexBrick',{'offset':.5},Vector=mp,Color1=(0,0,0,1),Color2=(1,1,1,1),Mortar=(.5,.5,.5,1),Scale=1.,**{'Mortar Size':.0035,'Brick Width':.2,'Row Height':.1,'Bias':0.}); t=N.n('ShaderNodeSeparateColor',i0=br.outputs[0]).outputs[0]; c=N.ramp(t,[(0.,'#8b857b'),(.35,'#979188'),(.75,'#a09a8f'),(.92,'#8a8177'),(1.,'#7f776d')]); c=N.mix(br.outputs[1],c,hexc('#5f5a52')); c=_vm(N,'SCALE',c,sc=N.math('MULTIPLY',N.ramp(N.noise(w,.33,6.,.64),[(.30,.76),(.5,.97),(.72,1.07)]),tn(N,'concrete_floor_02',2.3,.12))); N.t.links.new(c,p.inputs['Base Color']); glow(N,p,c)
    m=mat('r_bike','#8a6253',.9,spec=.2); N,p=nt(m); w=N.n('ShaderNodeNewGeometry').outputs['Position']; c=_vm(N,'SCALE',N.mix(N.noise(w,.16,4.),hexc('#69493c'),hexc('#7b5a4b')),sc=N.math('MULTIPLY',tn(N,'asphalt_02',2.1,.4),N.ramp(N.noise(w,.5,5.,.65),[(.3,.82),(.7,1.08)]))); N.t.links.new(c,p.inputs['Base Color']); glow(N,p,c)
    G=[(.12,'#2c2f18'),(.42,'#484a27'),(.70,'#615c36'),(.92,'#7f7450')]; ground('r_plant',G,mix=(0,1.,1.25)); ground('r_med',G,mix=(0,1.,1.25)); ground('r_verge',G,2.9,mix=(.75,1.,1.35)); M['r_slope']=M['sl_ground'] if 'sl_ground' in M else M['r_verge']                       # 비탈은 땅 부품의 재질을 그대로 써서 이음매가 없다
    m=mat('r_tactile','#c79a34',.75); N,p=nt(m); w=N.n('ShaderNodeNewGeometry').outputs['Position']; c=_vm(N,'SCALE',N.mix(N.noise(w,.8,4.),hexc('#b88c30'),hexc('#cfa648')),sc=N.ramp(N.noise(w,3.,4.),[(.3,.8),(.7,1.08)])); N.t.links.new(c,p.inputs['Base Color']); glow(N,p,c)
    m=mat('r_grate','#3b3c3d',.5,.6); N,p=nt(m); q=N.n('ShaderNodeSeparateXYZ',i0=N.n('ShaderNodeUVMap',{'uv_map':'UVMap'}).outputs[0]); f=N.math('GREATER_THAN',N.math('FRACT',N.math('MULTIPLY',q.outputs[1],7.)),.45); N.t.links.new(N.mix(f,hexc('#4a4a48'),hexc('#0a0a0a')),p.inputs['Base Color'])
    m=mat('r_manhole','#4c4a47',.5,.5); N,p=nt(m); q=N.n('ShaderNodeUVMap',{'uv_map':'UVMap'}).outputs[0]; l=N.n('ShaderNodeVectorMath',{'operation':'LENGTH'},i0=q).outputs['Value']; ch=N.n('ShaderNodeTexChecker',Vector=q,Scale=9.).outputs[1]; e=N.math('GREATER_THAN',l,.86); N.t.links.new(N.mix(e,N.mix(ch,hexc('#4d4b48'),hexc('#35342f')),hexc('#77736b')),p.inputs['Base Color'])
    m=mat('r_wall','#a19e96',.85); N,p=nt(m); w=N.n('ShaderNodeNewGeometry').outputs['Position']; o=N.n('ShaderNodeSeparateXYZ',i0=w); uv=N.n('ShaderNodeSeparateXYZ',i0=N.n('ShaderNodeUVMap',{'uv_map':'UVMap'}).outputs[0]); j=N.math('MAXIMUM',N.math('LESS_THAN',N.math('FRACT',N.math('DIVIDE',uv.outputs[1],2.)),.012),N.math('LESS_THAN',N.math('FRACT',N.math('DIVIDE',o.outputs[2],1.5)),.014)); st_=N.noise(N.n('ShaderNodeMapping',Vector=w,Scale=(1.1,1.1,.12)).outputs[0],1.,5.,.65); c=_vm(N,'SCALE',N.mix(j,hexc('#a6a39b'),hexc('#55524c')),sc=N.ramp(st_,[(.32,.62),(.52,.95),(.7,1.06)])); N.t.links.new(c,p.inputs['Base Color']); glow(N,p,c,.8)
    m=mat('r_under','#d3d0c7',.8); N,p=nt(m); w=N.n('ShaderNodeNewGeometry').outputs['Position']; uv=N.n('ShaderNodeSeparateXYZ',i0=N.n('ShaderNodeUVMap',{'uv_map':'UVMap'}).outputs[0]); j=N.math('LESS_THAN',N.math('FRACT',N.math('DIVIDE',uv.outputs[1],6.)),.006); st_=N.noise(N.n('ShaderNodeMapping',Vector=w,Scale=(1.6,1.6,.10)).outputs[0],1.,6.,.66)      # 지하차도 옹벽: 밝은 콘크리트, 6 m 마다 이음, 빗물 자국은 위에서 아래로
    k=N.ramp(st_,[(.30,.70),(.48,.95),(.7,1.05)]); k=N.math('MULTIPLY',k,tn(N,'concrete_wall_008',3.7,.28)); c=_vm(N,'SCALE',N.mix(j,hexc('#d6d3ca'),hexc('#6d6a62')),sc=k); N.t.links.new(c,p.inputs['Base Color']); glow(N,p,c,.5)
    pbridge=mat('r_deck','#b0ada5',.8); N,p=nt(pbridge); w=N.n('ShaderNodeNewGeometry').outputs['Position']; st_=N.noise(N.n('ShaderNodeMapping',Vector=w,Scale=(.8,.8,.10)).outputs[0],1.,5.,.65); c=_vm(N,'SCALE',N.n('ShaderNodeRGB').outputs[0],sc=N.math('MULTIPLY',N.ramp(st_,[(.30,.66),(.5,.95),(.7,1.06)]),tn(N,'concrete_wall_008',4.1,.5))); [setattr(q.outputs[0],'default_value',hexc('#b3b0a7')) for q in N.t.nodes if q.type=='RGB']; N.t.links.new(c,p.inputs['Base Color'])
    K.metal('r_pole','#4b4e50',.42,.5,jit=.05,streak=.06); K.metal('r_galv','#9b9ea0',.45,.7,jit=.06,streak=.12); K.metal('r_rail','#a9adaf',.38,.75,jit=.04,streak=.1); mat('r_blk','#17191b',.45,.2); mat('r_hous','#2a2d2f',.5,.1); mat('r_yel','#d2a01e',.5); mat('r_signw','#e6e6e2',.4)
    for n_,c_,e in(('r_lr','#ff2a14',14.),('r_lg','#19ffb0',12.),('r_ly','#ffb020',10.),('r_led','#ffe3bd',42.),('r_lamp2','#ffe9cf',7.)): m=mat(n_,c_,.4,emit=e); m.cycles.emission_sampling='NONE'
    mat('r_loff','#2b1512',.35); mat('r_loffg','#10211c',.35); mat('r_loffy','#2a2110',.35)
    K.metal('r_nb','#66757a',.5,.4,jit=.05,streak=.12)
    m=bpy.data.materials.new('r_pmma'); M['r_pmma']=m; m.use_nodes=True; T=m.node_tree; T.nodes.clear(); N=NT(T); f=N.math('ADD',.07,N.math('MULTIPLY',N.math('POWER',N.n('ShaderNodeLayerWeight',Blend=.5).outputs['Facing'],4.),.8)); N.n('ShaderNodeOutputMaterial',Surface=N.n('ShaderNodeMixShader',i0=f,i1=N.n('ShaderNodeBsdfTransparent',Color=(.72,.80,.80,1)).outputs[0],i2=N.n('ShaderNodeBsdfGlossy',Color=(.9,.95,1,1),Roughness=.06).outputs[0]).outputs[0])
    m=mat('r_leaf','#3f4a22',.7,spec=.3); N,p=nt(m); w=N.n('ShaderNodeNewGeometry').outputs['Position']; N.t.links.new(_vm(N,'SCALE',N.ramp(N.noise(w,5.5,4.,.75),[(.28,'#171d0c'),(.5,'#39431d'),(.72,'#5b6330')]),sc=N.ramp(N.noise(w,.12,3.),[(.3,.8),(.7,1.15)])),p.inputs['Base Color']); N.t.links.new(N.n('ShaderNodeBump',Strength=1.,Distance=.12,Height=N.noise(w,8.,4.,.75)).outputs[0],p.inputs['Normal'])
# ================================================================ 메시
def mesh(name,V,L,n,mi,mats_,uv=None,u2=None,pool=None,smooth=True):
    me=bpy.data.meshes.new(name); me.vertices.add(len(V)); me.vertices.foreach_set('co',np.asarray(V,'f4').ravel()); me.loops.add(len(L)); me.loops.foreach_set('vertex_index',np.asarray(L,'i4')); me.polygons.add(len(n)); st_=np.r_[0,np.cumsum(n.astype('i4'))[:-1]]; me.polygons.foreach_set('loop_start',st_.astype('i4')); u,inv=np.unique(mi,return_inverse=True)
    for q in u: me.materials.append(M[mats_[q]] if mats_ is not None else M[q])
    me.polygons.foreach_set('material_index',inv.astype('i4')); me.polygons.foreach_set('use_smooth',np.broadcast_to(smooth,len(n)).astype(bool).copy())
    if uv is not None: me.uv_layers.new(name='UVMap').data.foreach_set('uv',uv.astype('f4').ravel())
    if u2 is not None: me.uv_layers.new(name='lane').data.foreach_set('uv',u2.astype('f4').ravel())
    if pool is not None: me.attributes.new('pool','FLOAT','POINT').data.foreach_set('value',pool.astype('f4'))
    me.update(calc_edges=True); return me
def coll():
    c=bpy.data.collections.get('T_road') or bpy.data.collections.new('T_road')
    if c.name not in bpy.context.scene.collection.children: bpy.context.scene.collection.children.link(c)
    return c
def obj(name,me,lg='city'): o=bpy.data.objects.new(name,me); coll().objects.link(o); o['b']='sroad'; o['k']='road'; o['f']=0; o['u']=1.; o['lg']=lg; return o
class Bag:
    """네모 모으기(재질 이름마다)"""
    def __init__(s): s.P=[];s.m=[];s.U=[]
    def q(s,P,m,uv=None): P=np.asarray(P,float).reshape(-1,4,3); s.P.append(P); s.m+=[m]*len(P); s.U.append(np.zeros((len(P),4,2)) if uv is None else np.asarray(uv,float).reshape(-1,4,2))
    def box(s,c,hd,d,m):
        """c (n,3) 가운데, hd 방향각, d (길이,폭,높이)"""
        c=np.atleast_2d(np.asarray(c,float)); n=len(c); hd=np.broadcast_to(hd,n); d=np.broadcast_to(np.asarray(d,float),(n,3))/2; a=np.stack([np.cos(hd),np.sin(hd),0*hd],1); b=np.stack([-np.sin(hd),np.cos(hd),0*hd],1); z=np.array([0,0,1.]); p=lambda i,j,k:c+a*(d[:,:1]*i)+b*(d[:,1:2]*j)+z*(d[:,2:]*k); F=[((-1,-1,1),(1,-1,1),(1,1,1),(-1,1,1)),((-1,1,-1),(1,1,-1),(1,-1,-1),(-1,-1,-1)),((-1,-1,-1),(1,-1,-1),(1,-1,1),(-1,-1,1)),((1,-1,-1),(1,1,-1),(1,1,1),(1,-1,1)),((1,1,-1),(-1,1,-1),(-1,1,1),(1,1,1)),((-1,1,-1),(-1,-1,-1),(-1,-1,1),(-1,1,1))]
        for f in F: s.q(np.stack([p(*v) for v in f],1),m)
    def strip(s,A_,B_,m,uv=False): A_,B_=np.asarray(A_),np.asarray(B_); l=np.r_[0,np.cumsum(np.linalg.norm(np.diff(A_,axis=0),axis=1))]; w=np.linalg.norm(A_-B_,axis=1); s.q(np.stack([A_[:-1],A_[1:],B_[1:],B_[:-1]],1),m,np.stack([np.c_[0*l,l][:-1],np.c_[0*l,l][1:],np.c_[w,l][1:],np.c_[w,l][:-1]],1))
    def obj(s,name,smooth=False,lg='city'):
        if not s.P: return None
        P=np.concatenate(s.P); u,mi=np.unique(np.array(s.m),return_inverse=True); return obj(name,mesh(name,P.reshape(-1,3),np.arange(len(P)*4),np.full(len(P),4),mi,list(u),np.concatenate(s.U),None,None,smooth),lg)
# ================================================================ 시설물
def cylx(k,a,b,r0,r1,m,n=10): a,b=Vector(a),Vector(b); k.cyl(a,r0,(b-a).length,M[m],n,r1,axis=(b-a))
def m_lamp(big):
    def f(k):
        if big:
            k.b(-.21,.21,-.21,.21,-.1,.06,'r_conc'); k.lathe((0,0,.06),[(.135,0),(.135,.42),(.105,.46),(.095,1.2),(.058,8.7),(.0,8.72)],M['r_pole'],12); k.cb(.10,.125,-.05,.05,.62,.98,'r_galv',.004)
            pts=[(0,8.45),(.35,8.95),(.9,9.17),(1.75,9.25)]; [cylx(k,(p[0],0,p[1]),(q[0],0,q[1]),.045,.036,'r_pole',8) for p,q in zip(pts,pts[1:])]
            k.cb(1.62,2.42,-.15,.15,9.205,9.29,'r_pole',.02); k.b(1.7,2.36,-.11,.11,9.29,9.325,'r_pole'); k.quad([(1.72,-.115,9.203),(1.72,.115,9.203),(2.32,.115,9.203),(2.32,-.115,9.203)],'r_led')
        else:
            k.b(-.16,.16,-.16,.16,-.1,.05,'r_conc'); k.lathe((0,0,.05),[(.09,0),(.09,.35),(.07,.4),(.045,5.9),(0,5.92)],M['r_pole'],10); cylx(k,(0,0,5.75),(.85,0,5.98),.03,.026,'r_pole',8); k.cb(.75,1.3,-.12,.12,5.94,6.01,'r_pole',.015); k.quad([(.8,-.09,5.938),(.8,.09,5.938),(1.24,.09,5.938),(1.24,-.09,5.938)],'r_led')
    return K.cached(('r_lamp',big),f,True,'')
def head(k,x,y,z,go,n=4):
    """가로로 누운 4구 신호등. 운전자는 -x 쪽에서 본다"""
    w=.36; k.cb(x-.10,x+.10,y-n*w/2-.04,y+n*w/2+.04,z-.20,z+.20,'r_hous',.02)
    k.b(x+.10,x+.115,y-n*w/2-.10,y+n*w/2+.10,z-.26,z+.26,'r_blk')
    on=[('r_loff','r_lr'),('r_loffy','r_ly'),('r_loffg','r_lg'),('r_loffg','r_lg')]
    for i in range(n):
        cy=y+(n-1)*w/2-i*w; lit=(i==0 and not go) or(i==3 and go); a=[2*math.pi*j/16 for j in range(16)]; k.add([(x-.104,cy+.145*math.cos(t),z+.145*math.sin(t)) for t in a],[tuple(range(16))[::-1]],on[i][1 if lit else 0])
        for t0,t1 in zip(a[:8],a[1:9]): k.quad([(x-.10,cy+.165*math.cos(t0),z+.165*math.sin(t0)),(x-.10,cy+.165*math.cos(t1),z+.165*math.sin(t1)),(x-.32,cy+.165*math.cos(t1),z+.165*math.sin(t1)-.02),(x-.32,cy+.165*math.cos(t0),z+.165*math.sin(t0)-.02)],'r_hous')
def m_signal(W,go,big):
    W=round(max(3.4,min(W*.74,8.6))*2)/2
    def f(k):
        h=6.35; k.b(-.3,.3,-.3,.3,-.1,.07,'r_conc'); k.lathe((0,0,.07),[(.17,0),(.17,.05),(.135,.08),(.10,h+.75),(.0,h+.78)],M['r_pole'],14); k.cb(.10,.24,-.15,.15,1.1,1.75,'r_galv',.01)
        cylx(k,(0,0,h-.5),(0,1.4,h+.12),.06,.05,'r_pole',10); cylx(k,(0,0,h),(0,W+.5,h+.28),.085,.055,'r_pole',12)
        zf=lambda y:h+.28*y/(W+.5)+.36
        head(k,-.02,W-.35,zf(W-.35),go)
        if W>5.4 and big: head(k,-.02,W*.42,zf(W*.42),go)
        k.cb(-.06,-.02,1.0,1.95,h-.30,h-.0,'r_signb',.004) if 0 else None
        # 보행 신호등과 누름단추
        k.cb(.10,.32,-.13,.13,2.55,3.25,'r_hous',.015); k.quad([(.12,-.132,3.02),(.30,-.132,3.02),(.30,-.132,3.2),(.12,-.132,3.2)],'r_lr' if go else 'r_loff'); k.quad([(.12,-.132,2.62),(.30,-.132,2.62),(.30,-.132,2.8),(.12,-.132,2.8)],'r_loffg' if go else 'r_lg'); k.cb(-.05,.05,-.22,-.12,1.0,1.28,'r_yel',.01)
    return K.cached(('r_sig',W,go,big),f,True,'')
def m_ped(go):
    def f(k): k.lathe((0,0,-.05),[(.07,0),(.055,.1),(.05,3.0),(0,3.02)],M['r_pole'],10); k.cb(.05,.22,-.15,.15,2.35,3.0,'r_hous',.015); [k.quad([(.223,-.1,z),(.223,.1,z),(.223,.1,z+.2),(.223,-.1,z+.2)],q) for z,q in((2.72,'r_lr' if not go else 'r_loff'),(2.42,'r_lg' if go else 'r_loffg'))]; k.cb(-.05,.09,-.06,.06,.95,1.25,'r_yel',.01)
    return K.cached(('r_ped',go),f,True,'')
def signtex():
    """표지판 그림(작은 표지 4종, 방향 표지 3종). 글자는 꼭 필요한 만큼만"""
    f=CACHE+f'sign_{VER}.png'
    if not os.path.exists(f):
        from PIL import Image,ImageDraw,ImageFont
        W=2048; im=Image.new('RGB',(W,W),'#1d4f9c'); d=ImageDraw.Draw(im); q=512; ff=next((p for p in('/tmp/campus/Pretendard.ttf',) if os.path.exists(p)),None); F=lambda s:ImageFont.truetype(ff,s) if ff else ImageFont.load_default(s)
        d.rectangle([0,0,W,q],fill='#e8e8e4'); c=(q/2,q/2); d.ellipse([12,12,q-12,q-12],fill='#c0261c'); d.ellipse([64,64,q-64,q-64],fill='#f2f2ee'); d.text(c,'50',font=F(250),fill='#141414',anchor='mm',stroke_width=8,stroke_fill='#141414')
        o=q; d.ellipse([o+12,12,o+q-12,q-12],fill='#c0261c'); d.ellipse([o+62,62,o+q-62,q-62],fill='#1f55a5'); d.line([o+110,110,o+q-110,q-110],fill='#c0261c',width=48); d.line([o+q-110,110,o+110,q-110],fill='#c0261c',width=48)
        o=2*q; d.rounded_rectangle([o+14,14,o+q-14,q-14],40,fill='#1f55a5'); d.polygon([(o+q/2,70),(o+q-70,q-80),(o+70,q-80)],fill='#f2f2ee'); d.ellipse([o+232,165,o+282,215],fill='#111'); d.line([o+256,215,o+250,310],fill='#111',width=30); d.line([o+250,305,o+215,395],fill='#111',width=22); d.line([o+250,305,o+300,390],fill='#111',width=22); d.line([o+252,235,o+312,290],fill='#111',width=16); d.line([o+252,235,o+205,295],fill='#111',width=16)
        o=3*q; d.ellipse([o+12,12,o+q-12,q-12],fill='#1f55a5'); d.line([o+q/2,q-110,o+q/2,190],fill='#f2f2ee',width=52); d.polygon([(o+q/2,80),(o+q/2+95,220),(o+q/2-95,220)],fill='#f2f2ee')
        T=[('세종시청','한누리대로','금강'),('국책연구단지','시청대로','반곡동'),('대전','집현동','세종시청')]
        for i,(a,b,c_) in enumerate(T):
            y0=q+i*q; d.rounded_rectangle([14,y0+10,1010,y0+q-10],26,outline='#f0f0ec',width=9); x=510; d.line([x,y0+q-50,x,y0+170],fill='#f0f0ec',width=30); d.polygon([(x,y0+105),(x+48,y0+185),(x-48,y0+185)],fill='#f0f0ec'); d.line([250,y0+330,770,y0+330],fill='#f0f0ec',width=26); d.polygon([(185,y0+330),(262,y0+288),(262,y0+372)],fill='#f0f0ec'); d.polygon([(835,y0+330),(758,y0+288),(758,y0+372)],fill='#f0f0ec'); d.text((x,y0+62),a,font=F(74),fill='#f4f4f0',anchor='mm'); d.text((190,y0+232),b,font=F(58),fill='#f4f4f0',anchor='mm'); d.text((835,y0+232),c_,font=F(58),fill='#f4f4f0',anchor='mm')
        im.save(f)
    return f
def signmat():
    if 'r_signt' in M: return
    m=mat('r_signt','#ffffff',.38,spec=.5); N,p=nt(m); t=N.n('ShaderNodeTexImage',{'extension':'CLIP'},Vector=N.n('ShaderNodeUVMap').outputs[0]); t.image=bpy.data.images.load(signtex(),check_existing=True); N.t.links.new(t.outputs[0],p.inputs['Base Color']); N.t.links.new(t.outputs[0],p.inputs['Emission Color']); p.inputs['Emission Strength'].default_value=.10; m.cycles.emission_sampling='NONE'
def m_sign(i):
    def f(k):
        k.lathe((0,0,-.05),[(.04,0),(.034,.05),(.034,2.75),(0,2.76)],M['r_galv'],8); r=.32; u0,v0=i*.25,.75; z=2.42; n=24
        P=[(-r,-r),(r,-r),(r,r),(-r,r)] if i==2 else [(r*math.cos(2*math.pi*j/n),r*math.sin(2*math.pi*j/n)) for j in range(n)]; q=[(-.045,-a,z+b) for a,b in P]; k.uvd[len(k.f)]=[(u0+.125+a/r*.119,v0+.125+b/r*.119) for a,b in P]; k.add(q,[tuple(range(len(P)))],'r_signt'); k.add([(-.040,y,zz) for _,y,zz in q],[tuple(range(len(P)))[::-1]],'r_galv')
    return K.cached(('r_sign',i),f,False,'')
def m_guide(W,i):
    W=round(max(3.6,min(W*.8,6.))*2)/2
    def f(k):
        h=6.2; k.b(-.35,.35,-.35,.35,-.1,.08,'r_conc'); k.lathe((0,0,.08),[(.19,0),(.19,.05),(.15,.08),(.12,h+1.5),(0,h+1.53)],M['r_pole'],14); [cylx(k,(0,0,z),(0,W+.4,z+.05),.07,.055,'r_pole',10) for z in(h-.15,h+1.15)]
        y1,y0=W+.5,W+.5-3.9; z0,z1=h-.45,h+1.55; k.uvd[len(k.f)]=[(.0,.5-i*.25+.0),(.5,.5-i*.25),(.5,.75-i*.25),(.0,.75-i*.25)]; k.add([(-.12,y1,z0),(-.12,y0,z0),(-.12,y0,z1),(-.12,y1,z1)],[(0,1,2,3)],'r_signt'); k.cb(-.115,-.08,y0,y1,z0,z1,'r_galv',.004)
    return K.cached(('r_guide',W,i),f,False,'')
def m_shelter():
    def f(k):
        L,D_,H=7.2,1.55,2.55; [k.cb(x-.05,x+.05,-D_/2,-D_/2+.10,-.05,H,'r_pole',.006) for x in(-L/2+.1,-L/6,L/6,L/2-.1)]; [k.cb(x-.05,x+.05,D_/2-.35,D_/2-.27,-.05,H,'r_pole',.006) for x in(-L/2+.1,L/2-.1)]
        k.cb(-L/2-.2,L/2+.2,-D_/2-.15,D_/2+.25,H,H+.13,'r_pole',.02); k.b(-L/2-.1,L/2+.1,-D_/2-.05,D_/2+.15,H+.13,H+.17,'r_med'); [k.b(x-.6,x+.6,-.05,.05,H-.02,H-.0005,'r_lamp2') for x in(-2.2,0,2.2)]
        [k.b(a+.08,b-.08,-D_/2+.045,-D_/2+.055,.25,H-.12,'r_pmma') for a,b in((-L/2+.1,-L/6),(-L/6,L/6),(L/6,L/2-.1))]; [k.b(x-.005,x+.005,-D_/2+.12,D_/2-.4,.25,H-.12,'r_pmma') for x in(-L/2+.1,)]
        k.cb(L/2-.14,L/2-.04,-D_/2+.12,D_/2-.38,.3,2.2,'r_blk',.01); k.quad([(L/2-.142,D_/2-.45,.4),(L/2-.142,-D_/2+.2,.4),(L/2-.142,-D_/2+.2,2.1),(L/2-.142,D_/2-.45,2.1)],'r_lamp2')
        [k.cb(-2.6+i*.0,2.0,-D_/2+.22+j*.11,-D_/2+.31+j*.11,.43,.47,'k_deck',.004) for i in(0,) for j in range(4)]; [k.cb(x-.03,x+.03,-D_/2+.2,-D_/2+.62,0,.43,'r_pole',.004) for x in(-2.3,-.3,1.7)]
        k.lathe((L/2+1.0,D_/2-.3,-.05),[(.045,0),(.04,2.9),(0,2.92)],M['r_pole'],8); k.cb(L/2+.72,L/2+1.28,D_/2-.33,D_/2-.27,2.3,2.85,'r_bluep',.01)
    mat('r_bluep','#2457a6',.4); return K.cached(('r_shl',),lambda k:(f(k)),False,'')
def m_brt(w):
    w=round(max(2.2,min(w-1.2,3.2)),1)
    def f(k):
        L=44.; [k.cb(-L/2+i*2.+.003,-L/2+(i+1)*2.-.003,-w/2,w/2,-.2,.30,'r_kerb',.01) for i in range(22)]; k.b(-L/2+.1,L/2-.1,w/2-.62,w/2-.32,.30,.304,'r_tactile')
        Lr=36.; H=3.35; n=12; st_=Lr/n
        for i in range(n+1):
            x=-Lr/2+i*st_; k.cb(x-.07,x+.07,-w/2+.12,-w/2+.26,.3,H,'r_pole',.01); k.ext([(-w/2+.05,H),(w/2+.25,H+.42),(w/2+.25,H+.52),(-w/2+.05,H+.16)],x-.05,x+.05,'r_pole')
        k.ext([(-w/2-.15,H+.12),(w/2+.55,H+.56),(w/2+.55,H+.63),(-w/2-.15,H+.24)],-Lr/2-.7,Lr/2+.7,'r_roof')
        for i in range(n):
            x0=-Lr/2+i*st_; k.b(x0+.1,x0+st_-.1,-w/2+.185,-w/2+.195,.42,H-.1,'r_pmma'); k.cb(x0+.07,x0+st_-.07,-w/2+.16,-w/2+.22,1.35,1.40,'r_galv',.004); k.b(x0+st_/2-.9,x0+st_/2+.9,-.06,.06,H+.20,H+.215,'r_lamp2')
            if i%3!=1: k.b(x0+.05,x0+st_-.05,w/2-.13,w/2-.12,.42,2.7,'r_pmma'); k.cb(x0,x0+st_,w/2-.16,w/2-.09,2.7,2.9,'r_pole',.006); k.cb(x0-.03,x0+.03,w/2-.16,w/2-.09,.3,2.7,'r_pole',.004)
            else: k.cb(x0,x0+st_,w/2-.16,w/2-.09,2.7,2.9,'r_pole',.006); k.cb(x0-.03,x0+.03,w/2-.16,w/2-.09,.3,2.7,'r_pole',.004)
            if i%3==0: [k.cb(x0+.4,x0+2.4,-w/2+.36+j*.11,-w/2+.45+j*.11,.73,.77,'k_deck',.004) for j in range(4)]; k.cb(x0+.5,x0+.56,-w/2+.36,-w/2+.8,.3,.73,'r_pole',.004); k.cb(x0+2.2,x0+2.26,-w/2+.36,-w/2+.8,.3,.73,'r_pole',.004)
        for x in(-Lr/2+1.2,Lr/2-1.2): k.cb(x-.5,x+.5,-w/2+.28,-w/2+.36,1.,2.6,'r_blk',.01); k.quad([(x+.45,-w/2+.362,1.08),(x-.45,-w/2+.362,1.08),(x-.45,-w/2+.362,2.5),(x+.45,-w/2+.362,2.5)],'r_lamp2')
    K.metal('r_roof','#c9cbca',.35,.5,jit=.03,streak=.08); return K.cached(('r_brt',w),f,False,'')
def m_boll(): return K.cached(('r_boll',),lambda k:[k.lathe((0,0,-.05),[(.055,0),(.055,.72),(.05,.80),(.0,.83)],M['r_pole'],12),k.lathe((0,0,.55),[(.0565,0),(.0565,.08)],M['r_yel'],12)],True,'')
def put(me,x,y,z,a,k='land',lg='city',sc=1.):
    o=K.put(me,Matrix.Translation((x,y,z))@Matrix.Rotation(a,4,'Z')@Matrix.Scale(sc,4),'sroad',0,k,1.,None,lg); return o
def furniture(D):
    signmat(); n=0; lights=0; pt=bpy.data.lights.new('r_pool','SPOT'); pt.energy=1500; pt.spot_size=math.radians(150); pt.spot_blend=.75; pt.shadow_soft_size=.25; pt.color=(1.,.92,.80)
    for q in D['fur']:
        k,x,y,z,a=q[:5]; r=math.hypot(x-20,y-10)
        if k=='lamp':
            put(m_lamp(bool(q[5])),x,y,z,a,'light')
            if r<REAL: put(pt,x+math.cos(a)*2.,y+math.sin(a)*2.,z+(9.1 if q[5] else 5.85),a,'light',sc=1.); lights+=1
        elif k=='signal': put(m_signal(q[5],bool(q[6]),bool(q[7])),x,y,z,a,'light')
        elif k=='ped': put(m_ped(bool(q[5])),x,y,z,a,'light')
        elif k=='bollard': put(m_boll(),x,y,z,a)
        elif k=='sign': put(m_sign(q[5]),x,y,z,a)
        elif k=='guide': put(m_guide(q[5],q[6]),x,y,z,a)
        elif k=='shelter': put(m_shelter(),x,y,z,a-math.pi/2,'light')
        elif k=='brt': put(m_brt(q[5]),x,y,z,a+(0 if 1 else math.pi),'light')
        n+=1
    print('   길: 시설물',n,'실제 조명',lights)
REAL=230.
def lnorm(P): t=np.gradient(P[:,:2],axis=0); t/=np.maximum(np.linalg.norm(t,axis=1),1e-9)[:,None]; return t,np.stack([-t[:,1],t[:,0]],1)
def barriers(D):
    B=Bag()
    for P in D['nb']:                                                          # 방음벽: 아래는 금속 흡음판, 위는 투명판, 4 m 마다 기둥
        sd=P[0,3]; P=P[:,:3]; t,n=lnorm(P); l=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P[:,:2],axis=0),axis=1))]; s=np.arange(0,l[-1],4.); X=np.stack([np.interp(s,l,P[:,j]) for j in range(3)],1); hd=np.arctan2(np.interp(s,l,t[:,1]),np.interp(s,l,t[:,0])); B.box(X+[0,0,2.3],hd,(.16,.2,5.),'r_pole'); up=np.array([0,0,1.])
        for z0,z1,m in((-.4,.35,'r_conc'),(.35,1.95,'r_nb'),(1.95,4.55,'r_pmma')): B.strip(X+up*z0,X+up*z1,m)
        for z in(.36,1.95,3.25,4.6): d=np.diff(X,axis=0); B.box((X[1:]+X[:-1])/2+up*z,np.arctan2(d[:,1],d[:,0]),np.c_[np.linalg.norm(d,axis=1),np.full(len(d),.09),np.full(len(d),.07)],'r_pole')
    for P in D['gr']:                                                          # 가드레일
        sd=P[0,3]; P=P[:,:3]; t,n=lnorm(P); l=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P[:,:2],axis=0),axis=1))]; r=np.hypot(P[:,0],P[:,1]).min(); s=np.arange(0,l[-1],4.); X=np.stack([np.interp(s,l,P[:,j]) for j in range(3)],1); nn=np.stack([np.interp(s,l,n[:,j]) for j in(0,1)],1)*sd; up=np.array([0,0,1.])
        if len(X)<2: continue
        if r<1400: B.box(X+up*.35+np.c_[-nn*.09,0*s],np.arctan2(nn[:,1],nn[:,0]),(.11,.11,1.),'r_galv')
        pr=[(.06,.46),(.0,.50),(.0,.56),(.05,.61),(.0,.66),(.0,.72),(.06,.76)] if r<900 else [(.03,.46),(.03,.76)]
        for (a,za),(b,zb) in zip(pr,pr[1:]): B.strip(X+np.c_[nn*(.06-a),0*s+za],X+np.c_[nn*(.06-b),0*s+zb],'r_rail')
    for P in D['wall']:                                                       # 옹벽 위 난간
        t,n=lnorm(P); l=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P[:,:2],axis=0),axis=1))]; s=np.arange(0,l[-1],2.); X=np.stack([np.interp(s,l,P[:,j]) for j in range(3)],1); up=np.array([0,0,1.])
        if len(X)<2 or np.hypot(X[:,0],X[:,1]).min()>1300: continue
        d=np.diff(X,axis=0); hd=np.arctan2(d[:,1],d[:,0]); B.box(X+up*.55,np.r_[hd,hd[-1]],(.05,.05,1.1),'r_pole'); [B.box((X[1:]+X[:-1])/2+up*z,hd,np.c_[np.linalg.norm(d,axis=1),0*hd+.04,0*hd+.04],'r_pole') for z in(1.08,.75,.42)]
    B.obj('RoadBarrier')
def bridges(D):
    B=Bag(); up=np.array([0,0,1.])
    for q in D['br']:
        X,N_,z,L,R,hg=q['X'],q['N'],q['z'],q['L'],q['R'],q['hg']; n=len(X)
        k=np.unique(np.r_[np.arange(0,n,4),n-1]); X,N_,z,L,R,hg=X[k],N_[k],z[k],L[k],R[k],hg[k]; P=lambda o,dz:np.c_[X-N_*np.broadcast_to(o,(len(X),))[:,None],z+dz]; one=q['one']; xr=.015*(R-L) if one else 0*z; big=q['rank']>=3
        zl,zr=xr,0*z; T=1.9 if big else 1.1; e=.42; oL,oR=L-e,R+e
        # 난간벽: 안쪽 면이 살짝 기운 콘크리트 + 알루미늄 손잡이
        for o,ot,zz,sg in((L,oL,zl,-1),(R,oR,zr,1)):
            pr=[(0.,.0),(.07*sg,.26),(.15*sg,.86),(.36*sg,.86),(.42*sg,-.38)]
            for (a,za),(b,zb) in zip(pr,pr[1:]): A_,B_=P(o+a,zz+za),P(o+b,zz+zb); B.strip(*((A_,B_) if sg>0 else (B_,A_)),'r_deck')
            l=np.r_[0,np.cumsum(np.linalg.norm(np.diff(X,axis=0),axis=1))]; s=np.arange(1.,l[-1],2.5); C_c=P(o+.26*sg,zz); Q=np.stack([np.interp(s,l,C_c[:,j]) for j in range(3)],1); d=np.diff(C_c,axis=0); hd=np.arctan2(d[:,1],d[:,0]); h2=np.interp(s,l[:-1]+.01,np.unwrap(hd))
            if big: B.box(Q+up*1.07,h2,(.05,.10,.44),'r_galv'); [B.box((C_c[1:]+C_c[:-1])/2+up*zz_,np.arctan2(d[:,1],d[:,0]),np.c_[np.linalg.norm(d,axis=1)+.02,0*hd+.07,0*hd+.07],'r_galv') for zz_ in(1.30,1.09)]
        # 바닥판 날개와 상자 거더
        w=R-L; bl,br_=L+w*.20,R-w*.20
        for a,za,b,zb in((oL,zl-.38,oL+.0,zl-.38),): pass
        S1=[(oR,zr-.38),(br_,zr-.75-.0),(br_-.35,zr-T),(bl+.35,zl*0-T),(bl,zl-.75),(oL,zl-.38)]
        for (a,za),(b,zb) in zip(S1,S1[1:]): B.strip(P(b,zb),P(a,za),'r_deck',True)
        for i,sgn in((0,-1),(-1,1)):                                         # 끝 막음과 교대
            c=X[i]-N_[i]*(L[i]+R[i])/2; t=np.array([N_[i][1],-N_[i][0]]); zt=z[i]-.25; zb=min(hg[i]-2.,zt-1.5); B.box([[*(c+t*sgn*(-.5)),(zt+zb)/2]],math.atan2(t[1],t[0]),(1.6,w[i]+1.0,zt-zb),'r_deck')
        l=np.r_[0,np.cumsum(np.linalg.norm(np.diff(X,axis=0),axis=1))]; Lb=l[-1]; ns=max(1,int(round(Lb/(48. if Lb>300 else 32.))))
        for j in range(1,ns):                                                 # 교각: 타원 기둥과 넓은 머리
            s=j*Lb/ns; f=lambda v:float(np.interp(s,l,v)); c=np.array([f(X[:,0])-f(N_[:,0])*(f(L)+f(R))/2,f(X[:,1])-f(N_[:,1])*(f(L)+f(R))/2]); a=math.atan2(-f(N_[:,0]),f(N_[:,1])); zt=f(z)-T-.0; zb=f(hg)-2.5
            if zt-zb<2.2: continue
            w_=f(w)*.42; m=20; th=np.arange(m)*2*math.pi/m; ell=lambda rx,ry:np.c_[np.sign(np.cos(th))*np.abs(np.cos(th))**.6*rx,np.sign(np.sin(th))*np.abs(np.sin(th))**.6*ry]; pv=[(1.0,w_*.62,zb),(1.0,w_*.62,zt-2.2),(1.15,w_*1.02,zt-.75),(1.15,w_*1.02,zt)]; R_=np.array([[math.cos(a),-math.sin(a)],[math.sin(a),math.cos(a)]]); rg=[np.c_[(ell(rx,ry/1.)@R_.T)+c,np.full(m,zz)] for rx,ry,zz in pv]
            for u,v in zip(rg,rg[1:]): B.q(np.stack([u,np.roll(u,-1,0),np.roll(v,-1,0),v],1),'r_deck')
            if zb<-18: u=[np.c_[(ell(rx,ry)@R_.T)+c,np.full(m,zz)] for rx,ry,zz in((2.3,w_*.9,-24.),(2.3,w_*.9,-19.2))]; B.q(np.stack([u[0],np.roll(u[0],-1,0),np.roll(u[1],-1,0),u[1]],1),'r_deck'); B.q(np.stack([u[1],np.roll(u[1],-1,0),np.roll(rg[0]*[1,1,0]+[0,0,-19.2],-1,0),rg[0]*[1,1,0]+[0,0,-19.2]],1),'r_deck')
        for s in np.arange(0,Lb+.1,Lb/max(1,ns//2)):                           # 신축 이음
            f=lambda v:np.interp([s-.18,s+.18],l,v); a=np.c_[f(X[:,0])-f(N_[:,0])*f(L),f(X[:,1])-f(N_[:,1])*f(L),f(z)+f(xr)+.012]; b=np.c_[f(X[:,0])-f(N_[:,0])*f(R),f(X[:,1])-f(N_[:,1])*f(R),f(z)+.012]; B.q([[a[0],b[0],b[1],a[1]]],'r_grate',[[(0,0),(1,0),(1,1),(0,1)]])
    B.obj('RoadBridge')
def underpass(D):
    """간선급행버스 지하차도의 옹벽, 난간벽, 둥근 입구, 덮인 구간의 천장과 등. 바닥은 길 메시에 들어 있다"""
    q=D.get('under')
    if not q: return
    B=Bag(); u,M_,N_,zl,zr,fl,tl,dep,iS,iN,HW=[q[k] for k in('u','M','N','zl','zr','fl','tl','dep','iS','iN','hw')]; W=.42; n=len(u); at=lambda o,z,i=slice(None):np.c_[M_[i]+N_[i]*np.reshape(np.broadcast_to(o,(len(u[i]),)),(-1,1)),np.broadcast_to(z,(len(u[i]),))]
    par=.95*np.clip(dep/.75,0,1); zc=(zl+zr)/2-1.02                                                      # 난간벽 높이, 천장
    for sg,ze in((1,zl),(-1,zr)):
        f=fl+tl*sg
        for sl in(slice(0,iS+1),slice(iN,n)):
            on=np.flatnonzero(par[sl]>.02); i=slice(sl.start+on.min(),sl.start+on.max()+1); top=ze[i]+par[i]; q_=lambda a,b:B.strip(*((a,b) if sg>0 else (b,a)),'r_under')
            L_=[at(sg*(HW-W),f[i]-.12,i),at(sg*(HW-W),top-.10,i),at(sg*(HW-W-.05),top-.08,i),at(sg*(HW-W-.05),top,i),at(sg*(HW+.03),top,i),at(sg*(HW+.03),ze[i]-.5,i)]
            for a,b in zip(L_,L_[1:]): q_(a,b)
            for e,k in((0,i.start),(-1,i.stop-1)): B.q([[L_[0][e],L_[3][e],L_[4][e],np.r_[L_[4][e][:2],L_[0][e][2]]]],'r_under')
        i=slice(iS,iN+1); a,b=at(sg*(HW-W),f[i]-.12,i),at(sg*(HW-W),zc[i]+.05,i); B.strip(*((a,b) if sg>0 else (b,a)),'r_under')
        i=slice(int(np.argmax(dep>.5)),n-int(np.argmax(dep[::-1]>.5))); a,b,c=at(sg*4.38,f[i]-.05,i),at(sg*4.38,f[i]+.20,i),at(sg*(HW-W+.02),f[i]+.22,i)      # 옹벽 아래 턱
        for a_,b_ in((a,b),(b,c)): B.strip(*((b_,a_) if sg>0 else (a_,b_)),'r_conc')
    # 둥근 입구: 난간벽과 천장 앞면이 반원으로 돈다. 그 아래가 트여 있다
    R1,R0=HW+.03,HW-W-.05; vs=np.linspace(-R0,R0,25); fw=lambda i,sg:sg*np.array([N_[i][1],-N_[i][0]])
    for i,sg in((iS,1),(iN,-1)):
        a=np.linspace(0,math.pi,41); f=fw(i,sg); p=lambda r,z:np.c_[M_[i]+N_[i]*(np.cos(a)*r)[:,None]+f*(np.sin(a)*r)[:,None],np.broadcast_to(z,a.shape)]; zt=(zl[i]+zr[i])/2+(zl[i]-zr[i])/2*np.cos(a); zb=zc[i]+0*a; L_=[p(R0,zb),p(R0,zt+.95),p(R1,zt+.95),p(R1,zt+.13),p(R1+.32,zt+.13),p(R1+.32,zt-.3)]
        for x,y in zip(L_,L_[1:]): B.strip(*((x,y) if sg>0 else (y,x)),'r_under')
    l0=u[iS]+np.sqrt(np.maximum(R0*R0-vs**2,0)); l1=u[iN]-np.sqrt(np.maximum(R0*R0-vs**2,0)); w=np.r_[0,np.linspace(.02,.98,60),1]; g=[]
    for v,a,b in zip(vs,l0,l1): x=a+(b-a)*w; g.append(np.c_[np.stack([np.interp(x,u,M_[:,j])+np.interp(x,u,N_[:,j])*v for j in(0,1)],1),np.interp(x,u,zc)])
    for a,b in zip(g,g[1:]): B.strip(a,b,'r_under')
    x=np.r_[np.arange(u[iS]+8,u[iS]+70,5.),np.arange(u[iN]-70,u[iN]-7,5.)]                                      # 천장 등
    for v in(-2.9,2.9): t=[np.interp(x,u,M_[:,j])+np.interp(x,u,N_[:,j])*v for j in(0,1)]; hd=np.arctan2(np.interp(x,u,-N_[:,0]),np.interp(x,u,N_[:,1])); B.box(np.c_[t[0],t[1],np.interp(x,u,zc)-.09],hd,(1.5,.26,.10),'r_hous'); B.box(np.c_[t[0],t[1],np.interp(x,u,zc)-.145],hd,(1.4,.18,.012),'r_lamp2')
    o=B.obj('RoadUnder'); t=0
    for w in bpy.data.objects:                                                                          # 땅 부품이 이 자리에 심은 풀 무더기(면 하나에 한 포기)는 땅 밑으로 치운다
        if w.type!='MESH' or not w.name.startswith('Weed') or w.instance_type!='FACES': continue
        k=len(w.data.vertices); c=np.empty(k*3,'f4'); w.data.vertices.foreach_get('co',c); c=c.reshape(-1,4,3); p=c.mean(1); j=np.flatnonzero((p[:,0]>M_[:,0].min()-9)&(p[:,0]<M_[:,0].max()+9)&(p[:,1]>M_[:,1].min()-9)&(p[:,1]<M_[:,1].max()+9))
        if not len(j): continue
        d=np.concatenate([np.hypot(p[a,0,None]-M_[None,:,0],p[a,1,None]-M_[None,:,1]).min(1) for a in np.array_split(j,1+len(j)//4000)]); j=j[d<HW+.8]; c[j,:,2]=-60; w.data.vertices.foreach_set('co',c.ravel()); w.data.update(); t+=len(j)
    print('   길: 지하차도',len(o.data.polygons),'치운 풀',t)
def scat(name,protos,tm,idx):
    """점 인스턴스: 메시 목록을 행렬 (n,4,4) 자리에. bpy 물체는 하나뿐"""
    n=len(tm); co=bpy.data.collections.new('RP_'+name); [co.objects.link(bpy.data.objects.new(f'RP_{name}_{i:02d}',me)) for i,me in enumerate(protos)]
    me=bpy.data.meshes.new('RI_'+name); me.vertices.add(n); me.vertices.foreach_set('co',np.asarray(tm[:,:3,3],'f4').ravel()); A=me.attributes; A.new('tm','FLOAT4X4','POINT').data.foreach_set('value',np.asarray(tm,'f4').transpose(0,2,1).ravel()); A.new('idx','INT','POINT').data.foreach_set('value',np.asarray(idx,'i4')); me.update()
    g=bpy.data.node_groups.new('RG_'+name,'GeometryNodeTree'); [g.interface.new_socket('Geometry',in_out=q,socket_type='NodeSocketGeometry') for q in('INPUT','OUTPUT')]; N=NT(g); gi,go=g.nodes.new('NodeGroupInput'),g.nodes.new('NodeGroupOutput'); at=lambda nm,ty:N.n('GeometryNodeInputNamedAttribute',{'data_type':ty},Name=nm).outputs['Attribute']
    ci=N.n('GeometryNodeCollectionInfo'); ci.inputs['Collection'].default_value=co; ci.inputs['Separate Children'].default_value=True; ci.inputs['Reset Children'].default_value=True; ip=N.n('GeometryNodeInstanceOnPoints',Points=gi.outputs[0],Instance=ci.outputs[0],Pick_Instance=True,Instance_Index=at('idx','INT')); se=N.n('GeometryNodeSetInstanceTransform',Instances=ip.outputs[0],Transform=at('tm','FLOAT4X4')); g.links.new(se.outputs[0],go.inputs[0])
    o=obj('Road_'+name,me,'int'); del o['lg']; o.modifiers.new('inst','NODES').node_group=g; return o
def hedges(H_):
    """분리대와 화단의 낮은 생울타리, 철쭉"""
    import land as L; L.plantmats(); rs=np.random.RandomState(4); n=len(H_); sc=np.stack([rs.uniform(.98,1.06,n),rs.uniform(.85,1.12,n),rs.uniform(.72,.98,n)],1); az=H_[:,4]>.5; sc[az]=rs.uniform(.62,.92,(az.sum(),1)); a=H_[:,3]+np.where(az,rs.uniform(0,6.28,n),np.where(rs.rand(n)<.5,math.pi,0)+rs.normal(0,.03,n)); c,q=np.cos(a),np.sin(a); T=np.zeros((n,4,4)); T[:,0,0]=c*sc[:,0]; T[:,0,1]=-q*sc[:,1]; T[:,1,0]=q*sc[:,0]; T[:,1,1]=c*sc[:,1]; T[:,2,2]=sc[:,2]; T[:,:3,3]=H_[:,:3]; T[:,3,3]=1
    me=[L.plant('hedge',i,1.2,.55,.55) for i in range(3)]+[L.plant('azalea',i,.55,.62) for i in range(2)]; ix=np.where(az,3+rs.randint(2,size=n),rs.randint(3,size=n)); scat('hedge',me,T,ix); print('   길: 생울타리',n)
def footbridges(D):
    """보행 다리: 흰 강철 바닥판과 V 기둥, 난간, 밤에는 가장자리에 빛 띠"""
    B=Bag(); mat('r_steelw','#dcdcd6',.35,.2); m=mat('r_strip','#ffe0b4',.5,emit=9); m.cycles.emission_sampling='NONE'
    for q in D['foot']:
        if q['big']: continue                                                 # 이응다리는 sur_land 가 만든다
        X,z,w,hg=q['X'],q['z'],q['w'],q['hg']; t=np.gradient(X,axis=0); t/=np.linalg.norm(t,axis=1)[:,None]; n=np.stack([-t[:,1],t[:,0]],1); P=lambda o,dz:np.c_[X+n*o,z+dz]; h=w/2; T=.9 if q['big'] else .6
        for (a,za),(b,zb),mm in(((-h,0),(h,0),'r_walk'),((h,0),(h,-.35),'r_steelw'),((h,-.35),(h*.45,-T),'r_steelw'),((h*.45,-T),(-h*.45,-T),'r_steelw'),((-h*.45,-T),(-h,-.35),'r_steelw'),((-h,-.35),(-h,0),'r_steelw')): B.strip(P(a,za),P(b,zb),mm)
        for sd in(-1,1):
            o=sd*(h-.12); A_,B_=P(o,1.12),P(o-sd*.09,1.12); B.strip(A_,B_,'r_steelw'); [B.strip(P(o,zz),P(o,zz+.035),'r_galv') for zz in(.18,.36,.54,.72,.90)]; B.strip(P(sd*(h+.01),-.12),P(sd*(h+.01),-.05),'r_strip')
            l=np.r_[0,np.cumsum(np.linalg.norm(np.diff(X,axis=0),axis=1))]; s=np.arange(0,l[-1],2.); C=np.stack([np.interp(s,l,P(o,.56)[:,j]) for j in range(3)],1); B.box(C,np.arctan2(np.interp(s,l,t[:,1]),np.interp(s,l,t[:,0])),(.05,.05,1.12),'r_steelw')
        l=np.r_[0,np.cumsum(np.linalg.norm(np.diff(X,axis=0),axis=1))]; ns=max(2,int(round(l[-1]/(34. if q['big'] else 24.))))
        for j in range(1,ns):
            i=int(np.searchsorted(l,j*l[-1]/ns)); zb=max(hg[i],-24.)-.5; zt=z[i]-T
            if zt-zb<1.5: continue
            for sd in(-1,1): a=np.r_[X[i]+n[i]*sd*h*.12,zb]; b=np.r_[X[i]+n[i]*sd*h*.5,zt]; k=8; th=np.arange(k)*2*math.pi/k; r=[np.c_[p[0]+np.cos(th)*rr,p[1]+np.sin(th)*rr,np.full(k,p[2])] for p,rr in((a,.42),(b,.26))]; B.q(np.stack([r[0],np.roll(r[0],-1,0),np.roll(r[1],-1,0),r[1]],1),'r_steelw')
    B.obj('FootBridge')
# ================================================================ 차
ACT=[]
def still(nm):
    """세워 둔 차가 있는 조용한 길인지(그런 길에는 달리는 차를 넣지 않는다)"""
    import zlib; return nm!='국책연구원5로' and(not nm or zlib.crc32(nm.encode())%3>0)
class One:
    """멀리 있는 차: 차체 하나만(바퀴는 보이지 않는다)"""
    def __init__(s,kind,v,paint,mx,u=1.,dirt=.2,brake=0.,lg='city',beam=False):
        from life import _veh,PAINT; from copy import copy
        d=_veh().make(kind,v); s.d=copy(d); s.d.wheel=None; c,m=PAINT[paint]; o=K.put(d.body,mx,'sroad',0,'car',u,lg=lg); o.color=(*c,brake); o['metal']=m; o['dirt']=dirt; s.o=[o]; s.beam=None
    def go(s,mx,dist=0.,steer=None): s.o[0].matrix_world=mx
CAMS=[(439.6,-1578.6),(-257.6,-380.2),(-314.4,-183.),(-222.2,-368.1),(46.5,-251.5)]      # 이웃 연구원의 카메라 자리(bld_*.STOP). 부를 수 있으면 그때 값을 읽는다
def cams():
    """차가 가까이 보이는 카메라 자리들"""
    if not hasattr(cams,'p'):
        from importlib import import_module; o=[]
        for k,p in zip(('kdi','krihs','kipf','klri','epis'),CAMS):
            try: p=tuple(map(float,import_module('bld_'+k).STOP[0][:2]))
            except Exception: pass
            o.append(p)
        cams.p=np.array(o)
    return cams.p
def far_(x,y,r): return bool(np.min(np.hypot(np.subtract.outer(np.atleast_1d(x),cams()[:,0]),np.subtract.outer(np.atleast_1d(y),cams()[:,1])))>150 and np.min(np.hypot(np.asarray(x)-20,np.asarray(y)-10))>r)      # 카메라에서 150 m, 단지에서 r m 밖이면 바퀴 없는 차(One)
def lotcars():
    """자갈 주차장에 세운 차: 둘레에 승용차, 가운데에 버스와 트럭. 땅(Land)에서 높이를 읽으므로 땅을 놓은 뒤에 부른다"""
    from life import Car; from mathutils.bvhtree import BVHTree
    g=bpy.data.objects.get('Land')
    if g is None: return
    dg=bpy.context.evaluated_depsgraph_get(); r=random.Random(12); n=0; KD=['ksedan']*5+['ksuv']*5+['kev']*3+['kmini']*2; CL=['white']*7+['pearl']*2+['black']*4+['dark']*3+['gray']*3+['silver']*2+['navy','blue']
    def z(x,y): ok,p,_,_=g.ray_cast((x,y,80),(0,0,-1),depsgraph=dg); return p.z if ok else None
    def car(k,v,c,x,y,a,L,W):
        nonlocal n
        f=np.array([math.cos(a),math.sin(a)]); w=np.array([-f[1],f[0]]); q=[z(*(np.array([x,y])+f*L/2*i*.6+w*W/2*j)) for i in(1,-1) for j in(1,-1)]
        if None in q or max(q)-min(q)>.9: return
        F_=(q[0]+q[1])/2; R_=(q[2]+q[3])/2; pt=-math.atan2(F_-R_,L*.6); rl=math.atan2((q[0]+q[2]-q[1]-q[3])/2,W); m=Matrix.Translation((x,y,sum(q)/4))@Matrix.Rotation(a,4,'Z')@Matrix.Rotation(pt,4,'Y')@Matrix.Rotation(rl,4,'X'); o=Car(k,v,c,m,1.,dirt=r.uniform(.1,.45),lg='parked'); n+=1
        if k=='cargo':                                                           # 짐칸 덮개: 본래의 선명한 주황 대신 바랜 붉은색·흰색·남회색(위성사진)
            q=mat(*{'red':('r_tarp_r','#7d302a'),'blue':('r_tarp_b','#3b5069')}.get(c,('r_tarp_w','#b9b7b0')),.7,spec=.2)
            for sl in o.o[0].material_slots:
                if sl.material and sl.material.name.startswith('veh_orange'): sl.link='OBJECT'; sl.material=q
        for b in o.o: b['b']='sroad'
    def row(a,b,face,p=.9,step=2.75,gap=()):
        """a 에서 b 로 나란히. face: 차가 보는 쪽 각도"""
        a,b=np.array(a,float),np.array(b,float); l=np.linalg.norm(b-a)
        for i in range(int(l/step)):
            if r.random()>p or any(x<i*step<y for x,y in gap): continue
            t=a+(b-a)/l*(i+.5)*step; car(r.choice(KD),r.randrange(3),r.choice(CL),*(t+[r.uniform(-.15,.15),r.uniform(-.15,.15)]),face+(math.pi if r.random()<.4 else 0)+r.uniform(-.05,.05),4.8,1.9)
    row((-264,-420),(-230,-377),-.62,.94); row((-266.5,-431),(-207.5,-479.5),.93,.88); row((-200,-476),(-184,-444),-.45,.72); row((-171,-411),(-153,-381),-.4,.5); row((-184,-303.5),(-172,-321),.4,.4); row((-154,-321),(-172,-303),-.65,.4)      # 위성사진의 줄
    for x,y,a in((-209,-365,.95),(-207.5,-366.8,.95),(-181,-340,-.6),(-189,-374.5,-.7),(-179,-379,-.6),(-176,-385,-.85),(-214,-382.5,-.6),(-228,-403,-.75),(-198,-417.5,-.4)): car(r.choice(KD),r.randrange(3),r.choice(CL),x,y,a,4.8,1.9)
    for x,y,a,k,c in((-202,-391,-.63,'cargo','gray'),(-204.8,-396,-.63,'cargo','red'),(-208.5,-400.5,-.63,'ebus','bus'),(-212.5,-405,-.63,'cargo','dark'),(-215.5,-410,-.63,'cargo','red'),(-218.5,-414,-.63,'box','red'),(-221.5,-417.5,-.63,'ebus','bus'),(-229,-421.5,-.68,'cargo','blue'),(-232,-427,-.68,'box','dark'),(-235.5,-432.5,-.72,'ebus','bus'),(-210.5,-434.5,-.72,'ebus','bus'),(-204.5,-425.5,-.7,'box','dark'),(-214.5,-444,-.6,'box','gray'),(-218,-448,-.65,'box','white')):
        car(k,0 if k=='ebus' else r.randrange(3),c,x,y,a+(math.pi if r.random()<.5 else 0),{'ebus':10.9,'cargo':11.3,'box':7.9}[k],2.4)
    print('   길: 자갈 주차장의 차',n)
def parked(D):
    import life; from life import Car; r=random.Random(31); n=0; KD=['ksedan']*5+['ksuv']*5+['kev']*3+['kmini']; CL=['white']*6+['pearl']*2+['black']*4+['dark']*3+['gray']*3+['silver']*2+['navy','blue','red','mint']
    for x,y,z,a,k,nm in D.get('park',[]):
        if nm=='국책연구원4로' or not still(nm): continue
        far=far_(x,y,330); c=(One if far else Car)(r.choice(KD),r.randrange(3),r.choice(CL),Matrix.Translation((x,y,z))@Matrix.Rotation(a,4,'Z'),1.,dirt=r.uniform(0,.2),lg='city' if k else 'parked',brake=.9 if k else 0.); n+=1
        for o in c.o: o['b']='sroad'
    print('   길: 세운 차',n)
def lifelanes():
    """life.py 가 이미 차를 달리게 한 차로(겹치지 않게 빼고, 교차로에서 부딪히지 않게 시각도 읽는다)"""
    from life import LANES; o=[]
    for p,off,k,cars,_ in LANES:
        fr=tuple(q[3] for q in cars)
        P=np.array([st(*q) for q in p]); l=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]; u=np.arange(0,l[-1],2.); X=np.stack([np.interp(u,l,P[:,i]) for i in(0,1)],1); d=np.gradient(X,axis=0); d/=np.linalg.norm(d,axis=1)[:,None]; of=np.interp(u/l[-1],np.linspace(0,1,len(off)),off) if hasattr(off,'__len__') else np.full(len(u),off); o.append((X+np.stack([d[:,1],-d[:,0]],1)*of[:,None],d,u,l[-1]/k,fr))
    return o
def kd2(X):
    """평면 점들의 이웃 찾기"""
    from mathutils.kdtree import KDTree
    k=KDTree(len(X)); [k.insert((a,b,0.),i) for i,(a,b) in enumerate(X[:,:2].tolist())]; k.balance(); return k
def traffic(D):
    import life; from life import Car,Traffic
    class Flow(Traffic):
        def __init__(s,P,k,cars,beam=False,far=False):
            s.X=P[:,:2]; s.Z=P[:,2]; s.u=np.r_[0,np.cumsum(np.linalg.norm(np.diff(s.X,axis=0),axis=1))]; s.k=k; s.D=s.u[-1]/k; s.C=[(i,fr,(One if far else Car)(kd,v,c,Matrix(),1.,lg='city',brake=.10,beam=beam)) for kd,v,c,fr in cars for i in range(k)]
            for _,_,c in s.C:
                for o in c.o+([c.beam] if c.beam else []): o['b']='sroad'
            s.pose(0.)
    r=random.Random(8); LL=lifelanes(); LX=np.concatenate([a[0] for a in LL]); LD_=np.concatenate([a[1] for a in LL]); LK=kd2(LX); EX=[(a[0][::2],a[2][::2],a[3],a[4],kd2(a[0][::2])) for a in LL]; n0=len(bpy.data.objects); nc=0; nbus=0; Bk=[(np.array(f['P']),f) for f in D['flows']]
    for P,f in sorted(Bk,key=lambda q:q[1]['near']):
        rk=f['rank']; dd=np.gradient(P[:,:2],axis=0); dd/=np.maximum(np.linalg.norm(dd,axis=1),1e-9)[:,None]; bad=np.hypot(P[:,0]-20,P[:,1]-10)>(1050 if rk>=3 else 520)
        if f['name']=='시청대로' and f['k']<2 and P[-1,1]>P[0,1]: s_,t_=(P[:,:2]-[-107.,20.])@np.array([.7715,-.6362]),(P[:,:2]-[-107.,20.])@np.array([.6362,.7715]); bad|=(np.abs(s_+50)<20)&(t_>-330)&(t_<255)      # 단지 앞은 달리는 차로가 둘뿐이다(하나는 life 의 차, 맨 바깥은 서는 자리)
        for i in np.flatnonzero(~bad):
            _,j,d=LK.find((P[i,0],P[i,1],0.)); bad[i]=d<1.5 and float(dd[i]@LD_[j])>.7
        m=np.r_[False,~bad,False]; e=np.flatnonzero(np.diff(m.astype(int)))
        for a,b in[(x+i*n_//max(1,n_//270),x+(i+1)*n_//max(1,n_//270)) for x,n_ in zip(e[::2],e[1::2]-e[::2]) for i in(0,)] if 0 else zip(e[::2],e[1::2]):
            q=P[a:b]; L=np.linalg.norm(np.diff(q[:,:2],axis=0),axis=1).sum()
            if L<180 or(rk<3 and still(f['name'])): continue
            nr=np.hypot(q[:,0]-20,q[:,1]-10).min()
            if nr>1700 or(rk<3 and (nr>700 or r.random()<.45)): continue
            if rk>=3 and r.random()<(.12 if nr<500 else .45): continue
            bus=f['name']=='한누리대로' and f['k']==f['n']-1; v=8.5 if rk<3 else 20. if rk>=5 or bus else 13.; k=max(1,int(round(L/(v*8)))); far=far_(q[:,0],q[:,1],520)
            if bus and nbus: continue
            nbus+=bus; kd='ebus' if bus else r.choice(['ksedan']*5+['ksuv']*4+['kev']*3+['kmini']); col='bus' if bus else r.choice(['white']*6+['pearl']*2+['black']*3+['dark']*3+['gray']*3+['silver']*2+['navy','blue'])
            if nc+k>300: continue
            u=np.r_[0,np.cumsum(np.linalg.norm(np.diff(q[:,:2],axis=0),axis=1))]; D0=u[-1]/k; cf=[]
            for X2,u2,D2,fr2,K2 in EX:                                                  # 만나는 자리를 지나는 시각이 겹치지 않게
                if X2[:,0].min()>q[:,0].max()+3 or X2[:,0].max()<q[:,0].min()-3 or X2[:,1].min()>q[:,1].max()+3 or X2[:,1].max()<q[:,1].min()-3: continue
                ij=np.array([(i,j) for i,p_ in enumerate(q[:,:2].tolist()) for _,j,_ in K2.find_range((p_[0],p_[1],0.),2.6)],int).reshape(-1,2); i,j=ij[:,0],ij[:,1]
                if len(i): cf+=[((u[i]/D0-u2[j]/D2+f_)%1) for f_ in fr2]
            cf=np.concatenate(cf) if cf else None; bst=max((r.random() for _ in range(40)),key=lambda f_:1. if cf is None else float(np.abs(((cf-f_+.5)%1)-.5).min())); EX.append((q[:,:2],u,D0,(bst,),kd2(q)))
            ACT.append(Flow(q,k,[(kd,0 if bus else r.randrange(3),col,bst)],beam=nr<420 and rk>=3,far=far)); nc+=k
    print('   길: 차로',len(ACT),'차',nc,'물체',len(bpy.data.objects)-n0)
def animate(t):
    """t 초의 모습. 8초마다 되풀이된다: animate(0) 과 animate(8) 이 같다"""
    for a in ACT: a.pose(t)
def aprons(V):
    """단지 차 들어오는 길 앞의 비스듬한 턱(땅 0 m 와 측구 -.14 m 를 잇는다)"""
    sR=lambda t:float(np.interp(t,(-48,-38,77,109,132),(-38.1,-38.2,-41.2,-45.1,-45.2))); B=Bag(); q=V[(np.hypot(V[:,0],V[:,1])<260)]
    def z(x,y): d=np.hypot(q[:,0]-x,q[:,1]-y); i=np.argsort(d)[:4]; w=1/(d[i]+.05)**2; return float((q[i,2]*w).sum()/w.sum())
    T=np.linspace(-47.6,-40.6,8); a=np.array([(*st(sR(t)-1.5,t),z(*st(sR(t)-1.5,t))+.006) for t in T]); b=np.array([(*st(sR(t)+.05,t),.003) for t in T]); B.q(np.stack([a[1:],a[:-1],b[:-1],b[1:]],1),'asphalt_jn')
    S_=np.linspace(74.6,80.6,7); a=np.array([(*st(s,-50.6),z(*st(s,-50.6))+.006) for s in S_]); b=np.array([(*st(s,-47.55),.003) for s in S_]); B.q(np.stack([a[:-1],a[1:],b[1:],b[:-1]],1),'asphalt_jn'); B.obj('RoadApron')
def roadz(x,y):
    import life; return life.roadz(x,y)
# 금남교 쪽 다리와 교차로가 만나는 자리: 구운 길에서 보도 띠가 두 차도를 가로질러 감긴다(r3 부터). (차도 위의 볼록한 자리, 보도 턱을 세울 변의 번호)
JOINT=[([(-90.9,228.05),(-88.85,226.8),(-94.45,220.55),(-95.4,219.9),(-94.75,224.6),(-93.3,226.4)],0),([(-97.75,216.75),(-95.38,215.6),(-97.42,204.95),(-100.05,206.4)],2)]
def mend(a,ms):
    """JOINT 안의 보도·화단·턱을 도려내고 아스팔트로 잇는다. 다시 구운 길에 그런 띠가 없으면 아무 일도 하지 않는다"""
    V,L,n,m,uv,u2,pool=[a[k] for k in('V','L','n','m','uv','u2','pool')]; S=np.concatenate([[0],np.cumsum(n,dtype=np.int64)[:-1]]); C=np.add.reduceat(V[L][:,:2],S)/np.asarray(n,float)[:,None]; bad=[ms.index(k) for k in('r_bike','r_plant','r_walk','r_verge','r_kerb')]; drop=np.zeros(len(n),bool); F=[]
    asp=np.isin(m,[ms.index(k) for k in('asphalt_sur','asphalt_br','asphalt_jn')]); c0=np.array([-95.,216.]); near=np.flatnonzero(np.abs(C-c0).max(1)<22)
    def cut(P,q,d):                                                           # 볼록한 조각을 선(q, 바깥 법선 d)으로 가른다: (안, 밖)
        o=([],[]); h=[(x[0]-q[0])*d[0]+(x[1]-q[1])*d[1] for x in P]
        for i in range(len(P)):
            j=(i+1)%len(P); k=int(h[i]>0); o[k].append(P[i])
            if (h[i]>0)!=(h[j]>0): x=P[i]+(P[j]-P[i])*(h[i]/(h[i]-h[j])); o[0].append(x); o[1].append(x)
        return[q if len(q)>2 else None for q in o]
    hit=0
    for Q,ke in JOINT:
        Q=[np.array(q,float) for q in Q]; ar=sum(Q[i-1][0]*Q[i][1]-Q[i][0]*Q[i-1][1] for i in range(len(Q))); ed=[(Q[i],(lambda e:np.array([e[1],-e[0]])*(1 if ar>0 else -1))(Q[(i+1)%len(Q)]-Q[i])) for i in range(len(Q))]; got=0
        for i in near:
            if m[i] not in bad or drop[i]: continue
            sl=slice(S[i],S[i]+n[i]); P=[np.r_[V[v],uv[l],u2[l],pool[v]].astype(float) for v,l in zip(L[sl],range(S[i],S[i]+n[i]))]; keep=[]
            for q,d in ed:
                P,o=cut(P,q,d)
                if o: keep.append(o)
                if P is None: break
            if P is None: continue
            drop[i]=True; got+=1; F+=[(k,ms.index('r_plant') if ms[m[i]]=='r_bike' and -98.8<np.mean(k,0)[0]<-94.4 and 215.4<np.mean(k,0)[1]<219.8 else m[i]) for k in keep]
        if not got: continue
        hit+=got; c=np.mean(Q,0); vi=np.unique(np.concatenate([L[S[i]:S[i]+n[i]] for i in near if asp[i]])); W=V[vi].astype(float); W=W[np.hypot(*(W[:,:2]-c).T)<9]; pl=np.linalg.lstsq(np.c_[W[:,:2]-c,np.ones(len(W))],W[:,2],rcond=None)[0]; rs=W[:,2]-np.c_[W[:,:2]-c,np.ones(len(W))]@pl
        def z(x,y): w=1/(np.hypot(W[:,0]-x,W[:,1]-y)+.15)**2; return float(np.r_[np.array([x,y])-c,1.]@pl+(rs*w).sum()/w.sum())
        pv=lambda x,y,dz,u,v:np.array([x,y,z(x,y)+dz,u,v,9.,.5,0.]); T=[]; nn=len(Q)
        def tri(A,B,D,k):
            if k==0: T.append([pv(*x,-.012,*x) for x in(A,B,D)]); return
            e,f,g=(A+B)/2,(B+D)/2,(D+A)/2; [tri(*q,k-1) for q in((A,e,g),(e,B,f),(g,f,D),(e,f,g))]
        for i in range(nn): tri(c,Q[i],Q[(i+1)%nn],2)
        for q in T: q=q if (q[1][0]-q[0][0])*(q[2][1]-q[0][1])-(q[2][0]-q[0][0])*(q[1][1]-q[0][1])>0 else q[::-1]; F.append((q,ms.index('asphalt_sur')))
        A,B=Q[ke],Q[(ke+1)%nn]; l=float(np.linalg.norm(B-A)); F.append(([pv(*A,-.03,0,0),pv(*B,-.03,0,l),pv(*B,.18,.18,l),pv(*A,.18,.18,0)],ms.index('r_kerb')))      # 끊긴 보도의 끝
    if not hit: return a
    b=near[(m[near]==ms.index('r_bike'))&(C[near,0]>-98.8)&(C[near,0]<-94.4)&(C[near,1]>215.4)&(C[near,1]<219.8)]; m=m.copy(); m[b]=ms.index('r_plant')      # 가운데 화단 끝에 남은 붉은 조각
    lk=~np.repeat(drop,n); k0=len(V); N_=[len(q) for q,_ in F]; X=np.array([x for q,_ in F for x in q],'f4'); print('   길: 다리 앞 보도 띠',hit,'면을 아스팔트로',flush=True)
    return dict(V=np.concatenate([V,X[:,:3]]),L=np.concatenate([L[lk],np.arange(k0,k0+len(X))]).astype(L.dtype),n=np.concatenate([n[~drop],N_]).astype(n.dtype),m=np.concatenate([m[~drop],[k for _,k in F]]).astype(m.dtype),uv=np.concatenate([uv[lk],X[:,3:5]]),u2=np.concatenate([u2[lk],X[:,5:7]]),pool=np.concatenate([pool,X[:,7]]))
def build():
    t=time.time(); mats(); ACT.clear(); z=np.load(CACHE+f'geo_{VER}.npz'); D=pickle.load(open(CACHE+f'geo_{VER}.pkl','rb')); ms=[str(q) for q in z['mats']]; g=lambda p:{k:z[p+k] for k in('V','L','n','m','uv','u2','pool')}
    a=mend(g('r_'),ms); kb=ms.index('r_kerb'); obj('Roads',mesh('Roads',a['V'],a['L'],a['n'],a['m'],ms,a['uv'],a['u2'],a['pool'],a['m']!=kb)); b=g('m_'); obj('RoadMarks',mesh('RoadMarks',b['V'],b['L'],b['n'],b['m'],ms,b['uv'],b['u2'],b['pool'],True)); print('   길: 면',len(a['n']),len(b['n']),round(time.time()-t,1),'초',flush=True)
    aprons(a['V']); furniture(D); barriers(D); bridges(D); footbridges(D); underpass(D); H_=z['hed']; ok=np.ones(len(H_),bool)
    import land
    for q,_ in JOINT: ok&=~land.pip(H_[:,0].astype(float),H_[:,1].astype(float),q)
    for q in D['fur']:
        if q[0]=='shelter': ok&=np.hypot(H_[:,0]-q[1],H_[:,1]-q[2])>4.6                        # 타고 내리는 자리는 비운다
        if q[0]=='brt': dx,dy=H_[:,0]-q[1],H_[:,1]-q[2]; c,s_=math.cos(q[4]),math.sin(q[4]); ok&=~((np.abs(dx*c+dy*s_)<22.8)&(np.abs(-dx*s_+dy*c)<4))      # 정류장 자리의 나무는 뺀다
    hedges(H_[ok]); print('   길: 시설',round(time.time()-t,1),'초',flush=True)
    if os.environ.get('CARS','1')=='1': traffic(D); parked(D); lotcars()
    print('   길: 끝',round(time.time()-t,1),'초',flush=True)
def export():
    """지도 자료를 모양 계산용으로 뽑는다"""
    import sur_data as D, area
    D.load(); T={e['id']:e.get('tags',{}) for e in area.J('wide_ways.json')['elements']}; W=[]
    for q in D.ROADS: t=T[q['id']]; W.append(dict(id=q['id'],p=[[round(float(a),3),round(float(b),3)] for a,b in q['p']],w=q['w'],cls=q['cls'],bridge=q['bridge'],layer=q['layer'],lanes=q['lanes'],oneway=q['oneway'],name=q['name'],tunnel=t.get('tunnel',''),junction=t.get('junction',''),service=t.get('service','')))
    sR=lambda t:float(np.interp(t,(-48,-38,77,109,132),(-38.1,-38.2,-41.2,-45.1,-45.2))); camp=[st(sR(t),t) for t in(-48,-38,0,40,77,109,132)]+[st(180,132),st(180,-48)]; site=[]
    for s in D.SITES:
        if s['id']=='SNRC': continue
        c=np.array(s['center'])
        for pp in(s['footprint'] or [s['lot']]): site.append([[float(v) for v in c+(np.array(p)-c)*(1+(2*s['pad_margin']/max(s['size_m']) if s['footprint'] else 0))] for p in pp])
    os.makedirs(CACHE,exist_ok=True); json.dump(dict(ways=W,camp=camp,site=site,bld=[dict(p=[[float(a),float(b_)] for a,b_ in b['p']],ty=b['ty'],H=b['H'],c=[float(v) for v in b['c']]) for b in D.BLDS],water=[[[float(a),float(b_)] for a,b_ in w] for w in D.WATER]),open(CACHE+f'src_{VER}.json','w')); np.savez_compressed(CACHE+f'hg_{VER}.npz',H=area.Hg.astype('f4'),E0=area.E0,STEP=area.STEP)
    try:                                                                      # 땅 부품이 만든 높이(길로 누르기 전). 처음 잰 값(landh.npy)을 바탕으로, area.RO(단지 둘레 길의 높이를 다시 정한 범위) 안만 새 땅으로 바꾼다. 그래서 그 밖의 길은 전과 같다. 땅을 고치고 다시 재려면 VER 를 올리거나 landh_<VER>.npy 를 지운다
        f=CACHE+f'landh_{VER}.npy'
        if os.path.exists(f): return
        import sur_land as SL; g=SL.G(-2399.,2400,2.); w=np.clip(SL.gblur(g.fill([area.RO]).astype('f4'),4.)*2.2,0,1); np.save(f,(np.load(CACHE+'landh.npy')*(1-w)+SL.bare()*w).astype('f4'))
    except Exception as e: print('땅 높이 없이 진행:',type(e).__name__,e)
if __name__=='__main__':
    if sys.argv[1:2]==['bake']:
        import subprocess; export(); subprocess.run(['nice','-n','8',PYG,'-B',os.path.abspath(__file__),'geo'],check=True)
