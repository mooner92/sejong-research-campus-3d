"""대기(바람길) → 물(금강 유역). 엔진은 morph2.py
송풍기가 멎으며 바람줄기가 벽을 떠나 천장으로 치솟고, 창가에서 꺾여 비로 떨어진다. 바람이 닿은 창가부터 천장이 물결로 바뀌어 보는 쪽으로 밀려온다 → 도심 탁자에 물이 차 도시가 잠기고, 넘친 물이 장막으로 떨어진다 → 같은 물 밑에서 도시를 품은 유역의 산줄기가 드러나고, 장막은 하구 한 줄기로 모인다. 바닥의 물은 이어져 못이 된다"""
import os; os.environ.setdefault('TRIM','60')          # 문 너머 끝 방의 식물 벽까지 남긴다(기본 30 m 로는 정지 화면과 어긋난다). 시험 때만 TRIM=14
from morph2 import *
import inst_kei as KI
K='KEI'; I0=1; SEC=2.7; BACK=Keys((0,0),(2.2,1,bez(.30,.60))); OFF=(17.,0.); SOFT_EDGE=.06; WET=dict(dark=.42,shine=.45,behind=.25,ahead=.55,top=.17)
TC=np.array([27.3,5.9]); TX=(23.4,31.2,4.1,7.7); IC=np.array([28.55,5.3]); X0=28.55-4.6; TL=.08; PO=(22.,34.55,.95,10.55); CEI=np.array([27.6,.3]); C_=None; MO=np.array([27.05,8.5])
zp=lambda x:.60+(x-X0)*TL                                             # 유역 지형의 밑면(하구 쪽이 낮다)
_r=np.random.RandomState(11); DROPS=[(_r.uniform(22.3,34.2),_r.uniform(1.1,10.2),_r.uniform(1.12,1.55),_r.uniform(.8,1.5)) for _ in range(34)]
# ---- 시간표
W_=Keys((1.10,0),(1.90,1,bez(.42,.40)))                                 # 탁자의 네모 → 유역의 굽은 윤곽
HT=Keys((1.16,.02),(2.24,1,bez(.42,.35)))                             # 지형의 높이 배율
FILM=Keys((.46,-.02),(.74,.030,SOFT),(1.40,.036,LIN),(2.16,-.035,SOFT))     # 지형 밑면에서 잰 물 높이
SINK_=Keys((.54,0),(1.18,1.03,bez(.45,.62)))                           # 도시가 물 밑으로 잠긴 깊이. 건물은 납작해지지 않고 그대로 내려간다
RF=Keys((.84,-.12),(1.12,.22,SOFT),(1.98,4.3,bez(.34,.70))); RO=Keys((1.95,-.1),(2.62,7.5,bez(.4,.8))); RC=Keys((.36,-1.3),(1.38,12.6,bez(.22,.80))); ZW=Keys((.82,3.5),(1.60,-.6,bez(.38,.70))); ZT=Keys((.86,1.95),(1.20,.0,LIN))
_tc=np.linspace(.36,1.4,105); _rc=RC(_tc)-.35; wind=lambda x,y:np.hypot((x-CEI[0])*.42,np.maximum(y-CEI[1],0))      # 천장: 바람이 닿는 창가에서 보는 쪽으로 밀려오는 물결의 거리
rect=lambda p,b:np.hypot(np.maximum(np.maximum(b[0]-p[...,0],p[...,0]-b[1]),0),np.maximum(np.maximum(b[2]-p[...,1],p[...,1]-b[3]),0))
def drip(a,seed=0):
    """물이 타고 내리는 줄기: 옆으로 잰 m → 0..1"""
    s=seed*2.3; return .5+.5*(.5*np.sin(5.1*a+s)+.3*np.sin(11.3*a+1.3+s)+.2*np.sin(23.*a+2.9*s))
def back(p,x1,y0,z1):
    """눈에서 그 점을 지나 방의 겉면(끝벽·창벽·바닥·천장)에 닿는 자리. 잎과 창틀은 거리가 짧게 기록되므로 점의 자리로 가르면 가장자리에 앞 방이 가는 선으로 남는다"""
    e=C_.eye; d=p-e; k=np.full(p.shape[:-1],1e3)
    for a,lo,hi in((0,-3.,x1),(1,y0,19.5),(2,0.,z1)): k=np.minimum(k,np.where(d[...,a]>1e-5,(hi-e[a])/np.maximum(d[...,a],1e-5),np.where(d[...,a]<-1e-5,(lo-e[a])/np.minimum(d[...,a],-1e-5),1e3)))
    return e+d*np.maximum(k,.01)[...,None]
