"""한국개발연구원(KDI): 정책의 무게를 재는 곳. 놋쇠, 짙은 남색 벨벳, 검은 화강석. 배치와 사물은 창작
 0 공공투자관리센터: 양팔저울. 사업 모형의 무게에 추 셋(경제성=놋쇠, 정책성=남색 칠, 지역균형=흰 대리석)을 차례로 얹으면 저울대가 수평에 선다
 1 경제전망실: 유리관 물 모형. 유가 밸브가 열리면 소비 탱크가 바로 내려가고, 반도체 물은 긴 나선관을 돌아 늦게 도착해 다시 끌어올린다
 2 글로벌·북한경제연구실: 어두운 산악 지형. 네모난 촬영 창이 한 줄씩 훑고 지나간 자리에 불빛이 남고, 그 자리를 내려다본 흑백 사진이 뒤쪽 라이트박스에 한 장씩 켜진다(지형은 지어낸 땅)"""
from real import *
import tex_kdi as TK
PI=math.pi; TAU=2*PI; T4=Matrix.Translation; R4=Matrix.Rotation; T=12.
ACT={0:12,1:12,2:12}                                              # 동작 한 바퀴(초)
LABS=[('balance',(1.5,13.0,1.62),(9.077,7.866,1.30),19),('outlook',(19.4,13.0,1.62),(27.096,7.65,1.251),20),('north',(37.95,12.75,1.84),(43.86,7.76,.91),19.3)]
WM=(1,.86,.68); NW=(1,.93,.84); CO=(.70,.82,1)                    # 전시 조명 색: 따뜻한 빛, 흰빛, 찬빛
YA,YB,ZC,ZP=11.2,14.8,3.5,3.02                                   # 통로 양옆, 방 천장, 통로 천장 살
BR,BS,BD,GR,VE,CE,LED='kdi_br','kdi_bs','kdi_bd','kdi_gr','kdi_vel','kdi_cei','kdi_led'
sm=I.smooth
# ================================================================ 메시 도구
class NB:
    """넘파이 메시 빌더: 큰 격자, 관, 돌림꼴"""
    def __init__(s): s.V=[];s.F=[];s.MI=[];s.U=[];s.ms=[];s.n=0
    def add(s,V,F,m,uv=None):
        V=np.asarray(V,'f8').reshape(-1,3); F=np.asarray(F,'i8')
        if m not in s.ms: s.ms.append(m)
        s.V.append(V); s.F.append(F+s.n); s.MI.append(np.full(len(F),s.ms.index(m),'i4')); s.U.append(np.zeros((F.size,2)) if uv is None else np.asarray(uv,'f8')[F.ravel()]); s.n+=len(V)
    def grid(s,P,m,wu=False,wv=False,uv=None,flip=False):
        a,b,_=P.shape; i,j=np.meshgrid(np.arange(a if wu else a-1),np.arange(b if wv else b-1),indexing='ij'); i,j=i.ravel(),j.ravel(); q=lambda i,j:(i%a)*b+j%b
        F=np.stack([q(i,j),q(i+1,j),q(i+1,j+1),q(i,j+1)],1); s.add(P.reshape(-1,3),F[:,::-1] if flip else F,m,uv)
    def tube(s,P,r,m,n=10,cap=True,us=None,closed=False):
        P=np.asarray(P,'f8'); K=len(P); r=np.broadcast_to(np.asarray(r,'f8'),(K,)); d=np.gradient(P,axis=0)
        if closed: d=np.roll(P,-1,0)-np.roll(P,1,0)
        d/=np.linalg.norm(d,axis=1,keepdims=True)+1e-12; u=np.cross(d[0],(0,0,1.)); u=u if np.linalg.norm(u)>1e-3 else np.array([1.,0,0]); a=np.arange(n)*TAU/n; c,q=np.cos(a),np.sin(a); O=np.empty((K,n,3))
        for i in range(K): u=u-d[i]*(u@d[i]); u/=np.linalg.norm(u)+1e-12; w=np.cross(d[i],u); O[i]=P[i]+r[i]*(c[:,None]*u+q[:,None]*w)
        s.grid(O,m,wu=closed,wv=True,uv=None if us is None else np.stack([np.repeat(np.asarray(us,'f8'),n),np.zeros(K*n)],1))
        if cap and not closed: s.add(O[0],[np.arange(n)[::-1]],m); s.add(O[-1],[np.arange(n)],m)
    def lathe(s,c,prof,m,n=64,rf=None,ax='z'):
        """prof: (r,h). ax: 도는 축. rf(각,h)=반지름 배율"""
        a=np.arange(n)*TAU/n; O=[]
        for r,z in prof:
            k=np.ones(n) if rf is None else rf(a,z); x,y,h=r*k*np.cos(a),r*k*np.sin(a),np.full(n,z); q={'z':(x,y,h),'y':(x,h,-y),'x':(h,x,y)}[ax]; O.append(np.stack(q,-1)+np.asarray(c))
        s.grid(np.stack(O,1),m,wu=True)
    def bar(s,P,nrm,w,h,m,ch=.18):
        """납작한 띠 막대: P 를 따라가며 단면 w(옆, nrm 방향) x h. 모서리를 딴다"""
        P=np.asarray(P,'f8'); d=np.gradient(P,axis=0); d/=np.linalg.norm(d,axis=1,keepdims=True); N_=np.asarray(nrm,'f8'); up=np.cross(N_,d); up/=np.linalg.norm(up,axis=1,keepdims=True); w,h=np.broadcast_to(w,len(P)),np.broadcast_to(h,len(P)); c=ch*np.minimum(w,h); O=[]
        for a,b,ka,kb in((1,1,1,0),(1,1,0,1),(-1,1,0,1),(-1,1,1,0),(-1,-1,1,0),(-1,-1,0,1),(1,-1,0,1),(1,-1,1,0)): O.append(P+N_*((a*(w/2-ka*c)))[:,None]+up*((b*(h/2-kb*c)))[:,None])
        O=np.stack(O,1); s.grid(O,m,wv=True); s.add(O[0],[np.arange(8)[::-1]],m); s.add(O[-1],[np.arange(8)],m)
    def ball(s,c,r,m,n=20): a=np.linspace(-PI/2,PI/2,n//2+1); s.lathe(c,[(max(1e-5,r*math.cos(q)),r*math.sin(q)) for q in a],m,n)
    def mesh(s,name,smooth=True,sharp=38):
        V=np.concatenate(s.V); me=bpy.data.meshes.new('kdi_'+name); me.vertices.add(len(V)); me.vertices.foreach_set('co',V.astype('f4').ravel()); L=np.concatenate([f.ravel() for f in s.F]); C=np.concatenate([np.full(len(f),f.shape[1]) for f in s.F])
        me.loops.add(len(L)); me.loops.foreach_set('vertex_index',L.astype('i4')); me.polygons.add(len(C)); me.polygons.foreach_set('loop_start',np.concatenate([[0],np.cumsum(C)[:-1]]).astype('i4')); me.polygons.foreach_set('material_index',np.concatenate(s.MI)); me.uv_layers.new(name='UVMap').data.foreach_set('uv',np.concatenate(s.U).astype('f4').ravel())
        for m in s.ms: me.materials.append(M[m])
        me.update(calc_edges=True); me.validate()
        if smooth: me.polygons.foreach_set('use_smooth',[True]*len(me.polygons)); me.set_sharp_from_angle(angle=math.radians(sharp))
        return me
    def out(s,R,name,L=None,glow=False,bevel=0,smooth=True,sharp=38): return put(R,s.mesh(name,smooth,sharp),name,L,glow,bevel)
def put(R,me,name,L=None,glow=False,bevel=0):
    o=bpy.data.objects.new('kdi_'+name,me); bpy.context.scene.collection.objects.link(o); o.matrix_world=R.F@(L or Matrix())
    if glow: o['lg']='glow'
    if bevel: q=o.modifiers.new('b','BEVEL'); q.width=bevel; q.segments=2; q.limit_method='ANGLE'
    return o
def mbo(R,b,name,L=None,bevel=.003,smooth=True,glow=False):
    o=b.obj('kdi_'+name,bevel,smooth); o.matrix_world=R.F@(L or Matrix())
    if glow: o['lg']='glow'
    return o
def arc(cx,cy,r,a0,a1,n=64,z=0.,ry=None): a=np.linspace(math.radians(a0),math.radians(a1),n); return np.stack([cx+r*np.cos(a),cy+(ry or r)*np.sin(a),np.full(n,z)],1)
# ================================================================ 시간
VAL={}
def val(N,k):
    v=N.n('ShaderNodeValue'); VAL.setdefault(k,[]).append(v.outputs[0]); return v.outputs[0]
def setv(k,x):
    for q in VAL.get(k,()): q.default_value=x
def drive(name,f):
    """매 장면마다 f(t) 를 부르는 보이지 않는 물체(재질 값)"""
    o=bpy.data.objects.new('kdi_'+name,None); bpy.context.scene.collection.objects.link(o); I.anim(o,'fn',lambda t:(f(t),Matrix())[1])
def hold(R,k,old):
    """방 k 의 동작은 카메라가 그 방에 있을 때만 움직인다"""
    Fi=R.F.inverted(); cam=lambda:bpy.context.scene.camera; here=lambda:cam() is not None and sum((Fi@cam().location).x>x for x in R.PX)==k
    for q in set(I.ANIM)-old:
        kind,B,a=I.ANIM[q]; I.ANIM[q]=(kind,B,(lambda t,g=a[0]:g(t if here() else I.T0),))
# ================================================================ 재질
def metal(name,col,rough=.2,var=.12,sc=5,dark=.72,stretch=(1,1,1)):
    """손때와 얼룩이 있는 금속"""
    m=mat(name,col,rough,1); N,p=nt(m); v=N.n('ShaderNodeMapping',Vector=N.n('ShaderNodeTexCoord').outputs['Object'],Scale=stretch).outputs[0]; a=N.noise(v,sc,6,.62); b=N.noise(v,sc*11,3,.6); c=hexc(col)
    N.t.links.new(N.math('ADD',rough-var*.6,N.math('MULTIPLY',N.math('ADD',N.math('MULTIPLY',a,.7),N.math('MULTIPLY',b,.5)),var)),p.inputs['Roughness']); N.t.links.new(N.mix(N.n('ShaderNodeMapRange',Value=a,From_Min=.36,From_Max=.62).outputs[0],tuple(x*dark for x in c[:3])+(1,),c),p.inputs['Base Color']); return m
def granite(name,slab=None,r0=.05,r1=.16,val_=1.,scale=1.6,bump=0,joint='#050506',gk=1.2):
    """검은 화강석: 판마다 무늬 자리와 밝기가 다르다"""
    m=mat(name,'#101114',.1,spec=.55); N,p=nt(m); o=N.n('ShaderNodeTexCoord').outputs['Object']; J=None
    if slab:
        q=N.n('ShaderNodeSeparateXYZ',i0=o); row=N.math('FLOOR',N.math('DIVIDE',q.outputs[1],slab[1])); fx=N.math('ADD',N.math('DIVIDE',q.outputs[0],slab[0]),N.math('MULTIPLY',N.math('FLOORED_MODULO',row,2),.5)); fy=N.math('DIVIDE',q.outputs[1],slab[1]); rn=N.n('ShaderNodeTexWhiteNoise',{'noise_dimensions':'3D'},Vector=N.n('ShaderNodeCombineXYZ',i0=N.math('FLOOR',fx),i1=row).outputs[0]); e=lambda v,s:N.math('GREATER_THAN',N.math('ABSOLUTE',N.math('SUBTRACT',N.math('FRACT',v),.5)),.5-.0011/s); J=N.math('MAXIMUM',e(fx,slab[0]),e(fy,slab[1]))
    else: rn=N.n('ShaderNodeTexWhiteNoise',{'noise_dimensions':'1D'},W=N.math('MULTIPLY',N.n('ShaderNodeNewGeometry').outputs['Random Per Island'],91.7))
    v=N.n('ShaderNodeVectorMath',{'operation':'ADD'},i0=o,i1=N.n('ShaderNodeVectorMath',{'operation':'SCALE'},i0=rn.outputs['Color'],Scale=9.).outputs[0]).outputs[0]; x=N.n('ShaderNodeTexImage',{'projection':'BOX','projection_blend':.1},Vector=N.n('ShaderNodeMapping',Vector=v,Scale=(1/scale,)*3).outputs[0]); x.image=bpy.data.images.load(I.TX+'kdi_gran.jpg',check_existing=True)
    c=N.n('ShaderNodeHueSaturation',Value=N.math('MULTIPLY',val_,N.math('ADD',.72,N.math('MULTIPLY',rn.outputs['Value'],.56))),Color=x.outputs[0]).outputs[0]; g=N.n('ShaderNodeRGBToBW',i0=x.outputs[0]).outputs[0]; r=N.math('ADD',N.math('ADD',r0,N.math('MULTIPLY',g,gk)),N.math('MULTIPLY',N.noise(v,1.3,5,.6),r1-r0))
    if J: c=N.mix(J,c,hexc(joint)); r=N.math('ADD',r,N.math('MULTIPLY',J,.5))
    N.t.links.new(c,p.inputs['Base Color']); N.t.links.new(r,p.inputs['Roughness']); return m
def velvet(name,col,tint,sheen=1.):
    m=mat(name,col,.95,spec=.1); N,p=nt(m); o=N.n('ShaderNodeTexCoord').outputs['Object']; a=N.noise(N.n('ShaderNodeMapping',Vector=o,Scale=(1.6,1.6,.5)).outputs[0],1.4,5,.6); f=N.noise(o,210,2,.6); c=hexc(col); p.inputs['Sheen Weight'].default_value=sheen; p.inputs['Sheen Roughness'].default_value=.32; p.inputs['Sheen Tint'].default_value=hexc(tint)
    k=N.math('ADD',N.math('MULTIPLY',a,.75),N.math('MULTIPLY',f,.25)); N.t.links.new(N.mix(N.n('ShaderNodeMapRange',Value=k,From_Min=.36,From_Max=.64).outputs[0],tuple(x*.55 for x in c[:3])+(1,),tuple(x*1.5 for x in c[:3])+(1,)),p.inputs['Base Color']); N.t.links.new(N.n('ShaderNodeMapRange',Value=k,From_Min=.36,From_Max=.64,To_Min=sheen*.55,To_Max=sheen).outputs[0],p.inputs['Sheen Weight']); N.t.links.new(N.n('ShaderNodeBump',Strength=.25,Distance=.002,Height=f).outputs[0],p.inputs['Normal']); return m
def clear(name,tint,refl,k,rough=0.):
    """얇은 유리: 투과 + 비스듬히 볼수록 짙은 반사"""
    m=bpy.data.materials.new(name); M[name]=m; m.use_nodes=True; T_=m.node_tree; T_.nodes.clear(); N=NT(T_); f=N.math('ADD',N.math('MULTIPLY',N.math('POWER',N.n('ShaderNodeLayerWeight',Blend=.25).outputs['Facing'],3.4),k),refl)
    N.n('ShaderNodeOutputMaterial',Surface=N.n('ShaderNodeMixShader',i0=f,i1=N.n('ShaderNodeBsdfTransparent',Color=hexc(tint)).outputs[0],i2=N.n('ShaderNodeBsdfGlossy',Color=(.95,.97,1,1),Roughness=rough).outputs[0]).outputs[0]); return m
def water(name='kdi_water',flow=False):
    """물: 굴절 + 옅은 푸른빛. flow: 관 속 물. UV 의 u 가 HEAD 와 TAIL 사이일 때만 보인다"""
    m=mat(name,'#a9cdfb',.0,trans=1.); N,p=nt(m); p.inputs['IOR'].default_value=1.33; p.inputs['Emission Color'].default_value=hexc('#4f97ff'); p.inputs['Emission Strength'].default_value=.035
    if flow:
        p.inputs['Emission Strength'].default_value=.42; p.inputs['Base Color'].default_value=hexc('#8fc0ff'); u=N.n('ShaderNodeSeparateXYZ',i0=N.n('ShaderNodeUVMap').outputs[0]).outputs[0]; st=lambda x:N.n('ShaderNodeMapRange',{'interpolation_type':'SMOOTHSTEP'},Value=x,From_Min=0.,From_Max=.006).outputs[0]; a=N.math('MULTIPLY',st(N.math('SUBTRACT',val(N,'HEAD'),u)),st(N.math('SUBTRACT',u,val(N,'TAIL')))); o=[n for n in N.t.nodes if n.type=='OUTPUT_MATERIAL'][0]; N.t.links.new(N.n('ShaderNodeMixShader',i0=a,i1=N.n('ShaderNodeBsdfTransparent').outputs[0],i2=p.outputs[0]).outputs[0],o.inputs[0])
    return m
def picture(name,img,e):
    m=mat(name,'#050608',.35); N,p=nt(m); t=N.n('ShaderNodeTexImage',Vector=N.n('ShaderNodeUVMap').outputs[0]); t.image=bpy.data.images.load(I.TX+img,check_existing=True); N.t.links.new(t.outputs[0],p.inputs['Emission Color']); p.inputs['Emission Strength'].default_value=e; return m
def mats():
    VAL.clear(); metal(BR,'#e0b566',.15,.14,4); metal(BS,'#cfa45a',.32,.14,6,.8); metal(BD,'#6d5636',.36,.2,4,.6); mat('kdi_fin','#86693f',.48,.35); mat('kdi_lip','#6b5130',.62,.2); metal('kdi_bc','#f0cd88',.09,.08,3,.86); granite('kdi_fl',(1.6,.8),.10,.21,1.15); granite('kdi_flp',(1.6,.8),.20,.34,1.5); granite(GR,None,.05,.13,1.1); granite('kdi_grq',None,.05,.11,.42,gk=.25); granite('kdi_grh',None,.30,.45,1.6)
    velvet(VE,'#131b33','#8f9cbe',.8); velvet('kdi_veb','#18223f','#9aa8ca',.85); m=mat(CE,'#0d111b',.9); mat('kdi_dk','#090b10',.7); mat('kdi_blk','#0c0d10',.38,.2); mat(LED,'#ffe2b8',.5,emit=4.2); mat('kdi_led2','#ffd9a0',.5,emit=2.2); mat('kdi_navl','#12275c',.16,coat=.9); mat('kdi_ivo','#efe5cf',.28,coat=.5); mat('kdi_ink','#15171d',.5); mat('kdi_wht','#e9e6df',.42,coat=.1); mat('kdi_paper','#d9d2c2',.8)
    pbr('kdi_mar','marble_01',.9,rough=.35,bump=.05,sat=.35,val=.72,coat=.3); clear('kdi_glass','#f2f7f8',.035,.62); clear('kdi_glasst','#cfe0ec',.09,.85); clear('kdi_glassw','#dfe8ec',.05,.5); water(); water('kdi_flow',True)
    m=mat('kdi_opal','#fff1da',.35,emit=1.15,coat=.3); N,p=nt(m); N.t.links.new(N.math('ADD',.22,N.math('MULTIPLY',N.noise(N.n('ShaderNodeTexCoord').outputs['Object'],.6,3),.42)),p.inputs['Emission Strength'])
# ================================================================ 껍데기
def flutes(b,ax,at,u0,u1,z0,z1,m=VE,pitch=.125,face=-1):
    """세로 골을 넣어 누빈 벨벳 벽"""
    n=max(1,round((u1-u0)/pitch)); pt=(u1-u0)/n; ph=np.linspace(0,PI,9); z=[z0,z0+.012,z1-.012,z1]; k=[.55,1,1,.55]; r=random.Random(int(at*31+u0*7))
    for i in range(n):
        uc=u0+pt*(i+.5); d=r.uniform(.88,1.08); P=np.stack([np.stack([uc-pt*.49*np.cos(ph),pt*.42*d*q*np.sin(ph),np.full(9,zz)],1) for zz,q in zip(z,k)]); X_=np.empty_like(P)
        if ax=='x': X_[...,0]=at+face*P[...,1]; X_[...,1]=P[...,0]
        else: X_[...,0]=P[...,0]; X_[...,1]=at+face*P[...,1]
        X_[...,2]=P[...,2]; b.grid(X_,m)
def drape(R,P,z0=.019,z1=3.42,seed=0,fold=.155,amp=.07,m=VE,name='drape',rail=True):
    """주름 커튼: P(길)를 따라 걸린다. 위는 촘촘히 집히고 아래로 갈수록 퍼진다"""
    r=random.Random(seed); P=np.asarray(P,'f8')[:,:2]; L=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]); n=int(L[-1]/.013); s=np.linspace(0,L[-1],n); Q=np.stack([np.interp(s,L,P[:,i]) for i in(0,1)],1); d=np.gradient(Q,axis=0); d/=np.linalg.norm(d,axis=1,keepdims=True); N_=np.stack([-d[:,1],d[:,0]],1)
    k=int(L[-1]/.5)+2; f=lambda a,b:np.interp(s,np.linspace(0,L[-1],k),[r.uniform(a,b) for _ in range(k)]); ph=np.cumsum(TAU/fold*f(.78,1.28))*(L[-1]/n); am=amp*f(.7,1.2); ph2=f(0,2.2); Z=np.concatenate([np.linspace(z0,z0+.5,4),np.linspace(z0+.7,z1-.25,7),[z1-.12,z1]]); O=np.empty((n,len(Z),3)); lean=f(-1,1)
    for j,z in enumerate(Z):
        u=(z-z0)/(z1-z0); a=am*(1.12-.45*u**1.5); q=ph+.35*lean*(1-u)+.12*np.sin(ph*.13+z*1.7); w=a*(np.sin(q)+.22*np.sin(2*q+ph2)+.10*np.sin(3*q-ph2)); t=.035*np.cos(q)*(1-.4*u); O[:,j,:2]=Q+N_*w[:,None]+d*t[:,None]; O[:,j,2]=z
    b=NB(); b.grid(O,m); o=b.out(R,name,sharp=88)
    if rail: b=NB(); q=np.concatenate([Q[::max(1,n//160)],Q[-1:]]); b.tube(np.concatenate([q,np.full((len(q),1),z1+.035)],1),.017,BS,10); b.out(R,name+'r')
    return o
def shellK(R):
    PX,END=R.PX,R.END; xs=[0]+PX+[END]; b=R.mb(); c=R.mb(); w=R.mb(); t=R.mb(); g=R.mb(); v=NB()
    for i in range(3):
        x0,x1=xs[i],xs[i+1]; b.b(x0,x1,.12,YA+.1,0,.02,M['kdi_fl']); b.b(x0,x1,YA+.1,YB-.1,0,.02,M['kdi_flp']); b.b(x0,x1,YB-.1,YW,0,.02,M['kdi_fl']); [t.b(x0,x1,y-.009,y+.009,.012,.0212,M[BS]) for y in(YA+.1,YB-.1)]
        o=R.mb(); o.b(x0,x1,.1,YA,ZC,ZC+.05,M[CE]); R.out(o,f'kdi_ceil{i}',0)
        c.b(x0,x1,YA,YB,3.34,3.39,M['kdi_dk']); c.b(x0,x1,YB,YW,3.3,3.35,M[CE])
        for y,s in((YA,1),(YB,-1)): c.b(x0,x1,y-.06,y+.06,2.93,ZC+.05,M[CE]); t.b(x0,x1,y-.066,y+.066,2.915,2.93,M['kdi_lip'])
        for x in np.arange(x0+.22,x1-.1,.17): t.b(x-.011,x+.011,YA+.07,YB-.07,ZP,ZP+.15,M['kdi_fin'])                                    # 통로 천장: 어두운 놋쇠 살
        n=round((x1-x0)/3)
        for k in range(n): x=x0+(x1-x0)*(k+.5)/n; [R.light(x,y,3.22,(x1-x0)/n*.9,.12,230,NW) for y in(YA+.2,YB-.2)]; [R.glow(x,y,3.22,(x1-x0)/n*.9,.12,40,NW) for y in(YA+.2,YB-.2)]; [uplight(R,x,y,2.94,(x1-x0)/n*.94,.07,6.5) for y in(YA+.24,YB-.24)]; g.b(x-1.1,x+1.1,17.3,17.33,3.288,3.301,M[LED]); R.light(x,17.3,3.27,2.2,.08,150,NW); R.glow(x,17.3,3.26,2.2,.08,20,WM)
    for x in PX+[END]:
        last=x==END; w.b(x-.12,x+.12,.35,YA,0,3.6,M['kdi_dk']); w.b(x-.12,x+.12,YB,YW,0,3.6,M['kdi_dk'])
        for y0,y1 in((.42,YA),(YB,YW)):
            for f in((-1,) if last else(-1,1)): flutes(v,'x',x+f*.12,y0+.02,y1-.02,.16,3.28,face=f); w.b(x+f*.12,x+f*.165,y0,y1,.02,.14,M[GR]); t.b(x+f*.12,x+f*.168,y0,y1,.14,.156,M[BS]); t.b(x+f*.12,x+f*.168,y0,y1,3.285,3.3,M[BS])
        if last: w.b(x-.12,x+.12,YA,YB,0,3.6,M['kdi_dk']); continue
        for y0,y1 in((YA-.02,YA+.26),(YB-.26,YB+.02)): w.b(x-.36,x+.36,y0,y1,0,3.6,M[GR])
        w.b(x-.36,x+.36,YA,YB,2.74,3.6,M[GR])
        for y,s in((YA+.26,1),(YB-.26,-1)): t.b(x-.36,x+.36,y,y+.012*s,.02,2.74,M[BS]); g.b(x-.004,x+.004,y+.0121*s,y+.015*s,.06,2.70,M[LED])
        t.b(x-.36,x+.36,YA+.26,YB-.26,2.728,2.74,M[BS]); g.b(x-.004,x+.004,YA+.3,YB-.3,2.724,2.728,M[LED]); R.light(x,13,2.7,.3,2.6,26,NW); R.glow(x,13,2.7,.3,2.6,5,WM)
    for x in np.arange(1.5,END-1,3.): R.spot((x,13,2.98),(x+.3,13,0),210,56,NW)          # 통로 바닥에 고르게 떨어지는 빛 웅덩이
    w.b(0,END,YW,YW+.4,0,3.6,M['kdi_dk'])
    # 들어오는 끝면: 놋쇠 창살 유리
    for y in np.linspace(.12,YW,9): t.b(.0,.08,y-.03,y+.03,0,3.55,M[BD])
    [t.b(.01,.07,.12,YW,z-.025,z+.025,M[BD]) for z in(.04,2.9,3.5)]; t.b(.03,.036,.12,YW,.05,3.5,M['kdi_glassw'])
    for i in range(3): library(R,xs[i]+.6,xs[i+1]-.6,i)
    R.out(b,'kdi_floor',0); R.out(c,'kdi_ceil',.004); R.out(w,'kdi_wall',.006); R.out(t,'kdi_trim',.0015); R.out(g,'kdi_lines',0,glow=True); v.out(R,'flutes',sharp=60)
def uplight(R,x,y,z,w,h,e,col=NW):
    R.glow(x,y,z,w,h,e,col,0,True); o=R.light(x,y,z,w,h,e*2.4,col); o.matrix_world=o.matrix_world@R4(PI,4,'X')
def library(R,x0,x1,seed):
    """왼쪽 벽 서가: 놋쇠 선반과 묶은 보고서. 가운데는 벨벳 누빔 벽"""
    r=random.Random(seed+40); b=R.mb(); g=R.mb(); k=R.mb(); y=YW-.36; n=round((x1-x0)/2.05); w=(x1-x0)/n; C=['kdi_b0','kdi_b1','kdi_b2','kdi_b3','kdi_b4']; [mat(c,q,.6) for c,q in zip(C,('#12224e','#0a1230','#7d6034','#d3c9b4','#23262f'))]
    b.b(x0,x1,y-.02,YW,.02,.5,M[GR]); b.b(x0,x1,YW-.02,YW,.5,3.0,M['kdi_dk'])
    for i in range(n+1): b.b(x0+w*i-.012,x0+w*i+.012,y,YW,.5,3.0,M[BS])
    for j in range(6):
        z=.5+j*.5; b.b(x0,x1,y,YW,z-.008,z+.008,M[BS]); 
        if j<5: g.b(x0+.02,x1-.02,YW-.05,YW-.035,z+.478,z+.49,M['kdi_led2'])
        if j==5: continue
        for i in range(n):
            a,e=x0+w*i+.03,x0+w*(i+1)-.03; q=r.random()
            if q<.16: continue
            x=a; e=e-(r.uniform(.3,1.) if q<.6 else 0); c=r.choice([C[0],C[0],C[1],C[1],C[4],C[3],C[2]])
            while x<e:
                t=r.uniform(.022,.055); h=r.uniform(.30,.36) if r.random()<.85 else r.uniform(.24,.3)
                if r.random()<.14: c=r.choice([C[0],C[1],C[0],C[4],C[3],C[2]])
                k.b(x,x+t-.002,y+.03+r.uniform(0,.02),y+.27,z+.008,z+h,M[c]); x+=t
    R.out(b,'kdi_lib',.002); R.out(k,'kdi_libk',0); R.out(g,'kdi_libg',0,glow=True); [R.spot((x,17.0,3.25),(x,YW-.1,1.5),16,80,WM) for x in np.arange(x0+1.5,x1,3.6)]
def windows(R):
    """창: 3 m 간격의 짙은 청동 창틀, 검은 화강석 턱. 벨벳 커튼은 방마다 다르게 걸린다"""
    b=R.mb(); g=R.mb(); E=R.END; n=18; mat('kdi_out','#8e8b84',.8); b.b(-.4,E+.4,-.75,.1,-.45,.35,M['kdi_out']); b.b(-.4,E+.4,-.95,.1,3.12,4.0,M['kdi_out']); b.b(0,E,-.1,.42,.02,.40,M[GR]); b.b(0,E,-.12,.44,.40,.43,M[BD]); b.b(0,E,-.1,.4,3.1,3.55,M['kdi_dk'])
    for i in range(n+1): x=i*E/n; b.b(x-.13,x+.13,-.45,.30,.4,3.12,M[BD])
    for i in range(n): x0,x1=i*E/n+.13,(i+1)*E/n-.13; [b.b(q-.02,q+.02,-.14,-.02,.4,3.12,M[BD]) for q in(x0+.02,(x0+x1)/2,x1-.02)]; [b.b(x0,x1,-.14,-.02,z-.02,z+.02,M[BD]) for z in(.45,3.08,1.05)]; g.b(x0,x1,-.08,-.07,.4,3.1,M['kdi_glassw'])
    b.b(-.4,E+.4,0,19.6,-.45,-.02,M['r_dark']); R.out(b,'kdi_win',.006); R.out(g,'kdi_wing',0)
def fix(R,p,t,e,ang=34,col=WM,ln=.15,r=.036):
    """천장 스포트: 놋쇠 등통과 빛"""
    p,t=Vector(p),Vector(t); d=(t-p).normalized(); b=NB(); b.tube([(p.x,p.y,ZC),(p.x,p.y,p.z)],.006,BD,8); q=d.to_track_quat('Z','Y').to_matrix().to_4x4(); b.out(R,'fixs'); a=NB(); a.lathe((0,0,0),[(1e-4,-.07),(r*.8,-.07),(r,-.055),(r,ln-.055),(r*.86,ln-.055),(r*.8,ln-.085),(1e-4,ln-.085)],BD,24); a.out(R,'fixb',T4(p)@q); g=NB(); g.lathe((0,0,ln-.08),[(1e-4,0),(r*.74,0)],LED,20); g.out(R,'fixg',T4(p)@q,True); R.spot(tuple(p+d*ln),tuple(t),e,ang,col)
def rim(R,p,t,w,h,e,col,names,lg='glow'):
    """놋쇠에 비치는 부드러운 면광원: 지정한 물체만 비춘다(바닥이나 벽에는 비치지 않는다)"""
    k='kdi_rim_'+'_'.join(names); c=bpy.data.collections.get(k)
    if not c: c=bpy.data.collections.new(k); [c.objects.link(o) for o in bpy.data.objects if any(o.name.startswith('kdi_'+n) for n in names)]
    l=R.light(0,0,0,w,h,e,col); l.matrix_world=R.F@T4(p)@(Vector(t)-Vector(p)).to_track_quat('-Z','Y').to_matrix().to_4x4(); l.visible_glossy=True; l['lg']=lg; l.light_linking.receiver_collection=c; return l
def noon(R,x,y,w,h,e,z=3.42):
    """낮과 새벽에만 켜지는 보조광(창에서 들어온 하늘빛의 되비침)"""
    for g,k,c in(('env_day',1,(.96,.98,1)),('env_dawn',.5,(1,.94,.88))): R.light(x,y,z,w,h,e*k,c)['lg']=g
def bench(R,x,y,rot,w=1.8):
    """벨벳 긴 의자: 놋쇠 다리"""
    b=R.mb(); b.b(-w/2,w/2,-.24,.24,.33,.47,M['kdi_veb']); mbo(R,b,'bench',T4((x,y,.02))@R4(rot,4,'Z'),.045); b=R.mb(); [b.b(s*(w/2-.22)-.012,s*(w/2-.22)+.012,-.22,.22,z0,z1,M[BS]) for s in(-1,1) for z0,z1 in((0,.02),(.31,.33))]; [b.b(s*(w/2-.22)-.012,s*(w/2-.22)+.012,y_-.012,y_+.012,0,.33,M[BS]) for s in(-1,1) for y_ in(-.21,.21)]; mbo(R,b,'benchl',T4((x,y,.02))@R4(rot,4,'Z'),.002)
# ================================================================ 0. 공공투자관리센터: 양팔저울
C0=(6.20,7.74); A0=math.radians(44); PIV,ARM,PANZ=2.62,2.72,.93; L0=T4((*C0,0))@R4(A0,4,'Z')          # 저울 좌표: +x 사업 쪽(화면 왼쪽), +y 보는 쪽
HANG=1.42; UP=2.36; WP=((.251,-.223),(-.368,.048),(.108,.253)); WK=1.22; WH=(.37*WK,)*3                            # 추: 매달린 높이, 빈 갈고리 높이, 접시 위 자리
def tilt(t):
    """저울대 기울기(라디안): +면 사업 쪽이 무겁다"""
    return math.radians(I.keys(t,[(0,2.1),(2.05,2.1),(4.3,0.),(6.45,0.),(8.3,6.2),(9.3,6.2),(10.2,4.1),(10.9,4.1),(11.75,2.1)],T))
def panz(t): return PANZ+ARM*math.sin(tilt(t))                                                          # 추 접시 높이
def weightz(i,t):
    """추 바닥 높이. 접시에 닿아 있는 동안은 접시를 따라간다"""
    x=I.lt(t,T); dn,ld,lf=((8.25,9.3,6.35),(9.8,10.9,6.35),(.45,2.05,6.35))[i]; pz=panz(t)
    if i==2: k=1-sm((x-dn)/(ld-dn)) if x<ld else sm((x-lf)/1.5) if x>lf else 0.; on=ld<=x<=lf
    else: k=1-sm((x-dn)/(ld-dn)) if x>=dn else sm((x-lf)/1.5) if x>lf else 0.; on=x<=lf or x>=ld
    if on: return pz
    base=PANZ+(ARM*math.sin(math.radians((6.2,4.1,2.1)[i])) if x<ld and x>=dn else 0.); return base+(HANG-base)*k
def cupz(i,t):
    """갈고리(자석 컵) 높이: 추 꼭지에 닿았다가, 놓고 나면 올라간다"""
    x=I.lt(t,T); H=WH[i]; dn,ld=((8.25,9.3),(9.8,10.9),(.45,2.05))[i]; land=PANZ+ARM*math.sin(math.radians((6.2,4.1,2.1)[i]))+H; lev=PANZ+H; w=weightz(i,t)+H
    if i==2:
        if x<=ld: return w
        if x<=ld+.12: return land
        if x<4.7: return land+(UP-land)*sm((x-ld-.12)/1.5)
        if x<6.35: return UP+(lev-UP)*sm((x-4.7)/1.55)
        return w
    if x<4.7: return UP
    if x<6.35: return UP+(lev-UP)*sm((x-4.7)/1.55)
    if x<=ld: return w
    if x<=ld+.1: return land
    return land+(UP-land)*sm((x-ld-.1)/(1.5 if i==0 else .98))
def panrod(b,r=.86,h=1.62):
    """매다는 고리, 네 가닥 줄, 접시. 원점은 저울대 끝의 칼날"""
    b.tube(arc(0,0,.062,0,360,40)[:-1][:,[2,0,1]]+np.array([0,0,-.045]),.0115,'kdi_bc',12,closed=True); b.lathe((0,0,-.19),[(1e-4,.09),(.012,.085),(.016,.06),(.03,.05),(.036,.035),(.03,.02),(.075,.012),(.085,0),(.075,-.012),(.03,-.02),(.018,-.05),(1e-4,-.06)],BR,32); z=-h-.075; zr=z+.066
    for s in(21.9,111.9,201.9,291.9): a=math.radians(s); p,q=np.array([.066*math.cos(a),.066*math.sin(a),-.19]),np.array([r*math.cos(a),r*math.sin(a),zr]); b.tube([p,q],.0072,BR,10); b.ball(p,.014,BR,14); b.ball(q,.021,BR,16); [b.tube([p+(q-p)*u,p+(q-p)*(u+.02)],.0125,BR,12) for u in(.03,.5,.95)]
    b.lathe((0,0,z),[(1e-4,.012),(.54,.012),(.68,.016),(.80,.036),(r-.012,.062),(r+.012,.066),(r+.024,.058),(r+.014,.044),(.82,.018),(.69,-.008),(.55,-.016),(.12,-.018),(.10,-.034),(.05,-.04),(.03,-.06),(1e-4,-.066)],BR,144)
def balance(R):
    a=ARM; b=NB(); x=np.linspace(-a,a,65); k=np.clip(1-(x/a)**2,0,1)**.82; zt=.055+.36*k; zb=-.045-.225*k; Y=(0,1.,0); P=lambda z:np.stack([x,x*0,z],1); b.bar(P(zt),Y,.10,.042,BR); b.bar(P(zb),Y,.10,.042,BR)          # 저울대: 위아래 활대와 살
    b.bar(P(zt+.024),Y,.062,.010,'kdi_bc'); f=lambda q:np.interp(q,x,zt); h=lambda q:np.interp(q,x,zb); C=[]; q=.215; g_=lambda x_:(f(x_)-h(x_))/2-.012
    while True:                                                                                            # 활대 사이에 꼭 맞는 고리: 끝으로 갈수록 작아진다
        u=q+.3
        for _ in range(30): u=q+g_(u)
        if g_(u)<.042 or u>a-.1: break
        C.append((u,g_(u))); q=u+g_(u)
    for s in(-1,1):
        for u,rr in C: z=(f(u)+h(u))/2; b.bar(np.array([(s*u+(rr-.010)*math.cos(w),0,z+(rr-.010)*math.sin(w)) for w in np.linspace(0,TAU,49)]),Y,.060,.022,BR); b.lathe((s*(u-rr),0,z),[(1e-4,-.036),(.016,-.036),(.021,-.028),(.021,.028),(.016,.036),(1e-4,.036)],'kdi_bc',20,ax='y')
        q=C[-1][0]+C[-1][1]; b.bar([(s*q,0,(f(q)+h(q))/2),(s*a,0,0)],Y,.06,.03,BR)
        b.lathe((s*(a+.005),0,0),[(1e-4,-.062),(.062,-.062),(.07,-.054),(.07,.054),(.062,.062),(1e-4,.062)],BR,40,ax='y'); b.tube([(s*(a+.05),0,0),(s*(a+.30),0,0)],.011,BS,12); b.lathe((s*(a+.20),0,0),[(1e-4,-.035),(.05,-.035),(.058,-.027),(.058,.027),(.05,.035),(1e-4,.035)],'kdi_bc',36,ax='x'); b.ball((s*(a+.305),0,0),.021,BR,16)
    b.lathe((0,0,.02),[(1e-4,-.085),(.17,-.085),(.185,-.07),(.185,.07),(.17,.085),(.12,.085),(.115,.095),(.06,.095),(.055,.115),(.02,.12),(.016,.21),(1e-4,.21)],BR,72,ax='y'); b.lathe((0,0,.02),[(.128,.086),(.128,.093),(.152,.093),(.152,.086)],'kdi_navl',72,ax='y'); b.lathe((0,0,.47),[(1e-4,.10),(.012,.095),(.028,.07),(.03,.045),(.018,.02),(.024,.0),(.016,-.02),(.016,-.08)],BR,28)
    b.tube([(0,.235,.02),(0,.235,-.25),(0,.235,-.9),(0,.235,-1.46)],[.011,.0105,.007,.0022],'kdi_bc',12); b.lathe((0,.235,-.30),[(.004,-.03),(.021,-.012),(.021,.012),(.004,.03)],BR,20); b.ball((0,.235,.02),.028,BR,18)                 # 바늘
    o=b.out(R,'beam',L0@T4((0,0,PIV)),sharp=44); I.anim(o,'fn',lambda t:R4(tilt(t),4,'Y'))
    # 기둥
    b=NB(); z0=.36; fl=lambda an,z:1-.055*(.5+.5*np.cos(an*20))**2 if .60<z+z0<2.16 else np.ones_like(an)
    b.lathe((0,0,z0),[(.40,0),(.40,.035),(.375,.05),(.34,.055),(.33,.085),(.35,.10),(.35,.125),(.31,.145),(.235,.165),(.205,.19),(.20,.215),(.215,.225),(.215,.24),(.172,.25)],BR,96); zs=np.linspace(.25,1.80,30); b.lathe((0,0,z0),[(.168-.036*((z-.25)/1.55)**1.4,z) for z in zs],BS,160,fl)
    b.lathe((0,0,z0),[(.150,1.80),(.150,1.815),(.134,1.83),(.134,1.86),(.158,1.875),(.185,1.90),(.215,1.935),(.215,1.965),(.17,1.98),(.165,2.02),(.13,2.04),(1e-4,2.04)],BR,96); s_=NB()
    for s in(-1,1):                                                                                       # 저울대를 받치는 두 볼
        q=[(-.105,-.31),(.105,-.31),(.085,-.12),(.085,.02)]+[(.085*math.cos(u),.02+.085*math.sin(u)) for u in np.linspace(.2,PI-.2,9)]+[(-.085,.02),(-.085,-.12)]; n=len(q); v=[(x_,s*.118+e,PIV+z) for e in(-.016,.016) for x_,z in q]; s_.add(v,[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)],BR); s_.add(v,[list(range(n))[::-1],list(range(n,2*n))],BR); b.lathe((0,s*.118,PIV),[(1e-4,.034*s),(.03,.034*s),(.042,.026*s),(.042,.016*s)],'kdi_navl',32,ax='y')
    s_.out(R,'cheek',L0,bevel=.004); b.tube([(0,-.15,PIV),(0,.15,PIV)],.013,'kdi_bc',14)
    # 눈금판
    rr=1.45; aa=np.radians(np.linspace(-9.5,9.5,49)); y=.205; ring=lambda r,yy:np.stack([r*np.sin(aa),np.full(49,yy),PIV-r*np.cos(aa)],1); E=NB(); E.grid(np.stack([ring(rr-.075,y),ring(rr+.075,y)],1),'kdi_navl',flip=False); [E.bar(ring(r,y+.003),(0,1.,0),.022,.014,BR) for r in(rr-.082,rr+.082)]; E.bar([ring(rr-.09,y)[0],ring(rr+.09,y)[0]],(0,1.,0),.022,.014,BR); E.bar([ring(rr-.09,y)[-1],ring(rr+.09,y)[-1]],(0,1.,0),.022,.014,BR)
    for i in range(-9,10): u=math.radians(i); l=.05 if i==0 else .036 if i%5==0 else .02; E.bar([((rr+.062)*math.sin(u),y+.004,PIV-(rr+.062)*math.cos(u)),((rr+.062-l)*math.sin(u),y+.004,PIV-(rr+.062-l)*math.cos(u))],(0,1.,0),.003,.007 if i==0 else .0035,'kdi_ivo')
    E.grid(np.stack([ring(rr-.09,y-.012),ring(rr+.09,y-.012)],1),BS); [E.tube([(s*.22,y-.01,PIV-rr*.985),(s*.09,.08,PIV-rr*.985)],.010,BS,10) for s in(-1,1)]; E.out(R,'dial',L0); b.out(R,'column',L0,sharp=44)
    # 받침: 검은 화강석 두 단과 놋쇠 선
    def cap(h,r,n=28): return [(h+r*math.cos(u),r*math.sin(u)) for u in np.linspace(-PI/2,PI/2,n)]+[(-h+r*math.cos(u),r*math.sin(u)) for u in np.linspace(PI/2,3*PI/2,n)]
    p=R.mb(); p.prism(cap(2.7,1.16),.05,.22,M[GR]); p.prism(cap(2.7,1.10),.02,.05,M['kdi_dk']); p.prism(cap(2.63,1.09),.22,.2265,M[BS]); p.prism(cap(2.62,1.08),.22,.2285,M['kdi_grq']); mbo(R,p,'plinth',L0,.012); g=R.mb(); q=cap(2.7,1.115); n=len(q); g.add([(x_,y_,z) for x_,y_ in q for z in(.028,.046)],[(2*i,2*((i+1)%n),2*((i+1)%n)+1,2*i+1) for i in range(n)],M['kdi_led2']); mbo(R,g,'plinthg',L0,0,False,True)
    p=NB(); p.lathe((0,0,0),[(1e-4,.36),(.50,.36),(.515,.345),(.515,.2285)],GR,96); p.lathe((0,0,0),[(.516,.30),(.522,.30),(.522,.315),(.516,.315)],BS,96); p.out(R,'drum',L0)
    # 접시 둘
    for s,nm in((1,'pl'),(-1,'pr')):
        b=NB(); panrod(b); o=b.out(R,nm,L0@T4((s*a,0,PIV)),sharp=44); I.anim(o,'fn',lambda t,s=s:T4((s*a*(math.cos(tilt(t))-1),0,-s*a*math.sin(tilt(t)))))
    # 추 셋: 재질로 구분한다
    for i,(m,rg) in enumerate(((BR,'kdi_bc'),('kdi_navl',BR),('kdi_mar',BR))):
        b=NB(); r=.185; b.lathe((0,0,0),[(1e-4,.0),(r-.012,.0),(r,.012),(r,.215),(r-.008,.232),(r-.03,.24),(.055,.244)],m,96); b.lathe((0,0,0),[(.055,.243),(.05,.255),(.034,.268),(.028,.285),(.034,.30),(.058,.318),(.064,.336),(.058,.354),(.036,.368),(1e-4,.37)],rg,48); [b.lathe((0,0,z),[(r,-.006),(r+.004,-.004),(r+.004,.004),(r,.006)],rg,96) for z in((.03,.198) if i else(.045,.06,.185))]; x_,y_=WP[i]; b.V=[v*WK for v in b.V]; o=b.out(R,f'wt{i}',L0@T4((-a+x_,y_,0)),sharp=40); I.anim(o,'fn',lambda t,i=i:T4((0,0,weightz(i,t)))); o.visible_glossy=i!=2
        c=NB(); c.lathe((0,0,0),[(1e-4,.0),(.04,.0),(.046,.006),(.046,.038),(.03,.05),(.014,.062),(.012,.085),(1e-4,.086)],BD,32); c.lathe((0,0,0),[(.047,.012),(.049,.014),(.049,.022),(.047,.024)],'kdi_bc',32); o=c.out(R,f'cup{i}',L0@T4((-a+x_,y_,0))); I.anim(o,'fn',lambda t,i=i:T4((0,0,cupz(i,t)))); o.visible_shadow=False; c=NB(); c.tube([(0,0,0),(0,0,-1.)],.0062,BS,10); o=c.out(R,f'cupr{i}',L0@T4((-a+x_,y_,2.64))); I.anim(o,'fn',lambda t,i=i:Matrix.Diagonal((1,1,2.64-cupz(i,t)-.08,1))); o.visible_shadow=False
    c=NB(); c.lathe((-a,0,0),[(1e-4,ZC-.05),(.45,ZC-.05),(.47,ZC-.04),(.47,ZC)],'kdi_lip',72); [c.lathe((-a+x_,y_,0),[(.007,ZC-.11),(.024,ZC-.11),(.026,ZC-.10),(.026,ZC-.05)],BR,28) or c.tube([(-a+x_,y_,ZC-.06),(-a+x_,y_,2.62)],.0105,BR,14) for x_,y_ in WP]; c.out(R,'canopy',L0)
def disc(b,r=.62):
    """모형 받침: 검은 화강석 원판과 놋쇠 테"""
    b.lathe((0,0,0),[(1e-4,0),(r,0),(r,.028)],M[BR],96); b.lathe((0,0,0),[(r,.028),(r-.008,.034),(r-.012,.034),(1e-4,.034)],M['kdi_base'],96)
def tree(b,x,y,s,r): h=.05*s; b.cyl((x,y,.034),.004,h,M['kdi_tr'],6); q=.027*s*r.uniform(.85,1.15); b.sph((x,y,.034+h),q,M['kdi_leaf'],12,1.1); b.sph((x+q*.5,y+q*.3,.034+h-q*.35),q*.68,M['kdi_leaf'],10); b.sph((x-q*.45,y+q*.35,.034+h-q*.25),q*.7,M['kdi_leaf'],10); b.sph((x-q*.05,y-q*.55,.034+h-q*.3),q*.66,M['kdi_leaf'],10)
def m_train(b,s,g):
    """고가 위 작은 광역열차"""
    r=random.Random(3); disc(b); H=.27; W=M['kdi_mw']
    for x in(-.42,-.14,.14,.42): b.b(x-.028,x+.028,-.035,.035,.034,H-.07,W); b.add([(x-.028,-.035,H-.07),(x+.028,-.035,H-.07),(x+.028,.035,H-.07),(x-.028,.035,H-.07),(x-.032,-.125,H-.02),(x+.032,-.125,H-.02),(x+.032,.125,H-.02),(x-.032,.125,H-.02)],[(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],W); b.b(x-.05,x+.05,-.06,.06,.034,.05,W)
    L=.60; b.b(-L,L,-.085,.085,H-.045,H-.018,W); b.b(-L,L,-.14,.14,H-.018,H,W); [b.b(-L,L,s_*.14-.006,s_*.14+.006,H,H+.03,W) for s_ in(-1,1)]; [b.b(-L,L,y-.003,y+.003,H,H+.010,M[BS]) for y in(-.078,-.030,.030,.078)]; [b.b(x-.006,x+.006,y-.036,y+.036,H,H+.004,M['kdi_ink']) for x in np.arange(-L+.02,L,.032) for y in(-.054,.054)]
    for x in(-.50,-.02,.46): s.cyl((x,-.128,H),.0045,.19,M[BS],8); s.rod((x,-.128,H+.18),(x,.09,H+.18),.003,M[BS],6)
    [s.rod((-L,y,H+.172),(L,y,H+.172),.0016,M[BS],5) for y in(-.054,.054)]
    for i in range(3):                                                                                    # 세 칸 열차
        x0=-.50+i*.325; x1=x0+.315; n=14; P=[]
        for u in np.linspace(0,1,n):                                                                      # 둥근 단면
            nose=min(1,u/.16) if i==0 else min(1,(1-u)/.16) if i==2 else 1; k=nose**.42 if nose<1 else 1; w,h=.043*(.62+.38*k),.098*(.50+.50*k); P.append([(x0+(x1-x0)*u,.054+w*math.copysign(abs(math.cos(a_))**.42,math.cos(a_)),H+.020+h*(.5+.5*math.copysign(abs(math.sin(a_))**.42,math.sin(a_)))) for a_ in np.linspace(0,TAU,25)[:-1]])
        m_=24; V=[p for q in P for p in q]; F=[(a_*m_+j,(a_+1)*m_+j,(a_+1)*m_+(j+1)%m_,a_*m_+(j+1)%m_) for a_ in range(n-1) for j in range(m_)]+[tuple(range(m_)),tuple(range((n-1)*m_,n*m_))[::-1]]; s.add(V,F,M['kdi_tw'])
        wx0,wx1=x0+(.045 if i==0 else .012),x1-(.045 if i==2 else .012); s.b(wx0,wx1,.054-.0445,.054+.0445,H+.068,H+.094,M['kdi_tg']); s.b(x0+.02,x1-.02,.054-.0443,.054+.0443,H+.044,H+.053,M['kdi_navl']); [b.b(q-.022,q+.022,.054-.034,.054+.034,H+.008,H+.022,M['kdi_ink']) for q in(x0+.07,x1-.07)]
        for q in np.arange(wx0+.02,wx1-.02,.058): g.b(q,q+.040,.054+.0446,.054+.0450,H+.071,H+.091,M['kdi_tl'])
    BL=((.32,.33,.10,.08,.10),(.20,.38,.08,.10,.16),(.38,-.30,.10,.10,.13),(.22,-.40,.13,.07,.08),(-.42,.30,.09,.09,.09))
    for _ in range(40):
        a_,q=r.random()*TAU,.57*math.sqrt(r.random()); x,y=q*math.cos(a_),q*math.sin(a_)
        if abs(y)>.17 and not(-.27<x<-.03) and all(abs(x-u)>w/2+.045 or abs(y-v)>d/2+.045 for u,v,w,d,_h in BL): tree(s,x,y,r.uniform(.8,1.3),r)
    for x,y,w,d,h in BL: b.b(x-w/2,x+w/2,y-d/2,y+d/2,.034,.034+h,W)
    b.b(-.21,-.09,-.58,.58,.034,.037,M['kdi_ink'])
def m_pipes(b,s,g):
    """두 줄로 나란한 상수도관"""
    disc(b); W=M['kdi_mw']; Z=.20; n=30; xs=np.linspace(-.57,.57,n); lim=lambda x:math.sqrt(max(0,.606**2-x*x))
    for e in(-1,1):                                                                                       # 관을 묻을 도랑: 양쪽 흙 둑
        for off,z,m in(((.285,.365),(.036,.150),M['kdi_soil']),((.365,.70),(.150,.150),M['kdi_leaf'])):
            P=[[(x,e*min(lim(x),o),q) for o,q in zip(off,z)][::e] for x in xs]; b.add([p for q in P for p in q],[(2*i,2*i+2,2*i+3,2*i+1) for i in range(n-1)],m)
        P=[[(x,e*lim(x),z) for z in(.034,.150)][::e] for x in xs]; b.add([p for q in P for p in q],[(2*i,2*i+1,2*i+3,2*i+2)[::-1] for i in range(n-1)],M['kdi_soil'])
    for x in(-.28,.0,.28): b.b(x-.035,x+.035,-.265,.265,.034,.135,M['kdi_sto'])
    for y in(-.155,.155):
        l=.575; s.cyl((-l,y,Z),.105,2*l,M['kdi_pw'],48,axis=Vector((1,0,0))); 
        for x in(-.42,-.14,.14,.42): s.cyl((x-.022,y,Z),.132,.018,M['kdi_pw'],48,axis=Vector((1,0,0))); s.cyl((x+.004,y,Z),.132,.018,M['kdi_pw'],48,axis=Vector((1,0,0))); [s.cyl((x-.032,y+.119*math.cos(a),Z+.119*math.sin(a)),.0065,.062,M[BR],6,axis=Vector((1,0,0))) for a in np.arange(0,TAU,TAU/12)]
        s.cyl((-l-.001,y,Z),.092,.002,M['kdi_ink'],40,axis=Vector((1,0,0))); s.cyl((l-.0005,y,Z),.092,.002,M['kdi_ink'],40,axis=Vector((1,0,0)))
        s.cyl((.0,y,Z+.09),.034,.10,M['kdi_pw'],24); s.cyl((.0,y,Z+.19),.008,.06,M[BR],12); s.lathe((0,y,Z+.245),[(.052,-.006),(.060,0),(.052,.006),(.046,0),(.052,-.006)],M[BR],32); [s.rod((0,y,Z+.245),(.052*math.cos(a),y+.052*math.sin(a),Z+.245),.004,M[BR],6) for a in np.arange(0,TAU,TAU/4)]
def m_gas(b,s,g):
    """집집이 이어지는 가스 배관"""
    disc(b); W=M['kdi_mw']; Y=M['kdi_yel']; z=.075; X_=Vector((1,0,0)); H=[(-.34,.20,0),(-.02,.27,0),(.31,.20,0),(-.22,-.30,PI),(.18,-.31,PI)]
    s.cyl((-.57,-.02,z),.026,1.14,Y,28,axis=X_); [s.cyl((x,-.02,z),.036,.02,Y,28,axis=X_) for x in(-.50,-.18,.10,.44)]
    for x,y,a in H:
        w,d,h=.17,.13,.11; b.b(x-w/2,x+w/2,y-d/2,y+d/2,.034,.034+h,W); t=.034+h; s_=[(x-w/2-.01,y-d/2-.012,t),(x+w/2+.01,y-d/2-.012,t),(x+w/2+.01,y+d/2+.012,t),(x-w/2-.01,y+d/2+.012,t),(x-w/2-.01,y,t+.075),(x+w/2+.01,y,t+.075)]; b.add(s_,[(0,1,5,4),(2,3,4,5),(0,4,3),(1,2,5),(0,3,2,1)],M['kdi_roof']); e=1 if y>0 else -1; yy=y-e*(d/2+.022)
        s.cyl((x,-.02,z),.016,.0001+abs(yy+.02),Y,20,axis=Vector((0,e,0))); s.sph((x,yy,z),.0165,Y,10); s.cyl((x,yy,z),.016,.075,Y,20); s.sph((x,yy,z+.075),.0165,Y,10); s.cyl((x,yy,z+.075),.016,.03,Y,16,axis=Vector((0,e,0))); s.cyl((x,-.02+e*.055,z),.022,.022,M[BR],20,axis=Vector((0,e,0))); s.cyl((x,-.02+e*.066,z+.02),.005,.02,M[BR],8); s.b(x-.022,x+.022,-.02+e*.066-.004,-.02+e*.066+.004,z+.04,z+.046,M[BR]); g.b(x-.016,x+.016,y-e*(d/2+.0006),y-e*(d/2+.0002),.075,.11,M['kdi_tl'])
    r=random.Random(5); [tree(s,.52*math.cos(a),.52*math.sin(a),r.uniform(.8,1.2),r) for a in(.9,1.6,2.2,4.0,4.6,5.3)]
def m_river(b,s,g):
    """강둑: 물길 양쪽의 둑과 돌 호안, 작은 수문"""
    disc(b); n=40; xs=np.linspace(-.56,.56,n); c=lambda x:.075*math.sin(x*4.2); lim=lambda x:math.sqrt(max(0,.605**2-x*x))
    def rib(off,z,m,bb=b):
        P=[]
        for x in xs: P.append([(x,max(-lim(x),min(lim(x),c(x)+o)),q) for o,q in zip(off,z)])
        k=len(off); bb.add([p for q in P for p in q],[(i*k+j,(i+1)*k+j,(i+1)*k+j+1,i*k+j+1) for i in range(n-1) for j in range(k-1)],m)
    rib((-.15,.15),(.052,.052),M['kdi_riv'],s)
    for e in(-1,1): f=lambda *o:tuple(e*q for q in o)[::e]; z=lambda *q:q[::e]; rib(f(.13,.235),z(.045,.125),M['kdi_sto']); rib(f(.235,.300),z(.125,.125),M['kdi_mw']); rib(f(.300,.42,.70),z(.125,.046,.040),M['kdi_leaf'])
    x=.02; y=c(x)
    for q in(-.14,-.047,.047,.14): b.b(x-.03,x+.03,y+q-.012,y+q+.012,.034,.22,M['kdi_mw'])
    b.b(x-.04,x+.04,y-.17,y+.17,.22,.245,M['kdi_mw']); [s.b(x-.006,x+.006,y+q-.034,y+q+.034,.05,.15,M[BR]) for q in(-.0935,0,.0935)]; [s.cyl((x,y+q,.245),.004,.05,M[BR],8) for q in(-.0935,0,.0935)]
    r=random.Random(9)
    for _ in range(26):
        x=r.uniform(-.5,.5); o=r.choice((-1,1))*r.uniform(.42,.56); y=c(x)+o
        if abs(y)<lim(x)-.05: tree(s,x,y,r.uniform(.8,1.3),r)
def model(R,k,L,name,s=1.):
    b=R.mb(); m=R.mb(); g=R.mb(); b.fr=m.fr=g.fr=Matrix(); k(b,m,g); Z=L@Matrix.Scale(s,4); return [mbo(R,b,name+'b',Z,.0015),mbo(R,m,name+'s',Z,.0008)]+([mbo(R,g,name+'g',Z,0,False,True)] if g.v else [])
TRS=1.24
def room0(R):
    mat('kdi_mw','#bdb8ac',.55); mat('kdi_tw','#eceae4',.2,coat=.6); mat('kdi_tg','#0c1220',.08,coat=.6); mat('kdi_tl','#ffe3b0',.5,emit=1.6); mat('kdi_leaf','#5f6b4a',.9); mat('kdi_tr','#4a3b2a',.8); mat('kdi_pw','#2f5f9e',.3,coat=.4); mat('kdi_yel','#e0a21c',.3,coat=.5); mat('kdi_roof','#2b303b',.6); mat('kdi_sto','#8d8a83',.85); mat('kdi_soil','#5a4632',.95); mat('kdi_riv','#1d4f7c',.03,coat=1); mat('kdi_base','#2a2c31',.45)
    balance(R); a=ARM
    for o in model(R,m_train,L0@T4((a,0,PANZ+.002))@R4(-.30,4,'Z'),'train',TRS): I.anim(o,'fn',lambda t:T4((0,0,-a*math.sin(tilt(t))/TRS)))
    # 차례를 기다리는 사업 모형 셋
    for i,(k,x) in enumerate(((m_pipes,11.35),(m_gas,13.5),(m_river,15.6))):
        y=10.32; b=NB(); b.lathe((x,y,0),[(1e-4,.94),(.60,.94),(.615,.925),(.615,.09),(.58,.085),(.58,.02)],GR,96); b.lathe((x,y,0),[(.616,.80),(.621,.80),(.621,.812),(.616,.812)],BS,96); b.lathe((x,y,0),[(.60,.02),(.60,.03),(.582,.03)],BS,96); b.out(R,f'queue{i}'); R.spot((x-1.5,y+1.5,3.0),(x,y,.7),190,34,WM); model(R,k,T4((x,y,.941))@R4((.75,.55,.6)[i],4,'Z'),f'mq{i}',.92); fix(R,(x-.75,y+.55,3.2),(x,y,1.0),420,30,NW)
    # 휘장과 천창
    drape(R,np.concatenate([[(4.0,.72),(6.3,.72)],arc(7.6,8.9,8.15,-84,14,120)[:,:2]]),.019,3.40,3); g=NB(); n=112; el=lambda k,z:np.stack([3.35*k*np.cos(np.arange(n)*TAU/n),2.05*k*np.sin(np.arange(n)*TAU/n),np.full(n,z)],1); g.add(el(1.,0),[np.arange(n)[::-1]],'kdi_opal'); g.out(R,'laylight',L0@T4((0,0,ZC-.03)),True,smooth=False); b=NB(); b.bar(np.concatenate([el(1.,-.03),el(1.,-.03)[:1]]),(0,0,1.),.07,.05,'kdi_fin'); b.bar(np.concatenate([el(.52,-.018),el(.52,-.018)[:1]]),(0,0,1.),.03,.02,BS)
    for i in range(24): u=TAU*i/24; b.bar([(3.35*k*math.cos(u),2.05*k*math.sin(u),-.018) for k in(.52,.76,1.)],(0,0,1.),.03,.016,BS)
    b.out(R,'layrim',L0@T4((0,0,ZC-.03))); R.light(*C0,ZC-.06,5.4,3.2,620,NW,A0); R.glow(*C0,ZC-.06,5.4,3.2,170,NW,A0)
    P=lambda x,y,z:tuple(L0@Vector((x,y,z)))
    for p,t,e,an,c in((P(2.55,1.85,3.3),P(a,0,1.2),260,30,NW),(P(-1.2,3.3,3.2),P(-a,0,1.25),280,28,NW),(P(.9,3.1,3.3),P(0,0,1.7),260,34,WM),): fix(R,p,t,e,an,c)
    for p,t in((P(-3.7,-2.4,3.2),P(-1.4,0,2.4)),(P(3.6,-2.5,3.2),P(1.4,0,2.4))): R.spot(p,t,260,40,WM)
    B=['beam','column','cheek','dial','pl','pr','wt0','wt1','drum','cup']; rim(R,P(-3.9,3.2,2.6),P(-a,0,1.2),1.4,2.4,12,(1,.95,.88),['wt2']); rim(R,P(3.4,3.0,2.9),P(a,0,1.2),1.6,2.2,30,NW,['trains','trainb']); rim(R,P(3.4,3.6,2.9),P(1.0,0,1.9),1.6,2.2,95,NW,B); rim(R,P(-3.9,3.2,2.6),P(-1.4,0,1.6),1.4,2.4,95,(1,.95,.88),B); rim(R,P(.2,-3.6,3.1),P(0,0,2.2),5.5,.7,75,WM,B); rim(R,P(.0,3.8,.55),P(0,0,1.6),4.,.8,34,WM,B)
    noon(R,5.5,5.5,8,8,520); noon(R,14,5.5,5,8,260); noon(R,9,17,15,4,320)
    for u in np.linspace(-82,8,9): p=arc(7.6,8.9,7.35,u,u,1)[0]; q=arc(7.6,8.9,8.2,u,u,1)[0]; R.spot((p[0],p[1],3.35),(q[0],q[1],1.0),190,64,WM)
    for x in(.6,): drape(R,[(x-.42,.62),(x+.42,.62)],.019,3.36,int(x),.12,.055,name='wdr',rail=False)
    b=NB(); b.tube([(.1,.62,3.40),(4.0,.62,3.40)],.017,BS,10); b.out(R,'wrail'); bench(R,2.9,2.1,.05,2.2)
    for x,y,e in((3,4,260),(9,3.2,200),(14.5,6,200)): R.light(x,y,3.4,3,2.4,e,NW)
# ================================================================ 1. 경제전망실: 유리관 물 모형
C1=(24.55,7.95); A1=math.radians(50); L1=T4((*C1,0))@R4(A1,4,'Z'); BZ=.46                               # +x 반도체 쪽(화면 왼쪽), +y 보는 쪽, BZ=받침 높이
XS,XK,XC,XV,XO=2.95,1.62,-.28,-1.72,-2.78; RS_,RC,RO=.56,.80,.44; Z0=BZ+.12; HS,HC=2.42,2.10            # 탱크 자리, 반지름, 물 바닥, 유리 높이
def head(t): x=I.lt(t,T); x=x if x>=8.3 else x+T; return min(1.02,(x-8.3)/6.6)                           # 반도체 물의 앞머리: 6.6초 걸려 나선관을 돈다
def tail(t): x=I.lt(t,T); x=x+T if x<8.3 else x; q=(x-11.6)/6.6; return max(-.02,min(1.02,q))
def lev(k,t):
    """물 높이(m): 소비, 반도체, 유가 쪽 눈금관"""
    return I.keys(t,{'C':[(0,.42),(2.85,.42),(6.3,1.46),(7.65,1.46),(9.35,.42)],'S':[(0,2.10),(2.5,2.10),(6.5,2.24),(8.3,2.24),(11.7,2.10)],'O':[(0,.30),(2.,.20),(7.7,.20),(9.4,.74),(10.2,.74)]}[k],T)
def wheel(t): return I.keys(t,[(0,0.),(6.6,0.),(7.9,1.),(9.6,1.),(10.9,0.)],T)
def tank(b,g,x,r,h,rods=6):
    """유리 원통: 놋쇠 위아래 테, 조임 봉, 볼트"""
    c=(x,0,0); g.lathe(c,[(r,Z0-.02),(r,Z0+h)],'kdi_glass',112); g.lathe(c,[(r-.014,Z0+h),(r-.014,Z0-.02)],'kdi_glassw',112)
    b.lathe(c,[(r+.075,BZ),(r+.075,BZ+.03),(r+.06,BZ+.045),(r+.03,BZ+.05),(r+.03,Z0-.02),(r+.022,Z0),(r-.02,Z0),(r-.03,Z0-.01),(r-.03,Z0-.03),(1e-4,Z0-.03)],BR,128); z=Z0+h; b.lathe(c,[(r-.03,z-.02),(r-.02,z-.03),(r+.022,z-.03),(r+.03,z-.01),(r+.03,z+.03),(r+.06,z+.035),(r+.06,z+.06),(r+.045,z+.07),(r-.05,z+.075),(r-.05,z+.02),(r-.03,z-.02)],BR,128)
    for i in range(rods): a=TAU*(i+.5)/rods; p=(x+(r+.048)*math.cos(a),(r+.048)*math.sin(a)); b.tube([(*p,BZ+.03),(*p,z+.10)],.009,BS,10); b.lathe((*p,0),[(1e-4,z+.115),(.012,z+.112),(.018,z+.10),(.018,z+.065)],BR,12); b.lathe((*p,0),[(.018,BZ+.075),(.018,BZ+.04)],BR,12); b.lathe((*p,0),[(1e-4,BZ+.078),(.018,BZ+.075)],BR,12)
def body(R,x,r,k,nm):
    """물 한 덩이: 높이만 늘었다 줄고, 수면의 밝은 테가 따라간다"""
    b=NB(); q=r-.016; b.lathe((0,0,0),[(1e-4,0),(q-.004,0),(q,.004),(q,1.),(1e-4,1.)],'kdi_water',112); o=b.out(R,nm,L1@T4((x,0,Z0+.002)),sharp=30); o.visible_shadow=False; I.anim(o,'fn',lambda t:Matrix.Diagonal((1,1,lev(k,t),1)))
    b=NB(); b.lathe((0,0,0),[(q+.002,.004),(q+.002,-.010),(q-.014,-.002),(q+.002,.004)],'kdi_men',112); o=b.out(R,nm+'m',L1@T4((x,0,Z0+.002))); o.visible_shadow=False; I.anim(o,'fn',lambda t:T4((0,0,lev(k,t))))
def flange(b,p,d,r,m=BR): 
    q=Vector(d).to_track_quat('Z','Y').to_matrix(); a=np.arange(48)*TAU/48; O=[]
    for rr,z in((r,-.03),(r+.012,-.03),(r+.016,-.026),(r+.016,-.016),(r+.034,-.014),(r+.036,-.010),(r+.036,.010),(r+.034,.014),(r+.016,.016),(r+.016,.026),(r+.012,.03),(r,.03)): O.append(np.array([tuple(Vector(p)+q@Vector((rr*math.cos(u),rr*math.sin(u),z))) for u in a]))
    b.grid(np.stack(O,1),m,wu=True)
def cart(b):
    """소비를 싣고 물 위에 뜨는 부표: 놋쇠 장바구니 수레"""
    b.lathe((0,0,0),[(1e-4,-.05),(.30,-.05),(.35,-.03),(.36,.0),(.35,.022),(.32,.03),(1e-4,.03)],BR,72); b.lathe((0,0,0),[(.361,-.008),(.365,-.004),(.365,.004),(.361,.008)],'kdi_bc',72); z0=.17; h=.21; lo=[(-.13,-.085),(.17,-.085),(.17,.085),(-.13,.085)]; hi=[(-.19,-.125),(.21,-.125),(.21,.125),(-.19,.125)]; f=lambda u,i:tuple(lo[i][k]+(hi[i][k]-lo[i][k])*u for k in(0,1))+(z0+h*u,)
    for u,r in((0,.006),(.33,.0052),(.66,.0052),(1.,.0095)): P=[f(u,i%4) for i in range(5)]; [b.tube([P[i],P[i+1]],r,BR,8) for i in range(4)]
    for i in range(4):
        n=9 if i%2==0 else 5
        for k in range(n+1): p=[tuple(np.array(f(u,i))*(1-k/n)+np.array(f(u,(i+1)%4))*k/n) for u in(0,1)]; b.tube(p,.0050 if 0<k<n else .0075,BR,6)
    [b.tube([(-.13,y,z0),(.17,y,z0)],.0035,BR,6) for y in(-.05,-.017,.017,.05)]; b.tube([(-.19,-.125,z0+h),(-.255,-.125,z0+h+.045),(-.255,.125,z0+h+.045),(-.19,.125,z0+h)],.008,'kdi_navl',10); [b.tube([(-.13,y,z0),(-.17,y,.075),(.16,y,.075)],.006,BR,8) for y in(-.085,.085)]
    for x in(-.15,.15):
        for y in(-.085,.085): b.lathe((x,y,.06),[(1e-4,-.010),(.026,-.010),(.03,-.006),(.03,.006),(.026,.010),(1e-4,.010)],'kdi_ink',20,ax='y')
def chip(R,L):
    """물속의 반도체: 검은 몸체, 금빛 다리와 회로"""
    b=R.mb(); s=.21; b.b(-s,s,-.022,.022,-s,s,M['kdi_chip']); b.b(-s*.62,s*.74,.022,.027,-s*.74,s*.74,M['kdi_die'])
    r=random.Random(4)
    for _ in range(46): x,z,w,h=r.uniform(-.115,.09),r.uniform(-.115,.09),r.choice((.012,.02,.034)),r.choice((.012,.02,.034)); b.b(x,min(.125,x+w),.027,.0285+r.random()*.003,z,min(.125,z+h),M[r.choice((BR,'kdi_navl','kdi_chip',BS))])
    for i in range(11):
        q=-s+.02+i*(2*s-.04)/10
        for e in(-1,1): b.b(e*s,e*(s+.045),-.006,.006,q-.009,q+.009,M[BR]); b.b(q-.009,q+.009,-.006,.006,e*s,e*(s+.045),M[BR])
    mbo(R,b,'chip',L,.003)
def room1(R):
    mat('kdi_men','#dcecff',.2,emit=1.0); mat('kdi_die','#ffb650',.34,.35,emit=.34,coat=.4); mat('kdi_chip','#101216',.28,coat=.4); mat('kdi_drum','#141820',.3,.3,coat=.5); W=picture('kdi_dawn','kdi_dawn.jpg',2.3); b=NB(); g=NB()
    # 새벽 수평선: 물 모형 뒤의 큰 빛
    hw,y,z0,z1=4.75,-2.05,.42,3.17; f=NB(); L1b=L1@T4((-.28,0,0)); f.add([(hw,y,z0),(-hw,y,z0),(-hw,y,z1),(hw,y,z1)],[(0,1,2,3)],'kdi_dawn',[(0,0),(1,0),(1,1),(0,1)]); f.out(R,'dawn',L1b,True,smooth=False); f=R.mb(); f.b(-hw-.09,hw+.09,y-.16,y-.012,z0-.09,z1+.09,M['kdi_dk']); [f.b(-hw-.09,hw+.09,y-.02,y+.05,a-.018,a+.018,M[BS]) for a in(z0-.03,z1+.03)]; [f.b(s*(hw+.03)-.018,s*(hw+.03)+.018,y-.02,y+.05,z0-.048,z1+.048,M[BS]) for s in(-1,1)]; f.b(-hw-.09,hw+.09,y-.3,y+.10,.02,z0-.05,M[GR]); mbo(R,f,'dawnf',L1b,.003)
    # 받침
    p=R.mb(); hx,hy=3.95,.98; p.b(-hx,hx,-hy,hy,.09,BZ-.012,M[GR]); p.b(-hx+.05,hx-.05,-hy+.05,hy-.05,.02,.09,M['kdi_dk']); p.b(-hx-.004,hx+.004,-hy-.004,hy+.004,BZ-.05,BZ-.036,M[BS]); p.b(-hx,hx,-hy,hy,BZ-.012,BZ,M[GR]); mbo(R,p,'mbase',L1,.008); p=R.mb(); p.b(-hx+.03,hx-.03,hy-.06,hy-.045,.03,.048,M['kdi_led2']); p.b(-hx+.045,-hx+.06,-hy+.06,hy-.06,.03,.048,M['kdi_led2']); mbo(R,p,'mbaseg',L1,0,False,True)
    # 탱크 둘과 물
    tank(b,g,XS,RS_,HS); tank(b,g,XC,RC,HC,8); body(R,XS,RS_,'S','ws'); body(R,XC,RC,'C','wc'); b.lathe((XS,0,0),[(1e-4,Z0+HS+.09),(RS_-.12,Z0+HS+.09),(RS_-.05,Z0+HS+.075),(RS_-.05,Z0+HS+.05)],BR,96); b.lathe((XS,0,0),[(1e-4,Z0+HS+.16),(.03,Z0+HS+.155),(.04,Z0+HS+.13),(.03,Z0+HS+.09)],BR,32)
    chip(R,L1@T4((XS,0,Z0+1.22))@R4(-.16,4,'Z')); b.tube([(XS,0,Z0),(XS,0,Z0+.99)],.014,BR,14); b.lathe((XS,0,Z0),[(.12,0),(.12,.012),(.03,.03)],BR,40)
    c=NB(); cart(c); o=c.out(R,'float',L1@T4((XC,0,Z0+.03))@R4(.30,4,'Z')@Matrix.Diagonal((1.3,1.3,1.3,1))); I.anim(o,'fn',lambda t:T4((0,0,lev('C',t)/1.3))); [b.tube([(XC+x,yy,Z0-.02),(XC+x,yy,Z0+HC+.05)],.0075,BS,10) for x,yy in((.0,-.50),(-.0,.50))]; b.bar([(XC,-RC-.02,Z0+HC+.055),(XC,RC+.02,Z0+HC+.055)],(1.,0,0),.05,.02,BR)
    # 눈금자: 소비 탱크 앞
    a=math.radians(118); q=(XC+(RC+.05)*math.cos(a),(RC+.05)*math.sin(a)); s=NB(); 
    s.bar([(0,0,Z0),(0,0,Z0+HC-.05)],(0,1.,0),.008,.045,BS)
    for i in range(41): z=Z0+.02+i*.05; s.bar([(-.020,.005,z),(.020 if i%5==0 else .004,.005,z)],(0,1.,0),.003,.0035,'kdi_ink')
    s.out(R,'gauge',L1@T4((*q,0))@R4(a-PI/2,4,'Z'))
    # 나선관: 탱크 → 가운데 곧은 관으로 올라가 → 아홉 바퀴를 돌아 내려와 → 소비 탱크
    zt,zb,rk,n=Z0+2.06,Z0+.30,.40,9; Q=[np.array([[XS-RS_+.02,0,Z0+.14],[XK+.10,0,Z0+.14]])]; u=np.linspace(0,PI/2,9); Q.append(np.stack([XK+.10-.10*np.sin(u),0*u,Z0+.14+.10*(1-np.cos(u))],1)); Q.append(np.array([[XK,0,Z0+.3],[XK,0,zt+.02]])); u=np.linspace(0,1,14)[1:]; Q.append(np.stack([XK+rk*np.sin(u*PI/2)**1.0*1.,0*u,zt+.02+.10*np.sin(u*PI)*1.],1)); u=np.linspace(0,TAU*n,n*56+1)[1:]; Q.append(np.stack([XK+rk*np.cos(u),rk*np.sin(u),zt+.02-(zt+.02-zb)*u/u[-1]],1)); u=np.linspace(0,1,10)[1:]; e=np.array([XK+rk,0,zb]); Q.append(np.stack([e[0]-.0*u,.0*u+.0+.22*np.sin(u*PI/2)*0+.0,zb-.0*u],1)[:0])
    end=Q[4][-1]; u=np.linspace(0,1,24)[1:]; p0,p1,p2,p3=end,end+np.array([0,.30,-.03]),np.array([XC+RC+.42,.36,Z0+.16]),np.array([XC+RC-.03,.0,Z0+.16]); p2=np.array([XC+RC+.40,.30,Z0+.16]); Q.append(np.stack([(1-v)**3*p0+3*v*(1-v)**2*p1+3*v*v*(1-v)*p2+v**3*p3 for v in u])); P=np.concatenate([q for q in Q if len(q)]); L=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]); m=int(L[-1]/.028); s_=np.linspace(0,L[-1],m); P=np.stack([np.interp(s_,L,P[:,i]) for i in range(3)],1); us=np.linspace(0,1,m); print('나선관 길이',round(L[-1],1),'m')
    g.tube(P,.040,'kdi_glasst',14,cap=False); w=NB(); w.tube(P,.031,'kdi_flow',12,cap=False,us=us); o=w.out(R,'flow',L1,sharp=80); o.visible_shadow=False
    b.tube([(XK,0,BZ),(XK,0,Z0+.12)],.03,BR,20); b.lathe((XK,0,BZ),[(.13,0),(.13,.02),(.05,.04)],BR,40)
    for a in(PI/6,PI/6+TAU/3,PI/6+2*TAU/3):                                                              # 나선을 받치는 세 기둥
        c_,s0=math.cos(a),math.sin(a); X_,Y_=XK+(rk+.085)*c_,(rk+.085)*s0; b.tube([(X_,Y_,BZ),(X_,Y_,zt+.10)],.013,BS,12); b.ball((X_,Y_,zt+.115),.024,BR,16); b.lathe((X_,Y_,BZ),[(.05,0),(.05,.012),(.02,.03)],BR,24)
        for i in range(n): ang=a%TAU; z=zt+.02-(zt+.02-zb)*(ang+TAU*i)/(TAU*n); b.tube([(X_,Y_,z-.044),(XK+(rk-.0)*c_,rk*s0,z-.044)],.007,BS,8)
    b.tube([(XK+.485*math.cos(q),.485*math.sin(q),zt+.10) for q in np.linspace(0,TAU,49)[:-1]],.009,BS,10,closed=True)
    for x in(XS-RS_-.03,(XS-RS_+XK+.1)/2): flange(b,(x,0,Z0+.14),(1,0,0),.041)
    flange(b,(XC+RC+.035,.045,Z0+.16),(1,.35,0),.041); flange(b,(XK,0,Z0+1.15),(0,0,1),.041)
    # 유가 쪽: 짧고 굵은 관, 큰 밸브, 기름통
    zv=Z0+.20; X1_,X2_=XC-RC+.02,XO+RO-.02; g.lathe((0,0,zv),[(.135,X1_),(.135,XV+.17)],'kdi_glass',64,ax='x'); g.lathe((0,0,zv),[(.135,XV-.17),(.135,X2_)],'kdi_glass',64,ax='x'); w=NB(); w.lathe((0,0,zv),[(.12,X1_-.03),(.12,X2_+.03)],'kdi_waterp',64,ax='x'); o=w.out(R,'fatw',L1); o.visible_shadow=False
    for x in(X1_-.05,XV+.19,XV-.19,X2_+.05): flange(b,(x,0,zv),(1,0,0),.136); [b.lathe((x,.158*math.cos(a),zv+.158*math.sin(a)),[(1e-4,-.022),(.010,-.022),(.010,.022),(1e-4,.022)],BS,6,ax='x') for a in np.arange(0,TAU,TAU/10)]
    b.lathe((0,0,zv),[(.14,XV-.17),(.165,XV-.12),(.19,XV-.05),(.19,XV+.05),(.165,XV+.12),(.14,XV+.17)],BR,64,ax='x'); b.lathe((XV,0,zv),[(.12,.10),(.125,.20),(.17,.215),(.17,.245),(.12,.255),(.095,.33),(.075,.42),(.06,.45),(.06,.52),(.04,.535),(.02,.54)],BR,64); b.b=None; [b.tube([(XV+s*.05,0,zv+.44),(XV+s*.05,0,zv+.72)],.011,BS,10) for s in(-1,1)]; b.bar([(XV-.075,0,zv+.72),(XV+.075,0,zv+.72)],(0,1.,0),.06,.03,BR); [b.lathe((XV+.147*math.cos(a),.147*math.sin(a),zv),[(1e-4,.262),(.011,.258),(.011,.245)],BS,6) for a in np.arange(0,TAU,TAU/8)]
    h=NB(); h.tube([(.25*math.cos(q),.25*math.sin(q),0) for q in np.linspace(0,TAU,73)[:-1]],.0165,'kdi_navl',16,closed=True); h.lathe((0,0,0),[(1e-4,-.03),(.05,-.03),(.055,-.02),(.055,.02),(.035,.035),(.02,.06),(1e-4,.065)],BR,32); [h.tube([(.045*math.cos(q),.045*math.sin(q),0),(.14*math.cos(q+.10),.14*math.sin(q+.10),.012),(.245*math.cos(q),.245*math.sin(q),0)],.0105,BR,10) for q in np.arange(5)*TAU/5]; h.tube([(0,0,-.5),(0,0,0)],.015,'kdi_bc',12); o=h.out(R,'wheel',L1@T4((XV,0,zv+.80))); I.anim(o,'fn',lambda t:T4((0,0,.085*wheel(t)))@R4(2.4*wheel(t),4,'Z'))
    d=NB(); z=BZ; pr=[(1e-4,z+.01),(RO-.02,z+.01),(RO,z),(RO+.012,z+.012),(RO+.012,z+.03),(RO,z+.045)]
    for k in range(3):
        zz=z+.045+.295*k; pr+=[(RO,zz),(RO,zz+.235),(RO+.014,zz+.25),(RO+.014,zz+.265),(RO,zz+.28)]
    zz=z+.95; pr+=[(RO,zz),(RO+.012,zz+.01),(RO+.012,zz+.03),(RO-.01,zz+.035),(RO-.02,zz+.012),(1e-4,zz+.012)]; d.lathe((XO,0,0),pr,'kdi_drum',112); d.lathe((XO-.22,.12,zz+.012),[(1e-4,.03),(.04,.03),(.045,.02),(.045,0)],BR,28); d.lathe((XO+.24,-.1,zz+.012),[(1e-4,.022),(.022,.022),(.024,.0)],BR,20); d.out(R,'drum1',L1,sharp=50)
    a=math.radians(82); q=(XO+(RO+.065)*math.cos(a),(RO+.065)*math.sin(a)); g.lathe((*q,0),[(.030,Z0-.02),(.030,Z0+.84)],'kdi_glass',28); w=NB(); w.lathe((0,0,0),[(1e-4,0),(.024,0),(.024,1),(1e-4,1)],'kdi_waterp',24); o=w.out(R,'og',L1@T4((*q,Z0-.02))); o.visible_shadow=False; I.anim(o,'fn',lambda t:Matrix.Diagonal((1,1,lev('O',t),1))); f_=NB(); f_.lathe((0,0,0),[(1e-4,.02),(.0235,.02),(.0235,-.004),(1e-4,-.004)],'kdi_bc',24); o=f_.out(R,'ogf',L1@T4((*q,Z0-.02))); I.anim(o,'fn',lambda t:T4((0,0,lev('O',t))))
    for z in(Z0-.03,Z0+.85): b.lathe((*q,z),[(1e-4,-.03),(.036,-.03),(.042,-.02),(.042,.02),(.036,.03),(1e-4,.03)],BR,28); b.tube([(*q,z),(XO+RO*math.cos(a)*.98,RO*math.sin(a)*.98,z)],.016,BR,12)
    b.out(R,'mbrass0',L1,sharp=44); o=g.out(R,'mglass',L1,sharp=50); o.visible_shadow=False
    def flow(t): setv('HEAD',head(t)); setv('TAIL',tail(t)); setv('HEAD2',0)
    drive('flowk',flow)
    # 빛: 탱크 바닥에서 올라오는 빛, 위에서 놋쇠를 짚는 빛
    P=lambda x,y_,z:tuple(L1@Vector((x,y_,z))); s=NB()
    for x,r in((XS,RS_),(XC,RC)): s.lathe((x,0,Z0-.012),[(r-.10,0),(r-.06,0)],LED,96)
    s.out(R,'under',L1,True)
    for p,t,e,an,c in((P(2.6,1.25,3.3),P(XS,0,1.5),110,34,WM),(P(XK-.1,2.45,3.3),P(XK,0,1.6),90,30,WM),(P(XC+.2,3.0,3.2),P(XC,0,1.5),120,36,WM),(P(XV,2.8,3.2),P(XV-.2,0,1.0),130,36,WM)): fix(R,p,t,e,an,c)
    for x in(-3.2,-1.1,1.1,3.2): R.spot(P(x,-1.25,3.28),P(x*.95,-.1,1.2),46,60,WM)
    B=['mbrass0','float','drum1','wheel','chip','ogf','gauge','mbase']; rim(R,P(2.6,3.6,2.8),P(1.4,0,1.5),1.4,2.2,90,NW,B); rim(R,P(-3.6,3.3,2.5),P(-2.0,0,1.1),1.4,2.2,120,NW,B); rim(R,P(-.3,3.9,1.2),P(-.3,0,1.3),5.,.6,45,WM,['mbrass0','drum1','wheel','float','chip']); rim(R,P(-5.2,-.6,2.2),P(-2.6,0,1.0),.8,2.,90,WM,B)
    rim(R,P(6.4,1.0,1.9),P(1.6,0,1.7),.5,2.4,15,NW,['mglass']); rim(R,P(-5.4,2.2,1.9),P(-.6,0,1.6),.4,2.2,11,NW,['mglass'])
    noon(R,24,6,9,8,480); noon(R,32,6,7,8,360); noon(R,27,17,15,4,320)
    # 천장: 물 모형을 따라가는 긴 홈 등 셋
    c=R.mb(); k=R.mb()
    for y_,l in((1.6,4.6),(2.3,3.8),(3.0,3.0)): c.b(-l,l,y_-.03,y_+.03,ZC-.025,ZC,M[BS]); k.b(-l+.02,l-.02,y_-.018,y_+.018,ZC-.028,ZC-.024,M[LED])
    mbo(R,c,'slot',L1,0,False); mbo(R,k,'slotg',L1,0,False,True); R.light(*P(0,2.3,0)[:2],ZC-.05,8,1.6,190,NW,A1); R.glow(*P(0,2.3,0)[:2],ZC-.05,8,1.6,26,NW,A1)
    # 창가와 안쪽
    for x in(19.1,): drape(R,[(x-.5,.62),(x+.5,.62)],.019,3.36,int(x),.12,.055,name='wdr',rail=False)
    drape(R,[(21.3,.62),(35.7,.62)],.019,3.40,8,name='drape1'); b=NB(); b.tube([(18.3,.62,3.40),(21.3,.62,3.40)],.017,BS,10); b.out(R,'wrail1'); bench(R,20.6,2.2,.05,2.0); bench(R,32.6,9.3,PI/2+.1,2.2); bench(R,33.9,7.4,PI/2,2.2)
    for y_ in(2,4,6,8,10): R.spot((35.0,y_,3.3),(35.85,y_,1.3),30,64,WM)
    for x,y_,e in((21,4,240),(31,8.5,260),(33,4,180)): R.light(x,y_,3.4,3,2.4,e,NW)
# ================================================================ 2. 글로벌·북한경제연구실: 어두운 산악 지형
GZ=.50; PH2=7.15                                                                                       # 지형 바닥 높이, 정지 화면의 이야기 시각
def story(t): return (I.lt(t,T)+PH2)%T
def fadeall(s): return 1-sm((s-10.35)/1.25)
HK=.78                                                                                                 # 지형 높이 배율(탁자 너머 사진판이 보이게)
def beam(R):
    """빛 머리에서 촬영 창까지: 옅은 빛 뿔과 네 모서리 선. 어디를 찍는지 이어 준다"""
    mb=bpy.data.materials.new('kdi_beam'); M['kdi_beam']=mb; mb.use_nodes=True; mb.node_tree.nodes.clear(); N=NT(mb.node_tree); q=N.n('ShaderNodeSeparateXYZ',i0=N.n('ShaderNodeUVMap').outputs[0]); g=N.math('MULTIPLY',N.math('POWER',q.outputs[1],1.8),val(N,'B')); lp=N.n('ShaderNodeLightPath').outputs['Is Camera Ray']
    e=N.n('ShaderNodeEmission',Color=(1,.90,.74,1),Strength=N.math('MULTIPLY',N.math('MULTIPLY',g,lp),N.math('ADD',.040,N.math('MULTIPLY',q.outputs[0],.9)))); N.n('ShaderNodeOutputMaterial',Surface=N.n('ShaderNodeAddShader',i0=e.outputs[0],i1=N.n('ShaderNodeBsdfTransparent').outputs[0]).outputs[0]); mb.cycles.emission_sampling='NONE'
    zt,zb=2.752,GZ+.32; k=lambda z:(2.752+.10-z)/(2.852-(GZ+.40)); b=NB(); C=[]
    for sx,sy in((-1,-1),(1,-1),(1,1),(-1,1)): C.append((np.array([sx*max(.128,TK.FX/2*k(zt)),sy*max(.110,TK.FY/2*k(zt)),zt]),np.array([sx*TK.FX/2*k(zb),sy*TK.FY/2*k(zb),zb])))
    n=14
    for i in range(4):
        (a0,a1),(b0,b1)=C[i],C[(i+1)%4]; P=np.stack([np.stack([a0+(a1-a0)*u,b0+(b1-b0)*u]) for u in np.linspace(0,1,n)]); uv=np.stack([np.zeros(2*n),np.repeat(1-np.linspace(0,1,n),2)],1); b.grid(P,'kdi_beam',uv=uv)
        T_=[a0+(a1-a0)*u for u in np.linspace(0,1,n)]; m0=len(T_); b.tube(T_,.0035,'kdi_beam',5,cap=False); b.U[-1][:]=np.stack([np.ones(m0*5),np.repeat(1-.75*np.linspace(0,1,m0),5)],1)[b.F[-1].ravel()-(b.n-m0*5)]
    o=b.out(R,'beam',smooth=False); o.visible_shadow=o.visible_glossy=o.visible_diffuse=False; o['lg']='glow'; I.anim(o,'fn',lambda t:T4((*TK.scan(story(t))[0],0)))
def plates(R):
    """지형 너머에 매단 라이트박스 열두 장. 창이 지나며 찍은 자리가 한 장씩 켜져 남는다"""
    A,B_=np.array([41.45,.95]),np.array([47.55,4.05]); L=np.linalg.norm(B_-A); u=(B_-A)/L; T=R.F@Matrix(((-u[0],u[1],0,B_[0]),(-u[1],-u[0],0,B_[1]),(0,0,1,0),(0,0,0,1))); W,H,gx,gz=1.0,.875,.115,.10; Z0=1.46; img=I.TX+'kdi_sat.jpg'; img=img if os.path.exists(img) else os.path.dirname(os.path.abspath(__file__))+'/kdi_sat.jpg'; b=NB(); fr=R.mb(); out=[]; w0=(L-6*W-5*gx)/2
    for k in range(12):
        c,r=k%6,k//6; x=w0+c*(W+gx); z=Z0+(1-r)*(H+gz); m=mat(f'kdi_sat{k}','#05060a',.22,coat=.6); N,p=nt(m); t=N.n('ShaderNodeTexImage',{'extension':'EXTEND'},Vector=N.n('ShaderNodeUVMap').outputs[0]); t.image=bpy.data.images.load(img,check_existing=True); N.t.links.new(N.mix(1.,(0,0,0,1),N.n('ShaderNodeMix',{'data_type':'RGBA','blend_type':'MULTIPLY'},i0=1.,i6=t.outputs[0],i7=(1.,.955,.875,1)).outputs[2]),p.inputs['Emission Color']); m.cycles.emission_sampling='NONE'; v=p.inputs['Emission Strength']
        q=NB(); uv=[((k%4+a)/4,1-(k//4+1-d)/3) for a,d in((.006,.006),(.994,.006),(.994,.994),(.006,.994))]; q.add([(x,0,z),(x+W,0,z),(x+W,0,z+H),(x,0,z+H)],[(0,1,2,3)],f'kdi_sat{k}',np.array(uv)); o=q.out(R,f'sat{k}',smooth=False); o.matrix_world=T; o['lg']='glow'
        for x0,x1,z0,z1 in((x-.022,x+W+.022,z-.022,z),(x-.022,x+W+.022,z+H,z+H+.022),(x-.022,x,z,z+H),(x+W,x+W+.022,z,z+H)): fr.b(x0,x1,-.012,.055,z0,z1,M[BD])
        fr.b(x-.01,x+W+.01,.004,.05,z-.01,z+H+.01,M['kdi_dk']); s0=TK.satsec(k); off=TK.satsec(k-8)-.1 if k>=8 else None      # 마지막 넉 장은 다음 바퀴의 첫 넉 장이 켜질 때까지 남는다
        def f(s,v=v,s0=s0,off=off):
            y=sm((s-s0)/.55); y=max(y,1-sm((s-off)/.7)) if off is not None else y*(1-sm((s-10.35-.09*(s0/.7))/1.0)); v.default_value=.03+1.65*y
        out.append(f)
    zt=Z0+2*H+gz; mbo(R,fr,'satf',None,.002).matrix_world=T; t=NB()
    for c in range(6): [t.tube([(w0+c*(W+gx)+e,.02,Z0),(w0+c*(W+gx)+e,.02,ZC)],.0045,BS,8) for e in(.12,W-.12)]
    t.tube([(w0-.1,.02,ZC-.06),(w0+6*W+5*gx+.1,.02,ZC-.06)],.012,BS,10); t.out(R,'satr').matrix_world=T; return out
def room2(R):
    D=np.load(I.TX+'kdi_terr.npz'); H=D['h'].astype('f8')*HK; ny,nx=H.shape; X_=np.linspace(TK.TX0,TK.TX1,nx); Y_=np.linspace(TK.TY0,TK.TY1,ny); q=100
    # 지형: 어두운 청동. 닳은 능선은 놋쇠빛, 물은 검은 거울
    m=mat('kdi_terr','#15110c',.75,.3); N,p=nt(m); uv=N.n('ShaderNodeUVMap').outputs[0]
    def im(f,ip='Linear'): x=N.n('ShaderNodeTexImage',{'interpolation':ip,'extension':'EXTEND'},Vector=uv); x.image=bpy.data.images.load(I.TX+f,check_existing=True); x.image.colorspace_settings.name='Non-Color'; return x.outputs[0]
    a=N.n('ShaderNodeSeparateColor',i0=im('kdi_terr_m.png')); l=N.n('ShaderNodeSeparateColor',i0=im('kdi_terr_l.png')); tm=N.n('ShaderNodeSeparateColor',i0=im('kdi_terr_l.png','Closest')); o=N.n('ShaderNodeTexCoord').outputs['Object']; n=N.noise(o,3.2,6,.62); fz=N.noise(o,60,4,.65); canopy=N.math('SUBTRACT',1,N.n('ShaderNodeTexVoronoi',{'feature':'SMOOTH_F1'},Vector=o,Scale=62.,Smoothness=.35).outputs[0])
    bu=N.math('MULTIPLY',a.outputs[0],N.n('ShaderNodeMapRange',Value=n,From_Min=.30,From_Max=.62,To_Min=.25,To_Max=1.).outputs[0]); dk=N.mix(fz,hexc('#26231e'),hexc('#4b443a')); dk=N.mix(N.math('MULTIPLY',a.outputs[2],.85),dk,hexc('#0f0d0a')); c=N.mix(bu,dk,hexc('#d2a457')); w=a.outputs[1]; fl=l.outputs[2]; c=N.mix(N.math('MULTIPLY',fl,.75),c,N.mix(a.outputs[0],hexc('#12100c'),hexc('#5f4a29'))); c=N.mix(w,c,hexc('#04070f')); N.t.links.new(c,p.inputs['Base Color'])
    r=N.math('SUBTRACT',N.math('ADD',N.math('ADD',.75,N.math('MULTIPLY',fl,.10)),N.math('MULTIPLY',fz,.16)),N.math('MULTIPLY',bu,.30)); r=N.n('ShaderNodeMix',i0=w,i2=r,i3=.045).outputs[0]; N.t.links.new(r,p.inputs['Roughness']); N.t.links.new(N.math('SUBTRACT',.22,N.math('MULTIPLY',fl,.12)),p.inputs['Specular IOR Level']); N.t.links.new(N.math('MULTIPLY',N.math('ADD',.10,N.math('MULTIPLY',bu,.62)),N.math('SUBTRACT',1,w)),p.inputs['Metallic']); N.t.links.new(N.n('ShaderNodeBump',Strength=N.math('MULTIPLY',.75,N.math('SUBTRACT',1,N.math('MAXIMUM',w,N.math('MULTIPLY',fl,.7)))),Distance=.010,Height=N.math('SUBTRACT',N.math('MULTIPLY',canopy,.8),N.math('ADD',N.math('MULTIPLY',a.outputs[2],1.1),N.math('MULTIPLY',fz,.25)))).outputs[0],p.inputs['Normal'])
    on=lambda th,NN:NN.math('ADD',.17,NN.math('MULTIPLY',.83,NN.math('MULTIPLY',NN.n('ShaderNodeMapRange',{'interpolation_type':'SMOOTHSTEP'},Value=NN.math('SUBTRACT',val(NN,'S'),th),From_Min=0.,From_Max=.55).outputs[0],val(NN,'F')))); p.inputs['Emission Color'].default_value=(1,.52,.17,1); N.t.links.new(N.math('MULTIPLY',N.math('MULTIPLY',l.outputs[0],1.9),on(N.math('MULTIPLY',tm.outputs[1],TK.SCAN_T),N)),p.inputs['Emission Strength']); m.cycles.emission_sampling='NONE'
    gx,gy=np.meshgrid(X_,Y_); u,v=(gx-TK.TX0)/(TK.TX1-TK.TX0),1-(gy-TK.TY0)/(TK.TY1-TK.TY0); b=NB(); b.grid(np.stack([gx,gy,GZ+H],-1).transpose(1,0,2),'kdi_terr',uv=np.stack([u,v],-1).transpose(1,0,2).reshape(-1,2)); b.out(R,'terrain',sharp=70)
    mat('kdi_sea','#040914',.07,coat=.5); s=NB(); s.grid(np.array([[[x_,y_,GZ+.002] for y_ in(TK.TY0,TK.TY1)] for x_ in(TK.TX0,TK.TX1)]),'kdi_sea',flip=False); s.out(R,'sea',smooth=False); s=NB(); E=[np.stack([X_,X_*0+TK.TY0,GZ+H[0]],1),np.stack([X_,X_*0+TK.TY1,GZ+H[-1]],1)[::-1],np.stack([Y_*0+TK.TX0,Y_,GZ+H[:,0]],1)[::-1],np.stack([Y_*0+TK.TX1,Y_,GZ+H[:,-1]],1)]
    for e in E: lo=e.copy(); lo[:,2]=GZ-.02; s.grid(np.stack([lo,e],1),BD)
    s.out(R,'skirt',sharp=60)
    # 탁자: 검은 화강석 덩어리, 놋쇠 선
    x0,x1,y0,y1=TK.TX0,TK.TX1,TK.TY0,TK.TY1; t=R.mb(); t.b(x0-.10,x1+.10,y0-.10,y1+.10,.09,GZ-.03,M[GR]); t.b(x0-.02,x1+.02,y0-.02,y1+.02,.02,.09,M['kdi_dk']); mbo(R,t,'table',None,.01); t=R.mb(); [t.b(x0-.03,x1+.03,yy-.02,yy+.02,GZ-.03,GZ+.012,M[BS]) for yy in(y0-.018,y1+.018)]; [t.b(xx-.02,xx+.02,y0-.038,y1+.038,GZ-.03,GZ+.012,M[BS]) for xx in(x0-.018,x1+.018)]; mbo(R,t,'tabler',None,.002); g=R.mb(); mat('kdi_led3','#ffd9a0',.5,emit=.9); g.b(x0-.03,x0-.018,y0,y1+.03,.034,.052,M['kdi_led3']); g.b(x0-.03,x1,y1+.018,y1+.03,.034,.052,M['kdi_led3']); mbo(R,g,'tableg',None,0,False,True)
    # 댐, 공장, 마을, 불빛
    W=lambda i,j:(TK.TX0+(i+.5)/q,TK.TY0+(j+.5)/q); hh=lambda i,j:GZ+H[int(np.clip(j,0,ny-1)),int(np.clip(i,0,nx-1))]; mb=mat('kdi_bead','#1a0f05',.5); NN,pp=nt(mb); pp.inputs['Emission Color'].default_value=(1,.60,.25,1); th=NN.n('ShaderNodeSeparateXYZ',i0=NN.n('ShaderNodeUVMap').outputs[0]).outputs[0]; NN.t.links.new(NN.math('MULTIPLY',26.,on(NN.math('MULTIPLY',th,1.),NN)),pp.inputs['Emission Strength']); mb.cycles.emission_sampling='NONE'
    ax,ay,tx,ty,e0,e1,z0,top=D['dam']; z0,top=z0*HK,top*HK; d=NB(); nn=np.array([-ty,tx]); tt=np.array([tx,ty]); k=np.linspace(-e1,e0,33); mid=(e0-e1)/2; half=(e0+e1)/2; bow=lambda s_:-3.2*(1-((s_-mid)/half)**2)*0+3.0*(1-((s_-mid)/half)**2); O=[]
    for s_ in k: c_=np.array([ax,ay])+nn*s_+tt*bow(s_); up_,dn=c_+tt*1.1,c_-tt*1.1; ft=c_-tt*5.2; zz=min(hh(*c_)-.01,GZ+top); O.append([(*W(*ft),GZ+z0-.03),(*W(*dn),GZ+top-.012),(*W(*dn),GZ+top+.012),(*W(*up_),GZ+top+.012),(*W(*up_),GZ+z0-.03)])
    d.grid(np.array(O),'kdi_dam'); mat('kdi_dam','#cfc6b4',.6) if 'kdi_dam' not in M else 0; [d.tube([(*W(*(np.array([ax,ay])+nn*s_+tt*(bow(s_)-1.4))),GZ+top+.0),(*W(*(np.array([ax,ay])+nn*s_+tt*(bow(s_)-4.8))),GZ+z0+.02)],.006,'kdi_dam',6) for s_ in np.linspace(mid-half*.5,mid+half*.5,6)]; d.out(R,'dam',sharp=30)
    f=R.mb(); r=R_(12)
    for i,j in D['F']:
        x,y=W(i,j); z=hh(i,j); an=r.random()*3
        for a_,b_,w_,d_,h_ in((0,0,.13,.055,.036),(.02,.075,.09,.05,.028),(-.07,-.07,.06,.045,.045)): xx,yy=x+a_*math.cos(an)-b_*math.sin(an),y+a_*math.sin(an)+b_*math.cos(an); f.box((xx,yy,z+h_/2-.004),(w_,d_,h_+.012),M['kdi_fab'] if 'kdi_fab' in M else mat('kdi_fab','#7d7264',.6),an)
        for q_ in(-.085,.088): xx,yy=x+q_*math.cos(an)-.045*math.sin(an),y+q_*math.sin(an)+.045*math.cos(an); f.cyl((xx,yy,z-.01),.0085,.13,M['kdi_fab'],14,.006)
    bd=NB(); L=D['L']
    for ii,jj,s_,_,t0,kd in L:
        x,y=W(ii,jj); z=hh(ii,jj); 
        if kd==0: w_,d_,h_=r.uniform(.011,.018),r.uniform(.010,.015),r.uniform(.008,.013); f.box((x,y,z+h_/2-.002),(w_,d_,h_+.004),M['kdi_fab'],r.random()*3)
        zz=z+(.016 if kd==0 else .048 if kd==1 else .02 if kd==3 else 0); zz=GZ+top+.02 if kd==2 else zz; rr=.0052 if kd!=1 else .0062; n0=bd.n; bd.lathe((x,y,zz),[(1e-4,-rr),(rr*.8,-rr*.6),(rr,0),(rr*.8,rr*.6),(1e-4,rr)],'kdi_bead',8); bd.U[-1][:]=(t0+r.uniform(0,.35),0)
    mbo(R,f,'fab',None,0,False); bd.out(R,'beads',None,True)
    # 촬영 창: 천장 레일을 달리는 놋쇠 가로대와 빛 머리. 네모난 빛은 천장 위에 숨긴 투영등이 만든다
    b=NB(); q_=np.concatenate([TK.P_,TK.P_[:1]]); b.bar(np.concatenate([q_,np.full((len(q_),1),2.985)],1),(0,0,1.),.028,.04,BS); [b.tube([(x_,y_,3.0),(x_,y_,ZC)],.0045,BD,6) for x_,y_ in TK.P_[[0,7,20,33,46,len(TK.P_)-1]]]; b.out(R,'track').visible_shadow=False; rim(R,(42.2,8.8,1.2),(43.6,7.35,3.),7.,5.,46,WM,['track'])                      # 천장 레일: 훑는 길 그대로 휘어 있다
    b=R.mb(); b.b(-.17,.17,-.15,.15,2.76,2.83,M[BR]); b.cyl((0,0,2.83),.013,.14,M[BR],16); b.b(-.05,.05,-.03,.03,2.93,2.962,M[BD]); hd=mbo(R,b,'head',None,.006); hd.visible_shadow=False; b=R.mb(); b.b(-.13,.13,-.112,.112,2.752,2.761,M['kdi_lens']); hl=mbo(R,b,'lens',None,0,False,True); hl.visible_shadow=hl.visible_glossy=False
    for o_ in(hd,hl): I.anim(o_,'fn',lambda t:T4((*TK.scan(story(t))[0],0)))
    nd=bpy.data.materials.new('kdi_nd'); M['kdi_nd']=nd; nd.use_nodes=True; nd.node_tree.nodes.clear(); NN=NT(nd.node_tree); NN.n('ShaderNodeOutputMaterial',Surface=NN.n('ShaderNodeBsdfTransparent',Color=(.42,.42,.42,1)).outputs[0]); ZL,ZM=8.6,4.05; k_=(ZL-ZM)/(ZL-GZ-.40); ld=bpy.data.lights.new('kdi_scan','SPOT'); ld.energy=SCANE; ld.spot_size=math.radians(28); ld.spot_blend=.05; ld.shadow_soft_size=.022; ld.color=(1,.95,.87)
    hx,hy=TK.FX/2*k_,TK.FY/2*k_; b=R.mb(); [b.b(x0_,x1_,y0_,y1_,ZM-.004,ZM+.004,M['kdi_dk']) for x0_,x1_,y0_,y1_ in((-1.7,-hx,-1.7,1.7),(hx,1.7,-1.7,1.7),(-hx,hx,-1.7,-hy),(-hx,hx,hy,1.7))]; e=.028; [b.b(x0_,x1_,y0_,y1_,ZM-.001,ZM+.001,M['kdi_nd']) for x0_,x1_,y0_,y1_ in((-hx+e,hx-e,-hy+e,hy-e),(-hx*.70,hx*.70,-hy,-hy+e),(-hx*.70,hx*.70,hy-e,hy),(-hx,-hx+e,-hy*.70,hy*.70),(hx-e,hx,-hy*.70,hy*.70))]; pl=mbo(R,b,'mask',None,0,False)          # 네모난 촬영 창: 천장 위 가림판의 구멍
    lo=bpy.data.objects.new('kdi_scan',ld); bpy.context.scene.collection.objects.link(lo); lo.matrix_world=R.F@T4((0,0,ZL)); lo['lg']='glow'; lo.visible_glossy=False; pl.parent=lo; pl.matrix_parent_inverse=(R.F@T4((0,0,ZL))).inverted(); pl.matrix_world=R.F.copy(); I.anim(lo,'fn',lambda t:T4((*TK.scan(story(t))[0],0)))
    # 천장: 검은 빈 면 대신 어두운 놋쇠 살. 위에서 은은히 비친다. 바닥은 옅은 빛으로 결이 보이게
    c=R.mb(); [c.b(x,x+.022,.9,YA-.12,3.27,3.45,M['kdi_fin']) for x in np.arange(36.75,49.7,.36)]; R.out(c,'kdi_fins2',.002)
    for x in(38.9,42.9,46.9): R.glow(x,6.0,3.24,3.4,8.6,11,(1,.86,.66),0,True)
    for x,y,e in((38.4,11.8,24),(37.9,8.4,24)): R.glow(x,y,2.9,2.4,1.0,e,(1,.92,.82))
    beam(R); PL=plates(R)
    def clk(t):
        s_=story(t); [f(s_) for f in PL]; setv('B',TK.scan(s_)[1]); setv('S',s_); setv('F',fadeall(s_)); ld.energy=SCANE*TK.scan(s_)[1]
    drive('scank',clk); bl=bpy.data.collections.new('kdi_scan_blk'); [bl.objects.link(o_) for o_ in bpy.data.objects if any(o_.name.startswith('kdi_'+q_) for q_ in('mask','terrain','dam','fab','skirt','sea','table'))]; lo.light_linking.blocker_collection=bl; lo.light_linking.receiver_collection=bl          # 천장 위의 숨긴 투영등: 천장은 이 빛만 가리지 않는다
    # 빛: 능선을 스치는 낮은 찬빛과 아주 옅은 따뜻한 빛
    B=['terrain','dam','fab','skirt']; rim(R,(49.0,1.4,2.55),(43.2,7.6,.7),1.5,.4,3400,CO,B); rim(R,(38.6,2.2,2.5),(43.4,7.2,.7),1.2,.4,420,CO,B); rim(R,(49.6,10.6,2.7),(44.,7.5,.8),1.0,.4,30,WM,B); rim(R,(43.0,8.0,3.40),(43.4,7.4,.5),6.6,5.4,10,(.96,.97,1),B); rim(R,(38.6,12.6,3.2),(41.,9.,.4),1.6,.8,8,NW,['table','tabler','skirt'])
    noon(R,39,8,5,6,175); noon(R,45,17,15,4,300)
    # 둘레: 창을 막은 벨벳, 안쪽 벨벳
    drape(R,[(36.4,.62),(53.7,.62)],.019,3.40,5,name='drape2'); drape(R,np.concatenate([[(49.9,.75)],arc(48.4,2.6,2.0,-40,0,14)[:,:2],[(50.4,10.95)]]),.019,3.40,11,name='drape3')
    R.glow(50.05,6.9,3.36,.10,7.6,105,(.80,.88,1)); R.glow(43.5,.98,3.36,13.,.10,150,(.80,.88,1))
    for x,y,e in((38.2,6,96),(43.6,8,8),(47.5,6,12)): R.light(x,y,3.42,3,2.6,e,(.88,.93,1))
SCANE=90000.
def finale(R):
    """통로 끝: 유리 종 두 겹 속의 놋쇠 원기. 무게의 기준"""
    x=R.END-.12; b=R.mb(); g=R.mb(); t=R.mb(); b.b(x-.05,x,YA,YB,.02,3.34,M[GR]); g.b(x-.075,x-.06,12.05,13.95,2.62,2.64,M[LED]); [t.b(x-.08,x-.05,y-.012,y+.012,.6,2.66,M[BS]) for y in(12.0,14.0)]; [t.b(x-.08,x-.05,11.99,14.01,z-.012,z+.012,M[BS]) for z in(.6,2.66)]; b.b(x-.062,x-.055,12.0,14.0,.6,2.66,M['kdi_navd']); R.out(b,'kdi_fin',.004); R.out(t,'kdi_fint',.002); R.out(g,'kdi_fing',0,glow=True)
    c=(x-.95,13.0); b=NB(); b.lathe((*c,0),[(1e-4,1.0),(.40,1.0),(.415,.985),(.415,.10),(.385,.095),(.385,.02)],GR,96); b.lathe((*c,0),[(.416,.88),(.421,.88),(.421,.892),(.416,.892)],BS,96); b.lathe((*c,1.0),[(.33,0),(.33,.03),(.31,.045),(1e-4,.045)],BR,96); b.lathe((*c,1.045),[(.17,0),(.17,.02),(1e-4,.02)],'kdi_mar',72); b.lathe((*c,1.065),[(1e-4,0),(.135,0),(.14,.006),(.14,.27),(.134,.28),(1e-4,.282)],'kdi_bc',96); b.out(R,'kilo'); g=NB()
    for r,h in((.30,.74),(.22,.50)): q=np.linspace(0,PI/2,16); g.lathe((*c,1.045),[(r,0),(r,h-r)]+[(r*math.cos(a)+1e-4,h-r+r*math.sin(a)) for a in q],'kdi_glass',72); g.lathe((*c,1.045+h),[(1e-4,.045),(.015,.04),(.02,.022),(.012,.0)],BR if r<.2 else 'kdi_glassw',20)
    o=g.out(R,'bell',sharp=60); o.visible_shadow=False; fix(R,(c[0]-1.5,c[1]-.5,3.1),(*c,1.2),420,24,NW); R.spot((c[0]-1.7,c[1]+.9,3.2),(*c,1.2),90,26,WM); rim(R,(c[0]-1.8,c[1]-1.2,1.9),(*c,1.2),.7,1.4,26,NW,['kilo']); rim(R,(c[0]-1.4,c[1]+1.3,1.5),(*c,1.2),.3,1.4,14,WM,['kilo'])
def build(R):
    mats(); mat('kdi_navd','#0b1530',.32,coat=.3); m=mat('kdi_lens','#dfeaff',.5,emit=3); q=water('kdi_waterp'); q.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value=.10; shellK(R); finale(R); r=os.environ.get('ROOMS','012')
    for k,f in enumerate((room0,room1,room2)):
        if str(k) in r: n=set(I.ANIM); f(R); hold(R,k,n)
    for k in('kdi_water','kdi_waterp','kdi_flow','kdi_men','kdi_tl','kdi_die','kdi_lens'):                      # 움직이는 약한 발광체는 광원 목록에서 뺀다(잡티가 화면 전체에서 달라지지 않게)
        if k in M: M[k].cycles.emission_sampling='NONE'
