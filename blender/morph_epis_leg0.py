"""스마트농업(EPIS_0) → 청년농지원(EPIS_1): 딸기 재배대의 흙이 깊어져 땅의 단면이 되고, 딸기가 달렸던 자리에서 알뿌리가 뿌리를 내린다
유리 온실이 접이식 온실처럼 틀끼리 포개지며 안쪽으로 물러나고, 뒤의 재배대들도 레일을 타고 따라 들어간다. 맨 앞 재배대만 남아 둥글게 휜다
→ 열매가 흙으로 거두어지고, 홈통이 흙을 늘이며 바닥까지 내려앉아 켜가 드러난다(겉흙, 황토, 진흙, 자갈) → 홈통이 놓이던 폭이 뒤로 넓어져 풀밭이 되고 알뿌리에서 뿌리가 내려가고 꽃이 핀다
→ 언덕의 굽이를 따라 하늘막과 천 살이 앞에서 안쪽으로 펼쳐지고, 바닥은 벽돌이 한 줄씩 놓이며 바뀐다
  python morph2.py morph_epis_leg0 strip"""
from morph2 import *
import inst_epis as EP
K='EPIS'; I0=0; SEC=2.62; OFF=(18.,0.); SOFT_EDGE=.05; pi=math.pi
HC=np.array([EP.HC[0]-18.,EP.HC[1]]); HR=EP.HR; HS0,HS1,HB0=EP.HS0,EP.HS1,EP.HB0                       # 굽은 단면의 중심(앞 방 좌표)과 반지름, 양 끝, 아래 높이
X0_,X1_=4.80,EP.RX1; YR=EP.ROW[0][0]; TB_=EP.BZ                                                        # 앞 재배대의 두 끝, 줄, 높이
# ================= 다음 방에 원래 있는 동작(뿌리 → 싹 → 꽃)을 빨리 돌린다: 3.75 초에는 아무것도 없고 10.7 초에 다 핀다
KB=Keys((1.02,3.76),(2.50,11.0,bez(.28,.72)),(2.62,11.95))
clock=lambda C,u:(0.,min(float(KB(u*SEC))-12.,0.) if u*SEC>1.0 else -8.24)
# ================= 시간표. l 은 단면을 따라 앞 끝 0 → 안쪽 끝 1
W0=Keys((.30,0),(1.14,1,bez(.42,.36)))                                                                # 곧은 재배대 → 언덕의 굽이
DP=Keys((.62,0),(1.36,1,bez(.42,.40)))                                                                # 흙의 깊이
FW=Keys((.78,0),(1.66,1,bez(.36,.40)))                                                                # 풀밭의 폭
GH=Keys((.10,1),(1.02,.012,bez(.46,.42)))                                                             # 온실이 포개진 정도(길이의 배율)
PHI=Keys((1.02,238),(2.40,334,bez(.36,.50)))                                                         # 하늘막과 천 살이 펼쳐진 방위각(언덕 중심 둘레)
RF=Keys((1.26,-.1),(2.30,13.5,bez(.40,.62)))                                                          # 바닥: 단면에서 방 쪽으로 온 거리
LG=.16; lw=lambda l,t:W0(t-LG*.6*l); ld=lambda l,t:DP(t-LG*l); lf=lambda l,t:FW(t-LG*l)
arc=lambda s,y:np.stack([HC[0]+(HR-y)*np.sin(s/HR),HC[1]-(HR-y)*np.cos(s/HR)],-1)
htop=lambda s:np.asarray(EP.htop(s)); L_=lambda s:np.clip((np.asarray(s,'f8')-HS0)/(HS1-HS0),0,1)
line=lambda s,y:np.stack([X0_+(np.asarray(s,'f8')-HS0)/(HS1-HS0)*(X1_-X0_),YR+.15+np.asarray(y,'f8')],-1)
def base(s,y,t):
    """단면을 따라 s, 보는 쪽으로 y 인 점의 평면 자리"""
    w=lw(L_(s),t); A=line(s,y); B=arc(s,y); return A+(B-A)*w[...,None]
def top(s,t): w=lw(L_(s),t); return TB_*(1-w)+htop(s)*w
def unbend(v):
    """다음 방 굽은 자리(앞 방 좌표로 옮긴 것) → (s, y, z)"""
    dx,dy=v[:,0]-HC[0],HC[1]-v[:,1]; return np.arctan2(dx,dy)*HR,HR-np.hypot(dx,dy),v[:,2]
# ================= 경계
def wedge(p,t):
    """언덕 중심 둘레로 앞에서 안쪽까지 펼쳐진 곳(m)"""
    dx,dy=p[...,0]-HC[0],p[...,1]-HC[1]; r=np.hypot(dx,dy); a=np.degrees(np.arctan2(dy,dx))%360; return np.radians(float(PHI(t))-a-np.clip((r-10.)*8,0,5.65))*np.maximum(r,1.)
