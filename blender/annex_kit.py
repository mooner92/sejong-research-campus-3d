"""KEI 별관 장면 도구: 좌표, 부재 메시, 재질. 쓰는 곳은 annex_tower.py(타워A), annex_env.py(거리·청사·원경), annex.py(조립)
건물 좌표: 원점 = 남쪽 꼭짓점 V, +x = 동쪽 면을 따라 북북동, +y = 건물 안쪽, z = 지면 0. 5층 층 좌표와 x·y 가 같고 z 만 Z5 만큼 다르다
벽 좌표(Face): 밖에서 볼 때 +x 오른쪽, +y 안쪽, +z 위. 튀어나온 부재는 y 가 음수"""
from lib import *
from mathutils.geometry import delaunay_2d_cdt
import exterior as X, detail as D, assets
LON,LAT=127.25925,36.50110
def ll(lon,lat): return ((lon-LON)*111320*math.cos(math.radians(LAT)),(lat-LAT)*110950)
V0=np.array([-9.4,-52.6]); EX=np.array([.3477,.9376]); EX/=np.linalg.norm(EX); EY=np.array([-EX[1],EX[0]])
Z5=17.7; TOP=34.9; CH=4.7                                            # 5층 바닥, 난간 꼭대기, 남동 모서리를 깎은 길이
W=lambda x,y,z=None:tuple(V0+EX*x+EY*y)+(() if z is None else (z,))      # 건물 좌표 → 월드
def Lc(p): d=np.asarray(p[:2],float)-V0; return float(d@EX),float(d@EY)
B0=Matrix(((EX[0],EY[0],0,V0[0]),(EX[1],EY[1],0,V0[1]),(0,0,1,0),(0,0,0,1)))
_J={}
def J(n):
    if n not in _J: _J[n]=json.load(open(f'{ROOT}/data/annex/{n}.json'))['elements']
    return _J[n]
def ccw(p):
    p=[tuple(q[:2]) for q in p]; p=p[:-1] if math.dist(p[0],p[-1])<.05 else p
    return p if sum(p[i][0]*p[(i+1)%len(p)][1]-p[(i+1)%len(p)][0]*p[i][1] for i in range(len(p)))>0 else p[::-1]
def inside(q,p):
    x,y=q[:2]; o=False; n=len(p)
    for i in range(n):
        a,b=p[i],p[(i+1)%n]
        if (a[1]>y)!=(b[1]>y) and x<(b[0]-a[0])*(y-a[1])/(b[1]-a[1])+a[0]: o=not o
    return o
def offset(p,d):
    """반시계 다각형을 바깥으로 d(음수면 안으로) 옮긴다"""
    P=np.array(p,float); n=len(P); o=[]
    for i in range(n):
        a,b=P[i]-P[i-1],P[(i+1)%n]-P[i]; a/=np.linalg.norm(a)+1e-9; b/=np.linalg.norm(b)+1e-9; u,v=np.array([a[1],-a[0]]),np.array([b[1],-b[0]]); o.append(tuple(P[i]+(u+v)/max(1+u@v,.35)*d))
    return o
def cdt(loops):
    """여러 고리(겹쳐도 됨) → 정점, 삼각형, 각 삼각형을 덮는 고리 번호"""
    v=[];f=[]
    for l in loops: l=ccw(l); n=len(v); v+=[Vector(p[:2]) for p in l]; f.append(list(range(n,n+len(l))))
    V,_,F,_,_,O=delaunay_2d_cdt(v,[],f,1,1e-4); return [tuple(p) for p in V],F,O
