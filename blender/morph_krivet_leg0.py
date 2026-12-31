"""평생직업교육(KRIVET_0) → 첨단 산업의 훈련(KRIVET_1): 손에 익힌 공구가 엔진을 짓는다
꼬여 있던 공구 고리가 꼬임을 풀며 곧게 일어선다. 안쪽 한 줄은 부챗살처럼 펴져 팬의 자리에 서고, 바깥 두 줄은 나란히 누워 둥근 조립 틀이 된다. 작업대는 바퀴로 빠지고 가공기는 바닥으로 내려간다
→ 조립 틀이 축을 따라 뒤로 훑고 가면 지나간 자리에 엔진이 맞물려 있고, 안쪽 공구는 축으로 들어가며 팬 날개가 뻗어 나온다 → 틀은 배기구 속으로 오므라들고, 둥근 화면이 양옆으로 펼쳐지며 팬이 돌다 멎는다
  python morph2.py morph_krivet_leg0 strip"""
from morph2 import *
import inst_krivet as Z
K='KRIVET'; I0=0; SEC=2.62; OFF=(18.,0.); SOFT_EDGE=.06; pi=math.pi; O3=np.array([*OFF,0.]); rad=math.radians
HUB=np.array([9.3,5.8,2.14]); EC=np.array([10.5,5.9,1.72]); R0=1.88; SCL=.84; AXD=np.array([math.cos(.10),math.sin(.10),0])
xe=lambda m:EC[0]+(m-.72)*SCL*AXD[0]; ce=lambda x:np.array([x,EC[1]+(x-EC[0])*math.tan(.10),EC[2]])         # 모형의 축 자리 → 앞 방 x, 그 x 에서 축의 가운데
# ================= 때
UW=Keys((.05,0),(.74,1,bez(.42,.42))); UP=Keys((.16,0),(.86,1,bez(.42,.40))); SH=Keys((.10,0),(.86,1,bez(.42,.42)))
XH=Keys((.10,HUB[0]),(.90,xe(-2.55),bez(.42,.45)),(1.74,xe(4.05),bez(.40,.42)))                                # 조립 틀이 놓인 x
XF=Keys((.10,HUB[0]),(.90,xe(-1.35),bez(.42,.40))); BL=Keys((1.02,0),(1.50,1,bez(.36,.36)))                  # 팬 자리의 공구, 날개가 뻗는 정도
CO=Keys((1.70,0),(1.98,1,bez(.45,.6))); T_G=1.98
SPF=Keys((.30,-560),(1.8,-60,bez(.35,.55,.12,.85)),(2.56,0,bez(.10,.45,.30,1.)))                              # 팬의 남은 회전(도)
RF=Keys((.52,-.2),(1.58,13.5,bez(.42,.75))); RC=lambda t:9.2*max(t-.58,0)**1.6-.1; ARC=Keys((.98,0),(1.66,1,bez(.42,.40)))
C0=np.array([10.5,6.0,0])
G={}
def fr(f,q,w,hoop,R,c):
    """허브 좌표의 틀: 자리와 (공구 길이 방향, 면의 법선, 도는 방향). w=꼬임이 풀린 정도"""
    a=f/2+.35; a=a+((pi/2 if hoop else 0)-a)*w; rd=np.array([math.cos(f),math.sin(f),0]); t=np.array([-math.sin(f),math.cos(f),0]); d=rd*math.cos(a)+np.array([0,0,math.sin(a)]); return rd*R+d*q+np.array([0,0,c]),d,np.cross(d,t),t
