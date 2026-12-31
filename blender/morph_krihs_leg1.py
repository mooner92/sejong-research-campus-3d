"""도시재생·정비(KRIHS_1) → 부동산시장정책(KRIHS_2): 한 곳을 누르면 둘레가 부푼다(풍선효과)
창의 불이 꺼지고 문이 닫힌다 → 연두 누름틀이 기운 채 앞 모서리부터 천장을 나와, 건물 꼭대기의 연두 수평실에 모서리를 맞춰 얹히고 멈칫한다 → 틀이 붙은 채 건물을 바닥 속으로 눌러 내린다
→ 눌린 만큼 보도블록 사이에서 납작한 나무판이 돋아 집으로 부풀고, 틀에서 가까운 줄부터 봉을 타고 오른다. 보도는 밀려나 넓은 흰 받침이 되고, 평평하던 천장은 칸마다 박공으로 기운다 → 기운 천장 밑으로 배어 나온 나머지 틀 둘이 떨어져 내려와 집 위에 떠 선다
누르는 빠르기(P)와 부푸는 빠르기가 한 곡선에 묶여 있다
  python morph2.py morph_krihs_leg1 strip"""
from morph2 import *
from mathutils import Quaternion
import inst_krihs as KR
from morph_kiep_edge import mend,clean
from morph_krihs_leg0 import cp,at,D,grow,twin,write,bands,UP,pane
K='KRIHS'; I0=1; SEC=2.5; OFF=(18.,0.); SOFT_EDGE=.06; pi=math.pi
BX,BY=KR.BX,KR.BY; X1,Y1=BX+KR.n_(KR.NY),BY-KR.n_(KR.NX); ZTOP=KR.zc(1,KR.NU)+.125                # 건물 모서리와 끝, 꼭대기(앞 방 좌표)
PU,PV=KR.pmid(0); PZ=KR.plane(PU,PV); PU-=18.; REST=PZ+KR.press(0,I.T0); BACK=Keys((0,0),(2.15,1,lambda x:x+.07*(1-np.exp(-np.asarray(x,'f8')/.07))*(1-np.asarray(x,'f8')))); BOT=.389                 # 누름틀: 가운데, 정지 화면의 높이, 틀 밑면
TOUCH=ZTOP-BOT; SHX,SHY=BX-.075-(KR.pbox(0)[0]-18.),BY+.075-KR.pbox(0)[3]                         # 닿을 때는 틀의 모서리가 실의 모서리에 겹친다
EO=lambda x:1-(1-np.clip(x,0,1))**2.2
COME=Keys((.0,.66),(.38,0,bez(.30,.55)))                                                         # 틀의 앞 모서리가 천장에서 내려온다
LEVEL=Keys((.27,0),(.43,1,bez(.45,.60)))                                                          # 기운 채 내려온 틀이 앞 모서리부터 닿고 나머지가 얹힌다
P=Keys((.50,0),(1.64,1,bez(.52,.42)))                                                             # 누름 0..1. 모든 것이 이 곡선을 따른다
DROPZ=TOUCH-REST
def bump(t): return .035*float(pulse(t,.40,.20))                                                  # 닿는 순간 건물이 한 번 눌린다
def sink(t): return DROPZ*float(P(t))+bump(t)+1.45*float(S(1.34,1.80,t))                          # 건물이 내려간 깊이
SL=.075
def wall(t):
    """거꾸로 넘길 때(back): 건물이 솟지 않고, 들려 올라가는 틀 바로 밑에서 한 켜씩 쌓인다. 모퉁이에서 쌓인 높이"""
    return ZTOP-.03-DROPZ*float(P(t))-1.50*float(S(.95,1.68,t))+1.50*(1-float(S(.28,.60,t)))
def swell(t,lag):
    """부푼 정도 0..1. 눌림을 lag 초 늦게 따라간다"""
    return SOFT(np.clip((P(np.asarray(t)-lag)-.20)/.80,0,1))