def dist(p,u,l,pa):
    t=u*SEC; x,y,z=p[...,0],p[...,1],p[...,2]
    if t>2.42: return np.zeros(x.shape)+9.
    r=np.hypot(x-HC[0],y-HC[1]); R=float(RF(t)); n=EP; R=np.floor(R/.122)*.122+.122*np.clip((R/.122%1)*2.2,0,1) if R>0 else R; fl=R-np.abs(HR-.30-r); w=wedge(p,t); hall=(s1(1.35,2.40,t)-.5)*2*SOFT_EDGE                 # 통로는 두 방이 같으므로 빛만 옮겨 간다
    d=np.where((z<.16)&(r<HR+.1),fl,w); d=np.where((z>=.16)&(r<HR+.02)&(z<2.6),np.minimum(w,fl-.6*(z-.16)),d); return np.where(y>11.32,hall,d)
def layers(u): t=u*SEC; return 'A' if t<1.04 else 'B' if t>2.42 else 'AB'
# ================= 사본
def follow_(C,o,layer='AB',room=1):
    q=o.copy(); g=bpy.context.evaluated_depsgraph_get(); q.data=o.data.copy(); q.name='mo_w_'+o.name; bpy.context.scene.collection.objects.link(q); C.clones.add(q); q.hide_render=True; h=Put(); h.o,h.l,h.on=q,layer,True; C.helpers.append(h); C._link(o,q,C._lit()); q.matrix_world=C.F; X=np.array(C.inv@o.matrix_world); v=get(q.data.vertices,'co',len(q.data.vertices),3,'f4').astype('f8')@X[:3,:3].T+X[:3,3]-np.array([18.*room,0,0]); return q,v,h
def put(q,P): q.data.vertices.foreach_set('co',np.asarray(P,'f4').ravel()); q.data.update()
def setup(C):
    global C_; C_=C; D=bpy.data.objects; f0=lambda *n:C.find(*n,room=0); f1=lambda *n:C.find(*n,room=1); y1=lambda c:(np.abs(c[:,1]-YR)<.34)
    # ---- 앞 방: 온실
    C.act(f0('epis_gframe','epis_gglass','epis_vent','epis_pleat','epis_lead','epis_wire','epis_glamp'),size=[(.10,(1,1,1)),(1.02,(.012,1,1),bez(.46,.42))],pivot=(17.6,0,0),show=(None,1.30))
    C.act(f0('epis_gback'),show=(None,None)); bench=D['epis_bench']; hang=C.split(bench,'mo_hang1',where=lambda c:y1(c)&(c[:,2]>TB_+.05)); C.tr=C.split(bench,'mo_trough',where=lambda c:y1(c)&(c[:,2]<TB_+.05)); C.act([hang],size=[(.10,(1,1,1)),(1.02,(.012,1,1),bez(.46,.42))],pivot=(17.6,0,0),show=(None,.98))
    rows=[]
    for yc,a0 in EP.ROW[1:]:
        O=[o for o in f0('epis_pl','epis_seg') if abs(C.center(o)[1]-yc)<.32 and not o.name.startswith('epis_pleat')]+[q for q in(C.split(bench,'mo_row',where=lambda c:np.abs(c[:,1]-yc)<.34),) if q]; k=Keys((.10,0),(1.02,1,bez(.46,.42))); C.act(O,pos=lambda t,k=k,a0=a0:np.array([(17.9-a0)*.988*float(k(t)),0,0]),show=(None,1.02)); rows+=O
    print('뒤 재배대',len(rows),flush=True)
    # 앞 재배대: 홈통은 점마다, 포기와 송이는 통째로 굽이를 따라간다
    q,v,h=follow_(C,C.tr,'A',0); C.trq=(q,v,h); C.hide0=[C.tr]; C.pl=[]
    for o in f0('epis_pl','epis_truss','epis_trussf','epis_seg'):
        if o in rows or o.name.startswith('epis_pleat') or abs(C.center(o)[1]-YR)>.36: continue
        m=C.inv@o.matrix_world; p=m.translation; C.pl.append((o,HS0+(p.x-X0_)/(X1_-X0_)*(HS1-HS0),p.y-YR-.15,p.z-TB_,p.copy(),o.name.startswith('epis_pl'))); C.keep([o])
    print('앞 재배대의 포기와 송이',len(C.pl),flush=True)
    # ---- 다음 방: 흙 단면, 돌, 땅, 풀, 들꽃
    C.hide1=[]; C.w=[]
    for n,k in(('epis_soil','face'),('epis_pebble','face'),('epis_field','land'),('epis_lawn','land'),('epis_wild','land')):
        o=D[n]; q,v,h=follow_(C,o); s,y,z=unbend(v); C.w.append((q,h,k,s,y,z)); C.hide1.append(o); print(n,len(v),flush=True)
    C.item=[]
    for o in f1('epis_bulb','epis_root','epis_leaf','epis_stem','epis_fl'):
        if o.name.startswith('epis_flo') or o.type!='MESH': continue
        b=C.bounds(o); c=(b.min(0)+b.max(0))/2; bulb=o.name.startswith('epis_bulb'); C.item.append([o,None,bulb,o.name.startswith('epis_root'),None])
    ROOT={o.name[9:]:o for o,*_ in C.item if o.name.startswith('epis_bulb')}
    for i in C.item:
        o=i[0]; n=o.name; k=next((q for q in ROOT if n in(f'epis_root{q}',f'epis_leaf{q}',f'epis_stem{q}',f'epis_fl{q}',f'epis_bulb{q}')),None); c=C.center(ROOT[k]) if k else C.center(o); s,y,z=unbend((c-np.array([18.,0,0]))[None]); i[1]=(float(s[0]),float(y[0]),float(z[0])); i[4]=(C.inv@D[f'epis_stem{k}'].matrix_world).translation if k and int(k)>=EP.NFL and n[5:7] in('le','st','fl') else None
    O=[i[0] for i in C.item]; C.keep(O+C.hide1+C.hide0); C.dup(O); C.it=O; print('알뿌리와 꽃',len(O),flush=True)
    b=MB(); b.b(-.022,.022,15.06,15.11,.03,4.96,M['epis_ash']); C.hem=C.put(b,'mo_hem',layer='AB')                                # 하늘막의 앞머리: 막대가 끌고 나온다
