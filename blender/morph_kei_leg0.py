"""기후(지구) → 대기(바람길). 엔진은 morph2.py
벽에 그림으로만 흐르던 바람이 한 점으로 감겨 들고, 그 눈이 열려 송풍기가 된다 → 송풍기에서 나온 바람줄기가 지구본을 감고 밀어 올려 소용돌이 천장 속으로 보낸다 → 바람이 훑고 온 자리부터 다음 방이 되고, 바닥이 갈라지며 도시가 탁자째 한 덩어리로 올라와 바람 밑에 선다(건물이 바닥을 뚫고 솟지 않는다)"""
import os; os.environ.setdefault('TRIM','90')          # 기후 방의 정지 화면은 끝 방까지 다 보인 채 찍혔다. 다음 방 겹은 far_like_still 이 맞춘다. 시험 때만 TRIM=14
from morph2 import *
K='KEI'; I0=0; SEC=2.5; OFF=(17.,0.); SOFT_EDGE=.07
WX,FY,FZ=17.84,5.9,1.6; GC=np.array([9.7,6.9,1.93]); HR=1.90                       # 끝벽, 송풍기 축, 지구본 가운데, 천장 구멍
C_=None
# ---- 바람의 앞머리: 끝벽에서 보는 사람 쪽으로. 송풍기 축이 앞서고 가장자리는 처진다
_t=np.linspace(0,2.6,521); _s=np.interp(_t,[0,.54,.80,1.10,1.40,2.32,2.6],[-1.,-.6,1.6,4.6,8.0,20.5,24.]); _k=np.hanning(31); _s=np.convolve(np.pad(_s,15,'edge'),_k/_k.sum(),'valid'); FR=lambda t:np.interp(t,_t,_s)
AT=lambda s:np.interp(s,_s,_t)                                        # 앞머리가 s 에 닿는 때
_r=np.random.RandomState(5); _n=[_r.rand(n) for n in(64,128,256)]
def saw(a):
    """바람결마다 들쭉날쭉한 빗살. a 는 결을 가로질러 잰 m"""
    o=0.
    for n,f,k in zip(_n,(1.3,3.1,7.3),(.60,.30,.10)): x=a*f+100.; i=np.floor(x).astype(int); q=x-i; q=q*q*(3-2*q); o=o+k*(n[i%len(n)]*(1-q)+n[(i+1)%len(n)]*q)
    return o*2-1
FL=np.array([2.35,2.8,3.25,3.7,4.15,4.6,-2.35,-2.8,-3.25,-3.7]); hug=lambda x:.30+.70*np.exp(-np.abs((x+17-27.4)/5.4)**3.2)      # 바닥 흐름선이 모형을 감싸는 식(inst_kei)
def run(q):
    """바람길을 따라 앞머리까지 온 거리(m)"""
    x,y,z=q[...,0],q[...,1],q[...,2]; X=WX-x; up=z>2.95; X=X+np.where(up,1.7*S(0.,3.,X),0.)      # 천장은 지구본이 다 올라간 뒤에
    w=np.sqrt((y-FY)**2+((z-FZ)*.8)**2+.25)-.5; fl=z<.19; d=(y-FY)/hug(x); far=S(0.,1.2,X)
    t=np.where(fl,saw(d)*.95*far,np.where(up,0.,np.where(X<.6,.35*rag(np.arctan2(z-FZ,y-FY)*3,2),saw(z*.5+9)*.16*far)))
    lead=np.where(fl,1.1*far*np.exp(-(np.abs(d[...,None]-FL).min(-1)/.07)**2),0.) if np.ndim(d) else 0.
    return X+.30*w-t-lead