SETTLE=lambda t:float(S(1.76,2.08,t)-S(2.09,2.42,t))                                              # 다 부푼 판이 한 번 가볍게 가라앉는다
RF=Keys((.80,-1.1),(1.12,4.2,bez(.35,.7)),(1.55,8.5,LIN),(2.22,21.,bez(.3,.6)))
SW=Keys((.62,0),(1.40,1,bez(.42,.40)))                                                            # 보도 → 흰 받침
ztop=lambda t:.125+(.24-.125)*float(SW(t))
# ================= 누름틀. 건물이 눌려 내려가는 동안에는 모서리를 실의 모서리에 맞춘 채 붙어 있고, 집들이 부풀 때 제자리(집 사이)로 옮겨 간다
SLIDE=lambda t:1-float(S(.27,.86,P(t)))
CN=Vector((KR.pbox(0)[0]-18-PU,KR.pbox(0)[3]-PV,0)); CN.z=KR.SL[0]*CN.x+KR.SL[1]*CN.y+BOT           # 틀의 앞 모서리(제 좌표)
SLOPE=Vector((-KR.SL[0],-KR.SL[1],1)).normalized(); LEV=SLOPE.rotation_difference(Vector((0,0,1))); ID=Quaternion((1,0,0,0))
def plate0(t):
    """(다음 방 자세, 반듯한 정도)"""
    p=float(P(t)); g=SLIDE(t); B=TR((PU+18+SHX*g,PV+SHY*g,REST+DROPZ*(1-p)-bump(t)+.4)); L=LEV.to_matrix().to_4x4()
    if t>=.50: k=1-s1(.40,.84,p); return B@ID.slerp(LEV,k).to_matrix().to_4x4()@TR((0,0,-.4)),k
    k=float(LEVEL(t)); W=(B@L@TR((0,0,-.4)))@CN; return TR(W+Vector((0,0,float(COME(t)))))@ID.slerp(LEV,k).to_matrix().to_4x4()@TR(-CN),k
def hang(k,t):
    """나머지 틀 둘: 기우는 천장 판에 붙어 있다가 떨어져 내려와 제 기울기로 뜬다"""
    a,b=KR.pmid(k); w=float(Keys((1.44+.09*(k-1),0),(2.12+.09*(k-1),1,bez(.38,.34)))(t)); q=t-float(GLAG(a-18-1.35)); an=math.tan(math.radians(TH_-(TH_+1.)*float(GROT(q)))); sy=1 if b<5.7 else -1
    h=lambda s: .35-.40*float(SOFT((t-s-.05*(k-1))/.20)); lo,hi=h(1.04),h(1.17)                    # 판의 처진 쪽 변부터 나무 판 밑으로 배어 나온다(한꺼번에 나타나지 않게)
    z0=6.15+float(GUP(q))-abs(b-5.7)*an+(lo+hi)/2; an-=(lo-hi)/2.76; z1=KR.plane(a,b)+KR.press(k,I.T0)+.42
    R0=SLOPE.rotation_difference(Vector((0,-sy*an,1)).normalized()); return TR((a,b,z0+(z1-z0)*w))@R0.slerp(ID,s1(0,.75,w)).to_matrix().to_4x4()@TR((0,0,-.42))
def wires(m,k):
    """줄은 늘 곧게 선다. 틀이 기운 만큼만 끝을 맞춘다(k=반듯한 정도)"""
    c=m@Vector((0,0,.4)); q=Matrix.Identity(4); q[2][0],q[2][1]=-k*KR.SL[0],-k*KR.SL[1]; return TR((c.x,c.y,c.z-.4))@q
