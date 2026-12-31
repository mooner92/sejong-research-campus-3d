"""한국교통연구원(KOTI) 3층: 광역·도시교통 / AI모빌리티 / 철도·항공·물류. 배치와 사물은 창작
주제는 이동의 흐름: 복도 천장의 빛 도로가 세 방을 꿰고, 방마다 도시 모형·자율주행차·고속열차로 이어진다"""
from real import *
import bmesh
A=np.array; pi=math.pi
def V3(a): return Vector([float(q) for q in a])
def pch(P,x):
    """단조 3차 보간"""
    P=sorted(P); X=A([p[0] for p in P],float); Y=A([p[1] for p in P],float); h=np.diff(X); d=np.diff(Y)/h; m=np.zeros(len(X)); m[0],m[-1]=d[0],d[-1]
    for i in range(1,len(X)-1): m[i]=0 if d[i-1]*d[i]<=0 else 2*d[i-1]*d[i]/(d[i-1]+d[i])
    x=np.clip(np.asarray(x,float),X[0],X[-1]); i=np.clip(np.searchsorted(X,x,'right')-1,0,len(X)-2); t=(x-X[i])/h[i]; return (2*t**3-3*t*t+1)*Y[i]+(t**3-2*t*t+t)*h[i]*m[i]+(-2*t**3+3*t*t)*Y[i+1]+(t**3-t*t)*h[i]*m[i+1]
def spl(P,step=.05,closed=False):
    """제어점을 지나는 곡선을 같은 간격으로"""
    P=[A(p,float) for p in P]; Q=[P[-1]]+P+[P[0],P[1]] if closed else [2*P[0]-P[1]]+P+[2*P[-1]-P[-2]]; o=[]
    for i in range(1,len(Q)-2):
        a,b,c,d=Q[i-1:i+3]; t=np.linspace(0,1,40,endpoint=False)[:,None]; o.append(.5*(2*b+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3))
    o=np.vstack(o+[Q[-2][None]]); s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(o,axis=0),axis=1))]; n=max(2,int(s[-1]/step)); u=np.linspace(0,s[-1],n); return np.stack([np.interp(u,s,o[:,k]) for k in range(o.shape[1])],-1)
def off(p,d,dz=0.):
    """곡선을 옆으로 d 만큼 민 곡선"""
    t=np.gradient(p[:,:2],axis=0); t/=np.maximum(np.linalg.norm(t,axis=1),1e-9)[:,None]; q=p.copy(); q[:,0]-=t[:,1]*d; q[:,1]+=t[:,0]*d; q[:,2]+=dz; return q
def nmesh(name,v,f,m,uv=None,mi=None,smooth=False,mw=None,glow=False,norm=False):
    me=bpy.data.meshes.new(name); me.from_pydata([tuple(map(float,q)) for q in v],[],[tuple(int(k) for k in q) for q in f]); [me.materials.append(q) for q in(m if isinstance(m,list) else [m])]
    if uv is not None: me.uv_layers.new(name='UVMap').data.foreach_set('uv',np.asarray(uv,'f4').ravel())
    if mi is not None: me.polygons.foreach_set('material_index',np.asarray(mi,'i4'))
    if norm: b=bmesh.new(); b.from_mesh(me); bmesh.ops.recalc_face_normals(b,faces=b.faces); b.to_mesh(me); b.free()
    if smooth: me.polygons.foreach_set('use_smooth',np.ones(len(me.polygons),bool)); me.set_sharp_from_angle(angle=math.radians(smooth if smooth>1 else 40))
    me.update(); o=bpy.data.objects.new(name,me); bpy.context.scene.collection.objects.link(o)
    if mw is not None: o.matrix_world=mw
    if glow: o['lg']='glow'
    return o
def tubes(F,paths,rad,m,name,n=6,glow=True,flat=1.):
    """빛줄기. UV u=길이(미터), v=줄마다 다른 위상"""
    v=[];f=[];uv=[]; b=0
    for k,p in enumerate(paths):
        p=np.asarray(p,float); L=len(p); t=np.gradient(p,axis=0); t/=np.maximum(np.linalg.norm(t,axis=1),1e-9)[:,None]; a=np.cross(t,[0,0,1.]); l=np.linalg.norm(a,axis=1); a[l<1e-4]=(1,0,0); a/=np.maximum(np.linalg.norm(a,axis=1),1e-9)[:,None]; e=np.cross(a,t); s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))]; ph=(k*.618)%1; r=rad[k] if hasattr(rad,'__len__') else rad
        for q in range(n): c=2*pi*(q+.5)/n; v.append(p+(a*math.cos(c)+e*math.sin(c)*flat)*r)
        i=np.arange(L-1)
        for q in range(n): w=(q+1)%n; f.append(np.stack([b+q*L+i,b+w*L+i,b+w*L+i+1,b+q*L+i+1],-1)); z=np.full(L-1,ph); uv.append(np.stack([s[:-1],z,s[:-1],z,s[1:],z,s[1:],z],-1))
        b+=n*L
    return nmesh(name,np.vstack(v),np.vstack(f),m,np.vstack(uv).reshape(-1,2),smooth=60,mw=F,glow=glow)
FL=[]
def flow(name,col,base,peak,lam=1.2,sp=.8,pw=3.):
    """길이 방향으로 빛 덩어리가 달리는 발광 재질"""
    m=mat(name,'#050607',.4); N,p=nt(m); u=N.n('ShaderNodeSeparateXYZ',i0=N.n('ShaderNodeUVMap').outputs[0]); t=N.n('ShaderNodeValue'); t.name='TIME'; t.outputs[0].default_value=2.; FL.append((name,sp))
    f=N.math('FRACT',N.math('SUBTRACT',N.math('ADD',N.math('DIVIDE',u.outputs[0],lam),N.math('MULTIPLY',u.outputs[1],7.31)),t.outputs[0])); p.inputs['Emission Color'].default_value=hexc(col); N.t.links.new(N.math('ADD',base,N.math('MULTIPLY',N.math('POWER',f,pw),peak)),p.inputs['Emission Strength']); return m
RUN={'koti_mt':.3,'koti_ma':.2}                                              # 움직이는 흐름은 도시 모형의 도로뿐(초당 무늬 수. 한 바퀴에 정수 개라 이어진다)
def tick(t):
    """흐름 재질의 시계(움직임 콜백에 얹음). 천장·바닥의 빛 도로는 정지 화면의 무늬 그대로 둔다"""
    x=ck(0,t)
    for n,s in FL: M[n].node_tree.nodes['TIME'].outputs[0].default_value=2.+I.T0*s+x*RUN.get(n,0.)
    return Matrix()
# ------------------------------------------------ 동작 도구
ACT={0:10,1:10,2:10}; FRM=[None]                                             # 방마다 한 바퀴 길이(초), 층 좌표계
def here(i):
    """카메라가 방 i 안에 있을 때만 움직인다. 문 너머로 보이는 옆방은 정지 화면의 자세로 멈춰 있다"""
    c=bpy.context.scene.camera; return c is not None and FRM[0] is not None and i==sum((FRM[0].inverted()@c.location).x>x for x in(18,36))
def ck(i,t): return I.lt(t,ACT[i]) if here(i) else 0.
def mv(o,i,fn): I.anim(o,'fn',lambda t:fn(ck(i,t))); return o
def ride(O,i,C,fn):
    """이미 놓인 물체들을 기준틀 C 안에서 fn(x) 만큼 한 몸으로 움직인다"""
    Ci=C.inverted()
    for o in O: B=o.matrix_world.copy(); mv(o,i,lambda x,A_=B.inverted()@C,D_=Ci@B:A_@fn(x)@D_)
def clock(i,fn):
    o=bpy.data.objects.new('koti_clk',None); bpy.context.scene.collection.objects.link(o); mv(o,i,lambda x:fn(x) or Matrix())
def kf(x,*K):
    """(초, 값) 표를 부드럽게 잇는다"""
    if x<=K[0][0]: return K[0][1]
    for (a,p),(b,q) in zip(K,K[1:]):
        if x<=b: return p+(q-p)*I.smooth((x-a)/max(b-a,1e-6))
    return K[-1][1]
ramp_=lambda u:u**4*(u*u-3*u+2.5)                                              # I.smooth 의 적분(0..1 → 0...5)
def cruise(u,a=.22):
    """천천히 떠나 고르게 달리다 천천히 멈춘다. 0→1"""
    u=min(max(u,0.),1.); f=lambda v:a*ramp_(v/a) if v<a else a*.5+(v-a); return f(u)/(1-a) if u<=1-a else 1-f(1-u)/(1-a)
SZ=lambda s:Matrix.Scale(max(s,1e-4),4)
def made(fn,*a,**k):
    """fn 이 새로 만든 물체 목록"""
    n={o.name for o in bpy.data.objects}; fn(*a,**k); return [o for o in bpy.data.objects if o.name not in n]
def attr(o,k,v): o.data.attributes.new(k,'FLOAT','POINT').data.foreach_set('value',np.asarray(v,'f4').ravel()); return o
def soft(o):
    """눈과 바닥 반사에만 보이는 빛: 켜지고 꺼져도 방의 밝기는 그대로다"""
    o.visible_diffuse=False; return o
def shown(name,col,e,sf=.1):
    """차례 값 ord 가 head 보다 작고 tail 보다 큰 곳만 보이는 발광. (head, tail, 투명도) 값을 돌려준다"""
    m=mat(name,'#0a0d0f',.4); N,p=nt(m); p.inputs['Emission Color'].default_value=hexc(col); p.inputs['Emission Strength'].default_value=e; o=N.n('ShaderNodeAttribute',{'attribute_name':'ord'}).outputs[2]; V=[N.n('ShaderNodeValue').outputs[0] for _ in range(3)]; cl=lambda f:N.n('ShaderNodeClamp',i0=N.math('DIVIDE',f,sf)).outputs[0]
    for v,q in zip(V,(-99.,-99.,1.)): v.default_value=q
    N.t.links.new(N.math('MULTIPLY',N.math('MULTIPLY',cl(N.math('SUBTRACT',V[0],o)),cl(N.math('SUBTRACT',o,V[1]))),V[2]),p.inputs['Alpha']); return V
def facade(name,wall,glass,fw,fh,mx,mz,lit,rough=.5,metal=0.):
    """건축 모형 외벽: UV(미터) 격자 창 + 불 켜진 창"""
    m=mat(name,wall,rough,metal); N,p=nt(m); q=N.n('ShaderNodeSeparateXYZ',i0=N.n('ShaderNodeUVMap').outputs[0]); U=N.math('DIVIDE',q.outputs[0],fw); V=N.math('DIVIDE',q.outputs[1],fh)
    box=lambda f,a:N.math('MULTIPLY',N.math('GREATER_THAN',f,a),N.math('LESS_THAN',f,1-a)); w=N.math('MULTIPLY',box(N.math('FRACT',U),mx),box(N.math('FRACT',V),mz)); cell=N.n('ShaderNodeCombineXYZ',i0=N.math('FLOOR',N.math('DIVIDE',U,3)),i1=N.math('FLOOR',V)); wn=N.n('ShaderNodeTexWhiteNoise',Vector=cell.outputs[0]); on=N.math('MULTIPLY',N.math('LESS_THAN',wn.outputs[0],lit),w)
    N.t.links.new(N.mix(w,hexc(wall),hexc(glass)),p.inputs['Base Color']); N.t.links.new(N.math('SUBTRACT',rough,N.math('MULTIPLY',w,rough-.06)),p.inputs['Roughness']); N.t.links.new(N.mix(N.math('GREATER_THAN',N.n('ShaderNodeSeparateColor',i0=wn.outputs[1]).outputs[1],.80),hexc('#ffc27a'),hexc('#a9f0ea')),p.inputs['Emission Color']); N.t.links.new(N.math('MULTIPLY',on,N.math('ADD',.5,N.math('MULTIPLY',wn.outputs[0],5))),p.inputs['Emission Strength']); return m
def kmats():
    pbr('koti_floor','terrazzo_tiles',2.4,tint='#4b5257',rough=.42,bump=.08,sat=.2,coat=.3); pbr('koti_path','marble_01',4.2,rough=.42,bump=.05,val=1.05,sat=.07,coat=.35); pbr('koti_floor2','concrete_floor_02',3.2,tint='#3c4145',rough=.30,bump=.10,sat=.2,coat=.4); pbr('koti_mc','white_plaster_02',2.2,bump=.2,val=1.7,sat=.06); pbr('koti_grph','brushed_concrete',2.6,tint='#33383c',rough=.65,bump=.3,sat=.2)
    mat('koti_dk','#15181a',.32,.6); mat('koti_dkg','#0b0d0e',.10,0,coat=1); mat('koti_wh','#eef0ef',.22,0,coat=.6); mat('koti_al','#b9bec1',.26,1); mat('koti_chr','#dfe3e5',.06,1); mat('koti_steel','#8f9497',.24,1); mat('koti_rub','#101112',.75); mat('koti_seat','#c9bfae',.8); mat('koti_seat2','#4b5257',.85)
    m=mat('koti_paint','#b4bec4',.24,.82,coat=1); mat('koti_pearl','#dde3e6',.20,.42,coat=1); mat('koti_grey','#9aa3a8',.42,0,coat=.3); mat('koti_tread','#c9ced1',.30,.9); mat('koti_gun','#2c3236',.22,.75,coat=1)
    mat('koti_t','#1fe0d2',.4,emit=3.4); mat('koti_a','#ff9630',.4,emit=3.2); mat('koti_w','#eaf6ff',.4,emit=5.5); mat('koti_ww','#ffe9cf',.4,emit=4.5); mat('koti_r','#ff2a18',.4,emit=4.); mat('koti_wdim','#eaf6ff',.4,emit=1.6)
    flow('koti_ft','#17e2d4',.55,7.,1.5,.85); flow('koti_fa','#ff8f26',.55,7.,1.5,.75); flow('koti_fw','#dff6ff',.5,8.,2.4,.9,4.); flow('koti_mt','#22e6d8',.30,9.,.42,1.5,3.); flow('koti_ma','#ff8a22',.30,9.,.42,1.3,3.); flow('koti_scan','#1fe0d2',.10,4.5,2.2,.45,2.)
    glass('koti_can','#5a666c',.10,.012,.42); glass('koti_smk','#8c989c',.06,.01,.25)
    facade('koti_f0','#dfe2e2','#1d2b33',.026,.0195,.13,.20,.20); facade('koti_f1','#6d777c','#173039',.020,.0185,.06,.09,.24,.35,.5); facade('koti_f2','#c9bfb0','#20282c',.034,.0200,.20,.22,.22); facade('koti_f3','#23292d','#122229',.015,.0210,.14,.10,.26,.35,.4)
    mat('koti_roof','#a9adad',.8); mat('koti_blk','#8f9494',.85); mat('koti_road','#25292c',.55); mat('koti_lawn','#46592f',.95); mat('koti_tree','#4e6b35',.9); mat('koti_tree2','#6c7f3f',.9); mat('koti_riv','#06323c',.04,0,coat=1); mat('koti_deck','#c8cccc',.5)
    m=mat('koti_wina','#000000',.12,coat=1); N,p=nt(m); q=N.n('ShaderNodeSeparateXYZ',i0=N.n('ShaderNodeTexCoord').outputs['Object']); f=N.math('FRACT',N.math('DIVIDE',q.outputs[0],.52)); seat=N.math('MULTIPLY',N.math('LESS_THAN',q.outputs[2],1.27),N.math('MULTIPLY',N.math('GREATER_THAN',f,.12),N.math('LESS_THAN',f,.66)))      # 객실: 위는 밝고 아래는 의자 그림자
    g=N.ramp(N.math('MULTIPLY',N.math('SUBTRACT',q.outputs[2],1.0),1.15),[(0,'#4a382a'),(.5,'#c79a6c'),(.8,'#ffe2ba'),(1,'#fff3e0')]); N.t.links.new(N.mix(seat,g,hexc('#4b3b30')),p.inputs['Emission Color']); p.inputs['Emission Strength'].default_value=1.1
    pbr('koti_box','brushed_concrete',1.2,tint='#c49a68',rough=1.1,bump=.3,sat=.1,val=1.25)
    for i,c in enumerate(('#cfd4d5','#27877f','#c9803a','#5b656b')): mat(f'koti_tote{i}',c,.42)