def mt(p,d,n,t): return Matrix(((d[0],n[0],t[0],p[0]),(d[1],n[1],t[1],p[1]),(d[2],n[2],t[2],p[2]),(0,0,0,1)))
def setup(C):
    global C_; C_=C; G.clear(); hub=bpy.data.objects['kv_hub']; H0=C.inv@hub.matrix_world; G['q0']=H0.to_quaternion(); G['q1']=(Matrix.Rotation(-pi/2,4,'Y')@Matrix.Rotation(.35,4,'Z')).to_quaternion(); G['H0i']=H0.inverted()
    T=sorted([o for o in bpy.data.objects if o.name.startswith('kv_t') and o.parent is hub and o.type=='EMPTY'],key=lambda o:int((o.name.split('.')+['0'])[1])); assert len(T)==348,len(T); G['T']=[]
    for k,o in enumerate(T): i,j=k//3,k%3; f=2*pi*i/116+(j%2)*2*pi/116/2; q=(-.40,0,.40)[j]; m0=mt(*fr(f,q,0,j>0,R0,0)); G['T'].append((o,i,j,f,q,m0.inverted()@G['H0i']@C.inv@o.matrix_world,(C.inv@o.matrix_world).inverted()))
    C.dup(T,stay=False)
    wr=C.split('kv_mob','mo_wire',mat='kv_stl'); C.only([o for o in bpy.data.objects if o.name in('kv_mob','kv_mobl')]+[wr],'A'); C.act([wr],pos=[(0,0),(.26,1.6,DROP)],show=(None,.24)); C.act([bpy.data.objects['kv_mob'],bpy.data.objects['kv_mobl']],show=(None,0.))
    G['tb']=C.tubes('mo_band',4,161,M['kv_blk'],seg=8); G['tl']=C.tubes('mo_bandl',2,161,M['kv_ledw'],seg=6,light='glow')
    # ---- 앞 방의 살림
    skip={hub,*T}; near=lambda x0,x1,y0,y1,z1=2.2,z0=.03,kinds=('MESH','EMPTY'):[o for o in bpy.data.objects if o.type in kinds and o not in C.clones and o not in skip and not(o.parent) and not o.name.startswith(('RB_','cm','D_','kv_r1','kv_fin','kv_tw','kv_lin','kv_mob','mo_')) and(lambda c:x0<c[0]<x1 and y0<c[1]<y1 and z0<c[2]<z1)(C.center(o))]
    def part(n,x0,x1,y0,y1,z0=.03,z1=2.2): o=C.split(n,'mo_'+n,where=(x0,x1,y0,y1,z0,z1),whole=True); return [o] if o else []
    b1=near(6.3,9.1,9.4,10.9)+[]; b2=near(3.3,6.2,5.7,8.1)+part('kv_r1',3.3,6.2,5.7,8.1); C.act(b1,pos=[(.04,(0,0,0)),(.86,(.2,5.9,0),bez(.45,.70))]); C.act(b2,pos=[(.10,(0,0,0)),(.88,(-3.4,-4.6,0),bez(.45,.70))]); print('작업대',len(b1),len(b2))
    tb=part('kv_r1s',8.0,10.6,4.5,7.1,.021,1.3)+part('kv_r1g',8.0,10.6,4.5,7.1,.0,1.3)+near(8.0,10.6,4.5,7.1,1.95); gr=[bpy.data.objects[f'kv_gear{i}'] for i in range(4)]; tb=[o for o in tb if o not in gr]; C.act(tb,pos=[(.14,0),(.64,-1.95,bez(.45,.6))]); G['gr']=[(o,C.inv@o.matrix_world,r) for o,r in zip(gr,(.344,.151,.141,.112))]; print('톱니 탁자',[o.name for o in tb][:12])
    cn=near(11.5,15.8,8.6,10.9,3.6)+[o for o in bpy.data.objects if o.type=='LIGHT' and np.hypot(*(C.center(o)-[13.23,9.75,1.22])[:2])<.1]; ml=near(4.6,8.0,.6,3.2,2.8)+[o for o in bpy.data.objects if o.type=='LIGHT' and np.hypot(*(C.center(o)-[6.1,2.,2.18])[:2])<.1]; C.act(cn,pos=[(.10,0),(.80,-3.6,bez(.45,.7))]); C.act(ml,pos=[(.18,0),(.86,-2.7,bez(.45,.7))])
    done=set(b1+b2+tb+gr+cn+ml); st=[o for o in near(5.5,16,3.0,9.4,2.2,.01) if o not in done and o.type=='EMPTY']; C.act(st,pos=[(.05,0),(.50,-1.3,bez(.45,.7))],each=True,lag=lambda c:.02*(c[0]%5)); b3=[o for o in near(14.2,15.6,3.0,5.8) if o not in done and o not in st]; C.act(b3,pos=[(.12,0),(.70,-1.4,bez(.45,.7))]); print('내려가는 것',len(cn),len(ml),len(st),len(b3))
    lp=C.find('kv_lamp','kv_bulb',room=0); lx=[C.center(o)[:2] for o in lp]; lp+=[o for o in bpy.data.objects if o.type=='LIGHT' and abs(C.center(o)[2]-2.35)<.03 and min(np.hypot(*(C.center(o)[:2]-q)) for q in lx)<.15]; C.act(lp,pos=[(.06,0),(.56,1.4,bez(.42,.7))],each=True,lag=lambda c:.012*c[0])
    # ---- 엔진
    en=C.find('kv_eng','kv_pipe','kv_yoke','kv_cradle','kv_holo','kv_lpc','kv_hp','kv_lpt',room=1); fan=[bpy.data.objects['kv_fan']]; C.only(en+fan,'B'); G['fan']=fan; C.cut(en,'cx','x'); G['fl']=[bpy.data.objects['kv_fl']]; G['Bm']=TR((28.5,5.9,1.72))@RX(math.degrees(.10)); print('엔진',len(en))
    for nm,m in (('C',.1),('K',1.2),('T',1.76),('E',3.0)):
        O=[o for o in en if o.name.startswith({'C':('kv_engC','kv_engdC','kv_hp'),'K':('kv_engK','kv_engg'),'T':('kv_engT','kv_lpt'),'E':('kv_engE',)}[nm]) and not(nm=='C' and o.name.startswith('kv_hpt'))]; O+=[o for o in en if nm=='T' and o.name.startswith('kv_hpt')]; ts=np.linspace(.9,1.74,200); t0=float(ts[np.argmin(np.abs(np.array([XH(t) for t in ts])-xe(m)))]); C.act(O,pos=[(0,tuple(AXD*.34)),(t0+.06,tuple(AXD*.34)),(t0+.40,(0,0,0),LAND)])
    # ---- 다음 방: 체험 자리와 허공의 판
    P=[(28.5+q*math.cos(rad(a)),6.0+q*math.sin(rad(a))) for a,q in((98,4.75),(114,4.75),(171,4.7),(187,4.7),(203,4.75))]
    for i,(x,y) in enumerate(P):
        O=[C.split(n,f'mo_post{i}_{n}',where=lambda c,x=x,y=y:(np.hypot(c[:,0]-x,c[:,1]-y)<.42)&(c[:,2]>.0195)&(c[:,2]<1.5)) for n in('kv_r2','kv_r2s','kv_r2g')]; t0=1.36+.07*[2,1,0,3,4][i]; C.act([o for o in O if o],pos=[(0,-1.32),(t0,-1.32),(t0+.46,0,LAND)])
    C.act(C.find('kv_h0','kv_h1',room=1),size=[(0,.01),(1.95,.01),(2.35,1.,bez(.3,.36))],pivot='mid',show=(1.95,None),each=True)