# ================================================================== 부재 메시
class K(MB):
    """작은 부재용. 면마다 (벽을 따라 잰 거리, 높이)를 UV 에 미터로 적어 줄눈이 형태와 상관없이 맞는다"""
    def __init__(s,fr=None): super().__init__(); s.fr=fr
    def mi(s,m): return super().mi(M[m] if isinstance(m,str) else m)
    def add(s,vs,fs,m):
        n=len(s.v); s.v+=[tuple(s.fr@Vector(v)) for v in vs] if s.fr else [tuple(v) for v in vs]; s.f+=[tuple(i+n for i in f) for f in fs]; s.m+=[s.mi(m)]*len(fs)
    def q(s,a,b,c,d,m): s.add([a,b,c,d],[(0,1,2,3)],m)
    def pane(s,x0,x1,z0,z1,y,m): s.q((x0,y,z0),(x1,y,z0),(x1,y,z1),(x0,y,z1),m)            # 밖(-y)을 보는 판
    def ext(s,pr,x0,x1,m):
        """(y,z) 단면을 x 로 돌출. 단면은 바깥쪽 아래→위, 안쪽 위→아래 순서"""
        n=len(pr); vs=[(x0,y,z) for y,z in pr]+[(x1,y,z) for y,z in pr]; s.add(vs,[(i,i+n,(i+1)%n+n,(i+1)%n) for i in range(n)]+[tuple(range(n)),tuple(range(2*n-1,n-1,-1))],m)
    def sweep(s,path,prof,m,back=.1,mt=None):
        """평면 꺾은선(밖이 오른쪽)을 따라 (돌출 d, 높이 z) 단면을 훑는다. 모서리는 연귀로 만난다"""
        P=np.array(path,float); n=len(P); t=np.diff(P,axis=0); t/=np.linalg.norm(t,axis=1)[:,None]; N=np.stack([t[:,1],-t[:,0]],-1); k=len(prof); vs=[]
        for i in range(n):
            a,b=N[max(i-1,0)],N[min(i,n-2)]; w=(a+b)/(1+a@b); vs+=[(*(P[i]+w*d),z) for d,z in prof]+[(*(P[i]-w*back),prof[-1][1]),(*(P[i]-w*back),prof[0][1])]
        q=k+2; f=[(i*q+j,(i+1)*q+j,(i+1)*q+j+1,i*q+j+1) for i in range(n-1) for j in range(k-1)]; s.add(vs,f,m)
        s.add(vs,[(i*q+k-1,(i+1)*q+k-1,(i+1)*q+k,i*q+k) for i in range(n-1)]+[(i*q,i*q+k+1,(i+1)*q+k+1,(i+1)*q) for i in range(n-1)]+[tuple(range(q)),tuple(range(n*q-1,n*q-q-1,-1))],mt or m)
    def plate(s,out,holes,d,b,m,side=None):
        """벽 좌표 (x,z) 다각형 판. 구멍은 앞면 y=-d 에서 뒤 y=b 까지 뚫리고 옆면이 생긴다"""
        out=ccw(out); H=[ccw(h) for h in holes]; V,F,O=cdt([out]+H)
        for f,o in zip(F,O):
            if any(i>0 for i in o): continue
            a,b_,c=[V[i] for i in f]; f=f if (b_[0]-a[0])*(c[1]-a[1])-(b_[1]-a[1])*(c[0]-a[0])>0 else f[::-1]; s.add([(V[i][0],-d,V[i][1]) for i in f],[tuple(range(len(f)))],m)
        for l,g in[(out,1)]+[(h,-1) for h in H]:
            l=l if g>0 else l[::-1]
            for p,q in zip(l,l[1:]+l[:1]): s.q((p[0],-d,p[1]),(p[0],b,p[1]),(q[0],b,q[1]),(q[0],-d,q[1]),side or m)
    def mesh(s,name,bev=0,smooth=False):
        me=bpy.data.meshes.new(name); me.from_pydata(s.v,[],s.f); me.polygons.foreach_set('material_index',s.m)
        for m in s.mats: me.materials.append(m)
        if bev:
            import bmesh; b=bmesh.new(); b.from_mesh(me); bmesh.ops.remove_doubles(b,verts=b.verts,dist=1e-5); bmesh.ops.bevel(b,geom=[e for e in b.edges if len(e.link_faces)==2 and e.calc_face_angle(0)>.5],offset=bev,segments=1,affect='EDGES',clamp_overlap=True); b.to_mesh(me); b.free()
        me.update(); n=len(me.polygons); nl=len(me.loops); no=np.empty(n*3,'f4'); me.polygons.foreach_get('normal',no); no=no.reshape(-1,3); tot=np.empty(n,'i4'); me.polygons.foreach_get('loop_total',tot); no=np.repeat(no,tot,0); vi=np.empty(nl,'i4'); me.loops.foreach_get('vertex_index',vi); co=np.empty(len(me.vertices)*3,'f4'); me.vertices.foreach_get('co',co); co=co.reshape(-1,3)[vi]
        h=np.hypot(no[:,0],no[:,1]); flat=h<.6; t=np.stack([-no[:,1],no[:,0]],-1)/np.maximum(h,1e-6)[:,None]; uv=np.where(flat[:,None],co[:,:2],np.stack([(co[:,:2]*t).sum(1),co[:,2]],-1)); me.uv_layers.new(name='UVMap').data.foreach_set('uv',uv.astype('f4').ravel())
        if smooth: me.polygons.foreach_set('use_smooth',[True]*n); me.set_sharp_from_angle(angle=math.radians(38))
        c=[(max(v[i] for v in s.v)+min(v[i] for v in s.v))/2 for i in range(3)]; me.transform(Matrix.Translation([-q for q in c])); me.update(); OC[me.name]=Vector(c); return me      # 원점을 부재 가운데로(조립 모션이 제자리에서 돌게)