def back(p,x1,y0,z1):
    """눈에서 그 점을 지나 방의 겉면(끝벽·창벽·바닥·천장)에 닿는 자리. 잎과 창틀은 거리가 짧게 기록되므로 점의 자리로 가르면 가장자리에 앞 방이 가는 선으로 남는다"""
    e=C_.eye; d=p-e; k=np.full(p.shape[:-1],1e3)
    for a,lo,hi in((0,-3.,x1),(1,y0,19.5),(2,0.,z1)): k=np.minimum(k,np.where(d[...,a]>1e-5,(hi-e[a])/np.maximum(d[...,a],1e-5),np.where(d[...,a]<-1e-5,(lo-e[a])/np.minimum(d[...,a],-1e-5),1e3)))
    return e+d*np.maximum(k,.01)[...,None]
def dist(p,u,l,pa):
    q=back(p,17.95,.3,3.2)
    g=(np.hypot(pa[...,0]-GC[0],pa[...,1]-GC[1])<2.4)&(pa[...,2]>.35)&(u*SEC<1.45); q=np.where(g[...,None],pa,q)      # 떠오르는 지구본이 보이는 화소는 두 겹 모두 지구본의 자리로 가른다(뒤의 벽이 먼저 바뀐다)
    d=FR(u*SEC)-run(q); return np.where(q[...,2]<.19,d*.35,d)      # 바닥은 부드러운 붓자국처럼
def clock(C,u): return 0.,-(1-u)*SEC
def ease(u):
    if C_ is not None and(u<=0 or u>=1): C_.rest_()                 # 첫 장과 끝 장: 고쳐 쓴 메시를 정지 모습으로
    return smooth(min(max((u-.03)/.94,0),1))
# ---- 시간표
UP=Keys((.46,0),(.70,-.055,SOFT),(1.44,3.35,bez(.44,.74,.0,.88)))    # 지구본: 바람에 눌려 버티다가 무겁게 들린다
OPEN=Keys((.14,.0),(.42,1.50,bez(.30,.6)))                            # 소용돌이의 눈이 열린 반지름
OUT_=Keys((.38,.02),(.80,1.,HEAVE))                                   # 송풍기가 벽에서 밀려 나온 정도
WIND=Keys((.0,0),(.84,1,bez(.45,.75)))
HOLE=Keys((.10,.05),(.52,HR+.04,SOFT),(1.40,HR+.04),(1.62,.02,SOFT)); LIFT_=Keys((1.34,0),(1.62,.5,SOFT))
SPIN=Keys((.2,0),(1.9,-34,SOFT)); LIFT=Keys((1.10,-1.95),(2.16,0,bez(.26,.30,.12,1.)))                         # 도시 탁자: 건물째 한 덩어리로
PIT=(10.3,5.9); HX=Keys((1.0,3.96),(1.76,3.96),(2.12,3.30,SOFT)); HY=Keys((1.0,-.02),(1.28,1.86,SOFT),(1.76,1.86),(2.12,1.20,SOFT))      # 바닥이 탁자 너비로 갈라졌다가 받침 둘레로 닫힌다
def wall(C):
    """벽 화면의 그림을 송풍기 자리로 감아 들이고, 눈에서부터 연다"""
    o=bpy.data.objects['kei_w1']; m=list(C.own([o]).values())[0]; T=m.node_tree; N=NT(T); X=N.math; tx=next(n for n in T.nodes if n.type=='TEX_IMAGE'); tx.extension='MIRROR'; tx.interpolation='Linear'; q=N.n('ShaderNodeSeparateXYZ',i0=N.n('ShaderNodeUVMap').outputs[0]); dx=X('MULTIPLY',X('SUBTRACT',q.outputs[0],.5),9.8); dz=X('MULTIPLY',X('SUBTRACT',q.outputs[1],.5),2.8); r=X('SQRT',X('ADD',X('MULTIPLY',dx,dx),X('ADD',X('MULTIPLY',dz,dz),1e-5)))
    tw=C.knob(N,'twist'); pl=C.knob(N,'pull'); a=X('ADD',X('ARCTAN2',dz,dx),X('MULTIPLY',tw,X('EXPONENT',X('MULTIPLY',X('POWER',X('DIVIDE',r,2.1),1.35),-1)))); r2=X('ADD',r,X('MULTIPLY',pl,X('EXPONENT',X('DIVIDE',r,-3.4)))); U=X('ADD',.5,X('DIVIDE',X('MULTIPLY',r2,X('COSINE',a)),9.8)); V=X('ADD',.5,X('DIVIDE',X('MULTIPLY',r2,X('SINE',a)),2.8)); T.links.new(N.n('ShaderNodeCombineXYZ',i0=U,i1=V).outputs[0],tx.inputs[0])
    i,src=surf_in(T); k=X('GREATER_THAN',r,C.knob(N,'eye',-1.)); T.links.new(N.n('ShaderNodeMixShader',i0=k,i1=N.n('ShaderNodeBsdfTransparent').outputs[0],i2=src).outputs[0],i); aov(T,k)
