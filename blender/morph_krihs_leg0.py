"""국토·지역정책(KRIHS_0) → 도시재생·정비(KRIHS_1): 균형을 찾은 돌이 주춧돌로 묻히고, 수평선이 벽돌공의 실이 되어 집을 쌓는다
막대가 위에서부터 수평을 찾고 돌 여덟이 연두 수평선에 선다 → 줄이 벽에서 떨어져 돌들을 데리고 내려오고, 돌은 모래에 박혀 묻힌다. 가벼워진 막대는 천장으로 걷히고, 그 자리부터 천장 격자가 어둠 속으로 물러난다
→ 줄이 모퉁이에서 한 켜씩 오르고 그 밑에서 벽돌이 벽 속에서 올라와 박힌다. 흙다짐벽은 위에서부터 한 켜씩 헐린다(그 흙이 벽돌이 된다). 모래마당의 테는 죄어들어 보도의 갓돌이 되고, 모래가 잦아들며 보도블록이 드러난다 → 아래층부터 불이 켜지고 문이 열린다
  python morph2.py morph_krihs_leg0 strip"""
from morph2 import *
import inst_krihs as KR
from morph_kiep_edge import mend,clean
K='KRIHS'; I0=0; SEC=2.7; OFF=(18.,0.); SOFT_EDGE=.06; pi=math.pi
BX,BY=KR.BX,KR.BY; bx,by=BX-18.,BY; X1,Y1=BX+KR.n_(KR.NY),BY-KR.n_(KR.NX)                          # 건물 모서리(다음 방, 앞 방 좌표)와 두 끝
EO=lambda x:1-(1-np.clip(x,0,1))**2.2
# ================= 모빌: 추가 제자리로 미끄러지며 막대가 위에서부터 수평을 찾는다
_SL=dict(A=(.02,.36),B=(.10,.44),C=(.12,.46),D=(.19,.53),E=(.21,.55),F=(.20,.54),G=(.23,.57))
SLD={k:spring(Keys((a,0),(b,1,bez(.40,.45))),SEC,26.,.62) for k,(a,b) in _SL.items()}
LIFT=Keys((.86,0),(1.44,3.9,bez(.50,.55)))                                                        # 가벼워진 막대가 걷힌다
ST=Keys((.50,1.62),(.80,.36,DROP),(.93,.10,EO),(1.04,.07,LIN),(1.40,-.62,SOFT))                   # 돌의 높이: 떨어져 반쯤 박히고, 천천히 묻힌다
def mobile(t):
    """KR.solve 와 같은 무게중심 셈을 여기 시간표로"""
    B={};S={}
    def go(k,ap):
        s=float(SLD[k](t)) if t<.95 else 1.; L=KR.LOAD[k]; x=[l[2]+(l[1]-l[2])*s for l in L]; X_=sum(l[0]*q for l,q in zip(L,x))/sum(l[0] for l in L); f=math.atan(X_/KR.HB[k]); m=TR(ap)@KR.RZ(KR.YAW[k])@KR.RY(f)@TR((0,0,-KR.HB[k])); P=[m@Vector((q,0,0)) for q in x]; B[k]=(m,f,x,P)
        for l,p in zip(L,P):
            if isinstance(l[3],str): go(l[3],p-Vector((0,0,KR.ZB[k]-KR.ZB[l[3]]-KR.HB[l[3]])))
            else: S[l[3]]=(p-Vector((0,0,KR.ZB[k]-KR.DAT)),p,k)
    go('A',Vector((*KR.C0,KR.ZB['A']+KR.HB['A']))); return B,S