OC={}
class Q:
    """사각형만 수만 장: 월드 좌표로 바로 쌓는다. re=스스로 빛나는 정도, rc=색(꼭짓점 속성)"""
    F6=np.array([(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)])
    def __init__(s): s.v=[];s.m=[];s.mats=[];s.e=[];s.c=[]
    def mi(s,m):
        m=M[m] if isinstance(m,str) else m
        if m not in s.mats: s.mats.append(m)
        return s.mats.index(m)
    def q(s,p,m,re=0.,rc=(1,1,1),mx=None):
        if mx is not None: p=[mx@Vector(v) for v in p]
        s.v.append([tuple(v) for v in p]); s.m.append(s.mi(m)); s.e.append(re if hasattr(re,'__len__') else (re,)*4); s.c.append(rc)
    def box(s,x0,x1,y0,y1,z0,z1,m,re=0.,rc=(1,1,1),mx=None,skip=()):
        v=[(x0,y0,z0),(x1,y0,z0),(x1,y1,z0),(x0,y1,z0),(x0,y0,z1),(x1,y0,z1),(x1,y1,z1),(x0,y1,z1)]
        if mx is not None: v=[tuple(mx@Vector(p)) for p in v]
        for i,f in enumerate(s.F6):
            if i not in skip: s.q([v[j] for j in f],m,re,rc)
    def build(s,name,lg=None,coll=None):
        n=len(s.v)
        if not n: return None
        me=bpy.data.meshes.new(name); me.vertices.add(n*4); me.vertices.foreach_set('co',np.asarray(s.v,'f4').ravel()); me.loops.add(n*4); me.loops.foreach_set('vertex_index',np.arange(n*4)); me.polygons.add(n); me.polygons.foreach_set('loop_start',np.arange(0,n*4,4)); me.polygons.foreach_set('material_index',np.asarray(s.m,'i4'))
        for m in s.mats: me.materials.append(m)
        me.update(calc_edges=True); me.attributes.new('re','FLOAT','POINT').data.foreach_set('value',np.asarray(s.e,'f4').ravel()); a=np.ones((n*4,4),'f4'); a[:,:3]=np.repeat(np.asarray(s.c,'f4'),4,0); me.attributes.new('rc','FLOAT_COLOR','POINT').data.foreach_set('color',a.ravel())
        V=np.asarray(s.v,'f4'); no=np.cross(V[:,1]-V[:,0],V[:,3]-V[:,0]); no/=np.linalg.norm(no,axis=1,keepdims=True)+1e-9; h=np.hypot(no[:,0],no[:,1]); t=np.stack([-no[:,1],no[:,0]],-1)/np.maximum(h,1e-6)[:,None]; uv=np.where((h<.6)[:,None,None],V[:,:,:2],np.stack([(V[:,:,:2]*t[:,None]).sum(-1),V[:,:,2]],-1)); me.uv_layers.new(name='UVMap').data.foreach_set('uv',uv.astype('f4').ravel())
        o=bpy.data.objects.new(name,me); (coll or bpy.context.scene.collection).objects.link(o)
        if lg: o['lg']=lg
        print(name,n); return o
class Face:
    """벽 한 면. o=시작점(건물 좌표), r=밖에서 볼 때 오른쪽 방향"""
    def __init__(s,o,r,L=0): r=np.array(r,float); s.r=r/np.linalg.norm(r); s.o=np.array(o,float); s.i=np.array([-s.r[1],s.r[0]]); s.L=L; s.m=B0@Matrix(((s.r[0],s.i[0],0,s.o[0]),(s.r[1],s.i[1],0,s.o[1]),(0,0,1,0),(0,0,0,1)))
    def mx(s,a=0.,z=0.,y=0.): return s.m@Matrix.Translation((a,y,z))
    def p(s,a,y=0.): return s.o+s.r*a+s.i*y                               # 건물 좌표
_N=[0]
def put(me,mx,f=0,k='panel',u=0.,lg=None,b='K'):
    """부품 하나를 놓는다. b,f,k,u 는 assemble.py 의 조립 모션이 읽는 값(동, 층, 종류, 순서)"""
    c=bpy.data.collections.get('T_'+b)
    if not c: c=bpy.data.collections.new('T_'+b); bpy.context.scene.collection.children.link(c)
    _N[0]+=1; o=bpy.data.objects.new(f'{b}{f:02d}_{k}_{_N[0]}',me); q=OC.get(me.name); o.matrix_world=mx@Matrix.Translation(q) if q is not None else mx; o['b']=b; o['f']=int(f); o['k']=k; o['u']=float(min(max(u,0),1)); c.objects.link(o)
    if lg: o['lg']=lg
    return o
_C={}
def cached(key,fn,bev=0,smooth=False):
    try: _C[key].name
    except (KeyError,ReferenceError): b=K(); fn(b); _C[key]=b.mesh('k_'+'_'.join(map(str,key))[:50],bev,smooth)
    return _C[key]
