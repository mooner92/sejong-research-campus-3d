"""경제전망실(KDI_1) → 글로벌·북한경제연구실(KDI_2): 속이 다 보이던 경제 다음에, 가려진 경제를 비춰 읽는다
안쪽 벽에서 남색 벨벳이 천장을 타고 달려 나와 유리 장치 위로 내려앉는다 → 탱크가 받침째 가라앉고 천이 따라 내려앉으며 주름이 능선과 골짜기로 굳는다. 옷단이 걷혀 돌 탁자가 드러난다
→ 촬영 창의 네모난 빛이 산을 훑는 자리부터 벨벳이 청동 비탈로 바뀌고 마을 불이 켜지고, 뒤에서는 위성사진이 한 장씩 켜진다. 천장은 천이 지나가며 가린 사이에 바뀐다
  python morph2.py morph_kdi_leg1 strip"""
from morph2 import *
import inst_kdi as KD, tex_kdi as TK
K='KDI'; I0=1; SEC=2.9; OFF=(18.8,0.); SOFT_EDGE=.3
ca,sa=math.cos(KD.A1),math.sin(KD.A1); at=lambda x,y=0.:(24.55+x*ca-y*sa,7.95+x*sa+y*ca)                       # 물 모형 좌표 → 앞 방 좌표
RX0,RX1,RY0,RY1=TK.TX0-18.8,TK.TX1-18.8,TK.TY0,TK.TY1                                                          # 지형 탁자(앞 방 좌표)
# ---- 시간표
ZA=3.33; LEN=8.15; Y0,Y1=.80,11.05
LEAD=Keys((.05,Y0),(.60,Y1,bez(.30,.62)))                                                                       # 천 앞머리
REL=.50; GRV=15.                                                                                                # 놓이는 때와 떨어지는 빠르기
SLOPE=Keys((.52,.30),(1.10,2.9,LIN),(1.38,2.7,LIN),(1.62,6.,LIN)); FIT=Keys((1.34,0),(1.72,1,SOFT)); SWELL=Keys((1.10,0),(1.50,1,SOFT))      # 천이 버티는 기울기, 땅에 달라붙는 정도, 산이 밀어 올리는 정도
SINKT={'S':(1.10,1.56),'K':(1.08,1.52),'C':(1.06,1.52),'V':(1.08,1.40),'O':(1.08,1.40)}; BASE=Keys((1.18,0),(1.36,-.62,SOFT))
MARG=Keys((.60,1.30),(1.30,1.22,LIN),(1.58,.21,SOFT),(1.92,.125,SOFT),(2.0,0.,LIN)); NEAR=Keys((.72,.55),(1.08,1.30,SOFT))                                            # 탁자 밖으로 늘어진 폭
STORY=Keys((1.58,0.),(2.84,7.15,bez(.30,.55)))                                                                  # 촬영 창의 이야기 시각
RIM=Keys((1.12,-.2),(1.30,1.4,LIN),(1.72,18.,LIN)); SHUT=Keys((1.30,3.5),(1.92,0,HEAVE)); TANK={k:Keys((a,0),(b,-3.3,bez(.45,.55))) for k,(a,b) in SINKT.items()}
clock=lambda C,u:(0.,float(STORY(u*SEC))-7.15 if u*SEC<2.84 else -1e-6)
G={}
TOPS=[('S',KD.XS,.58,3.13),('K',KD.XK,.50,2.86),('C',KD.XC,.82,2.82),('V',KD.XV,.22,1.71),('O',KD.XO,.47,1.53)]
DX=.06; gx=np.arange(19.4,30.0,DX); gy=np.arange(2.2,12.6,DX); GX,GY=np.meshgrid(gx,gy); BOX=(gx[0],gx[-1],gy[0],gy[-1])
OFS=np.array([.02,.05,.09,.125,.14,.155,.17,.19,.22,.27,.34,.43,.54,.66,.80,.95,1.12,1.30]); NB_=len(OFS)
def smax(a,b,w): h=np.clip(.5+.5*(a-b)/w,0,1); return b+(a-b)*h+w*h*(1-h)
def clothmat():
    m=M['kdi_vel'].copy(); m.name='mo_velvet'; T=m.node_tree; N=NT(T); p=T.nodes['Principled BSDF']; w=p.inputs['Sheen Weight']; T.links.new(N.math('MULTIPLY',w.links[0].from_socket,.40),w); c=p.inputs['Base Color']; T.links.new(N.n('ShaderNodeMix',{'data_type':'RGBA','blend_type':'MULTIPLY'},i0=1.,i6=c.links[0].from_socket,i7=(.62,.62,.66,1)).outputs[2],c); uv=N.n('ShaderNodeUVMap').outputs[0]; wv=N.n('ShaderNodeVectorMath',{'operation':'ADD'},i0=uv,i1=N.n('ShaderNodeVectorMath',{'operation':'SCALE'},i0=N.n('ShaderNodeTexNoise',Vector=uv,Scale=.8,Detail=2.).outputs['Color'],Scale=1.3).outputs[0]).outputs[0]; wr=N.math('ADD',N.noise(N.n('ShaderNodeMapping',Vector=wv,Rotation=(0,0,.6),Scale=(1.,.55,1)).outputs[0],1.5,2,.45),N.math('MULTIPLY',N.noise(wv,3.6,2,.45),.35)); b0=p.inputs['Normal'].links[0].from_socket; T.links.new(N.n('ShaderNodeBump',Strength=.85,Distance=.07,Height=N.math('MULTIPLY',wr,C_.knob(N,'wr',1.)),Normal=b0).outputs[0],p.inputs['Normal']); p.inputs['Sheen Tint'].default_value=hexc('#6f86c8'); i,src=surf_in(T); q=N.n('ShaderNodeAttribute',{'attribute_type':'GEOMETRY','attribute_name':'q'}).outputs['Fac']; n=N.noise(N.n('ShaderNodeTexCoord').outputs['Object'],5.,5,.6)
    f=N.n('ShaderNodeMapRange',{'interpolation_type':'SMOOTHSTEP'},Value=N.math('ADD',q,N.math('MULTIPLY',N.math('SUBTRACT',n,.5),.9)),From_Min=.36,From_Max=.64).outputs[0]; T.links.new(N.n('ShaderNodeMixShader',i0=f,i1=N.n('ShaderNodeBsdfTransparent').outputs[0],i2=src).outputs[0],i); aov(T,f); return m