REST=mobile(1.)[1]; SR=[.50,.46,.49,.50,.465,.325,.305,.33]                                       # 돌의 자리와 반지름
# ================= 줄과 켜. ZV=모퉁이에서 벽이 오른 높이, 모퉁이에서 s m 떨어진 곳은 SL*s 만큼 늦다
ZV=Keys((1.02,-.05),(2.28,6.35,bez(.42,.42))); SL=.075; _t=np.linspace(0,SEC,5401); _z=ZV(_t); TZ=lambda z:np.interp(z,_z,_t,left=1.02,right=2.28)
def zs(t): return min(max(float(Keys((.50,1.62),(.84,.30,DROP),(.90,.27,EO))(t)),float(ZV(t))+.12),KR.ZT1)
ZE=Keys((1.22,6.4),(2.06,-.5,bez(.42,.45)))                                                       # 흙다짐벽이 헐려 내려온 높이
# ================= 마당의 테: 모래마당 → 갓돌
C0,C1=np.array([KR.C0[0]-.15,KR.C0[1]+.05]),np.array([(BX-1.70+X1)/2-18,(Y1+BY+1.90)/2]); TH=np.linspace(0,2*pi,481)[:-1]
def _r0(th,s): return 1/((np.abs(np.cos(th))/(5.15+s))**2.5+(np.abs(np.sin(th))/(4.75+s))**2.5)**.4
def _r1(th,s,r=1.05):
    hx,hy=(X1-BX+1.70)/2+s,(BY+1.90-Y1)/2+s; r=r+s; c,q=np.abs(np.cos(th)),np.abs(np.sin(th)); a=np.minimum(hx/np.maximum(c,1e-6),hy/np.maximum(q,1e-6)); px,py=hx-r,hy-r; b=c*px+q*py; k=b*b-(px*px+py*py-r*r); z=b+np.sqrt(np.maximum(k,0)); return np.where((a*c>px)&(a*q>py),z,a)
RW=Keys((.86,0),(1.74,1,bez(.42,.40)))
def rim(th,t,s=0.):
    """테의 바깥 선까지의 거리(가운데 cen(t) 에서). s 만큼 밖"""
    w=float(RW(t)); return _r0(th,.11+s)*(1-w)+_r1(th,s)*w
def cen(t): return C0+(C1-C0)*float(RW(t))
db=lambda x,y:np.hypot(np.maximum(np.maximum(bx-x,x-(X1-18)),0),np.maximum(np.maximum(y-by,Y1-y),0))      # 건물 벽까지의 거리(앞 방 좌표)
RF=Keys((1.12,-1.2),(1.80,2.6,bez(.35,.6)),(2.42,17.,bez(.3,.6)))                                  # 바닥의 빛이 건물 발치에서 번진다
# ================= 경계
def pane(p,q,da,e,x0,x1):
    """창을 지나는 눈길: 유리와 창살의 가장자리는 거리가 가깝게 잘못 적히므로 날개 끝(y=.85)보다 가까운 것은 창 자리로 민다"""
    d=p-e; L=np.linalg.norm(d,axis=-1); k=(.85-e[1])/np.minimum(d[...,1],-1e-6); x=e[0]+d[...,0]*k; z=e[2]+d[...,2]*k; w=(d[...,1]<-1e-3)&(x>x0)&(x<x1)&(z>.15)&(z<6.3)&(da<k*L*.995); k=k*e[1]/(e[1]-.85); return np.where(w[...,None],e+d*k[...,None],q),np.where(w,k*L,da)
def front(p,u,l,pa):
    if l=='A': return np.ones(p.shape[:-1])                                                       # 두 겹은 아래(B)에서 한 번에 가린다: 유리와 창살은 거리가 제대로 적히지 않는다
    t=u*SEC; e=C_.eye; q,da,_=mend(pa,e); q,da=pane(pa,q,da,e,.0,10.84) if t>1.46 else (q,da); x,y,z=q[...,0],q[...,1],q[...,2]; yc=KR.YC
    k=np.where(z<.17,soft(float(RF(t))-db(x,y)-.15*rag(azim(q,(bx+4,by-3)),2),.95),1. if t>2.30 else 0.)      # 바닥
    h=C_.hull(q,(0.,18.,.1,19.5,0.,6.33)); hx,hy=h[...,0],h[...,1]; ceil=(h[...,2]>5.30)&(hy<yc+.1)&(hy>.80); rc=np.hypot(x-KR.C0[0],y-KR.C0[1]); k=np.where(ceil,S(CEIL(rc)+.55,CEIL(rc)+1.05,t),k)
    beyond=((hx>17.40)|(hy<.60)&(hx>10.84))&(z>.03)&(hy<KR.DOOR[0]+.02)&(x<18.2); k=np.where(beyond,soft(z-float(ZE(t))+.35*(x<17.9)*(y<10.98),.05),k)
    win=(hy<.80)&(hx<10.84)&(h[...,2]>.03); k=np.where(win,soft(float(WIN(t)),1.),k)
    al=(y>yc-.03)&(z>3.0)&(x<18.1)&(z<3.6); k=np.where(al,soft(x-float(Keys((1.30,18.4),(1.95,-1.5,SOFT))(t)),.06),k)
    door=(x>17.45)&(y>KR.DOOR[0]-.02)|(x>18.15); k=np.where(door,s1(1.35,1.70,t),k)
    X_,Y_,Z_=p[...,0],p[...,1],p[...,2]; own=(X_>bx-.16)&(X_<X1-18+.1)&(Y_>Y1-.1)&(Y_<by+.95)&(Z_>.128)&(Z_<6.05); de=np.linalg.norm(p-e,axis=-1); k=np.where(own,1-(1-k)*S(.03,.15,de-da),k); k=np.where(built(p,t,da),1.,k)
    return k
