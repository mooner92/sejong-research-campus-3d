"""노동연 두 전환(morph_kli_leg0, leg1 과 그 반대 판)이 함께 쓰는 것: 단 위의 좌표, 걷는 뼈대, 막대밭, 둥글어지는 단, 로봇 관절"""
from morph2 import *
from tex_kli import pose as KPOSE,BONES
KL=lambda:Q.module('KLI'); KS=1.16; U5=np.arange(6)/5
JN=[a+s for a in('to','an','kn','hp','sh','el','wr') for s in'LR']+['neck','pelv','head']
class Lane:
    """단 위의 좌표: f=사람이 나아가는 쪽, l=왼쪽(보는 사람 쪽), z. off=방 사이 거리(앞 방 좌표로 바꿀 때)"""
    def __init__(s,off=0.):
        a,b=KL().P0,KL().P1; s.o=np.array([a[0]-off,a[1]]); v=np.array([b[0]-a[0],b[1]-a[1]]); s.L=float(np.hypot(*v)); s.d=v/s.L; s.n=np.array([s.d[1],-s.d[0]]); s.off=off
    def at(s,u): return .25+(s.L-.75)*np.asarray(u,'f8')
    def xyz(s,q): q=np.asarray(q,'f8'); f,l=q[...,0],q[...,1]; return np.stack([s.o[0]+s.d[0]*f-s.n[0]*l,s.o[1]+s.d[1]*f-s.n[1]*l,q[...,2]],-1)
    def fl(s,p): x,y=p[...,0]-s.o[0],p[...,1]-s.o[1]; return x*s.d[0]+y*s.d[1],-(x*s.n[0]+y*s.n[1])
    def region(s,f0,f1,l0,l1,z0,z1):
        """C.split 의 where: 단 좌표의 상자"""
        def g(c): f,l=s.fl(c); return (f>f0)&(f<f1)&(l>l0)&(l<l1)&(c[:,2]>z0)&(c[:,2]<z1)
        return g
def joints(lane,u,gait=False,yaw=0.):
    """yaw(도)=몸을 돌린 각(180 이면 오른쪽을 보고 걷는다. 발은 바닥에 디딘 그대로). u 0..1 의 관절 → {이름: (f,l,z) 단 좌표}. gait 이면 새겨진 자세 사이를 두 발로 번갈아 디디며 간다(자세 자리에서는 새겨진 것과 정확히 같다)"""
    J={k:np.array(v,'f8') for k,v in KPOSE(float(u)).items()}; a=float(lane.at(u)); sg=-1. if yaw>90 else 1.
    if gait and 0<u<1:
        i=min(int(u*5+1e-9),4); w=u*5-i; g=[float(lane.at((i+q)/5)) for q in(0,1)]; F={}
        for s,(t0,t1) in(('L',(.0,.58)),('R',(.42,1.))): x=np.clip((w-t0)/(t1-t0),0,1); e=x*x*(3-2*x); F[s if sg>0 else 'RL'['LR'.index(s)]]=(sg*(g[0]+(g[1]-g[0])*e-a)/KS,.09+.15*math.sin(math.pi*x)**1.2,x)
        hx,hz=J['pelv'][0],J['pelv'][2]; z=min([hz]+[az+math.sqrt(max(.885**2-(hx-ax)**2,.05)) for ax,az,_ in F.values()]); dz=z-hz
        for k in J:
            if k[:2] not in('to','an','kn'): J[k][2]+=dz
        for s in'LR':
            ax,az,x=F[s]; h=np.array([hx,J['pelv'][2]]); q=np.array([ax,az])-h; D=max(float(np.hypot(*q)),1e-6); D_=min(D,.8899); e=q/D; k=(.45**2-.44**2+D_*D_)/(2*D_); m=math.sqrt(max(.45**2-k*k,0)); p=np.array([-e[1],e[0]]); p=p if p[0]>0 else -p; kn=h+e*k+p*m; tilt=.55*math.sin(math.pi*x)*(1-x)
            J['kn'+s][[0,2]]=kn; J['an'+s][[0,2]]=(ax,az); J['to'+s][[0,2]]=(ax+.2*math.cos(tilt),az-.04-.2*math.sin(tilt))
    c,s=math.cos(math.radians(yaw)),math.sin(math.radians(yaw)); return {k:np.array([a+(v[0]*c-v[1]*s)*KS,(v[0]*s+v[1]*c)*KS,.17+v[2]*KS]) for k,v in J.items()}