def dist(p,u):
    t=u*SEC; q=back(p,34.95,.3,3.05); x,y,z=q[...,0],q[...,1],q[...,2]
    # 바닥: 탁자 발치에서 번지는 물과, 그 앞에 먼저 생긴 빗방울 웅덩이. 못의 네 변에서 멈췄다가 젖은 자리가 밖으로 번진다
    a=np.arctan2(y-TC[1],x-TC[0]); d=RF(t)*(1+.10*rag(a,3)+.05*rag(a*3,5))-rect(q,TX)
    for cx,cy,t0,k in DROPS if 1.1<t<2.1 else (): d=np.maximum(d,.95*k*np.sqrt(max(t-t0,0))*(1+.08*rag(np.arctan2(y-cy,x-cx),cx))-np.hypot(x-cx,y-cy)-(.05 if t<t0 else 0))
    op=rect(q,PO); fl=np.where(op>0,np.minimum(RO(t)*(1+.12*rag(a*2,1))-op,9.),np.where(t>1.99,np.maximum(d,1.),d))
    # 벽과 창: 위에서 아래로 물이 타고 내리듯
    s=np.where(x>34.4,y,x); w=(z-(ZW(t)+.30*S(10.8,1.,s*(x>34.4))-.26*drip(s)))*.20
    # 천장: 바람이 부딪힌 창가에서 보는 쪽으로 물결이 한 번에 밀려온다. 끝은 0.8 m 에 걸쳐 젖어 든다
    c=(RC(t)-wind(x,y)+.35*np.sin(x*.55+.8)+.12*np.sin(x*1.7+y*.6))*.15
    side=(x>34.25)|(y<.62); o=np.where(z>3.0,c,np.where(side&(z>.2),w,fl))
    # 탁자와 유역: 물이 옆면을 타고 내리는 동안 위에서 아래로
    b=(np.abs(x-28.2)<5.15)&(np.abs(y-5.25)<3.9)&(p[...,2]>.13)&(p[...,2]<1.9)&(x<34.); return np.where(b,(p[...,2]-ZT(t))*.6,o)
def clock(C,u): t=u*SEC; return 0. if C.back else min(1.35*t,1.4),-(SEC-t)
def ease(u):
    if C_ is not None and(u<=0 or u>=1): C_.rest_()
    return smooth(min(max((u-.03)/.94,0),1))
class Strands:
    """바람줄기 메시. 길을 따라 tail..head 만 보인다. path 를 주면 다른 길로 바꾼다"""
    def __init__(s,C,o,L,path=None):
        s.o=o; s.me=o.data; X=np.array(C.inv@o.matrix_world); s.Xi=np.linalg.inv(X); c=get(s.me.vertices,'co',len(s.me.vertices),3,'f4').astype('f8'); s.co=c.astype('f4'); P=(c@X[:3,:3].T+X[:3,3]).reshape(-1,L,6,3); s.c=P.mean(2); s.d=P-s.c[:,:,None]; s.m,s.L=P.shape[:2]; s.u=np.linspace(0,1,L); s.r=_r.rand(s.m); s.dirty=False; s.k=1.
        if path: s.c=path(s.c); g=np.gradient(s.c,axis=1); g/=np.maximum(np.linalg.norm(g,axis=-1,keepdims=True),1e-9); a=np.cross(g,[0,0,1.]); n=np.linalg.norm(a,axis=-1,keepdims=True); a=np.where(n>.12,a/np.maximum(n,1e-6),np.array([1.,0,0])); b=np.cross(g,a); h=np.arange(6)*math.pi/3; r0=np.linalg.norm(s.d,axis=-1).mean(); s.d=r0*(a[:,:,None]*np.cos(h)[:,None]+b[:,:,None]*np.sin(h)[:,None])
    def set(s,tail,head,thin=1.):
        a=np.broadcast_to(np.asarray(tail,'f8'),(s.m,))[:,None]; b=np.maximum(np.broadcast_to(np.asarray(head,'f8'),(s.m,))[:,None],a); u=np.clip(s.u[None],np.clip(a,0,1),np.clip(b,0,1)); x=u*(s.L-1); i=np.clip(x.astype(int),0,s.L-2); f=(x-i)[...,None]; I_=np.arange(s.m)[:,None]; c=s.c[I_,i]*(1-f)+s.c[I_,i+1]*f; k=np.clip((b-s.u)/.03,0,1)**.6; k=np.where(b>=1,1,k)*np.where(a<=0,1,np.clip((s.u-a)/.10,0,1)**.7)*thin
        P=(c[:,:,None]+s.d*k[...,None,None]).reshape(-1,3); s.me.vertices.foreach_set('co',(P@s.Xi[:3,:3].T+s.Xi[:3,3]).astype('f4').ravel()); s.me.update(); s.dirty=True
    def rest(s):
        if s.dirty: s.me.vertices.foreach_set('co',s.co.ravel()); s.me.update(); s.dirty=False