# ================================================================== 재질
def vm(N,op,a,b=None,sc=None):
    x=N.n('ShaderNodeVectorMath',{'operation':op},i0=a)
    if b is not None: (N.t.links.new(b,x.inputs[1]) if isinstance(b,bpy.types.NodeSocket) else setattr(x.inputs[1],'default_value',b))
    if sc is not None: (N.t.links.new(sc,x.inputs['Scale']) if isinstance(sc,bpy.types.NodeSocket) else setattr(x.inputs['Scale'],'default_value',sc))
    return x.outputs['Value'] if op in('LENGTH','DOT_PRODUCT','DISTANCE') else x.outputs[0]
def comb(N,a,b=0.,c=0.): return N.n('ShaderNodeCombineXYZ',i0=a,i1=b,i2=c).outputs[0]
def rnd3(N,v): return N.n('ShaderNodeSeparateColor',i0=N.n('ShaderNodeTexWhiteNoise',Vector=v).outputs[1]).outputs
def clampr(N,v,a,b,c=0.,d=1.): return N.n('ShaderNodeMapRange',{'interpolation_type':'SMOOTHSTEP'},Value=v,**{'From Min':a,'From Max':b,'To Min':c,'To Max':d}).outputs[0]
def scale(N,c,k): return vm(N,'SCALE',c,sc=k)
def stone(name,col,jh=.40,jw=1.25,jit=.05,rough=.66,joint=.012,dirt=.16,var=.10,grain=1.):
    """대형 석재·세라믹 패널: 가로 줄눈 jh, 줄마다 어긋난 세로 줄눈 jw, 장마다 조금씩 다른 색과 기울기, 난간 아래 물 자국"""
    if name in M: return M[name]
    m=mat(name,col,rough,spec=.35); N,p=nt(m); uv=N.n('ShaderNodeSeparateXYZ',i0=N.n('ShaderNodeUVMap').outputs[0]); g=N.n('ShaderNodeNewGeometry'); pos=g.outputs['Position']; ob=N.n('ShaderNodeObjectInfo').outputs['Random']; fd=N.math('MULTIPLY',ob,31.7)
    v=N.math('DIVIDE',uv.outputs[1],jh); row=N.math('FLOOR',v); fv=N.math('FRACT',v); r0=rnd3(N,comb(N,row,fd,3.1)); u=N.math('ADD',N.math('DIVIDE',uv.outputs[0],jw),N.math('MULTIPLY',r0[0],1.)); ci=N.math('FLOOR',u); fu=N.math('FRACT',u); h=rnd3(N,comb(N,row,ci,fd))
    dz=N.math('MULTIPLY',N.math('SUBTRACT',.5,N.math('ABSOLUTE',N.math('SUBTRACT',fv,.5))),jh); du=N.math('MULTIPLY',N.math('SUBTRACT',.5,N.math('ABSOLUTE',N.math('SUBTRACT',fu,.5))),jw); up=N.math('LESS_THAN',N.math('ABSOLUTE',N.n('ShaderNodeSeparateXYZ',i0=g.outputs['Normal']).outputs[2]),.8)
    ln=N.math('MULTIPLY',N.math('MAXIMUM',clampr(N,dz,joint*.45,joint*.9,1,0),clampr(N,du,joint*.25,joint*.6,.8,0)),up)
    k=N.math('ADD',1-jit,N.math('MULTIPLY',h[0],2*jit)); cl=N.noise(pos,.32,5,.6); fi=N.noise(pos,42.,3,.7); md=N.noise(vm(N,'ADD',pos,scale(N,comb(N,h[0],h[1],h[2]),40.)),2.6,5,.62)
    k=N.math('MULTIPLY',k,N.math('ADD',1-var*.5-.05*grain-.09,N.math('ADD',N.math('MULTIPLY',cl,var),N.math('ADD',N.math('MULTIPLY',fi,.10*grain),N.math('MULTIPLY',md,.18)))))
    st=N.noise(vm(N,'MULTIPLY',pos,(2.6,2.6,.10)),1.,6,.66); gr=N.math('SUBTRACT',1,N.math('MULTIPLY',clampr(N,st,.52,.74),dirt)); k=N.math('MULTIPLY',N.math('MULTIPLY',k,gr),N.math('SUBTRACT',1,N.math('MULTIPLY',ln,.72)))
    # 가까이(26 m 안)에서만: 실사 석재 결과 1~5 mm 알갱이
    nr=clampr(N,N.n('ShaderNodeCameraData').outputs['View Distance'],5.,26.,1,0); im=N.n('ShaderNodeTexImage',{'projection':'BOX','projection_blend':.2},Vector=vm(N,'ADD',scale(N,pos,1/.85),scale(N,comb(N,h[0],h[1],h[2]),7.))); im.image=bpy.data.images.load(f'{assets.PH}tex/white_plaster_02_diff.jpg',check_existing=True); tx=N.n('ShaderNodeSeparateColor',i0=im.outputs[0]).outputs[1]
    g1=N.noise(pos,210.,3,.75); g2=clampr(N,N.noise(pos,520.,2,.6),.56,.70); tx=N.math('DIVIDE',tx,0.2452); sp=N.math('ADD',N.math('MULTIPLY',N.math('SUBTRACT',tx,1.),.42),N.math('SUBTRACT',N.math('MULTIPLY',N.math('SUBTRACT',g1,.5),.62),N.math('MULTIPLY',g2,.20))); k=N.math('MULTIPLY',k,N.math('ADD',1.,N.math('MULTIPLY',N.math('MULTIPLY',sp,nr),grain)))
    c=N.mix(h[1],tuple(x*f for x,f in zip(hexc(col)[:3],(1.02,1.,.975)))+(1,),tuple(x*f for x,f in zip(hexc(col)[:3],(.98,1.,1.03)))+(1,)); N.t.links.new(scale(N,c,k),p.inputs['Base Color'])
    N.t.links.new(N.math('ADD',rough-.10,N.math('ADD',N.math('MULTIPLY',md,.14),N.math('MULTIPLY',h[2],.06))),p.inputs['Roughness'])
    n=vm(N,'NORMALIZE',vm(N,'ADD',g.outputs['Normal'],scale(N,vm(N,'SUBTRACT',comb(N,h[0],h[1],h[2]),(.5,.5,.5)),.012))); lb=N.math('MULTIPLY',N.math('MAXIMUM',clampr(N,dz,joint*.30,joint*1.25,1,0),clampr(N,du,joint*.15,joint*.95,.8,0)),up); hh=N.math('SUBTRACT',N.math('ADD',N.math('MULTIPLY',fi,.10),N.math('MULTIPLY',N.math('MULTIPLY',N.math('ADD',N.math('MULTIPLY',tx,.16),N.math('SUBTRACT',N.math('MULTIPLY',g1,.34),N.math('MULTIPLY',g2,.16))),nr),grain)),lb); N.t.links.new(N.n('ShaderNodeBump',Strength=.7,Distance=.007,Height=hh,Normal=n).outputs[0],p.inputs['Normal']); return m