def boxat(J,yaw=0.): c,s=math.cos(math.radians(yaw)),math.sin(math.radians(yaw)); return (J['wrL']+J['wrR'])/2+np.array([.17*c,.17*s,.05])
BE=np.array([[a*.17,b*.1785,c*.1445] for a in(-1,1) for b in(-1,1) for c in(-1,1)]); BX=[(a,b) for a in range(8) for b in range(a+1,8) if bin(a^b).count('1')==1]
RR=np.r_[np.full(len(BONES),.0165),.0135,np.full(12,.0075)]
def frame_curves(lane,J,n=33,yaw=0.):
    """뼈대 하나 → 선 27가닥(뼈 14, 머리 테, 상자 모서리 12) 앞 방 좌표 (27,n,3)"""
    t=np.linspace(0,1,n)[:,None]; P=[J[a]+(J[b]-J[a])*t for a,b in BONES]; a=np.linspace(0,2*math.pi,n); c,s=math.cos(math.radians(yaw)),math.sin(math.radians(yaw)); P.append(J['head']+np.stack([np.cos(a)*.118*KS*c,np.cos(a)*.118*KS*s,np.sin(a)*.118*KS*1.12],-1)); V=boxat(J,yaw)+np.stack([BE[:,0]*c-BE[:,1]*s,BE[:,0]*s+BE[:,1]*c,BE[:,2]],-1); P+=[V[a]+(V[b]-V[a])*t for a,b in BX]; return lane.xyz(np.array(P))
MK=[k for k in JN if k!='pelv']; MR=np.array([.024 if k=='neck' else .03 if k=='head' else .031 for k in MK])
def balls(c,r,n=9):
    """점들 c (m,3) 에 놓은 공을 관으로: (길 (m,n,3), 굵기 (m,n))"""
    a=np.linspace(0,math.pi,n); r=np.maximum(np.broadcast_to(np.asarray(r,'f8'),(len(c),)),2e-4); z=-np.cos(a)*r[:,None]; P=np.repeat(np.asarray(c,'f8')[:,None],n,1); P=P.copy(); P[...,2]+=z; return P,np.maximum(np.sin(a)*r[:,None],1e-5)
def reg(C,o,layer='A',light='glow'):
    """직접 만든 메시를 엔진의 새 물건으로 올린다"""
    o.lightgroup=light; o.hide_render=True; o.matrix_world=C.F; C.clones.add(o); h=Put(); h.o,h.l,h.on=o,layer,True; C.helpers.append(h); return o
def merged(C,O,name):
    """여러 물체를 한 메시로(앞 방 층 좌표, 면마다 재질 유지)"""
    V,L,S0,MI,mats=[],[],[],[],[]; nv=nl=0
    for o in O:
        me=o.data; X=np.array(C.inv@o.matrix_world); v=get(me.vertices,'co',len(me.vertices),3,'f4').astype('f8')@X[:3,:3].T+X[:3,3]; V.append(v); L.append(get(me.loops,'vertex_index',len(me.loops),1,'i4')+nv); S0.append(get(me.polygons,'loop_start',len(me.polygons),1,'i4')+nl); mp=[]
        for q in me.materials: mp.append(mats.index(q) if q in mats else (mats.append(q) or len(mats)-1))
        MI.append(np.array(mp,'i4')[get(me.polygons,'material_index',len(me.polygons),1,'i4')]); nv+=len(v); nl+=len(me.loops)
    V,L,S0,MI=map(np.concatenate,(V,L,S0,MI)); m=bpy.data.meshes.new(name); m.vertices.add(nv); m.loops.add(nl); m.polygons.add(len(S0)); m.vertices.foreach_set('co',V.astype('f4').ravel()); m.loops.foreach_set('vertex_index',L.astype('i4')); m.polygons.foreach_set('loop_start',S0.astype('i4')); [m.materials.append(q) for q in mats]; m.polygons.foreach_set('material_index',MI); m.update(calc_edges=True); m.polygons.foreach_set('use_smooth',np.zeros(len(S0),bool)); o=bpy.data.objects.new(name,m); bpy.context.scene.collection.objects.link(o); return o,V
