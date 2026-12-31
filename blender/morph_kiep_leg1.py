"""무역통상안보(KIEP_1) → 세계지역연구(KIEP_2)
부두와 크레인이 탁자 속으로 내려가고 바다가 그 자리를 덮는다. 배들이 뱃길을 따라 나아간다 → 바다가 가운데로 부풀어 둥근 수평선이 생기고, 배들이 그 너머로 넘어간다
→ 바다가 가운데로 죄어들어 공으로 닫히고 대륙이 물 밖으로 드러난다(지구의). 탁자의 황동 테와 나무 테두리가 함께 들려 자오환과 지평환이 되고, 서랍장은 바닥으로 내려앉으며 그 속에 있던 벤치 둘을 제자리에 남긴다 → 자오환이 지구의 둘레를 반 바퀴 돌며 그 면이 지나간 자리부터 방이 바뀐다
거꾸로: 같은 장을 1.1배로 되돌린다(서랍장이 올라오며 벤치를 품고, 지구가 펼쳐져 바다가 되고, 배들이 수평선에서 돌아온다)
엔진은 morph2.py: python morph2.py morph_kiep_leg1 strip"""
from morph2 import *
import inst_kiep as KP
from morph_kiep_edge import mend,clean
K='KIEP'; I0=1; SEC=2.7; OFF=(16.,0.); SOFT_EDGE=.05; DEPTH=(.01,.07)
BACK=Keys((0,0),(2.5,1,SOFT))
pi=math.pi; GC=np.array([25.7,6.05,1.68]); GR=.98; ZS=.612                                       # 지구의의 자리(앞 방 좌표)와 반지름, 바다의 높이
CX,CY,LX,LY=26.05,7.55,9.07,4.77                                                                  # 바다가 될 탁자 윗면
Rz=lambda a:np.array(Matrix.Rotation(a,3,'Z')); Ry=lambda a:np.array(Matrix.Rotation(a,3,'Y'))
RT=Rz(-.9)@Ry(math.radians(23.4)); RF=RT@Rz(2.25)                                                 # 정지 화면의 지구의 자세
# 평평할 때: 경도는 -x 쪽으로, 위도는 -y 쪽으로. 공으로 닫히면 이음새가 뒤로 간다
BASE=np.array([[0,-1,0],[0,0,-1],[1,0,0]],'f8')                                                   # 물체의 x(경도 0) → 위, y(동쪽) → -x, z(북극) → -y
def _quat(R): return Matrix(R.tolist()).to_quaternion()
_an=[(_quat(RF@(BASE@Rz(-a)).T).angle,a) for a in np.linspace(-pi,pi,721)]; LQ=min((min(q,2*pi-q),a) for q,a in _an)[1]; PSI=math.radians(-75); L0=LQ-PSI; Q0,Q1=_quat(BASE@Rz(-LQ)),_quat(RF)
if Q0.dot(Q1)<0: Q1=-Q1
TILT=Keys((1.12,0),(2.05,1,SOFT)); SPIN=Keys((.75,0),(2.66,1,GLIDE))
def QT(t): return np.array(Q0.slerp(Q1,TILT(t)).to_matrix())                                       # 축이 서는 자세(이음새는 늘 뒤에 있다)
def ROT(t): return QT(t)@Rz(PSI*(1-SPIN(t)))                                                      # 지구의의 자세: 거기에 제 축으로 도는 것을 더한다. 바다 격자에서는 그만큼 그림만 민다
W_=Keys((.50,0),(1.44,1,bez(.46,.42))); WZ=Keys((.10,0),(1.38,1,bez(.34,.46)))                     # W_ 가운데로 죄어듦, WZ 부풀어 오름(먼저). 그 사이에 바다의 등이 수평선이 된다
KC=Keys((.50,0),(1.36,1,SOFT)); LIFT=Keys((.80,0),(1.60,1,SOFT))
NE=lambda f:2+400*(1-f)**9                                                                    # 네모(큰 값)에서 원(2)으로: 테와 바다가 같은 모양으로 둥글어진다
FR_=Keys((.42,0),(1.56,1,bez(.5,.40)))
def srf(U,V,t,h=0.):
    """바다의 점. U,V 는 -.5...5(가로·세로), h 는 겉에서 뜬 높이"""
    def P(U,V):
        w=float(W_(t)); la=LQ+2*pi*U; ph=pi*V; d=np.stack([np.cos(ph)*np.cos(la),np.cos(ph)*np.sin(la),np.sin(ph)],-1)@QT(t).T; k=float(KC(t)); c=np.array([CX,7.35,ZS+.02+GR])*(1-k)+GC*k; S_=c+GR*d; e=np.clip((np.abs(2*U)**6+np.abs(2*V)**6)**(1/6),0,1.2)**2.4;                 # 가장자리는 다 닫힐 때까지 탁자에 붙어 있다
        z_=float(WZ(t)); wz=z_*(1-e*(1-w)**.35)
        n=NE(float(FR_(t))); a,b=np.abs(2*U),np.abs(2*V); m=np.maximum(np.maximum(a,b),1e-6); g=np.maximum((a/m)**n+(b/m)**n,1.)**(-1/n); x=CX-LX*U*g; y=CY-LY*V*g; return np.stack([x+(S_[...,0]-x)*w,y+(S_[...,1]-y)*w,ZS+(S_[...,2]-ZS)*wz],-1)
    p=P(U,V)
    if np.ndim(h)==0 and h==0: return p
    e=.004; a=P(U+e,V)-p; b=P(U,V+e)-p; n=np.cross(a,b); n/=np.maximum(np.linalg.norm(n,axis=-1,keepdims=True),1e-9); return p+n*np.asarray(h)[...,None]