# ================= 집: 보도블록에서 납작한 나무판이 돋아 상자로 부풀고, 봉을 타고 오른다
def puff(s): s=np.asarray(s,'f8'); return S(0,.30,s),.50+.50*S(0,.20,s),np.clip((s-.10)/.90,0,1)**1.12          # 높이, 너비, 오른 정도
# ================= 받침의 바깥 선
ARC=12
def outline(w,ins=0.):
    """(점, 바깥 방향) 보도(둥근 네모)에서 받침(네모)으로"""
    a=np.array([BX-1.70,X1,Y1,BY+1.90,1.05]); b=np.array([KR.FX0-.55-18,KR.FX0+KR.QX*(KR.GX-1)+.55-18,KR.FY0-.55,KR.FY0+KR.QY*(KR.GY-1)+.55,.012]); x0,x1,y0,y1,r=a+(b-a)*w; x0,x1,y0,y1,r=x0+ins,x1-ins,y0+ins,y1-ins,max(r-ins,.002); o=[];n=[]
    for cx,cy,q in((x1-r,y1-r,0),(x0+r,y1-r,1),(x0+r,y0+r,2),(x1-r,y0+r,3)):
        A=(q+np.linspace(0,1,ARC))*pi/2; d=np.stack([np.cos(A),np.sin(A)],-1); o.append(np.array([cx,cy])+r*d); n.append(d)
    return np.concatenate(o),np.concatenate(n)
NO=4*ARC
# ================= 경계
def face(p,t):
    """그 화소의 눈길이 아직 서 있는 건물의 벽을 지나는 거리(없으면 1e9). 창 유리 너머는 거리가 제대로 적히지 않으므로 벽면으로 가린다"""
    e=C_.eye; d=p-e; n=np.maximum(np.linalg.norm(d,axis=-1),1e-6); o=np.full(p.shape[:-1],1e9); top=ZTOP-sink(t); H_=wall(t)-.62
    for a,c,lo,hi in((0,BX,Y1,BY),(1,BY,BX,X1)):
        b=1-a; k=(c-e[a])/np.where(np.abs(d[...,a])<1e-6,1e-6,d[...,a]); s=e[b]+d[...,b]*k; z=e[2]+d[...,2]*k; up=np.minimum(H_-.25*UP(z)-SL*((BY-s) if a==0 else (s-BX)),ZTOP-.02) if C_.back else top; o=np.where((k>0)&(s>lo)&(s<hi)&(z>ztop(t))&(z<up),np.minimum(o,k*n),o)
    return o
TH_=math.degrees(math.atan2(6.15-3.75,5.7)); GROT=Keys((.86,1),(1.66,0,bez(.42,.40))); GUP=Keys((.80,.30),(1.05,.0,SOFT)); GLAG=lambda x:.055*np.abs((np.floor((x-18.2)/1.18)+.5)*1.18+18.2-PU)
def gable(x,y,t):
    """기우는 천장 판의 높이"""
    a=t-GLAG(x); return 6.15+GUP(a)-np.abs(y-5.7)*np.tan(np.radians(TH_-(TH_+1.)*GROT(a)))
def owned(x,y,z,t,zt):
    """다음 방 겹에서 이미 들어와 있는 것(집, 기우는 천장)이 있는 자리. 창살과 유리의 가장자리는 허공에 찍히므로 있을 수 있는 자리만 고른다"""
    o=(np.abs(z-gable(x,y,t))<np.where(y>.90,.14,.07))&(y>.02)&(y<KR.YC-.05)&(x<35.5)&(z<np.where(GUP(t-GLAG(x))<.02,6.4,6.162))
    if t>.90:
        a0,a1,b0,b1=KR.pbox(0); q=np.hypot(np.maximum(np.maximum(a0-18-x,x-a1+18),0),np.maximum(np.maximum(b0-y,y-b1),0)); kz,_,up=puff(swell(t,.02+.062*np.maximum(q-.4,0))); top=zt+.44*kz+np.maximum(KR.plane(x+18,y)+.74-zt,0)*up+.03+.03*(kz>0)      # 지금 집들이 부푼 높이
        o|=(x>23.1)&(x<33.1)&(y>1.3)&(y<10.0)&(z>zt+.005)&(z<top)
    for m in [hang(k,t) for k in(1,2)] if t>1.02 else []: c=m@Vector((0,0,.4)); o|=(np.abs(x-c.x+18)<1.48)&(np.abs(y-c.y)<1.48)&(np.abs(z-c.z)<.72)&(z<6.162)      # 천장에서 내려오는 틀
    return o
