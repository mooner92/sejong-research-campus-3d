"""세제연구센터(KIPF_0) → 재정지출분석센터(KIPF_1): 걷은 세금이 나라 살림이 된다
기준선을 넘은 병 앞에 쌓였던 동전이 받침 앞으로 떨어져 모로 서서 구른다 → 병을 늘어놓은 둥근 진열대가 통째로 오른쪽으로 돌아 나간다. 그 뒤의 휜 분류장이 곧게 펴지면서 벽이 다섯 짝의 회전문으로 차례로 돌아 뒷면의 서랍벽이 된다
→ 동전이 열린 가운데 문으로 굴러 들어가고 문이 닫힌다 → 들어간 돈만큼 열두 서랍이 한 면으로 밀려 나오다 저마다의 길이에서 멈춘다
  python morph2.py morph_kipf_leg0 strip"""
from morph2 import *
import inst_kipf as Z
K='KIPF'; I0=0; SEC=2.7; OFF=(17.4,0.); SOFT_EDGE=.05; pi=math.pi; rad=math.radians; O3=TR((*OFF,0)); O3i=TR((-OFF[0],-OFF[1],0))
CC=np.array(Z.CC); RW=Z.RW; X1=Z.XF-OFF[0]; PV=.05                                                  # 휜 분류장의 중심과 반지름, 서랍벽의 자리(앞 방), 문짝의 축이 면에서 들어간 깊이
def clock(C,u): t=u*SEC; return 0.,float(Keys((0,-5.2),(1.38,-5.1),(2.54,-.95,bez(.14,.70)))(t)) if t<2.54 else 0.
# ================= 벽의 다섯 짝: (앞 방의 방위 처음·끝), (다음 방의 y 처음·끝), 도는 때
Q=(71-25.6)/19; qb=(Z.YC-Z.DW/2-.46)/13; U=[((-14.2,-25.6-Q),(10.55,8.3)),((-25.6-Q,-25.6-7*Q),(8.3,5.8)),((-25.6-7*Q,-25.6-11*Q),(5.8,5.8-4*qb)),((-25.6-11*Q,-25.6-15*Q),(5.8-4*qb,5.8-8*qb)),((-25.6-15*Q,-71.3),(5.8-8*qb,.46))]
c4=bez(.36,.36); SPIN=[Keys((.40,0),(.88,180,c4)),Keys((.56,0),(.90,86,bez(.36,.45)),(1.22,97,LIN),(1.50,180,bez(.45,.36))),Keys((.68,0),(1.16,180,c4)),Keys((.78,0),(1.26,180,c4)),Keys((.88,0),(1.36,180,c4))]; TK=[.64,1.02,.92,1.02,1.12]
EA=lambda t,k:float(Keys((.36+.03*k,0),(1.40+.03*k,1,HEAVE))(t))
frA=[TR((CC[0]+(RW+PV)*math.cos(rad((a+b)/2)),CC[1]+(RW+PV)*math.sin(rad((a+b)/2)),0))@RX((a+b)/2) for (a,b),_ in U]; frB=[TR((X1+PV,(a+b)/2,0)) for _,(a,b) in U]
def fr(t,k):
    e=EA(t,k); a,b=frA[k].translation,frB[k].translation; h=(U[k][0][0]+U[k][0][1])/2*(1-e); return TR(a.lerp(b,e))@RX(h)
MA=lambda t,k:fr(t,k)@RX(float(SPIN[k](t)))@frA[k].inverted()                                       # 앞 방 조각(앞 방 좌표)
MB_=lambda t,k:fr(t,k)@RX(float(SPIN[k](t))-180)@frB[k].inverted()                                  # 다음 방 조각(앞 방 좌표)
# ---- 벽의 위아래 띠와 뒤의 어둠: 휜 선에서 곧은 선으로
NW=60; _s=np.linspace(0,1,NW); _aa=np.radians(-14.2-56.8*_s); _yb=np.interp(_s,[0,(27.99-14.2)/56.8,(42.33-14.2)/56.8,1],[10.55,8.3,5.8,.46])
def wall(t,off):
    e=np.array([EA(t,k) for k in np.interp(_s,np.linspace(.1,.9,5),range(5))]); A=np.stack([CC[0]+(RW+off)*np.cos(_aa),CC[1]+(RW+off)*np.sin(_aa)],-1); B=np.stack([np.full(NW,X1+off),_yb],-1); return A+(B-A)*e[:,None]