UV=lambda x,y:((CX-x)/LX,(CY-y)/LY)
# ---- 자오환이 도는 각: 반 바퀴
TH1=math.degrees(-.9); TA=135.;  FAN=Keys((1.20,0),(2.38,180,bez(.34,.40))); BETA=Keys((1.0,0),(1.62,90,SOFT))
def side(p,t):
    """다음 방인 정도 0..1"""
    w=float(FAN(t)); q=C_.hull(p); c=GC[:2]; d=np.maximum(fan(q,c,TA,w),fan(q,c,TA-180,w)) if w>.01 else np.full(p.shape[:-1],-9.)
    if w>179.9: d=np.full(p.shape[:-1],9.)
    k=soft(d,SOFT_EDGE); m=d>0; z=clean(m); return np.where(z==m,k,z.astype('f4'))
def front(p,u,l,pa):
    t=u*SEC; e=C_.eye; pa,da,oa=mend(pa,e); x,y,z=pa[...,0],pa[...,1],pa[...,2]; air=(x>17.6)&(x<32.3)&(y>3.2)&(y<13.2)&(z>.55)&(z<2.6)&(np.hypot(x-GC[0],y-GC[1])>1.5)
    ka=np.where(oa,1.,side(np.where(air[...,None],e+(pa-e)*40,pa),t))                             # 진열장 유리 너머의 물건은 거리가 짧게 적힌다. 빈 허공에 있는 점은 그 뒤의 벽으로 본다
    if l=='A': k=ka
    else: p,db,ob=mend(p,e); near=(db<2.8)&(p[...,2]>.9); k=side(np.where(near[...,None],pa,p),t); k=np.where(ob&(db>da),np.minimum(k,ka),k)      # 다음 방 겹에서 눈앞에 찍힌 점은 그 화소의 앞 방 자리를 따른다
    r=np.hypot(p[...,0]-GC[0],p[...,1]-GC[1]); own=(r<1.5)&(p[...,2]>.035)&(p[...,2]<2.95); return np.where(own,s1(1.5,2.3,t),k)      # 지구의와 받침은 두 겹에 똑같이 있으므로 방의 빛만 천천히 옮겨 간다
def layers(u): t=u*SEC; return 'A' if t<1.21 else 'B' if t>2.38 else 'AB'
def follow_(C,o,name=None):
    """원본과 같은 모양의 사본. 매 장 점을 다시 써서 바다를 따라 휜다"""
    q=o.copy(); g=bpy.context.evaluated_depsgraph_get(); q.data=bpy.data.meshes.new_from_object(o.evaluated_get(g),preserve_all_data_layers=True,depsgraph=g) if len(o.modifiers) else o.data.copy(); q.modifiers.clear(); q.name='mo_w_'+o.name; bpy.context.scene.collection.objects.link(q); C.clones.add(q); q.hide_render=True; h=Put(); h.o,h.l,h.on=q,'A',True; C.helpers.append(h); X=np.array(C.inv@o.matrix_world); v=get(q.data.vertices,'co',len(q.data.vertices),3,'f4').astype('f8'); return q,v,X