def rods(p,pa,k,t):
    """누름틀은 두 겹에 똑같이 있어 어느 겹을 써도 보인다. 다만 1 cm 봉과 줄은 거리가 뒤엣것과 섞여 적히므로, 틀을 지나는 눈길에서는 둘레의 판단(가운뎃값)을 따른다"""
    if p.ndim!=3: return k
    e=np.asarray(C_.eye,'f8')+(18.,0.,0.); db=np.linalg.norm(p-C_.eye,axis=-1); d=(p-C_.eye)/np.maximum(db,1e-6)[...,None]; far=np.maximum(db,np.linalg.norm(pa-C_.eye,axis=-1))+.1; o=np.zeros(k.shape,bool); n=np.array([-KR.SL[0],-KR.SL[1],1.])
    for m in [plate0(t)[0]]+([hang(i,t) for i in(1,2)] if t>1.02 else []):
        I_=np.array(m.inverted()); el=I_[:3,:3]@e+I_[:3,3]; dl=d@I_[:3,:3].T; w=dl@n; s=(.405-el@n)/np.where(np.abs(w)<1e-6,1e-6,w); q=el+dl*s[...,None]; o|=(s>0)&(s<far)&(np.abs(q[...,0])<1.39)&(np.abs(q[...,1])<1.42)
    if not o.any(): return k
    h,w=k.shape; y,x=np.nonzero(o); g=max(1,round(w/530)); k=k.copy(); k[y,x]=np.median(np.stack([k[np.clip(y+a,0,h-1),np.clip(x+b,0,w-1)] for a in range(-g,g+1) for b in range(-g,g+1)]),0); return k
PO=np.array([(BX-.075,Y1+.10),(BX-.075,BY+.075),(X1-.10,BY+.075)])                               # 기준대 셋(방의 것과 같은 자리)
def lines(p,k,t):
    """수평실과 기준대는 가늘어서 뒤 벽의 판단에 묻힌다. 눈길이 그 줄을 지나면 앞 방 겹을 그대로 둔다(집이 앞을 가리면 빼고)"""
    if p.ndim!=3 or t<.30 or t>1.80: return k
    if C_.back: H_=wall(t); z=min(max(H_+.10,.05),KR.ZT1); top=min(max(H_,.05)+.42,5.86); on=H_>-.1
    else: z=KR.ZT1-sink(t); top=5.86-sink(t); on=True
    if not on: return k
    e=np.asarray(C_.eye,'f8'); d=p-e; db=np.linalg.norm(d,axis=-1); d=d/np.maximum(db,1e-6)[...,None]; px=float(np.linalg.norm(d[0,1]-d[0,0])); G_=[((*a,z),(*b,z),.0055) for a,b in zip(PO,PO[1:])]+[((*a,.13),(*a,top),.014) for a in PO]; k=k.copy()
    for a,b,r in G_:
        a,b=np.array(a),np.array(b); L=float(np.linalg.norm(b-a))
        if L<.02 or b[2]<.13: continue
        v=(b-a)/L; n=np.cross(d,v); n2=np.maximum((n*n).sum(-1),1e-9); g=np.abs(n@(a-e))/np.sqrt(n2); ds=(n@np.cross(a-e,v))/n2; w=(n*np.cross(a-e,d)).sum(-1)/n2; k[(g<r+.55*px*ds)&(w>-.02)&(w<L+.02)&(ds>0)&(db>ds-.06)]=0.
    return k