def pose(C,u):
    t=C.t; a=math.radians(float(PHI(t))-5.65); C.show(C.hem,1.05<t<2.42 and math.degrees(a)<308); C.hem.matrix_world=C.F@TR((HC[0],HC[1],0))@Matrix.Rotation(a-pi/2,4,'Z'); C.show(C.hide0,False); q,v,h=C.trq; h.on=t<1.5
    if h.on:
        s=HS0+(v[:,0]-X0_)/(X1_-X0_)*(HS1-HS0); l=L_(s); d=ld(l,t); P=base(s,v[:,1]-YR-.15,t); z=top(s,t)+v[:,2]-TB_-np.maximum((top(s,t)-HB0)*d-.13,0)*S(0,.12,d)-.22*S(1.34,1.5,t-LG*l*.3); put(q,np.concatenate([P,z[:,None]],1))
    for o,s,y,dz,p,plant in C.pl:
        l=float(L_(s)); w=float(lw(l,t)); b=base(np.array([s]),np.array([y]),t)[0]; zt=float(top(np.array([s]),t)[0])
        if plant: k=1-float(S(1.02,1.42,t-LG*l)); dd=0.
        else: k=1-float(S(.42,.86,t-LG*l)); dd=-.16*(1-k)
        C.show(o,k>.01)
        if k>.01: b=base(np.array([s]),np.array([y+dd]),t)[0]; C.move([o],TR((b[0],b[1],zt+dz))@Matrix.Rotation(s/HR*w,4,'Z')@Matrix.Scale(k,4)@TR(-p)); plant or EP.paint(o,float(1-S(.34,.70,t-LG*l)))
    end=t>2.50; C.show(C.hide1,end); on=t>.55 and not end
    for q,h,k,s,y,z in C.w:
        h.on=on
        if not on: continue
        l=L_(s); d=ld(l,t); T=top(s,t); H_=htop(s)
        if k=='face': y_=-.050*(1-S(.05,.45,d))+y*S(.05,.45,d); P=base(s,y_,t); put(q,np.concatenate([P,(T-(H_-z)*np.maximum(d,.075))[:,None]],1))
        else: f=lf(l,t); g=H_+EP.hrise(y); f0=np.maximum(f,.045); yy=y*f0-.03*(1-f); gz=S(.02,.55,f); P=base(s,yy,t); P[:,1]=np.minimum(P[:,1],11.06); put(q,np.concatenate([P,(T+EP.hrise(y)*f+(z-g)*gz-.012*(1-f))[:,None]],1))
    for o,(s,y,z),bulb,root,st in C.item:
        l=float(L_(s)); d=float(ld(l,t)); k=float(S(.42,.92,d)) if bulb else 1.; g=float(HEAVE(np.clip((t-1.24-LG*l)/.70,0,1))) if st else 1.; vis=not(t<.8) and k>.02 and g>.01; C.show(o,vis)
        if not vis or end: continue
        w=float(lw(l,t)); P=base(np.array([s]),np.array([y]),t)[0]; Q=arc(np.array([s]),np.array([y]))[0]; T=float(top(np.array([s]),t)[0]); H_=float(htop(s)); c=Vector((Q[0]+18,Q[1],z)); C.move([o],TR((P[0]-Q[0],P[1]-Q[1],T-H_+(H_-z)*(1-max(d,.075))))@(TR(c)@Matrix.Diagonal((k,k,k*(max(d,.06) if root else 1.),1))@TR(-c) if st is None else TR(st)@Matrix.Diagonal((.35+.65*g,.35+.65*g,max(g,1e-3),1))@TR(-st)))
    for d,o,X in C.D: d.color=o.color