def built(p,t,da):
    """그 화소의 눈길이 이미 쌓은 벽을 지나는가. 창 유리 너머는 거리가 제대로 적히지 않으므로 벽면으로 가린다"""
    if t<1.2: return np.zeros(p.shape[:-1],bool)
    e=C_.eye; d=p-e; o=np.zeros(p.shape[:-1],bool); z0,z1=float(ZV(t-LAGB))-.06,float(ZV(t-LAGB-.075))-.06
    for a,c,lo,hi in((0,bx,Y1,by),(1,by,bx,X1-18)):
        b=1-a; k=(c-e[a])/np.where(np.abs(d[...,a])<1e-6,1e-6,d[...,a]); s=e[b]+d[...,b]*k; z=e[2]+d[...,2]*k; far=(by-s) if a==0 else (s-bx); zv=np.where(UP(z),z1,z0); o|=(k>0)&(s>lo)&(s<hi)&(z>.14)&(z<np.minimum(zv-SL*far,5.66))&((t>1.45)|(np.linalg.norm(d,axis=-1)>k*np.linalg.norm(d,axis=-1)-.1))
    return o
LAGB=.13                                                                                          # 벽돌이 제자리에 앉기까지(창틀·인방은 그 뒤를 따른다)
def layers(u): t=u*SEC; return 'A' if t<1.03 else 'B' if t>2.48 else 'AB'
CEIL=lambda r:.94+.030*r                                                                         # 천장 칸이 물러나는 때
WIN=Keys((1.86,-1.05),(2.16,1.05,LIN))
def clock(C,u): return 0.,-2.92*(1-float(Keys((2.02,0),(2.62,1,LIN))(C.t)))
# ================= 도구
def grow(C,O,k,fz=1.,fs=0.,rest=1e4):
    """O 를 fz*z + fs*(모퉁이에서 벽을 따라 간 거리) 가 값 k 보다 작은 데만 보이게"""
    J={}
    for o in O:
        if o is not None: X=C.inv@o.matrix_world; J.setdefault(tuple(round(v,4) for r in X for v in r),(X,[]))[1].append(o)
    for X,O_ in J.values():
        for m in C.own(O_).values():
            T=m.node_tree; N=NT(T); i,src=surf_in(T); q=N.n('ShaderNodeTexCoord').outputs['Object']; w=lambda a:N.math('ADD',N.n('ShaderNodeVectorMath',{'operation':'DOT_PRODUCT'},i0=q,i1=tuple(X[a][:3])).outputs['Value'],X[a][3])
            f=N.math('MULTIPLY',w(2),fz)
            if fs: f=N.math('ADD',f,N.math('MULTIPLY',N.math('MAXIMUM',N.math('SUBTRACT',w(0),BX),N.math('SUBTRACT',BY,w(1))),fs))
            v=C.knob(N,k,rest); a=N.math('GREATER_THAN',N.math('SUBTRACT',v,f),0.); had=any(n.type=='GROUP' and n.node_tree and n.node_tree.name.startswith('Haze') for n in T.nodes); T.links.new(N.n('ShaderNodeMixShader',i0=a,i1=N.n('ShaderNodeBsdfTransparent').outputs[0],i2=src).outputs[0],i); had and aov(T,a)