def front(p,u,l,pa):
    if l=='A': return np.ones(p.shape[:-1])                                                       # 두 겹은 아래(B)에서 한 번에 가린다: 유리와 창살은 앞 방의 거리가 제대로 적히지 않는다
    t=u*SEC; e=C_.eye; q,da,_=mend(pa,e); q,da=pane(pa,q,da,e,18.,26.05); x,y,z=q[...,0],q[...,1],q[...,2]; h=C_.hull(q,(18.,36.,.1,19.5,0.,6.33)); hx,hy,hz=h[...,0],h[...,1],h[...,2]; zt=ztop(t)+.02
    k=np.where(z<zt,soft(float(RF(t))-np.hypot(x-PU,y-PV)-.15*rag(azim(q,(PU,PV)),3),1.0),1. if t>1.80 else 0.)      # 바닥의 빛
    far=(hx>35.55)&(z>.03)|(hx>35.55)&(x>35.9); k=np.where(far,s1(1.28,1.62,t),k)
    k=np.where((hy<.62)&(hx>26.26)&(z>.03),s1(.60,.70,t),k)                                       # 건물 뒤에 가려진 벽: 가려져 있는 동안 바뀐다
    k=np.where((hy<.85)&(hx<=26.26)&(z>.03),s1(1.48,1.72,t),k)
    k=np.where((hz>5.3)&(hy>.85)&(y<KR.YC+.1),s1(1.15,1.55,t),k)
    k=np.where((hy<.85)&(hz>3.4)&(hx<35.5),np.maximum(k,soft(hz-gable(hx,hy,t),.05)),k)               # 기울어 내려온 판의 위쪽
    al=(y>KR.YC-.03)&(z>3.0)&(z<3.6)&(hx<=35.55); k=np.where(al,soft(float(Keys((1.15,17.),(1.85,37.,SOFT))(t))-x,.06),k)
    if t<1.80: f=face(p,t); hit=f<1e8; k=np.where(hit,0.,k); da=np.where(hit,f,da)
    X_,Y_,Z_=p[...,0],p[...,1],p[...,2]; own=owned(X_,Y_,Z_,t,zt); db=np.linalg.norm(p-e,axis=-1); k=np.where(own,1-(1-k)*S(.03,.15,db-da),k)
    return lines(p,rods(p,pa,k,t),t)