def metal(name,col,rough=.34,met=.6,jit=.04,tilt=.004,streak=.08):
    """도장·양극산화 알루미늄: 부재마다 색과 반사 방향이 조금씩 다르고 옅은 물때가 흐른다"""
    if name in M: return M[name]
    m=mat(name,col,rough,met); N,p=nt(m); g=N.n('ShaderNodeNewGeometry'); pos=g.outputs['Position']; h=rnd3(N,comb(N,N.math('MULTIPLY',N.n('ShaderNodeObjectInfo').outputs['Random'],91.7),N.math('MULTIPLY',g.outputs['Random Per Island'],57.3)))
    s=clampr(N,N.noise(vm(N,'MULTIPLY',pos,(4.,4.,.2)),1.,5,.65),.5,.75); k=N.math('MULTIPLY',N.math('ADD',1-jit,N.math('MULTIPLY',h[0],2*jit)),N.math('SUBTRACT',1,N.math('MULTIPLY',s,streak))); N.t.links.new(scale(N,hexc(col)[:3],k),p.inputs['Base Color'])
    N.t.links.new(N.math('ADD',rough-.03,N.math('ADD',N.math('MULTIPLY',h[2],.06),N.math('MULTIPLY',s,.08))),p.inputs['Roughness']); N.t.links.new(vm(N,'NORMALIZE',vm(N,'ADD',g.outputs['Normal'],scale(N,vm(N,'SUBTRACT',comb(N,h[0],h[1],h[2]),(.5,.5,.5)),2*tilt))),p.inputs['Normal']); return m