U0=.44; U1=.66; U2=.84                                                # 새 길: 여기까지는 원래 바람길, 천장으로 치솟아 창가 위까지, 비로 떨어지는 데까지
def rainpath(c,off=0):
    """바람길을 천장으로 꺾어 창가의 빗줄기 자리로 떨어뜨린다"""
    m,L=c.shape[:2]; u=np.linspace(0,1,L); i0=int(U0*(L-1)); P0=c[:,i0]; D=c[:,i0]-c[:,i0-3]; D/=np.linalg.norm(D,axis=-1,keepdims=True); n=len(C_.rain); R=C_.rain[(np.argsort(np.argsort(-(P0[:,1]+.3*P0[:,2])))*n/m).astype(int)%n]; o=c.copy()
    A=P0; B=P0+D*2.3+[0,0,.25]; T=np.stack([R[:,0],R[:,1],np.full(m,2.99)],-1); E=T+np.stack([0*R[:,0],np.full(m,1.5),np.full(m,.12)],-1); E[:,2]=3.06; B2=np.stack([P0[:,0]*.55+R[:,0]*.45-2.2,P0[:,1]*.75+R[:,1]*.25+.3,np.full(m,3.02)+0*P0[:,2]],-1)
    for i in range(i0,L):
        if u[i]<=U1: v=(u[i]-U0)/(U1-U0); w=1-v; q=w**4*A+4*w**3*v*B+6*w*w*v*v*B2+4*w*v**3*E+v**4*T; q[:,2]=np.minimum(q[:,2],2.99)
        else: v=min((u[i]-U1)/(U2-U1),1); q=T.copy(); q[:,2]=2.99-(2.99-.115)*v
        o[:,i]=q
    for _ in range(4): o[:,i0-2:-1]=(o[:,i0-3:-2]+2*o[:,i0-2:-1]+o[:,i0-1:])/4
    return o
def vapor(c):
    """거꾸로 넘길 때: 못에서 줄을 타고 올라 천장에 닿고, 바람이 빠져나가던 오른쪽 위로 실려 간다"""
    m,L=c.shape[:2]; u=np.linspace(0,1,L); j=(np.arange(m)*len(C_.rain)/m).astype(int); R=C_.rain[j]; e=c[:,-1][np.argsort(c[:,-1,1])][::-1]; D=e-c[:,-12][np.argsort(c[:,-1,1])][::-1]; o=c.copy(); T=np.stack([R[:,0],R[:,1],np.full(m,2.95)],-1); B=T+[0,1.1,.09]; E=np.stack([e[:,0],e[:,1],np.maximum(e[:,2],2.3)],-1); K_=E*.45+T*.55+[-.5,1.2,.1]; K_[:,2]=2.99
    for i in range(L):
        if u[i]<.30: q=T.copy(); q[:,2]=.115+(2.95-.115)*u[i]/.30
        else: v=min((u[i]-.30)/.54,1); w=1-v; q=w**3*T+3*w*w*v*B+3*w*v*v*K_+v**3*E
        o[:,i]=q
    for _ in range(4): o[:,1:-1]=(o[:,:-2]+2*o[:,1:-1]+o[:,2:])/4
    return o
def curtain(C):
    """떨어지는 물: 세로로 긴 흰 결 사이로 뒤가 비친다. 거울처럼 매끈하지 않게"""
    m=bpy.data.materials.new('mo_curt'); m.use_nodes=True; T=m.node_tree; T.nodes.clear(); N=NT(T); X=N.math; u=N.n('ShaderNodeSeparateXYZ',i0=N.n('ShaderNodeUVMap').outputs[0]); q=N.n('ShaderNodeAttribute',{'attribute_type':'GEOMETRY','attribute_name':'q'}).outputs['Fac']; v=X('SUBTRACT',u.outputs[1],C.knob(N,'flow')); xy=lambda a,b,c=0.:N.n('ShaderNodeCombineXYZ',i0=X('MULTIPLY',u.outputs[0],a),i1=X('MULTIPLY',v,b),i2=c).outputs[0]
    n=N.noise(xy(11.,.7),1.,3,.55); f=N.noise(xy(60.,2.2,3.),1.,3,.6); h=X('ADD',X('MULTIPLY',n,.5),X('MULTIPLY',f,.5)); ms=lambda a,b:N.n('ShaderNodeMapRange',{'interpolation_type':'SMOOTHSTEP'},Value=h,i1=a,i2=b).outputs[0]; a=X('MULTIPLY',ms(X('SUBTRACT',.74,X('MULTIPLY',q,.36)),X('SUBTRACT',.92,X('MULTIPLY',q,.32))),X('GREATER_THAN',q,.01)); b=N.n('ShaderNodeBump',Strength=.35,Distance=.02,Height=h).outputs[0]
    w=N.n('ShaderNodeMixShader',i0=.5,i1=N.n('ShaderNodeBsdfTranslucent',Color=(.60,.86,.88,1)).outputs[0],i2=N.n('ShaderNodeBsdfDiffuse',Color=(.60,.86,.88,1)).outputs[0]); e=N.n('ShaderNodeEmission',Color=hexc('#a8f1f6'),Strength=X('MULTIPLY',X('POWER',h,3.5),1.5)); g=N.n('ShaderNodeAddShader',i0=N.n('ShaderNodeMixShader',i0=.16,i1=w.outputs[0],i2=N.n('ShaderNodeBsdfGlossy',Color=(1,1,1,1),Roughness=.22,Normal=b).outputs[0]).outputs[0],i1=e.outputs[0]); o=N.n('ShaderNodeMixShader',i0=X('MULTIPLY',a,.74),i1=N.n('ShaderNodeBsdfTransparent').outputs[0],i2=g.outputs[0]); N.n('ShaderNodeOutputMaterial',Surface=o.outputs[0]); m.cycles.emission_sampling='NONE'; return m