# ------------------------------------------------ 공용 물체
def ribbon(R,p,w,th,lanes,name,body='koti_wh',side=None):
    """공중에 뜬 빛 도로: 납작한 몸체 + 아랫면 차선 조명"""
    v=[];f=[]; L=len(p); q=[(-w/2,th*.35),(-w/2+.03,-th/2),(w/2-.03,-th/2),(w/2,th*.35),(w/2-.05,th/2),(-w/2+.05,th/2)]
    for d,z in q: v.append(off(p,d,z))
    i=np.arange(L-1); n=len(q)
    for k in range(n): j=(k+1)%n; f.append(np.stack([k*L+i,k*L+i+1,j*L+i+1,j*L+i],-1))
    f=[tuple(a) for a in np.vstack(f)]+[tuple(k*L for k in range(n)),tuple(k*L+L-1 for k in range(n))[::-1]]; nmesh(name,np.vstack(v),f,M[body],smooth=30,mw=R.F,norm=True)
    for m in {l[1] for l in lanes}: tubes(R.F,[off(p,l[0],-th/2-.002) if l[3]>0 else off(p,l[0],-th/2-.002)[::-1] for l in lanes if l[1]==m],[l[2] for l in lanes if l[1]==m],M[m],name+'_'+m,6,True,.6)
    if side: tubes(R.F,[off(p,s*(w/2+.004),0) for s in(-1,1)],.007,M[side],name+'_s')