def coat(name,r0,refl,trans,rough=.004,tilt=.004,wave=.004,body=None,shade=0.):
    """반사 코팅 유리. 판마다 조금 기울어 하늘과 이웃 건물이 조각나 비친다. body 를 주면 불투명 뒤판(스팬드럴), shade 를 함께 주면 그 비율만큼 안쪽 차양이 비친다"""
    if name in M: return M[name]
    m=bpy.data.materials.new(name); M[name]=m; m.use_nodes=True; T=m.node_tree; T.nodes.clear(); N=NT(T); g=N.n('ShaderNodeNewGeometry'); pos=g.outputs['Position']; h=rnd3(N,comb(N,N.math('MULTIPLY',N.n('ShaderNodeObjectInfo').outputs['Random'],91.7),N.math('MULTIPLY',g.outputs['Random Per Island'],57.3)))
    n=vm(N,'ADD',g.outputs['Normal'],scale(N,vm(N,'SUBTRACT',comb(N,h[0],h[1],h[2]),(.5,.5,.5)),2*tilt)); w=N.n('ShaderNodeTexNoise',Vector=vm(N,'ADD',pos,scale(N,comb(N,h[0],h[1],h[2]),50.)),Scale=.9,Detail=1.).outputs[1]; n=vm(N,'NORMALIZE',vm(N,'ADD',n,scale(N,vm(N,'SUBTRACT',w,(.5,.5,.5)),2*wave)))
    fc=N.n('ShaderNodeLayerWeight',Blend=.5).outputs['Facing']; F=N.math('ADD',r0,N.math('MULTIPLY',N.math('POWER',fc,5.),.95-r0)); F=N.math('MULTIPLY',F,N.math('ADD',.93,N.math('MULTIPLY',h[1],.14)))
    s=N.n('ShaderNodeBsdfGlossy',Color=(*refl,1),Roughness=N.math('ADD',rough,N.math('MULTIPLY',N.math('SUBTRACT',1,N.n('ShaderNodeLightPath').outputs['Is Camera Ray']),.10)),Normal=n)
    b=N.n('ShaderNodeBsdfDiffuse',Color=(*body,1)) if body else N.n('ShaderNodeBsdfTransparent',Color=(*trans,1))
    if shade: b=N.n('ShaderNodeMixShader',i0=shade,i1=N.n('ShaderNodeBsdfTransparent',Color=(*trans,1)).outputs[0],i2=b.outputs[0])
    x=N.n('ShaderNodeMixShader',i0=N.math('MINIMUM',F,1),i1=b.outputs[0],i2=s.outputs[0]); N.n('ShaderNodeOutputMaterial',Surface=x.outputs[0]); m.diffuse_color=(.2,.3,.4,1); return m
def lit(name,k=1.,rough=.6):
    """방·상점·창 안쪽: 색은 rc, 밝기는 re 속성. 빛은 표면에 미리 적어 둔 값이라 잡음이 없다"""
    m=mat(name,'#ffffff',rough); N,p=nt(m); a=N.n('ShaderNodeAttribute',{'attribute_name':'rc'}).outputs[0]; e=N.n('ShaderNodeAttribute',{'attribute_name':'re'}).outputs['Fac']; N.t.links.new(a,p.inputs['Base Color']); N.t.links.new(a,p.inputs['Emission Color']); N.t.links.new(N.math('MULTIPLY',e,k),p.inputs['Emission Strength']); m.cycles.emission_sampling='NONE'; return m
def pave():
    """0.6x0.3 판석을 밝은 회색·중간 회색·짙은 회색으로 섞어 깐 보도(두 장씩 묶여 무늬가 진다)"""
    m=mat('an_pave','#d5d5d2',.6); N,p=nt(m); q=N.n('ShaderNodeSeparateXYZ',i0=N.n('ShaderNodeUVMap').outputs[0]); a=.46; b=.92
    u,v=N.math('DIVIDE',q.outputs[0],b),N.math('DIVIDE',q.outputs[1],a); row=N.math('FLOOR',v); u=N.math('ADD',u,N.math('MULTIPLY',N.math('MODULO',row,2),.5)); ci=N.math('FLOOR',u); h=rnd3(N,comb(N,ci,row,.7)); c=N.ramp(h[0],[(0,'#b4b2ac'),(.40,'#a5a4a0'),(.64,'#8f8f8d'),(.82,'#6c6e70'),(.94,'#55585a')]); c.node.color_ramp.interpolation='CONSTANT'
    e=N.math('MINIMUM',N.math('MULTIPLY',N.math('SUBTRACT',.5,N.math('ABSOLUTE',N.math('SUBTRACT',N.math('FRACT',u),.5))),b),N.math('MULTIPLY',N.math('SUBTRACT',.5,N.math('ABSOLUTE',N.math('SUBTRACT',N.math('FRACT',v),.5))),a)); ln=clampr(N,e,.004,.012,.55,0); N.t.links.new(scale(N,c,N.math('MULTIPLY',N.math('ADD',.93,N.math('MULTIPLY',h[1],.14)),N.math('SUBTRACT',1,ln))),p.inputs['Base Color']); return m
def louvre():
    """타공 알루미늄 날개: 구멍은 가까이서만 보이므로 두 줄 타공 띠로 어둡게 섞는다"""
    m=metal('an_louv','#c2d0d1',.42,.30,.05,.006,.10); N,p=nt(m); q=N.n('ShaderNodeSeparateXYZ',i0=N.n('ShaderNodeTexCoord').outputs['Object']); a=N.math('FRACT',N.math('MULTIPLY',q.outputs[0],14.)); b=N.math('FRACT',N.math('MULTIPLY',q.outputs[1],14.)); d=N.n('ShaderNodeVectorMath',{'operation':'LENGTH'},i0=comb(N,N.math('SUBTRACT',a,.5),N.math('SUBTRACT',b,.5))).outputs['Value']
    hole=clampr(N,d,.22,.30,1,0); s=p.inputs['Base Color'].links[0].from_socket; N.t.links.new(scale(N,s,N.math('SUBTRACT',1,N.math('MULTIPLY',hole,.75))),p.inputs['Base Color'])