def bands(C):
    """밑돌(zp), 가운데 띠돌(zq), 꼭대기 띠돌(zr): 아래 벽돌이 앉은 뒤, 위 벽돌보다 먼저 놓인다"""
    for k,a,b in(('zp',-1.,.42),('zq',KR.zc(0,KR.NG)-.02,KR.ZU+.01),('zr',KR.zc(1,KR.NU)-.02,9.)): grow(C,[C.split('krihs_bld','mo_band_'+k,where=(None,None,None,None,a,b),mat=('krihs_old','krihs_zinc'))],k,1.,SL)
UP=lambda z:z>3.10                                                                                # 이층 벽돌: 띠돌이 놓이기를 잠깐 기다린다
def twin(C,o,layer):
    """원본과 같은 모양의 사본. 매 장 점을 다시 쓴다 → (사본, 점, 자세)"""
    q=o.copy(); g=bpy.context.evaluated_depsgraph_get(); q.data=o.data.copy(); q.name='mo_w_'+o.name; bpy.context.scene.collection.objects.link(q); C.clones.add(q); q.hide_render=True; h=Put(); h.o,h.l,h.on=q,layer,True; C.helpers.append(h); return q,get(q.data.vertices,'co',len(q.data.vertices),3,'f4').astype('f8')
def write(q,v): q.data.vertices.foreach_set('co',v.astype('f4').ravel()); q.data.update()
D=lambda n:bpy.data.objects[n]
G={}
def setup(C):
    global C_; C_=C; G.clear(); ob=bpy.data.objects
    # ---- 모빌
    mb=[]
    for i in range(8):
        c=C.split(f'krihs_cord{i}',f'mo_line{i}',mat='krihs_blk'); z=[v.co.z for v in c.data.vertices]; G[f'c{i}']=(c,min(z),max(z)); mb+=[D(f'krihs_stone{i}'),D(f'krihs_cord{i}'),c]
    for k in KR.LOAD:
        mb+=[D('krihs_beam'+k),D('krihs_bub'+k)]+[D(f'krihs_run{k}{i}') for i in range(2)]+([D('krihs_link'+k)] if k!='A' else [])
    C.keep(mb); C.only(mb,'A'); G['mob']=mb; print('돌',[(i,[round(v,2) for v in REST[i][0]]) for i in range(8)],flush=True)
    # ---- 천장: 칸마다 떼어, 다음 방의 검은 천장(살짝 위에 걸어 둔다) 속으로 물러난다
    ix=lambda c:(np.floor((c[:,0]-KR.C0[0])/2+30)*100+np.floor((c[:,1]-KR.C0[1])/2+30)); W=C.pieces('krihs_waffle','mo_cell',by=ix)+C.pieces('krihs_wdl','mo_cdl',by=ix)+[q for q in(C.split('krihs_r1','mo_hook',where=lambda c:(np.hypot(c[:,0]-KR.C0[0],c[:,1]-KR.C0[1])<.1)&(c[:,2]>5.5)),) if q]
    C.only(W,'A'); C.act(W,pos=[(0,0),(.52,1.02,bez(.44,.80))],each=True,lag=lambda c:float(CEIL(math.hypot(c[0]-KR.C0[0],c[1]-KR.C0[1])))); print('천장 칸',len(W),flush=True)
    cd=C.split('krihs_r2','mo_cdk',where=(18.,36.,-.1,11.5,6.2,6.5),mat='krihs_cdk'); C.act([cd],pos=[(0,.08),(2.30,.08),(2.44,0)]); C.dup([cd])      # 격자의 움푹한 천장(6.34 m)보다 살짝 위
    # ---- 흙다짐벽: 층마다 위에서부터 걷힌다
    e=C.split('krihs_r1','mo_earth',mat='krihs_earth'); C.only([e],'A')
    for m in C.own([e],'krihs_earth').values():
        T=m.node_tree; N=NT(T); fl=next(n for n in T.nodes if n.type=='MATH' and n.operation=='FLOOR'); i,src=surf_in(T); q=N.n('ShaderNodeSeparateXYZ',i0=N.n('ShaderNodeTexCoord').outputs['Object']).outputs; wn=N.n('ShaderNodeTexWhiteNoise',{'noise_dimensions':'1D'},W=N.math('ADD',fl.outputs[0],7.3)).outputs[0]; s=N.math('ADD',N.math('SUBTRACT',17.3,q[0]),q[1]); s=N.math('SUBTRACT',s,N.math('MULTIPLY',wn,7.)); f=N.math('ADD',N.math('MULTIPLY',fl.outputs[0],.125),N.math('MULTIPLY',s,.055)); a=N.math('GREATER_THAN',N.math('SUBTRACT',C.knob(N,'earth',1e4),f),0.); T.links.new(N.n('ShaderNodeMixShader',i0=a,i1=N.n('ShaderNodeBsdfTransparent').outputs[0],i2=src).outputs[0],i); aov(T,a)
    # ---- 걸상은 창을 따라 화면 밖으로, 창의 날개는 다음 방의 간격으로
    b=C.split('krihs_r1','mo_bench',where=(1.9,7.3,1.4,2.1,None,.5)); C.only([b],'A'); C.act([b],pos=[(.10,(0,0,0)),(.98,(-6.5,0,0),bez(.45,.7))])
    fin=C.pieces('krihs_win','mo_fin',where=lambda c:(np.abs(c[:,0]-np.round(c[:,0]/1.2)*1.2)<.1)&(c[:,0]>1.)&(c[:,0]<8.6)&(c[:,1]<.76)&(c[:,2]>.019)&(c[:,2]<6.31),mat='krihs_soft',by=lambda c:np.round(c[:,0]/1.2)); C.only(fin,'A')
    for o in fin:
        i=int(o.name.rsplit('_',1)[1]); dx=.6+1.3*(i-1)-1.2*i; C.act([o],pos=[(.95,(0,0,0)),(1.80,(dx,0,0),SOFT)])
    print('날개',len(fin),flush=True)
    # ---- 모래마당
    q,v=twin(C,D('krihs_bed'),'AB'); G['bed']=q; G['v0']=v; G['bth']=None; G['rim0']=[D('krihs_bedrim'),D('krihs_bed')]
    m=M['krihs_soft'].copy(); m.name='mo_rim'; N,p=nt(m); T=m.node_tree; z=C.knob(N,'rimk'); g=M['krihs_curb'].copy(); src=[]                       # 테의 돌: 마당의 콘크리트에서 갓돌로
    i,s0=surf_in(T); n2=N.n('ShaderNodeBsdfPrincipled'); cp(M['krihs_curb'],T,n2,(18.,0.,0.)); T.links.new(N.n('ShaderNodeMixShader',i0=z,i1=s0,i2=n2.outputs[0]).outputs[0],i)
    G['rim']=C.grid('mo_rimg',8,480,m,wrap=True); G['rim'].o.data.polygons.foreach_set('use_smooth',np.zeros(len(G['rim'].o.data.polygons),bool))
    pv=C.split('krihs_bld','mo_pave',mat='krihs_pave'); cb=C.split('krihs_bld','mo_curb',where=(None,None,None,None,None,.1195),mat='krihs_curb'); C.act([pv],pos=[(1.05,-.112),(1.40,0,SOFT)]); C.act([cb],pos=[(1.05,-.112),(1.40,-.004,SOFT),(2.36,-.004),(2.361,0)]); C.dup([pv]); G['pave']=[pv,cb]      # 테와 갓돌이 같은 면에 겹치면 검게 뜬다
    # ---- 건물
    for n in('krihs_wall0','krihs_mortar'):
        q,v=twin(C,D(n),'B'); nb=24 if n=='krihs_wall0' else 4; c=v.reshape(-1,nb,3).mean(1); fx=c[:,0]-BX<BY-c[:,1]+0; fx=np.where(n=='krihs_wall0',np.abs(c[:,0]-BX-.055)<.012,np.abs(c[:,0]-BX-.009)<.004); s=np.where(fx,BY-c[:,1],c[:,0]-BX); h=np.modf(np.sin(c[:,0]*91.7+c[:,1]*57.3+c[:,2]*131.1)*4375.5)[0]; tj=TZ(c[:,2]-.03+SL*s)+.075*UP(c[:,2])+.006*h+(.08 if nb==4 else 0); G[n]=(q,v.reshape(-1,nb,3),fx,tj)
    print('벽돌',len(G['krihs_wall0'][3]),float(G['krihs_wall0'][3].max()),flush=True); G['hide']=[D('krihs_wall0'),D('krihs_mortar')]; C.keep(G['hide']+G['rim0']+[D('krihs_bulbs0'),D('krihs_bulbs1'),D('krihs_flex')])      # 끝 장이 앞 장의 감춤을 물려받지 않게
    G['new']=[]
    for i in range(116):
        o=D(f'krihs_new{i}'); c=C.center(o); fx=abs(c[0]-BX-.055)<.02; s=BY-c[1] if fx else c[0]-BX; G['new'].append((o,fx,float(TZ(c[2]-.03+SL*s))+.075*UP(c[2])+.02))
    C.keep([o for o,_,_ in G['new']])
    r2=C.split('krihs_r2','mo_post',where=(25.8,34.8,1.2,7.3,None,5.99),mat='krihs_stl'); pb=C.split('krihs_r2','mo_pbase',where=(25.8,34.8,1.2,7.3,.12,.14),mat='krihs_blk'); G['post']=[r2,pb]; grow(C,[r2,pb],'post')
    st=[D('krihs_string'),D('krihs_clamp')]; C.keep(st); G['str']=st; grow(C,st[:1],'strs',0.,1.); C.dup(st+[r2,pb])
    ben=C.split('krihs_r2','mo_seat',where=(28.8,30.8,7.2,7.7,None,.6)); pots=C.split('krihs_r2s','mo_pots',where=(30.8,32.2,7.2,7.8,None,.7)); pipe=C.split('krihs_r2s','mo_pipe',where=(33.8,34.7,7.0,7.35,None,5.6))
    bands(C)
    grow(C,[D('krihs_bld'),D('krihs_door'),ben,pots,pipe],'zb',1.,SL); grow(C,[D('krihs_inn'),D('krihs_bgl')]+C.find('krihs_curtain','krihs_shelf'),'zi',1.,SL)
    pl=[o for o in ob if o.type=='EMPTY' and o.instance_type=='COLLECTION' and o.instance_collection and 26.2<C.center(o)[0]<33 and 5.5<C.center(o)[1]<7.7]; print('화분',[(o.name,[round(v,2) for v in C.center(o)]) for o in pl],flush=True); G['pl']=pl
    C.act(pl,size=[(0,.02),(.42,1.,EO)],each=True,lag=lambda c:float(TZ(.75+SL*(c[0]-BX)))+.02)
    G['new_']=[o for o,_,_ in G['new']]