strip=lambda t,off,*z:np.stack([np.c_[wall(t,off),np.full(NW,q)] for q in z])
# ================= 진열대: 휜 중심을 축으로 오른쪽으로 돌아 나간다
RHO=Keys((.20,0),(1.18,-88.,bez(.46,.62)),(1.5,-120,LIN)); DISP=lambda t:TR((*CC,0))@RX(float(RHO(t)))@TR((-CC[0],-CC[1],0))
SWEEP=Keys((.34,12.),(.76,-104.,bez(.34,.85)))
def dist(p,u,l):
    t=u*SEC; e=C_.eye; q=C_.hull(p); d=q-e; a=np.degrees(np.arctan2(d[...,1],d[...,0])); D=np.radians(a-float(SWEEP(t)))*np.maximum(np.hypot(d[...,0],d[...,1]),.3)
    for k in range(5):
        M_=np.array(fr(t,k).inverted()); r=(p@M_[:3,:3].T)+M_[:3,3]; e_=EA(t,k); hw=(rad(abs(U[k][0][0]-U[k][0][1]))*RW*(1-e_)+abs(U[k][1][0]-U[k][1][1])*e_)/2; m=(np.abs(r[...,1])<hw+.02)&(r[...,0]>-1.35)&(r[...,0]<1.5)&(p[...,2]>.0)&(p[...,2]<3.385)&(p[...,1]>.5)&~((p[...,1]<1.02)&(p[...,0]<X1-.12))&~((p[...,1]<2.12)&(p[...,0]<8.2)); D=np.where(m,np.clip((t-TK[k])/.07,-1.2,1.2)*SOFT_EDGE,D)
    if l=='A' and t<1.5: r=np.hypot(p[...,0]-CC[0],p[...,1]-CC[1]); w=(np.degrees(np.arctan2(p[...,1]-CC[1],p[...,0]-CC[0]))-float(RHO(t))+180)%360-180; D=np.where((r>6.72)&(r<8.22)&(w>-70.5)&(w<-23.)&(p[...,2]>.025),-9.,D)
    return D
# ================= 동전
RC,ZR,GAP_=.121,.141,.275; DA=.27                                                                   # 반지름, 구를 때의 높이, 한 줄에서 앞뒤 사이, 떨어지는 초
RUN=lambda t:float(bez(.44,.80,0,.92)(np.clip((t-.20)/1.06,0,1)))                                  # 줄이 굴러간 정도
QF=fr(1.04,1); QC=np.array(QF.translation[:2]); QD=np.array((QF.to_3x3()@Vector((1,0,0)))[:2]); QL=np.array([-QD[1],QD[0]])
class Coin:
    """한 줄에 다섯 닢씩 앞뒤로 GAP_ 만큼 떨어져 함께 구른다. 먼저 떨어지는 것이 앞에 선다"""
    def __init__(s,c0,a,rank,i,n,lane,lat):
        s.c0=np.array(c0,'f8'); s.t0=.04+.020*rank; e=np.array([math.cos(a),math.sin(a)]); s.d=Vector((-e[0],-e[1],0)); tau=np.array([-e[1],e[0]]); s.w=Vector((0,0,1)).cross(s.d); P1=CC+e*(6.60-.17*lane)-tau*.45; far=float(np.linalg.norm(QC-P1)); q=np.linspace(0,1,300)[:,None]; Q1=QC+QL*lat; B=(1-q)**3*P1+3*q*(1-q)**2*(P1+tau*(1.5+far*.22))+3*q*q*(1-q)*(Q1-QD*(1.3+far*.22))+q**3*Q1; lq=float(np.linalg.norm(np.diff(B,axis=0),axis=1).sum()); s.p=np.concatenate([B,Q1+QD*np.linspace(.02,1.6,60)[:,None]]); s.l=np.r_[0,np.cumsum(np.linalg.norm(np.diff(s.p,axis=0),axis=1))]; g=np.gradient(s.p,axis=0); s.h=np.unwrap(np.arctan2(g[:,1],g[:,0]))-math.atan2(tau[1],tau[0]); s.l0=(n-1-i)*GAP_; s.go=lq+1.0; s.end=lq+.95; s.ld=s.l0+RUN(s.t0+DA)*s.go
    def at(s,t):
        q=(t-s.t0)/DA; l=s.l0+RUN(t)*s.go
        if q<=0: return Matrix.Identity(4)
        if l>s.end: return TR((0,0,-9))
        x=float(bez(.40,.55)(min(q,1))); xy=np.array([float(np.interp(l,s.l,s.p[:,k])) for k in(0,1)]); xy=s.c0[:2]+(xy-s.c0[:2])*x; z=s.c0[2]-(s.c0[2]-ZR)*float(np.clip((q-.34)/.66,0,1))**2
        return TR((xy[0],xy[1],z))@RX(math.degrees(float(np.interp(l,s.l,s.h)))*x)@Matrix.Rotation(max(l-s.ld,0)/RC,4,s.d)@Matrix.Rotation(pi/2*float(S(.20,1,q)),4,s.w)@TR(tuple(-s.c0))