def _roll(a,n,op):
    for x in(0,1): q=np.pad(a,[(n,n) if i==x else (0,0) for i in(0,1)],'edge'); a=op.reduce([np.take(q,range(i,i+a.shape[x]),x) for i in range(2*n+1)])
    return a
def mend(C,p):
    """창틀·유리 가장자리 화소에는 창밖의 0 이 섞인 거리가 적혀 방 한가운데의 점처럼 보인다. 가늘게 혼자 가까운 줄은 둘레의 거리로 민다"""
    if p.ndim<3 or min(p.shape[:2])<100: return p
    e=np.asarray(C.eye,'f4'); d=np.linalg.norm(p-e,axis=-1).astype('f4'); n=max(1,round(p.shape[1]/400)); f=_roll(_roll(d,n,np.maximum),n,np.minimum); o=f-d>np.maximum(.3,.04*d); return np.where(o[...,None],e+(p-e)*(np.where(o,f,d)/np.maximum(d,1e-3))[...,None],p)
def behind(C,p,k):
    """k 인 화소는 그 물건의 자리 대신 뒤에 비치는 벽(방 겉면)의 자리로 → 물건과 벽이 한꺼번에 바뀐다. 물건 가장자리에는 앞뒤 거리가 섞여 적혀, 따로 바꾸면 윤곽만 점선이나 흰 테로 먼저 비친다"""
    d=p-C.eye; return np.where(k[...,None],C.hull(C.eye+d*(60./np.maximum(np.linalg.norm(d,axis=-1),1e-3))[...,None]),C.hull(p))
class Pins:
    """위(구리)와 아래(나무)의 막대밭. 막대마다 끝의 높이와 불빛을 매 장 정한다"""
    def __init__(s,C):
        s.C=C; s.src=C.find('kli_dem','kli_sup',room=0); s.o={}; s.V={}; s.i={}; key=None
        for nm in('kli_dem','kli_sup'):
            o,V=merged(C,[q for q in s.src if q.name.startswith(nm)],'mo_'+nm); c=V.reshape(-1,16,3).mean(1)[:,:2]; k=np.round(c/.004).astype(int); k=k[:,0]*100000+k[:,1]; uq,ix=np.unique(k,return_inverse=True); z=V.reshape(-1,16,3)[...,2]; n=len(uq)
            xy=np.zeros((n,2)); xy[ix]=c; tip=np.full(n,9.) if nm=='kli_dem' else np.full(n,-9.); (np.minimum if nm=='kli_dem' else np.maximum).at(tip,ix,z.min(1) if nm=='kli_dem' else z.max(1)); s.o[nm]=reg(C,o); s.V[nm]=V; s.i[nm]=np.repeat(ix,16); assert key is None or np.array_equal(key,uq),'위아래 막대의 자리가 다르다'; key=uq; s.xy=xy
            if nm=='kli_dem': s.zu=tip
            else: s.zl=tip
            for a in('lit','wd'): o.data.attributes.new(a,'FLOAT','POINT')
            for j,m in enumerate(o.data.materials):
                if m.name.startswith('kli_tip'): o.data.materials[j]=s.tipmat(m)
        s.V['kli_sup'][s.V['kli_sup'][:,2]<.12,2]=-.05; print('막대',len(s.xy),'개',flush=True)
    TM={}
    def tipmat(s,m):
        """불빛을 물체 색 대신 점 속성 lit 으로, 나무빛으로 바뀌는 정도를 wd 로"""
        if m.name in s.TM: return s.TM[m.name]
        c=m.copy(); c.name='mo_'+m.name; T=c.node_tree; N=NT(T); q=next(n for n in T.nodes if n.type=='OBJECT_INFO'); at=lambda k:N.n('ShaderNodeAttribute',{'attribute_type':'GEOMETRY','attribute_name':k}).outputs['Fac']; a=at('lit'); [T.links.new(a,l.to_socket) for l in list(q.outputs['Color'].links)]
        p=T.nodes['Principled BSDF']; w=at('wd'); e=p.inputs['Emission Strength'].links[0].from_socket; T.links.new(N.math('MULTIPLY',e,N.math('SUBTRACT',1.,w)),p.inputs['Emission Strength']); T.links.new(N.mix(w,hexc('#1a0f0c'),hexc('#d3ae82')),p.inputs['Base Color']); s.TM[m.name]=c; return c
    def set(s,zu,zl,lit,wd=0.,litl=None):
        for nm,z,z0 in(('kli_dem',zu,s.zu),('kli_sup',zl,s.zl)):
            V=s.V[nm].copy(); i=s.i[nm]; dz=(z-z0)[i]; up=nm=='kli_dem'; k=V[:,2]<3.3 if up else V[:,2]>-.04; V[:,2]=np.where(k,V[:,2]+dz,V[:,2]); V[:,2]=np.minimum(V[:,2],3.40) if up else np.maximum(V[:,2],-.05); me=s.o[nm].data; me.vertices.foreach_set('co',V.astype('f4').ravel()); q=lit if up or litl is None else litl
            me.attributes['lit'].data.foreach_set('value',np.broadcast_to(q,s.zu.shape)[i].astype('f4')); me.attributes['wd'].data.foreach_set('value',(np.broadcast_to(0. if up else wd,s.zu.shape))[i].astype('f4')); me.update()