def cp(a,T,n2,shift=None):
    """재질 a 의 Principled 앞쪽을 트리 T 로 베껴 n2 에 잇는다"""
    S_=a.node_tree; p=S_.nodes['Principled BSDF']; mp={}
    def out(l): y=node(l.from_node); q=mp.get((l.from_node,'o')); return q.outputs[0] if q else y.outputs[list(l.from_node.outputs).index(l.from_socket)]
    def node(x):
        if x in mp: return mp[x]
        y=T.nodes.new(x.bl_idname); mp[x]=y
        for q in('operation','blend_type','data_type','projection','projection_blend','image','interpolation_type','interpolation','noise_dimensions','vector_type','clamp_result','use_clamp','invert','space'):
            if hasattr(x,q):
                try: setattr(y,q,getattr(x,q))
                except Exception: pass
        if x.type=='VALTORGB':
            e=y.color_ramp.elements
            while len(e)<len(x.color_ramp.elements): e.new(.5)
            for a_,b_ in zip(x.color_ramp.elements,e): b_.position=a_.position; b_.color=a_.color
        for a_,b_ in zip(x.inputs,y.inputs):
            if a_.links: l=a_.links[0]; T.links.new(out(l),b_)
            elif hasattr(a_,'default_value'):
                try: b_.default_value=a_.default_value
                except Exception: pass
        if x.type=='TEX_COORD' and shift:                                                      # 앞 방 좌표로 만든 물건에 다음 방의 무늬가 같은 자리로 오게
            q=T.nodes.new('ShaderNodeVectorMath'); q.operation='ADD'; T.links.new(y.outputs['Object'],q.inputs[0]); q.inputs[1].default_value=shift; mp[x,'o']=q
        if x.type=='VALUE': y.outputs[0].default_value=x.outputs[0].default_value
        return y
    for a_,b_ in zip(p.inputs,n2.inputs):
        if a_.links: l=a_.links[0]; T.links.new(out(l),b_)
        elif hasattr(a_,'default_value'): b_.default_value=a_.default_value