# ================= 묶인 메시를 조각마다 움직인다: 메시를 가르지 않아 나뭇결이 정지 화면과 같게 남는다
class Skin:
    """group(조각 가운데(n,3), 조각 크기(n,3), 재질 이름 목록) → 묶음 번호(움직이지 않으면 -1). layer 를 주면 그 겹에만 보이는 사본을 만든다(off=그 물건이 있는 방까지의 거리)"""
    l=''; c=1
    def __init__(s,C,o,group,layer=None,off=O3i):
        s.X=np.array(C.inv@o.matrix_world); s.Xi=np.linalg.inv(s.X); me=o.data; n=len(me.vertices); f=islands(me); tot=get(me.polygons,'loop_total',len(me.polygons),1,'i4'); s.v=np.zeros(n,int); s.v[get(me.loops,'vertex_index',len(me.loops),1,'i4')]=np.repeat(f,tot); s.P=get(me.vertices,'co',n,3,'f4').astype('f8')@s.X[:3,:3].T+s.X[:3,3]; m=int(s.v.max())+1; lo=np.full((m,3),1e9); hi=-lo; np.minimum.at(lo,s.v,s.P); np.maximum.at(hi,s.v,s.P); mi=np.zeros(m,int); mi[f]=get(me.polygons,'material_index',len(me.polygons),1,'i4'); s.C=(lo+hi)/2; s.g=np.asarray(group(s.C,hi-lo,[me.materials[i].name for i in mi]),int); s.dirty=False
        if layer:
            q=o.copy(); q.data=me.copy(); q.name='mo_sk_'+o.name; bpy.context.scene.collection.objects.link(q); C.clones.add(q); q.hide_render=True; h=Put(); h.o,h.l,h.on=q,layer,True; C.helpers.append(h); C._link(o,q,C._lit()); s.src,s.cp,s.off=q,q,off@(C.inv@o.matrix_world)
        else: s.src,s.cp=o,None
        s.o=bpy.data.objects.new('mo_skin',bpy.data.meshes.new('mo_skin')); bpy.context.scene.collection.objects.link(s.o); s.o.hide_render=True; C.clones.add(s.o); C.helpers.append(s)
    def _put(s,P): s.src.data.vertices.foreach_set('co',((P-s.X[:3,3])@np.linalg.inv(s.X[:3,:3]).T).astype('f4').ravel()); s.src.data.update()
    @property
    def on(s): return False
    @on.setter
    def on(s,v):
        if s.dirty: s._put(s.P); s.dirty=False
    def set(s,C,T):
        """T: 묶음 번호 → 행렬(그 물건이 있는 방의 층 좌표) 또는 None(감춤)"""
        P=s.P.copy(); k=s.g[s.v]
        for g,L in T.items():
            m=k==g
            if m.any(): P[m]=P[m]+np.array([0,0,-20.]) if L is None else P[m]@np.array(L)[:3,:3].T+np.array(L)[:3,3]
        s._put(P); s.dirty=True; s.cp and C.move([s.cp],s.off)