def layers(u): t=u*SEC; return 'A' if t<.03 else 'B' if t>2.34 else 'AB'
def clock(C,u): return 1.70*float(np.clip(C.t/.42,0,1)),0.
G={}
def setup(C):
    global C_; C_=C; G.clear(); ob=bpy.data.objects
    # ---- 건물과 그 앞의 물건: 한 묶음으로 내려간다
    pv=C.split('krihs_bld','mo_pave',mat='krihs_pave'); cb=C.split('krihs_bld','mo_curb',where=(None,None,None,None,None,.1195),mat='krihs_curb'); G['pave']=[pv,cb]
    post=C.split('krihs_r2','mo_post',where=(25.8,34.8,1.2,7.3,None,5.99),mat='krihs_stl'); pb=C.split('krihs_r2','mo_pbase',where=(25.8,34.8,1.2,7.3,.12,.14),mat='krihs_blk'); ben=C.split('krihs_r2','mo_seat',where=(28.8,30.8,7.2,7.7,None,.6)); pots=C.split('krihs_r2s','mo_pots',where=(30.8,32.2,7.2,7.8,None,.7)); pipe=C.split('krihs_r2s','mo_pipe',where=(33.8,34.7,7.0,7.35,None,5.6))
    pl=[o for o in ob if o.type=='EMPTY' and o.instance_type=='COLLECTION' and o.instance_collection and 26.2<C.center(o)[0]<33 and 5.5<C.center(o)[1]<7.7]
    door=[D('krihs_door')]; C.act(door,rot=[(.04,0),(.36,10.6,SOFT)],pivot=(BX+KR.m_(8)-.05,BY-.075,0))
    G['bld']=[D(n) for n in('krihs_wall0','krihs_mortar','krihs_bld','krihs_bgl','krihs_inn','krihs_curtain','krihs_bulbs0','krihs_bulbs1','krihs_shelf','krihs_flex','krihs_string','krihs_clamp')]+[D(f'krihs_new{i}') for i in range(116)]+door+[post,pb,ben,pots,pipe]+pl
    C.only(G['bld'],'A')
    if not C.back: C.act(G['bld'],pos=lambda t:-sink(t))
    else:
        G['tw']=[]; G['hide']=[D('krihs_wall0'),D('krihs_mortar')]
        for n,nb,d in(('krihs_wall0',24,.055),('krihs_mortar',4,.009)):
            q,v=twin(C,D(n),'A'); c=v.reshape(-1,nb,3).mean(1); fx=np.abs(c[:,0]-BX-d)<.012 if nb==24 else np.abs(c[:,0]-BX-d)<.004; G['tw'].append((q,v.reshape(-1,nb,3),fx,c[:,2]-.03+.25*UP(c[:,2])+SL*np.where(fx,BY-c[:,1],c[:,0]-BX),nb))
        G['new']=[]
        for i in range(116): o=D(f'krihs_new{i}'); c=C.center(o); fx=abs(c[0]-BX-.055)<.02; G['new'].append((o,fx,float(c[2]-.03+.25*UP(c[2])+SL*(BY-c[1] if fx else c[0]-BX))))
        C.keep([o for o,_,_ in G['new']]); G['str']=[D('krihs_string'),D('krihs_clamp')]; C.keep(G['str']); grow(C,[post,pb],'post'); bands(C); grow(C,[D('krihs_bld'),door[0],ben,pots,pipe],'zb',1.,SL); grow(C,[D('krihs_inn'),D('krihs_bgl'),D('krihs_curtain'),D('krihs_shelf')],'zi',1.,SL); G['pl']=[(o,Vector(C.center(o))) for o in pl]; C.keep(pl)
    # ---- 다음 방의 받침과 구멍 고리
    sl=C.split('krihs_r3','mo_slab',where=lambda c:(c[:,0]>41.)&(c[:,0]<51.2)&(c[:,1]>1.15)&(c[:,1]<10.2)&(c[:,2]<.25),mat=('krihs_white','krihs_blk')); G['slab']=[sl]; C.keep([sl,pv,cb]); ring=[D('krihs_r3s')]; C.keep(ring); C.cut(ring,'ring','r',(PU+18,PV)); print('받침',sl and len(sl.data.polygons),flush=True)
    a=M['krihs_pave']; mats=[]
    for src,nm in(('krihs_pave','mo_top'),('krihs_curb','mo_edge')):
        m=M[src].copy(); m.name=nm; N=NT(m.node_tree); T=m.node_tree; i,s0=surf_in(T); n2=N.n('ShaderNodeBsdfPrincipled'); cp(M['krihs_white'],T,n2,(18.,0.,0.)); q=N.n('ShaderNodeTexCoord').outputs['Object']; r=N.n('ShaderNodeVectorMath',{'operation':'LENGTH'},i0=N.n('ShaderNodeVectorMath',{'operation':'MULTIPLY'},i0=N.n('ShaderNodeVectorMath',{'operation':'SUBTRACT'},i0=q,i1=(PU,PV,0)).outputs[0],i1=(1,1,0)).outputs[0]).outputs['Value']
        d=N.math('SUBTRACT',N.math('SUBTRACT',C.knob(N,'white',-9.),r),N.math('MULTIPLY',N.noise(q,1.6,4,.6),1.4)); f=N.n('ShaderNodeClamp',i0=N.math('ADD',N.math('DIVIDE',d,.25),.5)).outputs[0]; T.links.new(N.n('ShaderNodeMixShader',i0=f,i1=s0,i2=n2.outputs[0]).outputs[0],i); mats.append(m)
    G['top']=C.grid('mo_topg',2,NO,mats[0],wrap=True); G['edge']=C.grid('mo_edgeg',8,NO,mats[1],wrap=True); G['gap']=C.grid('mo_gapg',2,NO,M['krihs_blk'],wrap=True)
    for g in('top','edge','gap'): G[g].o.data.polygons.foreach_set('use_smooth',np.zeros(len(G[g].o.data.polygons),bool))
    # ---- 집: 자리마다 틀에서의 거리만큼 늦게
    G['h']=[]; a0,a1,b0,b1=KR.pbox(0)
    for i in range(KR.GX):
        for j in range(0,KR.GY,2):
            x,y=KR.FX0+i*KR.QX,KR.FY0+j*KR.QY+KR.QY/2; z=KR.plane(x,y)+KR.heave(x,y,I.T0); q=math.hypot(max(a0-x,0,x-a1),max(b0-y,0,y-b1)); inn=q<=0; G['h'].append((D(f'krihs_house{i}_{j}'),D(f'krihs_leg{i}_{j}'),x,y,z,.04+.062*q+.022*(math.sin(i*12.99+j*78.2)*43758.5%1) if not inn else .02,inn))
    H_=[q[0] for q in G['h']]; L_=[q[1] for q in G['h']]; C.keep(H_); G['H']=H_+L_; C.only(G['H'],'B')
    # ---- 누름틀
    pt=[D(f'krihs_plate{k}') for k in range(3)]; wr=[D(f'krihs_wire{k}') for k in range(3)]; C.keep(pt+wr); G['pt'],G['wr']=pt,wr; C.dup(pt+wr)
    # ---- 천장: 평평하던 판이 용마루를 축으로 칸마다 기운다
    n=round((53.9-36.2)/1.2); w=17.7/n; g=C.pieces('krihs_r3','mo_gab',mat='krihs_gab',by=lambda c:np.floor((c[:,0]-36.2)/w)*2+(c[:,1]>5.7)); 
    for o in g: c=C.center(o); s=1 if c[1]>5.7 else -1; lg=float(GLAG(c[0]-18)); C.act([o],pos=GUP,rot=lambda t,s=s:s*(TH_+1.)*float(GROT(t)),axis=(1,0,0),pivot=(c[0],5.7,6.15),lag=lg)
    print('박공',len(g),TH_,flush=True); G['gab']=g; C.only(g,'B')
    for o in H_+g+[sl]: e=C.copy(o,'mo_st_'); e.matrix_world=o.matrix_world.copy(); C.A[e]=1      # 통로 문 너머로 보이는 다음 방의 빛이 첫 장에서 바뀌지 않게 정지 자세의 사본을 앞 방 겹에 둔다
    # ---- 창의 날개
    fin=C.pieces('krihs_win','mo_fin',where=lambda c:(np.abs(c[:,0]-18.6-np.round((c[:,0]-18.6)/1.3)*1.3)<.1)&(c[:,0]>19.)&(c[:,0]<26.6)&(c[:,1]<.76)&(c[:,2]>.019)&(c[:,2]<6.31),mat='krihs_soft',by=lambda c:np.round((c[:,0]-18.6)/1.3)); C.only(fin,'A')
    for o in fin: i=int(o.name.rsplit('_',1)[1]); C.act([o],pos=[(.62,(0,0,0)),(1.44,(-.1*i,0,0),SOFT)])
    # ---- 문: 먹색 벽 한 장이 통로 쪽으로 미끄러져 문을 닫는다. 연두 선도 함께 이어진다
    m=MB(); m.b(35.745,35.80,0,8.36,.02,3.215,M['krihs_char']); G['wall']=C.put(m,'mo_slide',layer='A'); m=MB(); m.b(35.733,35.745,0,8.36,KR.DAT-.009,KR.DAT+.009,M['krihs_line']); G['wline']=C.put(m,'mo_slidel',layer='A',light='glow')