def at(C,o,m): o.matrix_world=C.F@m
def sand(t):
    v=G['v0'].copy(); x,y=v[:,0],v[:,1]; z=v[:,2]; w=float(RW(t)); c=cen(t); z0=.13
    add=np.zeros(len(z)); keep=np.ones(len(z))
    for i,r in enumerate(SR):                                                                    # 돌이 박히면 둘레가 밀려 솟고, 다 묻히면 잦아든다
        zc=float(ST(t)); h=r*.74; a=np.clip((z0-zc)/h,-1,1); 
        if zc-h>z0+.02: continue
        rho=r*math.sqrt(max(1-a*a,0)) if zc>z0-h else 0.; pen=min((z0-(zc-h))/h,1.5); d=np.hypot(x-REST[i][0].x,y-REST[i][0].y); m=d<1.7
        if not m.any(): continue
        dm=d[m]; f=float(1-s1(1.30,1.75,t)); amp=.075*min(pen,1.)*f; g=amp*np.exp(-((dm-rho-.10)/(.13+.05*pen))**2)*(dm>rho*.6)+.018*f*np.cos((dm-rho)*2*pi/.30)*np.exp(-np.maximum(dm-rho,0)/.40)*min(pen,1); add[m]+=g; keep[m]*=1-.85*np.exp(-(dm/(r+.35))**4)*min(pen,1.)
    lv=.075*S(0,.42,t-(1.40+.16*db(x,y)))+.05*S(1.95,2.3,t); z=z0+(z-z0)*keep+add-lv; th=np.arctan2(y-c[1],x-c[0]); R_=rim(th,t)-.12; rr=np.hypot(x-c[0],y-c[1]); d=R_-rr
    if w>0: z=z+.035*math.sin(pi*w)*np.exp(-np.maximum(d,0)/.22)                                 # 죄어드는 테 앞에 모래가 밀려 쌓인다
    z=np.where(d<0,-.12,z); o=(d<0)&(d>-.4); x=np.where(o,c[0]+(x-c[0])*(R_/np.maximum(rr,1e-6)),x); y=np.where(o,c[1]+(y-c[1])*(R_/np.maximum(rr,1e-6)),y); z=np.where(o,.05,z); return np.stack([x,y,z],-1)