class Strands:
    """이미 있는 바람줄기 메시를 매 장 다시 쓴다: 입구에서 자라고, 지구본을 감고 돌아간다"""
    def __init__(s,C,n,L):
        s.o=bpy.data.objects[n]; s.me=s.o.data; X=np.array(C.inv@s.o.matrix_world); s.Xi=np.linalg.inv(X); c=get(s.me.vertices,'co',len(s.me.vertices),3,'f4').astype('f8'); s.co=c.astype('f4'); P=(c@X[:3,:3].T+X[:3,3]-np.array([OFF[0],OFF[1],0])).reshape(-1,L,6,3); s.c=P.mean(2); s.d=P-s.c[:,:,None]; s.m,s.L=P.shape[:2]; s.u=np.linspace(0,1,L); s.r=_r.rand(s.m); s.dirty=False
    def set(s,head,push=None,tail=None):
        """head (m,) 이 자란 정도 0..1(길이의 몫)"""
        h=np.asarray(head)[:,None]; u=np.minimum(s.u[None],np.maximum(h,0)); x=u*(s.L-1); i=np.clip(x.astype(int),0,s.L-2); f=(x-i)[...,None]; I_=np.arange(s.m)[:,None]; c=s.c[I_,i]*(1-f)+s.c[I_,i+1]*f; k=np.clip((h-s.u[None])/.05,0,1)**.6; k=np.where(h>=1.04,1.,k)
        if push: c=push(c)
        P=(c[:,:,None]+s.d*k[...,None,None]+np.array([OFF[0],OFF[1],0])).reshape(-1,3); P=P@s.Xi[:3,:3].T+s.Xi[:3,3]; s.me.vertices.foreach_set('co',P.astype('f4').ravel()); s.me.update(); s.dirty=True
    def rest(s):
        if s.dirty: s.me.vertices.foreach_set('co',s.co.ravel()); s.me.update(); s.dirty=False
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
def slot(C,O):
    """바닥을 두 방의 탁자 자리에서 네모나게 연다. hx, hy = 열린 반폭(m)"""
    for o in [q for q in O if q is not None]:
        X=C.inv@o.matrix_world
        for m in C.own([o]).values():
            T=m.node_tree; N=NT(T); m_=N.math; i,src=surf_in(T); q=N.n('ShaderNodeTexCoord').outputs['Object']; w=lambda a:m_('ADD',N.n('ShaderNodeVectorMath',{'operation':'DOT_PRODUCT'},i0=q,i1=tuple(X[a][:3])).outputs['Value'],X[a][3]); x,y,z=w(0),w(1),w(2); hx,hy=C.knob(N,'hx',-1.),C.knob(N,'hy',-1.)
            d=[m_('MAXIMUM',m_('SUBTRACT',m_('ABSOLUTE',m_('SUBTRACT',x,PIT[0]+e)),hx),m_('SUBTRACT',m_('ABSOLUTE',m_('SUBTRACT',y,PIT[1])),hy)) for e in(0.,OFF[0])]; k=m_('MAXIMUM',m_('GREATER_THAN',m_('MINIMUM',*d),0.),m_('GREATER_THAN',z,.15))
            T.links.new(N.n('ShaderNodeMixShader',i0=k,i1=N.n('ShaderNodeBsdfTransparent').outputs[0],i2=src).outputs[0],i); any(n.type=='GROUP' and n.node_tree and n.node_tree.name.startswith('Haze') for n in T.nodes) and aov(T,k)
