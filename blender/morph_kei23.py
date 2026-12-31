"""물관리연구실 → 순환경제연구실. 엔진은 morph_core_kei23.py
비가 그치고 한반도 지형이 못 속으로 가라앉는다 → 같은 자리에서 로봇의 손이 수면을 뚫고, 컨베이어 고리가 물을 흘리며 떠오른다 → 물이 고리에서 바깥으로 빠지며 바닥이 드러나고, 벽의 물 지도가 재활용 타일로 뒤집히고, 거울 천장에서 고리 천장이 내려온다
p 는 앞 방 층 좌표. 다음 방 좌표 = p + OFF"""
import bpy,bmesh,math
import numpy as np
from lib import *
import interior as I, inst_kei as KI
K='KEI'; I0=2; SEC=2.8; OFF=(17.1,0.); WL=.11; BX,BY=60.6,6.; cx,cy=BX-OFF[0],BY; POOL=(39.,51.55,.95,10.55); PIT=-6.5; TR=Matrix.Translation
S=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((np.asarray(x,'f8')-a)/(b-a),0,1)); s1=lambda a,b,x:float(S(a,b,x))
def bez(x1,x2,y1=0.,y2=1.):
    """곡선 이징: x1 이 클수록 무겁게 떠나고 x2 가 작을수록 길게 멈춘다"""
    t=np.linspace(0,1,400); X=3*t*(1-t)**2*x1+3*t*t*(1-t)*x2+t**3; Y=3*t*(1-t)**2*y1+3*t*t*(1-t)*y2+t**3; return lambda a,b,u:float(np.interp((u-a)/(b-a),X,Y))
HEAVE=bez(.36,.36); SINK=bez(.55,.62,.02,.90); SOFT=bez(.45,.35)
# ---- 시간표(u)
ISL=(-.02,.36); RISE=[(.18,.64),(.12,.56),(.24,.70)]; RING=(.26,.74); DR=(.60,.385); COL=(.50,.90); WALL=(.655,.20,.11); DISC=(.53,.77); HOOP=(.52,.82); MOB=(.36,.80); DOOR=(.83,.945); WY,WZ,WX=5.9,1.6,68.80
QT=float(np.interp(.34,[SOFT(0,1,t) for t in np.linspace(0,1,200)],np.linspace(0,1,200)))      # 타일이 60도쯤 돌아 뒷면이 보이기 직전에 겹을 바꾼다
wl=lambda u:WL-.065*s1(.62,.84,u)                                    # 못의 높이: 테두리가 내려가며 물이 바닥으로 넘쳐 낮아진다
dzi=lambda u:-2.35*SINK(*ISL,u) if u>0 else 0.
dzr=lambda j,u:-3.35*(1-HEAVE(*RISE[j],u))
dzc=lambda u:-2.40*(1-HEAVE(*RING,u))-(3. if u<.20 else 0.)      # 지형이 다 지나갈 때까지는 훨씬 아래에 둔다
dzp=lambda i,u:-2.75*(1-HEAVE(COL[0]+.012*i,COL[1]+.012*i,u))
_u=np.linspace(0,1.1,1101); _r=np.interp(_u,[.60,.69,.89,.985,1.1],[0,3.0,6.6,12.5,19.6]); _k=np.hanning(33); _r=np.convolve(np.pad(_r,16,'edge'),_k/_k.sum(),'valid'); _r=np.maximum(_r-_r[600],0)*(_u>=.60)
R0=lambda u:float(np.interp(u,_u,_r))                                # 물 끝: 고른 빠르기로 앞쪽 바닥을 지난다
nz=lambda a:.55*np.sin(3*a+.6)+.3*np.sin(5*a+2.1)+.22*np.sin(9*a+4.)+.12*np.sin(17*a+1.)
Rf=lambda a,u:R0(u)*(1+.085*nz(a)+.016*np.sin(19*a+2.)+.008*np.sin(31*a+.4+R0(u)*.6))
_c=np.interp(_u,[.635,.755,.95,1.1],[0,5.05,10.0,14.]); _c=np.convolve(np.pad(_c,16,'edge'),_k/_k.sum(),'valid')*(_u>.62); Rc=lambda u:float(np.interp(u,_u,_c))
ye=lambda u:14.2-2.9*HEAVE(*DOOR,u)
ROB=[(BX+1.18*math.cos(a),BY+1.18*math.sin(a)) for a in(1.45,2.75,4.35)]; RXs=lambda a:Matrix.Rotation(-a,4,'X')
CX_=[54.2+1.46*i for i in range(10)]; TY,TZ=.505,.49
G={}
def cellprog(u):
    """벽 타일마다 뒤집힌 정도 (20,6)"""
    i,j=np.meshgrid(np.arange(20),np.arange(6),indexing='ij'); y=.9+(i+.5)*TY; z=.13+(j+.5)*TZ; d=np.hypot(y-WY,z-WZ); t=np.where(d<1.28,WALL[0]+.10,WALL[0]+WALL[1]*np.clip((d-1.25)/4.1,0,1)+.010*np.sin(i*12.9+j*78.2)); return np.clip((u-t)/WALL[2],0,1)
def layers(u): return 'A' if u<DR[0] else 'B' if u>=DR[0]+DR[1]-.002 else 'AB'
def ease(u): return I.smooth(min(max((u-.04)/.9,0),1))
def solid(m):
    """가는 줄(너비 1/400 이하)을 뺀 영역. 창틀 가장자리는 앞뒤 거리가 섞여 기록되어 고리 자리로 잘못 읽히는 가는 점선이 생긴다"""
    if m.ndim<2: return m
    n=max(1,round(m.shape[1]/800)); sh=lambda a,d,x:np.roll(a,d,x)
    e=m.copy(); [e.__iand__(sh(m,d,1)) for d in range(-n,n+1)]; f=e.copy(); [f.__iand__(sh(e,d,0)) for d in range(-n,n+1)]
    n+=1; g=f.copy(); [g.__ior__(sh(f,d,1)) for d in range(-n,n+1)]; o=g.copy(); [o.__ior__(sh(g,d,0)) for d in range(-n,n+1)]
    return o&m
def front(p,u):
    """서 있는 물건은 두 겹에서 같으므로, 점의 거리보다 시선이 닿는 배경 면(천장·창벽·안쪽 벽·바닥)의 자리로 겹을 고른다. 유리와 창틀은 거리가 짧게 기록되어 점으로 고르면 조각이 남는다"""
    x,y,z=p[...,0],p[...,1],p[...,2]; X0,Y0,Z0=37.3,12.9,2.05-.2*ease(u); dx,dy,dz=x-X0,y-Y0,z-Z0; e=1e-4; far_=1e3; far=lambda r:np.where(r>10,10+(r-10)*.2,r)
    tz=np.where(dz>e,(3.10-Z0)/np.maximum(dz,e),far_); tw=np.where(dy<-e,12.1/np.maximum(-dy,e),far_); tx=np.where(dx>e,14.4/np.maximum(dx,e),far_); tf=np.where(dz<-e,(Z0-.02)/np.maximum(-dz,e),far_)
    r=np.hypot(x-cx,y-cy); fl=S(-.09,.09,Rf(np.arctan2(y-cy,x-cx),u)-far(r)); s=fl                                                              # 바닥과 그 앞의 물건
    hi=z>.17; ring=solid((r<3.4)&(z<2.87)&hi); s=np.where(ring,S(.665,.81,u),s); s=np.where((y>11.32)&(x<51.9),S(-1.,1.,Rf(np.arctan2(y-cy,x-cx),u)-far(r)),s)      # 고리와 로봇은 물이 빠지는 동안 다음 방의 빛으로. 복도는 두 방이 같다
    qx=X0+dx*tw; rw=np.hypot(qx-cx,.8-cy); s=np.where(hi&(tw<=tz)&(tw<=tx)&(tw<=tf)&~ring,S(-.06,.06,Rf(np.arctan2(.8-cy,qx-cx),u)-far(rw)),s)      # 창벽: 창틀과 유리와 기둥이 같은 순간에 넘어간다
    qx,qy=X0+dx*tz,Y0+dy*tz; s=np.where(hi&(tz<tw)&(tz<tx)&(qy<11.36)&~ring,S(-.04,.04,Rc(u)-np.hypot(qx-cx,qy-cy)),s)      # 천장
    qy,qz=Y0+dy*tx,Z0+dz*tx; b=hi&(tx<=tw)&(tx<=tz)&(tx<=tf); s=np.where(b&(qy>11.36),S(-.03,.03,qy-ye(u)),s)                                   # 문 너머: 미닫이 선이 지나간다
    b=(b|((tx<=tw)&(tx<=tz)&(qz>.08)&(qz<.4)))&(qy<=11.36)&~ring; y_,z_=np.where(x>51.15,np.minimum(y,Y0+dy*tx+.3),qy),np.where(x>51.15,z,qz); q=cellprog(u); i=np.clip(((y_-.9)/TY).astype(int),0,19); j=np.clip(((z_-.13)/TZ).astype(int),0,5); return np.where(b,(q[i,j]>=QT)*1.,s)