def hang(R,b,p,z1,every=1.6,r=.004):
    s=0; k=max(1,int(every/np.linalg.norm(p[1]-p[0])))
    for q in p[k//2::k]: b.rod(tuple(q),(q[0],q[1],z1),r,M['r_alu'],6)
def kplant(R,x,y,s=1.,rot=0.):
    """화분 나무: 모델 파일에 나란히 든 네 그루 중 큰 것 하나만 화분 중심에 맞춰 쓴다"""
    b=R.mb(); b.lathe((x,y,.02),[(.001,0),(.25,0),(.27,.02),(.29,.50),(.275,.515),(.255,.50),(.25,.45),(.001,.45)],M['koti_wh'],48); b.cyl((x,y,.44),.25,.02,M['trunk'],24); R.out(b,'kpot',0,True); c,q=math.cos(rot)*s,math.sin(rot)*s; place('pachira_aquatica_01',R.F,x-(4.05*c-.09*q),y-(4.05*q+.09*c),.45,rot,s,only='_d')
def kdesk(R,x,y,rot,seed,scr=('koti_dash1','koti_dash2','koti_dash3')):
    desk_proto(); r=R_(seed); o=bpy.data.objects.new('i_kd',None); o.instance_type='COLLECTION'; o.instance_collection=COL['kdesk']; bpy.context.scene.collection.objects.link(o); o.matrix_world=R.F@Matrix.Translation((x,y,.02))@Matrix.Rotation(rot,4,'Z'); c,s=math.cos(rot),math.sin(rot); T=lambda a,q:(x+a*c-q*s,y+a*s+q*c)
    for a,t in((-.44,.16),(.44,-.16)): I.scr(R.F,(*T(a,.222),1.16),.80,.335,r.choice(scr),rot+t+pi,e=1.0,frame_=False)
    ochair(R,*T(r.uniform(-.1,.1),-.66),rot+r.uniform(-.4,.4)); place('office_notepads',R.F,*T(-.6,-.12),.745,rot+.3)
    if r.random()<.5: place('potted_plant_04',R.F,*T(.80,.0),.745,r.random()*6)
def desk_proto():
    if 'kdesk' in COL: return
    b=MB(); b.box((0,0,.725),(1.9,.82,.03),M['koti_wh']); [b.box((sx*.86,0,.36),(.05,.10,.70),M['koti_dk']) for sx in(-1,1)]; [b.box((sx*.86,0,.02),(.06,.74,.03),M['koti_dk']) for sx in(-1,1)]; b.box((0,.05,.68),(1.7,.05,.05),M['koti_dk']); b.box((0,.39,.92),(1.86,.02,.36),M['r_felt'])
    for a,t in((-.44,.16),(.44,-.16)): b.box((a,.25,1.16),(.835,.022,.37),M['koti_dk'],t); b.rod((a,.27,1.16),(a*.4,.30,.95),.014,M['r_blk'],8)
    b.rod((0,.30,.74),(0,.30,1.2),.02,M['r_blk'],12); b.box((0,-.12,.748),(.43,.13,.014),M['r_blk']); b.box((.34,-.12,.748),(.06,.1,.02),M['r_blk'])
    o=b.obj('p_kdesk',.004); c=bpy.data.collections.new('A_kdesk'); bpy.context.scene.collection.objects.unlink(o); c.objects.link(o); COL['kdesk']=c
def track(R,b,x0,x1,y,z=3.30,n=None,tgt=None,e=50,ang=36):
    """레일 조명: 등기구가 보이고 빛은 목표를 향한다"""
    b.b(x0,x1,y-.018,y+.018,z,z+.035,M['r_blk']); n=n or int((x1-x0)/1.6)
    for i in range(n):
        x=x0+(i+.5)*(x1-x0)/n; t=tgt(x) if tgt else (x,y-1.5,.8); d=(Vector(t)-Vector((x,y,z-.10))).normalized(); c=Vector((x,y,z-.10)); b.rod((x,y,z),(x,y,z-.08),.008,M['r_blk'],8); b.rod(tuple(c-d*.05),tuple(c+d*.09),.034,M['r_blk'],16); b.rod(tuple(c+d*.085),tuple(c+d*.092),.026,M['koti_ww'],14)
        if e and i%2==0: R.spot(tuple(c+d*.11),t,e,ang)
def bars(R,L,m='koti_w',w=.03,name='kb'):
    """선형 조명 막대 (x0,y0,x1,y1,z)"""
    b=R.mb(); g=R.mb()
    for x0,y0,x1,y1,z in L: l=math.hypot(x1-x0,y1-y0); a=math.atan2(y1-y0,x1-x0); c=((x0+x1)/2,(y0+y1)/2); b.box((*c,z+.03),(l+.02,w+.03,.05),M['r_blk'],a); g.box((*c,z),(l,w,.014),M[m],a)
    R.out(b,name+'_b',0); R.out(g,name,0,glow=True)
class Loft:
    """단면 함수 fn(x,t)->(x',y,z). t 0(바닥 중심)..1(지붕 중심). 좌우 대칭"""
    def __init__(s,fn,x0,x1): s.fn,s.x0,s.x1=fn,x0,x1
    def P(s,x,t,sd=1): X,Y,Z=s.fn(np.asarray(x,float),np.asarray(t,float)); return np.stack(np.broadcast_arrays(X,np.asarray(Y)*sd,Z),-1)
    def N(s,x,t,sd=1):
        h=2e-3; x=np.asarray(x,float); t=np.asarray(t,float); a=s.P(np.minimum(x+h,s.x1),t,sd)-s.P(np.maximum(x-h,s.x0),t,sd); b=s.P(x,np.minimum(t+h,1),sd)-s.P(x,np.maximum(t-h,0),sd); n=np.cross(a,b)*sd; l=np.linalg.norm(n,axis=-1,keepdims=True); n=n/np.maximum(l,1e-9); return n*np.sign(np.sum(n*A([0,0,1.]),-1,keepdims=True)*0+1)
    def on(s,x,sn,o=0.):
        """sn: -1..1 (0=지붕 중심, +는 왼쪽). 표면에서 o 만큼 띄운 점"""
        x,sn=np.broadcast_arrays(np.asarray(x,float),np.asarray(sn,float)); sd=np.where(sn>=0,1.,-1.); t=1-np.abs(sn); X,Y,Z=s.fn(x,t); p=np.stack([X,Y*sd,Z],-1); h=3e-3
        def q(x_,t_): a,b,c=s.fn(x_,t_); return np.stack(np.broadcast_arrays(a,b,c),-1)
        dx=q(np.clip(x+h,s.x0,s.x1),t)-q(np.clip(x-h,s.x0,s.x1),t); dt=q(x,np.minimum(t+h,1))-q(x,np.maximum(t-h,0)); n=np.cross(dt,dx); n/=np.maximum(np.linalg.norm(n,axis=-1,keepdims=True),1e-9); c=q(x,t*0+.5).copy(); c[...,1]=0; f=np.sign(np.sum(n*(np.stack([X,Y,Z],-1)-c),-1,keepdims=True)); n=n*np.where(f==0,1,f); n[...,1]*=sd; return p+n*o
    def patch(s,xc,rx,sc,rs,m,F,name,o=.004,n=3.,nr=14,na=72,warp=None,glow=False):
        """표면에 붙는 둥근 사각 조각(유리·등·패널)"""
        a=np.linspace(0,2*pi,na,endpoint=False); ca,sa=np.cos(a),np.sin(a); k=(np.abs(ca)**n+np.abs(sa)**n)**(-1/n); r=np.linspace(0,1,nr)[1:]; u=np.r_[0,np.outer(r,k*ca).ravel()]; w=np.r_[0,np.outer(r,k*sa).ravel()]; x=xc+rx*u; sn=sc+rs*w
        if warp: x,sn=warp(x,sn,u,w)
        p=s.on(np.clip(x,s.x0+1e-3,s.x1-1e-3),sn,o); f=[(0,1+i,1+(i+1)%na) for i in range(na)]
        for j in range(nr-2): f+=[(1+j*na+i,1+(j+1)*na+i,1+(j+1)*na+(i+1)%na,1+j*na+(i+1)%na) for i in range(na)]
        return nmesh(name,p,f,m,smooth=60,mw=F,glow=glow,norm=True)
    def band(s,x0,x1,lo,hi,m,F,name,o=.004,n=60,k=6,glow=False):
        """x 를 따라 lo(x)~hi(x) 폭의 띠"""
        x=np.linspace(x0,x1,n); a,b=lo(x),hi(x); g=np.stack([s.on(x,a+(b-a)*j/k,o) for j in range(k+1)],0); i,j=np.meshgrid(np.arange(n-1),np.arange(k)); i,j=i.ravel(),j.ravel(); return nmesh(name,g.reshape(-1,3),np.stack([j*n+i,j*n+i+1,(j+1)*n+i+1,(j+1)*n+i],-1),m,smooth=60,mw=F,glow=glow,norm=True)
def grid(P,close=False):
    """점 격자(i,j) → 면 목록"""
    n,k=P.shape[:2]; i,j=np.meshgrid(np.arange(n-1),np.arange(k-1),indexing='ij'); i,j=i.ravel(),j.ravel(); return np.stack([i*k+j,(i+1)*k+j,(i+1)*k+j+1,i*k+j+1],-1),i,j
# ------------------------------------------------ 도시 모형
def citymodel(R,cx,cy,a=3.9,b_=2.35,z0=.50,Sc=1.2):
    """둥근 탁자 위 가상 도시. 강, 격자가 다른 두 도심, 고가 나들목, 방향별 빛 궤적"""
    LO=Matrix.Translation((cx,cy,z0))@Matrix.Scale(Sc,4); F=R.F@LO; r=R_(17); rs=np.random.RandomState(17); SN=4.
    ins=lambda x,y,m=0.:(abs(x)/(a-m))**SN+(abs(y)/(b_-m))**SN<1
    an=np.linspace(0,2*pi,160,endpoint=False); rim=lambda s:[(cx+(a*Sc+s)*math.copysign(abs(math.cos(t))**(2/SN),math.cos(t)),cy+(b_*Sc+s)*math.copysign(abs(math.sin(t))**(2/SN),math.sin(t))) for t in an]
    t=R.mb(); t.prism(rim(-.55),.02,.30,M['koti_dk']); t.prism(rim(.02),.30,z0-.035,M['koti_wh']); t.prism(rim(.06),z0-.035,z0-.012,M['koti_dk']); t.prism(rim(0),z0-.012,z0,M['koti_road']); R.out(t,'k1tab',.006); q=rim(.03); L=np.array([(x,y,.292) for x,y in q+q[:2]]); tubes(R.F,[L],.010,M['koti_t'],'k1rim'); L=np.array([(x,y,.05) for x,y in rim(-.52)+rim(-.52)[:2]]); tubes(R.F,[L],.012,M['koti_a'],'k1foot')
    rv=spl([(-4.4,-.2,0),(-3.0,.35,0),(-1.7,.10,0),(-.6,-.55,0),(.7,-.42,0),(1.9,.30,0),(3.0,.28,0),(4.5,-.35,0)],.04); rw=lambda s:.20+.05*np.sin(s*2.1); W_=rw(rv[:,0]); dr=lambda x,y:np.min(np.hypot(rv[:,0]-x,rv[:,1]-y)-W_)
    lft,rgt=[],[]                                          # 강
    for i in range(len(rv)): p=rv[i]; d=rv[min(i+1,len(rv)-1)]-rv[max(i-1,0)]; d/=np.linalg.norm(d); lft.append((p[0]-d[1]*W_[i],p[1]+d[0]*W_[i])); rgt.append((p[0]+d[1]*W_[i],p[1]-d[0]*W_[i]))
    ok=[ins(*lft[i],.02) and ins(*rgt[i],.02) for i in range(len(rv))]; v=[(*q,.0045) for q in lft]+[(*q,.0045) for q in rgt]; n=len(rv); nmesh('k1riv',v,[(i+n,i+1+n,i+1,i) for i in range(n-1) if ok[i] and ok[i+1]],M['koti_riv'],mw=F)
    ex=[spl(p,.03) for p in([(-4.0,-1.35,.03),(-2.9,-1.0,.10),(-1.5,-1.15,.13),(-.2,-.98,.13),(.9,-1.08,.17),(2.2,-.85,.13),(4.0,-1.05,.04)],[(.35,-2.5,.04),(.55,-1.7,.10),(.62,-1.0,.095),(.30,-.2,.11),(.42,.7,.11),(.95,1.5,.10),(1.0,2.5,.04)],[(-4.0,1.45,.03),(-2.6,1.20,.09),(-1.0,1.32,.10),(.6,1.10,.15),(2.0,1.35,.10),(4.0,1.10,.04)])]
    c0=(.62,-1.04); ramps=[]                                # 네잎 나들목
    for k in range(4): h=k*pi/2+pi/4+.05; th=np.linspace(-pi*.86,pi*.86,60); R0=.20; o=(c0[0]+math.cos(h)*(R0+.075),c0[1]+math.sin(h)*(R0+.075)); ramps.append(np.stack([o[0]+R0*np.cos(h+th),o[1]+R0*np.sin(h+th),.095+.075*(np.linspace(0,1,60) if k%2 else np.linspace(1,0,60))],-1))
    dk=R.mb(); dk.fr=LO; tr,am=[],[]; rail_=spl([(-4.3,1.02,.05),(-3.0,.80,.07),(-1.45,.74,.07),(0.,.80,.07),(1.5,.66,.07),(2.7,.80,.07),(4.3,.86,.05)],.03); EX=[]; ex[1][:,2]+=.065*np.exp(-((ex[1][:,1]-.72)/.22)**2); rail_[:,2]-=.030*np.exp(-((rail_[:,0]-.42)/.50)**2); ex_pts=np.vstack([e[:,:2] for e in ex+ramps+[rail_]]);        # 열차 위로 넘어가는 고가도로
    HUB=[(-1.45,.74,.50,.24),(.10,1.76,.33,.27)]; free=lambda x,y:all(((x-a_)/c_)**2+((y-b__)/d_)**2>1 for a_,b__,c_,d_ in HUB)
    def road(p,w,th=.012,xm=9.):
        p=A([q for q in p if ins(q[0],q[1],.01) and abs(q[0])<xm]); 
        if len(p)<3: return p
        l,g=off(p,w/2),off(p,-w/2); L=len(p); v=np.vstack([l,g,l-[0,0,th],g-[0,0,th]]); i=np.arange(L-1); f=np.vstack([np.stack([i,L+i,L+i+1,i+1],-1),np.stack([2*L+i,2*L+i+1,3*L+i+1,3*L+i],-1),np.stack([i,i+1,2*L+i+1,2*L+i],-1),np.stack([L+i,3*L+i,3*L+i+1,L+i+1],-1)]); nmesh('k1ex',v,f,[M['koti_road'],M['koti_deck']],mi=np.r_[np.zeros(L-1),np.ones(3*(L-1))],mw=F); return p
    for i,e in enumerate(ex):
        p=road(e,.13,xm=3.55 if i==2 else 9.); EX.append(p); tr+=[off(p,-o,.004) for o in(.026,.046)]; am+=[off(p,o,.004)[::-1] for o in(.026,.046)]; tubes(F,[off(p,o,.006) for o in(-.066,.066)],.0035,M['koti_al'],'k1rail',4,False)
        for q in p[4::11]:
            if q[2]>.05: dk.cyl((q[0],q[1],0),.012,q[2]-.012,M['koti_deck'],8)
    for i,e in enumerate(ramps): p=road(e,.05); (tr if i%2 else am).append(off(p,0,.004))
    p=road(rail_,.110,xm=3.55); tubes(F,[off(p,o,.003) for o in(-.022,-.010,.010,.022)],.0015,M['koti_chr'],'k1trk',4,False); [dk.box((q[0],q[1],q[2]/2-.004),(.018,.07,q[2]-.008),M['koti_deck'],.05) for q in p[4::9]]
    transfer(F,LO,p,EX[2])
    vg=MB(F); hx,hy,_,_=HUB[0]; e=np.linspace(0,pi,19); U_=np.linspace(-.49,.49,29); arch=lambda u:.215*(1-.20*(u/.49)**2)                    # 환승역: 유리 궁륭 지붕
    gp=np.stack([[(hx+u,hy+arch(u)*math.cos(t),.012+arch(u)*1.02*math.sin(t)) for t in e] for u in U_],0); gf,_,_=grid(gp); vg.add([tuple(q) for q in gp.reshape(-1,3)],[tuple(q) for q in gf],M['koti_smk']); vg.obj('k1hubg',smooth=True); tubes(F,[gp[i]+[0,0,.001] for i in range(0,29,2)]+[gp[:,j] for j in(0,5,9,13,18)],.0040,M['koti_hubr'],'k1hub',6); g_=MB(F); g_.b(hx-.47,hx+.47,hy-.16,hy+.16,.006,.012,M['koti_hub']); g_.obj('k1hubl')['lg']='glow'
    sx,sy,_,_=HUB[1]; st_=MB(F); st_.cyl((0,0,0),.001,.001,M['koti_wh'],3); el=lambda r_,z_:[(sx+1.25*r_*math.cos(t),sy+r_*math.sin(t),z_) for t in np.linspace(0,2*pi,73)[:-1]]; P_=[el(.215,.008),el(.235,.075),el(.215,.095),el(.165,.082),el(.120,.020),el(.118,.012)]                    # 경기장
    for k_,(a_,b__) in enumerate(zip(P_,P_[1:])): n_=len(a_); st_.add(a_+b__,[(i,(i+1)%n_,(i+1)%n_+n_,i+n_) for i in range(n_)],M['koti_tote3' if k_>2 else 'koti_al' if k_==0 else 'koti_wh'])
    tubes(F,[A([P_[0][i],P_[1][i],P_[2][i],P_[3][i]])+[0,0,.0015] for i in range(0,72,2)],.0022,M['koti_wh'],'k1rib',5,False)
    st_.add(el(.118,.013),[tuple(range(72))],M['koti_lawn']); st_.obj('k1std',smooth=True); tubes(F,[A(el(.226,.088)+el(.226,.088)[:1])],.004,M['koti_wdim'],'k1stl')
    V,Fc,U,Mi=[],[],[],[]; bl=R.mb(); bl.fr=LO; lots=[]; nb=0
    def prismuv(poly,z,h,mi,cap=True):
        """벽(창 UV) + 지붕"""
        nonlocal nb; n=len(poly); b=len(V); V.extend([(x,y,z) for x,y in poly]+[(x,y,z+h) for x,y in poly]); s=r.randrange(200)*3.; nb+=1
        for i in range(n): j=(i+1)%n; l=math.dist(poly[i],poly[j]); Fc.append((b+i,b+j,b+n+j,b+n+i)); U.extend([s,z,s+l,z,s+l,z+h,s,z+h]); Mi.append(mi); s+=l
        Fc.append(tuple(range(b+n,b+2*n))); U.extend([0,0]*n); Mi.append(4)
    def rect(x,y,w,d,a_): c,s=math.cos(a_),math.sin(a_); return [(x+u*c-q*s,y+u*s+q*c) for u,q in((-w/2,-d/2),(w/2,-d/2),(w/2,d/2),(-w/2,d/2))]
    def tower(x,y,w,d,h,a_,k):
        mi=r.choice([0,1,1,3,2,0]) if h>.16 else r.choice([0,2,0,1])
        if h>.34 and k<.35: prismuv(rect(x,y,w,d,a_),0,.045,2); prismuv(rect(x,y,w*.72,d*.72,a_),.045,h*.62,mi); prismuv(rect(x,y,w*.56,d*.56,a_),.045+h*.62,h*.3,mi); prismuv(rect(x,y,.008,.008,a_),.045+h*.92,h*.16,4)
        elif h>.34 and k<.55: n=28; rr=min(w,d)*.44; prismuv([(x+rr*math.cos(t),y+rr*math.sin(t)) for t in np.linspace(0,2*pi,n,endpoint=False)],0,h,1); prismuv(rect(x,y,rr*.9,rr*.9,a_),h,.02,4)
        elif h>.34 and k<.75:
            for s in(-1,1): X_,Y_=x+s*w*.27*math.cos(a_),y+s*w*.27*math.sin(a_); prismuv(rect(X_,Y_,w*.40,d*.72,a_),0,h*(1 if s>0 else .84),mi)
            prismuv(rect(x,y,w,d,a_),0,.04,2)
        elif h>.30: prismuv(rect(x,y,w*.8,d*.8,a_),0,h,mi); prismuv(rect(x,y,w,d,a_),0,.035,0); prismuv(rect(x,y,w*.4,d*.4,a_),h,.022,4)
        elif k<.30: prismuv(rect(x,y,w,d*.34,a_),0,h,mi); X_,Y_=x-math.sin(a_)*-d*.32,y+math.cos(a_)*-d*.32; prismuv(rect(X_,Y_,w*.36,d*.36,a_),0,h*.7,mi)
        else: prismuv(rect(x,y,w,d,a_),0,h,mi); prismuv(rect(x+.1*w,y,w*.3,d*.4,a_),h,.012,4)
    eye=LO.inverted()@Vector(LABS[0][1]); sight=[(q[0],q[1],q[2]+.004) for q in list(p[::3])+list(EX[2][::3]) if -3.0<q[0]<.2]
    def low(x,y):
        """환승역과 그 앞뒤 노선을 가리는 건물의 높이 한도(카메라에서 본 시선)"""
        m=9.
        for q in sight:
            d=Vector((q[0]-eye.x,q[1]-eye.y)); L=d.length; d/=L; u=(x-eye.x)*d.x+(y-eye.y)*d.y
            if u<L-.02 and abs((y-eye.y)*d.x-(x-eye.x)*d.y)<.13: m=min(m,eye.z+(q[2]-eye.z)*u/L)
        return max(m-.01,.045)
    H=lambda x,y:.075+.74*math.exp(-((x+1.75)/.62)**2-((y+.62+.2)/.50)**2)+.66*math.exp(-((x-1.75)/.60)**2-((y-.95)/.45)**2)+.50*math.exp(-((x-2.4)/.6)**2-((y+1.35)/.42)**2)+.46*math.exp(-((x+2.3)/.7)**2-((y-1.35)/.45)**2)+.34*math.exp(-((x+.3)/.5)**2-((y-1.7)/.4)**2)
    trees=[]
    for sg,ang in((1,.16),(-1,-.10)):                       # 강 북쪽·남쪽 격자
        c,s=math.cos(ang),math.sin(ang); GX,GY=.335,.255
        for i in range(-16,17):
            for j in range(-14,15):
                gx=i*GX+(i//3)*.06; gy=j*GY+(j//3)*.06; x,y=gx*c-gy*s,gx*s+gy*c; nr=rv[np.argmin(np.hypot(rv[:,0]-x,rv[:,1]-y))]
                if (y-nr[1])*sg<0 or not ins(x,y,.17) or dr(x,y)<.17 or not free(x,y): continue
                park=r.random()<.07; bl.box((x,y,.002),(GX-.045,GY-.045,.010),M['koti_lawn' if park else 'koti_blk'],ang)
                if park: trees+=[(x+r.uniform(-.13,.13),y+r.uniform(-.09,.09)) for _ in range(16)]; continue
                de=np.min(np.hypot(ex_pts[:,0]-x,ex_pts[:,1]-y)); hh=H(x,y); big=hh>.30 and r.random()<.75
                for (ox,oy,w,d) in ([(0,0,.20,.15)] if big else [(-.072,-.05,.115,.075),(.072,-.05,.115,.075),(-.072,.052,.115,.075),(.072,.052,.115,.075)]):
                    X_,Y_=x+ox*c-oy*s,y+ox*s+oy*c
                    if np.min(np.hypot(ex_pts[:,0]-X_,ex_pts[:,1]-Y_))<.065+max(w,d)*.52 or r.random()<.04: trees.append((X_,Y_)); continue
                    h=max(.03,hh*r.uniform(.45,1.35)*(1 if big else .62)); v0,u0=len(V),len(U); tower(X_,Y_,w*r.uniform(.8,1.),d*r.uniform(.8,1.),h,ang+(0 if r.random()<.9 else .25),r.random()); zm=low(X_,Y_) if not(abs(X_)>3.24 and Y_>.6 and np.min(np.hypot(ex_pts[:,0]-X_,ex_pts[:,1]-Y_))<.17) and not(abs(X_+1.45)<.58 and abs(Y_-.74)<.285) else .002; V[v0:]=[(q[0],q[1],min(q[2],zm)) for q in V[v0:]]; U[u0+1::2]=[min(q,zm) for q in U[u0+1::2]]
                trees+=[(x+u*c-q*s,y+u*s+q*c) for u,q in((-.135,-.10),(.135,-.10),(-.135,.10),(.135,.10),(0,-.102),(0,.102)) if r.random()<.75]
        for i in range(-6,7):                               # 간선 도로 빛 궤적(양방향)
            for hz in(0,1):
                g=(i*3-.5)*(GY if hz else GX)+i*.06-.03; u=np.arange(-4.4,4.4,.05); p=np.stack([u*c-g*s if hz else g*c-u*s,u*s+g*c if hz else g*s+u*c,np.full(len(u),.0055)],-1); k=A([ins(q[0],q[1],.03) and not(abs(q[0])>3.42 and .62<q[1]<1.80) and (q[1]-rv[np.argmin(np.hypot(rv[:,0]-q[0],rv[:,1]-q[1]))][1])*sg>-.02 and dr(q[0],q[1])>-.02 for q in p]); 
                ch=np.split(np.arange(len(p)),np.where(~k)[0]); 
                for e in ch:
                    e=e[k[e]]
                    if len(e)>8: tr.append(off(p[e],.009)); am.append(off(p[e],-.009)[::-1])
        for i in range(-16,17):                             # 좁은 길: 성긴 빛
            if r.random()<.62: continue
            g=(i-.5)*GX+(i//3)*.06; u=np.arange(-3,3,.05); p=np.stack([g*c-u*s,g*s+u*c,np.full(len(u),.0055)],-1); k=A([ins(q[0],q[1],.05) and not(abs(q[0])>3.42 and .62<q[1]<1.80) and (q[1]-rv[np.argmin(np.hypot(rv[:,0]-q[0],rv[:,1]-q[1]))][1])*sg>0 and dr(q[0],q[1])>.02 for q in p]); e=np.where(k)[0]
            if len(e)>12: (tr if r.random()<.5 else am).append(p[e[len(e)//4:]])
    for x in(-2.55,-1.05,1.35,2.7):                         # 다리(아치)
        i=np.argmin(np.abs(rv[:,0]-x)); q=rv[i]; d=rv[i+1]-rv[i-1]; d/=np.linalg.norm(d); w=W_[i]+.16; u=np.linspace(-w,w,24); p=np.stack([q[0]-d[1]*u,q[1]+d[0]*u,.012+.03*(1-(u/w)**2)],-1); road(p,.07,.008); tr.append(off(p,.012,.003)); am.append(off(p,-.012,.003)[::-1]); arc=p.copy(); arc[:,2]+=.11*(1-(u/w)**2); tubes(F,[off(arc,o) for o in(-.034,.034)],.004,M['koti_wh'],'k1arc',6,False); dk.fr=LO; [dk.rod(tuple(off(arc,o)[k]),tuple(off(p,o)[k]),.0014,M['koti_wh'],4) for o in(-.034,.034) for k in range(3,22,2)]
    for i in range(0,len(rv),3):                            # 강변 가로수
        for s in(-1,1):
            if r.random()<.8: d=rv[min(i+1,len(rv)-1)]-rv[max(i-1,0)]; d/=np.linalg.norm(d); o=s*(W_[i]+r.uniform(.03,.10)); trees.append((rv[i][0]-d[1]*o,rv[i][1]+d[0]*o))
    R.out(bl,'k1blk',0); R.out(dk,'k1deck',0,True); nmesh('k1city',V,Fc,[M[k] for k in('koti_f0','koti_f1','koti_f2','koti_f3','koti_roof')],U,Mi,mw=F,glow=True)
    g=MB(F)
    for x,y in trees:
        if not ins(x,y,.04) or not free(x,y) or np.min(np.hypot(ex_pts[:,0]-x,ex_pts[:,1]-y))<(.125 if abs(x)>3.24 else .08): continue
        h=r.uniform(.022,.040); m=M['koti_tree' if r.random()<.7 else 'koti_tree2']
        for _ in range(3): q=h*r.uniform(.30,.46); g.sph((x+r.uniform(-.3,.3)*h,y+r.uniform(-.3,.3)*h,.008+h*r.uniform(.5,.85)),q,m,4)
    g.obj('k1tree',smooth=True); cb=MB(F); cm=[M[k] for k in('koti_wh','koti_dkg','koti_gun','koti_wh','koti_tote2','koti_al')]            # 길 위의 차량
    for q in tr+am:
        for k_ in range(r.randrange(3,14),len(q)-3,14):
            if r.random()<.42:
                d=q[k_+1]-q[k_-1]; a_=math.atan2(d[1],d[0]); big=r.random()<.12; l_,w_,h_=(.046,.0125,.015) if big else (.022,.0105,.0075); c_=(q[k_][0],q[k_][1],q[k_][2]+h_/2+.0015); C_=r.choice(cm)
                if np.min(np.hypot(EX[2][:,0]-c_[0],EX[2][:,1]-c_[1]))<.062: continue                                  # 버스가 다니는 길은 비운다
                cb.box(c_,(l_,w_,h_),C_,a_)
                if not big: cb.box((c_[0],c_[1],c_[2]+h_*.75),(l_*.52,w_*.86,h_*.6),M['koti_dkg'],a_)
    cb.obj('k1cars'); tubes(F,tr,.0029,M['koti_mt'],'k1tr',4); tubes(F,am,.0029,M['koti_ma'],'k1am',4); print('city',nb,'bld',len(trees),'trees',len(tr)+len(am),'trails')
def transfer(F,LO,rail,road):
    """동작(10초): 환승역에 열차와 버스가 나란히 서 있다 → 서로 반대쪽으로 갈라져 나간다 → 도시 끝 터널에서 다시 나와 노선을 밝히며 환승역에서 만난다"""
    arc=lambda p:np.r_[0,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))]; HX=-1.45
    def at(p,S,s): f=lambda v:A([np.interp(v,S,p[:,k]) for k in range(3)]); q,d=f(s),f(s+.05)-f(s-.05); return Matrix.Translation(q)@Matrix.Rotation(math.atan2(d[1],d[0]),4,'Z')@Matrix.Rotation(-math.atan2(d[2],math.hypot(d[0],d[1])),4,'Y')
    def body(L,W,H_,nose,band,seat='koti_wh'):
        """차량 한 칸. 옆모습을 밀어낸 몸체 + 불 켜진 창"""
        h=L/2; k=.045 if nose else .006; P_=[(-h,.004),(h-.004,.004),(h,.012),(h-k*.45,H_*.62),(h-k,H_*.94),(h-k-.008,H_),(-h+.006,H_),(-h,H_*.92)]; n=len(P_); b=MB(); b.add([(x,y*W/2,z) for y in(-1,1) for x,z in P_],[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)]+[tuple(range(n))[::-1],tuple(range(n,2*n))],M[seat])
        for y in(-1,1): b.box((-k*.5+.003,y*W/2,H_*.62),(L-k-.022,.0016,H_*.26),M['koti_hubw']); b.box((-.002,y*W/2,H_*.24),(L-.012,.0016,H_*.09),M[band])
        if nose: b.box((h-k*.34,0,H_*.56),(.0016,W*.7,H_*.22),M['koti_dkg'],0,(-.75,'Y')); b.box((h-.001,0,H_*.27),(.003,W*.72,H_*.10),M['koti_w'])
        o=b.obj('k1car',.0035,True); o['lg']='glow'; return o
    mat('koti_hubw','#ffe2b6',.3,emit=3.4); mat('koti_metro','#0fa89c',.22,coat=.8); mat('koti_bus','#f07a1c',.25,coat=.8); hub=mat('koti_hub','#ffe9cf',.4,emit=6.); rib=mat('koti_hubr','#fff1dc',.25,emit=2.4,coat=.6); N=6; l=.226; Lt=N*l; O=[]
    Sr=arc(rail); hr=float(np.interp(HX,rail[:,0],Sr))+Lt/2; Gr=Sr[-1]+Lt+.3                       # 열차: 오른쪽 → 왼쪽(+x), 머리가 hr 에 서면 역 가운데
    rd=off(road,.032)[::-1]; Sb=arc(rd); hb=float(np.interp(-HX,-rd[:,0],Sb)); Gb=Sb[-1]+1.0                     # 버스: 왼쪽 → 오른쪽(-x), 가까운 차로
    run_r=lambda x:Gr*cruise((x-.9)/8.2); run_b=lambda x:Gb*cruise((x-.6)/8.3)
    def go(o,p,S,G,s0,run,hl):
        """터널 안에 있는 칸은 숨긴다"""
        o.matrix_world=F
        def f(x): c=(s0+run(x))%G; return at(p,S,c)@Matrix.Translation((0,0,.004)) if hl<c<S[-1]-hl else SZ(0)
        mv(o,0,f)
    for k in range(N): go(body(l-.007,.072,.098,k==0,'koti_wdim','koti_metro'),rail,Sr,Gr,hr-l/2-k*l,run_r,.12)
    for k in range(3): go(body(.205,.052,.080,False,'koti_wdim','koti_bus'),rd,Sb,Gb,hb+(k-1)*.275,run_b,.12)
    d=MB(F)                                                                    # 도시 양끝: 노선이 땅속으로 이어지는 낮은 터널 지붕
    for p,w,h,m_ in((rail,.058,.125,'koti_t'),(rail[::-1],.058,.125,'koti_t'),(road,.082,.125,'koti_a'),(road[::-1],.082,.125,'koti_a')):
        k=next(i for i in range(len(p)) if abs(p[i][0])<3.31); q=p[:k+1][::-1]; e=q[-1]-q[-4]; e/=np.linalg.norm(e[:2]); q=np.vstack([q]+[q[-1]+e*u for u in np.linspace(.02,.18,9)]); n=len(q); u=np.r_[0,np.cumsum(np.linalg.norm(np.diff(q[:,:2],axis=0),axis=1))]; v=[]
        def sec(j,r,cut=True):
            """터널 단면: 곧은 벽 + 둥근 지붕. 끝은 땅으로 낮아진다"""
            a=q[min(j+1,n-1)]-q[max(j-1,0)]; a=a[:2]/np.linalg.norm(a[:2]); top=(p[k][2]+h+r)*(1-I.smooth((abs(q[j][0])-3.525)/.195) if cut else 1); zs=top*.62; S_=[(-(w+r),0.),(-(w+r),zs)]+[((w+r)*math.cos(t),zs+(top-zs)*math.sin(t)) for t in np.linspace(pi,0,17)[1:-1]]+[(w+r,zs),(w+r,0.)]
            return [(q[j][0]-a[1]*y,q[j][1]+a[0]*y,z+.0005) for y,z in S_]
        O_=[sec(j,.012) for j in range(n)]; N_=len(O_[0]); L_=[j for j in range(n) if abs(q[j][0])<3.53]; I_=[sec(j,0.,False) for j in L_]; d.add([c for r in O_ for c in r],[(j*N_+i,j*N_+i+1,(j+1)*N_+i+1,(j+1)*N_+i) for j in range(n-1) for i in range(N_-1)],M['koti_gun']); d.add([c for r in I_ for c in r],[(j*N_+i,(j+1)*N_+i,(j+1)*N_+i+1,j*N_+i+1) for j in range(len(I_)-1) for i in range(N_-1)],M['koti_road'])
        d.add(O_[0]+I_[0],[(i+1,i,N_+i,N_+i+1) for i in range(N_-1)],M['koti_wh']); tubes(F,[A(sec(0,.006,False))-[e[0]*.001,e[1]*.001,0]],.0028,M[m_],'k1mouth',6)
    d.box((HX,1.05,.088),(.20,.34,.010),M['koti_wh']); d.obj('k1port',0,True)                              # 역과 버스 정류장을 잇는 통로
    def trail(name,col,p,S,os,G,s0,run):
        """달려온 길이 밝게 남았다가 천천히 식는 노선"""
        m=mat(name,'#050607',.4); N_,q=nt(m); a=N_.n('ShaderNodeAttribute',{'attribute_name':'ord'}).outputs[2]; e=.35; V=[]
        for _ in range(2): v=N_.n('ShaderNodeValue').outputs[0]; V.append(v); u=N_.math('SUBTRACT',v,a); e=N_.math('ADD',e,N_.math('MULTIPLY',N_.math('GREATER_THAN',u,0),N_.math('MULTIPLY',10.,N_.math('EXPONENT',N_.math('MULTIPLY',u,-.85)))))
        q.inputs['Emission Color'].default_value=hexc(col); N_.t.links.new(e,q.inputs['Emission Strength']); o=tubes(F,[off(p,k,.006) for k in os],.0065,m,name,6); attr(o,'ord',np.concatenate([np.tile(S,6) for _ in os]))
        def f(x): h=s0+run(x); V[0].default_value=h; V[1].default_value=h-G
        clock(0,f)
    trail('koti_rt','#22e6d8',rail,Sr,(-.046,.046),Gr,hr,run_r); trail('koti_rb','#ff8a22',rd,Sb,(-.034,.031),Gb,hb+.38,run_b); pe,pr=[nt(m)[1].inputs['Emission Strength'] for m in(hub,rib)]
    def glow(x): v=kf(x,(1.0,1.),(2.6,0.),(7.4,0.),(9.0,1.)); pe.default_value=1.+8.*v; pr.default_value=.10+2.3*v
    clock(0,glow)
def room1(R):
    b=R.mb(); s=R.mb(); cx,cy=9.9,5.7; citymodel(R,cx,cy); F=R.F
    ledwall(F,17.88,.75,10.95,.42,3.15,'koti_city',3.2); b.b(17.86,17.91,.70,11.0,.37,3.2,M['koti_dk'])
    Z=3.0; hub=R.mb()                                       # 천장 빛 도로: 문에서 갈라져 도시 위에서 엇갈리고 화면으로 들어간다
    T4=[(-.17,'koti_ft',.012,1),(-.06,'koti_ft',.012,1),(.06,'koti_fa',.012,-1),(.17,'koti_fa',.012,-1)]; T3=[(-.11,'koti_ft',.012,1),(0,'koti_fw',.008,1),(.11,'koti_fa',.012,-1)]
    P=[spl(p,.10) for p in([(-.2,11.1,3.02),(3.0,10.9,3.02),(6.2,9.0,2.98),(8.6,6.0,2.86),(11.6,3.6,2.92),(17.85,2.6,3.02)],[(-.2,10.0,3.20),(3.6,9.2,3.20),(7.0,6.4,3.16),(10.2,6.6,3.12),(13.2,8.6,3.10),(17.85,9.2,3.05)],[(1.2,.8,3.08),(4.0,3.2,3.04),(7.6,4.2,2.72),(11.2,6.2,2.72),(14.2,6.2,2.92),(17.85,5.6,3.04)],[(-.2,8.6,3.30),(3.0,6.6,3.32),(6.8,3.0,3.28),(11.0,1.6,3.24),(17.85,1.2,3.16)])]
    for i,p in enumerate(P): ribbon(R,p,[.52,.52,.40,.36][i],.055,T4 if i<2 else T3,f'k1rb{i}','koti_wh' if i%2==0 else 'koti_al'); hang(R,hub,p,3.58,2.2)
    th=np.linspace(-.4,2*pi*.88,90); lp=np.stack([cx+.2+1.75*np.cos(th),cy+.1+1.35*np.sin(th),2.62+.30*np.linspace(0,1,90)],-1); ribbon(R,lp,.36,.055,T3,'k1loop','koti_wh'); hang(R,hub,lp,3.58,1.8); R.out(hub,'k1hang',0)
    for x,y,c in((7.6,5.6,(.75,.98,1)),(10.4,5.4,(1,.86,.70)),(12.8,5.6,(.75,.98,1))): R.glow(x,y,2.58,1.7,1.7,46,c)
    track(R,b,2.5,16.5,1.2,3.25,8,lambda x:(cx+(x-9.5)*.45,cy-.6,.75),55,34); track(R,b,3.5,16.5,9.9,3.36,8,lambda x:(cx+(x-9.5)*.45,cy+.6,.75),48,34)
    # 왼쪽: 관제석 두 줄과 상황판, 응접
    b.b(.4,17.6,YW-.10,YW-.01,.1,3.55,M['koti_grph'])
    for i,(im,w) in enumerate((('koti_dash1',2.75),('koti_dash2',2.75),('koti_dash3',2.75))): x=7.4+i*3.1; b.b(x-w/2-.03,x+w/2+.03,YW-.16,YW-.10,1.0,2.24,M['koti_dk']); I.scr(F,(x,YW-.205,1.62),w,w*.42,im,0+pi,e=1.0,frame_=False)
    b.b(3.2,16.6,.62,1.36,.10,.80,M['koti_wh']); b.b(3.3,16.5,.70,1.30,.02,.10,M['koti_dk']); b.b(3.16,16.64,.58,1.40,.80,.83,M['koti_dk']); tubes(F,[A([(3.2,1.365,.09),(16.6,1.365,.09)])],.010,M['koti_a'],'k1ctl')                    # 창가: 교통수단 축소 모형 줄
    at=lambda x,k,a=0.:F@Matrix.Translation((x,1.0,.832))@Matrix.Rotation(pi+a,4,'Z')@Matrix.Scale(k,4)
    coach(at(4.3,.125),11.,2.5,3.1,'koti_pearl','koti_ft',(-3.4,3.2)); car(at(5.75,.16,.18),'koti_gun'); [coach(at(7.6+i*1.02,.125),7.6,2.5,3.2,'koti_wh','koti_fa',(-1.6,1.6),i==0,i==2) for i in range(3)]; car(at(11.2,.16,-.15)); coach(at(12.5,.15),4.6,2.1,2.6,'koti_tote1','koti_fw',(-1.4,1.4)); [coach(at(13.9+i*1.32,.11),11.5,2.7,3.2,'koti_al','koti_ft',(-4.,-2.6,2.6,4.),i==0,i==1) for i in range(2)]
    for i in range(6): R.spot((3.9+i*2.3,2.3,3.2),(4.3+i*2.3,1.0,.95),26,34,(1,.96,.9))
    q=spl([(2.2,11.3,.0225),(3.6,10.6,.0225),(4.6,9.2,.0225),(6.0,8.95,.0225),(9.9,9.25,.0225),(13.4,8.95,.0225),(15.0,8.0,.0225),(15.45,5.7,.0225),(15.0,3.4,.0225),(13.4,2.4,.0225),(9.9,2.15,.0225),(6.4,2.4,.0225),(4.8,3.4,.0225),(4.3,5.7,.0225),(4.5,7.6,.0225)],.08); tubes(F,[q],.013,M['koti_scan'],'k1fl',4,True,.35); tubes(F,[off(q,-.22)[i:i+8] for i in range(0,len(q)-8,16)],.011,M['koti_a'],'k1fd',4,True,.35)
    for i in range(4): kdesk(R,6.4+i*2.25,16.9,0,20+i)
    lounge(R,2.6,17.4,0,'sofa_02','modern_arm_chair_01','modern_coffee_table_01'); kplant(R,15.6,18.5,1.05,1); kplant(R,4.9,18.7,1.05,3)
    bars(R,[(1+i*3.4,y,1+i*3.4+2.8,y,3.28) for i in range(5) for y in(16.0,18.2)],'koti_ww',.05,'k1bar'); [R.light(2.4+i*3.4,17.1,3.2,2.8,1.6,95) for i in range(5)]
    for i,(x,y,a) in enumerate(((13.6,10.45,pi+.1),)): console(R,x,y,a,'koti_dash'+str(i+1))
    R.out(b,'k1',.004); R.out(s,'k1s',0,True)
# ------------------------------------------------ 콘셉트카
def coach(F,L,W,H,paint,line,wheels,nose=True,tail=True):
    """버스·트램·셔틀 축소 모형(실제 치수로 만들고 F 로 줄인다). 앞=+x"""
    g=.30
    def fn(x,t):
        x,t=np.broadcast_arrays(x,t); u=2*x/L; k=np.where(u>0,np.maximum(1-np.abs(u)**(9 if nose else 60),0)**(1/5),np.maximum(1-np.abs(u)**(14 if tail else 60),0)**(1/5)); q=t*pi-pi/2; c,s=np.maximum(np.cos(q),0),np.sin(q); h=(H-g)/2; return x+(.35*np.clip((u-.8)/.2,0,1)**2*np.clip(-s,-1,1)*-1 if nose else 0),W/2*k*c**.4,g+h*(1+(.55+.45*k)*np.sign(s)*np.abs(s)**.4)
    B=Loft(fn,-L/2,L/2); xs=L/2*np.sin(np.linspace(-pi/2,pi/2,70)); T=np.linspace(0,1,44)
    for sd in(1,-1): P=np.stack([B.P(xs,t,sd) for t in T],1); f,i,j=grid(P); nmesh('co_b',P.reshape(-1,3),f,[M[paint],M['koti_dkg']],mi=(T[j]<.40).astype(int),smooth=50,mw=F,norm=True); B.band(-L*.44,L*.47,lambda x:np.full(len(x),sd*.488),lambda x:np.full(len(x),sd*.34),M['koti_dkg'],F,'co_w',.012); tubes(F,[B.on(np.linspace(-L*.46,L*.46,40),np.full(40,sd*.535),.02)],.045,M[line],'co_l')
    if nose: B.patch(L*.483,L*.017-.02,0,.44,M['koti_dkg'],F,'co_f',.015,4.,8,48)
    d=MB(F); [d.cyl((x,s*(W/2-.12)-.13,.46),.46,.26,M['koti_rub'],28,axis=Vector((0,1,0))) or d.cyl((x,s*(W/2+.015)-.01,.46),.26,.02,M['koti_al'],24,axis=Vector((0,1,0))) for x in wheels for s in(1,-1)]; d.obj('co_k',0,True)
def wheel(F,x,yt,sd,a=0.):
    L=Matrix.Translation((x,sd*yt,.385))@Matrix.Rotation(a,4,'Z')@Matrix.Rotation(-sd*pi/2,4,'X'); w=MB(F@L)     # 로컬 +z 가 바깥
    w.lathe((0,0,0),[(.285,-.15),(.345,-.15),(.372,-.125),(.383,-.08),(.383,.03),(.372,.075),(.345,.098),(.300,.104),(.285,.095)],M['koti_rub'],72); w.lathe((0,0,0),[(.287,-.14),(.287,.090),(.279,.100),(.270,.092),(.262,.03),(.262,-.14)],M['koti_chr'],72); w.cyl((0,0,-.02),.262,.012,M['koti_dk'],48); w.cyl((0,0,.03),.062,.055,M['koti_dkg'],36); w.lathe((0,0,.086),[(.030,0),(.040,0),(.040,.003),(.030,.003)],M['koti_al'],32)
    for i in range(10):
        q=i*pi/5; ri,ro=.055,.268; p=[(ri,-.030),(ri,.030),(ro,.052),(ro,-.012)]; tw=.20; pt=lambda r_,s,z:(r_*math.cos(q+s/r_+tw*r_/.27),r_*math.sin(q+s/r_+tw*r_/.27),z); w.add([pt(r_,s,z) for r_,s in p for z in(.045 if r_==ri else .058,.078 if r_==ri else .092)],[(1,3,5,7),(0,6,4,2),(0,2,3,1),(2,4,5,3),(4,6,7,5),(6,0,1,7)],M['koti_al' if i%2==0 else 'koti_gun'])
    w.obj('car_w',.0015,True)
def chassis(F):
    """전기차 하부 차대(배터리·모터·주황 고전압선). 앞=+x"""
    b=MB(F); c=MB(F); cab=mat('koti_cab','#f07a16',.45); b.b(-1.12,1.12,-.72,.72,.24,.36,M['koti_dk']); b.b(-1.16,1.16,-.78,-.70,.22,.38,M['koti_al']); b.b(-1.16,1.16,.70,.78,.22,.38,M['koti_al'])
    for i in range(8):
        for j in range(3): x=-.98+i*.28; y=(j-1)*.45; b.b(x-.125,x+.125,y-.205,y+.205,.36,.405,M['koti_al']); b.b(x-.10,x+.10,y-.03,y+.03,.405,.412,M['koti_dk'])
    for sx in(1,-1):
        for sd in(1,-1): b.b(sx*1.14,sx*2.05,sd*.46-.045,sd*.46+.045,.30,.40,M['koti_gun']); wheel(F,sx*1.50,.84,sd); c.rod((sx*1.38,sd*.40,.36),(sx*1.46,sd*.74,.33),.026,M['koti_al'],14); c.rod((sx*1.64,sd*.40,.36),(sx*1.54,sd*.74,.33),.026,M['koti_al'],14); c.rod((sx*1.50,sd*.50,.40),(sx*1.50,sd*.60,.72),.050,M['koti_dk'],18); [c.cyl((sx*1.50,sd*.52,.44+k*.045),.072,.016,M['koti_a'] if False else cab,20) for k in range(6)]; c.rod((sx*1.50,sd*.12,.385),(sx*1.50,sd*.74,.385),.024,M['koti_chr'],14)
        b.b(sx*2.0,sx*2.10,-.55,.55,.28,.42,M['koti_al']); c.cyl((sx*1.50,-.27,.42),.17,.54,M['koti_al'],40,axis=Vector((0,1,0))); [c.cyl((sx*1.50,-.24+k*.07,.42),.182,.018,M['koti_gun'],40,axis=Vector((0,1,0))) for k in range(8)]; b.b(sx*1.72,sx*1.96,-.26,.26,.36,.56,M['koti_wh'])
        tubes(F,[spl([(sx*1.02,y,.42),(sx*1.22,y,.50),(sx*1.42,y*1.2,.62),(sx*1.74,y,.58)],.03) for y in(-.08,0,.08)],.016,cab,'ch_c',8,False)
    b.obj('ch_b',.008); c.obj('ch_r',0,True)
def car(F,paint='koti_paint'):
    """앞=+x, 바닥 z=0, 길이 4.95 m. 단면을 이어 만든 차체 + 유리 캐노피"""
    X0,X1=-2.45,2.50
    ztop=[(2.5,.60),(2.35,.70),(2.0,.79),(1.5,.89),(1.1,1.02),(.6,1.23),(0,1.385),(-.5,1.41),(-1.1,1.345),(-1.7,1.18),(-2.15,1.03),(-2.45,.95)]; zb=[(2.5,.56),(2.3,.655),(1.9,.735),(1.2,.815),(.4,.860),(-.6,.895),(-1.5,.945),(-2.1,.955),(-2.45,.905)]; wb=[(2.5,.86),(2.0,.905),(1.4,.925),(.6,.905),(-.4,.905),(-1.4,.955),(-2.0,.925),(-2.45,.83)]; zs=[(2.5,.27),(2.2,.19),(1.6,.165),(-1.6,.175),(-2.1,.24),(-2.45,.38)]
    def fn(x,t):
        x,t=np.broadcast_arrays(x,t); fr=np.clip((x-(X1-.80))/.80,0,1); rr=np.clip(((X0+.42)-x)/.42,0,1); k=np.maximum((1-fr**2.3)**(1/2.3)*(1-rr**3)**(1/3),.0); zt,b_,s=pch(ztop,x),pch(zb,x),pch(zs,x); W=pch(wb,x)*k; wm=W+.030*k; ws=wm-.075*k; zm=s+(b_-s)*.60
        a=np.clip(t/.10,0,1); y=ws*a; z=s+0*t
        q=np.clip((t-.10)/.20,0,1); m1=t>.10; y=np.where(m1,ws+(wm-ws)*np.sin(q*pi/2)-.030*k*np.sin(q*pi)**2*np.exp(-((x-.1)/1.1)**2),y); z=np.where(m1,s+(zm-s)*q,z)
        q=np.clip((t-.30)/.16,0,1); m2=t>.30; y=np.where(m2,wm-(wm-W)*(1-np.cos(q*pi/2)),y); z=np.where(m2,zm+(b_-zm)*q,z)
        sh=.055*np.clip((1.35-x)/.7,0,1)*np.clip((x+2.4)/.6,0,1); q=np.clip((t-.46)/.04,0,1); m3=t>.46; y=np.where(m3,W-sh*k*q,y); z=np.where(m3,b_+.012*q*k,z)
        q=np.clip((t-.50)/.50,0,1); m4=t>.50; c,s_=np.cos(q*pi/2),np.sin(q*pi/2); n=2.25; y=np.where(m4,(W-sh*k)*np.maximum(c,0)**(2/n),y); z=np.where(m4,b_+.012*k+(np.maximum(zt-b_,.02)-.012*k)*np.maximum(s_,0)**(2/n),z)
        nose=fr**2; x_=x-nose*.16*np.clip((z-.46)/.24,-1.4,1.2)**2; x_=x_+rr**2*.10*np.clip((z-.62)/.3,-1.2,1.2)**2; x_=x_-rr**2*.10*np.clip((z-.7)/.3,0,1); return x_,y,z
    B=Loft(fn,X0,X1); u=np.linspace(0,1,190); xs=X0+(X1-X0)*(.5-.5*np.cos(u*pi))*.55+(X1-X0)*u*.45; T=np.r_[np.linspace(0,.10,4)[:-1],np.linspace(.10,.30,12)[:-1],np.linspace(.30,.46,12)[:-1],[.46,.48],np.linspace(.50,1,30)]; ic,ir=np.argmin(abs(xs-1.12)),np.argmin(abs(xs+1.86))
    V=[];Fc=[];Mi=[];Gv=[];Gf=[]
    for sd in(1,-1):
        P=[]
        for t in T: w=np.clip((t-.50)/.5,0,1)**.8; x=xs+.36*w*np.exp(-((xs-1.12)/.50)**2)-.20*w*np.exp(-((xs+1.86)/.30)**2); P.append(B.P(np.clip(x,X0,X1),t,sd))
        P=np.stack(P,1); f,i,j=grid(P); gl=(T[j]>=.4999)&(i<ic)&(i>=ir); lowm=T[j]<.145; nose=(xs[i]>2.02)&(T[j]>=.205)&(T[j]<.335); tail=(xs[i]<-2.18)&(T[j]>=.24)&(T[j]<.40); base=len(V)
        V+=list(P.reshape(-1,3)); Fc+=[tuple(q+base) for q in f[~gl]]; Mi+=list(np.where(lowm|nose|tail,1,0)[~gl]); base=len(Gv); Gv+=list(P.reshape(-1,3)); Gf+=[tuple(q+base) for q in f[gl]]
    o=nmesh('car_b',V,Fc,[M[paint],M['koti_dkg']],mi=Mi,smooth=34,mw=F,norm=True); bm=bmesh.new(); bm.from_mesh(o.data); bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=5e-4); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(o.data); bm.free(); o.data.set_sharp_from_angle(angle=math.radians(34))
    WX=((1.50,.86),(-1.46,.875)); ct=MB(F)
    for x,_ in WX:
        for sd in(-1,1): ct.cyl((x,sd*.60 if sd>0 else -1.3,.385),.425,.70,M['koti_rub'],64,axis=Vector((0,1,0)))
    c=ct.obj('car_cut'); c.hide_render=True; md=o.modifiers.new('c','BOOLEAN'); md.object=c; md.operation='DIFFERENCE'; md.solver='EXACT'
    try: md.material_mode='TRANSFER'
    except Exception: pass
    bpy.context.view_layer.update(); me=bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); o.modifiers.clear(); o.data=me; me.set_sharp_from_angle(angle=math.radians(34)); bpy.data.objects.remove(c)
    nmesh('car_g',Gv,Gf,M['koti_can'],smooth=50,mw=F,norm=True)
    d=MB(F); k=MB(F); [wheel(F,x,yt,sd,.16 if x>0 else 0) for x,yt in WX for sd in(-1,1)]
    ln=lambda x,s,o=.002:B.on(np.asarray(x,float),np.asarray(s,float),o)
    # 등: 앞 가로등(전폭), 청록 자율주행 표시등, 뒤 적색
    xf=np.r_[np.linspace(1.80,2.38,20),2.38+.115*np.sin(np.linspace(0,pi/2,26))[1:]]; q=np.vstack([ln(xf,.625,.004),ln(xf[::-1],-.625,.004)]); tubes(F,[q],.0085,M['koti_w'],'car_f'); q=np.vstack([ln(xf[6:],.690,.003),ln(xf[6:][::-1],-.690,.003)]); tubes(F,[q],.0035,M['koti_t'],'car_f2')
    xr=np.r_[np.linspace(-1.95,-2.36,16),-2.36-.085*np.sin(np.linspace(0,pi/2,22))[1:]]; q=np.vstack([ln(xr,.575,.004),ln(xr[::-1],-.575,.004)]); tubes(F,[q],.009,M['koti_r'],'car_r')
    for sd in(-1,1):
        for i in range(5): x=2.16+i*.055; p=ln([x,x],[sd*(.655),sd*(.672+.004*i)],.004); tubes(F,[p],.012,M['koti_w'],'car_px',4)
        tubes(F,[ln(np.linspace(1.75,-1.98,90),np.full(90,sd*.532),.003)],.0045,M['koti_t'],'car_l')
        tubes(F,[ln(np.linspace(1.06,-1.84,80),np.full(80,sd*.502),.002)],.006,M['koti_chr'],'car_c',6,False)
        for x0,x1 in((1.02,.98),(-.18,-.20),(-1.18,-1.02)): n=20; tubes(F,[ln(np.linspace(x0,x1,n),sd*np.linspace(.525,.86,n),.0004)],.0028,M['koti_rub'],'car_gap',4,False)
        tubes(F,[ln(np.linspace(.99,-1.14,30),np.full(30,sd*.865),.0004)],.0026,M['koti_rub'],'car_gap',4,False)
        tubes(F,[ln(np.linspace(1.50,2.36,40),sd*np.linspace(.36,.47,40)-0*1.,.0006)],.0026,M['koti_rub'],'car_gap',4,False)
        for x in(-.02,-.40): p=ln(np.linspace(x,x-.13,8),np.full(8,sd*.585),.001); tubes(F,[p],.006,M['koti_dkg'],'car_h',6,False)
        p=ln(1.02,sd*.50,0.); d.box((p[0],p[1]+sd*.06,p[2]+.045),(.10,.13,.028),M['koti_dkg']); d.box((p[0]+.05,p[1]+sd*.10,p[2]+.045),(.012,.05,.018),M['koti_t'])    # 카메라 거울
    p=B.on(.52,0.,0.); k.lathe((p[0]-.12,0,p[2]-.012),[(.001,.10),(.05,.10),(.075,.092),(.082,.07),(.082,.03),(.10,.0)],M['koti_dkg'],48); tubes(F,[A([(p[0]-.12+.0835*math.cos(t),.0835*math.sin(t),p[2]+.045) for t in np.linspace(0,2*pi,49)])],.0045,M['koti_t'],'car_ld')    # 지붕 라이다
    # 실내: 마주 보는 네 좌석, 바닥, 대시
    d.b(-1.75,1.15,-.80,.80,.30,.40,M['koti_dk']); d.b(.82,1.18,-.74,.74,.55,.80,M['koti_seat2']); d.b(.80,.83,-.60,.60,.70,.90,M['koti_wdim'])
    for x,a in((.02,0),(-1.10,0)):
        for y in(-.38,.38): d.box((x+.10,y,.56),(.50,.50,.16),M['koti_seat']); d.box((x-.17,y,.86),(.14,.50,.56),M['koti_seat'],0,(-.22,'Y')); d.box((x-.26,y,1.17),(.09,.26,.15),M['koti_seat'],0,(-.22,'Y')); d.box((x+.1,y,.44),(.36,.36,.10),M['koti_dk'])
    d.obj('car_i',.02); k.obj('car_k',0,True); return B
def walker(p):
    """걷는 사람의 관절 자세(걸은 거리로 정해져 발이 미끄러지지 않는다). 앞=+x, 되돌림: 부위 → 행렬"""
    T=Matrix.Translation; Y=lambda a:Matrix.Rotation(-a,4,'Y'); sn=lambda p:.5-.5*math.cos(pi*p); out={}; A_,B_=.43,.42; h=.892+.014*math.cos(4*pi*(p-.275)); W=T((0,0,h)); out['torso']=W@Y(-.03); out['head']=W@Y(-.03)@T((.012,0,.58))
    for s,q in((1,p%1),(-1,(p+.5)%1)):
        if q<.55: u=max(0.,(q-.38)/.17); fx,z,f=.275-q,.05*u*u,-.55*u*u+.25*max(0.,1-q/.10)**2
        else: u=(q-.55)/.45; fx,z,f=-.275+.55*sn(u),.05*(1-u)+.085*math.sin(pi*u),-.55+.80*sn(u)
        dz=h-.08-z; D=min(math.hypot(fx,dz),A_+B_-.001); a=math.atan2(fx,dz)+math.acos((A_*A_+D*D-B_*B_)/(2*A_*D)); kx,kz=A_*math.sin(a),A_*math.cos(a); b=math.atan2(fx-kx,dz-kz); K=W@T((0,s*.088,0))
        out[f'thigh{s}']=K@Y(a); out[f'shin{s}']=K@T((kx,0,-kz))@Y(b); out[f'foot{s}']=K@T((fx,0,-dz))@Y(f); c=-math.cos(2*pi*q); a=.36*c; b=a+.20+.10*c; S=W@Y(-.03)@T((0,s*.205,.495))@Matrix.Rotation(s*.07,4,'X'); out[f'arm{s}']=S@Y(a); out[f'fore{s}']=S@Y(a)@T((0,0,-.285))@Y(b-a)
    return out
def yieldto(R,c,hd,C,O):
    """동작(10초): 차가 앞으로 천천히 나아간다 → 횡단보도에 빛으로 된 보행자가 나타나 건넌다 → 차가 멈춰 기다렸다가 제자리로 돌아온다"""
    go=lambda x:.90*kf(x,(.6,0.),(3.0,1.),(6.8,1.),(9.3,0.)); st=lambda x:.16*kf(x,(.1,1.),(.75,0.),(9.25,0.),(9.9,1.)); W=[o for o in O if o.name.startswith('car_w')]; ride([o for o in O if o not in W],1,C,lambda x:Matrix.Translation((go(x),0,0)))
    for o,(ax,ay,a0) in zip(W,[(ax,s*yt,a0) for ax,yt,a0 in((1.50,.86,.16),(-1.46,.875,0)) for s in(-1,1)]): J=Matrix.Translation((ax,ay,.385)); K=Matrix.Rotation(-a0,4,'Z')@J.inverted(); ride([o],1,C,lambda x,J=J,K=K,a0=a0:Matrix.Translation((go(x),0,0))@J@Matrix.Rotation(st(x) if a0 else 0,4,'Z')@Matrix.Rotation(go(x)/.383,4,'Y')@K)
    G=R.F@Matrix.Translation((*c,0))@Matrix.Rotation(hd,4,'Z'); XC=4.42; v=[];f=[];o_=[]                                        # 횡단보도: 보행자 쪽부터 차례로 켜진다
    for i in range(5): y=1.60-i*.80; v+=[(XC-.66,y-.20,.027),(XC+.66,y-.20,.027),(XC+.66,y+.20,.027),(XC-.66,y+.20,.027)]; f.append(tuple(range(4*i,4*i+4))); o_+=[i]*4
    V=shown('koti_zebra','#c4ebff',2.3,1.); soft(attr(nmesh('k2zeb',v,f,M['koti_zebra'],mw=G,glow=True),'ord',o_)); Q=shown('koti_ped','#6df0e4',3.6); D={}; e=lambda z,cx,rx,ry:A([(cx+rx*math.cos(t),ry*math.sin(t),z) for t in np.linspace(0,2*pi,31)])
    def part(k,L): D[k]=attr(tubes(Matrix(),[e(*q) for q in L],.0040,M['koti_ped'],'k2ped_'+k,5,True),'ord',np.zeros(len(L)*31*5)); D[k].matrix_world=G; soft(D[k])
    lp=lambda P,z:[float(np.interp(z,[q[0] for q in P],[q[j] for q in P])) for j in(1,2,3)]; col_=lambda P,n:[(z,*lp(P,z)) for z in np.linspace(P[0][0],P[-1][0],n)]; dn=lambda l,r0,r1,n:[(-l*(i+.5)/n,0,r0+(r1-r0)*(i+.5)/n,(r0+(r1-r0)*(i+.5)/n)*.94) for i in range(n)]
    part('torso',col_([(-.05,0,.075,.115),(.02,0,.108,.162),(.12,0,.100,.150),(.23,0,.088,.130),(.37,.006,.108,.156),(.46,.004,.104,.180),(.52,0,.080,.168),(.55,0,.055,.085),(.59,.004,.050,.054)],20)); part('head',[(.135+.118*math.sin(a),.012,.094*math.cos(a),.074*math.cos(a)) for a in np.linspace(-1.25,1.30,9)])
    for s in(1,-1): part(f'arm{s}',dn(.285,.046,.037,9)); part(f'fore{s}',dn(.25,.036,.026,8)+[(-.27-.032*i,.004,q,.017) for i,q in enumerate((.034,.040,.036,.022))]); part(f'thigh{s}',dn(.43,.086,.058,13)); part(f'shin{s}',dn(.42,.057,.036,13)); part(f'foot{s}',[(-.020,.030,.075,.040),(-.046,.050,.115,.044),(-.070,.055,.128,.047)])
    t0,Y0,sp=1.5,2.05,.65; see=lambda x:kf(x,(t0,0.),(t0+.8,1.),(5.8,1.),(6.6,0.)); pose=lambda x:walker((x-t0)*sp-.15)
    for k,o in D.items(): mv(o,1,lambda x,k=k:Matrix.Translation((XC,Y0-(x-t0)*sp,.024))@Matrix.Rotation(-pi/2,4,'Z')@pose(x)[k] if t0<x<6.6 else SZ(0))
    def f_(x): V[0].default_value=kf(x,(1.2,-1.),(2.8,6.)); V[1].default_value=kf(x,(5.8,-2.),(7.2,5.)); V[2].default_value=.78; Q[0].default_value=9.; Q[2].default_value=see(x)
    clock(1,f_)
def room2(R):
    F=R.F; b=R.mb(); s=R.mb(); cx,cy,rad=28.2,5.9,5.15; a0,a1=math.radians(-158),math.radians(25); n=110; z0,z1=.28,3.28
    # 휘어진 LED: 안쪽 면에 파노라마(보는 사람 기준 왼쪽 → 오른쪽)
    ph=np.linspace(a1,a0,n); k='led_koti_drive'
    if k not in M: m=mat(k,'#050505',.3); N,p=nt(m); t=N.n('ShaderNodeTexImage',Vector=N.n('ShaderNodeUVMap').outputs[0]); t.image=bpy.data.images.load(I.TX+'koti_drive.jpg',check_existing=True); N.t.links.new(t.outputs[0],p.inputs['Emission Color']); p.inputs['Emission Strength'].default_value=2.9
    c,s_=np.cos(ph),np.sin(ph); v=[(cx+rad*c[i],cy+rad*s_[i],z) for z in(z0,z1) for i in range(n)]; f=[(i,i+1,n+i+1,n+i) for i in range(n-1)]; uv=[q for i in range(n-1) for q in(i/(n-1),0,(i+1)/(n-1),0,(i+1)/(n-1),1,i/(n-1),1)]; nmesh('led_arc',v,f,M[k],uv,smooth=60,mw=F,glow=True)
    for i in range(n-1):
        q=[(cx+(rad+o)*math.cos(ph[j]),cy+(rad+o)*math.sin(ph[j])) for j,o in((i,.02),(i+1,.02),(i+1,.16),(i,.16))]; b.prism(q,.02,3.36,M['koti_dk'])
    for z,m in((z0-.03,'koti_dk'),(z1+.03,'koti_dk')): tubes(F,[A([(cx+(rad-.03)*math.cos(t),cy+(rad-.03)*math.sin(t),z) for t in ph])],.035,M[m],'k2fr',8,False)
    tubes(F,[A([(cx+(rad-.05)*math.cos(t),cy+(rad-.05)*math.sin(t),.05) for t in ph])],.012,M['koti_t'],'k2ft')
    # 회전대 + 차
    px,py,hd=27.3,6.75,math.radians(166); s.cyl((px,py,.02),2.95,.075,M['koti_dkg'],128); s.lathe((px,py,.02),[(2.95,.02),(2.975,.02),(2.975,.06),(2.95,.06)],M['koti_al'],128); s.lathe((px,py,.095),[(2.86,0),(2.90,0),(2.90,.003),(2.86,.003)],M['koti_w'],128); C=F@Matrix.Translation((px,py,.097))@Matrix.Rotation(hd,4,'Z'); yieldto(R,(px,py),hd,C,made(car,C))
    # 바닥 라이다 고리와 차선: 화면 속 길이 바닥으로 이어져 나온다
    rr=R_(4); rings=[]
    for i,q in enumerate(np.geomspace(3.35,7.6,9)):
        t=0
        while t<2*pi:
            l=rr.uniform(.25,1.3); p=[(px+q*math.cos(u),py+q*math.sin(u),.0215) for u in np.linspace(t,t+l,max(4,int(l*q/.08)))]; t+=l+rr.uniform(.03,.25); o=[z for z in p if 18.3<z[0]<35.7 and .6<z[1]<11.4 and math.hypot(z[0]-cx,z[1]-cy)<rad-.12 or (18.3<z[0]<24 and .6<z[1]<11.4 and z[1]>5)]
            if len(o)>4: rings.append(A(o))
    tubes(F,rings,.007,M['koti_scan'],'k2ring',4,True,.4)
    vd=math.radians(-66.5); far=(cx+(rad-.1)*math.cos(vd),cy+(rad-.1)*math.sin(vd)); mid=spl([(far[0],far[1],.0225),(29.0,3.4,.0225),(27.6,6.2,.0225),(24.6,8.6,.0225),(21.2,10.2,.0225),(18.2,11.2,.0225)],.08)
    tubes(F,[off(mid,o) for o in(-1.75,1.75)],.016,M['koti_wdim'],'k2lane',4,True,.3); tubes(F,[off(mid,0)[i:i+9] for i in range(0,len(mid)-9,18)],.018,M['koti_a'],'k2dash',4,True,.3)
    # 천장: 흰 격자 + 차 위의 이중 빛고리
    g=R.mb(); [g.b(18.1,35.9,y-.02,y+.02,3.38,3.50,M['r_wht']) for y in np.arange(.8,11.2,1.15)]; [g.b(x-.02,x+.02,.3,11.3,3.38,3.50,M['r_wht']) for x in np.arange(18.7,35.9,1.15)]; R.out(g,'k2grid',.003)
    for q,z,m,w in((2.35,3.02,'koti_w',.055),(3.05,3.12,'koti_t',.022)): e=np.linspace(0,2*pi,121); s.lathe((px,py,z),[(q-w/2-.012,.055),(q-w/2-.012,-.002),(q+w/2+.012,-.002),(q+w/2+.012,.055),(q-w/2-.012,.055)],M['koti_dk'],120); s_g=R.mb(); s_g.lathe((px,py,z-.004),[(q-w/2,0),(q+w/2,0),(q+w/2,.004),(q-w/2,.004),(q-w/2,0)],M[m],120); R.out(s_g,'k2halo',0,True,glow=True); [s.rod((px+q*math.cos(t),py+q*math.sin(t),z+.05),(px+q*math.cos(t),py+q*math.sin(t),3.5),.004,M['r_alu'],6) for t in np.arange(0,6.2,pi/3)]
    for i in range(8): t=i*pi/4; R.glow(px+2.35*math.cos(t),py+2.35*math.sin(t),2.99,1.5,.10,26,(.92,.97,1),t+pi/2)
    for p,e in(((22.6,10.4,3.3),85),((24.4,11.0,3.3),60),((21.4,7.6,3.3),55)): R.spot(p,(px-.9,py+.2,.7),e,30,(1,.96,.90))
    bars(R,[(19.0+i*2.3,y,19.0+i*2.3+1.6,y,3.36) for i in range(3) for y in(8.85,)]+[(33.4,y,35.6,y,3.36) for y in(3.1,5.4,7.7,10.0)],'koti_w',.035,'k2bar')
    # 방 끝 벽: 세로 핀 + 실험차 부품 선반
    b.b(35.75,35.9,.5,11.2,.02,3.56,M['koti_grph']); [b.b(35.66,35.76,y-.02,y+.02,.1,3.5,M['koti_dk']) for y in np.arange(.6,11.2,.14)]; b.b(35.56,35.66,8.95,10.95,.10,3.48,M['koti_dkg']); chassis(F@Matrix(((0,0,-1,35.66),(0,1,0,9.95),(1,0,0,1.79),(0,0,0,1)))@Matrix.Scale(.74,4)); tubes(F,[A([(35.54,y,z) for y,z in((8.95,.12),(8.95,3.46),(10.95,3.46),(10.95,.12),(8.95,.12))])],.012,M['koti_a'],'k2wl'); R.spot((33.6,11.0,3.3),(35.5,9.95,1.7),70,46,(1,.95,.88)); R.spot((33.8,8.7,3.3),(35.5,9.95,1.6),45,46,(1,.95,.88))
    pass
    # 왼쪽: 연구석 + 감지기 시험대
    b.b(18.3,35.7,YW-.10,YW-.01,.1,3.55,M['koti_mc']); slats(b,18.4,24.2,YW-.10,.1,3.5,'r_wal'); wallscr(R,b,29.9,YW,'koti_hdmap'); lanes(R,b,18.13)
    for i in range(4): kdesk(R,20.2+i*2.25,17.0,0,30+i)
    b.b(29.4,34.8,17.6,18.5,.84,.90,M['koti_wh']); [b.b(x,x+1.7,17.7,18.4,.06,.84,M['koti_grph']) for x in(29.5,31.25,33.0)]
    for i in range(6):
        x=29.9+i*.86; s.cyl((x,18.05,.90),.09,.03,M['koti_dk'],32); s.lathe((x,18.05,.93),[(.055,0),(.062,.01),(.062,.05),(.066,.055),(.066,.10),(.058,.115),(.001,.118)],M['koti_dkg' if i%2 else 'koti_al'],40); tubes(F,[A([(x+.0665*math.cos(t),18.05+.0665*math.sin(t),1.005) for t in np.linspace(0,2*pi,33)])],.003,M['koti_t'],'k2sn',4)
    kplant(R,34.9,16.0,1.05,2); kplant(R,24.9,18.7,1.05,4); bars(R,[(18.8+i*3.4,y,18.8+i*3.4+2.8,y,3.28) for i in range(5) for y in(16.0,18.2)],'koti_ww',.05,'k2bl'); [R.light(20.2+i*3.4,17.1,3.2,2.8,1.6,90) for i in range(5)]
    R.out(b,'k2',.003); R.out(s,'k2s',0,True)
# ------------------------------------------------ 고속열차, 도심항공기, 물류
def wheelset(R,x,y,yaw):
    """고속열차 윤축(차축·바퀴·제동 원판) 실물 전시"""
    b=R.mb(); g=R.mb(); g.fr=Matrix.Translation((x,y,0))@Matrix.Rotation(yaw,4,'Z'); g.b(-.72,.72,-1.25,1.25,.02,.30,M['koti_wh']); g.b(-.66,.66,-1.19,1.19,.02,.05,M['koti_dk']); q=[(-.735,-1.265,.06),(.735,-1.265,.06),(.735,1.265,.06),(-.735,1.265,.06),(-.735,-1.265,.06)]; tubes(R.F@g.fr,[A(q)],.009,M['koti_t'],'wsl'); R.out(g,'ws_b',.01)
    w=MB(R.F@Matrix.Translation((x,y,.30+.05+.46))@Matrix.Rotation(yaw,4,'Z')@Matrix.Rotation(pi/2,4,'X')); st=M['koti_steel']
    w.lathe((0,0,0),[(.001,-1.08),(.065,-1.08),(.065,-.86),(.095,-.84),(.095,-.62),(.082,-.58),(.082,.58),(.095,.62),(.095,.84),(.065,.86),(.065,1.08),(.001,1.08)],st,64)
    for s in(-1,1):
        w.lathe((0,0,s*.72),[(.095,-s*.09),(.14,-s*.08),(.18,-s*.02),(.36,s*.012),(.39,-s*.055)],M['koti_grey'],96); w.lathe((0,0,s*.72),[(.39,-s*.055),(.485,-s*.075),(.490,-s*.060),(.462,-s*.040),(.455,s*.065),(.445,s*.070),(.39,s*.066)],M['koti_tread'],96); w.lathe((0,0,s*.72),[(.39,s*.066),(.365,s*.035),(.18,s*.012),(.14,s*.09),(.095,s*.09)],M['koti_grey'],96); w.lathe((0,0,s*.72),[(.383,s*.0665),(.390,s*.0675),(.397,s*.0675)],M['koti_a'],96)
    for z in(-.30,0.,.30): w.lathe((0,0,z),[(.10,-.02),(.16,-.02),(.16,-.055),(.33,-.055),(.33,-.030),(.18,-.030),(.18,.030),(.33,.030),(.33,.055),(.16,.055),(.16,.02),(.10,.02)],M['koti_al'],72); [w.b(.165*math.cos(t)-.006,.165*math.cos(t)+.006,.165*math.sin(t)-.006,.165*math.sin(t)+.006,z-.03,z+.03,st) for t in np.arange(0,6.2,.5)]
    w.obj('ws_w',0,True); c=R.mb(); c.fr=g.fr; [c.b(-.22,.22,s*.72-.07,s*.72+.07,.30,.375,M['koti_dk']) for s in(-1,1)]; R.out(c,'ws_c',.01)
def wallscr(R,b,x,YW,img,w=8.8,z=2.10):
    """왼쪽 벽 가로로 긴 화면(4:1)과 둘레 빛"""
    h=w/4; b.b(x-w/2-.05,x+w/2+.05,YW-.17,YW-.10,z-h/2-.05,z+h/2+.05,M['koti_dk']); I.scr(R.F,(x,YW-.205,z),w,h,img,pi,e=1.5,frame_=False); [tubes(R.F,[A([(x-w/2-.02,YW-.115,q),(x+w/2+.02,YW-.115,q)])],.010,M[m],'wsc') for q,m in((z-h/2-.075,'koti_t'),(z+h/2+.075,'koti_a'))]
def lanes(R,b,x):
    """방 입구 쪽 칸막이 뒷면: 속도선 벽"""
    r=random.Random(int(x)); b.b(x-.02,x+.05,.75,10.95,.12,3.5,M['koti_grph']); g={}
    for i in range(15): z=.42+i*.20; y0=r.uniform(1.,5.); g.setdefault(('koti_ft','koti_fa','koti_wdim')[i%3 if i%5 else 0],[]).append(A([(x+.062,y,z) for y in np.linspace(y0,min(10.7,y0+r.uniform(3.,7.)),30)]))
    [tubes(R.F,p,.008,M[m],'lane',4) for m,p in g.items()]
def subway(R):
    """끝벽의 빛 노선도(가상의 노선)"""
    F=R.F; X_=53.80; b=R.mb(); b.b(53.86,53.90,11.25,19.45,.02,3.56,M['koti_dk']); g=R.mb(); L=[('koti_ft',[(11.4,.75),(13.0,.75),(14.2,1.95),(16.2,1.95),(17.3,3.05),(19.3,3.05)]),('koti_fa',[(11.4,2.75),(12.6,2.75),(14.6,.75),(17.0,.75),(18.0,1.75),(19.3,1.75)]),('koti_fw',[(11.4,1.75),(13.6,1.75),(14.8,2.95),(16.4,2.95),(18.4,.95),(19.3,.95)]),('koti_ft',[(12.2,.3),(12.2,2.1),(13.2,3.1),(13.2,3.4)]),('koti_fa',[(16.7,.3),(16.7,3.4)])]
    for m,p in L:
        q=[]
        for i,c in enumerate(p):                           # 모서리를 둥글게
            c=A(c); 
            if 0<i<len(p)-1: a,d=A(p[i-1]),A(p[i+1]); u,w=(a-c)/np.linalg.norm(a-c),(d-c)/np.linalg.norm(d-c); q+=[(c+u*.22*(1-t)**2+w*.22*t**2) for t in np.linspace(0,1,8)]
            else: q.append(c)
        q=A(q); s_=np.r_[0,np.cumsum(np.linalg.norm(np.diff(q,axis=0),axis=1))]; n=int(s_[-1]/.04); u=np.linspace(0,s_[-1],n); P=np.stack([np.full(n,X_),np.interp(u,s_,q[:,0]),np.interp(u,s_,q[:,1])],-1); tubes(F,[P],.017,M[m],'swl')
        for t in np.arange(.5,s_[-1],.82): k=min(n-1,int(t/s_[-1]*n)); g.cyl((X_-.03,P[k][1],P[k][2]),.042,.05,M['koti_wdim'],20,axis=Vector((1,0,0))); b.cyl((X_-.026,P[k][1],P[k][2]),.056,.045,M['koti_dkg'],20,axis=Vector((1,0,0)))
    R.out(b,'swb',0); R.out(g,'swd',0,glow=True)
def train(R,xn,yc,xe,W=1.25,H=2.72):
    """앞머리가 -x(입구)를 향하고 몸체가 벽 속으로 들어간다. 로컬 x: 앞=0 → 뒤"""
    F=R.F@Matrix(((1,0,0,xn),(0,1,0,yc),(0,0,1,.20),(0,0,0,1))); Lb=xe-xn; zt=[(0,.92),(.25,1.09),(.8,1.30),(1.5,1.56),(2.2,1.94),(2.9,2.33),(3.6,2.58),(4.5,2.70),(5.4,H),(20,H)]; zb=[(0,.42),(.4,.30),(1.2,.22),(20,.22)]
    def fn(x,t):
        x,t=np.broadcast_arrays(x,t); k=np.clip((4.3-x)/4.3,0,1); w=W*np.maximum(1-k**2.5,0)**(1/2.1); e=np.clip((.5-x)/.5,0,1); w=np.maximum(w,0); a,b_=pch(zt,x),pch(zb,x); zc=b_+(a-b_)*.40; q=t*pi-pi/2; n=2.0+1.15*np.clip((x-.3)/3.6,0,1); c,s=np.maximum(np.cos(q),0),np.sin(q); hs=np.where(s>0,a-zc,zc-b_); nb=np.where(s>0,n,5.); y=w*c**(2/nb); z=zc+hs*np.sign(s)*np.abs(s)**(2/nb); xo=x+.22*e**2*np.clip((z-.66)/.3,-1,1)**2; return xo,y,z
    B=Loft(fn,0,Lb); xs=Lb*np.r_[np.linspace(0,1,130)**2.2*.45,np.linspace(.45,1,24)[1:]]; T=np.linspace(0,1,64); jl=np.argmin(abs(T-.30))
    for sd in(1,-1): P=np.stack([B.P(xs,t,sd) for t in T],1); f,i,j=grid(P); nmesh('tr_b',P.reshape(-1,3),f,[M['koti_pearl'],M['koti_gun']],mi=np.where(j<jl,1,0),smooth=50,mw=F,norm=True)
    def ws(x,sn,u,w): return x+.42*np.abs(w)**1.7*1.0-.0,sn
    B.patch(2.18,.70,0,.200,M['koti_dkg'],F,'tr_ws',.006,3.4,18,90,ws)                                                                          # 앞유리
    B.patch(.62,.26,0,.17,M['koti_gun'],F,'tr_cp',.003,3.,12,60); one=lambda c:(lambda x:np.full(len(x),float(c)))
    for sd in(1,-1):
        g=lambda x:sd*(.405-.10*np.clip((4.4-x)/1.4,0,1)**1.4); h=lambda x:sd*(.405-.10*np.clip((4.4-x)/1.4,0,1)**1.4+.145*np.clip((x-3.0)/1.1,0,1)**.7); B.band(3.0,Lb,g,h,M['koti_dkg'],F,'tr_wb',.004,120)            # 검은 창 띠
        for i in range(int((Lb-4.9)/1.05)): x=4.9+i*1.05; B.patch(x+.42,.40,sd*.478,.046,M['koti_wina'],F,'tr_w',.008,5.,6,40,glow=True)
        x=np.linspace(.30,Lb,150); tubes(F,[B.on(x,sd*(.585+.05*np.exp(-x/1.4)),.004)],.011,M['koti_ft'],'tr_l1'); tubes(F,[B.on(x[14:],sd*np.full(136,.632),.004)],.0065,M['koti_fa'],'tr_l2')
        B.band(.55,1.55,lambda x:sd*(.330-.035*(x-.55)),lambda x:sd*(.330-.035*(x-.55)+.055*np.clip((x-.55)/.25,0,1)*np.clip((1.55-x)/.55+.12,0,1)),M['koti_dkg'],F,'tr_hb',.004,50); q=np.linspace(.70,1.40,20); tubes(F,[B.on(q,sd*(.330-.035*(q-.55)+.013),.010)],.014,M['koti_w'],'tr_h'); tubes(F,[B.on(q[:12],sd*(.330-.035*(q[:12]-.55)+.034),.009)],.007,M['koti_a'],'tr_h2')
        for x in(4.55,): x_=np.r_[np.full(20,x)]; tubes(F,[B.on(x_,sd*np.linspace(.30,.70,20),.006)],.004,M['koti_rub'],'tr_d',4,False)
        for x in np.arange(6.2,Lb,2.6): tubes(F,[B.on(np.full(26,x),sd*np.linspace(.0,.74,26),.001)],.0035,M['koti_rub'],'tr_d',4,False)
    b=R.mb(); x1=xe; b.b(xn-1.6,x1,yc-1.32,yc+1.32,.02,.09,M['koti_grph'])                                                                      # 슬래브 궤도
    for s in(-.72,.72): b.b(xn-1.5,x1,yc+s-.035,yc+s+.035,.12,.20,M['koti_chr']); b.b(xn-1.5,x1,yc+s-.07,yc+s+.07,.09,.12,M['koti_al'])
    for x in np.arange(xn-1.35,x1,.62): b.b(x-.11,x+.11,yc-1.12,yc+1.12,.085,.115,M['koti_blk'])
    for x in np.arange(xn+1.3,x1,1.9):
        for s in(-.72,.72): b.cyl((x,yc+s-.05,.52),.32,.10,M['koti_al'],40,axis=Vector((0,1,0))); 
        b.b(x-.5,x+.5,yc-.62,yc+.62,.42,.62,M['koti_dk'])
    R.out(b,'tr_t',.004); tubes(R.F,[A([(x,yc+s*1.30,.10) for x in np.linspace(xn-1.6,x1,40)]) for s in(-1,1)],.012,M['koti_ft'],'tr_tl')
    return B
def evtol(R,x,y,z,yaw,s=1.):
    """매달린 도심항공 기체(축소 전시 모형): 물방울 동체 + 높은 날개 + 회전날개 6"""
    F=R.F@Matrix.Translation((x,y,z))@Matrix.Rotation(yaw,4,'Z')@Matrix.Rotation(-.04,4,'Y')@Matrix.Scale(s,4)
    zt=[(-1.9,.22),(-1.2,.33),(-.4,.46),(.3,.52),(.9,.40),(1.25,.20),(1.45,-.04)]; zb=[(-1.9,.12),(-1.2,-.10),(-.4,-.36),(.3,-.42),(.9,-.36),(1.25,-.24),(1.45,-.06)]; wd=[(-1.9,.04),(-1.2,.17),(-.4,.42),(.3,.50),(.9,.40),(1.25,.24),(1.45,.02)]
    def fn(x,t): x,t=np.broadcast_arrays(x,t); a,b_,w=pch(zt,x),pch(zb,x),pch(wd,x); q=t*pi-pi/2; c,s_=np.maximum(np.cos(q),0),np.sin(q); zc=(a+b_)/2; return x,w*c**.9,zc+(a-b_)/2*np.sign(s_)*np.abs(s_)**.95
    B=Loft(fn,-1.9,1.45); xs=-1.9+3.35*(.5-.5*np.cos(np.linspace(0,pi,90))); T=np.linspace(0,1,40)
    for sd in(1,-1): P=np.stack([B.P(xs,t,sd) for t in T],1); f,i,j=grid(P); nmesh('ev_b',P.reshape(-1,3),f,[M['koti_pearl'],M['koti_gun']],mi=np.where(T[j]<.16,1,0),smooth=50,mw=F,norm=True)
    B.patch(.83,.50,0,.40,M['koti_dkg'],F,'ev_c',.004,2.6,18,90,lambda x,q,u,w:(x-.22*np.abs(w)**2,q))
    for sd in(1,-1): B.patch(-.02,.26,sd*.40,.115,M['koti_dkg'],F,'ev_w',.004,3.2,10,60); tubes(F,[B.on(np.linspace(1.36,-1.7,60),np.full(60,sd*.60),.004)],.006,M['koti_t'],'ev_l')
    def foil(p0,p1,c0,c1,th=.13,n=26,m='koti_pearl',up=(0,0,1)):
        u=np.linspace(0,1,n//2+1); y_=5*th*(.2969*np.sqrt(u)-.126*u-.3516*u*u+.2843*u**3-.1036*u**4); S=np.r_[np.stack([u,y_],-1),np.stack([u[::-1],-y_[::-1]*.7],-1)[1:-1]]; p0,p1=A(p0,float),A(p1,float); up=A(up,float); P=[]
        for k in np.linspace(0,1,14): p=p0+(p1-p0)*k; c=c0+(c1-c0)*k; c*=(1-max(0,(k-.86)/.14)**2*.45); P.append(np.stack([p[0]+c*(.35-S[:,0]),p[1]+S[:,1]*c*up[1],p[2]+S[:,1]*c*up[2]],-1))
        P=np.stack(P,0); P=np.concatenate([P,P[:,:1]],1); f,_,_=grid(P); k=P.shape[1]; f=[tuple(q) for q in f]+[tuple(range((len(P)-1)*k,len(P)*k-1))]; nmesh('ev_f',P.reshape(-1,3),f,M[m],smooth=40,mw=F,norm=True)
    for sd in(1,-1):
        foil((-.10,0,.50),(-.22,sd*2.95,.60),.62,.36); foil((-1.72,0,.24),(-1.98,sd*1.05,.72),.46,.28,.10,26,'koti_pearl',(0,-sd*.42,.9)); tubes(F,[A([(-.22+.13-.0*t,sd*(.5+2.4*t),.502+.10*(.5+2.4*t)/2.95+.018) for t in np.linspace(0,1,12)])],.005,M['koti_t'],'ev_wl')
    PR=[]; rot=[(.30,sd*y_,.50+.10*y_/2.95) for y_ in(1.18,2.62) for sd in(1,-1)]+[(-1.92,sd*1.05,.72) for sd in(1,-1)]
    for i,(px,py,pz) in enumerate(rot):
        g=MB(F); L=.62 if i<4 else .30; g.lathe((0,0,0),[(0,0)]*2,M['koti_wh'],3) if False else None
        prof=[(.001,.32),(.035,.30),(.065,.22),(.082,.08),(.080,-.10),(.060,-.24),(.022,-.36),(.001,-.38)]; g.lathe((px,py,pz+.10),prof,M['koti_pearl'],32); g.rod((px-.34,py,pz+.02),(px,py,pz+.02),.045,M['koti_pearl'],16); g.sph((px,py,pz-.29),.020,M['koti_a'],8); g.obj('ev_n',.0,True)
        h=MB(); h.lathe((0,0,0),[(.001,.09),(.030,.075),(.050,.03),(.052,0),(.001,-.01)],M['koti_gun'],24); RR=.60 if i<4 else .52
        for k in range(5):
            a=k*2*pi/5; ca,sa=math.cos(a),math.sin(a); v=[]; n=10
            for j in range(n+1): r_=.045+(RR-.045)*j/n; c=.105*(math.sin(min(1,j/n*1.3+.12)*pi*.62)**.8)*(1-.55*(j/n)**3); tw=.55*(1-j/n)+.12; [v.append((ca*r_-sa*q*c*math.cos(tw),sa*r_+ca*q*c*math.cos(tw),.018-q*c*math.sin(tw)+e)) for q,e in((-.45,0),(0,.007),(.55,0),(0,-.005))]
            f=[(j*4+q,j*4+(q+1)%4,(j+1)*4+(q+1)%4,(j+1)*4+q) for j in range(n) for q in range(4)]+[(n*4,n*4+1,n*4+2,n*4+3)]; h.add(v,f,M['koti_al'])
        o=h.obj('ev_p',0,True); o.matrix_world=F@Matrix.Translation((px,py,pz+.42)); PR.append((o,1 if i%2 else -1,i*.7+5*2.2*(1 if i%2 else -1)))
    g=MB(F); [g.rod((-.1,sd*.24,-.38),(-.1,sd*.50,-.62),.018,M['koti_al'],10) or g.rod((-.75,sd*.50,-.64),(.62,sd*.50,-.60),.022,M['koti_al'],12) or g.rod((.35,sd*.24,-.38),(.35,sd*.50,-.61),.018,M['koti_al'],10) for sd in(1,-1)]; g.obj('ev_s',0,True); WR=[]
    for p in((.35,.2,.5),(.35,-.2,.5),(-1.3,0,.32)): c=R.F.inverted()@(F@Vector(p)); L=3.58-c.z; h=MB(); h.cyl((0,0,-1),.005,1.,M['r_alu'],8); o=h.obj('ev_h'); o.matrix_world=R.F@Matrix.Translation((c.x,c.y,3.58))@Matrix.Diagonal((1,1,L,1)); WR.append((o,L))      # 천장 권양기에서 풀리는 줄
    return PR,WR
def rack(R,x0,x1,y0,y1,b):
    """상자형 자동창고: 알루미늄 격자, 색상 상자, 상자를 꺼내는 승강기"""
    r=R_(21); ny=int((y1-y0)/.62); dy=(y1-y0)/ny; zs=np.arange(.16,2.95,.40)
    for i in range(ny+1): y=y0+i*dy; [b.b(x-.02,x+.02,y-.02,y+.02,.02,3.10,M['koti_al']) for x in(x0,x1)]
    for z in zs: [b.b(x-.018,x+.018,y0,y1,z-.03,z,M['koti_al']) for x in(x0,x1)]; [b.b(x0,x1,y0+i*dy-.012,y0+i*dy+.012,z-.03,z,M['koti_al']) for i in range(ny+1)]
    b.b(x1+.02,x1+.05,y0,y1,.02,3.10,M['koti_grph'])
    for z in zs[:-1]:
        for i in range(ny):
            if r.random()<.10: continue
            y=y0+(i+.5)*dy; m=M[f'koti_tote{r.choices([0,1,2,3],[6,2,1,4])[0]}']; w,h=dy*.40,r.choice([.26,.26,.32]); xa=x0+r.uniform(.0,.05); q=[(-w,xa),(w,xa)]; b.b(xa,x1-.05,y-w,y+w,z+.002,z+h,m); b.b(xa-.008,x1-.04,y-w-.012,y+w+.012,z+h-.035,z+h,m); b.b(xa-.012,xa,y-.07,y+.07,z+h*.45,z+h*.68,M['koti_wh'])
    tubes(R.F,[A([(x0-.03,y0+i*dy,z) for z in(.1,3.05)]) for i in range(0,ny+1,2)],.007,M['koti_t'],'k3rk'); tubes(R.F,[A([(x0-.02,y0,z),(x0-.02,y1,z)]) for z in(3.12,)],.012,M['koti_w'],'k3rt')
    g=MB(); g.b(-.10,.10,-.06,.06,.06,3.06,M['koti_dk']); g.b(-.14,.14,-.26,.26,.02,.12,M['koti_dk']); g.b(-.30,.12,-.30,.30,1.28,1.34,M['koti_wh']); g.b(-.28,.10,-.24,.24,1.34,1.62,M['koti_tote2']); g.b(-.115,-.10,-.02,.02,.2,2.9,M['koti_a']); o=g.obj('k3lift',.006); o.matrix_world=R.F@Matrix.Translation((x0-.28,(y0+y1)/2,0)); o.matrix_world=o.matrix_world@Matrix.Translation((0,1.5*math.sin(2.15),0))
def tote(g,x,y,z,w,d,h,m):
    """운반 상자: 테두리, 손잡이 홈, 이름표"""
    k=M['koti_dk']; g.box((x,y,z+h/2),(w-.03,d-.03,h),m); g.box((x,y,z+h-.02),(w,d,.035),m); g.box((x,y,z+.02),(w-.01,d-.01,.03),m); [g.box((x+s*(w/2-.014),y,z+h*.72),(.006,.11,.030),k) for s in(-1,1)]; [g.box((x,y+s*(d/2-.014),z+h*.72),(.11,.006,.030),k) for s in(-1,1)]; [g.box((x+s*(w/2-.0135),y+.09,z+h*.36),(.004,.09,.06),M['koti_wh']) for s in(-1,1)]; [g.box((x+q*(w/2-.02),y+s*(d/2-.012),z+h/2),(.02,.012,h*.9),m) for q in(-1,1) for s in(-1,1)]; g.box((x,y,z+h+.002),(w-.05,d-.05,.008),k)
def agv(R,path,u0,sp,kind,i):
    """바닥 유도선 위의 운반 로봇. kind 2 는 짐이 없다"""
    g=MB(); g.box((0,0,.13),(.92,.64,.17),M['koti_wh']); g.box((0,0,.225),(.80,.54,.03),M['koti_dk']); g.box((0,0,.05),(.80,.58,.05),M['koti_dk']); [g.box((s*.462,0,.12),(.008,.44,.022),M['koti_t' if s>0 else 'koti_r']) for s in(-1,1)]; [g.box((0,s*.322,.085),(.80,.006,.012),M['koti_t']) for s in(-1,1)]; g.cyl((.36,0,.24),.045,.05,M['koti_dkg'],24)
    r=R_(i)
    if kind==0: [tote(g,x,y,.24+z*.302,.37,.48,.29,M[c]) for x,y,z,c in((-.20,0,0,'koti_tote0'),(.19,0,0,'koti_tote3'),(-.20,0,1,'koti_tote1'))]
    elif kind==1: tp=mat('koti_tape','#e9dcc0',.35); g.box((0,0,.42),(.62,.46,.34),M['koti_box']); g.box((0,0,.42),(.623,.055,.342),tp); g.box((-.08,.02,.725),(.42,.36,.27),M['koti_box'],.15); g.box((-.08,.02,.725),(.423,.05,.272),tp,.15); g.box((.312,.12,.45),(.003,.12,.09),M['koti_wh'])
    o=g.obj('agv',.012); o.matrix_world=R.F; o['lg']='int'
    if path is None: return o
    L=len(path)
    def f(t): u=((u0+t*sp)%1)*(L-1); k=int(u); p=path[k]+(path[(k+1)%L]-path[k])*(u-k); d=path[(k+3)%L]-path[k]; return Matrix.Translation((p[0],p[1],.02))@Matrix.Rotation(math.atan2(d[1],d[0]),4,'Z')
    o.matrix_world=R.F@f(I.T0)
def airlift(R,c,z,yaw):
    """동작(10초): 창고 앞에서 나온 로봇이 주황 상자를 이착륙장으로 나른다 → 프로펠러가 돌고 항공기가 내려와 상자를 받는다 → 떠올라 싣고, 로봇은 돌아간다"""
    O=[]; got=[]; O=made(lambda:got.append(evtol(R,*c,z,yaw,1.13))); PR,WR=got[0]; no={o.name for o,*_ in PR}|{o.name for o,_ in WR}; TOP,BH=.262,.34; DZ=z-.463-(TOP+BH)-.004                 # 배가 상자 윗면에 닿는 높이
    dz=lambda x:-DZ*kf(x,(2.9,0.),(4.9,1.),(5.2,1.),(7.3,0.)); ride([o for o in O if o.name not in no],2,Matrix(),lambda x:Matrix.Translation((0,0,dz(x))))
    a,b_,c_,d=0.,1.3,8.5,10.; w=3*2*pi/((b_-a)/2+(c_-b_)+(d-c_)/2)
    def spin(x): return w*((b_-a)*ramp_(min(max((x-a)/(b_-a),0),1))+min(max(x-b_,0),c_-b_)+(d-c_)*(.5-ramp_(1-min(max((x-c_)/(d-c_),0),1))))
    for o,s,ph in PR: B=o.matrix_world.copy(); mv(o,2,lambda x,Q=B.inverted(),B=B,s=s,ph=ph:Q@Matrix.Translation((0,0,dz(x)))@B@Matrix.Rotation(ph+s*spin(x),4,'Z'))
    for o,L in WR: mv(o,2,lambda x,L=L:Matrix.Diagonal((1,1,(L-dz(x))/L,1)))
    pt=spl([(49.55,10.21,.02),(49.0,10.32,.02),(48.2,9.98,.02),(47.1,8.75,.02),(46.3,8.09,.02),(c[0],c[1],.02)],.03); e=A([math.cos(yaw),math.sin(yaw)]); pt=np.vstack([pt,pt[-1]+np.r_[e*.03,0]]);                  # 첫 자리는 왼쪽 로봇 뒤라 보이지 않는다(여기서 새 상자를 싣는다)
    n=len(pt)-2; S=lambda x:kf_(x)*n; kf_=lambda x:cruise((x-.3)/3.2,.3) if x<4.5 else 1-cruise((x-5.9)/3.4,.3); yw=yaw-2*pi
    def bot(x):
        u=S(x); k=min(int(u),n-1); p=pt[k]+(pt[k+1]-pt[k])*(u-k); i,j=max(0,k-9),min(n,k+10); q=pt[j]-pt[i]; h=math.atan2(q[1],q[0]); h-=2*pi if h>0 else 0; g=I.smooth((u/n-.80)/.20); return Matrix.Translation((p[0],p[1],p[2]))@Matrix.Rotation(h+(yw-h)*g,4,'Z')
    mv(agv(R,None,0,0,2,9),2,bot); g=MB(); tote(g,0,0,0,.52,.44,BH,M['koti_tote2']); o=g.obj('k3cargo',.008); o.matrix_world=R.F; END=bot(4.8)
    def cargo(x):
        if x<5.05: return bot(x)@Matrix.Translation((0,0,TOP-.02))
        return SZ(0) if x>8.75 else Matrix.Translation((0,0,dz(x)-dz(5.05)+.42*kf(x,(7.4,0.),(8.7,1.))))@END@Matrix.Translation((0,0,TOP-.02))
    mv(o,2,cargo)
def room3(R):
    F=R.F; b=R.mb(); s=R.mb(); yc=2.95; PY=7.92                                # PY: 항공기와 이착륙장의 자리(내려올 때 날개 끝이 복도 천장에 닿지 않게)
    ledwall(F,53.85,.45,5.75,.42,3.2,'koti_rail',3.4); b.b(53.82,53.88,.40,5.80,.37,3.25,M['koti_dk']); train(R,41.4,yc,53.80)
    hw,z=1.52,3.0; q=[(53.70,yc+hw*math.copysign(abs(math.cos(t))**.55,math.cos(t)),.25+1.45*(1+math.copysign(abs(math.sin(t))**.55,math.sin(t)))) for t in np.linspace(-pi/2-1.2,-pi/2+2*pi-1.2,90)]                        # 터널 문
    tubes(F,[A(q)],.030,M['koti_w'],'k3pt'); airlift(R,(45.4,PY),2.06,math.radians(188)); rack(R,52.75,53.55,6.3,11.0,b); subway(R); wheelset(R,38.9,6.3,-.75); R.spot((37.6,8.3,3.3),(38.9,6.3,.8),90,40,(1,.95,.88)); R.spot((40.6,7.9,3.3),(38.9,6.3,.8),55,40,(.85,.97,1)); R.glow(38.9,6.3,3.3,1.6,1.6,22,(.96,.98,1))
    s.cyl((45.4,PY,.02),1.75,.012,M['koti_dkg'],96)                                                                                             # 이착륙 표식
    for q,m_,w in((1.70,'koti_t',.012),(1.38,'koti_wdim',.008)): tubes(F,[A([(45.4+q*math.cos(t),PY+q*math.sin(t),.034) for t in np.linspace(0,2*pi,97)])],w,M[m_],'k3pad',4,True,.4)
    g=R.mb(); y_=math.radians(188); T=lambda u,v:(45.4+u*math.cos(y_)-v*math.sin(y_),PY+u*math.sin(y_)+v*math.cos(y_)); [g.box((*T(u,v),.034),(l,w,.004),M['koti_w'],y_) for u,v,l,w in((0,.42,1.25,.13),(0,-.42,1.25,.13),(0,0,.13,.72))]; R.out(g,'k3H',0,glow=True)
    lp=spl([(42.9,5.8,0),(47.0,5.5,0),(51.0,6.0,0),(51.7,8.3,0),(50.6,10.5,0),(47.2,10.85,0),(43.0,10.75,0),(41.9,8.4,0)],.06,True); L2=lp.copy(); L2[:,2]=.0225; tubes(F,[off(L2,o) for o in(-.03,.03)],.007,M['koti_ma'],'k3gl',4,True,.4)
    for i,u in enumerate((.02,.27,.42,.60,.80)): agv(R,lp,u,.012,i%2,i)
    b.b(41.2,53.6,4.52,4.60,.02,.032,M['koti_a']); [b.b(x-.006,x+.006,4.72,4.735,.02,1.05,M['koti_al']) for x in np.arange(41.8,52.4,1.6)]; [b.b(x+.02,x+1.56,4.722,4.732,.12,1.0,M['r_glass']) for x in np.arange(41.8,51.2,1.6)]; b.b(41.8,51.4,4.71,4.745,1.02,1.05,M['koti_al'])
    ch=[]                                                                                                                                          # 천장: 진행 방향을 가리키는 갈매기 표지등
    for i in range(8): x=38.4+i*2.0; ch+=[(x,6.4,x+1.5,8.4,3.34),(x+1.5,8.4,x,10.4,3.34)]
    bars(R,ch,'koti_w',.035,'k3ch'); bars(R,[(37,y,53.4,y,3.40) for y in(1.55,4.35)],'koti_ww',.03,'k3ln')
    for i in range(4): R.glow(40.5+i*3.6,8.4,3.3,1.8,3.2,42,(.94,.98,1)); R.glow(41.5+i*3.5,yc,3.36,2.8,.10,46,(1,.94,.86))
    for p,t,e in(((40.6,5.8,3.3),(42.2,yc,1.0),130),((39.8,1.4,3.3),(42.4,yc,1.2),70),((42.4,10.9,3.3),(45.0,8.6,2.0),90),((48.8,11.0,3.3),(45.6,8.2,2.1),80)): R.spot(p,t,e,38,(1,.95,.88))
    for x in(44.5,48.0): R.glow(x,5.15,.5,2.6,.10,26,(.55,1,.95),up=True)
    R.glow(45.4,PY,.06,2.6,2.6,34,(.55,.98,1),up=True)
    # 왼쪽: 공항·항행 관제석과 물류 자재
    b.b(36.3,53.7,YW-.10,YW-.01,.1,3.55,M['koti_mc']); slats(b,36.4,41.4,YW-.10,.1,3.5,'r_wal'); wallscr(R,b,46.9,YW,'koti_sky'); lanes(R,b,36.13)
    for i in range(4): kdesk(R,38.4+i*2.25,17.0,0,50+i)
    b.b(47.2,51.6,16.2,17.4,.70,.75,M['r_wal']); [b.b(x,x+.08,16.4,17.2,.02,.70,M['koti_dk']) for x in(47.8,50.9)]; [place('dining_chair_02',F,47.9+i*1.0,15.95,.02,pi+.1*i) or place('dining_chair_02',F,47.9+i*1.0,17.65,.02,.1*i) for i in range(4)]; place('potted_plant_02',F,49.4,16.8,.75,0,.8); place('classic_laptop',F,48.4,16.6,.75,pi,.5)
    kplant(R,52.6,18.4,1.05,2); kplant(R,42.0,18.7,1.05,5); bars(R,[(36.8+i*3.4,y,36.8+i*3.4+2.8,y,3.28) for i in range(5) for y in(16.0,18.2)],'koti_ww',.05,'k3bl'); [R.light(38.2+i*3.4,17.1,3.2,2.8,1.6,90) for i in range(5)]
    pass; R.out(b,'k3',.004); R.out(s,'k3s',0,True)
def spine(R):
    """세 방을 꿰는 복도 천장의 빛 도로 + 바닥 길"""
    b=R.mb(); xs=[-1.5]+R.PX+[R.END-1.]
    for i in range(3):
        x0,x1=xs[i]+.12,xs[i+1]-.12; b.b(x0,x1,11.5,14.5,.02,.024,M['koti_path']); [b.b(x0,x1,y-.015,y+.015,.02,.0255,M['koti_al']) for y in(11.5,14.5)]; p=np.stack([np.linspace(x0,x1,40),np.full(40,13.),np.full(40,2.93)],-1); ribbon(R,p,2.9,.07,[(-1.05,'koti_ft',.013,1),(-.80,'koti_ft',.013,1),(.80,'koti_fa',.013,-1),(1.05,'koti_fa',.013,-1),(-.10,'koti_wdim',.010,1),(.10,'koti_wdim',.010,1)],f'spn{i}','koti_wh','koti_wdim'); hang(R,b,off(p,1.2),3.58,2.6,.005); hang(R,b,off(p,-1.2),3.58,2.6,.005)
        for y in(11.45,14.55): tubes(R.F,[A([(x,y,.027) for x in np.linspace(x0,x1,30)])],.008,M['koti_ft' if y<13 else 'koti_fa'],'spf',4,True,.4)
        for x in np.arange(x0+1.2,x1,3.): R.glow(x,13,2.86,2.2,.5,24,(.95,.98,1))
    R.out(b,'spb',0); [R.light(x0+7.5,13,2.84,14,2.2,190,(1,.98,.95)) for x0 in(1,19,37)]
    for x0 in(1,19,37): R.light(x0+7.5,7,3.3,13,8,430,(1,.98,.95)); q=R.light(x0+7.5,6,2.0,13,9,170,(1,.98,.95)); q.rotation_euler=(R.F@Matrix.Rotation(pi,4,'X')).to_euler()
LABS=[('city',(3.9,12.2,1.72),(10.0,5.7,1.14),20),('mobility',(20.4,12.5,1.60),(27.9,6.0,1.30),21),('rail',(37.7,12.7,1.60),(44.7,5.55,1.42),20)]
def build(R):
    FRM[0]=R.F.copy(); kmats(); shell(R,fl=('koti_floor','koti_floor2','koti_floor'),ceil=('open','open','open'),wall='koti_mc',door='koti_dk')
    for f in(room1,room2,room3,spine): f(R)
    o=bpy.data.objects.new('koti_clock',None); bpy.context.scene.collection.objects.link(o); I.anim(o,'fn',tick)