def lay_up(C,t):
    H_=wall(t); done=H_>ZTOP+SL*8.6+.60; C.show(G['hide'],done); C.turn(zb=H_-.44 if not done else 99,zi=H_-.60 if not done else 99,zp=H_+.12 if not done else 99,zq=H_-.36 if not done else 99,zr=H_-.60 if not done else 99,post=min(max(H_,.05)+.42,9) if not done else 99); z=min(max(H_+.10,.05),KR.ZT1); C.show(G['str'],H_>-.2)
    for o in G['str']: at(C,o,TR((0,0,z)))
    for q,v,fx,h,nb in G['tw']:
        C.show(q,not done and H_>-.1)
        if done or H_<=-.1: continue
        x=np.clip((H_-h)/.52,0,1); w=v.copy()
        if nb==24: a=.128*(1-S(.45,1.,x)); w[...,0]+=np.where(fx,a,0)[:,None]; w[...,1]-=np.where(fx,0,a)[:,None]; w[...,2]-=(.19*(1-S(0,.60,x)))[:,None]; w[x<=0]=(BX+2.,BY-2.,-1.)
        else: w[x<.72]=(BX+2.,BY-2.,-1.)
        write(q,w); q.matrix_world=C.F
    for o,fx,h in G['new']: x=min(max((H_-h)/.62,0),1); a=.16*(1-s1(.45,1.,x)); C.show(o,x>0); C.move([o],TR((a if fx else 0,0 if fx else -a,-.19*(1-s1(0,.60,x)))))
    for o,c in G['pl']: k=float(EO((H_-.85-SL*(c.x-BX))/1.2)); C.show(o,k>.02); C.move([o],TR(c)@Matrix.Scale(max(k,.02),4)@TR(-c))
    [C.show(D(f'krihs_bulbs{i}'),H_>z_) for i,z_ in((0,3.3),(1,6.0))]; C.show(D('krihs_flex'),H_>6.0)