# ---- 재질
def haze(m): x=m.node_tree.nodes.new('ShaderNodeGroup'); x.node_tree=bpy.data.node_groups['Haze']; return m
def val(N,k,v=0.): n=N.n('ShaderNodeValue'); n.outputs[0].default_value=v; G.setdefault(k,[]).append(n); return n.outputs[0]
def turn(**q):
    for k,v in q.items():
        for n in G.get(k,()): n.outputs[0].default_value=v
attr=lambda N,k,t='OBJECT':N.n('ShaderNodeAttribute',{'attribute_type':t,'attribute_name':k}).outputs['Fac']
def under(m,Fz):
    """물속에 잠긴 부분은 깊을수록 물빛에 묻힌다('sub' 속성이 1 인 물체만). 'wet' 속성만큼 젖어 보인다"""
    if m is None or m.get('mo') or not m.node_tree: return
    m['mo']=1; T=m.node_tree; N=NT(T); out=next(n for n in T.nodes if n.type=='OUTPUT_MATERIAL'); src=out.inputs[0].links[0].from_socket; p=T.nodes.get('Principled BSDF')
    if p:
        w=attr(N,'wet'); r=p.inputs['Roughness']; v=r.links[0].from_socket if r.links else r.default_value; r0=r.default_value; rough=r.links or r0>.3; T.links.new(N.n('ShaderNodeMix',{'data_type':'FLOAT'},i0=N.math('MULTIPLY',w,.9),i2=v,i3=.045).outputs[0],r); b=p.inputs['Base Color']
        if rough: c=b.links[0].from_socket if b.links else tuple(b.default_value); T.links.new(N.n('ShaderNodeMix',{'data_type':'RGBA','blend_type':'MULTIPLY'},i0=N.math('MULTIPLY',w,.55),i6=c,i7=(.30,.34,.36,1)).outputs[2],b)
    z=N.math('SUBTRACT',N.n('ShaderNodeSeparateXYZ',i0=N.n('ShaderNodeNewGeometry').outputs['Position']).outputs[2],Fz); f=N.math('MULTIPLY',attr(N,'sub'),N.math('SUBTRACT',1,N.math('EXPONENT',N.math('MULTIPLY',N.math('MAXIMUM',N.math('SUBTRACT',WL,z),0),-1.9))))
    T.links.new(N.n('ShaderNodeMixShader',i0=f,i1=src,i2=N.n('ShaderNodeBsdfDiffuse',Color=hexc('#06343a')).outputs[0]).outputs[0],out.inputs[0])
def fallmat():
    """흘러내리는 얇은 물: UV=(옆으로 m, 아래로 m), 점 속성 q=물의 양 0..1"""
    m=bpy.data.materials.new('mo_fall'); m.use_nodes=True; T=m.node_tree; T.nodes.clear(); N=NT(T); u=N.n('ShaderNodeSeparateXYZ',i0=N.n('ShaderNodeUVMap').outputs[0]); q=attr(N,'q','GEOMETRY'); t=val(N,'ft'); v=N.math('SUBTRACT',u.outputs[1],t)
    n=N.noise(N.n('ShaderNodeCombineXYZ',i0=N.math('MULTIPLY',u.outputs[0],9.),i1=N.math('MULTIPLY',v,1.5)).outputs[0],1.,3,.55); f=N.noise(N.n('ShaderNodeCombineXYZ',i0=N.math('MULTIPLY',u.outputs[0],42.),i1=N.math('MULTIPLY',v,4.2),i2=3.).outputs[0],1.,2,.5)
    s=N.math('ADD',N.math('MULTIPLY',n,.7),N.math('MULTIPLY',f,.3)); a=KI.ss(N,s,N.math('SUBTRACT',.80,N.math('MULTIPLY',q,.62)),N.math('SUBTRACT',.88,N.math('MULTIPLY',q,.55))) if 0 else N.n('ShaderNodeMapRange',{'interpolation_type':'SMOOTHSTEP'},Value=s,i1=N.math('SUBTRACT',.78,N.math('MULTIPLY',q,.62)),i2=N.math('SUBTRACT',.86,N.math('MULTIPLY',q,.56))).outputs[0]; a=N.math('MULTIPLY',a,N.math('GREATER_THAN',q,.01))
    b=N.n('ShaderNodeBump',Strength=.5,Distance=.02,Height=s).outputs[0]; fr=N.n('ShaderNodeLayerWeight',Blend=.32,Normal=b).outputs['Fresnel']; gl=N.n('ShaderNodeBsdfGlossy',Color=(.95,1,1,1),Roughness=.06,Normal=b); wh=N.n('ShaderNodeBsdfTranslucent',Color=(.72,.9,.93,1)); df=N.n('ShaderNodeBsdfDiffuse',Color=(.72,.9,.93,1)); w=N.n('ShaderNodeMixShader',i0=.5,i1=wh.outputs[0],i2=df.outputs[0])
    body=N.n('ShaderNodeMixShader',i0=N.math('MULTIPLY',N.math('POWER',f,3.),1.2),i1=N.n('ShaderNodeBsdfTransparent',Color=(.93,.99,.99,1)).outputs[0],i2=w.outputs[0]); x=N.n('ShaderNodeMixShader',i0=N.math('MINIMUM',N.math('ADD',fr,.05),1),i1=body.outputs[0],i2=gl.outputs[0]); o=N.n('ShaderNodeMixShader',i0=a,i1=N.n('ShaderNodeBsdfTransparent').outputs[0],i2=x.outputs[0]); N.n('ShaderNodeOutputMaterial',Surface=o.outputs[0]); return m          # 거리 기록(Haze)은 넣지 않는다: 비치는 면이 기록하면 뒤 물체의 거리에 더해져 자리가 틀어진다
def pool(C):
    """못: 처음에는 정지 화면 그대로, 곧 속이 비치는 물로"""
    m=M['kei_pool']; T=m.node_tree; N=NT(T); p=T.nodes['Principled BSDF']; out=next(n for n in T.nodes if n.type=='OUTPUT_MATERIAL'); nr=p.inputs['Normal'].links[0].from_socket
    q=N.n('ShaderNodeBsdfPrincipled',Base_Color=(.80,.95,.94,1),Roughness=.01,IOR=1.33,Normal=nr); q.inputs['Transmission Weight'].default_value=1.; T.links.new(N.n('ShaderNodeMixShader',i0=val(N,'see'),i1=p.outputs[0],i2=q.outputs[0]).outputs[0],out.inputs[0])