def setup(C):
    global C_; C_=C; G.clear(); f=lambda r,*n:C.find(*['kdi_'+q for q in n],room=r); lx=lambda c:(c[:,0]-24.55)*ca+(c[:,1]-7.95)*sa
    # ---- 앞 방: 탱크마다 나눠 가라앉힌다
    T={k:[] for k in TANK}; cut=lambda n,k,a,b:T[k].append(C.split(n,name=f'mo_{k}_{n}',where=lambda c:(lx(c)>a)&(lx(c)<b),whole=True)); one=lambda *n:[bpy.data.objects['kdi_'+q] for q in n]
    for n in('kdi_mbrass0','kdi_mglass'): cut(n,'S',2.24,9); cut(n,'C',-1.16,.8); cut(n,'K',.2,9); cut(n,'V',-2.2,.2); T['O']+=[bpy.data.objects[n]]
    cut('kdi_under','S',2.,9); T['S']+=one('chip','ws','wsm'); T['C']+=one('under','gauge','wc','wcm','float'); T['K']+=one('flow'); T['V']+=one('wheel','fatw'); T['O']+=one('drum1','og','ogf'); A_=[o for v in T.values() for o in v if o]
    for k,v in T.items(): C.act([o for o in v if o],pos=TANK[k])
    base=one('mbase','mbaseg'); C.act(base,pos=BASE); dawn=f(1-1,'dawn'); C.act(dawn,pos=[(.02,0),(.84,-3.45,bez(.40,.60))]); bn=f(0,'bench'); C.act(bn,pos=[(.55,0),(1.05,-.56,SOFT)]); fx=[o for o in f(0,'fix') if C.center(o)[2]>3]; C.act(fx,pos=[(.03,0),(.34,.45,SOFT)]); C.only(A_+base+dawn+bn+fx,'A'); print('앞 방',{k:len(v) for k,v in T.items()},len(dawn),len(bn),len(fx))
    # ---- 다음 방
    pl=f(1,'sat'); pl=[o for o in pl if o.name.lstrip('0').startswith('kdi_sat')]; C.act(pl,pos=[(0,2.12),(1.16,2.12),(1.74,0,HEAVE)]); tr=f(1,'track','head','lens'); C.act(tr,pos=[(0,.56),(.98,.56),(1.42,0,HEAVE)]); fi=[o for o in f(1,'fin') if o.name in('kdi_fin','kdi_fing','kdi_fint')]; C.act(fi,pos=SHUT)
    te=f(1,'terrain','dam','fab','beads','skirt','sea','table'); C.act(te,size=lambda t:np.array([1,1,max(float(SWELL(t)),1e-3)]),pivot=(43.6,7.35,0.),show=(1.04,None)); C.only(te,'B')
    fb=f(1,'fab'); C.act(fb,pos=[(0,-.15),(1.84,-.15),(2.16,0,SOFT)])
    f2=f(1,'fins2'); C.act(f2,pos=[(0,.26),(.62,.26),(.98,0,SOFT)]); C.only(f2,'B')
    ki=f(1,'kilo','bell'); C.act(ki,pos=[(0,-1.9),(1.30,-1.9),(1.92,0,HEAVE)]); d3=f(1,'drape3'); C.cut(d3,'dr','y'); C.only(pl+tr+fi+ki+d3,'B'); print('다음 방',len(pl),len(tr),len(fi),len(ki),len(d3))
    L=C._lit()
    for o in ki+fi: e=C.copy(o,'mo_st_'); e.matrix_world=o.matrix_world.copy(); C.A[e]=1; C._link(o,e,L)                      # 앞 방에서 문 너머로 보이던 것은 그대로 남긴다
    # ---- 벨벳
    D=np.load(I.TX+'kdi_terr.npz')['h'].astype('f8')*KD.HK+KD.GZ; ny,nx=D.shape; e=OFS[::-1]; nb=len(e); ax=lambda a,b,n:(np.concatenate([np.full(nb,a),np.linspace(a,b,n),np.full(nb,b)]),np.concatenate([-e,np.zeros(n),e[::-1]]))
    G['x'],G['ex']=ax(RX0,RX1,241); G['y'],G['ey']=ax(RY0,RY1,211); k,n=len(G['y']),len(G['x']); X,Y=np.meshgrid(G['x'],G['y']); G['terr']=bilin(np.maximum(D,KD.GZ+.002),np.stack([X,Y],-1),(RX0,RX1,RY0,RY1),7.2/(nx-1)); G['Hc']=np.where((GX>RX0-.13)&(GX<RX1+.13)&(GY>RY0-.13)&(GY<RY1+.13),bilin(np.maximum(D,KD.GZ),np.stack([GX,GY],-1),(RX0,RX1,RY0,RY1),7.2/(nx-1)),0.)
    hy=np.hypot(X-(44.29-18.8),Y-6.79); G['terr']=np.maximum(G['terr'],.84-1.2*np.maximum(hy-.30,0)); hy=np.hypot(GX-(44.29-18.8),GY-6.79); G['Hc']=np.maximum(G['Hc'],np.where(hy<.3,.84,0))
    G['g']=C.grid('mo_cloth',k,n,clothmat(),shadow=False).uv(9.6,8.9); L=C._lit(); c=G['g'].o; [C._link(bpy.data.objects[q],c,L) for q in('kdi_terrain','kdi_mbrass0')]; c.data.polygons.foreach_set('use_smooth',np.ones(len(c.data.polygons),bool))
    # 촬영 창이 지나가는 때: 길에서 옆으로 번진다
    r=np.full(X.shape,99.)
    for s in np.arange(.15,7.0,.05): (px,py),_=TK.scan(s); r=np.minimum(r,s+np.hypot(np.maximum(np.abs(X-px+18.8)-TK.FX/2,0),np.maximum(np.abs(Y-py)-TK.FY/2,0))/1.9)
    print('드러나는 때',r.min().round(2),r.max().round(2)); G['rev']=np.minimum(r,6.1+.12*(r-6.1).clip(0))
    x,y=(GX-24.55)*ca+(GY-7.95)*sa,-(GX-24.55)*sa+(GY-7.95)*ca; G['base']=(np.abs(x)<4.02)&(np.abs(y)<1.05)