class Warp:
    """메시의 점을 매 장 다시 쓴다(층 좌표). 끝 장에는 원래대로"""
    def __init__(s,C,o): X=np.array(C.inv@o.matrix_world); s.me=o.data; s.Xi=np.linalg.inv(X); s.co=get(s.me.vertices,'co',len(s.me.vertices),3,'f4'); s.P=s.co@X[:3,:3].T+X[:3,3]; s.dirty=False
    def set(s,P): s.me.vertices.foreach_set('co',(P@s.Xi[:3,:3].T+s.Xi[:3,3]).astype('f4').ravel()); s.me.update(); s.dirty=True
    def rest(s):
        if s.dirty: s.me.vertices.foreach_set('co',s.co.ravel()); s.me.update(); s.dirty=False
def solidify(C,o):
    """곡선 물체를 같은 모양의 메시로 바꾼다(엔진은 메시만 자리를 재고 옮긴다)"""
    me=bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); q=bpy.data.objects.new('mo_'+o.name,me); q.matrix_world=o.matrix_world.copy(); q.lightgroup=o.lightgroup; [q.__setitem__(k,o[k]) for k in o.keys()]; [setattr(q,k,getattr(o,k)) for k in VF]; L=C._lit(); [c.objects.link(q) for c in o.users_collection if c not in L]; C._link(o,q,L)
    for a in C.far.values(): o in a and a.add(q); a.discard(o)
    bpy.data.objects.remove(o); return q
def far_like_still(C,l,i,far=30.):
    """정지 화면(act.py trim)과 같이, 방 i 에서 far m 보다 먼 메시와 조명만 그 겹에서 뺀다. 문 너머 끝 방의 식물은 남아 정지 화면과 같은 모습이 된다"""
    x0,x1=C.R.xs[i]-far,C.R.xs[i+1]+far
    keep={q for e in bpy.data.objects if e.instance_type=='COLLECTION' and e.instance_collection for q in e.instance_collection.all_objects}      # 여러 번 심는 물건의 원본
    for sk in(sk for e in bpy.data.objects for m in e.modifiers if m.type=='NODES' and m.node_group for nd in m.node_group.nodes for sk in nd.inputs):
        v=getattr(sk,'default_value',None); isinstance(v,bpy.types.Object) and keep.add(v); isinstance(v,bpy.types.Collection) and keep.update(v.all_objects)
    for o in bpy.data.objects:
        if o.type not in('MESH','LIGHT') or o in C.clones or o in keep or o.type=='LIGHT' and o.data.type=='SUN' or (C.inv@o.matrix_world.translation).length>400: continue
        X=C.bounds(o)[:,0]
        if np.ptp(X)<1e4 and(X.min()>x1 or X.max()<x0) and not(o.type=='MESH' and o.name in I.ANIM and len(o.data.polygons)<12): C.far[l].add(o)