def pose(C,u):
    t=C.t; p=float(P(t)); C.show(G['bld'],t<1.82); C.show(C.find('krihs_old'),False)
    if C.back: lay_up(C,t)
    # ---- 누름틀
    m,k=plate0(t); at(C,G['pt'][0],m); W=[wires(m,k)]
    for k in(1,2): m=hang(k,t); at(C,G['pt'][k],m); W.append(wires(m,0.))
    C.show(G['pt'][1:]+G['wr'][1:],t>1.02)
    # ---- 집
    st=.07*SETTLE(t); on=t>.62; C.show(G['H'],on)
    if on:
        z0=ztop(t)+.002
        for o,l,hx,hy,hz,lg,inn in G['h']: s=float(swell(t,lg)); kz,kw,up=(float(v) for v in puff(s)); C.show([o,l],s>.004); at(C,o,TR((hx,hy,z0+(hz-z0)*up+(0 if inn else st*s)))@Matrix.Diagonal((kw,kw,max(kz,.02),1)))
    bpy.context.view_layer.update()
    for o,m in zip(G['wr'],W): at(C,o,m)
    # ---- 보도 → 받침
    fin=t>2.40; C.show(G['slab'],fin); C.show(G['pave'],t<.60); C.turn(ring=float(Keys((1.36,-1.),(1.95,10.5,LIN))(t)) if not fin else 99)
    if .60<=t<=2.40:
        w=float(SW(t)); o,n=outline(w); zt,ze=ztop(t),.118+(.24-.118)*w; ins=.15*(1-w)+.05*w; r=outline(w,ins)[0]; c=np.array([(BX-1.70+X1)/2,(Y1+BY+1.90)/2]); lay=lambda xy,z:np.c_[np.broadcast_to(xy,(NO,2)),np.full(NO,z)]
        G['top'].set(np.stack([lay(c,zt),lay(r,zt)])); zb=.02+.05*w; E_=[lay(r,zt),lay(r-0*n,ze),lay(o,ze),lay(o,zb)]; G['edge'].set(np.stack([E_[i] for i in(0,1,1,2,2,3,3,3)])); G['gap'].set(np.stack([lay(outline(w,.08*w)[0],zb),lay(outline(w,.08*w+.002)[0],.02)]) if w>.02 else None); C.turn(white=float(Keys((.99,-1.3),(1.17,2.6,LIN),(1.62,13.,LIN))(t)))
    # ---- 문
    y=float(Keys((.34,2.9),(1.26,11.28,bez(.42,.36)))(t)); on=.30<t<1.66; C.show([G['wall'],G['wline']],on)
    if on: G['wall'].matrix_world=G['wline'].matrix_world=C.F@TR((0,y,0))