def tanks(X,Y,t):
    """탱크마다 걸린 천의 높이: 꼭대기는 팽팽하고, 가파르게 떨어져 아래로 갈수록 퍼진다. 둘레로 주름이 갈라진다"""
    Z=np.full(X.shape,.03); kk=float(SLOPE(t)); w=float(S(.70,1.05,t)); o=float(S(.62,.95,t))
    for k,c,r,z in TOPS:
        x,y=at(c); h=max(z+float(TANK[k](t))+.05,.031); a=np.arctan2(Y-y,X-x); d=np.hypot(X-x,Y-y)-r-.05; v=np.sin(dict(S=8,K=7,C=10,V=5,O=7)[k]*a+1.3*np.sin(2*a+c)+d*.9); f=1.2*np.sign(v)*np.abs(v)**.75+.4*np.sin(17*a+2.+1.7*np.sin(3*a)); big=z>2
        d=d-(.15 if big else .05)*o*f*S(0,.55 if big else .3,d); e=(h-.03)*np.clip(1-kk*np.maximum(d,0)/(h-.03),0,1)**(1+(.85 if big else .3)*w)+.03; Z=smax(Z,e-.015*S(-.15,0,d),.09*w+.01)
    return Z
def pose(C,u):
    t=C.t; g=G['g']; C.turn(dr=float(Keys((1.05,.6),(1.80,11.2,HEAVE))(t)))
    s=float(STORY(t))
    for k in range(8,12): M[f'kdi_sat{k}'].node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value=.03+1.65*KD.sm((s-TK.satsec(k))/.55)                  # 앞 바퀴에서 남은 사진은 꺼 둔다
    C.turn(wr=float(S(.3,.8,t))*(1-.8*float(FIT(t))))
    if t<.05 or s>7.10: g.set(None); return
    x0,y0=np.meshgrid(G['x'],G['y']); ex,ey=np.meshgrid(G['ex'],G['ey']); m=float(MARG(t)); X=x0+np.clip(ex,-m,m); Y=y0+np.clip(ey,-m,min(m,float(NEAR(t))))
    if t<REL+.12:                                                                                              # 천장을 타고 달려 나온다: 앞머리에서 잰 거리로 자리를 준다
        a=(1-(Y-Y.min())/np.ptp(Y))*LEN; y1=float(LEAD(t)); Yl=np.maximum(y1-a,Y0); w=float(S(REL-.10,REL+.12,t)); Y=Yl*(1-w)+Y*w; out=y1-a>Y0
    else: a=(1-(Y-Y.min())/np.ptp(Y))*LEN; out=np.ones(X.shape,bool)
    v=1-float(S(.50,.66,t)); air=ZA+.035*np.sin(1.9*X-2.2*a+9*t)*v+.03*np.sin(3.1*X+1.4*a-7*t)-(.34*np.exp(-a/.42)+.05*np.exp(-a/.42)*np.sin(5*X+11*t))*v*float(S(.05,.2,t)); air=np.where(out,air,3.47)
    f=np.maximum(t-REL-.05*(a/LEN),0); air=air-.5*GRV*f*f; H=np.where(G['base'],max(.50+float(BASE(t)),0.),0.); w=float(SWELL(t)); k_=float(SLOPE(t)); P=np.stack([X,Y],-1); inside=(ex==0)&(ey==0); fit=float(FIT(t)); tk=tanks(X,Y,t)
    Z=np.maximum(bilin(tent(np.maximum(H,(G['Hc']+.07)*w) if w>0 else H,DX,k_),P,BOX,DX),tk); To=np.maximum(bilin(tent(H,DX,k_),P,BOX,DX),tk) if w>0 else Z; Z=np.maximum(np.where(inside,Z,To),.03)
    if w>0:                                                                                                    # 탁자 밖으로 늘어진 자락
        i=np.clip(np.arange(X.shape[1]),NB_,X.shape[1]-NB_-1); jj=np.clip(np.arange(X.shape[0]),NB_,X.shape[0]-NB_-1); Ze=(Z*(1-fit)+(G['terr']+.06)*fit)[jj][:,i]; off=np.maximum(np.abs(X-x0),np.abs(Y-y0)); top=.59*w+.03; Zs=np.maximum(Ze-9*off,np.where(off<.13,top,top-12*(off-.13))); Z=np.where(inside,Z,np.maximum(np.maximum(Z*(1-fit)+.03*fit,Zs),.03))
    st=float(S(.62,.92,t))*(1-float(S(1.35,1.85,t))); lay=np.where(inside,G['terr']+.06,Z); Z=np.where(inside,Z*(1-fit)+lay*fit,Z); zz=smax(air,Z,.10*(1-fit)+.004)
    zz=np.maximum(zz+.012*st*rag(X*1.3+.4*np.sin(2*Y),3)*S(.0,.2,zz-.05),.025)
    q=np.clip(.5+(G['rev']-s)/.55,0,1.6)*1.0+(0 if s>.01 else 2); q=np.where(inside,q,np.maximum(q,0)); zz=np.where(inside,zz-.042*S(1.2,.5,q)*fit,zz); g.set(np.stack([X,Y,zz],-1),q=q)