def wetfloor(C):
    """물이 막 지나간 바닥: 어둡고 반들거리다가 마른다. 낮은 자리에는 얕은 웅덩이가 남았다가 줄어든다"""
    c=C.F@Vector((BX,BY,0))
    for n in('r_terr','kei_c3f','kei_brass'):
        m=M[n]; T=m.node_tree; N=NT(T); p=T.nodes['Principled BSDF']; r=N.n('ShaderNodeVectorMath',{'operation':'LENGTH'},i0=N.n('ShaderNodeVectorMath',{'operation':'MULTIPLY'},i0=N.n('ShaderNodeVectorMath',{'operation':'SUBTRACT'},i0=N.n('ShaderNodeNewGeometry').outputs['Position'],i1=tuple(c)).outputs[0],i1=(1,1,0)).outputs[0]).outputs['Value']
        d=N.math('SUBTRACT',val(N,'wR',99.),r); w=N.math('MULTIPLY',val(N,'wK'),N.n('ShaderNodeMapRange',{'interpolation_type':'SMOOTHSTEP'},Value=d,i1=0.,i2=4.5,i3=1.,i4=0.).outputs[0]); pn=N.noise(N.n('ShaderNodeTexCoord').outputs['Object'],.62,2,.42); th=val(N,'pud',2.); pu=N.n('ShaderNodeMapRange',{'interpolation_type':'SMOOTHSTEP'},Value=pn,i1=th,i2=N.math('ADD',th,.035)).outputs[0]; w=N.math('MAXIMUM',w,pu); b,h,k=(p.inputs[q] for q in('Base Color','Roughness','Normal'))
        x=b.links[0].from_socket if b.links else tuple(b.default_value); T.links.new(N.n('ShaderNodeMix',{'data_type':'RGBA','blend_type':'MULTIPLY'},i0=N.math('MULTIPLY',w,.8),i6=x,i7=(.26,.30,.32,1)).outputs[2],b); x=h.links[0].from_socket if h.links else h.default_value; T.links.new(N.n('ShaderNodeMix',{'data_type':'FLOAT'},i0=w,i2=x,i3=.02).outputs[0],h)
        nn=N.math('ADD',N.math('MULTIPLY',pu,.25),N.math('MULTIPLY',N.noise(N.n('ShaderNodeTexCoord').outputs['Object'],5.,2,.5),.35)); bp=N.n('ShaderNodeBump',Strength=N.math('MULTIPLY',w,.45),Distance=.03,Height=nn)
        if k.links: T.links.new(k.links[0].from_socket,bp.inputs['Normal'])
        T.links.new(bp.outputs[0],k)
def crestmat():
    m=bpy.data.materials.new('mo_crest'); m.use_nodes=True; haze(m); N=NT(m.node_tree); p=m.node_tree.nodes['Principled BSDF']; p.inputs['Base Color'].default_value=(.86,.97,.97,1); p.inputs['Roughness'].default_value=.015; p.inputs['IOR'].default_value=1.33; p.inputs['Transmission Weight'].default_value=1.
    T=m.node_tree; c=N.n('ShaderNodeSeparateXYZ',i0=N.n('ShaderNodeTexCoord').outputs['Object']); q=N.n('ShaderNodeCombineXYZ',i0=N.math('ADD',c.outputs[0],val(N,'cr')),i1=c.outputs[1]).outputs[0]; n=N.math('ADD',N.noise(q,3.0,2,.5),N.math('MULTIPLY',N.noise(q,12.,3,.6),.35)); T.links.new(N.n('ShaderNodeBump',Strength=.17,Distance=.05,Height=n).outputs[0],p.inputs['Normal'])
    f=attr(N,'foam','GEOMETRY'); k=N.math('ADD',N.math('MULTIPLY',N.noise(q,16.,4,.65),.62),N.math('MULTIPLY',N.noise(q,4.5,2,.5),.38)); k=N.n('ShaderNodeMapRange',{'interpolation_type':'SMOOTHSTEP'},Value=k,i1=N.math('SUBTRACT',.74,N.math('MULTIPLY',f,.26)),i2=N.math('SUBTRACT',.90,N.math('MULTIPLY',f,.26)),i3=0.,i4=.62).outputs[0]
    out=next(o for o in T.nodes if o.type=='OUTPUT_MATERIAL'); T.links.new(N.n('ShaderNodeMixShader',i0=k,i1=p.outputs[0],i2=N.n('ShaderNodeBsdfDiffuse',Color=(.80,.90,.90,1)).outputs[0]).outputs[0],out.inputs[0]); return m