def fade(name):
    """노면 도장의 바랜 자국과 바퀴가 지나간 검은 자국"""
    N,p=nt(M[name]); g=N.n('ShaderNodeNewGeometry').outputs['Position']; c=p.inputs['Base Color'].default_value[:]; a=N.noise(g,1.3,7,.72); b=clampr(N,N.noise(g,.45,5,.6),.42,.66); w=clampr(N,N.noise(g,9.,5,.75),.55,.70); x=N.mix(N.math('MULTIPLY',b,.55),c,hexc('#8f5a4e')); x=N.mix(N.math('MULTIPLY',w,.45),x,hexc('#4a4543')); N.t.links.new(scale(N,x,N.math('ADD',.72,N.math('MULTIPLY',a,.56))),p.inputs['Base Color'])
def lawn(name,sat=1.,tint=(1,1,1),dry=1.):
    """잔디밭: 실사 풀 질감 두 크기를 섞고, 큰 얼룩으로 마른 풀·짙은 풀·흙이 드러나게 한다. dry: 마른 풀·흙이 드러나는 정도"""
    m=mat(name,'#6d7a40',.95); N,p=nt(m); G=N.n('ShaderNodeNewGeometry'); g=G.outputs['Position']
    def im(t,sc,sat,val,hue=.5): x=N.n('ShaderNodeTexImage',{'projection':'BOX','projection_blend':.2},Vector=N.n('ShaderNodeMapping',Vector=g,Scale=(1/sc,)*3).outputs[0]); x.image=bpy.data.images.load(f'{assets.PH}tex/{t}_diff.jpg',check_existing=True); return N.n('ShaderNodeHueSaturation',Hue=hue,Saturation=sat,Value=val,Color=x.outputs[0]).outputs[0]
    f=lambda sc,a,b,dt=6,rg=.62:clampr(N,N.noise(g,sc,dt,rg),a,b); c=N.mix(f(.11,.35,.65),im('leafy_grass',2.7,.92*sat,.98,.535),im('leafy_grass',7.3,.85*sat,.86,.52)); c=N.mix(N.math('MULTIPLY',f(.055,.50,.70),.55*dry),c,im('sparse_grass',3.1,.95*sat,1.15,.53)); c=N.mix(N.math('MULTIPLY',f(.21,.64,.78,8,.7),.40*dry),c,im('forest_ground_06',3.7,.75*sat,.80)); c=vm(N,'MULTIPLY',c,tint)
    N.t.links.new(scale(N,c,N.math('ADD',.72,N.math('MULTIPLY',N.noise(g,.035,7,.66),.62))),p.inputs['Base Color']); N.t.links.new(N.n('ShaderNodeBump',Strength=.8,Distance=.10,Height=N.noise(g,6.,5,.7)).outputs[0],p.inputs['Normal'])