def loop(A,B,z,n):
    """네모(A,B 는 반폭)에서 원으로: 초타원"""
    a=np.arange(240)*2*pi/240; f=lambda q:np.sign(q)*np.abs(q)**(2/n); return np.stack([A*f(np.cos(a)),B*f(np.sin(a)),np.full(240,z)],-1)
def ring(prof):
    """단면의 네 모서리마다 고리 하나 → 각진 띠(모서리마다 점을 겹친다)"""
    P=[prof[i%4] for i in(0,1,1,2,2,3,3,0)]; return np.stack(P)
def setup(C):
    global C_; C_=C; D=bpy.data.objects; Z=KP.ZT; tab=lambda c:(c[:,0]>21.45)&(c[:,0]<30.65)&(c[:,1]>5.1)&(c[:,1]<10.02); ins=lambda c:(c[:,0]>21.515)&(c[:,0]<30.585)&(c[:,1]>5.165)&(c[:,1]<9.935); blk=lambda c:np.clip((c[:,0]-21.86)//1.2,0,6).astype(int)
    sea=C.split('kiep_r2','mo_sea0',where=lambda c:ins(c)&(c[:,2]>Z-.06)&(c[:,1]>7.0),mat='kiep_sea'); C.sea=sea
    up=C.pieces('kiep_r2','mo_yard',where=lambda c:ins(c)&(c[:,2]>Z+.0025)&(c[:,2]<1.45),by=blk)+C.pieces('kiep_r2s','mo_yards',where=ins,by=blk)+C.pieces('kiep_r2g','mo_yardg',where=lambda c:ins(c)&(c[:,2]>Z-.06)&(c[:,2]<1.45),by=blk)
    quay=C.split('kiep_r2','mo_quay',where=lambda c:ins(c)&(c[:,2]>Z-.0445)&(c[:,2]<Z+.003)&(c[:,1]<7.125)); qslab=C.split('kiep_r2','mo_qslab',where=lambda c:tab(c)&(c[:,2]>Z-.052)&(c[:,2]<Z+.003)&(c[:,1]<7.2),mat='kiep_yard')
    C.rim=C.split('kiep_r2','mo_rim',where=lambda c:tab(c)&(c[:,2]>Z-.068)&(c[:,2]<Z+.03),mat='kiep_brass'); cab=[C.split('kiep_r2','mo_cab',where=lambda c:tab(c)&(c[:,2]<Z+.05)),C.split('kiep_r2g','mo_cabg',where=lambda c:tab(c)&(c[:,2]<.2))]; C.cab=cab
    ob=[o for o in C.find('kiep_sts','kiep_dc','kiep_trk','kiep_trn','kiep_box','kiep_bon') if 21<C.center(o)[0]<31 and C.bounds(o)[:,2].min()>-1]; sink=lambda O,**k:C.act(O,pos=[(0,0),(.62,-1.80,bez(.55,.7))],show=(None,.62),**k)
    lag=lambda x:.02+.05*abs(x-23.2)
    for i in range(7): sink([o for o in up if o.name.endswith(f'_{i}')],lag=lag(22.4+1.2*i))
    for o in ob: sink([o],lag=lag(C.center(o)[0]))
    C.act([quay,qslab],pos=[(.30,0),(.74,-.4,SOFT),(1.32,-1.3,SINK)],size=[(.28,(1,1,1)),(.42,(.965,.94,1),SOFT)],pivot=(CX,CY,.6)); C.act(cab,pos=[(.66,0),(1.24,-.76,SINK)]); C.hide=[sea]
    C.cut(C.find('kiep_tarc',room=0),'tarc','u'); C.cut(C.find('kiep_lane',room=0),'lane','u')
    # 바다를 따라 휘는 것: 배와 뱃길
    C.ships=[]
    def ship(pre,ctrl,t0,t1,k):
        O=[o for o in D if o.name.startswith(pre) and not o.name.startswith('mo_')] if isinstance(pre,str) else pre; X=None; r=[]
        for o in O: q,v,X=follow_(C,o); r.append((q,v))
        C.hide.extend(O); C.ships.append((r,X,np.array(ctrl,'f8'),t0,t1,k))
    ship('kiep_shipA',[(26.65,7.46),(28.2,7.5),(29.4,6.8),(29.9,5.4)],.04,1.02,0)
    ship('kiep_shipB',[(25.2,9.17),(23.3,9.28),(22.7,7.9),(24.2,5.5)],.06,1.10,0)
    ship('kiep_shipC',[(23.0,7.34),(22.1,7.34),(21.9,6.3),(22.6,5.2)],.02,.80,0)
    T=sorted([o for o in D if o.name.startswith('kiep_tug')],key=lambda o:C.center(o)[0])
    for o,e,h in zip(T,((23.0,5.6),(29.6,6.2),(30.5,6.4)),(2.75,.2,2.6)):                         # 예인선은 제 자리 좌표가 없는 메시라 여기서 준다
        c=C.center(o); X=np.array(TR((c[0],c[1],Z-.03))@Matrix.Rotation(h,4,'Z')); m=c[:2]; a=np.array([math.cos(h),math.sin(h)]); ship([o],[m,m+a*.9,(m+a*.9+np.array(e))/2,e],.05,.95,0); r,X_,*k=C.ships[-1]; q,v=r[0]; Y=np.linalg.inv(X)@X_; C.ships[-1]=([(q,v@Y[:3,:3].T+Y[:3,3])],X,*k)
    C.hide+=[o for o in D if o.name.startswith('kiep_shipD')]
    C.lanes=[follow_(C,o) for o in C.find('kiep_lane',room=0)]; C.hide+=C.find('kiep_lane',room=0)
    # 바다 재질: 처음에는 탁자의 바다, 끝에는 지구의
    m=bpy.data.materials['kiep_sea'].copy(); m.name='mo_sea'; N,p=nt(m); X=N.math; T_=m.node_tree; uv=N.n('ShaderNodeSeparateXYZ',i0=N.n('ShaderNodeUVMap').outputs[0]).outputs; o=N.n('ShaderNodeCombineXYZ',i0=X('SUBTRACT',CX+LX/2,X('MULTIPLY',uv[0],LX)),i1=X('SUBTRACT',CY+LY/2,X('MULTIPLY',uv[1],LY)),i2=Z-.03).outputs[0]
    for n in [n for n in T_.nodes if n.type=='TEX_COORD']:
        for l in list(n.outputs['Object'].links): T_.links.new(o,l.to_socket)
    im=N.n('ShaderNodeTexImage',Vector=N.n('ShaderNodeCombineXYZ',i0=X('ADD',uv[0],C.knob(N,'spin',L0/2/pi)),i1=uv[1]).outputs[0]); im.image=bpy.data.images.load(I.TX+'kiep_globe.jpg',check_existing=True)
    g=C.knob(N,'gq'); f=N.n('ShaderNodeClamp',i0=X('SUBTRACT',X('MULTIPLY',g,2.),N.noise(o,1.3,4))).outputs[0]; mix=lambda a,b,t='FLOAT':N.n('ShaderNodeMix',{'data_type':t},i0=f,**({'i2':a,'i3':b} if t=='FLOAT' else {'i6':a,'i7':b})).outputs[0 if t=='FLOAT' else 2]
    b=p.inputs['Base Color'].links[0].from_socket; T_.links.new(mix(b,im.outputs[0],'RGBA'),p.inputs['Base Color']); T_.links.new(mix(.05,.42),p.inputs['Roughness']); T_.links.new(mix(1.,.25),p.inputs['Coat Weight']); T_.links.new(im.outputs[0],p.inputs['Emission Color']); T_.links.new(mix(0.,.2),p.inputs['Emission Strength'])
    bm=next(n for n in T_.nodes if n.type=='BUMP'); T_.links.new(mix(.32,0.),bm.inputs['Strength']); C.sheet=C.grid('mo_sheet',97,193,m); C.uu,C.vv=np.meshgrid(np.linspace(-.5,.5,193),np.linspace(-.5,.5,97))
    br=M['kiep_brass']; C.bead=C.tubes('mo_bead',2,241,br,seg=8); C.lw=C.grid('mo_loopw',8,240,M['kiep_wal'],wrap=True); C.lb=C.grid('mo_loopb',8,240,br,wrap=True); C.lm=C.grid('mo_loopm',8,240,br,wrap=True); a=np.linspace(-.5,.5,121); C.bd=np.concatenate([np.stack([a,0*a-.5],-1),np.stack([0*a+.5,a],-1)[1:],np.stack([-a,0*a+.5],-1)[1:],np.stack([0*a-.5,-a],-1)[1:]])
    # 다음 방의 지구의: 받침은 서랍장 속에서 올라오고, 고리와 구는 마지막에 이어받는다
    C.top=C.split('kiep_gst','mo_ring',where=lambda c:(c[:,2]>1.6295)&(np.hypot(c[:,0]-41.7,c[:,1]-6.05)>1.13)); st=[D['kiep_gst']]; C.dup(st); C.keep(st); C.st=st
    # 벤치: 처음부터 서랍장 속에 있다. 서랍장이 내려앉으면 드러나고, 지구의 쪽에서 한 뼘 앞으로 나와 제자리에 선다
    def bw(a0,a1): return lambda c:(lambda r,a:(r>3.5)&(r<4.1)&(a>a0)&(a<a1)&(c[:,2]<.5))(np.hypot(c[:,0]-41.7,c[:,1]-6.05),np.degrees(np.arctan2(c[:,1]-6.05,c[:,0]-41.7)))
    C.ben=[]
    for a0,a1 in((102.,133.),(137.,168.)):
        O=[q for q in(C.split(o,'mo_bench',where=bw(a0,a1)) for o in('kiep_r3','kiep_r3g')) if q]; am=math.radians((a0+a1)/2); C.dup(O); C.ben+=O; C.act(O,pos=[(0,(-.26*math.cos(am),-.26*math.sin(am),0)),(.98,(-.26*math.cos(am),-.26*math.sin(am),0)),(1.52,(0,0,0),bez(.42,.30))],show=(.76,None))
    print('벤치',len(C.ben),[C.bounds(o).round(2).tolist()[0]+C.bounds(o).round(2).tolist()[-1] for o in C.ben],flush=True)
    C.gl=[D['kiep_globe']]; C.fin=[C.top,D['kiep_merid']]; C.keep(C.gl+C.fin); print('배',[(len(r),X[:3,3].round(2).tolist()) for r,X,*_ in C.ships],'시작 경도',math.degrees(L0),flush=True)
SW=2.40                                                                                           # 진짜 지구의와 고리로 바꿔 끼우는 때(모양과 자세가 이미 같다)
def pose(C,u):
    t=C.t; w=float(W_(t)); C.show(C.hide,False); C.turn(spin=(LQ-PSI*(1-SPIN(t)))/2/pi,tarc=float(Keys((.0,1.001),(.42,-.01,bez(.35,.6)))(t)),gq=.75*s1(.80,1.55,t)+.25*s1(1.2,1.7,t)); on=t<SW
    C.show(C.gl+C.fin+[bpy.data.objects['kiep_globe.001']],not on); R_=ROT(t); c=Vector((41.7,6.05,1.68)); C.move(C.gl,TR(c)@Matrix((R_@RF.T).tolist()).to_4x4()@TR(-c))
    C.sheet.set(srf(C.uu,C.vv,t) if on else None); C.bead.set((lambda q:np.stack([q[:241],q[240:]]))(srf(C.bd[:,0],C.bd[:,1],t,.004+0*C.bd[:,0])) if .08<t<1.6 else None,.013*(1-s1(1.25,1.55,t)))
    # 테: 바다의 가장자리를 따라 오므라들며 들린다
    f=float(FR_(t)); h=float(LIFT(t)); n=NE(f); q=srf(*np.meshgrid(np.linspace(-.5,.5,49),np.linspace(-.5,.5,49)),t).reshape(-1,3); lo,hi=q.min(0),q.max(0); cx,cy=((lo+hi)/2)[:2]; HX,HY=((hi-lo)/2)[:2]; o=np.array([cx,cy,0.])                # 테는 늘 바다의 가장자리를 두른다
    def band(r0,r1,z0,z1,q0,q1,y0,y1): L=lambda a,b:a+(b-a)*f; H=lambda a,b:a+(b-a)*h; return ring([loop(HX+L(.015+a,b-GR),HY+L(.015+a,b-GR),H(z,y),n) for a,b,z,y in((r0,q0,z0,y0),(r1,q1,z0,y0),(r1,q1,z1,y1),(r0,q0,z1,y1))])
    C.show(C.st,t>.68); C.move(C.st,TR((cx-GC[0],cy-GC[1],-1.043*(1-h))) if t<1.62 else Matrix.Identity(4))                 # 받침은 처음부터 서랍장 속에 서 있다가 테와 지구를 떠받치고 올라온다
    going=.30<t<SW; C.show(C.rim,not t>.30); zr=1.66
    C.lw.set(band(-.26,-.004,.502,.594,1.14,1.40,zr-.03,zr+.03)+o if .43<t<SW else None); C.lb.set(band(-.014,.012,.575,.668,1.396,1.41,zr-.014,zr+.014)+o if going else None)
    P=band(-.017,.009,.572,.665,1.015,1.10,-.03,.03); zc=.62+(1.68-.62)*h; be=math.radians(float(BETA(t))); th=math.radians(TA-180+float(FAN(t))*(TH1+360-TA)/180); f2=s1(1.0,1.36,t)
    if going: P=P-np.array([0,0,(1-h)*.6185]); Rb=np.array(Matrix.Rotation(th*f2,3,'Z'))@np.array(Matrix.Rotation(be,3,'X')); C.lm.set(P@Rb.T+np.array([cx,cy,zc]) if be>0 or f2>0 else P+np.array([cx,cy,zc]))
    else: C.lm.set(None)
    # 배와 뱃길
    for r,X0,B,t0,t1,_ in C.ships:
        s=float(Keys((t0,0),(t1,1,bez(.42,.75)))(t)); k=1-s1(t1-.30,t1,t); on_=k>.02
        for q,_v in r: C.show(q,on_)
        if not on_: continue
        b=lambda s:B[0]*(1-s)**3+3*B[1]*s*(1-s)**2+3*B[2]*s*s*(1-s)+B[3]*s**3; p=b(s); d0=b(.004)-b(0); d1=b(min(s+.004,1))-b(max(s-.004,0)); a0=math.atan2(X0[1,0],X0[0,0]); da=math.atan2(d1[1],d1[0])-math.atan2(d0[1],d0[0]); da=(da+pi)%(2*pi)-pi; a=a0+da; ca,sa=math.cos(a),math.sin(a); kk=k*(1-.48*s1(.15,.80,t))
        def mp(x,y,z): U,V=UV(p[0]+kk*(x*ca-y*sa),p[1]+kk*(x*sa+y*ca)); return srf(U,V,t,kk*(z+X0[2,3]-ZS))
        c=mp(np.zeros(1),np.zeros(1),np.zeros(1)+ZS-X0[2,3])[0]; fx=mp(np.array([.05]),np.zeros(1),np.zeros(1)+ZS-X0[2,3])[0]-c; fz=mp(np.zeros(1),np.zeros(1),np.zeros(1)+ZS-X0[2,3]+.05)[0]-c; fz/=np.linalg.norm(fz)+1e-12; fx-=fz*(fx@fz); fx/=np.linalg.norm(fx)+1e-12; G=np.stack([fx,np.cross(fz,fx),fz],1); mt=Matrix.Identity(4)
        for i in range(3):
            for j in range(3): mt[i][j]=G[i,j]*kk
            mt[i][3]=c[i]
        for q,v in r:                                                                           # 배는 휘지 않는 물건이다: 수면의 기울기를 따르되 몸은 거의 곧게(4분의 1만 휜다)
            V_=(mp(v[:,0],v[:,1],v[:,2])-c)@G/kk; V_=v+(V_-v)*.25+np.array([0,0,.5*float((V_-v)[:,2].min())]); q.data.vertices.foreach_set('co',V_.astype('f4').ravel()); q.data.update(); q.matrix_world=C.F@mt
    s=s1(1.0,1.55,t)
    for q,v,X0 in C.lanes:
        C.show(q,t<1.55)
        if t<1.55: U,V=UV(v[:,0],v[:,1]); q.data.vertices.foreach_set('co',srf(U,V,t,(v[:,2]-ZS)-.012*s).astype('f4').ravel()); q.data.update()