def pit(C):
    """갈라진 바닥 밑의 어두운 승강 구덩이와 두 짝 바닥의 금속 끝선"""
    D=bpy.data.objects; slot(C,[D['RB_floor'],D['B_OPEN8'],D['kei_ring'],D['r1s']]); (cx,cy),X,Y=PIT,3.97,1.87; m=M['kei_basalt']; b=MB()
    b.b(cx-X-.05,cx+X+.05,cy-Y-.05,cy+Y+.05,-2.12,-2.08,m); [b.b(cx-X-.05,cx+X+.05,cy+q*(Y+.02)-.02,cy+q*(Y+.02)+.02,-2.1,-.004,m) for q in(-1,1)]; [b.b(cx+q*(X+.02)-.02,cx+q*(X+.02)+.02,cy-Y,cy+Y,-2.1,-.004,m) for q in(-1,1)]; C.pitbox=[C.put(b,'mo_pit')]; b=MB(); [b.b(cx-X,cx+X,cy+q*(Y-.003)-.004,cy+q*(Y-.003)+.004,-.150,-.132,M['kei_lwarm']) for q in(-1,1)]; [b.b(cx+q*(X-.003)-.004,cx+q*(X-.003)+.004,cy-Y,cy+Y,-.150,-.132,M['kei_lwarm']) for q in(-1,1)]; C.pitbox.append(C.put(b,'mo_pitl',light='glow'))
    for q in(-1,1): b=MB(); b.b(cx-3.96,cx+3.96,-.018,.018,-.10,.023,M['kei_gun']); o=C.put(b,f'mo_lip{q}'); C.act([o],pos=lambda t,q=q:np.array([0,cy+q*float(HY(t)),0]),size=lambda t:np.array([float(HX(t))/3.96,1,1]),pivot=(cx,0,0)); C.pitbox.append(o)