def dist(p,u,l):
    t=u*SEC; q=C_eye(p); x,y,z=p[...,0],p[...,1],p[...,2]; d=np.hypot(np.maximum(np.maximum(RX0-x,x-RX1),0),np.maximum(np.maximum(RY0-y,y-RY1),0)); r=float(RIM(t))-d
    r=np.where((z>3.18)&(y<11.15),float(LEAD(t))-y-.30,r)                                                      # 천장: 천의 앞머리가 지나간 뒤
    r=np.where((x>31.95)&(y<11.1)&(y>1.),(t-1.83)*30,r)                                                          # 안쪽 벽은 커튼이 다 쳐질 때까지 그대로
    far=x>34.6; r=np.where(far&(y>11.),(t-1.93)*30,r)
    if l=='B' and t>1.0: r=np.where((x>31.)&(x<31.9)&(y<11.05)&(z>.03)|(x>32.4)&(x<35.12)&(y>11.1)&(y<14.9)&(z>.03)&(np.abs(x-33.7)<.7)|(x>34.95)&(x<35.12)&(y>11.1)&(z>float(SHUT(t))+.01)|(y<4.2)&(y>.88)&(z>1.38)&(x>22.4)&(x<28.95)|(z>2.7)&(z<3.2)&(x>22.)&(x<27.6)&(y>5.)&(y<9.8),np.maximum(r,1.),r)
    return r
C_eye=lambda p:p