def ring_pts(P,start,n):
    """닫힌 외곽선을 start 방향(도)에서 시작해 반시계로 고르게 n 점"""
    P=np.asarray(P,'f8')[:,:2]; c=P.mean(0); a=np.sum(P[:,0]*np.roll(P[:,1],-1)-np.roll(P[:,0],-1)*P[:,1]); P=P if a>0 else P[::-1]; P=resample(P,1440,closed=True); c=(P.min(0)+P.max(0))/2; q=(np.degrees(np.arctan2(P[:,1]-c[1],P[:,0]-c[0]))-start+180)%360-180; P=np.roll(P,-int(np.argmin(np.abs(q))),0); return P[np.arange(n)*1440//n]
def capsule_pts(lane,r,n,start,e0=-.1,e1=.1,m=80):
    a=np.linspace(-90,90,m); L=lane.L; q=[(L+e1+r*math.cos(math.radians(x)),r*math.sin(math.radians(x)),0) for x in a]+[(e0-r*math.cos(math.radians(x)),-r*math.sin(math.radians(x)),0) for x in a]; return ring_pts(lane.xyz(q)[:,:2],start,n)
PLATE=11
def plate(edge,inset,z,c,hole=None):
    """윗면이 있는 판의 점 (PLATE,n,3). edge, inset (n,2) 외곽선과 아래 받침의 외곽선, z=(윗면, 밑면, 바닥) 숫자나 (n,). 모서리는 6 mm 안에서 둥글린다(한 자리에 점을 겹치면 옆면의 빛이 위로 45도 기울어 비친다)"""
    n=len(edge); z=[np.broadcast_to(np.asarray(q,'f8'),(n,)) for q in z]; R=[]; row=lambda p,h:R.append(np.concatenate([p,h[:,None]],-1)); b=np.clip((z[0]-z[1])*.3,0,.006); d=(edge-c)/np.linalg.norm(edge-c,axis=-1,keepdims=True)
    row(c+(edge-c)*1e-3 if hole is None else hole,z[0]); row(c+(edge-c)*.5 if hole is None else (hole+edge)/2,z[0]); row(edge-d*b[:,None],z[0]); row(edge-d*b[:,None]*.25,z[0]); row(edge,z[0]-b*.25); row(edge,z[0]-b); row(edge,z[1]+b); row(edge,z[1]); row(inset,z[1]); row(inset,z[1]-np.clip((z[1]-z[2])*.3,0,.006)); row(inset,z[2]); return np.stack(R)[:,::-1]          # 뒤집어 놓아야 윗면이 위를 본다(뒷면은 비치지 않고 새까맣다)
class Robots:
    """작업대의 로봇 세 대. pose(i,q,dz): 관절 각 q 와 높이"""
    def __init__(s,C,room):
        s.C=C; s.O=[[C.find(f'kli_cb{i}_l{j}',room=room)[0] for j in range(5)] for i in range(3)]; m=KL(); s.F=[TR((*p,m.BH+.02))@Matrix.Scale(m.RS,4) for p in m.ROBOT]; s.q0=[m.reach(i,I.T0) for i in range(3)]; s.take=m.reach(0,I.T0+4.3); s.all=[o for q in s.O for o in q]; s.fold=[[q[0]-1.3,-1.28,2.62,1.8] for q in s.q0]
    def fk(s,i,a):
        Tz=lambda h:TR((0,0,h)); Ry=lambda q:Matrix.Rotation(q,4,'Y')
        if i==0: return Matrix.Identity(4)
        T=Matrix.Rotation(a[0],4,'Z')
        if i==1: return T
        T=T@Tz(.17)@Ry(a[1])
        if i==2: return T
        T=T@Tz(.56)@Ry(a[2]); return T if i==3 else T@Tz(.5)@Ry(a[3])
    def pose(s,i,q,dz=0.):
        F=s.F[i]; G=F.inverted()
        for j,o in enumerate(s.O[i]): s.C.move([o],TR((0,0,dz))@F@s.fk(j,q)@s.fk(j,s.q0[i]).inverted()@G)
def mixq(a,b,w): return [x+(y-x)*w for x,y in zip(a,b)]
def shifted(name,new,off):
    """단 위치로 색이 정해지는 발광 재질의 앞 방 좌표 판 → (재질, 빛의 자리 노드, 세기 노드). off 만큼 앞 방 좌표로 옮긴다"""
    m=M[name]; c=m.copy(); c.name=new; T=c.node_tree; j=['kli_skel','kli_trace'].index(name); v=next(n for n in T.nodes if n.type=='VECT_MATH' and n.operation=='SUBTRACT'); q=v.inputs[1].default_value; q[0]-=off; return c,T.nodes[KL().S0[j].name],T.nodes[KL().A0[j].name]
def discmat(C,name='mo_disc',k='dk'):
    """검은 유리(0) ↔ 무광 검은 단(1)"""
    d=M['kli_blkg'].copy(); d.name=name; T=d.node_tree; N=NT(T); p=T.nodes['Principled BSDF']; q=C.knob(N,k); T.links.new(N.mix(q,hexc('#0c0809'),hexc('#1b1a1b')),p.inputs['Base Color']); T.links.new(N.math('ADD',.045,N.math('MULTIPLY',q,.705)),p.inputs['Roughness']); T.links.new(N.math('SUBTRACT',1.,q),p.inputs['Coat Weight']); return d
def rimmat(C,name='mo_rim',k='dk'):
    """테두리 불빛: 살구(0) ↔ 산호(1)"""
    e=M['kli_leda'].copy(); e.name=name; N=NT(e.node_tree); e.node_tree.links.new(N.mix(C.knob(N,k),hexc('#ffb170'),hexc('#ff6a42')),e.node_tree.nodes['Principled BSDF'].inputs['Emission Color']); return e
def moved(name,new,off):
    """물체 좌표로 무늬를 입히는 재질을 off 만큼 옮긴 판(앞 방 좌표로 만든 것의 나뭇결이 다음 방 것과 이어진다)"""
    c=M[name].copy(); c.name=new; T=c.node_tree; N=NT(T)
    for n in [q for q in T.nodes if q.type=='TEX_COORD']:
        L=[l.to_socket for l in n.outputs['Object'].links]
        if L: a=N.n('ShaderNodeVectorMath',{'operation':'ADD'},i0=n.outputs['Object'],i1=off).outputs[0]; [T.links.new(a,q) for q in L]
    return c
def upright():
    """손을 맞잡고 선 자세(한 사람분, 앞·옆·위 m). 앞손과 뒷손이 이웃한 사람의 손과 한 점에서 만난다"""
    J={}
    for s,a in(('L',1),('R',-1)): J.update({'to'+s:(.2,a*.13,.05),'an'+s:(0,a*.12,.09),'kn'+s:(.03,a*.14,.53),'hp'+s:(-.01,a*.1,.975),'sh'+s:(0,a*.17,1.47),'el'+s:(a*.235,a*.12,1.235),'wr'+s:(a*.4397,0.,1.33)})
    J.update(neck=(0,0,1.52),pelv=(-.01,0,.975),head=(.01,0,1.72)); return {k:np.array(v,'f8') for k,v in J.items()}