def setup(C):
    global C_; C_=C; far_like_still(C,'B',1); D=bpy.data.objects; cl=lambda nm:C.find(nm,room=0); wall(C); C.w2=C.dup([D['kei_w2']]); C.act([D['kei_w1']],pos=lambda t:np.array([-.004 if t>.02 else 0.,0,0]))      # 앞 방 겹의 화면도 눈에서부터 다음 방 화면으로 열린다: 바닥에 비친 빛이 함께 바뀐다
    # ---- 앞 방: 지구본과 고리
    globe=[D['kei_globe']]; cab=[q for q in(C.split('r1s','mo_cable',where=(8.,11.5,5.4,8.4,3.27,3.7),mat='kei_gun',whole='any'),C.split('r1s','mo_cable2',where=(8.,11.5,5.4,8.4,2.7,3.7),mat='kei_steel',whole='any')) if q]; r1=[D['kei_or1'],D['kei_or1b']]; r2=[D['kei_or2']]; sat=[D['0kei_sat']]; g=tuple(GC); C.only(globe+cab+r1+r2+sat,'A')
    C.act(globe,rot=[(0,0),(1.4,300,lambda x:np.clip(x,0,1)**2.3)],axis=(-math.sin(.41),0,math.cos(.41)),pivot=g)
    d=GC-C.center(sat[0]); C.act(sat,pos=[(.35,(0,0,0)),(.75,tuple(d*.2),SOFT)])
    C.act(r1+sat,rot=[(.12,0),(.82,-math.degrees(.40),SOFT)],axis=(math.cos(.9),math.sin(.9),0),pivot=g); C.act(sat,rot=[(.1,0),(1.4,230,lambda x:np.clip(x,0,1)**2)],pivot=g)
    C.act(globe+cab,pos=UP); C.act(r1+sat,pos=lambda t:UP(t-.03)); C.act(cab,show=(None,1.))
    C.act(r2,rot=[(.2,0),(1.02,math.degrees(.24),SOFT)],axis=(math.cos(2.2),math.sin(2.2),0),pivot=g,pos=[(.46,0),(1.12,2.935-GC[2],HEAVE)])
    C.act([D['kei_swirl']],rot=SPIN,pivot=(GC[0],GC[1],3.)); C.only([D['kei_swirl'],D['kei_c1'],D['kei_ring']],'A')
    # 천장 구멍: 흰 원판이 조리개처럼 열리고 그 위에 밝은 빛우물이 있다(3.38 부터는 위층 바닥이라 지구본은 그 속으로 가려진다)
    lid=C.split('r1s','mo_lid',where=(None,18,None,11.4,3.25,3.275),mat='kei_white',whole=True); C.only([lid],'A'); C.lid=lid; C.an=C.grid('mo_ann',2,161,M['kei_white'],layer='A',shadow=False); b=MB(); b.lathe((GC[0],GC[1],0),[(HR+.05,3.26),(HR+.05,3.374),(.001,3.374)],newmat('mo_shaft','#f8f7f3',.85,emit=1.0),128); C.tube=C.put(b,'mo_tube',layer='A',smooth=True); b=MB(); [b.lathe((GC[0],GC[1],z),[(HR+.02,0),(HR+.045,0),(HR+.045,.03),(HR+.02,.03),(HR+.02,0)],M['kei_lw'],128) for z in(3.33,)]; C.led=C.put(b,'mo_tubel',layer='A',light='glow')
    top=C.split('RB_ceil',where=(.0,17.95,None,None,None,None),whole=True); C.cut([top],'hole','r',c=(GC[0],GC[1]),over=True); C.only([top],'A')
    # 바닥: 기온 막대가 바람이 닿는 벽 쪽부터 내려앉고, 받침과 의자와 전시대가 뒤따른다
    bars=C.find('kei_yr',room=0); C.act(bars,pos=[(0,0),(.40,-.52,SINK)],each=True,lag=lambda c:.28+.046*max(13.3-c[0],0)); C.act(bars,show=(None,.999)); C.only(bars,'A')
    seat=C.split('r1','mo_seat',where=lambda c:(np.abs(np.hypot(c[:,0]-GC[0],c[:,1]-GC[1])-4.38)<.36)&(c[:,2]<.47)&(c[:,1]<11),mat=('r_oak','kei_basalt'),whole=True); C.act([seat],pos=[(.26,0),(.86,-.56,SINK)],show=(None,.999))
    base=[C.split('r1s','mo_base',where=(8.6,10.8,5.8,8.,.02,.14),mat='kei_gun',whole=True),C.split('r1g','mo_basel',where=(8.6,10.8,5.8,8.,.02,.14),whole=True)]; C.act(base,pos=[(.62,0),(.99,-.18,SINK)],show=(None,.999))
    ice=[C.split('r1','mo_ice',where=(4.3,10.1,1.7,2.5,None,.85),whole=True),C.split('r1s','mo_ice2',where=(4.3,10.2,1.8,2.4,.5,1.3),whole=True)]; C.act(ice,pos=[(.50,0),(1.22,-1.28,SINK)]); C.only([q for q in [seat,*base,*ice] if q],'A')
    bed=C.find('bed',room=0); veg=[o for o in C.objs(16.9,17.8) if o.type=='EMPTY' and 1<C.center(o)[1]<10.75 and C.center(o)[2]<.4]; C.act(bed+veg,pos=[(.0,0),(.46,-1.0,SINK)],show=(None,.6)); C.only(bed+veg,'A')
    stuff=[o for o in C.objs(11.5,16.7) if o.type=='EMPTY' and C.center(o)[1]<2.8]+C.find('scr',room=0); C.act(stuff,pos=[(.50,0),(1.1,-1.5,SINK)]); C.only(stuff,'A')
    ki=[o for o in C.find('kio',room=0)]; C.act(ki,pos=[(.42,(0,0,0)),(1.12,(-.8,-.7,0),HEAVE)],rot=[(.42,0),(1.12,17.2,HEAVE)],pivot=(13.4,10.2,0)); C.only(ki,'A')
    # ---- 다음 방: 송풍기, 바람줄기, 도시 탁자
    fan=C.find('kei_lx','kei_fan','kei_guard',room=1); C.dup(fan); C.act(C.find('kei_fan',room=1),rot=[(.1,1250),(2.5,0,bez(.12,.45,.30,1.))],axis=(1,0,0),pivot=(34.8,FY,FZ)); X=(34.83,FY,FZ)
    C.act(fan,size=lambda t:np.array([float(OUT_(t)),1,1]),pos=lambda t:np.array([.022*(1-s1(.38,.46,t)),0,0]),pivot=X,show=(.12,None)); C.fan=fan
    C.st=[Strands(C,'kei_flow',150),Strands(C,'kei_flow2',150),Strands(C,'kei_flowf',90)]; C.dup([q.o for q in C.st]); C.sh1=[q.o for q in C.st[:2]]
    box=(23.3,31.3,4.0,7.8,None,1.7); tw=C.split('r2','mo_tower',where=box,mat='kei_model',whole=True); st=C.split('r2g','mo_citytop',where=(*box[:4],.79,1.7),whole=True); T=[C.split(n,f'mo_city{i}',where=box,whole=True) for i,n in enumerate(('r2','r2s','r2g'))]+[st]; T=[q for q in T if q]; print('탁자',[(q.name,C.bounds(q).round(2).min(0).tolist(),C.bounds(q).round(2).max(0).tolist()) for q in T]); bpy.context.view_layer.update(); T+=[tw]; C.dup(T); C.act(T,pos=LIFT,show=(1.001,None)); C.haze=C.find('kei_hazeb')
    # 물결 천장: 바람이 지나간 살부터 내려와 한 번 넘실거리고 제 모양이 된다
    o=D['kei_wave']; e=C.copy(o,'mo_st_'); e.matrix_world=o.matrix_world.copy(); C.A[e]=1; C.only([o],'B'); me=o.data; X=np.array(C.inv@o.matrix_world); c=get(me.vertices,'co',len(me.vertices),3,'f4'); P=c@X[:3,:3].T+X[:3,3]; q=P[:,2]<3.3; pa=P-np.array([OFF[0],OFF[1],0]); C.wv=dict(me=me,c=c,q=q,T=np.minimum(AT(run(pa*np.array([1,1,0])+np.array([0,0,3.0]))),1.84),z=P[:,2],i=np.linalg.inv(X)[:3,:3]@np.array([0,0,1.]),dirty=False)
    o=D['kei_swirl']; ms=o.data; Xw=np.array(C.inv@o.matrix_world); cs=get(ms.vertices,'co',len(ms.vertices),3,'f4'); Pw=cs@Xw[:3,:3].T+Xw[:3,3]; C.sw=dict(me=ms,c=cs,P=Pw,i=np.linalg.inv(Xw)[:3,:3]@np.array([0,0,1.]),dirty=False)
    trim=[q for q in(C.split('r1s','mo_hoop',where=lambda c:(np.abs(np.hypot(c[:,0]-GC[0],c[:,1]-GC[1])-1.92)<.06)&(c[:,2]>3.05),mat='r_oak'),C.split('r1g','mo_hoopl',where=lambda c:(np.abs(np.hypot(c[:,0]-GC[0],c[:,1]-GC[1])-1.875)<.06)&(c[:,2]>3.1))) if q]; C.act(trim+r2,pos=LIFT_); C.only(trim,'A'); pit(C)      # 재질을 베끼므로 떼어 내기가 모두 끝난 뒤에
    for e in C.clones:
        if e.name.startswith('mo_st_') and e.type=='MESH': e.data=e.data.copy()      # 문 너머로 보이는 제자리의 것은 메시를 고쳐 써도 그대로
    def rest_():
        if C.sw['dirty']: ms.vertices.foreach_set('co',C.sw['c'].ravel()); ms.update(); C.sw['dirty']=False
        [q.rest() for q in C.st]
        if C.wv['dirty']: me.vertices.foreach_set('co',C.wv['c'].ravel()); me.update(); C.wv['dirty']=False
    C.rest_=rest_