def pose(C,u):
    t=C.t; w=float(UW(t)); up=float(UP(t)); sh=float(SH(t)); co=float(CO(t)); bl=float(BL(t)); q=G['q0'].slerp(G['q1'],up).to_matrix().to_4x4(); sp=float(SPF(t)); s0=float(SPF(0)); phi=rad(-(sp-s0)*.42)
    def org(X): c=ce(X); c[2]=EC[2]; return HUB+(c-HUB)*np.array([0,up,up])+np.array([X-HUB[0],0,0])
    XA,XB=float(XH(t)),float(XF(t)); HA=TR(tuple(org(XA)))@q; HB=TR(tuple(org(XB)))@q
    for o,i,j,f,q_,rel,bi in G['T']:
        if j==0: on=t<1.50; R=R0-.0*w+(.80+.40-R0)*sh-.52*bl; k=1-.12*sh-.55*bl; L=HB@mt(*fr(f+phi,q_,w,False,R,0))@Matrix.Scale(k,4)@rel
        else: on=t<T_G; tail=.62*SCL; R=R0+(1.36-R0)*sh; R=R+(.30-R)*co; k=1-.55*co; L=HA@mt(*fr(f+phi*.45,(q_-.20*w)*(1-.5*co),w,True,R,.0))@Matrix.Scale(k,4)@rel
        C.show([o],on); on and C.move([o],L@bi)
    # 고리의 쇠테와 빛 테
    F=np.linspace(0,2*pi,161); on=t<T_G
    if on:
        R=R0+(1.36-R0)*sh; R=R+(.30-R)*co; P=np.array([[fr(f+phi*.45,(q_-.20*w)*(1-.5*co),w,True,R,0)[:2] for f in F] for q_ in(-.64,-.2,.2,.64)]); m=np.array(HA); X=lambda p:p@m[:3,:3].T+m[:3,3]; G['tb'].set(X(P[:,:,0]),np.array([.011,.004,.004,.011])); G['tl'].set(X(np.stack([P[0,:,0]-P[0,:,1]*.016,P[3,:,0]+P[3,:,1]*.016])),.006)
    else: G['tb'].set(None); G['tl'].set(None)
    # 톱니가 한 번 힘차게 돈다
    y=-1.95*float(bez(.45,.6)(np.clip((t-.14)/.50,0,1))); an=200*float(S(0,.62,t))
    for i,(o,b,r) in enumerate(G['gr']): C.move([o],TR((0,0,y))@b@RX(an*.344/r*(1 if i==0 else -1))@b.inverted())
    # 엔진: 틀이 지나간 데까지만 보인다
    C.turn(cx=-1e4 if t<.88 else XA+OFF[0]+.02 if t<1.74 else 1e4); C.show(G['fan'],t>1.02); Bm=G['Bm']; C.move(G['fan'],Bm@Matrix.Rotation(rad(sp),4,'X')@Matrix.Diagonal((1,.30+.70*bl,.30+.70*bl,1))@Bm.inverted())
    for o in G['fl']: o.data.energy=22*float(S(1.3,1.8,t))