def pose(C,u):
    t=C.t
    # ---- 모빌
    if t<1.5:
        B,S_=mobile(t); up=float(LIFT(t)); zd=float(ST(t))-1.62; U=TR((0,0,up))
        for k,(m,f,x,P) in B.items():
            at(C,D('krihs_beam'+k),U@m); l=dict(A=.20,B=.155,C=.155).get(k,.125); w=dict(A=.052,B=.041,C=.041).get(k,.033); g=l*.21; z=w+g+.006; at(C,D('krihs_bub'+k),U@m@TR((-l*.62*math.sin(min(max(f/.24,-1),1)*pi/2),0,z+g*.40)))
            for i,q in enumerate(x): at(C,D(f'krihs_run{k}{i}'),U@m@TR((q,0,0)))
            for l_,p in zip(KR.LOAD[k],P):
                if isinstance(l_[3],str): at(C,D('krihs_link'+l_[3]),U@TR(p))
        cut=float(Keys((.86,0),(1.16,1,bez(.3,.6)))(t))                                          # 줄 끝이 돌에서 풀려 막대로 감긴다
        for i,(c,p,k) in S_.items():
            s=c+Vector((0,0,min(zd,0) if t>.5 else 0)); at(C,D(f'krihs_stone{i}'),TR(s)); at(C,D(f'krihs_cord{i}'),TR(s)); o,a,b=G[f'c{i}']; zt=p.z+up-.06; zl=s.z+a; zl=zl+(zt-.02-zl)*cut; at(C,o,TR((s.x,s.y,zl))@Matrix.Diagonal((1,1,max(zt-zl,.01)/(b-a),1))@TR((0,0,-a)))
            C.show(o,t<1.42)
        C.show(G['mob'],t<1.46) if t>1.42 else None
    else: C.show(G['mob'],False)
    C.turn(earth=float(ZE(t))+.33 if t>1.2 else 99)
    # ---- 마당과 보도
    C.show(G['rim0'],False); on=t<2.38; C.show(G['bed'],on); C.show(G['pave'],t>1.02)
    if on: write(G['bed'],sand(t)); G['bed'].matrix_world=C.F
    if t<2.36:
        w=float(RW(t)); c=cen(t); L=lambda a,b:a+(b-a)*w; P=[]
        r=rim(TH,t); o=np.stack([c[0]+r*np.cos(TH),c[1]+r*np.sin(TH)],-1); d=np.roll(o,-1,0)-np.roll(o,1,0); d/=np.linalg.norm(d,axis=1)[:,None]; n=np.stack([d[:,1],-d[:,0]],-1)
        for s,z in((L(-.13,-.158),.02),(L(-.13,-.158),L(.165,.118)),(0,L(.165,.118)),(0,L(.05,.02))): P.append(np.c_[o+n*s,np.full(480,z)])
        G['rim'].set(np.stack([P[i] for i in(0,1,1,2,2,3,3,0)])); C.turn(rimk=s1(1.1,1.7,t))
    # ---- 줄과 기준대
    z=zs(t); [at(C,o,TR((0,0,z))) for o in G['str']]; C.show(G['str'][:1],t>.30); C.turn(strs=float(Keys((.30,-.05),(.50,8.7,SOFT))(t)) if t<.5 else 99,post=min(z+.36,9) if t<2.3 else 99); C.show(G['str'][1:]+G['post'],t>.96)
    # ---- 벽돌
    zv=float(ZV(t-LAGB)); done=t>2.47; C.show(G['hide'],done); C.turn(zb=float(ZV(t-.115))-.02 if not done else 99,zp=float(ZV(t+.035))+.05 if not done else 99,zq=float(ZV(t-.095)) if not done else 99,zr=float(ZV(t-.17)) if not done else 99,zi=zv-.20 if t<2.40 else 99)
    for n in('krihs_wall0','krihs_mortar'):
        q,v,fx,tj=G[n]; C.show(q,not done and t>1.02)
        if done or t<=1.02: continue
        if n=='krihs_wall0':
            x=np.clip((t-tj)/.13,0,1); a=.128*(1-S(.45,1.,x)); b=-.19*(1-S(0,.60,x)); w=v.copy(); w[...,0]+=np.where(fx,a,0)[:,None]; w[...,1]-=np.where(fx,0,a)[:,None]; w[...,2]+=b[:,None]; w[x<=0]=(BX+2.,BY-2.,-1.)
        else: w=v.copy(); w[t<tj+.03]=(BX+2.,BY-2.,-1.)
        write(q,w); q.matrix_world=C.F@TR(-C.off)
    for o,fx,tj in G['new']:
        x=min(max((t-tj)/.17,0),1); a=.16*(1-s1(.45,1.,x)); b=-.19*(1-s1(0,.60,x)); C.show(o,x>0); C.move([o],TR((a if fx else 0,0 if fx else -a,b)))
    C.show(C.find('krihs_old'),False); [C.show(D(f'krihs_bulbs{i}'),zv>z_) for i,z_ in((0,2.9),(1,5.6))]; C.show(D('krihs_flex'),zv>5.6)