def pose(C,u):
    t=C.t; on=1.0<t<2.14; C.turn(hx=float(HX(t)) if on else -1.,hy=float(HY(t)) if on else -1.); C.show(C.pitbox,on); C.show(C.haze,False); C.show(C.lid,False); C.show(C.w2,t>.56); th=np.linspace(0,2*math.pi,161); r=np.array([float(HOLE(t)),4.25])[:,None]; C.an.set(np.stack([GC[0]+r*np.cos(th),GC[1]+r*np.sin(th),np.full((2,161),3.262)],-1)); C.show([C.tube,C.led],t<2.2)
    C.turn(twist=6.4*float(WIND(t))+1.2*max(t-.5,0),pull=2.1*float(WIND(t)),eye=max(float(OPEN(t)),float(FR(t))/.30*.85 if t>.6 else 0.),hole=HR+.05)
    # 바람줄기: 입구에서 자라 지구본 밑과 옆을 감고 오른쪽 위로 빠진다
    c=GC+np.array([0,0,float(UP(t))]); R3=1-s1(1.12,1.70,t); on=t>.42; C.show(C.sh1,on); C.show(C.st[2].o,t>.5)
    def push(P):
        """바람결이 지구본 밑으로 모여 받쳐 올리며 지난다. 앞(보는 쪽)으로 다시 모이면 지구본 앞을 가리므로 밑으로 돌린다"""
        a=(P[...,0]-c[0])/1.55; E=1.612*np.maximum(1-np.where(a>0,a/1.7,a/3.)**2,0); w=(S(4.4,1.7,a)*S(-4.2,-.95,a)*R3)[...,None]; q=(np.linalg.norm(P[...,1:]-c[1:],axis=-1)**3+E**3)**(1/3); f=np.arctan2(P[:,:1,1]-FY,3.4-P[:,:1,2]); T=P.copy(); T[...,1]=c[1]+q*np.sin(f); T[...,2]=np.maximum(c[2]-q*np.cos(f),np.minimum(P[...,2],.12)); return P*(1-w)+T*w
    G=Keys((.42,0),(.81,.60,bez(.25,.8)),(1.74,1.06,bez(.22,.6)))
    for s in C.st[:2]: s.set(G(t-.16*s.r),push if R3>1e-3 else None) if on else None
    C.st[2].set(Keys((.48,0),(1.72,1.06,bez(.25,.8)))(t-.10*C.st[2].r)) if t>.5 else None
    w=C.wv; a=np.clip((t-w['T'])/.62,0,1); k=1-(1-a)**2*(1+1.2*a)*np.cos(a*4.4); k=np.where(a>=1,1,k)*w['q']+(1-w['q']); dz=(3.345-w['z'])*(1-k)*w['q']; w['me'].vertices.foreach_set('co',(w['c']+dz[:,None]*w['i']).astype('f4').ravel()); w['me'].update(); w['dirty']=True
    w=C.sw; P=w['P']; a=math.radians(float(SPIN(t))); x,y=P[:,0]-GC[0],P[:,1]-GC[1]; X=np.stack([GC[0]+x*math.cos(a)-y*math.sin(a),GC[1]+x*math.sin(a)+y*math.cos(a),np.full(len(x),3.)],-1); k=S(-.34,-.03,t-AT(run(X))); w['me'].vertices.foreach_set('co',(w['c']+((3.35-P[:,2])*k)[:,None]*w['i']).astype('f4').ravel()); w['me'].update(); w['dirty']=True