def setup(C):
    global C_; C_=C; far_like_still(C,'A',1); far_like_still(C,'B',2); [(C.far['A'].discard(o),C.far['B'].discard(o),I.ANIM.pop(o.name,None),bpy.data.objects.remove(o)) for o in C.far['A']&C.far['B'] if not(o.parent or o.children)]; [bpy.data.meshes.remove(q) for q in list(bpy.data.meshes) if not q.users]; D=bpy.data.objects; up=bpy.context.view_layer.update
    q=D['kei_rain'].data; r=get(q.vertices,'co',len(q.vertices),3,'f4').reshape(-1,2,6,3).mean((1,2)); C.rain=r-np.array([OFF[0],0,0])
    # ---- 바람: 입구를 떠나 흩어지는 앞부분은 그대로 빠져나가고, 뒤따르는 부분은 천장으로 꺾여 비가 된다
    old=[D['kei_flow'],D['kei_flow2']]; new=[]
    for o in old: d=C.copy(o,'mo_rainwind_'); d.data=d.data.copy(); new.append(d)
    up(); C.s_old=[Strands(C,o,150) for o in old]; C.s_new=[Strands(C,o,150,vapor if C.back else rainpath) for o in new]; C.s_fl=Strands(C,D['kei_flowf'],90); C.old,C.new=old,new; C.dup(old+[D['kei_flowf']],stay=False); C.dup(new,stay=False)
    fan=C.find('kei_lx','kei_fan','kei_guard',room=0); C.only(fan,'A'); X=(34.83,5.9,1.6); C.act(C.find('kei_fan',room=0),rot=(lambda t:620*(1-C.now/BACK.k[-1][0])**1.6) if C.back else [(0,0),(1.2,-520,bez(.05,.45,.25,1.))],axis=(1,0,0),pivot=(34.8,5.9,1.6))
    OUT_=Keys((.26,1),(.88,.02,bez(.45,.5))); C.act(fan,size=lambda t:np.array([float(OUT_(t)),1,1]),pos=lambda t:np.array([.022*s1(.66,.84,t),0,0]),pivot=X,show=(None,1.16))
    # 벽의 눈이 송풍기를 덮으며 닫힌다(첫 전환에서 열린 것과 짝)
    m=list(C.own([D['kei_w2']]).values())[0]; T=m.node_tree; N=NT(T); X_=N.math; tx=next(n for n in T.nodes if n.type=='TEX_IMAGE'); tx.extension='MIRROR'; q=N.n('ShaderNodeSeparateXYZ',i0=N.n('ShaderNodeUVMap').outputs[0]); dx=X_('MULTIPLY',X_('SUBTRACT',q.outputs[0],.5),9.6); dz=X_('MULTIPLY',X_('SUBTRACT',q.outputs[1],.5),2.84); rr=X_('SQRT',X_('ADD',X_('MULTIPLY',dx,dx),X_('ADD',X_('MULTIPLY',dz,dz),1e-6))); sk=C.knob(N,'suck'); g_=X_('DIVIDE',X_('SQRT',X_('ADD',X_('MULTIPLY',rr,rr),X_('MULTIPLY',X_('MULTIPLY',sk,sk),X_('EXPONENT',X_('MULTIPLY',rr,-.45))))),rr); T.links.new(N.n('ShaderNodeCombineXYZ',i0=X_('ADD',.5,X_('DIVIDE',X_('MULTIPLY',dx,g_),9.6)),i1=X_('ADD',.5,X_('DIVIDE',X_('MULTIPLY',dz,g_),2.84))).outputs[0],tx.inputs[0]); i,src=surf_in(T); k=X_('GREATER_THAN',X_('SQRT',X_('ADD',X_('MULTIPLY',dx,dx),X_('MULTIPLY',dz,dz))),C.knob(N,'eye',-1.)); T.links.new(N.n('ShaderNodeMixShader',i0=k,i1=N.n('ShaderNodeBsdfTransparent').outputs[0],i2=src).outputs[0],i); aov(T,k)
    # ---- 도심 탁자
    box=(23.3,31.3,4.0,7.8,None,1.7); bld=C.split('r2','mo_town',where=box,mat='kei_model',whole=True); T=[C.split(n,f'mo_table{i}',where=box,whole=True) for i,n in enumerate(('r2','r2s','r2g'))]; led=[C.split(q,'mo_tled',where=(None,None,None,None,None,.78),whole=True) for q in T[1:] if q]; up(); C.table=[T[0]]+[q for q in led if q]; C.town=[bld]+[q for q in T[1:] if q]; C.act(C.town,pos=lambda t:-float(SINK_(t)),show=(None,1.18)); C.cut(C.town,'town','z',over=True); C.only(C.town+C.table,'A'); C.haze=C.find('kei_hazeb')
    # 앞 방의 나머지: 물이 닿기 전에 바닥으로 내려앉는다
    ki=C.find('kio',room=0); C.act(ki,pos=[(.14,0),(.66,-1.35,SINK)]); bed=C.find('bed',room=0)+[o for o in C.objs(31.8,34.4) if o.type=='EMPTY' and 9.8<C.center(o)[1]<10.7 and C.center(o)[2]<.6]; C.act(bed,pos=[(.35,0),(.98,-1.1,SINK)],show=(None,1.3))
    low=[C.split('r2','mo_bench',where=(19.3,33.6,.5,1.6,None,1.1),whole=True)]; low+=[o for o in C.objs(19.3,33.8) if o.type=='EMPTY' and .7<C.center(o)[1]<2.3]; low=[q for q in low if q]; C.act(low,pos=[(.45,0),(1.15,-1.6,SINK)],show=(None,1.4)); C.only(ki+bed+low,'A')
    # ---- 다음 방: 섬, 못 둘레, 비
    loc=lambda o:np.array(C.inv@o.matrix_world); o=D['kei_iskirt']; v=get(o.data.vertices,'co',len(o.data.vertices),3,'f4'); v=v@loc(o)[:3,:3].T+loc(o)[:3,3]; n=len(v)//4; rim=v[n:2*n]-np.array([OFF[0],0,0]); rim=resample(rim,260,True); C.rim=rim; a=np.arctan2(rim[:,1]-IC[1],rim[:,0]-IC[0]); c,s=np.cos(a),np.sin(a); hx,hy=(TX[1]-TX[0])/2+.02,(TX[3]-TX[2])/2+.02; k=np.minimum(hx/np.maximum(abs(c),1e-6),hy/np.maximum(abs(s),1e-6)); C.box=np.stack([TC[0]+k*c,TC[1]+k*s],-1); C.ang=a
    C.isl=C.find('kei_isl','kei_iskirt','kei_irim',room=1)+[solidify(C,D[q]) for q in('kei_ibase','kei_iled')]; C.isf=[solidify(C,D['kei_ifoot'])]; up(); C.wft=Warp(C,C.isf[0]); C.ish=C.isl+C.isf; C.keep(C.ish); C.wis=[Warp(C,q) for q in C.isl]; C.wv=Warp(C,D['kei_wave']); C.dup(C.ish); C.mouth=C.find('kei_mouthf',room=1); C.dup(C.mouth,stay=False)
    e=lambda n,nm,w:C.split(n,nm,where=w,whole=True); curb=[e('r3','mo_curb',lambda c:(c[:,2]<.17)&(c[:,0]>38.7)&(c[:,0]<51.7)&(c[:,1]>.7)&(c[:,1]<10.8)),e('r3g','mo_curbl',lambda c:(c[:,2]<.06)&(c[:,0]>38.7)&(c[:,0]<51.7))]; curb=[q for q in curb if q]; up(); C.dup(curb); C.act(curb,show=(1.0,None)); C.wcb=[Warp(C,q) for q in curb]; print('턱',[C.bounds(q).round(2).tolist()[0::6] for q in curb])
    rk=[o for o in C.objs(39.0,51.6) if o.type=='EMPTY' and .9<C.center(o)[1]<10.6 and C.center(o)[2]<.3]; print('못가',len(rk)); C.act(rk,pos=[(1.55,-.75),(2.25,0,HEAVE)],each=False); C.only(rk,'B')
    st=[D['kei_strings']]; rn=[D['kei_rain'],D['kei_rain2']]; C.cut(st,'str','z',over=True); C.cut(rn,'rnz','z',over=True); C.dup(st+rn,stay=False); C.st,C.rn=st,rn
    # 물: 탁자와 유역을 덮는 수면, 옆으로 떨어지는 장막, 못의 물결
    w=newmat('mo_water','#062a30',.03); N=NT(w.node_tree); p=w.node_tree.nodes['Principled BSDF']; p.inputs['IOR'].default_value=1.33; g=N.n('ShaderNodeNewGeometry').outputs['Position']; b=N.n('ShaderNodeVectorMath',{'operation':'ADD'},i0=g,i1=N.n('ShaderNodeCombineXYZ',i0=C.knob(N,'drift'),i1=0.,i2=0.).outputs[0]).outputs[0]; h=N.math('ADD',N.noise(b,3.6,2,.5),N.math('MULTIPLY',N.noise(b,9.,2,.5),.5)); w.node_tree.links.new(N.n('ShaderNodeBump',Strength=.22,Distance=.05,Height=h).outputs[0],p.inputs['Normal'])
    C.wa=C.grid('mo_wat',30,260,w,wrap=True); per=float(np.linalg.norm(np.diff(rim[:,:2],axis=0),axis=1).sum()); C.fa=C.grid('mo_curtain',18,260,curtain(C),wrap=True,shadow=False).uv(per,.95)
    o=D['kei_water']; x=np.linspace(39.,51.55,252); y=np.linspace(.95,10.55,193); X,Y=np.meshgrid(x,y); me=bpy.data.meshes.new('mo_pondm'); ij=np.arange(X.size).reshape(X.shape); f=np.stack([ij[:-1,:-1],ij[:-1,1:],ij[1:,1:],ij[1:,:-1]],-1).reshape(-1,4); Xi=np.linalg.inv(loc(o)); fw=lambda P:(P@Xi[:3,:3].T+Xi[:3,3]).astype('f4'); fl=np.stack([X,Y,np.full(X.shape,.11)],-1).reshape(-1,3); co=fw(fl); me.vertices.add(len(co)); me.vertices.foreach_set('co',co.ravel()); me.loops.add(f.size); me.loops.foreach_set('vertex_index',f.ravel().astype('i4')); me.polygons.add(len(f)); me.polygons.foreach_set('loop_start',np.arange(0,f.size,4,dtype='i4')); me.update(calc_edges=True); me.polygons.foreach_set('use_smooth',np.ones(len(f),bool)); [me.materials.append(m) for m in o.data.materials]; o.data=me
    rn_=np.random.RandomState(2); R=[(q[0],q[1],t) for q,t in zip(C.rain[rn_.permutation(len(C.rain))],np.linspace(1.15,2.3,len(C.rain)))]
    def kick(t,X,Y):
        z=0.
        for a,b,t0 in R:
            if 0<=t-t0<.05: z=z-1.1*np.exp(-((X-a)**2+(Y-b)**2)/.012)
        if .85<t<2.1: L=loop(t)[::4]; k=np.zeros(X.shape); j=((L[:,1]-PO[2])/.05).round().astype(int).clip(0,X.shape[0]-1),((L[:,0]-PO[0])/.05).round().astype(int).clip(0,X.shape[1]-1); np.add.at(k,j,rn_.rand(len(L))-.5); k=sum(np.roll(np.roll(k,i,0),j,1) for i in(-1,0,1) for j in(-1,0,1)); z=z+k*.9*s1(.85,1.1,t)*s1(2.1,1.7,t)
        return z
    C.pd=Pond(PO[0],PO[1],PO[2],PO[3],SEC,kick=kick); C.pc=dict(me=me,co=fl,fw=fw,X=X-OFF[0],Y=Y,dirty=False)
    for e in C.clones:
        if e.name.startswith('mo_st_') and e.type=='MESH': e.data=e.data.copy()      # 문 너머로 보이는 제자리의 것은 메시를 고쳐 써도 그대로
    def rest_():
        [q.rest() for q in C.s_old+[C.s_fl,C.wv]+C.wis+[C.wft]+C.wcb]
        if C.pc['dirty']: me.vertices.foreach_set('co',co.ravel()); me.update(); C.pc['dirty']=False
    C.rest_=rest_