def dist(p,u,l):
    t=u*SEC; q=C_.hull(p); x,y=np.minimum(q[...,0],17.3),q[...,1]; z=p[...,2]; wl=(x>17.)|(y<.95); ce_=(z>(2.70 if l=='A' else 2.88))&~wl; e=C_.eye; k=(2.95-e[2])/np.maximum(z-e[2],.3); rc=np.hypot(e[0]+(p[...,0]-e[0])*k-C0[0],e[1]+(p[...,1]-e[1])*k-C0[1]); r=np.hypot(x-C0[0],y-C0[1]); d=np.where(ce_,RC(t)-rc,np.where(z>.17,float(RF(t-.05)),float(RF(t)))-r)
    if l=='B':
        v=p-np.array([10.6,6.1,0]); ra=np.hypot(v[...,0],v[...,1]); a=(np.degrees(np.arctan2(v[...,1],v[...,0]))+36+180)%360-180; m=(ra>5.2)&(ra<5.78)&(np.abs(a)<77.5)&(z<3.24)&(z>.021); d=np.where(m,np.radians(78.5*float(ARC(t))-np.abs(a))*5.45,d)
        w=p-EC; ax=w@AXD; rr=np.sqrt(np.maximum((w*w).sum(-1)-ax*ax,0)); d=np.where((t>.88)&(rr<1.50)&(z>.118)&(z<3.04)&(np.abs(ax)<3.2)&(np.hypot(p[...,0]-C0[0],p[...,1]-C0[1])<3.4),np.maximum(d,1.),d)
    if d.ndim==2: m=d>0; d=np.where(m&~solid(m),-1.,d)
    return d