def materials():
    stone('an_col','#d3c7b7',.40,0.95); stone('an_ivory','#e2d9ca',.34,.98,dirt=.20); stone('an_taupe','#8b8885',.40,1.1,jit=.06); stone('an_pier','#7b7876',.40,3.,jit=.05); stone('an_hotel','#c9c9c6',.9,1.8,jit=.03,dirt=.12); stone('an_gov','#d3c6b0',1.5,3.,jit=.035,dirt=.16,joint=.02); stone('an_white','#e9e9e5',1.0,2.4,jit=.03,dirt=.14)
    m=stone('an_goldp','#ab8642',1.35,2.7,jit=.07,rough=.42,dirt=.10); m.node_tree.nodes['Principled BSDF'].inputs['Metallic'].default_value=.55
    metal('an_frame','#c3c9ce',.30,.75,.03); metal('an_black','#16181a',.36,.5,.05); metal('an_mull','#8d9499',.32,.7,.04); metal('an_steel','#a9adb0',.38,.8,.06,streak=.14); metal('an_sus','#cfd2d4',.16,1.,.02,streak=0); metal('an_gun','#3b3d3e',.42,.5,.05); metal('an_wmet','#e8e8e6',.34,.15,.04,.008,.10); metal('an_gold','#b98f3e',.30,.8,.06,.02); metal('an_ochre','#b88a3a',.4,.3,.08,.01); louvre()
    coat('an_glass',.30,(.62,.82,1.),(.40,.50,.56)); coat('an_teal',.22,(.60,.80,.90),(.20,.30,.34)); coat('an_shop',.10,(.90,.96,1.),(.80,.86,.86),wave=.002); coat('an_clear',.035,(.95,.98,1.),(.94,.97,.965),wave=.001,tilt=.001); coat('an_clear2',.10,(.72,.88,1.),(.90,.94,.94),wave=.003,tilt=.003); coat('an_tealS',.36,(.78,.97,.99),(.52,.64,.65),rough=.03,body=(.56,.75,.77),shade=.72); coat('an_spanS',.32,(.78,.97,.99),None,rough=.03,body=(.49,.66,.68)); coat('an_blue',.32,(.46,.72,1.),(.28,.40,.50)); coat('an_rail',.06,(.9,.97,1.),(.82,.9,.88)); coat('an_ggl',.24,(.74,.86,.94),(.34,.42,.44)); coat('an_span',.22,(.7,.85,1.),None,body=(.02,.03,.04)); coat('an_frost',.08,(.9,.95,1.),None,rough=.05,body=(.52,.60,.58))
    lit('an_room',1.25); lit('an_lamp',1.); mat('an_dark','#0b0c0d',.8); mat('an_gask','#0e0f10',.6); mat('an_soff','#121315',.55); mat('an_wall','#d9d7d1',.85); mat('an_membr','#d8d9d6',.62); mat('an_red','#7d3a34',.8); mat('an_yel','#d9a21c',.65); mat('an_yel2','#f2b81a',.5); mat('an_org','#d4401c',.5); mat('an_bpaint','#5b8fb5',.65); mat('an_shrub','#3c5a2a',.9)
    pave(); D.dress('an_pave','granite_tile',1.9,keep=1.,rough=(.24,.62),bump=.3,wet=.36,wetscale=.06,damp=.06,rot=False); fade('an_red'); D.dress('an_red','asphalt_02',3.,keep=1.,rough=(.5,.9),bump=.4,rot=False); D.dress('an_membr','brushed_concrete',6.,keep=.55,rough=(.45,.8),bump=.08,wet=.10,wetscale=.09,rot=False)
    from assets import pbr
    pbr('an_deck','wood_floor',1.6,rough=.9,bump=.8,val=.75,sat=.9); pbr('an_brick','concrete_pavers',1.8,rough=.9,bump=.8,tint='#c48f73',val=1.2,space='World'); pbr('an_plaza','rectangular_paving',2.6,rough=.7,bump=.6,sat=.5,val=1.15,space='World'); pbr('an_soil','forest_ground_06',2.,bump=1.,val=.8,space='World')
    lawn('an_lawn'); lawn('an_turf',.80,(.56,.70,.50),.62)
    m=mat('an_blade','#8a8a4a',.7); N,p=nt(m); N.t.links.new(N.mix(N.math('MULTIPLY',N.n('ShaderNodeObjectInfo').outputs['Random'],1.),N.ramp(N.n('ShaderNodeNewGeometry').outputs['Random Per Island'],[(0,'#4e5f2c'),(.6,'#77803f'),(1,'#a19a58')]),N.ramp(N.n('ShaderNodeNewGeometry').outputs['Random Per Island'],[(0,'#7d6f3c'),(.5,'#a8935a'),(1,'#c9b484')])),p.inputs['Base Color'])
    m=mat('an_pink','#b0728a',.75); N,p=nt(m); N.t.links.new(N.ramp(N.n('ShaderNodeNewGeometry').outputs['Random Per Island'],[(0,'#7f4a60'),(.45,'#b06a86'),(.8,'#cf97a8'),(1,'#8a8a55')]),p.inputs['Base Color'])
    m=mat('an_pv','#0b1428',.10,.0,coat=1); N,p=nt(m); q=N.n('ShaderNodeSeparateXYZ',i0=N.n('ShaderNodeUVMap').outputs[0]); f=lambda a,k,w:N.math('GREATER_THAN',N.math('ABSOLUTE',N.math('SUBTRACT',N.math('FRACT',N.math('DIVIDE',a,k)),.5)),.5-w); fr=N.math('MAXIMUM',f(q.outputs[0],1.05,.022),f(q.outputs[1],1.75,.014)); ce=N.math('MAXIMUM',f(q.outputs[0],.175,.03),f(q.outputs[1],.175,.03)); N.t.links.new(N.mix(fr,N.mix(ce,hexc('#0b1428'),hexc('#26344c')),hexc('#aab0b5')),p.inputs['Base Color'])
    m=mat('an_sedum','#6f7d45',.95); N,p=nt(m); g=N.n('ShaderNodeNewGeometry').outputs['Position']; a=N.noise(g,.35,8,.7); b=N.noise(g,5.,5,.7); N.t.links.new(scale(N,N.ramp(a,[(.30,'#3f4e28'),(.46,'#59652f'),(.58,'#726a38'),(.72,'#6e4a34')]),N.math('ADD',.55,N.math('MULTIPLY',b,.9))),p.inputs['Base Color']); N.t.links.new(N.n('ShaderNodeBump',Strength=1.,Distance=.08,Height=b).outputs[0],p.inputs['Normal'])