G={}
def setup(C):
    global C_; C_=C; G.clear(); D=bpy.data.objects; A=C.find('kipf_',room=0); nm=lambda o,*n:o.name.startswith(tuple('kipf_'+q for q in n)); polar=lambda c:(np.hypot(c[:,0]-CC[0],c[:,1]-CC[1]),np.degrees(np.arctan2(c[:,1]-CC[1],c[:,0]-CC[0])))
    unit=lambda a:np.select([a>U[0][0][1],a>U[1][0][1],a>U[2][0][1],a>U[3][0][1]],[0,1,2,3],4)
    # ---- 앞 방: 진열대(8), 벽 조각(0..4), 붙박이(-1)
    def ga(c,s,m): r,a=polar(c); big=s[:,:2].max(1)>4; return np.where((r<8.4)|big&(c[:,2]>2.95)|big&(c[:,2]<.09)&np.array([q=='kipf_led' for q in m]),8,np.where(big,-1,unit(a)))
    G['sk']=[Skin(C,D[n],ga) for n in('kipf_cab','kipf_r1m','kipf_r1l')]; [print(q.src.name,np.unique(q.g,return_counts=True)) for q in G['sk']]
    G['carc']=D['kipf_cabin']; pl=C.split('kipf_cabin','mo_niche',mat='kipf_plas'); G['ni']=[pl]+[o for o in A if nm(o,'bshelf','batt','cryst')]; G['disp']=[o for o in A if nm(o,'plinth','bottle','disc','ring','cap','cube','line','slider','beam','port','tong','cable') and o.name!='kipf_portal']; cn=[o for o in A if nm(o,'coins')]
    C.only([q.src for q in G['sk']]+[G['carc']]+G['ni']+G['disp']+cn,'A'); C.keep(G['ni']+G['disp']); print('진열대',len(G['disp']),'칸',len(G['ni']))
    # ---- 동전
    G['coin']=[]; lat=[(.42,.62),(-.30,-.46,-.62),(-.84,-1.0)]; k=0
    for o in sorted(cn,key=lambda o:-math.atan2(C.center(o)[1]-CC[1],C.center(o)[0]-CC[0])):
        co=lambda c,s,m:np.where([q=='kipf_coin' for q in m],100+np.arange(len(m)),8); sk=Skin(C,o,co); i=np.nonzero(sk.g>=100)[0]
        if len(i): i=i[np.argsort(-sk.C[i,2])]; w=lat[k]; a=math.atan2(*(sk.C[i[0],:2]-CC)[::-1]); cs={100+int(j):Coin(sk.C[j],a,r_,r_//len(w),len(i)//len(w),r_%len(w),w[r_%len(w)]) for r_,j in enumerate(i)}; k+=1; sb=Skin(C,o,co,'B',Matrix.Identity(4)); G['coin'].append((sk,sb,cs))
        else: G['coin'].append((sk,None,{}))
    print('동전',[len(q[2]) for q in G['coin']])
    # ---- 다음 방: 작은 서랍들(0..4), 벽 끝의 옆판(5), 위아래 띠(6), 붙박이(-1)
    def gb(c,s,m):
        y=c[:,1]; k=np.select([y>8.3,y>5.8,y>5.8-4*qb,y>5.8-8*qb],[0,1,2,3],4); x=c[:,0]; thin=(s[:,1]<.6)&(s[:,0]<.1)&(c[:,2]>.10)&(c[:,2]<3.3)&(x<Z.XF+.06)&(y>.46)&(y<10.55); return np.where(thin,k,np.where((x>Z.XF+.06)&(y>10.5)|(s[:,2]>2.5)&(y>10.5),5,np.where((np.abs(x-Z.XF)<.2)&(s[:,1]>5),6,-1)))
    w=[D['kipf_r2w'],D['kipf_r2m']]; C.only(w,'B'); G['sb']=[Skin(C,o,gb) for o in w]; G['sa']=[Skin(C,o,lambda c,s,m:np.where((gb(c,s,m)>=0)&(gb(c,s,m)<5),gb(c,s,m),9),'A') for o in w]; [print(q.src.name,np.unique(q.g,return_counts=True)) for q in G['sb']]
    dr=C.find('kipf_dr',room=1); G['fr']=[o for o in dr if len(o.name.split('.')[0])<=len('kipf_dr11') and o.name.split('.')[0][7:].isdigit()]; G['ct']=[o for o in dr if o not in G['fr']]; C.only(G['ct'],'B'); C.dup(G['fr']); C.keep(dr); G['bk']=[D['kipf_r2d']]; C.only(G['bk'],'B'); print('앞판',len(G['fr']),'속',len(G['ct']))
    # ---- 문짝의 속판, 벽의 띠, 뒤의 어둠
    G['bd']=[]
    for k in range(5): (a,b),(y0,y1)=U[k]; w_=min(rad(abs(a-b))*RW,abs(y0-y1))-.03; g=Z.G(); g.b(-.012,.012,-w_/2,w_/2,.115,3.12,'kipf_dark'); o=bpy.data.objects.new(f'mo_bd{k}',g.mesh(f'mo_bd{k}')); bpy.context.scene.collection.objects.link(o); G['bd'].append(C.put(type('W',(),{'obj':lambda s,n,o=o,**q:o})(),f'mo_bd{k}'))
    g=Z.G(); g.b(X1-.14,17.8,.50,.56,.02,3.5,'kipf_wav'); o=bpy.data.objects.new('mo_wp',g.mesh('mo_wp')); bpy.context.scene.collection.objects.link(o); G['wp']=C.put(type('W',(),{'obj':lambda s,n,o=o,**q:o})(),'mo_wp')      # 벽이 다 펴지기 전에 그 끝 너머로 맨 창이 보이지 않게 하는 나무 판(정지 화면에서는 벽 뒤)
    fl=lambda g:(g.o.data.polygons.foreach_set('use_smooth',np.zeros(len(g.o.data.polygons),bool)),g)[1]; gr=lambda n,k,m,l,w=NW:fl(C.grid(n,k,w,M[m],layer=l))
    G['st']=[(gr('mo_a0',2,'kipf_blk','A'),-.004,(.02,.10)),(gr('mo_a1',2,'kipf_met','A'),-.02,(3.14,3.22)),(gr('mo_a2',2,'kipf_wad','A'),.018,(3.215,3.36)),(gr('mo_b0',2,'kipf_metd','B'),-.012,(.02,.097)),(gr('mo_b1',2,'kipf_figh','B'),-.03,(3.246,3.319)),(gr('mo_b2',2,'kipf_dark','B'),-.018,(3.318,3.40))]; G['bx']=gr('mo_bx',2,'kipf_dark','AB',NW+2); G['tp']=gr('mo_tp',2,'kipf_dark','AB'); G['cp']=[gr(f'mo_cp{i}',2,'kipf_wad','A',2) for i in(0,1)]
def pose(C,u):
    t=C.t; R=DISP(t); T={k:MA(t,k) for k in range(5)}; T[8]=R; out=t>1.5
    for q in G['sk']: q.set(C,{k:None if k<5 and SPIN[k](t)>120 else L for k,L in T.items()})
    C.show(G['carc'],t<.36); C.move(G['ni'],T[0]); C.move(G['disp'],R); C.show(G['disp'],not out)
    for a,b,cs in G['coin']:
        L={k:c.at(t) for k,c in cs.items()}; a.set(C,{**L,8:R}); b and b.set(C,{**L,8:None})
    done=t>=1.53; B_={k:O3@MB_(t,k)@O3i for k in range(5)}
    d=wall(t,0)[0]-np.array([X1,10.55])
    for q in G['sb']: q.set(C,{**B_,5:TR((d[0],d[1],0)),6:Matrix.Identity(4) if done else None})
    for q in G['sa']: q.set(C,{**{k:B_[k] if SPIN[k](t)>70 else None for k in range(5)},9:None})                      # 뒷면은 문짝이 웬만큼 돈 뒤에(다음 방의 짝이 조금 넓어 끝에서 비어져 나온다)
    C.move(G['fr'],B_[1]); C.show(G['ct'],t>=1.46); C.show(G['bk'],done)
    for k,o in enumerate(G['bd']): C.move([o],fr(t,k)@RX(float(SPIN[k](t)))); C.show(o,not done and SPIN[k](t)>5)
    C.show(G['wp'],not done)
    if t>=.36 and not done:
        for g,o,z in G['st']: g.set(strip(t,o,*z))
        dp=.60+.85*s1(.37,.56,t); a,b=wall(t,.04),wall(t,dp); [g.set(np.stack([np.c_[np.stack([wall(t,.022)[i],wall(t,dp+.01)[i]])+(a[i]-a[j])/np.linalg.norm(a[i]-a[j])*.006,np.full(2,z)] for z in(.02,3.36)])) for g,i,j in((G['cp'][0],0,1),(G['cp'][1],-1,-2))]; p=np.concatenate([a[:1],b,a[-1:]]); G['bx'].set(np.stack([np.c_[p,np.full(NW+2,z)] for z in(.0,3.37)])); G['tp'].set(np.stack([np.c_[a,np.full(NW,3.365)],np.c_[b,np.full(NW,3.365)]]))