def dimmer(O,name,k,e):
    """O 의 재질 name 을 베껴 밝기를 값 k 로 돌린다"""
    m=M[name].copy(); m.name='mo_'+name+k; N=NT(m.node_tree); m.node_tree.links.new(val(N,k,e),m.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'])
    for o in O:
        for i,q in enumerate(o.data.materials):
            if q and q.name==M[name].name: o.data.materials[i]=m
# ---- 물결: 못 전체의 파동방정식. 잠기고 떠오르는 물체의 수면 단면이 바뀌는 만큼 물이 밀린다
def blur(a,n=2):
    for _ in range(n): a=(np.roll(a,1,0)+np.roll(a,-1,0)+2*a)/4; a=(np.roll(a,1,1)+np.roll(a,-1,1)+2*a)/4
    return a
def waves(C,N):
    dx=.04; x=np.arange(POOL[0],POOL[1]+.02,dx); y=np.arange(POOL[2],POOL[3]+.02,dx); x[-1],y[-1]=POOL[1],POOL[3]; X,Y=np.meshgrid(x,y); r=np.hypot(X-cx,Y-cy); sh=X.shape
    o=bpy.data.objects['kei_isl']; me=o.data; v=np.empty(len(me.vertices)*3,'f4'); me.vertices.foreach_get('co',v); v=v.reshape(-1,3); u_=np.zeros(len(v),bool); l=np.empty(len(me.loops),'i4'); me.loops.foreach_get('vertex_index',l); u_[l]=True; v=v[u_]; Z=np.full(sh,-9.,'f4'); i=np.clip(((v[:,0]-x[0])/dx).round().astype(int),0,sh[1]-1); j=np.clip(((v[:,1]-y[0])/dx).round().astype(int),0,sh[0]-1); np.maximum.at(Z,(j,i),v[:,2]); mk=blur((Z>-5)*1.,1)>.3; Zs=blur(np.where(Z>-5,Z,1.),2); foot=blur(mk*1.,30)>.86
    def pierce(j,u):
        """팔이 수면을 지나는 자리, 손끝이 수면 위로 나온 높이, 그 자리의 굵기"""
        K=[np.array([np.interp(u*SEC,C.tT,C.tr[j][:,k,i]) for i in range(3)]) for k in(3,2,1,0)]; K.append(np.array([*ROB[j],dzr(j,u)+.02])); P=K[0]; w=.10
        for n,(a,b) in enumerate(zip(K,K[1:])):
            if a[2]>WL>=b[2]: P=b+(a-b)*(WL-b[2])/(a[2]-b[2]); w=(.11,.11,.13,.20)[n]
        else: P,w=(K[-1],.30) if K[-1][2]>WL else (P,w)
        return np.hypot(X+OFF[0]-P[0],Y-P[1]),K[0][2]-WL,w
    def cov(u):
        d=dzi(u); c=(foot if d>-.36 else mk&(Zs+d>WL))*1.; cr=np.zeros(sh)
        for q in range(3):
            rr,t,w=pierce(q,u)
            if t>0: cr=np.maximum(cr,S(.03,-.03,rr-w*min(.6+t*2,1)))
        t=dzc(u)
        if t>-1.51:
            for a in(.75,3.62,5.): c=np.maximum(c,S(.02,-.02,np.hypot(X-cx-2.67*math.cos(a),Y-cy-2.67*math.sin(a))-.25))
        if t>-.83: c=np.maximum(c,S(-.83,-.70,t)*S(.41,.37,abs(r-2.67)))
        for q,a in enumerate(CX_):
            if dzp(q,u)>-2.43: c=np.maximum(c,S(.03,-.03,np.hypot(X+OFF[0]-a,Y-1.45)-.23))
        return blur(c,2),blur(cr,1)
    sub=6; h=np.zeros(sh); w=np.zeros(sh); H=[h.astype('f4').copy()]; c0,r0_=cov(0.); dt=1/24/sub; rn=np.random.RandomState(3); c2=(2.1/dx)**2; ed=np.ones(sh)
    for f in range(N):
        for q in range(sub):
            u=(f+(q+1)/sub)/N; c1,r1=cov(u); dc=c1-c0; c0=c1; h+=np.where(dc>0,.060,.045)*dc+np.where(r1>r0_,.32,.05)*(r1-r0_); r0_=r1
            for g_ in range(3):                     # 손이 뚫기 직전 수면이 부풀었다가, 나오는 순간 놓여 고리 물결로 퍼진다. 팔이 오르는 동안에는 둘레가 잘게 끓는다
                rr,t,_=pierce(g_,u)
                if -.75<t<0: h=np.maximum(h,.13*float(S(-.75,-.05,t))*np.exp(-(rr/.28)**2))
                ta=u*SEC-C.te[g_][3]
                if .36<ta<.36+4*dt: h-=.028*np.exp(-(rr/.24)**2)          # 왕관이 도로 떨어지며 한 번 더
                if 0<t<2.6: h+=blur((rn.rand(*sh)-.5)*S(.46,.16,rr),1)*.050*s1(2.6,1.2,t)
            p=pour(u)*s1(-.80,-.7,dzc(u))
            if p>0: h+=blur((rn.rand(*sh)-.5)*(S(3.10,3.16,r)*S(3.42,3.30,r)+S(2.28,2.2,r)*S(1.95,2.05,r)),1)*.030*p
            if u<.40: h+=blur((rn.rand(*sh)-.5)*np.clip(blur((abs(Zs+dzi(u)-WL)<.10)&mk,2),0,1),1)*.012
            g=np.pad(h,1,'edge'); lap=g[2:,1:-1]+g[:-2,1:-1]+g[1:-1,2:]+g[1:-1,:-2]-4*h; w+=(c2*lap)*dt; w*=1-1.1*dt; h+=w*dt; g=np.pad(w,1,'edge'); w+=.024*(g[2:,1:-1]+g[:-2,1:-1]+g[1:-1,2:]+g[1:-1,:-2]-4*w); h-=h.mean()
        H.append(h.astype('f4').copy())
    return X,Y,r,np.arctan2(Y-cy,X-cx),H
pour=lambda u:s1(.45,.55,u)*(1-s1(.74,.89,u))
def grid(C,name,k,n,m,wrap=False):
    me=bpy.data.meshes.new(name); me.vertices.add(k*n); i=np.arange(k*n).reshape(k,n); j=np.concatenate([i,i[:,:1]],1) if wrap else i; f=np.stack([j[:-1,:-1],j[:-1,1:],j[1:,1:],j[1:,:-1]],-1).reshape(-1,4); me.loops.add(f.size); me.loops.foreach_set('vertex_index',f.ravel().astype('i4')); me.polygons.add(len(f)); me.polygons.foreach_set('loop_start',np.arange(0,f.size,4)); me.update(calc_edges=True); me.polygons.foreach_set('use_smooth',np.ones(len(f),bool)); me.materials.append(m); return me,f
def clear_haze():
    """비치는 재질(유리, 비)이 거리를 겹쳐 더하지 않게 한다"""
    for m in bpy.data.materials:
        if m.node_tree and not m.name.startswith('dome_') and(any(n.type=='BSDF_TRANSPARENT' for n in m.node_tree.nodes) or any(n.type=='BSDF_PRINCIPLED' and n.inputs['Alpha'].links for n in m.node_tree.nodes)): [m.node_tree.nodes.remove(n) for n in list(m.node_tree.nodes) if n.type=='GROUP' and n.node_tree and n.node_tree.name=='Haze']
def setup(C):
    clear_haze()
    G.clear(); D=bpy.data.objects; Fz=C.F.translation.z; O=lambda *n:[o for o in D if any(o.name.lstrip('0').startswith(q) for q in n)]; new=lambda n,me,lg='int':C.new(n,me,lg); r4=lambda c:np.hypot(c[:,0]-BX,c[:,1]-BY)
    # --- 앞 방: 가라앉는 것
    C.isl=C.keep(O('kei_isl','kei_iskirt','kei_irim','kei_ibase','kei_iled','kei_ifoot','kei_mouthf','kei_rain2')); C.rain=C.keep(O('kei_strings')); C.only(C.isl+C.rain,'A'); [o.__setitem__('sub',1.) for o in C.isl]
    loc=lambda o:C.inv@o.matrix_world.translation; inp=lambda q:POOL[0]-.2<q.x<POOL[1]+.2 and POOL[2]-.2<q.y<POOL[3]+.2 and q.z<.4; C.rocks=C.keep(C.only([o for o in D if o.type=='EMPTY' and inp(loc(o))],'A'))
    rim=lambda c:(c[:,0]>38.7)&(c[:,0]<51.75)&(c[:,1]>.7)&(c[:,1]<10.85)&(c[:,2]<.2); C.rim=C.keep(C.only([q for q in(C.split(D['r3'],'mo_rim',rim),C.split(D['r3g'],'mo_rimg',rim)) if q],'A'))
    dimmer([q for q in C.rim if q.name.startswith('mo_rimg')],'kei_lt','rimE',5.); C.rip=D['kei_rip']; me=C.rip.data; v=np.empty(len(me.vertices)*3,'f4'); me.vertices.foreach_get('co',v); C.rco=v.reshape(-1,3).copy(); C.rr=np.hypot(C.rco[:,0]-cx,C.rco[:,1]-cy)
    C.only([o for o in D if o.type=='LIGHT' and o.data.type!='SUN' and 82<loc(o).x<200],'B')      # 앞 방 정지 화면은 먼 방의 불을 끄고 찍었다(act.py trim)
    # --- 다음 방: 고리, 로봇, 기둥, 천장
    ring=lambda c:(r4(c)<3.2)&(c[:,2]<1.02); C.ring=[q for q in(C.split(D[n],'mo_ring_'+n,ring) for n in('r4','r4s','r4g')) if q]+O('kei_puck','kei_bt','kei_pt','kei_mach','kei_flk','kei_tray','kei_hero','kei_gate')+[o for o in D if o.type=='EMPTY' and math.hypot(loc(o).x-BX,loc(o).y-BY)<.6 and loc(o).z<.6]
    ped=O('kei_ped'); C.rob=[]
    for j,(a,b) in enumerate(ROB): L=[D[f'0kei_rob{j}_l{i}'] for i in range(6)]; P=[D[f'kei_rob{j}b'],min(ped,key=lambda o:(lambda q:math.hypot(q[:,0].mean()-a,q[:,1].mean()-b))(C.bounds(o)))]; C.rob.append((L,P))
    C.col=[[q for q in(C.split(D[n],f'mo_col{i}_{n}',lambda c,x=x:(abs(c[:,0]-x)<.33)&(abs(c[:,1]-1.45)<.33)&(c[:,2]<2.7)) for n in('r4s','r4g')) if q] for i,x in enumerate(CX_)]
    C.mob=O('kei_mob')+[C.split(D['r4s'],'mo_rods',lambda c:(abs(r4(c)-2.72)<.05)&(c[:,2]>2.3))]; C.hoop=[C.split(D['r4s'],f'mo_hoop{i}',lambda c,q=q:(r4(c)>q-.012)&(r4(c)<q+.047)&(c[:,2]>2.88)&(c[:,2]<3.40)) for i,q in enumerate((3.55,3.85,4.15,4.45,4.75))]; C.hoop=[q for q in C.hoop if q]
    C.kio=[o for o in O('kio') if o.type=='MESH' and 64<C.bounds(o)[:,0].mean()<67]; dimmer(O('kei_mobl'),'kei_lwarm','mobE',7.)
    C.bed=[o for o in O('bed') if o.type=='MESH' and 65.8<C.bounds(o)[:,0].mean()<68.6 and 10.6<C.bounds(o)[:,1].mean()<11.4]+[o for o in D if o.type=='EMPTY' and o.instance_collection and 65.8<loc(o).x<68.6 and 10.6<loc(o).y<11.4]; print('안내대',len(C.kio),'화분',len(C.bed))
    for o in list(C.bed): d=o.copy(); bpy.context.scene.collection.objects.link(d); C.only([d],'A')      # 앞 방에서 문 너머로 보이는 화분은 그 자리에
    C.keep(C.bed); gl=min((o for o in D if o.type=='LIGHT' and o.data.type=='AREA' and abs(loc(o).x-BX)<.1 and abs(loc(o).y-BY)<.1 and loc(o).z>3.),key=lambda o:-loc(o).z); C.gl=C.dup([gl])[0]; C.gl.data=gl.data.copy(); C.glE=gl.data.energy
    al=C.kio+C.ring+sum([a+b for a,b in C.rob],[])+sum(C.col,[]); C.keep(al+C.mob+C.hoop); C.wets=al
    for a,(L,P) in enumerate(C.rob):
        g=C.base[L[0]]; q=[(g.inverted()@C.base[L[i]]).to_3x3() for i in(1,2,3)]; L_=[math.atan2(m[1][2],m[1][1]) for m in q]; L_[2]=math.pi; op=(C.base[L[3]].inverted()@C.base[L[4]]).translation.x; C.__dict__.setdefault('q',[]).append((L_,op)); print('로봇',a,[round(v,2) for v in L_],round(op,3))
    # --- 벽: 물 지도와 물벽을 타일로 나누고, 다음 방 벽 타일을 떼어 낸다
    # 물 지도 조각의 뒷면이 재활용 타일이다: 조각(앞면)과 타일(뒷면)을 한 몸으로 묶어 세로축으로 돌리고, 두 겹에 똑같이 둔다. 뒤에는 늘 물 지도가 남아 있어 틈으로 검은 벽이 보이지 않는다
    C.tB={}; C.lt={}; C.fc={}; C.cov={}; w3=D['kei_w3'].data.materials[0]; fm=M['kei_fall']; r4o=D['r4']; blk=M['r_blk']; U=lambda y:(10.8-y)/6.25; V=lambda z:(z-.2)/2.8
    def piece(name,y0,y1,z0,z1,x):
        """(y0..y1, z0..z1) 자리의 물 지도와 물벽. x 는 다음 방 좌표"""
        me=bpy.data.meshes.new(name); P,f,uv,mi=[],[],[],[]
        for a,b,c,d,m in((4.55,10.8,.2,3.,0),(.75,4.3,.05,3.05,1)):
            a,b,c,d=max(a,y0),min(b,y1),max(c,z0),min(d,z1)
            if b-a<.01 or d-c<.01: continue
            n=len(P); P+=[(x,b,c),(x,a,c),(x,a,d),(x,b,d)]; f.append((n,n+1,n+2,n+3)); uv+=[U(b),V(c),U(a),V(c),U(a),V(d),U(b),V(d)]; mi.append(m)
        if not f: return None
        me.from_pydata(P,[],f); me.uv_layers.new(name='UVMap').data.foreach_set('uv',uv); me.materials.append(w3); me.materials.append(fm); me.polygons.foreach_set('material_index',mi); return new(name,me,'glow')
    def slab(name,x0,x1,y0,y1,z0,z1,m,lg='int'): b=MB(); b.b(x0,x1,y0,y1,z0,z1,m); q=b.obj(name); q.matrix_world=C.F; q.lightgroup=lg; return q
    r4o=C.split(r4o,'mo_tw',lambda c:(c[:,0]>68.45)&(c[:,0]<68.815)&(c[:,1]>.89)&(c[:,1]<11.01)&(c[:,2]>.13)&(c[:,2]<3.09))      # 벽 타일만 먼저 떼어 두고 나눈다(큰 물체를 스무 번 자르지 않도록)
    for i in range(20):
        y0,y1=.9+i*TY,.9+(i+1)*TY; tb=C.split(r4o,f'mo_tc{i}',lambda c:(c[:,0]>68.45)&(c[:,0]<68.815)&(c[:,1]>y0-.001)&(c[:,1]<y1+.001)&(c[:,2]>.13)&(c[:,2]<3.09))
        for j in range(6):
            z0,z1=.13+j*TZ,.13+(j+1)*TZ; q=piece('mo_face',y0+.012,y1-.012,z0+.012,z1-.012,WX-.003)
            if q: C.fc[i,j]=C.keep([q])
            e0,e1,e2,e3=y0-(.07 if i==0 else 0),y1+(.07 if i==19 else 0),z0-(.05 if j==0 else 0),z1+(.04 if j==5 else 0); C.cov[i,j]=C.keep(C.only([q for q in(slab('mo_cov',WX+.0155,WX+.019,e0,e1,e2,e3,blk),piece('mo_covm',e0,e1,e2,e3,WX+.012)) if q],'B'))
            t=C.split(tb,f'mo_tb{i}_{j}',lambda c:(c[:,2]>z0-.001)&(c[:,2]<z1+.001)) if tb else None
            if t: C.tB[i,j]=C.keep([t])
            else: C.lt[i,j]=C.keep([slab('mo_lt',WX-.008,WX,y0+.002,y1-.002,z0+.002,z1-.002,M['kei_wsoft'],'glow')])
        if tb: D.remove(tb)
    D.remove(r4o)
    for (i,j),q in C.tB.items():                    # 앞 방에서 문 너머로 보이는 다음 방의 벽은 그대로 있는다
        if i>=16: d=q[0].copy(); bpy.context.scene.collection.objects.link(d); C.only([d],'A')
    a=np.linspace(0,2*math.pi,128,endpoint=False); me=bpy.data.meshes.new('mo_dmap'); me.from_pydata([(WX+.004,WY+1.26*math.cos(q),WZ+1.26*math.sin(q)) for q in a],[],[tuple(range(128))]); me.uv_layers.new(name='UVMap').data.foreach_set('uv',[k for q in a for k in(U(WY-1.26*math.cos(q)),V(WZ+1.26*math.sin(q)))]); me.materials.append(w3); C.dmap=C.keep([new('mo_dmap',me,'glow')]); C.disc=C.keep(O('kei_circd','kei_lx.003','kei_lx.004'))      # 둥근 화면: 앞면은 물 지도, 돌면 순환 화면
    C.old=C.keep(C.only([D['kei_w3'],D['kei_fallw']],'A')); C.post=C.keep([slab('mo_post',52.+OFF[0]-.05,52.+OFF[0]+.05,-.03,.03,.02,2.72,M['r_oak'])])
    wall=C.disc+C.dmap+C.post+sum([sum(q.values(),[]) for q in(C.fc,C.tB,C.lt)],[]); C.dup(wall+C.bed)
    # --- 물막과 물줄기
    m=fallmat(); C.NA=900; C.NV=16; C.cu=[]
    for s in(1,-1):
        me,f=grid(C,'mo_curt',C.NV,C.NA,m,True); a=np.arange(C.NA)*2*math.pi/C.NA; U=np.stack([np.broadcast_to(a*3.05,(C.NV,C.NA)),np.broadcast_to(np.linspace(0,.8,C.NV)[:,None],(C.NV,C.NA))],-1); u=U.reshape(-1,2)[f.ravel()].reshape(-1,4,2).copy(); w=u[...,0].max(1)-u[...,0].min(1)>9; u[w]=np.where(u[w]*[1,0]<1,u[w]+[2*math.pi*3.05,0],u[w])*1.; u[w,:,1]=U.reshape(-1,2)[f.ravel()].reshape(-1,4,2)[w,:,1]; me.uv_layers.new(name='UVMap').data.foreach_set('uv',u.astype('f4').ravel()); me.attributes.new('q','FLOAT','POINT'); C.cu.append((s,new('mo_curt',me)))
    C.ND=30; me,f=grid(C,'mo_drip',C.ND*2,14,m); k=f[:,0]//14; bad=k%2==1; b=bmesh.new(); b.from_mesh(me); b.faces.ensure_lookup_table(); bmesh.ops.delete(b,geom=[b.faces[i] for i in np.nonzero(bad)[0]],context='FACES_ONLY'); b.to_mesh(me); b.free(); l=np.empty(len(me.loops),'i4'); me.loops.foreach_get('vertex_index',l); me.uv_layers.new(name='UVMap').data.foreach_set('uv',np.stack([(l//14//2)*7.31+(l//14%2)*.02,(l%14)/13*1.2],-1).astype('f4').ravel()); me.attributes.new('q','FLOAT','POINT'); C.dr=new('mo_drip',me)
    ns=3*(2+len(SK)); me,f=grid(C,'mo_spill',ns*SV,SA,m); k=f[:,0]//SA; b=bmesh.new(); b.from_mesh(me); b.faces.ensure_lookup_table(); bmesh.ops.delete(b,geom=[b.faces[i] for i in np.nonzero(k%SV==SV-1)[0]],context='FACES_ONLY'); b.to_mesh(me); b.free(); l=np.empty(len(me.loops),'i4'); me.loops.foreach_get('vertex_index',l); me.uv_layers.new(name='UVMap').data.foreach_set('uv',np.stack([l%SA/SA*1.1+(l//SA//SV)*3.37,(l//SA%SV)/SV*.5],-1).astype('f4').ravel()); me.attributes.new('q','FLOAT','POINT'); C.sp=new('mo_spill',me)
    C.tT=np.linspace(0,SEC,337); C.tr=[np.array([[tuple(p) for p in robpose(C,j,t/SEC)[2]] for t in C.tT]) for j in range(3)]; C.te=[[float(C.tT[int(np.argmax(C.tr[j][:,k,2]>WL+(.02 if k==3 else .05)))]) for k in range(4)] for j in range(3)]; print('수면을 뚫는 장',[[round(t*24,1) for t in q] for q in C.te])
    C.wat=[c[1] for c in C.cu]+[C.dr,C.sp]; [setattr(o,'visible_shadow',False) for o in C.wat]
    tm=bpy.data.materials.new('mo_trough'); tm.use_nodes=True; haze(tm); q=tm.node_tree.nodes['Principled BSDF']; q.inputs['Base Color'].default_value=(.01,.05,.055,1); q.inputs['Roughness'].default_value=.02; q.inputs['Alpha'].default_value=.75; b=MB(); b.lathe((BX,BY,0),[(2.352,.912),(2.998,.912)],tm,192); C.tro=b.obj('mo_tro',0,True); C.tro.matrix_world=C.F; C.tro.lightgroup='int'; C.keep([C.tro])
    [under(m,Fz) for o in al+C.isl for m in(o.data.materials if o.data and hasattr(o.data,'materials') else ())]
    me,_=grid(C,'mo_crest',CV,CA,crestmat()); me.attributes.new('foam','FLOAT','POINT'); C.cr=new('mo_crest',me); C.cr.visible_shadow=False; C.dup(al+C.mob+C.hoop+C.wat+[C.tro,C.cr]); C.D=[(d,o) for d,o in C.D]; [d.__setitem__('sub',0.) for d,o in C.D if o not in al]
    fu=np.linspace(0,1,400); first=lambda z,b,f:next(x for x in fu if x>b and z+f(x)<3.06); C.hit=[(2.72,first(2.36,MOB[0],lambda x:.98*(1-HEAVE(*MOB,x))))]+[(r0,first(2.90+.03*i,HOOP[0]+.03*i,lambda x:.46*(1-HEAVE(HOOP[0]+.03*i,HOOP[1]+.03*i,x)))) for i,r0 in enumerate((3.57,3.87,4.17,4.47,4.77))]; print('천장에 닿는 때',[round(b,2) for a,b in C.hit])
    # --- 물과 물밑
    pool(C); wetfloor(C); X,Y,C.wr,C.wa,C.H=waves(C,round(SEC*24)); C.wX,C.wY=X,Y; k,n=X.shape; me,_=grid(C,'mo_water',k,n,M['kei_pool']); C.w=C.only([new('mo_water',me)],'A')[0]; C.w.visible_shadow=False; D.remove(D['kei_water'])
    dm=bpy.data.materials.new('mo_deep'); dm.use_nodes=True; haze(dm); q=dm.node_tree.nodes['Principled BSDF']; q.inputs['Base Color'].default_value=hexc('#03191c'); q.inputs['Roughness'].default_value=1; q.inputs['Specular IOR Level'].default_value=0; b=MB(); x0,x1,y0,y1=POOL; b.add([(x0,y0,PIT),(x1,y0,PIT),(x1,y1,PIT),(x0,y1,PIT),(x0,y0,.10),(x1,y0,.10),(x1,y1,.10),(x0,y1,.10)],[(0,1,2,3),(4,5,1,0),(5,6,2,1),(6,7,3,2),(7,4,0,3)],dm); q=b.obj('mo_pit'); q.matrix_world=C.F; q.lightgroup='int'; C.pit=C.keep(C.only([q],'A')); under(M['kei_slate'],Fz); C.plat=C.keep(C.only([slab('mo_plat',x0,x1,y0,y1,-.03,.0193,M['kei_slate'])],'A')); C.plat[0]['sub']=1.       # 고리를 싣고 올라오는 못 바닥: 다 올라오면 둘레의 돌바닥과 한 면이 되고, 물은 밖으로 밀려난다
    for n in('RB_floor','cm_floor','B_OPEN8'):
        o=D[n]; d=o.copy(); d.data=o.data.copy(); d.name='mo_'+n; bpy.context.scene.collection.objects.link(d); C.A.add(d); C.B.add(o); X_=(C.inv@o.matrix_world).inverted(); b=bmesh.new(); b.from_mesh(d.data)
        for p,v in(((x0,0,0),(1,0,0)),((x1,0,0),(1,0,0)),((0,y0,0),(0,1,0)),((0,y1,0),(0,1,0))): bmesh.ops.bisect_plane(b,geom=b.verts[:]+b.edges[:]+b.faces[:],plane_co=X_@Vector(p),plane_no=X_.to_3x3()@Vector(v))
        Y_=X_.inverted(); g=[q for q in b.faces if (lambda c:x0<c.x<x1 and y0<c.y<y1 and abs(q.normal.normalized().z)>.5)(Y_@q.calc_center_median())]; bmesh.ops.delete(b,geom=g,context='FACES'); b.to_mesh(d.data); b.free(); print('못 자리를 도려냄',n,len(g))
def robpose(C,j,u):
    a,b=RISE[j]; z=dzr(j,u) if u<1 else 0.; (q1,q2,q3),op=C.q[j]; g=C.base[C.rob[j][0][0]]
    e=[SOFT(a+.34*(b-a),b+.10,u),SOFT(a+.38*(b-a),b+.15,u),SOFT(a+.44*(b-a),b+.19,u)]; s=(-.86+.05*j,.50+.06*j,.10); v=[p+(q-p)*w for p,q,w in zip(s,(q1,q2,q3),e)]; yaw=(-1.0,1.0,-.72)[j]*(1-SOFT(a+.2*(b-a),b+.14,u))
    g=TR((0,0,z))@g@Matrix.Rotation(yaw,4,'Z'); A=g@TR((0,.06,.52)); el=(KI.RL1*math.sin(v[0]),KI.RL1*math.cos(v[0])); W=A@TR((0,el[0]+KI.RL2*math.sin(v[1]),el[1]+KI.RL2*math.cos(v[1])))@RXs(v[2])
    return z,(g,A@RXs(v[0]),A@TR((0,*el))@RXs(v[1]),W,W@TR((op,0,0)),W@TR((-op,0,0))),(A.translation,(A@TR((0,*el))).translation,W.translation,W@Vector((0,0,.30)))
SK=((3,.085,.80,.84,-.05),(2,.080,.45,.74,.0),(1,.120,.60,.82,.03))       # 물막: (마디, 반지름, 벌어지는 빠르기, 물의 양, 높이) 손끝·손목·팔꿈치
SV,SA=13,57
def spill(C,u):
    """수면을 뚫은 자리의 물 왕관과, 손과 팔에 실려 올라왔다가 벌어지며 떨어지는 물막. 떠난 때와 자리마다 던져진 물의 길을 그대로 따른다"""
    t=u*SEC; g=9.8; a=np.linspace(0,2*math.pi,SA)+.9; v=np.linspace(0,1,SV)[:,None]; P=[]; Q=[]; w0=wl(u); T=C.tT
    for j in range(3):
        K=C.tr[j]; n=.55*np.sin(3*a+j)+.45*np.sin(7*a+2*j+1)+.3*np.sin(16*a+j)
        tau=t-C.te[j][3]; c=[float(np.interp(C.te[j][3],T,K[:,3,i])) for i in(0,1)]
        for k,(r0,vr,vz,win,am) in enumerate(((.13,1.05,2.65,.15,.92),(.17,.55,1.75,.24,.85))):      # 왕관 두 겹
            hi=max(tau,0); lo=max(tau-win,0); q_=lo+(hi-lo)*v; V=vz*(1+.20*n); z=w0+V*q_-g/2*q_*q_; r=r0+vr*q_*(1+.12*n); P.append(np.stack([c[0]+r*np.cos(a),c[1]+r*np.sin(a),np.maximum(z,w0-.02)],-1)); Q.append(np.where(z<w0-.012,0,am*(1-.45*v)*float(S(0,.02,tau)*(1-S(.34,.56,tau)))*np.ones(SA)))
        for k,r0,vr,am,dz in SK:
            te=C.te[j][k]; age=v*min(max(t-te,0),.31); t1=np.maximum(t-age,te)[:,0]; X=np.stack([np.interp(t1,T,K[:,k,i]) for i in range(3)],-1); vz=(np.interp(t1+.02,T,K[:,k,2])-np.interp(t1-.02,T,K[:,k,2]))/.04; age=age*(1+.10*n); z=X[:,2:]+dz+.42*vz[:,None]*age-g/2*age*age; r=r0+vr*age
            P.append(np.stack([X[:,:1]+r*np.cos(a),X[:,1:2]+r*np.sin(a),np.maximum(z,w0-.02)],-1)); e=(1-S(te+.16,te+.62,t1))[:,None]; Q.append(np.where(z<w0-.012,0,am*e*(1-.50*v*(1+.3*n))*(t>te)))
    setco(C.sp.data,np.array(P)); C.sp.data.attributes['q'].data.foreach_set('value',np.clip(np.array(Q),0,1).astype('f4').ravel())
CV,CA=25,481
def crest(C,u):
    """물 끝을 덮는 물마루: 폭 1.2m, 높이 5cm. 못 위에서는 수면에 이어지고 돌바닥에서는 앞장서 훑고 지나간다"""
    a=np.linspace(0,2*math.pi,CA); s_=np.linspace(-.60,.60,CV)[:,None]; r=np.maximum(Rf(a,u)+s_,.05); x=cx+r*np.cos(a); y=cy+r*np.sin(a); am=s1(2.6,3.3,R0(u))*(1-s1(.94,.982,u)); n=1+.20*np.sin(9*a+1)+.10*np.sin(21*a+3*R0(u))
    g=np.where(s_>.20,np.exp(-((s_-.20)/.17)**2),np.exp(-((s_-.20)/.42)**2)); x0,x1,y0,y1=POOL; pm=S(-.10,.10,np.minimum(np.minimum(x-x0,x1-x),np.minimum(y-y0,y1-y))); z=.0195+.040*g*am*n+pm*(wl(u)-.0195)*S(-.30,.12,s_)-.05*pm*S(.30,.58,s_)-.012*(1-pm)*S(.45,.60,s_)-.006*S(-.35,-.6,s_)
    o=np.maximum(np.maximum(x-51.55,.45-y),np.maximum(y-11.32,35.-x)); z=np.where((am>0)&(o<.12),z-.5*S(-.06,.10,o),-9.); setco(C.cr.data,np.stack([x+OFF[0],y,z],-1)); C.cr.data.attributes['foam'].data.foreach_set('value',(np.where(s_>.24,np.exp(-((s_-.24)/.11)**2),np.exp(-((s_-.24)/.30)**2))*am*np.clip(.75+.45*nz(a*2+R0(u)*.3),.25,1.2)*np.ones_like(x)).astype('f4').ravel())
def setco(me,P): me.vertices.foreach_set('co',P.astype('f4').ravel()); me.update()
def pose(C,u):
    t=u*SEC; on=0<u<1
    # 비와 하구: 남은 물이 다 떨어지고 끊긴다
    KI.turn(rain=2.4*t,rnl=-24.,rnt=-32.6+9.5*s1(.0,.20,u),fallw=.32*t,mflow=.9*t,mtail=-.2+1.4*s1(.01,.15,u),ripa=1.1*(1-s1(0,.12,u)),ripp=.9*t); C.move(C.rain,TR((0,0,3.2*SOFT(.14,.44,u))))
    d=dzi(u); k=s1(0,.12,u)*(1-s1(.2,.36,u)); P=TR((45.5,5.3,0)); C.move(C.isl,TR((0,0,d))@P@Matrix.Rotation(math.radians(-1.6)*k,4,'Y')@Matrix.Rotation(math.radians(1.1)*k,4,'X')@P.inverted()); C.move(C.rocks,TR((0,0,-1.7*SOFT(.28,.60,u)-(50 if u>.66 else 0)))); C.move(C.rim,TR((0,0,-.18*SOFT(.58,.86,u)))); C.move(C.pit,TR((0,0,-.10*SOFT(.58,.86,u)))); C.move(C.plat,TR((0,0,dzc(u) if u<1 else 0.)))
    # 로봇
    for j,(L,Q_) in enumerate(C.rob):
        z,mm,_=robpose(C,j,u); C.move(Q_,TR((0,0,z)))
        if u<1:
            for o,m in zip(L,mm): o.matrix_world=C.F@m
        else: C.move(L,Matrix.Identity(4))
    C.move(C.ring+[C.tro],TR((0,0,dzc(u) if u<1 else 0.))); zc=dzc(u) if u<1 else 0.
    for i,c in enumerate(C.col): C.move(c,TR((0,0,dzp(i,u) if u<1 else 0.)))
    C.move(C.kio,TR((0,0,-1.6*(1-HEAVE(.58,.92,u)) if u<1 else 0.))); C.move(C.bed,TR((0,0,-.95*(1-HEAVE(.76,.985,u)) if u<1 else 0.))); C.move(C.mob,TR((0,0,.98*(1-HEAVE(*MOB,u))))); [C.move([h],TR((0,0,.46*(1-HEAVE(HOOP[0]+.03*i,HOOP[1]+.03*i,u))))) for i,h in enumerate(C.hoop)]
    wet=1-s1(.78,1.,u)
    for o in C.wets: o['wet']=wet; o.update_tag()
    for d,o in C.D:
        if 'wet' in o: d['wet']=wet; d.update_tag()
    # 고리 둘레의 물막
    g=9.8; a=np.arange(C.NA)*2*math.pi/C.NA; zr=.922+zc; H=max(zr-WL,.001); v=np.linspace(0,1,C.NV)[:,None]; n1=.5+.5*np.sin(a*23+1.3*np.sin(a*7)+.8*np.sin(a*41)); n2=.5+.5*np.sin(a*13+2*np.sin(a*5+1)); ts=.69+.115*(.55*n1+.45*n2); Q=np.clip((.62+.2*n1)*s1(.49,.55,u)*(1-S(-.03,.05,u-ts)*.85)*np.where(zr>WL+.01,1,0),0,1); stop=np.maximum(u-ts-.03,0)*SEC; vt=np.sqrt(.5*g*stop**2/H); Q=np.where(u>ts+.03,.15,Q)
    for s,o in C.cu:
        r=(3.052 if s>0 else 2.298)+s*(.012+(.15+.16*n2)*math.sqrt(2*H/g)*v); z=zr-H*v*v+.004; me=o.data; setco(me,np.stack([BX+r*np.cos(a),BY+r*np.sin(a),np.broadcast_to(z,r.shape)],-1)); q=np.clip(Q*(1-.45*v*(1.2-Q)),0,1)*(v>=vt-.02)*(vt<1); me.attributes['q'].data.foreach_set('value',q.astype('f4').ravel()); o.hide_viewport=False
    C.move([C.tro],TR((0,0,zc-.056*s1(.70,.88,u) if u<1 else -.3)))
    # 팔에서 떨어지는 물줄기
    P=[]; q=[]; w0=wl(u); T=C.tT
    for j in range(3):
        K=C.tr[j]; rn=np.random.RandomState(40+j)
        for i in range(10):
            w=rn.rand(); f_=rn.rand(); n0,n1_=((1,2) if i<6 else (0,1) if i<8 else (2,3)); pt=lambda t_:np.array([np.interp(t_,T,K[:,n0,c]*(1-f_)+K[:,n1_,c]*f_) for c in range(3)]); d_=np.array((rn.rand()*.10-.05,rn.rand()*.10-.05,-.06)); zz=K[:,n0,2]*(1-f_)+K[:,n1_,2]*f_-.06; tb=float(T[int(np.argmax(zz>WL+.05))]); te=tb+.14+.30*w; p=pt(t)+d_
            top=p[2]-g/2*max(t-te,0)**2; on_=tb<t and top>w0; yy=np.linspace(0,1,14); zq=top+(w0-.01-top)*yy; wd=(.017+.013*rn.rand())*(1-.55*yy); fq=(float(S(tb,tb+.05,t)) if on_ else 0.)*(1-.40*yy)
            for sd in(-1,1): P.append(np.stack([p[0]-sd*wd*.75,p[1]-sd*wd*.65,zq],-1)); q.append(fq)
    setco(C.dr.data,np.array(P)); C.dr.data.attributes['q'].data.foreach_set('value',np.array(q,'f4').ravel()); spill(C,u); crest(C,u)
    # 못의 수면
    if u<1:
        f=min(u*(len(C.H)-1),len(C.H)-1.001); i=int(f); h=C.H[i]*(1-f+i)+C.H[i+1]*(f-i); h=np.tanh(h/.14)*.14*(1-.55*s1(.62,.80,u)); dd=np.maximum(C.wr-Rf(C.wa,u),0); h=h+s1(DR[0],DR[0]+.08,u)*.016*np.exp(-dd/.9)*np.sin(dd*9.); setco(C.w.data,np.stack([C.wX,C.wY,wl(u)+h],-1))
    turn(see=s1(0,.05,u),ft=2.6*t,wR=R0(u),wK=(s1(DR[0],DR[0]+.03,u)*(1-s1(.88,.995,u))) if on else 0.,pud=2. if u<.6 or u>.985 else .50+.30*max((u-.80)/.185,0)**1.3,cr=1.2*t,rimE=5.*(1-s1(.50,.66,u)),mobE=7.*(s1(MOB[0]+.09,MOB[0]+.30,u) if u<1 else 1.))
    # 벽
    q=cellprog(u); HID=TR((0,0,-50)); C.move(C.old[:1],TR((-.128*s1(.28,.52,u),0,0))); C.move(C.old[1:],TR((-.028*s1(.28,.52,u),0,0)))
    for (i,j),c in C.cov.items():
        k=q[i,j]; a=SOFT(0,1,k)*math.pi; T_=TR((WX,.9+(i+.5)*TY,0)); (i,j) in C.fc and C.move(C.fc[i,j],T_@Matrix.Rotation(a,4,'Z')@T_.inverted() if 0<k<1 else HID)
        B_=C.tB.get((i,j)); C.move(B_ or C.lt[i,j],T_@Matrix.Rotation(a-math.pi,4,'Z')@T_.inverted() if (0<k<1 or(B_ and k>0)) else HID); C.move(c,HID if k>=.99 else TR((0,0,0)))
    T_=TR((WX,WY,0)); a=(HEAVE(*DISC,u)-1)*math.pi if u<1 else 0.; C.move(C.disc+C.dmap,T_@Matrix.Rotation(a,4,'Z')@T_.inverted() if u>DISC[0] else HID); u>.985 and C.move(C.dmap,HID); C.move(C.post,TR((0,ye(u),0)) if DOOR[0]<u<DOOR[1]+.01 else HID)
    # 천장: 띠와 고리가 뚫는 자리에서 거울 물결이 퍼지고, 흰 천장이 밀려날 때는 끝이 말려 올라간다
    dz=np.zeros(len(C.rr))
    for r0,u0 in C.hit:
        t_=(u-u0)*SEC
        if 0<t_<.9:
            for sg in(1,-1): e=(C.rr-r0)*sg-1.7*t_; dz-=.026*math.exp(-t_/.24)*min(t_/.05,1)*np.cos(2*math.pi*e/.46)*np.exp(-(e/.42)**2)
    if u>.62: dz+=.24*min(Rc(u)/.4,1)*np.clip(1-np.maximum(C.rr-Rc(u),0)/.42,0,1)**2
    co=C.rco.copy(); co[:,2]+=dz; setco(C.rip.data,co); C.rip.visible_shadow=u<.5; C.gl.data.energy=C.glE*s1(.48,.72,u)
def layer(C,l): pass