def loop(t):
    """물이 덮은 자리의 테두리 (260,3)"""
    w=float(W_(t)); xy=C_.box*(1-w)+C_.rim[:,:2]*w; z0=.80*(1-w)+zp(xy[:,0])*w; return np.concatenate([xy,(z0+(C_.rim[:,2]-zp(C_.rim[:,0]))*float(HT(t)))[:,None]],1)
def pose(C,u):
    t=C.t; C.show(C.haze,False); KI.turn(windv=1-.45*s1(.5,1.5,t),hza=0.); C.show(C.table,t<1.24); C.show(C.ish,t>.90)
    # 바람줄기
    r=C.s_old[0].r; go=t<.95; C.show(C.old,go); C.show(C.new,t<1.95)
    if C.back: back_(C,t,go)
    for s,q in () if C.back else zip(C.s_old,C.s_new):
        a=t-.18*s.r; s.set(np.where(t>0.,U0+Keys((.0,0),(.72,1.1,bez(.35,.9)))(a),0),1.) if go else None
        h=U0+(U2-U0)*Keys((.0,0),(.95,1.,bez(.45,.95,.0,.80)))(a); tl=Keys((.10,-.02),(1.42,U2+.005,bez(.50,.92,.05,.75)))(a); q.set(tl,h,1-.35*s1(.4,1.1,t)) if t<1.95 else None
    C.show(D_('kei_flowf'),t<1.0); None if C.back else C.s_fl.set(Keys((.0,-.02),(.85,1.1,bez(.4,.9)))(t-.12*C.s_fl.r),1.) if t<1.0 else None
    hd=3.2-3.2*s1(.62,1.12,t); C.turn(str=hd,town=.7995+float(SINK_(t)) if t>.54 else -1e4); C.show(C.st,t>.6); C.show(C.rn,t>.84); C.turn(suck=1.50*s1(.30,1.02,t),eye=1.43*(1-float(Keys((.78,0),(1.12,1.02,bez(.4,.6)))(t))) if .2<t<1.13 else -1.,rnz=-1e4 if C.back else 3.2-3.2*s1(.84,1.40,t),flow=2.6*C.now,drift=.35*C.now)
    # 섬: 탁자 크기의 납작한 판에서 유역으로. 높이 배율만 자란다
    w=float(W_(t)); h=float(HT(t)); sx=.80+.20*w; sy=.43+.57*w; cx,cy=TC[0]+(IC[0]-TC[0])*w,TC[1]+(IC[1]-TC[1])*w; ic=IC[0]+OFF[0]; x0=X0+OFF[0]
    if t<2.4:
        k=1-w; bx,by=cx+OFF[0]-sx*ic,cy-sy*IC[1]; kz=.60-x0*TL
        for q in C.wis: P=q.P; x=sx*P[:,0]+bx; q.set(np.stack([x,sy*P[:,1]+by,.80*k+w*(kz+x*TL)+(P[:,2]-kz-P[:,0]*TL)*h],-1))
        P=C.wft.P; C.wft.set(np.stack([sx*P[:,0]+bx,sy*P[:,1]+by,P[:,2]-.02*k],-1))
    else: [q.rest() for q in C.wis+[C.wft]]
    # 못의 턱은 창가 모서리부터 보는 쪽으로 이어 달리며 선다(한꺼번에 튀어나오지 않게)
    for q in C.wcb:
        if t<1.75: P=q.P; lg=.24*(P[:,1]-.75)/10+.12*(51.65-P[:,0])/12.9; q.set(P+np.stack([0*lg,0*lg,-.20*(1-HEAVE(np.clip((t-.98-lg)/.36,0,1)))],-1))
        else: q.rest()
    # 앞 방 천장의 살은 젖은 자리가 닿기 전에 접혀 올라간다
    P=C.wv.P; q=P[:,2]<3.3; k=S(-.36,-.02,t-np.interp(wind(P[:,0],P[:,1]),_rc,_tc))*q; C.wv.set(P+np.stack([0*k,0*k,(3.345-P[:,2])*k],-1)) if t<1.75 else None
    # 수면
    L=loop(t); fm=float(FILM(t)); c0=np.array([TC[0]*(1-w)+IC[0]*w,TC[1]*(1-w)+IC[1]*w]); rho=np.linspace(0,1,30)[:,None]**.8; X=c0[0]+(L[:,0]-c0[0])*rho; Y=c0[1]+(L[:,1]-c0[1])*rho; base=.80*(1-w)+zp(X)*w; nz=.5*np.sin(X*2.3+1.)*np.sin(Y*3.1)+.3*np.sin(X*5.1+Y*4.)+.2*np.sin(X*9.-Y*7.+C.now*3); f=fm+.012*nz*s1(1.0,.5,t)+.004*nz
    C.wa.set(np.stack([X,Y,base+f],-1) if .46<t<2.2 else None)
    # 장막: 앞쪽 긴 변부터 넘치고, 하구만 남기고 끊긴다
    if .72<t<2.45:
        e=np.stack([L[:,0]-c0[0],(L[:,1]-c0[1])*1.6],-1); e/=np.linalg.norm(e,axis=-1,keepdims=True); dm=np.hypot(L[:,0]-MO[0],L[:,1]-MO[1]); on=s1(.76,1.02,t); off_=S(0,.55,t-1.50-.10*np.clip(5.-dm,0,5)-.05*np.sin(dm*7)); q=on*(1-off_*np.where(dm<.16,s1(2.1,2.4,t),1)); top=L.copy(); top[:,2]=np.maximum(top[:,2],.80*(1-w)+zp(L[:,0])*w+fm)+.004; top[:,:2]=np.stack([np.convolve(np.r_[top[-4:,i],top[:,i],top[:4,i]],np.ones(9)/9,'valid') for i in(0,1)],-1); P=fall(top,e,.10,18,.42); C.fa.set(P,q=q[None]*np.ones((18,1)))
    else: C.fa.set(None)
    c=C.pc; k=s1(.8,1.1,t)*s1(2.68,2.2,t); c['me'].vertices.foreach_set('co',c['fw'](c['co']+np.stack([0*c['X'],0*c['X'],bilin(C.pd.at(t),np.stack([c['X'],c['Y']],-1),(PO[0],0,PO[2]),.05)*k],-1).reshape(-1,3)).ravel()); c['me'].update(); c['dirty']=True
D_=lambda *n:[bpy.data.objects[q] for q in n]
def back_(C,t,go):
    """거꾸로 넘길 때만 다른 것: 물과 비는 아래로 흐르고, 바람은 송풍기에서 앞으로 자란다"""
    x=.92-t; G=Keys((0,-.02),(.86,1.08,bez(.22,.55)))
    for s,q in zip(C.s_old,C.s_new):
        s.set(0.,G(x-.12*s.r)) if go else None; y=1.78-t-.22*s.r; h=.85*Keys((0,0),(.85,1.,bez(.35,.9)))(y); tl=.86*Keys((.28,-.02),(1.18,1.,bez(.45,.9)))(y); q.set(tl,h,.7) if t<1.95 else None
    C.s_fl.set(0.,G(x-.10*C.s_fl.r)) if t<1. else None; n=C.now; KI.turn(rain=17*n/10,fallw=2*n/10,mflow=5*n/10,ripp=9*n/10,rnt=-32.6+8.6*s1(2.55,1.75,t),rnl=-24.,mhead=1.2,mtail=-.2+1.4*s1(2.62,2.25,t),wind=2*(n-BACK.k[-1][0])/6.45,ripa=1.1*s1(2.3,2.6,t))
