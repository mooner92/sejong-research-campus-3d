"""한국직업능력연구원(KRIVET) 8층: 마스터 공방 · XR 훈련장 · 경력의 길. 기술이 손에 잡히는 공방. 배치와 사물은 창작"""
from real import *
TAU=2*math.pi; C_,S_=math.cos,math.sin
# ---------- 재질 ----------
def ply(name,axis=2,period=.012,a='#ecd8b8',c='#b48c5e',rough=.55):
    """합판 단면: 결이 다른 단판이 번갈아 쌓인 줄무늬(axis 방향으로 적층)"""
    m=mat(name,a,rough); N,p=nt(m); o=N.n('ShaderNodeTexCoord').outputs['Object']; q=N.n('ShaderNodeSeparateXYZ',i0=o); n=N.noise(o,3.,3)
    f=N.math('FRACT',N.math('DIVIDE',q.outputs[axis],period)); k=N.math('ADD',f,N.math('MULTIPLY',N.math('SUBTRACT',n,.5),.12)); g=N.noise(N.n('ShaderNodeMapping',Vector=o,Scale=(9,9,220)).outputs[0],1.,2)
    x=N.mix(N.math('MULTIPLY',g,.35),N.ramp(k,[(0,a),(.46,a),(.54,c),(.94,c),(1,a)]),hexc('#7d5a34')); N.t.links.new(x,p.inputs['Base Color']); return m
def em(name,col,e): return mat(name,col,.5,emit=e)
def see(name,img,e=4.):
    """밝기를 불투명도로 쓰는 공중 투영 패널"""
    m=mat(name,'#000000',.4); N,p=nt(m); t=N.n('ShaderNodeTexImage',Vector=N.n('ShaderNodeUVMap').outputs[0]); t.image=bpy.data.images.load(I.TX+img+'.png',check_existing=True); N.t.links.new(t.outputs[0],p.inputs['Emission Color']); p.inputs['Emission Strength'].default_value=e
    q=N.n('ShaderNodeSeparateColor',i0=t.outputs[0]); l=N.math('MAXIMUM',q.outputs[0],N.math('MAXIMUM',q.outputs[1],q.outputs[2])); N.t.links.new(N.math('MINIMUM',N.math('ADD',N.math('MULTIPLY',l,.95),.07),1),p.inputs['Alpha'])
def stuff():
    pbr('kv_birch','white_maple_veneer',1.6,tint='#fbecd4',rough=.8,bump=.3); pbr('kv_birch2','white_maple_veneer',1.6,tint='#fbecd4',rough=.8,bump=.3,rot=1.5708); pbr('kv_lum','oak_veneer_01',1.2,tint='#ffe6c2',rough=.95,val=1.25); pbr('kv_wal','walnut_veneer',1.2,rough=.7)
    pbr('kv_conc','brushed_concrete',3.2,rough=.31,bump=.12,val=.98,sat=.2); pbr('kv_dark','hangar_concrete_floor',3.4,rough=.30,bump=.12,val=.75,sat=.4); pbr('kv_warm','brushed_concrete',3.0,rough=.32,bump=.12,val=.80,sat=.3)
    pbr('kv_pbk','smoked_walnut_veneer',1.2,rough=.75,bump=.4,val=.27,sat=.8); ply('kv_ply'); ply('kv_plyx',0,.007); ply('kv_plyc',2,.0052)
    mat('kv_blk','#15171a',.42,.55); mat('kv_matt','#101214',.75); mat('kv_org','#ff5410',.32,coat=.5); mat('kv_stl','#b9bec4',.27,1); mat('kv_pol','#e4e6e8',.09,1); mat('kv_ti','#a9aeb6',.34,.9); mat('kv_fan','#d3d6da',.38,.62); mat('kv_brz','#a8774a',.3,1); mat('kv_hot','#6b5a78',.32,1); mat('kv_cop','#d08a5c',.24,1); mat('kv_wht','#e9e8e4',.3,coat=.3); mat('kv_gry','#5b6067',.5); mat('kv_rub','#1b1c1e',.85); mat('kv_brs','#d9b264',.2,1)
    mat('kv_disc','#ff5a14',.62); mat('kv_cut','#ff4a12',.45); mat('kv_card','#cfa877',.8); mat('kv_opal','#fff6ea',.4,emit=5.5)
    em('kv_ledw','#ffeedb',7); em('kv_ledo','#ff6a1c',7); em('kv_ledc','#8fd8ff',3); em('kv_nose','#fff0de',3); em('kv_fire','#ff5a14',16); em('kv_cold','#eef6ff',7); em('kv_grn','#5dff8a',4)
    glass('kv_gls','#e9f1f2',.04,.004,.03); glass('kv_dome','#f7fbfb',.02,.01,.0); glass('kv_pvc','#ffb488',.03,.06,.0); see('kv_h0','krivet_holo0'); see('kv_h1','krivet_holo1')
    # 경력의 선: 길이를 따라 흰빛 → 주황, 흐르는 맥동
    m=mat('kv_path','#1a0d06',.4); N,p=nt(m); u=N.n('ShaderNodeSeparateXYZ',i0=N.n('ShaderNodeUVMap').outputs[0]); N.t.links.new(N.ramp(u.outputs[0],[(0,'#ffe6c4'),(.3,'#ffcf96'),(.65,'#ff9440'),(1,'#ff6a20')]),p.inputs['Emission Color']); N.t.links.new(N.math('ADD',.35,N.math('MULTIPLY',u.outputs[0],1.5)),p.inputs['Emission Strength'])
    # 타공 자작 합판(공구 벽)
    m=pbr('kv_peg','white_maple_veneer',1.6,tint='#fbecd4',rough=.85,bump=.3); N,p=nt(m); q=N.n('ShaderNodeSeparateXYZ',i0=N.n('ShaderNodeTexCoord').outputs['Object']); f=[N.math('SUBTRACT',N.math('FRACT',N.math('DIVIDE',q.outputs[i],.06)),.5) for i in(1,2)]; d=N.math('SQRT',N.math('ADD',N.math('MULTIPLY',f[0],f[0]),N.math('MULTIPLY',f[1],f[1]))); c=p.inputs['Base Color'].links[0].from_socket; N.t.links.new(N.mix(N.math('LESS_THAN',d,.11),c,hexc('#1a130c')),p.inputs['Base Color'])
# ---------- 모형 배치 ----------
def _w(o): return (_w(o.parent)@o.matrix_parent_inverse if o.parent else Matrix())@o.matrix_basis
BB={}
def bb(n,only=None):
    k=(n,only)
    if k not in BB: P=[_w(o)@Vector(v) for o in asset(n,only).objects if o.type=='MESH' for v in o.bound_box]; BB[k]=(Vector([min(p[i] for p in P) for i in range(3)]),Vector([max(p[i] for p in P) for i in range(3)]))
    return BB[k]
ONLY={'bench_vice_01':'bench_vice','bolt_cutters_01':'bolt_cutters_01','ratchet_wrench':'ratchet_wrench','metal_tool_chest':'metal_tool_chest','vintage_hand_drill':'vintage_hand_drill','retro_multimeter':'LOD0','screwdrivers_02':'_a'}
def put(R,n,x,y,z=.02,rot=0,s=1.):
    """바닥(또는 상판 z)에 닿게 놓기"""
    o=ONLY.get(n); q=place(n,R.F,x,y,z-bb(n,o)[0].z*s,rot,s,o)
    if n in TINT: q.instance_collection=tinted(n,*TINT[n])
    return q
def tinted(n,h=.5,s=1.,v=1.):
    """낡은 녹색 공구류를 팔레트(주황·흑연색)에 맞춰 색만 바꾼 사본"""
    k='kv:'+n
    if k in COL: return COL[k]
    src=asset(n,ONLY.get(n)); c=bpy.data.collections.new('A_kv_'+n); mp={o:o.copy() for o in src.objects}; ms={}
    for o,q in mp.items():
        c.objects.link(q)
        if o.parent in mp: q.parent=mp[o.parent]
        if o.type!='MESH': continue
        q.data=o.data.copy()
        for i,m in enumerate(q.data.materials):
            if not m: continue
            if m not in ms:
                w=ms[m]=m.copy(); N=NT(w.node_tree); P=[e for e in w.node_tree.nodes if e.type=='BSDF_PRINCIPLED']
                if P and P[0].inputs['Base Color'].links: g=N.n('ShaderNodeHueSaturation',Hue=h,Saturation=s,Value=v,Color=P[0].inputs['Base Color'].links[0].from_socket); N.t.links.new(g.outputs[0],P[0].inputs['Base Color'])
            q.data.materials[i]=ms[m]
    COL[k]=c; return c
TINT={'metal_tool_chest':(.54,1.02,1.35),'tool_cart':(.5,.06,.62),'metal_toolbox':(.5,.05,.45),'drill_press_01':(.5,.12,1.0),'old_drill_press':(.5,.10,1.1),'metal_stool_03':(.5,.1,.5),'portable_welding_cart':(.5,.55,.9)}
def tree(R,x,y,s=1.,rot=0):
    """화분 나무(변종 하나만): 검은 철 화분"""
    b=R.mb(); b.lathe((x,y,.02),[(.001,0),(.21,0),(.24,.02),(.27,.46),(.25,.46),(.24,.40),(.001,.40)],M['kv_matt'],40); b.cyl((x,y,.38),.24,.03,M['trunk'],24); R.out(b,'kv_pot',0,True); o=place('pachira_aquatica_01',R.F,x,y,.40,rot,s,'_d',Matrix.Translation((-4.06,-.09,0))); return o
X_,Y_,Z_=Vector((1,0,0)),Vector((0,1,0)),Vector((0,0,1))
#        길이 방향(머리 쪽), 납작한 면의 법선
TOOL={'combination_wrench':(Y_,Z_),'cross_pein_hammer':(Z_,-Y_),'flathead_screwdriver':(Z_,-Y_),'adjustable_wrench':(Z_,-Y_),'pliers':(Z_,-Y_),'tongue_groove_pliers':(Y_,Z_),'pipe_wrench':(Z_,-Y_),'rusted_hacksaw':(X_,-Y_),'handsaw_wood':(-Y_,X_),'hatchet':(Z_,X_),'wooden_hammer_01':(Z_,-Y_),'screwdriver':(Z_,-Y_),'screwdrivers_02':(Y_,Z_),'bolt_cutters_01':(Z_,-Y_),'crowbar_01':(Z_,X_),'ratchet_wrench':(Z_,X_),'sledgehammer_01':(Z_,-Y_)}
def hang(M0,n,pos,up,out,s=1.,par=None):
    """공구를 임의의 면에 건다: pos 중심, up 길이 방향, out 면의 법선"""
    o_=ONLY.get(n); v,w=TOOL[n]; u=v.cross(w); a,b=bb(n,o_); c=(a+b)/2; up=Vector(up).normalized(); out=Vector(out); out=(out-up*out.dot(up)).normalized(); ri=up.cross(out)
    A=Matrix((u,v,w)).to_4x4(); B=Matrix((ri,up,out)).transposed().to_4x4(); m=M0@Matrix.Translation(pos)@B@Matrix.Scale(s,4)@A@Matrix.Translation(-c)
    o=bpy.data.objects.new('kv_t',None); o.instance_type='COLLECTION'; o.instance_collection=asset(n,o_); bpy.context.scene.collection.objects.link(o); o.matrix_world=m
    if par: o.parent=par; o.matrix_parent_inverse=par.matrix_world.inverted()
    return o
def L_(x,y,z=0,r=0): return Matrix.Translation((x,y,z))@Matrix.Rotation(r,4,'Z')
def scr(R,L,w,h,img,e=1.5):
    """화면(L 의 -y 쪽에서 바르게 보임). 빛은 전시 조명 그룹"""
    k='kvs_'+img
    if k not in M: m=mat(k,'#020203',.2,coat=.3); N,p=nt(m); t=N.n('ShaderNodeTexImage',Vector=N.n('ShaderNodeUVMap').outputs[0]); t.image=bpy.data.images.load(I.TX+img+'.png',check_existing=True); N.t.links.new(t.outputs[0],p.inputs['Emission Color']); p.inputs['Emission Strength'].default_value=e
    quad(R,L,w,h,k)
def quad(R,L,w,h,k):
    me=bpy.data.meshes.new(k); me.from_pydata([(-w/2,0,-h/2),(w/2,0,-h/2),(w/2,0,h/2),(-w/2,0,h/2)],[],[(0,1,2,3)]); me.uv_layers.new(name='UVMap').data.foreach_set('uv',[0,0,1,0,1,1,0,1]); me.materials.append(M[k]); o=bpy.data.objects.new(k,me); bpy.context.scene.collection.objects.link(o); o.matrix_world=R.F@L; o['lg']='glow'; return o
def tube(R,paths,rad,m,name,glow=True):
    o=I.tubes(R.F,paths,rad,M[m],name)
    if glow: o['lg']='glow'
    return o
def ring(b,c,r,w,h,m,n=96): b.lathe(c,[(r-w/2,0),(r+w/2,0),(r+w/2,h),(r-w/2,h),(r-w/2,0)],M[m],n)
# ---------- 회전체·날개 ----------
def xl(b,prof,m,n=72,a0=0,a1=TAU,cut=None):
    """x축 회전체(닫힌 윤곽 [(x,r)]). a0~a1 만 남기고 잘린 면은 cut 재질"""
    full=abs(a1-a0-TAU)<1e-6; k=len(prof); N=n if full else n+1; vs=[(x,r*C_(a),r*S_(a)) for a in [a0+(a1-a0)*i/n for i in range(N)] for x,r in prof]
    b.add(vs,[(i*k+j,i*k+(j+1)%k,((i+1)%N)*k+(j+1)%k,((i+1)%N)*k+j) for i in range(n) for j in range(k)],M[m])
    if not full: b.add(vs[:k],[tuple(range(k))],M[cut or m]); b.add(vs[-k:],[tuple(range(k-1,-1,-1))],M[cut or m])
def sh(p,t): return p+[(x,r-t) for x,r in p[::-1]]
def blades(b,x,r0,r1,n,c0,c1,g0,g1,m,th=.010,sweep=0,cam=.10,nr=3,nc=4,a0=0,a1=TAU,ph=0):
    """날개열: 뿌리/끝 시위 c, 비틀림 g(도), 휨 cam"""
    full=abs(a1-a0-TAU)<1e-6; g0,g1=math.radians(g0),math.radians(g1); ss=[-.5+i/nc for i in range(nc+1)]; loop=[(s,1) for s in ss]+[(s,-1) for s in ss[-2:0:-1]]; k=len(loop)
    for i in range(n):
        f=TAU*i/n+ph
        if not full and not a0<=f%TAU<=a1 and not a0<=f%TAU+TAU<=a1: continue
        vs=[]
        for j in range(nr+1):
            t=j/nr; r=r0+(r1-r0)*t; c=c0+(c1-c0)*t; g=g0+(g1-g0)*t**.8; h=th*(1-.55*t)
            for s,q in loop: d=cam*c*(1-4*s*s)+q*h*math.sqrt(max(0,1-(2*s)**2))*.5; ax=s*c*C_(g)-d*S_(g)+sweep*(t*t-.6*t); tg=s*c*S_(g)+d*C_(g); a=f+tg/r; vs.append((x+ax,r*C_(a),r*S_(a)))
        b.add(vs,[(j*k+i_,j*k+(i_+1)%k,(j+1)*k+(i_+1)%k,(j+1)*k+i_) for j in range(nr) for i_ in range(k)]+[tuple(range(nr*k,nr*k+k))],M[m])
def gear(b,c,r,z,th,m,hole=.2,spokes=0):
    """평기어(z축)"""
    P=[]
    for i in range(z):
        for u,q in((-.25,.9),(-.13,1.06),(.13,1.06),(.25,.9)): a=(i+u)*TAU/z; P.append((c[0]+r*q*C_(a),c[1]+r*q*S_(a)))
    if spokes:
        for i in range(spokes): a=TAU*i/spokes; k_=[(c[0]+r*q*C_(a)-w*r*S_(a),c[1]+r*q*S_(a)+w*r*C_(a)) for q,w in((.1,-.085),(.80,-.055),(.80,.055),(.1,.085))]; b.prism(k_,c[2]+th*.2,c[2]+th*.8,M[m])
        b.lathe(c,[(r*.09,-.5*th),(r*.23,-.5*th),(r*.23,1.5*th),(r*.09,1.5*th),(r*.09,-.5*th)],M[m],40); hole=.76
    n=len(P); h=[(c[0]+r*hole*C_(TAU*(i-.4)/n),c[1]+r*hole*S_(TAU*(i-.4)/n)) for i in range(n)]; vs=[(*p,c[2]+q) for q in(0,th) for p in P+h]; k=2*n
    b.add(vs,[f for i in range(n) for f in((i,(i+1)%n,(i+1)%n+k,i+k),(n+(i+1)%n,n+i,n+i+k,n+(i+1)%n+k),(k+i,k+(i+1)%n,k+n+(i+1)%n,k+n+i),((i+1)%n,i,n+i,n+(i+1)%n))],M[m]); b.lathe(c,[(r*hole,-.12*th),(r*min(hole*1.7,.84),-.12*th),(r*min(hole*1.7,.84),1.12*th),(r*hole,1.12*th),(r*hole,-.12*th)],M[m],64)
# ---------- 공통 가구 ----------
def bench(R,x,y,rot=0,w=2.2,d=.95,seed=0,kit=()):
    """작업대: 두꺼운 자작 합판 상판 + 검은 철 다리 + 바이스"""
    b=R.mb(); b.fr=L_(x,y,0,rot); b.b(-w/2,w/2,-d/2,d/2,.835,.905,M['kv_ply']); b.b(-w/2,w/2,-d/2,d/2,.905,.909,M['kv_birch'])
    for sx in(-1,1):
        for sy in(-1,1): b.b(sx*(w/2-.13)-.035,sx*(w/2-.13)+.035,sy*(d/2-.1)-.035,sy*(d/2-.1)+.035,.02,.835,M['kv_blk'])
        b.b(sx*(w/2-.13)-.03,sx*(w/2-.13)+.03,-d/2+.1,d/2-.1,.77,.835,M['kv_blk'])
    for sy in(-1,1): b.b(-w/2+.13,w/2-.13,sy*(d/2-.1)-.025,sy*(d/2-.1)+.025,.77,.835,M['kv_blk'])
    b.b(-w/2+.1,w/2-.1,-d/2+.08,d/2-.08,.24,.264,M['kv_ply']); b.b(-w/2+.16,-w/2+.70,-d/2+.06,d/2-.1,.40,.77,M['kv_blk'])
    for i in range(3): b.b(-w/2+.175,-w/2+.685,-d/2+.045,-d/2+.062,.41+i*.12,.52+i*.12,M['kv_org' if i==2 else 'kv_gry']); b.b(-w/2+.3,-w/2+.56,-d/2+.028,-d/2+.045,.485+i*.12,.497+i*.12,M['kv_stl'])
    R.out(b,'kv_bench',.006); T=lambda a,c:tuple(L_(x,y,0,rot)@Vector((a,c,0)))[:2]
    for n,a,c,r,s in kit: put(R,n,*T(a,c),.909,rot+r,s)
    return T
def lamp(R,x,y,z=2.3,e=26,r=.2):
    """공방 펜던트: 검은 철 갓 + 주황 안쪽"""
    b=R.mb(); b.lathe((x,y,z),[(r,0),(r*.98,.03),(r*.55,.16),(.05,.2),(.05,.27),(.001,.27)],M['kv_blk'],40); b.lathe((x,y,z),[(r-.006,.002),(r*.93,.03),(r*.5,.152),(.001,.17)],M['kv_org'],40); b.rod((x,y,z+.26),(x,y,3.5),.006,M['kv_blk'],8); R.out(b,'kv_lamp',0,True); q=R.mb(); q.sph((x,y,z+.06),.045,M['kv_opal'],10); R.out(q,'kv_bulb',0,True,glow=True); R.spot((x,y,z+.03),(x,y,0),e,110,(1,.86,.68))
def linear(R,x0,x1,y,z=3.02,e=60,w=.05,g=False):
    """검은 압출 선조명"""
    b=R.mb(); b.b(x0,x1,y-w/2-.01,y+w/2+.01,z+.004,z+.07,M['kv_blk']); [b.rod((x,y,z+.07),(x,y,3.55),.004,M['kv_blk'],6) for x in np.arange(x0+.4,x1,2.2)]; R.out(b,'kv_lin',0); q=R.mb(); q.b(x0+.02,x1-.02,y-w/2,y+w/2,z,z+.006,M['kv_ledw']); R.out(q,'kv_linl',0,glow=g); n=max(1,round((x1-x0)/4))
    for i in range(n): (R.glow if g else R.light)(x0+(i+.5)*(x1-x0)/n,y,z-.01,(x1-x0)/n*.9,w,e)
def tape(b,p,z=.0215,w=.05,m='kv_org'):
    """바닥 안전선"""
    for (x0,y0),(x1,y1) in zip(p,p[1:]): b.box(((x0+x1)/2,(y0+y1)/2,z),(math.hypot(x1-x0,y1-y0)+w,w,.003),M[m],math.atan2(y1-y0,x1-x0))
def shave(R,L,n,w,d,seed):
    """대팻밥: 돌돌 말린 얇은 나무 띠"""
    r=R_(seed); b=R.mb()
    for _ in range(n):
        x,y=r.gauss(0,w/2.2),r.gauss(0,d/2.2); q=r.uniform(.012,.024); tn=r.uniform(1.2,3.2); wd=r.uniform(.014,.03); b.fr=L@Matrix.Translation((x,y,q))@Matrix.Rotation(r.random()*6.28,4,'Z'); m=int(tn*12); P=[(q*(.55+.45*i/m)*C_(i/m*tn*TAU),q*(.55+.45*i/m)*S_(i/m*tn*TAU)) for i in range(m+1)]; sk=r.uniform(-.03,.03)
        b.add([(a,s_*wd+sk*i/m,c) for i,(a,c) in enumerate(P) for s_ in(-.5,.5)],[(2*i,2*i+1,2*i+3,2*i+2) for i in range(m)],M['kv_birch'])
    b.fr=Matrix(); R.out(b,'kv_shv',0,True)
HERE={}
def move(i,o,fn):
    """i 번 방의 동작. 다른 연구실 카메라로 볼 때(문 너머로 보일 때)는 첫 자세로 멈춰 있어, 바퀴 길이가 달라도 반복 영상이 이어진다"""
    def g(t):
        p=HERE['inv']@bpy.context.scene.camera.location if bpy.context.scene.camera else None; j=next((j for j,L in enumerate(LABS) if p and (p-Vector(L[1])).length<.05),i); return fn(t if j==i else I.T0)
    I.anim(o,'fn',g)
# ================= 1. 마스터 공방 =================
def mobius(R,cx,cy,cz):
    """공구 325점으로 엮은 뫼비우스 고리: 평생 이어지는 배움"""
    hub=bpy.data.objects.new('kv_hub',None); bpy.context.scene.collection.objects.link(hub); hub.matrix_world=R.F@Matrix.Translation((cx,cy,cz))@Matrix.Rotation(.10,4,'X')@Matrix.Rotation(.35,4,'Z'); bpy.context.view_layer.update(); r=R_(4); R0=1.88; N=116; H=hub.matrix_world.copy()
    seq=['combination_wrench','cross_pein_hammer','flathead_screwdriver','adjustable_wrench','pliers','hatchet','wooden_hammer_01','pipe_wrench','screwdriver','tongue_groove_pliers']; SC=dict(combination_wrench=.88,cross_pein_hammer=.95,flathead_screwdriver=1.1,adjustable_wrench=1.12,pliers=1.5,hatchet=.98,wooden_hammer_01=1.,pipe_wrench=.74,screwdriver=1.35,tongue_groove_pliers=1.15)
    def fr(f,q):
        rd=Vector((C_(f),S_(f),0)); t=Vector((-S_(f),C_(f),0)); a=f/2+.35; d=rd*C_(a)+Z_*S_(a); return rd*R0+d*q,d,t
    for i in range(N):
        f=TAU*i/N
        for j,q in enumerate((-.40,0,.40)):
            p,d,t=fr(f+(j%2)*TAU/N/2,q); k=(i/N*len(seq)*2+j*.7+r.uniform(-.25,.25)); n=seq[int(k)%len(seq)]; nn=d.cross(t); o=hang(H,n,p+nn*(.018 if i%2 else -.018),d,nn,SC[n]*1.42,hub); o.instance_collection=tinted(n,.5,1.05,1.7)
    b=R.mb(); g=R.mb()
    for q,sg in((-.64,0),(.64,0)):      # 가장자리 철띠 + 빛
        for i in range(160):
            a,b_=fr(TAU*i/160,q),fr(TAU*(i+1)/160,q); b.rod(a[0],b_[0],.011,M['kv_blk'],8); o=(a[1]*(.016 if q>0 else -.016)); g.rod(a[0]+o,b_[0]+(b_[1]*(.016 if q>0 else -.016)),.006,M['kv_ledw'],6)
    for i in range(52):                    # 매단 줄
        f=TAU*i/52; p=fr(f,.64)[0]; p2=fr(f,-.64)[0]; p=p if p.z>p2.z else p2; b.rod(p,(p.x*1.0,p.y*1.0,1.02+.1*0),.0016,M['kv_stl'],4)
    for q in(.20,-.20): [b.rod(fr(TAU*i/120,q)[0],fr(TAU*(i+1)/120,q)[0],.004,M['kv_blk'],6) for i in range(120)]
    for x,n_,k in((b,'kv_mob',False),(g,'kv_mobl',True)):
        o=x.obj(n_,0,True); o.matrix_world=H; o.parent=hub; o.matrix_parent_inverse=H.inverted()
        if k: o['lg']='glow'
def cnc(R,x,y,rot=0):
    """문형 정밀 가공기: 합판을 물결 지형으로 깎는 중"""
    b=R.mb(); s=R.mb(); g=R.mb(); T=L_(x,y,0,rot); b.fr=s.fr=g.fr=T; Lx,Ly=3.1,1.75
    b.b(-Lx/2,Lx/2,-Ly/2,Ly/2,.46,.66,M['kv_blk']); [b.b(a-.07,a+.07,c-.07,c+.07,.02,.46,M['kv_blk']) for a in(-1.35,0,1.35) for c in(-.72,.72)]; [b.b(-Lx/2+.04,Lx/2-.04,c-.05,c+.05,.665,.70,M['kv_stl']) for c in np.arange(-.66,.67,.12)]
    for c in(-.82,.82): b.b(-Lx/2,Lx/2,c-.05,c+.05,.60,.74,M['kv_gry']); s.rod((-Lx/2+.05,c,.765),(Lx/2-.05,c,.765),.018,M['kv_pol'],14)
    b.b(-1.42,1.42,-.66,.66,.70,.718,M['kv_card'])
    n,k=300,130; X0,X1,Y0,Y1=-1.38,1.38,-.62,.62; gx=.28; v=[]        # 깎은 면: 적층 합판 등고 무늬
    for j in range(k+1):
        for i in range(n+1):
            u,w=X0+(X1-X0)*i/n,Y0+(Y1-Y0)*j/k; h=.0; d1,d2=math.hypot(u+.75,w+.1),math.hypot(u-.35,w-.42); q=.5+.5*C_(d1*15)*math.exp(-d1*1.0)*1.0+.28*C_(d2*19)*math.exp(-d2*1.5); e=min(1,max(0,(gx-u)/.02)); edge=min(1,min(u-X0,X1-u,w-Y0,Y1-w)/.05); z=.80-.062*(1-min(1,max(0,q)))*e*max(0,edge); v.append((u,w,z))
    s.add(v,[(j*(n+1)+i,j*(n+1)+i+1,(j+1)*(n+1)+i+1,(j+1)*(n+1)+i) for j in range(k) for i in range(n)],M['kv_plyc']); b.b(X0,X1,Y0,Y0+.001,.718,.80,M['kv_plyc']); b.b(X0,X1,Y1-.001,Y1,.718,.80,M['kv_plyc']); b.b(X0,X0+.001,Y0,Y1,.718,.80,M['kv_plyc']); b.b(X1-.001,X1,Y0,Y1,.718,.80,M['kv_plyc'])
    for c in(-1,1):                        # 다리판(주황)과 다리보
        P=[(gx-.22,.74),(gx+.26,.74),(gx+.26,.95),(gx+.16,1.52),(gx-.12,1.52),(gx-.22,1.1)]; y0,y1=c*.86,c*.93; vs=[(a,yy,z) for yy in(y0,y1) for a,z in P]; m_=len(P); b.add(vs,[tuple(range(m_)),tuple(range(2*m_-1,m_-1,-1))]+[(i,(i+1)%m_,(i+1)%m_+m_,i+m_) for i in range(m_)],M['kv_org'])
    b.b(gx-.08,gx+.08,-.86,.86,1.26,1.50,M['kv_blk']); [s.rod((gx-.10,-.84,z),(gx-.10,.84,z),.014,M['kv_pol'],12) for z in(1.32,1.45)]; b.b(gx-.13,gx-.095,-.3,.0,1.0,1.56,M['kv_gry']); s.cyl((gx-.21,-.15,1.02),.075,.42,M['kv_pol'],32); s.cyl((gx-.21,-.15,1.44),.085,.10,M['kv_blk'],32); s.cyl((gx-.21,-.15,.94),.035,.08,M['kv_stl'],24); s.cyl((gx-.21,-.15,.78),.008,.16,M['kv_brs'],12); s.lathe((gx-.21,-.15,.845),[(.10,0),(.115,.01),(.115,.05),(.04,.06)],M['kv_blk'],32)
    for i in range(26): b.b(gx+.09,gx+.15,-.8+i*.062,-.745+i*.062,1.50,1.56,M['kv_rub'])
    g.b(gx-.115,gx-.105,-.82,.82,1.235,1.25,M['kv_cold']); H=[Vector((gx-.21,-.15,1.52)),Vector((gx-.25,-.1,1.9)),Vector((gx-.1,.3,2.35)),Vector((gx+.15,.75,2.75)),Vector((gx+.2,.8,3.45))]     # 집진 호스
    P=[]
    for i in range(121): t=i/120*4; k_=min(int(t),3); q=t-k_; a_=[H[max(0,min(4,k_+w))] for w in(-1,0,1,2)]; P.append(.5*((2*a_[1])+(a_[2]-a_[0])*q+(2*a_[0]-5*a_[1]+4*a_[2]-a_[3])*q*q+(-a_[0]+3*a_[1]-3*a_[2]+a_[3])*q**3))
    for i in range(120): s.cyl(P[i],.052 if i%2 else .062,(P[i+1]-P[i]).length*1.05,M['kv_gry'],18,axis=P[i+1]-P[i],cap=False)
    b.b(1.75,2.2,-.25,.25,.02,1.0,M['kv_blk']); b.b(1.74,2.21,-.26,.26,1.0,1.03,M['kv_ply']); b.b(1.94,1.99,-.02,.02,1.03,1.2,M['kv_stl']); b.b(1.66,2.28,-.03,.03,1.19,1.57,M['kv_blk']); scr(R,T@Matrix.Translation((1.97,.034,1.38))@Matrix.Rotation(math.pi,4,'Z'),.58,.34,'krivet_ui0')
    R.out(b,'kv_cnc',.005); R.out(s,'kv_cncs',0,True); R.out(g,'kv_cncg',0,glow=True); p=T@Vector((gx-.35,0,1.22)); R.glow(*p,.12,1.6,16,(.93,.97,1),rot)
def mill5(R,x,y,rot=0):
    """5축 가공기: 밝은 가공실 속에서 임펠러를 깎는다. 정면 +y"""
    T=L_(x,y,0,rot); b=R.mb(); s=R.mb(); g=R.mb(); q=R.mb(); b.fr=s.fr=g.fr=q.fr=T; W,D,H=2.9,2.1,2.42; w0,w1,z0,z1=-1.12,.62,.98,2.02
    b.b(-W/2,W/2,-D/2,-D/2+.06,.1,H,M['kv_wht']); [b.b(a,a+.06,-D/2,D/2,.1,H,M['kv_wht']) for a in(-W/2,W/2-.06)]; b.b(-W/2,W/2,-D/2,D/2,H-.06,H,M['kv_wht']); b.b(-W/2+.05,W/2-.05,-D/2+.05,D/2-.05,.02,.1,M['kv_matt'])
    b.b(-W/2,W/2,D/2-.06,D/2,.1,z0,M['kv_wht']); b.b(-W/2,W/2,D/2-.06,D/2,z1,H,M['kv_wht']); b.b(-W/2,w0,D/2-.06,D/2,z0,z1,M['kv_wht']); b.b(w1,W/2,D/2-.06,D/2,z0,z1,M['kv_blk'])
    b.b(-W/2-.004,W/2+.004,D/2-.05,D/2+.012,.1,.42,M['kv_blk']); b.b(-W/2-.004,W/2+.004,D/2-.05,D/2+.010,.80,.83,M['kv_org']); b.b(w0-.05,w1+.05,D/2,D/2+.03,z1,z1+.05,M['kv_blk']); b.b(w0-.05,w1+.05,D/2,D/2+.03,z0-.05,z0,M['kv_blk']); [b.b(a-.05,a,D/2,D/2+.03,z0,z1,M['kv_blk']) for a in(w0,w1+.05)]; b.b(-.28,-.22,D/2,D/2+.035,z0,z1,M['kv_blk']); b.b(-.40,-.36,D/2+.03,D/2+.07,1.25,1.75,M['kv_stl'])
    q.b(w0,w1,D/2-.02,D/2-.012,z0,z1,M['kv_gls']); b.b(-1.3,.95,-D/2+.06,D/2-.06,.70,.74,M['kv_stl']); b.b(-1.32,.97,-.85,-.82,.74,2.3,M['kv_stl']); [b.b(a,a+.02,-.82,D/2-.08,.74,2.3,M['kv_stl']) for a in(-1.32,.95)]
    b.b(-1.05,-.86,-.3,.3,.74,1.24,M['kv_wht']); b.b(.36,.55,-.3,.3,.74,1.24,M['kv_wht']); s.rod((-.86,0,1.12),(-.7,0,1.12),.13,M['kv_pol'],32); s.rod((.2,0,1.12),(.36,0,1.12),.13,M['kv_pol'],32); s.fr=b.fr=T@Matrix.Translation((-.25,0,1.12))@Matrix.Rotation(-.55,4,'X')
    b.b(-.5,.5,-.26,.26,-.12,-.04,M['kv_blk']); [b.b(a-.05,a+.05,-.16,.16,-.12,.09,M['kv_blk']) for a in(-.46,.46)]; s.cyl((0,0,-.04),.26,.05,M['kv_stl'],48); s.cyl((0,0,.01),.12,.05,M['kv_stl'],32); s.lathe((0,0,.06),[(.21,0),(.21,.012),(.13,.03),(.075,.09),(.045,.17),(.04,.2),(.001,.2)],M['kv_pol'],64)
    k=s.fr.copy(); s.fr=k@Matrix.Translation((0,0,.155))@Matrix.Rotation(math.pi/2,4,'Y'); blades(s,.03,.055,.2,13,.12,.05,48,20,'kv_pol',.008,.06,.2,5,5); s.fr=b.fr=T
    b.b(-.42,-.08,-.82,-.2,1.75,2.3,M['kv_gry']); s.cyl((-.25,.0,1.78),.11,.5,M['kv_wht'],40); s.cyl((-.25,.0,1.66),.07,.12,M['kv_pol'],32); s.cyl((-.25,.0,1.52),.022,.14,M['kv_brs'],16); g.b(-1.2,.85,.70,.74,2.20,2.23,M['kv_cold']); g.b(-1.2,.85,-.80,-.77,2.24,2.27,M['kv_cold'])
    b.b(.80,1.28,D/2+.05,D/2+.13,1.02,1.86,M['kv_blk']); b.b(.98,1.1,D/2,D/2+.05,1.3,1.5,M['kv_stl']); scr(R,T@Matrix.Translation((1.04,D/2+.135,1.60))@Matrix.Rotation(math.pi,4,'Z'),.42,.30,'krivet_ui0')
    for a in(-W/2+.17,w0-.08,W/2-.02): b.b(a-.004,a+.004,D/2,D/2+.002,.42,H-.02,M['kv_matt']) if a<w0 else 0
    b.b(-W/2-.004,W/2+.004,D/2-.05,D/2+.008,2.12,H-.0,M['kv_gry']); [b.b(-W/2+.2+k*.07,-W/2+.24+k*.07,D/2+.006,D/2+.012,2.2,2.36,M['kv_matt']) for k in range(12)]; [b.b(w0+.1+k*.12,w0+.19+k*.12,D/2,D/2+.004,.52,.72,M['kv_matt']) for k in range(5)]
    for i in range(18): b.b(.86+(i%6)*.062,.90+(i%6)*.062,D/2+.13,D/2+.14,1.12+(i//6)*.075,1.16+(i//6)*.075,M['kv_org' if i==5 else 'kv_gry'])
    for i,m in enumerate(('kv_grn','kv_ledo')): g.cyl((1.2,.7,H+.12+i*.08),.035,.075,M[m],20)
    s.cyl((1.2,.7,H),.018,.12,M['kv_stl'],12); R.out(b,'kv_m5',.012); R.out(s,'kv_m5s',0,True); R.out(g,'kv_m5g',0,glow=True); R.out(q,'kv_m5q',0); p=T@Vector((-.2,.25,2.18)); R.glow(*p,1.9,1.0,260,(.95,.98,1),rot)
def toolwall(R,x):
    """방 끝 벽: 자작 원판 위의 공구 문양 + 검은 철판에 줄지어 건 공구"""
    b=R.mb(); g=R.mb(); O=Vector((-1,0,0)); X=x-.09
    for i,y in enumerate(np.arange(.55,11.0,1.306)): b.b(X-.05,X-.012,y,y+1.294,.12,3.44,M['kv_peg'])
    b.b(X-.012,X,.5,11.05,.09,3.47,M['kv_matt']); cy,cz,Rd=6.35,1.62,1.32; ax=Vector((-1,0,0)); b.cyl((X-.10,cy,cz),Rd,.05,M['kv_ply'],128,axis=ax); b.cyl((X-.15,cy,cz),Rd-.004,.004,M['kv_disc'],128,axis=ax); b.cyl((X-.05,cy,cz),Rd-.22,.06,M['kv_matt'],64,axis=ax)
    n=128                                 # 원판 뒤 후광
    for i in range(n):
        a,a2=TAU*i/n,TAU*(i+1)/n; g.rod((X-.105,cy+(Rd+.012)*C_(a),cz+(Rd+.012)*S_(a)),(X-.105,cy+(Rd+.012)*C_(a2),cz+(Rd+.012)*S_(a2)),.012,M['kv_ledw'],6)
    F=X-.165
    for rad,cnt,ns,s in((.18,10,['screwdriver'],1.02),(.48,18,['combination_wrench'],1.0),(.84,24,['cross_pein_hammer','wooden_hammer_01'],1.18),(1.16,36,['adjustable_wrench','flathead_screwdriver','pliers'],1.08)):
        for i in range(cnt): a=TAU*i/cnt; d=Vector((0,-C_(a),S_(a))); nm=ns[i%len(ns)]; hang(R.F,nm,Vector((F,cy,cz))+d*rad,d,O,s*(1.35 if nm=='pliers' else 1))
    F=X-.075; rows=[(2.93,['hatchet','cross_pein_hammer','wooden_hammer_01'],.20,1.3),(2.40,['pipe_wrench','adjustable_wrench'],.16,1.12),(1.92,['combination_wrench'],.11,1.12),(1.44,['flathead_screwdriver','screwdriver','pliers'],.10,1.25)]
    for ya,yb in((.8,4.45),(8.25,10.85)):
        for z,ns,dy,s in rows:
            b.b(X-.075,X-.05,ya-.05,yb+.05,z+.03,z+.065,M['kv_ply']); L=np.arange(ya+.08,yb,dy)
            for i,y in enumerate(L): nm=ns[(i*len(ns)//len(L)) if len(ns)<3 else (i//3)%len(ns)]; hang(R.F,nm,(F-.012,y,z-.06),(0,0,1),O,s*(1-.18*abs(((i%8)-3.5)/3.5)) if z==1.92 else s)
        b.b(X-.34,X-.05,ya-.05,yb+.05,.90,.94,M['kv_ply']); b.b(X-.34,X-.05,ya-.05,yb+.05,3.24,3.28,M['kv_ply']); g.b(X-.30,X-.285,ya,yb,3.225,3.24,M['kv_ledw']); g.b(X-.30,X-.285,ya,yb,.885,.90,M['kv_ledw'])
        R.glow(X-.36,(ya+yb)/2,3.2,.05,yb-ya,80,(1,.92,.82)).matrix_world=R.F@Matrix.Translation((X-.40,(ya+yb)/2,3.2))@Matrix.Rotation(.45,4,'Y')@Matrix.Identity(4)
        r=R_(int(ya*10))
        for y in np.arange(ya+.2,yb-.1,.36): nm=r.choice(['hand_plane_no4','Drill_01','brass_blowtorch','measuring_tape_01','hand_plane_no4','retro_multimeter']); put(R,nm,X-.19,y,.94,math.pi/2+r.uniform(-.2,.2) if nm!='Drill_01' else -1.57,1.05)
        for y in np.arange(ya+.35,yb-.2,.74): b.b(X-.52,X-.05,y-.34,y+.34,.04,.80,M['kv_blk']); [b.b(X-.535,X-.52,y-.325,y+.325,.06+k*.185,.235+k*.185,M['kv_birch2' if (k+int(y*3))%5 else 'kv_org']) or b.b(X-.55,X-.535,y-.10,y+.10,.185+k*.185,.197+k*.185,M['kv_blk']) for k in range(4)]
    R.out(b,'kv_tw',.004); R.out(g,'kv_twg',0,glow=True)
    for i in range(3): R.spot((x-3.0,cy-2.2+i*2.2,3.3),(X,cy,cz),170,46,(1,.92,.82))
def fins(R,x0,x1,y0,y1,cx,cy,step=.29):
    """물결치는 자작 합판 살 천장. 조형물 위에서 돔처럼 솟는다"""
    b=R.mb(); g=R.mb(); n=96; top=3.27
    low=lambda x,y:min(3.19,2.93+.13*S_(x*.62+y*.42)+.07*C_(y*.95-x*.3)+.34*math.exp(-((x-cx)**2+(y-cy)**2)/(2.3**2)))
    for i,x in enumerate(np.arange(x0,x1,step)):
        ys=[y0+(y1-y0)*k/n for k in range(n+1)]; P=[(y,low(x,y)) for y in ys]; vs=[(x+q,y,z) for q in(-.012,.012) for y,z in P]+[(x+q,y,top) for q in(-.012,.012) for y,_ in P]; m=n+1
        b.add(vs,[(k,k+1,2*m+k+1,2*m+k) for k in range(n)]+[(m+k+1,m+k,3*m+k,3*m+k+1) for k in range(n)],M['kv_birch']); b.add(vs,[(k+1,k,m+k,m+k+1) for k in range(n)]+[(0,2*m,3*m,m),(n,m+n,3*m+n,2*m+n)],M['kv_plyx'])
        if i%2==0: g.b(x+step/2-.012,x+step/2+.012,y0+.2,y1-.2,3.235,3.245,M['kv_nose'])
    for y in(y0+.3,(y0+y1)/2,y1-.3): b.b(x0-.05,x1,y-.02,y+.02,3.27,3.31,M['kv_blk'])
    R.out(b,'kv_fin',0); R.out(g,'kv_fing',0,glow=True)
VASE=[(0,.078),(.03,.074),(.09,.106),(.16,.140),(.23,.156),(.30,.150),(.36,.122),(.41,.084),(.45,.060),(.485,.061),(.50,.068)]      # 완성품의 윤곽(높이, 반지름)
def vr(z):
    """윤곽을 부드럽게 이은 반지름"""
    P=VASE; i=max(0,min(len(P)-2,next((j-1 for j,(q,_) in enumerate(P) if q>=z),len(P)-2))); (a,p),(b,q)=P[i],P[i+1]; sl=lambda j:(P[min(len(P)-1,j+1)][1]-P[max(0,j-1)][1])/(P[min(len(P)-1,j+1)][0]-P[max(0,j-1)][0]); h=b-a; u=min(1,max(0,(z-a)/h)); return (2*u**3-3*u*u+1)*p+(u**3-2*u*u+u)*h*sl(i)+(3*u*u-2*u**3)*q+(u**3-u*u)*h*sl(i+1)
def turner(R,T0):
    """로봇 팔이 도는 합판 토막을 위에서 아래로 깎아 항아리를 빚는다. 다 되면 받침이 내려가고 새 토막이 올라온다
    T0: 작업대 좌표(상판 .909). 토막은 얇은 원판을 쌓은 것이고, 칼이 지나간 원판이 줄어들며 속의 완성품이 드러난다"""
    T=ACT[0]; H,R0,NR=.51,.166,72; dz=H/NR; ax=-.77; z0=.909; K0=1.4; F=R.F@T0@Matrix.Translation((ax,0,z0))@Matrix.Scale(K0,4)@Matrix.Translation((-ax,0,-z0)); ply('kv_plyv',2,.021,'#ecd6b2','#c79d6b',.5); m=ply('kv_plyw',2,.021,'#d9b483','#9d6a3b',.33); m.node_tree.nodes['Principled BSDF'].inputs['Coat Weight'].default_value=.35
    c0,c1=6.7,12.7                                      # 깎기 시작·끝(다음 바퀴로 이어진다)
    def tip(t):
        """칼끝 높이(토막 바닥 기준): 위에서 아래로"""
        x=I.lt(t,T); x=x+T if x<5.3 else x; u=min(1,max(0,(x-c0)/(c1-c0))); e=.08; u=(u*u/(2*e) if u<e else u-e/2 if u<1-e else 1-e-(1-u)**2/(2*e))/(1-e); return H+.07-(H+.074)*u
    lift=lambda t:-.55*(I.smooth((I.lt(t,T)-4.3)/.95)-I.smooth((I.lt(t,T)-5.6)/.9))
    def spin(t): x=I.lt(t,T); y=x+T if x<5.3 else x; e=lambda y,a:.5*max(0.,min(1.,y-a))**2+max(0.,y-a-1); return TAU*6*(e(y,6.3)-e(y,12.8))/6.5            # 여섯 바퀴 돌고 멈춘다
    base=lambda t:Matrix.Translation((ax,0,z0+.022+lift(t)))@Matrix.Rotation(spin(t),4,'Z')
    def ob(b,n,fn,**k):
        o=b.obj(n,0,True); o.matrix_world=F; move(0,o,fn); return o
    for i in range(NR):
        z=(i+.5)*dz; q=MB(); q.cyl((0,0,i*dz),R0,dz,M['kv_plyv'],72); rf=.90*vr(z)/R0 if z<.497 else .004
        def fn(t,z=z,rf=rf): k=I.smooth(.5+(tip(t)-z-.030)/.075); x=I.lt(t,T); k=I.smooth((x-5.24)/.38) if 5.2<x<c0 else k; s_=rf+(1-rf)*k; return base(t)@Matrix.Diagonal((s_,s_,1,1))
        ob(q,'kv_ring',fn)
    pr=[(.0005,.0)]+[(vr(z),z) for z in np.linspace(0,.5,64)]+[(.052,.5015),(.046,.496),(.044,.47),(.0005,.465)]
    q=MB(); q.lathe((0,0,0),pr,M['kv_plyw'],96); q.cyl((0,0,.466),.043,.002,M['kv_matt'],40); ob(q,'kv_vase',base); q=MB(); q.lathe((0,0,-.022),[(.0005,0),(.178,0),(.180,.004),(.180,.018),(.176,.0215),(.0005,.0215)],M['kv_stl'],80); [q.box((.172*C_(a),.172*S_(a),.004),(.026,.05,.012),M['kv_org'],a) for a in np.arange(4)*TAU/4+.4]; ob(q,'kv_turn',base)
    b=MB(F); b.cyl((ax,0,z0+.0002),.196,.0012,M['kv_matt'],72); b.lathe((ax,0,z0),[(.194,0),(.194,.008),(.200,.012),(.224,.012),(.228,.008),(.228,0)],M['kv_blk'],80); b.fr=R.F@T0; b.b(ax-.31,ax+.31,-.42,.38,.05,.41,M['kv_blk'])      # 승강 구멍과 그 밑 통
    for x,y in((.95,-.25),(.97,.24)): b.fr=R.F@T0@Matrix.Translation((x,y,z0))@Matrix.Rotation(x*9,4,'Z')@Matrix.Scale(K0,4); b.lathe((0,0,0),pr,M['kv_plyw'],80); b.cyl((0,0,.466),.043,.002,M['kv_matt'],40)      # 앞서 만든 것
    b.fr=Matrix(); b.obj('kv_turnb',0,True)
    # 팔: 바닥판에서 토막 쪽(+x')을 보는 세 마디. 관절은 모두 y' 축
    A=Matrix.Translation((.12,0,z0))@Matrix.Rotation(math.pi,4,'Z'); zs,L1,L2,U=.37,.47,.43,.12-ax; tl=.30; K,O,P_=M['kv_org'],mat('kv_arm','#2c3036',.34,.25,coat=.4),M['kv_pol']; yc=lambda b,x,z,r,w,m,n=40:b.cyl((x,-w/2,z),r,w,m,n,axis=Y_)
    def pose(t):
        x=I.lt(t,T); y=x+T if x<5.3 else x; zt=tip(t); zt=(zt+.036+math.hypot(zt-.036,.024))/2; r=vr(min(.5,zt)) if zt<.5 else .068; work=(U-r-.008-tl,.022+zt); rest=(.36,.80)      # 손목이 상판에 닿지 않을 높이까지만 내려간다
        w=(I.smooth((x-6.0)/.8),)*2 if 5.3<=x<c0 else (1-I.smooth((y-c1)/.55),1-I.smooth((y-c1-.2)/1.1)) if y>c1 else (1.,1.)      # 물러날 때는 먼저 바깥으로 빠진 다음 올라간다(항아리 배에 부딪히지 않게)
        u,z=[a*k+c*(1-k) for a,c,k in zip(work,rest,w)]; dx,dz_=u,z-zs; d=min(math.hypot(dx,dz_),L1+L2-.002); a=math.atan2(dz_,dx); q=math.acos((L1*L1+d*d-L2*L2)/(2*L1*d)); a1=a+q; e=(L1*C_(a1),zs+L1*S_(a1)); a2=math.atan2(z-e[1],u-e[0]); return a1,e,a2,(u,z)
    TP=lambda x,z,a:A@Matrix.Translation((x,0,z))@Matrix.Rotation(-a,4,'Y')
    b=MB(F@A); b.cyl((0,0,0),.15,.03,M['kv_blk'],56); b.cyl((0,0,.03),.112,.16,O,56,.092); b.cyl((0,0,.19),.098,.02,K,56); [b.b(-.075,.075,s_*.085-.018,s_*.085+.018,.20,zs+.02,O) for s_ in(-1,1)]; yc(b,0,zs,.078,.215,O); yc(b,0,zs,.05,.235,K); b.cyl((0,0,.0),.17,.012,M['kv_stl'],56); b.obj('kv_armb',.003,True)
    b=MB(); yc(b,0,0,.070,.13,K); b.cyl((.03,0,0),.060,L1-.06,O,40,.048,axis=X_); yc(b,L1,0,.062,.10,O); b.rod((.06,.0,.066),(L1-.05,0,.056),.010,M['kv_blk'],12); b.cyl((L1*.30,0,0),.0605,.05,K,40,.0585,axis=X_); ob(b,'kv_arm1',lambda t:TP(0,zs,pose(t)[0]))
    b=MB(); yc(b,0,0,.050,.150,K); [b.b(-.02,.10,s_*.062-.010,s_*.062+.010,-.036,.036,O) for s_ in(-1,1)]; b.cyl((.09,0,0),.050,L2-.13,O,40,.036,axis=X_); yc(b,L2,0,.046,.09,O); b.rod((.10,0,.054),(L2-.04,0,.044),.008,M['kv_blk'],12); b.cyl((L2*.72,0,0),.0425,.03,K,40,.0415,axis=X_); ob(b,'kv_arm2',lambda t:(lambda p:TP(*p[1],p[2]))(pose(t)))
    b=MB(); yc(b,0,0,.038,.115,K); b.cyl((-.01,0,0),.043,.15,O,36,axis=X_); b.cyl((.14,0,0),.036,.025,P_,36,.022,axis=X_); b.cyl((.03,0,0),.0445,.018,K,36,axis=X_); b.cyl((.165,0,0),.0085,tl-.165-.012,P_,16,axis=X_); b.sph((tl-.012,0,0),.014,M['kv_brs'],12); ob(b,'kv_arm3',lambda t:TP(*pose(t)[3],0.))
def room1(R):
    F=R.F; r=R_(3); b=R.mb(); s=R.mb(); g=R.mb(); cx,cy=9.3,5.8
    fins(R,1.2,16.7,.7,19.3,cx,cy); mobius(R,cx,cy,2.14); toolwall(R,18); cnc(R,13.3,9.75); mill5(R,6.3,1.75)
    # 고리 아래 원형 작업대와 황동 톱니
    s.cyl((cx,cy,.80),1.25,.075,M['kv_ply'],96); s.cyl((cx,cy,.875),1.25,.004,M['kv_birch'],96); s.lathe((cx,cy,.02),[(.62,0),(.62,.03),(.34,.10),(.30,.70),(.7,.78),(.001,.78)],M['kv_blk'],64); ring(g,(cx,cy,.784),1.16,.03,.012,'kv_ledw'); ring(g,(cx,cy,.022),.70,.03,.006,'kv_ledo')
    GF=F@Matrix.Translation((cx,cy,1.40))@Matrix.Rotation(.80,4,'Z')@Matrix.Rotation(math.pi/2,4,'X')@Matrix.Rotation(math.pi,4,'Y'); s.fr=GF.copy(); s.fr=F.inverted()@GF; [s.rod((x*.86,y*.86,-.08),(x2,-.50,-.08),.016,M['kv_blk'],10) for x,y,x2 in((0,0,-.3),(0,0,.3),(.47,.36,.42),(-.5,.3,-.42))]; s.fr=Matrix()
    for i,(a,q,rr,z,h,m) in enumerate(((0,0,.40,40,.0,'kv_brs'),(.47,.36,.176,18,.0,'kv_stl'),(-.50,.30,.164,16,.05,'kv_cop'),(-.1,-.545,.13,13,.0,'kv_stl'))):
        a,q,rr=a*.86,q*.86,rr*.86; q_=MB(); gear(q_,(0,0,-.025),rr,z,.05,m,.16,6 if i==0 else 5 if z>15 else 0); q_.cyl((0,0,-.10),rr*.13,.24,M['kv_pol'],20); o=q_.obj(f'kv_gear{i}',0,True); o.matrix_world=GF@Matrix.Translation((a,q,h))@Matrix.Rotation(i*.1+1.75*(.344/rr)*(1 if i==0 else -1),4,'Z')
    s.cyl((cx,cy,.879),.62,.03,M['kv_blk'],72); pass
    for n,a,rr,t in(('hand_plane_no4',.4,.95,1.9),('cross_pein_hammer',1.7,.98,0),('vintage_hand_drill',2.6,.95,1),('measuring_tape_01',3.3,1.0,2),('brass_blowtorch',4.4,.95,1),('garden_gloves_01',5.4,.95,2)):
        if n=='cross_pein_hammer': hang(F,n,(cx+rr*C_(a),cy+rr*S_(a),.893),(C_(a+1.2),S_(a+1.2),0),(0,0,1))
        elif n=='vintage_hand_drill': continue
        else: put(R,n,cx+rr*C_(a),cy+rr*S_(a),.879,t)
    for i in range(6): a=i*1.047+.3; R.spot((cx+2.7*C_(a),cy+2.7*S_(a),2.95),(cx+.4*C_(a),cy+.4*S_(a),2.05),260,64,(1,.88,.70) if i%3 else (1,.62,.34))
    R.spot((cx,cy,3.1),(cx,cy,.8),60,70)
    # 작업대
    T=bench(R,7.7,10.15,.07,2.4,1.0,1,(('hand_plane_no4',.34,.38,.25,1.),('measuring_tape_01',-.12,.40,.6,1.))); turner(R,L_(7.7,10.15,0,.07)); shave(R,L_(7.7,10.15,.909,.07)@Matrix.Translation((-.36,.36,0)),26,.30,.12,9)
    for n,a,c,t in(('combination_wrench',.36,-.30,.8),('flathead_screwdriver',.30,-.36,2.2)): hang(F,n,(*T(a,c),.925),(C_(t),S_(t),0),(0,0,1))
    b.fr=L_(7.7,10.15,0,.07); [b.box((-.1+i*.0,.0,0),(.001,.001,.001),M['kv_blk']) for i in range(1)]; b.fr=Matrix()
    T=bench(R,14.9,4.4,1.5708,2.4,1.0,2,(('bench_vice_01',.95,-.28,0,1.1),('retro_multimeter',-.7,.1,2.6,1.),('metal_toolbox',-.2,.2,3.0,.85),('Drill_01',.35,.15,.4,1.),('brass_blowtorch',.05,-.25,1,1.))); lamp(R,14.9,5.1,2.32); lamp(R,14.9,3.6,2.32); lamp(R,7.1,10.1,2.32,30); lamp(R,8.3,10.2,2.32,30)
    for x,y,t in((6.9,9.3,.3),(8.6,9.4,1),(6.1,7.7,2.2),(13.9,3.9,2),(13.9,5.0,.7),(11.0,4.6,1),(7.5,5.6,2)): put(R,'metal_stool_01',x,y,.02,t,.8)
    # 창가: 드릴 프레스 줄과 공구함
    b.b(9.0,16.8,.62,1.42,.80,.87,M['kv_ply']); b.b(9.0,16.8,.62,1.42,.87,.874,M['kv_birch']); [b.b(x-.04,x+.04,.7,1.34,.02,.80,M['kv_blk']) for x in np.arange(9.1,17,1.92)]; b.b(9.1,16.7,.70,1.34,.20,.224,M['kv_ply'])
    for i,x in enumerate((9.6,10.7,13.4,14.5)): put(R,['drill_press_01','old_drill_press'][i%2],x,1.0,.874,math.pi+r.uniform(-.1,.1),1.0)
    for i,(n,x) in enumerate((('metal_tool_chest',12.0),('bench_vice_01',12.75),('metal_toolbox',15.4),('hand_plane_no4',16.1),('vintage_hand_drill',16.5))):
        if n!='vintage_hand_drill': put(R,n,x,1.05,.874,math.pi+.1*i)
    for i,x in enumerate(np.arange(9.7,16.6,1.0)): put(R,['metal_tool_chest','metal_toolbox','metal_tool_chest'][i%3],x,1.02,.224,r.uniform(-.1,.1),.78)
    put(R,'tool_cart',11.9,8.0,.02,.25); put(R,'tool_cart',3.3,4.7,.02,1.9)
    T=bench(R,4.75,6.9,-.50,2.4,1.05,7,(('bench_vice_01',.95,.30,3.14,1.1),('hand_plane_no4',-.15,-.12,.2,1.05),('hand_plane_no4',.62,-.30,2.4,.95),('measuring_tape_01',-.62,-.32,.6,1.),('brass_blowtorch',-.98,.34,1.,1.)))
    b.fr=L_(4.75,6.9,0,-.50); [b.box((-.62+.30*i,.22,.909+.13),(.28,.018,.26),M['kv_lum'],0) or b.box((-.62+.30*i,.40,.909+.13),(.28,.018,.26),M['kv_lum'],0) or b.box((-.62+.30*i-.131,.31,.909+.13),(.018,.18,.26),M['kv_wal'],0) or b.box((-.62+.30*i+.131,.31,.909+.13),(.018,.18,.26),M['kv_wal'],0) for i in range(3)]; b.box((-.35,-.12,.925),(1.15,.13,.032),M['kv_lum'],.0); b.fr=Matrix(); shave(R,L_(4.75,6.8,.909,-.50),60,.9,.35,3); shave(R,L_(4.75,6.9,.264,-.50),40,1.0,.4,4)
    for n,a,c,t in(('handsaw_wood',.45,.02,.15),('wooden_hammer_01',-.85,-.02,1.9),('screwdriver',.2,-.40,.2),('flathead_screwdriver',.32,-.40,.1)): hang(F,n,(*T(a,c),.925),(C_(t),S_(t),0),(0,0,1))
    lamp(R,4.3,7.15,2.32,34); lamp(R,5.3,6.6,2.32,34); put(R,'portable_welding_cart',16.9,2.0,.02,2.6); put(R,'metal_stool_03',3.2,4.2,.02,.4,.9)
    # 창가 앞쪽: 목재 묶음
    for i in range(11): b.box((2.0+r.uniform(-.03,.03),1.25+(i%4)*.21,.10+(i//4)*.075),(3.1+r.uniform(-.3,.2),.19,.05),M[['kv_lum','kv_birch','kv_wal'][(i*7)%3]],r.uniform(-.012,.012))
    [b.b(x-.04,x+.04,1.1,2.0,.02,.075,M['kv_blk']) for x in(1.0,2.0,3.0)]
    # 천장: 검은 덕트 가지와 주황 릴
    linear(R,.8,17.2,11.45,2.80,95); linear(R,.8,17.2,14.6,2.80,95); linear(R,1.2,17.0,17.4,2.72,80)
    # 왼쪽 벽: 목재 선반, 합판 꽂이, 주황 용접 부스
    yw=YW-.03
    for x in np.arange(1.0,7.9,1.35): b.b(x-.04,x+.04,yw-.08,yw,.02,3.1,M['kv_blk']); [b.b(x-.03,x+.03,yw-.75,yw-.08,z-.05,z,M['kv_blk']) for z in(.5,1.05,1.6,2.15,2.7)]
    for z in(.5,1.05,1.6,2.15,2.7):
        for k in range(r.randrange(6,11)): h=r.choice([.03,.045,.06]); y=yw-.70+(k%4)*.155; b.b(.9+r.uniform(-.2,.3),6.0+r.uniform(-.6,1.6),y,y+.14,z+(k//4)*.065,z+(k//4)*.065+h,M[r.choice(['kv_lum','kv_birch','kv_wal','kv_lum'])])
    for i in range(16): b.box((8.25+i*.085,yw-.68,.82),(.022,1.3,1.55+r.uniform(-.25,.1)),M['kv_plyx' if i%3 else 'kv_birch'],0,(-.0,'X'))
    b.b(8.1,9.7,yw-1.4,yw,.02,.06,M['kv_blk'])
    x0,x1,y0=10.4,16.6,16.0
    for x in(x0,(x0+x1)/2,x1): b.b(x-.03,x+.03,y0-.03,y0+.03,.02,2.6,M['kv_blk']); b.b(x-.03,x+.03,y0,yw,2.54,2.6,M['kv_blk'])
    b.b(x0,x1,y0-.03,y0+.03,2.54,2.6,M['kv_blk'])
    for i,x in enumerate(np.arange(x0+.1,x1-.05,.185)):
        if i%17 in(7,8,9): continue
        g2=R.mb(); g2.box((x,y0+(.012 if i%2 else -.012),1.33),(.21,.004,2.4),M['kv_pvc'],r.uniform(-.06,.06)); R.out(g2,'kv_pvc',0)
    b.b(x0+.3,x1-.3,yw-1.0,yw-.15,.80,.86,M['kv_blk']); [b.b(x-.04,x+.04,yw-.95,yw-.2,.02,.8,M['kv_blk']) for x in(x0+.4,13.5,x1-.4)]; put(R,'portable_welding_cart',12.2,17.6,.02,.5); put(R,'bench_vice_01',11.6,yw-.5,.86,0,1.1); put(R,'metal_tool_chest',14.4,yw-.5,.86,.2); put(R,'hand_truck',17.0,18.6,.02,.2); R.glow(13.5,17.9,2.5,5.4,1.2,260,(1,.66,.36)); R.spot((12.6,18.3,2.4),(12.0,19.0,.9),60,70,(.75,.87,1))
    b.b(10.5,16.5,yw-.05,yw,1.30,2.46,M['kv_birch2']); b.b(10.5,16.5,yw-.09,yw-.05,2.30,2.34,M['kv_blk'])
    for i in range(34):                     # 주황 클램프 줄
        x=10.75+i*.165; L=.55+.30*(i%6)/5; b.b(x-.009,x+.009,yw-.115,yw-.09,2.36-L,2.38,M['kv_stl']); b.b(x-.016,x+.016,yw-.24,yw-.085,2.32,2.36,M['kv_org']); z=2.36-L*.72; b.b(x-.016,x+.016,yw-.24,yw-.085,z-.02,z+.02,M['kv_org']); s.cyl((x,yw-.22,z-.15),.013,.13,M['kv_lum'],12); s.cyl((x,yw-.22,z-.02),.006,.10,M['kv_stl'],8)
    T=bench(R,4.2,16.4,0,2.4,1.0,4,(('bench_vice_01',.95,.25,3.14,1.1),('hand_plane_no4',-.1,.1,.4,1.),('Drill_01',-.7,-.2,1.,1.))); lamp(R,3.6,16.4,2.3); lamp(R,4.8,16.4,2.3); put(R,'drill_press_01',7.4,16.6,.02,0,1.0) if 0 else put(R,'tool_cart',7.6,16.4,.02,.3)
    tape(b,((.4,11.38),(17.6,11.38))); tape(b,((.4,14.62),(17.6,14.62))); tape(b,((11.2,11.0),(11.2,8.4),(15.9,8.4),(15.9,11.0)))
    for i in range(172): x=.4+i*.1; L=.34 if i%10==0 else .2 if i%5==0 else .10; b.b(x-.005,x+.005,11.33-L,11.33,.02,.0225,M['kv_wht' if i%10 else 'kv_org'])
    for q,w in((2.55,.012),(3.05,.022)): b.lathe((cx,cy,.02),[(q-w,0),(q-w,.002),(q+w,.002),(q+w,0)],M['kv_wht' if q<3 else 'kv_org'],180)
    for i in range(180): a=TAU*i/180; L=.26 if i%15==0 else .15 if i%5==0 else .08; b.box((cx+(2.57+L/2)*C_(a),cy+(2.57+L/2)*S_(a),.0212),(L,.010,.002),M['kv_wht'],a)
    R.out(b,'kv_r1',.004); R.out(s,'kv_r1s',0,True); R.out(g,'kv_r1g',0,glow=True)
# ================= 2. XR 훈련장 =================
# 분해도: 앞 덩어리(F)는 앞으로, 뒤쪽은 이음매 하나씩(C, K, T, E 차례) 뒤로 벌어진다. 닫힐 때는 거꾸로
JOINT=dict(F=(-1.0,.4,2.0,10.0,11.6),C=(.55,1.8,3.0,8.8,10.0),K=(.55,2.8,3.9,7.9,9.0),T=(.50,3.7,4.7,7.1,8.1),E=(.55,4.5,5.5,6.4,7.3))      # 벌어지는 거리(모형 단위), 열리는 시각, 닫히는 시각
def gap(q,t): d,a,b,c,e=JOINT[q]; x=I.lt(t,ACT[1]); return d*(I.smooth((x-a)/(b-a))-I.smooth((x-c)/(e-c)))
def slide(q,t): return gap('F',t) if q=='F' else sum(gap(k,t) for k in 'CKTE'[:'BCKTE'.index(q)])
def engine(R,cx,cy,cz,rz,sc=.84):
    """실물 크기 터보팬 단면. 앞(-x)에 팬. 보는 쪽(+y, 위)을 잘라 속을 보인다. 잘린 면은 주황(정비 교육용 관례)
    여섯 덩어리(F 팬, B 저압축, C 고압축, K 연소, T 터빈, E 배기)가 한 축에 꿰여 차례로 벌어졌다 다시 맞물린다"""
    B=R.F@Matrix.Translation((cx,cy,cz))@Matrix.Rotation(rz,4,'Z')@Matrix.Scale(sc,4)@Matrix.Translation((-.72,0,0)); rd=math.radians; a0,a1=rd(104),rd(334); W1=TAU/ACT[1]
    sF,sB,sC,sK,sT,sE=S=[MB() for _ in 'FBCKTE']; fF,fB,fT,hC,hT=[MB() for _ in range(5)]
    def go(o,q,spin=0):
        if q=='B' and not spin: return
        move(1,o,lambda t:Matrix.Translation((0 if q=='B' else slide(q,t),0,0))@Matrix.Rotation(spin*(t-I.T0)+.6*(spin!=0),4,'X'))
    def fin(b,n,q,bev=0,gl=False,spin=0):
        o=b.obj(n,bev,True); o.matrix_world=B; go(o,q,spin)
        if gl: o['lg']='glow'
    def pipe(K,r_,m,q): o=I.tubes(B,[K],r_,M[m],'kv_pipe'); go(o,q)
    # 회전부: 팬 + 저압축(한 축)
    blades(fF,-1.35,.38,1.268,24,.28,.50,24,60,'kv_fan',.026,-.16,.09,12,7); xl(fF,[(-1.98,.001),(-1.93,.09),(-1.82,.19),(-1.66,.29),(-1.48,.37),(-1.20,.40),(-1.20,.001)],'kv_blk',64)
    P=[]                                                       # 스피너의 흰 소용돌이
    for i in range(61): t=i/60; x=-1.965+.42*t; q=[(-1.98,.001),(-1.93,.09),(-1.82,.19),(-1.66,.29),(-1.48,.37)]; rr=np.interp(x,[a for a,_ in q],[c for _,c in q])+.004; a=t*9.5; P.append((x,rr*C_(a),rr*S_(a)))
    for p,q in zip(P,P[1:]): fF.rod(p,q,.017,M['kv_wht'],8)
    for i,x in enumerate((-.84,-.60,-.37)): blades(fB,x,.43,.585-.012*i,44,.09,.08,30,48,'kv_stl',.007)
    xl(fB,[(-1.2,.40),(-1.0,.43),(-.2,.425),(-.2,.10),(-1.2,.10)],'kv_ti',64); xl(fB,[(-1.2,.055),(3.0,.055),(3.0,.001),(-1.2,.001)],'kv_pol',24)
    xl(fF,[(-1.25,.045),(.2,.045),(.2,.001),(-1.25,.001)],'kv_pol',20); xl(fT,[(.8,.046),(2.9,.046),(2.9,.001),(.8,.001)],'kv_pol',20); xl(sE,[(1.7,.036),(2.95,.036),(2.95,.001),(1.7,.001)],'kv_pol',20)      # 겹쳐 들어가 있다가 뽑혀 나오는 속 축
    for i in range(5): x=2.12+i*.165; blades(fT,x,.37+.016*i,.475+.05*i,64,.085,.075,-28,-50,'kv_brz' if i<3 else 'kv_hot',.008)
    xl(fT,[(2.02,.36),(2.86,.44),(2.86,.12),(2.02,.12)],'kv_brz',64); fin(fF,'kv_fan','F',spin=W1); fin(fB,'kv_lpc','B',spin=W1); fin(fT,'kv_lpt','T',spin=W1)
    # 고압부
    for i in range(9): blades(hC,.16+i*.118,.305-.004*i,.452-.0128*i,54,.055-.002*i,.05-.002*i,32,50,'kv_stl' if i<6 else 'kv_cop',.005,nr=2)
    xl(hC,[(.08,.29),(.5,.298),(1.16,.268),(1.16,.10),(.08,.10)],'kv_ti',64); [blades(hT,x,.275,.405,58,.085,.08,-30,-52,'kv_brz',.010,nr=2) for x in(1.80,1.97)]; xl(hT,[(1.72,.27),(2.03,.27),(2.03,.1),(1.72,.1)],'kv_hot',64); fin(hC,'kv_hp','C',spin=-W1); fin(hT,'kv_hpt','T',spin=-W1)
    # 정지부: 안내깃·케이스(잘라 냄)
    blades(sF,-.70,.70,1.29,40,.20,.24,-14,-8,'kv_pol',.014,a0=a0-.35,a1=a1+.15,cam=.14); xl(sF,[(-.84,.702),(-.56,.702),(-.56,.690),(-.84,.690)],'kv_pol',72,a0-.35,a1+.15,'kv_cut'); [blades(sB,x,.44,.60-.012*i,48,.07,.06,-24,-24,'kv_ti',.006,a0=a0,a1=a1,nr=2) for i,x in enumerate((-.72,-.48,-.26))]; [blades(sC,.22+i*.118,.305,.45-.0128*i,56,.045,.04,-22,-26,'kv_ti',.004,a0=a0,a1=a1,nr=2) for i in range(8)]; [blades(sT,2.04+i*.165,.38,.46+.05*i,60,.06,.06,24,34,'kv_ti',.006,a0=a0,a1=a1,nr=2) for i in range(5)]
    xl(sB,sh([(-1.08,.665),(-.9,.685),(-.2,.655),(.06,.60)],.05),'kv_wht',64,a0,a1,'kv_cut'); xl(sB,sh([(-.95,.625),(-.2,.60)],.03),'kv_stl',64,a0,a1,'kv_cut'); xl(sC,sh([(-.2,.60),(.06,.52),(.09,.50),(1.2,.375)],.035),'kv_stl',72,a0,a1,'kv_cut')
    for i in range(10): x=.10+i*.118; rr=.505-.0128*i; xl(sC,[(x-.012,rr+.03),(x+.012,rr+.03),(x+.012,rr-.02),(x-.012,rr-.02)],'kv_ti',72,a0,a1,'kv_cut')
    xl(sK,sh([(1.2,.41),(1.28,.475),(1.68,.475),(1.76,.445)],.03),'kv_brz',64,a0,a1,'kv_cut'); xl(sK,sh([(1.24,.36),(1.32,.40),(1.62,.395),(1.70,.36)],.018),'kv_cop',64,a0,a1,'kv_cut'); xl(sK,sh([(1.24,.25),(1.32,.215),(1.62,.215),(1.70,.25)],.016),'kv_cop',64)
    g=MB(); xl(g,[(1.31,.352),(1.60,.352),(1.63,.30),(1.60,.245),(1.31,.245),(1.28,.30)],'kv_fire',64,a0+.10,a1-.10,'kv_fire')
    for i in range(20):                                         # 연료 노즐
        a=a0+(a1-a0)*(i+.5)/20; c_,s_=C_(a),S_(a); sK.rod((1.30,.52*c_,.52*s_),(1.30,.33*c_,.33*s_),.014,M['kv_pol'],10); sK.rod((1.30,.33*c_,.33*s_),(1.36,.31*c_,.31*s_),.02,M['kv_brs'],10)
    xl(sT,sh([(1.76,.45),(2.0,.46),(2.1,.52),(2.9,.76),(3.02,.77)],.035),'kv_hot',72,a0,a1,'kv_cut'); [xl(sT,[(x-.014,r_+.035),(x+.014,r_+.035),(x+.014,r_-.02),(x-.014,r_-.02)],'kv_brz',72,a0,a1,'kv_cut') for x,r_ in((1.775,.47),(2.08,.52),(2.5,.65),(2.98,.78))]
    xl(sE,sh([(3.02,.77),(3.3,.70),(3.62,.60)],.02),'kv_hot',72,a0,a1,'kv_cut'); xl(sE,[(2.9,.44),(3.05,.45),(3.4,.33),(3.75,.13),(3.88,.001),(2.9,.001)],'kv_hot',64); blades(sE,2.98,.44,.75,12,.14,.14,0,0,'kv_brz',.02,a0=a0,a1=a1)
    # 팬 케이스(주황)와 흡입구: 케이스는 일부만 절개
    b0,b1=rd(82),rd(360); xl(sF,sh([(-1.66,1.34),(-1.5,1.345),(-.95,1.345),(-.5,1.335)],.05),'kv_org',120,b0,b1,'kv_wht'); [xl(sF,[(x-.016,1.40),(x+.016,1.40),(x+.016,1.33),(x-.016,1.33)],'kv_blk',120,b0,b1,'kv_wht') for x in(-1.62,-1.30,-.98,-.54)]
    for x in(-1.62,-.54): [sF.rod((x-.03,1.375*C_(a),1.375*S_(a)),(x+.03,1.375*C_(a),1.375*S_(a)),.011,M['kv_pol'],6) for a in np.arange(b0+.03,b1,.0873)]
    for x in(-1.46,-1.14,-.78): xl(sF,[(x-.03,1.362),(x+.03,1.362),(x+.03,1.34),(x-.03,1.34)],'kv_org',120,b0,b1,'kv_wht')
    xl(sF,[(-1.66,1.40),(-1.8,1.44),(-2.0,1.445),(-2.12,1.42),(-2.165,1.375),(-2.13,1.33),(-2.0,1.292),(-1.8,1.278),(-1.66,1.285)],'kv_pol',144)
    # 뒤 덮개: 아래쪽 껍질만 남기고 나머지는 빛으로 그린 선. 팬 덩어리와 함께 움직인다(가운데 받침이 지나가도록 밑에 틈)
    cow=[(-.5,1.33),(-.1,1.34),(.4,1.31),(.95,1.22),(1.45,1.08)]; [xl(sF,sh(cow,.03),'kv_wht',60,rd(u),rd(v),'kv_cut') for u,v in((196,263),(277,318))]; W=lambda x:float(np.interp(x,[a for a,_ in cow],[c for _,c in cow]))
    Q=[]
    for x in np.linspace(-.42,1.45,6): Q.append([(x,W(x)*C_(a),W(x)*S_(a)) for a in np.linspace(rd(-42),rd(82),50)])
    for a in np.linspace(rd(-42),rd(82),8): Q.append([(x,W(x)*C_(a),W(x)*S_(a)) for x in np.linspace(-.5,1.45,30)])
    m=mat('kv_holoc','#8fd8ff',.5,emit=3); hp=m.node_tree.nodes['Principled BSDF'].inputs; o=I.tubes(B,Q,.0030,m,'kv_holo'); o['lg']='glow'
    def ghost(t):                                                # 열려 있는 동안에는 덮개 그림이 꺼져 속이 또렷이 보인다
        x=I.lt(t,ACT[1]); v=1-I.smooth((x-.3)/1.3)+I.smooth((x-10.4)/1.3); hp['Alpha'].default_value=v; hp['Emission Strength'].default_value=3*v; return Matrix.Translation((slide('F',t),0,0)) if v>.002 else Matrix.Scale(1e-4,4)
    move(1,o,ghost)
    # 배관과 부속: 케이스 바깥과 아래쪽. 덩어리 이음매에서 나뉜다
    r=R_(11)
    for i in range(16):
        x=r.uniform(-1.5,-.6); a=r.uniform(rd(100),rd(330)); L=r.uniform(.3,1.1); rr=1.375+r.uniform(.0,.03); K=[(x,rr*C_(a+L*j/14),rr*S_(a+L*j/14)) for j in range(15)]; K=[(x+.12,1.35*C_(a),1.35*S_(a))]+K+[(x-.10,1.35*C_(a+L),1.35*S_(a+L))]; pipe(K,r.uniform(.008,.016),r.choice(['kv_cop','kv_pol','kv_pol','kv_blk']),'F')
    for i in range(18):
        a=r.uniform(a0+.2,a1-.2); x0,x1=r.uniform(-.1,.4),r.uniform(1.2,2.6); rr=lambda x:float(np.interp(x,[-.2,.1,1.2,1.7,2.1,2.9],[.63,.56,.44,.52,.56,.80]))+.035; w=r.uniform(-.35,.35); f=lambda x:(lambda u:(x,rr(x)*C_(a+w*S_(u*3)),rr(x)*S_(a+w*S_(u*3))))((x-x0)/(x1-x0)); q_,m_=r.uniform(.007,.015),r.choice(['kv_cop','kv_pol','kv_brs'])
        for q,u,v in(('C',-9,1.2),('K',1.2,1.76),('T',1.76,9)):
            u,v=max(u,x0),min(v,x1)
            if v-u>.05: pipe([f(x) for x in np.linspace(u,v,max(4,int((v-u)/.06)))],q_,m_,q)
    dC,dF=MB(),MB()
    for a,x,L in((rd(250),.35,.5),(rd(285),.45,.34),(rd(225),.62,.4)): dC.fr=Matrix.Rotation(a,4,'X'); dC.b(x,x+L,.50,.70,-.13,.13,M['kv_gry']); dC.cyl((x+L,.6,0),.07,.14,M['kv_stl'],24,axis=X_)
    for a,x in((rd(140),-1.2),(rd(168),-.9),(rd(118),-.8),(rd(205),-1.25)): dF.fr=Matrix.Rotation(a,4,'X'); dF.b(x,x+.30,1.35,1.47,-.11,.11,M['kv_gry']); dF.b(x+.02,x+.28,1.47,1.485,-.09,.09,M['kv_stl'])
    for b_,q in zip(S,'FBCKTE'): fin(b_,'kv_eng'+q,q)
    fin(dC,'kv_engdC','C',.01); fin(dF,'kv_engdF','F',.01); fin(g,'kv_engg','K',gl=True); L=bpy.data.lights.new('kv_fl','POINT'); L.energy=22; L.color=(1,.38,.10); L.shadow_soft_size=.12; o=bpy.data.objects.new('kv_fl',L); bpy.context.scene.collection.objects.link(o); o.matrix_world=B@Matrix.Translation((1.45,.46,.22)); o['lg']='glow'; go(o,'K')
    # 받침: 검은 철 요람. 앞뒤 요람은 바닥 레일을 타고 제 덩어리와 함께 움직이고, 가운데 기둥이 축을 받친다
    Fc=Matrix.Translation((cx,cy,0))@Matrix.Rotation(rz,4,'Z'); c=R.mb(); c.fr=Fc
    for x,q_ in((-1.72,'F'),(1.05,'T')):
        k=MB(); e=1.42*sc if x<0 else .62*sc; zb=cz-e*.80
        for q in(-1,1): k.rod((x-.0,q*.95,.21),(x,q*e*.62,zb),.05,M['kv_blk'],16); k.rod((x-.0,q*.95,.26),(x+(.5 if x<0 else -.5),q*.95,.26),.04,M['kv_blk'],16); k.b(x-.16,x+.16,q*.95-.075,q*.95+.075,.225,.29,M['kv_blk'])
        k.b(x-.06,x+.06,-1.05,1.05,.225,.30,M['kv_blk']); n=16; A=[(x,e*1.03*C_(rd(218+i*104/n)),cz+e*1.03*S_(rd(218+i*104/n))) for i in range(n+1)]
        for p,q in zip(A,A[1:]): k.rod(p,q,.045,M['kv_blk'],12)
        o=k.obj('kv_yoke'+q_,.004,True); o.matrix_world=R.F@Fc; move(1,o,lambda t,q=q_:Matrix.Translation((slide(q,t)*sc,0,0)))
    xb=(-.42-.72)*sc; zb=cz-.66*sc; [c.rod((xb,q*.95,.21),(xb,q*.10,.80),.035,M['kv_blk'],14) for q in(-1,1)]; c.b(xb-.05,xb+.05,-1.0,1.0,.13,.215,M['kv_blk']); c.rod((xb,0,.72),(xb,0,zb+.02),.045,M['kv_blk'],16); c.b(xb-.06,xb+.06,-.13,.13,.76,.84,M['kv_blk'])
    for q in(-1,1): c.b(-2.72,2.60,q*.95-.05,q*.95+.05,.12,.22,M['kv_blk']); c.b(-2.72,2.60,q*.95-.018,q*.95+.018,.22,.226,M['kv_stl'])
    R.out(c,'kv_cradle',.004,True)
def arcwall(R,cx,cy,r,a0,a1,z0,z1,img,e=2.1):
    """둥근 몰입형 화면(안쪽이 발광) + 검은 뒤판"""
    k='kv_arc'; m=mat(k,'#030304',.35); N,p=nt(m); t=N.n('ShaderNodeTexImage',Vector=N.n('ShaderNodeUVMap').outputs[0]); t.image=bpy.data.images.load(I.TX+img+'.jpg',check_existing=True); N.t.links.new(t.outputs[0],p.inputs['Emission Color']); p.inputs['Emission Strength'].default_value=e
    n=120; A=[a0+(a1-a0)*i/n for i in range(n+1)]; v=[(cx+r*C_(a),cy+r*S_(a),z) for a in A for z in(z0,z1)]; me=bpy.data.meshes.new(k); me.from_pydata(v,[],[(2*i,2*i+1,2*i+3,2*i+2) for i in range(n)]); uv=[]
    for i in range(n): u,w=1-i/n,1-(i+1)/n; uv+=[u,0,u,1,w,1,w,0]
    me.uv_layers.new(name='UVMap').data.foreach_set('uv',uv); me.materials.append(m); o=bpy.data.objects.new(k,me); bpy.context.scene.collection.objects.link(o); o.matrix_world=R.F; o['lg']='glow'
    b=R.mb(); g=R.mb(); S=lambda q,za,zb,m_,w,bb_=b:[bb_.box((cx+q*C_((x+y)/2),cy+q*S_((x+y)/2),(za+zb)/2),(w,(y-x)*q*1.02,zb-za),M[m_],(x+y)/2) for x,y in zip(A,A[1:])]
    S(r+.07,z0-.06,z1+.06,'kv_matt',.10); S(r+.01,z1,z1+.07,'kv_blk',.12); S(r+.01,.02,z0,'kv_blk',.16); S(r-.09,.022,.03,'kv_ledo',.02,g)
    for i in range(0,n+1,8): a=A[i]; b.rod((cx+(r+.16)*C_(a),cy+(r+.16)*S_(a),.02),(cx+(r+.16)*C_(a),cy+(r+.16)*S_(a),z1),.03,M['kv_blk'],8)
    R.out(b,'kv_arcb',0); R.out(g,'kv_arcg',0,glow=True)
def headset(b,s,T,orange=True):
    """머리에 쓰는 화면 + 양손 조종기"""
    b.fr=s.fr=T; P=[(.095*math.copysign(abs(C_(a))**.6,C_(a)),.055*math.copysign(abs(S_(a))**.7,S_(a))) for a in np.linspace(0,TAU,40)[:-1]]; b.prism(P,0,.098,M['kv_wht']); P2=[(x*.86,y+(.004 if y>0 else 0)) for x,y in P]; b.prism([(x*.9,.052+max(0,y)*.18) for x,y in P2 if y>=-.01],.012,.086,M['kv_blk'])
    s.fr=T@Matrix.Translation((0,-.10,.055)); k=[(.088*C_(a),.125*S_(a),.0) for a in np.linspace(-.15,math.pi+.15,26)]; k=[(x,-y+.06,z+.02*S_(i/25*3.14)) for i,(x,y,z) in enumerate(k)]
    for p,q in zip(k,k[1:]): s.rod(p,q,.013,M['kv_org' if orange else 'kv_rub'],8)
    for q in(-1,1): s.fr=T@Matrix.Translation((q*.17,.02,.0))@Matrix.Rotation(q*.4,4,'Z'); s.lathe((0,.03,.07),[(.044,0),(.053,0),(.053,.012),(.044,.012),(.044,0)],M['kv_blk'],28); s.rod((0,-.05,.02),(0,.02,.065),.016,M['kv_blk'],12)
    b.fr=s.fr=Matrix()
def room2(R):
    F=R.F; b=R.mb(); s=R.mb(); g=R.mb(); cx,cy=28.5,6.0; r=R_(5); rd=math.radians
    engine(R,cx,cy-.1,1.72,.10); arcwall(R,cx+.1,cy+.1,5.45,rd(-112),rd(40),.24,3.12,'krivet_xr')
    s.cyl((cx,cy,.02),2.95,.09,M['kv_matt'],120); s.cyl((cx,cy,.11),2.95,.006,M['kv_dark'],120); ring(g,(cx,cy,.03),2.985,.02,.05,'kv_ledo',144); ring(g,(cx,cy,.0215),3.75,.02,.002,'kv_ledw',144); ring(g,(cx,cy,.0215),4.35,.012,.002,'kv_ledc',144)
    for i in range(72): a=TAU*i/72; q=.18 if i%6==0 else .07; b.box((cx+(3.62-q/2)*C_(a),cy+(3.62-q/2)*S_(a),.0215),(q,.012,.002),M['kv_wht'],a)
    # 천장: 안내깃처럼 비틀린 방사 조명과 둥근 트러스
    for i in range(36):
        a=TAU*i/36; r0,r1=2.55,4.9; t=.55; p0=Vector((cx+r0*C_(a),cy+r0*S_(a),3.20)); p1=Vector((cx+r1*C_(a+t*.55),cy+r1*S_(a+t*.55),3.30));
        if min(p0.y,p1.y)<.5 or max(p0.y,p1.y)>11.2: continue
        d_=(p1-p0); m_=(p0+p1)/2; L=d_.length; an=math.atan2(d_.y,d_.x); b.box((m_.x,m_.y,3.27),(L,.05,.06),M['kv_blk'],an); g.box((m_.x,m_.y,3.236),(L-.06,.022,.006),M['kv_cold' if i%3 else 'kv_ledo'],an)
    for q,z in((2.42,3.12),(2.42,3.34),(2.2,3.23)): s.lathe((cx,cy,z),[(q+.024*C_(a),.024*S_(a)) for a in np.linspace(0,TAU,9)],M['kv_blk'],96)
    for i in range(48): a,a2=TAU*i/48,TAU*(i+.5)/48; A,B_,C=[(cx+q*C_(w),cy+q*S_(w),z) for q,z,w in((2.42,3.12,a),(2.42,3.34,a2),(2.2,3.23,a2))]; s.rod(A,B_,.009,M['kv_blk'],6); s.rod(A,C,.009,M['kv_blk'],6)
    ring(g,(cx,cy,3.085),2.42,.035,.008,'kv_ledw',144)
    for i in range(8): a=TAU*i/8+.2; s.cyl((cx+2.42*C_(a),cy+2.42*S_(a),2.92),.05,.14,M['kv_blk'],20); R.spot((cx+2.42*C_(a),cy+2.42*S_(a),2.92),(cx+.4*C_(a+.6),cy+.3*S_(a+.6),1.75),62,56,(1,.95,.88) if i%2 else (.86,.93,1))
    R.glow(cx,cy+.0,3.05,3.4,3.4,150,(1,.96,.92))
    for p,t,e,w in(((22.6,8.6,2.95),(26.4,5.9,1.75),420,1.8),((26.8,11.0,3.0),(29.0,6.2,1.7),230,2.6)):      # 팬 정면과 절개면을 비추는 큰 면조명
        o=R.glow(0,0,0,w,1.0,e,(1,.97,.93)); o.matrix_world=F@(Matrix.Translation(p)@(Vector(t)-Vector(p)).to_track_quat('-Z','Y').to_matrix().to_4x4())
    # 체험 자리: 기둥 위 헤드셋과 공중 패널
    for i,(a,q) in enumerate(((rd(98),4.75),(rd(114),4.75),(rd(171),4.7),(rd(187),4.7),(rd(203),4.75))):
        x,y=cx+q*C_(a),cy+q*S_(a); s.cyl((x,y,.02),.20,.025,M['kv_blk'],40); s.cyl((x,y,.04),.035,.98,M['kv_blk'],24); s.cyl((x,y,1.02),.21,.045,M['kv_ply'],48); s.cyl((x,y,1.065),.21,.003,M['kv_birch'],48); ring(g,(x,y,1.012),.19,.014,.006,'kv_ledo',48); headset(b,s,L_(x,y,1.07,a+math.pi/2+math.pi),i%2==0); ring(g,(x,y,.0215),.55,.014,.002,'kv_ledc',64)
    quad(R,L_(24.9,3.1,1.75,-rd(38)-math.pi*0),1.25,.875,'kv_h0'); quad(R,L_(31.6,8.9,1.80,-rd(44)),1.15,.8,'kv_h1')
    for i in range(150):                    # 바깥 눈금 고리
        a=TAU*i/150; x,y=cx+5.9*C_(a),cy+5.9*S_(a)
        if y<11.2 and 18.6<x and rd(92)<a<rd(230): b.box((x,y,.0215),(.34 if i%5==0 else .14,.014,.002),M['kv_wht'],a)
    for y in np.arange(.9,19.4,.62): b.b(18.3,35.7,y-.008,y+.008,3.36,3.40,M['kv_gry'])        # 검은 격자 천장
    for x in np.arange(18.5,35.7,.62): b.b(x-.008,x+.008,.7,19.4,3.36,3.40,M['kv_gry'])
    # 화면 옆 벽: 자작 살 + 빛
    for y in np.arange(9.95,11.32,.10): b.b(35.84,35.91,y-.03,y+.03,.1,3.4,M['kv_birch2'])
    b.b(35.88,35.92,9.9,11.35,.1,3.4,M['kv_matt']); g.b(35.80,35.83,9.86,9.88,.1,3.4,M['kv_ledo'])
    # 왼쪽: 조종석 줄과 장비 벽
    yw=YW-.03; slats(b,18.8,35.4,yw,.1,3.3,'kv_birch2',.11,.05,.05)
    for i in range(12):
        x=22.4+i*.92; b.b(x-.24,x+.24,yw-.36,yw-.05,1.55,1.585,M['kv_ply']); headset(b,s,L_(x,yw-.2,1.59,math.pi),i%3==0);
        if i%2==0: b.b(x-.24,x+.24,yw-.36,yw-.05,1.02,1.055,M['kv_ply']); put(R,'garden_gloves_01',x,yw-.2,1.055,r.random()*6,.9)
    g.b(22.1,32.8,yw-.075,yw-.06,1.52,1.535,M['kv_ledw']); g.b(22.1,32.8,yw-.075,yw-.06,2.42,2.435,M['kv_ledw']); b.b(22.0,32.9,yw-.40,yw-.05,2.44,2.48,M['kv_ply']); R.glow(27.4,yw-.35,2.4,10,.1,50,(1,.88,.72))
    for i in range(4):
        x=21.0+i*3.35; b.b(x-1.3,x+1.3,16.35,17.15,.70,.745,M['kv_ply']); b.b(x-1.3,x+1.3,16.35,17.15,.745,.749,M['kv_birch']); [b.b(x+a-.03,x+a+.03,16.4,17.1,.02,.70,M['kv_blk']) for a in(-1.2,1.2)]
        for q in(-.62,.62): b.b(x+q-.56,x+q+.56,16.98,17.02,.92,1.56,M['kv_blk']); b.b(x+q-.03,x+q+.03,17.0,17.04,.745,1.2,M['kv_blk']); scr(R,L_(x+q,16.975,1.24),1.08,.608,['krivet_ui1','krivet_ui0'][(i+(q>0))%2]); b.b(x+q-.2,x+q+.2,16.5,16.64,.749,.765,M['kv_blk']); ochair(R,x+q,15.85,r.uniform(-.4,.4))
    linear(R,18.6,35.6,11.75,3.0,70); linear(R,18.6,35.6,14.3,3.0,70); linear(R,19,35.4,16.4,3.0,60)
    # 창가 앞: 정비 공구와 팬 날개 전시
    put(R,'tool_cart',24.4,1.5,.02,.3); put(R,'metal_tool_chest',21.0,1.15,.52,.1); b.b(19.2,23.2,.75,1.55,.02,.50,M['kv_blk']); b.b(19.2,23.2,.75,1.55,.50,.52,M['kv_birch'])
    for i in range(3):                       # 티타늄 날개 표본
        k=MB(F@Matrix.Translation((19.6+i*.45+(1.9 if i==2 else 0),1.15,.52-.38*.9+.0))@Matrix.Rotation(.5,4,'Z')@Matrix.Scale(.9,4)@Matrix.Rotation(math.pi/2,4,'X')@Matrix.Rotation(-0,4,'X')); blades(k,0,.38,1.268,1,.27,.47,24,60,'kv_ti',.026,-.16,.09,14,8); k.obj('kv_bl',0,True)
    tape(b,((18.4,11.38),(35.6,11.38)),m='kv_org'); tape(b,((18.4,14.62),(35.6,14.62)),m='kv_org'); R.out(b,'kv_r2',.003); R.out(s,'kv_r2s',0,True); R.out(g,'kv_r2g',0,glow=True)
# ================= 3. 경력의 길 =================
HX,HY,NL,DH=52.44,.47,7,.26
def rk(k,a):
    """k단 가장자리까지의 거리(모서리 기준). a: 90도=벽, 180도=창"""
    u=(a-math.pi/2)/(math.pi/2); return (10.2,8.95,7.75,6.6,5.4,4.2,2.95)[k]*(1+.07*S_(u*5.0+k*.5+.4)+.045*S_(u*9.4+1.25*k))
def pt(k,a): q=rk(k,a); return HX+q*1.18*C_(a),min(HY+q*S_(a),11.0)
def lvl(x,y):
    a=math.atan2(max(y-HY,1e-4),min((x-HX)/1.18,-1e-4)); d=math.hypot((x-HX)/1.18,y-HY); return sum(d<rk(k,a) for k in range(NL)) if y<11 else 0
def hz(x,y): n=lvl(x,y); return .02+n*DH if n else .0215
# 진로의 갈림길: 줄기 하나가 둘로, 다시 넷으로 갈라져 네 직업의 유리장에 닿는다. 자리는 카메라에서 본 가로 위치와 거리로 잡았다
CASE_=((.428,6.70),(.531,6.50),(.634,6.42),(.737,6.45)); BR=.13; SC=1.22                                       # 유리장(화면 가로 위치, 카메라에서의 거리), 구슬 반지름, 유리장 크기
KC,KL=Vector((37.7,13.0,0)),Vector((46.8,6.3,0)); KF=(KL-KC).normalized(); KR=Vector((KF.y,-KF.x,0))
def sp_(u,D): r=(u-.5)/.5278*D; return KC+KF*D+KR*r                                                      # 화면 가로 위치와 거리 → 바닥의 점
def spline(P,n=24):
    o=[]
    for i in range(len(P)-1):
        a,b,c,d=P[max(0,i-1)],P[i],P[i+1],P[min(len(P)-1,i+2)]
        for k in range(n): u=k/n; o.append(.5*((2*b)+(c-a)*u+(2*a-5*b+4*c-d)*u*u+(-a+3*b-3*c+d)*u**3))
    return o+[P[-1]]
def branch(i,off=0.,back=0.,lane=0.):
    """i 번 유리장으로 가는 길의 바닥 점들. off: 다발 안에서 옆으로 벌어진 거리, lane: 줄기에서 차지한 자리(구멍 앞에서는 한가운데로 모인다)"""
    u,D=CASE_[i]; e=sp_(u,D); A=sp_(.565,1.9); B_=sp_(.572,3.1); T0_=sp_(.578,3.95); g=i//2; f=sp_((.503,.655)[g],4.90); d=(e-f).normalized(); n=Vector((d.y,-d.x,0)); q=e-KF*.46*SC; n0=KR
    w=lambda k,j=1.:off*k+lane*j
    P=[A+n0*w(1.),B_+n0*w(1.),T0_+n0*w(1.),sp_((.548,.614)[g],4.42)+n0*w(1.),f+n0*w(1.,.75),sp_((.5*(CASE_[2*g][0]+CASE_[2*g+1][0])*.42+.58*u),5.38)+n0*w(1.05,.22),q+n0*w(1.2,0)-KF*.12,q+n0*w(1.2,0)+KF*back*SC]; return spline(P)
PICK={1:(-3.65,2.02),3:(2.12,8.25)}                                                                         # 구슬이 고르는 유리장: 들어오는 시각, 구멍에 드는 시각
def chosen(i,t):
    """i 번 유리장이 켜진 정도 0..1. 언제나 하나만 밝고, 다음 구슬이 다른 길에 들면 그쪽으로 옮겨 간다"""
    T=ACT[2]; x=I.lt(t,T)
    if i not in PICK: return 0.
    a=PICK[i][1]-.05; b=next(v[1] for k,v in PICK.items() if k!=i)-.05; b=b if b>a else b+T
    return max(I.smooth((y-a)/1.1)*(1-I.smooth((y-b)/1.1)) for y in(x-T,x,x+T))
def satin(k,col,rough=.26,coat=.35):
    """새틴 도장: 손자국 같은 광택 차이와 잔 긁힘"""
    if k in M: return M[k]
    m=mat(k,col,rough,coat=coat); N,p=nt(m); v=N.n('ShaderNodeTexCoord').outputs['Object']; a=N.noise(v,7.,5,.62); s=N.noise(N.n('ShaderNodeMapping',Vector=v,Scale=(260,9,14),Rotation=(.2,.3,.5)).outputs[0],1.,3); c=hexc(col)
    N.t.links.new(N.math('ADD',rough-.13,N.math('MULTIPLY',a,.30)),p.inputs['Roughness']); N.t.links.new(N.mix(N.math('MINIMUM',N.math('MULTIPLY',N.math('POWER',a,3.),1.1),.4),c,tuple(q*.62 for q in c[:3])+(1,)),p.inputs['Base Color']); N.t.links.new(N.n('ShaderNodeBump',Strength=.10,Distance=.001,Height=N.math('ADD',s,N.math('MULTIPLY',a,.6))).outputs[0],p.inputs['Normal']); return m
def sweep(b,P,r,m,n=12):
    """굽은 관"""
    P=[Vector(p) for p in P]; up=None; R_s=[]
    for i,c in enumerate(P):
        d=(P[min(i+1,len(P)-1)]-P[max(i-1,0)]).normalized()
        if up is None: up=d.cross(Vector((0,0,1))) if abs(d.z)<.95 else d.cross(Vector((0,1,0)))
        up=(up-d*up.dot(d)).normalized(); w=d.cross(up); R_s.append([tuple(c+(up*C_(q*TAU/n)+w*S_(q*TAU/n))*r) for q in range(n)])
    v=[p for q in R_s for p in q]; L=len(P); b.add(v,[(i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j) for i in range(L-1) for j in range(n)]+[tuple(range(n-1,-1,-1)),tuple(range((L-1)*n,L*n))],m)
def job_camera(b,s):
    """사진가: 삼각대에 올린 큰 카메라"""
    K,A=M['kv_rub'],M['kv_pol']; b.box((0,0,.44),(.40,.16,.27),M['kv_leat']); b.box((0,0,.595),(.40,.17,.045),A); b.box((0,0,.29),(.40,.17,.035),A); b.box((0,.0,.65),(.15,.13,.085),A); b.box((0,-.068,.655),(.09,.008,.045),M['kv_lens'])
    ax=Vector((0,-1,0)); s.cyl((0,-.08,.44),.118,.035,A,48,axis=ax); s.cyl((0,-.115,.44),.108,.10,K,48,axis=ax); s.cyl((0,-.215,.44),.116,.035,A,48,axis=ax); [s.cyl((0,-.13-i*.022,.44),.111,.010,M['kv_blk'],48,axis=ax) for i in range(4)]; s.lathe((0,0,0),[(.001,0)],K,3) if 0 else None
    s.cyl((0,-.2502,.44),.100,.002,M['kv_blk'],48,axis=ax); s.cyl((0,-.2522,.44),.076,.002,A,48,axis=ax); s.cyl((0,-.2542,.44),.069,.002,M['kv_lens'],48,axis=ax); s.cyl((0,-.2562,.44),.043,.0015,M['kv_coat'],40,axis=ax); s.cyl((0,-.2577,.44),.030,.0012,M['kv_lens'],40,axis=ax); s.sph((-.024,-.258,.464),.010,M['kv_wht'],10,.4); s.cyl((-.135,0,.618),.030,.035,A,28); s.cyl((.14,0,.618),.036,.022,K,28); s.cyl((.075,0,.618),.014,.03,M['kv_org'],20); s.cyl((0,0,.21),.05,.07,K,28); s.sph((0,0,.20),.038,A,12)
    for a in(-1.57,.52,2.62): s.rod((.02*C_(a),.02*S_(a),.20),(.24*C_(a),.24*S_(a),.004),.013,K,12); s.rod((.02*C_(a),.02*S_(a),.20),(.13*C_(a),.13*S_(a),.10),.018,A,12)
def job_chef(b,s):
    """요리사: 주름 잡힌 흰 모자와 거품기"""
    n=168; prof=[(.160,.085),(.162,.12),(.162,.235),(.158,.262),(.182,.295),(.222,.35),(.250,.42),(.262,.50),(.252,.565),(.212,.612),(.148,.640),(.08,.650),(.001,.646)]; V=[]
    for j,(r,z) in enumerate(prof):
        for i in range(n):
            a=i*TAU/n; k=0 if j<3 else min(1,(j-2)/3)*(1 if j<9 else (12-j)/4); f=1+.115*(1 if 3<j<9 else k)*abs(S_(a*9))**.6-.03*k+.03*k*S_(3*a+1.1); V.append((r*f*C_(a)+.022*k*max(0,j-4)/6,r*f*S_(a),z+.030*k*S_(a+.5)+(.010*k*C_(a*22) if j>7 else 0)))
    b.add(V,[(j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i) for j in range(len(prof)-1) for i in range(n)],M['kv_cloth']); s.lathe((0,0,0),[(.001,0),(.172,0),(.172,.085),(.168,.09),(.001,.09)],M['kv_wal'],56)
    A=Matrix.Translation((-.20,-.235,.062))@Matrix.Rotation(.12,4,'Z')@Matrix.Rotation(1.48,4,'Y')@Matrix.Scale(.84,4)                                  # 거품기
    f=s.fr; s.fr=f@A; s.cyl((0,0,.02),.017,.20,M['kv_pol'],20); s.cyl((0,0,.21),.021,.02,M['kv_blk'],20)
    for i in range(6): a=i*math.pi/6; sweep(s,[(.075*S_(u)*C_(a)*(1.0 if u<math.pi/2 else 1.),.075*S_(u)*S_(a),.23+.25*(1-C_(u/1.0))/2*1.0) for u in np.linspace(0,math.pi,22)],.0028,M['kv_pol'],7); sweep(s,[(-.075*S_(u)*C_(a),-.075*S_(u)*S_(a),.23+.25*(1-C_(u))/2) for u in np.linspace(0,math.pi,22)],.0028,M['kv_pol'],7)
    s.fr=f
def job_steth(b,s):
    """의사: 받침대에 걸린 청진기"""
    K,A=M['kv_tube'],M['kv_pol']; s.lathe((0,0,0),[(.001,0),(.17,0),(.17,.018),(.03,.03),(.001,.03)],M['kv_wal'],48); s.rod((0,.05,.02),(0,.05,.66),.013,M['kv_brs'],16); s.rod((-.085,.05,.66),(.085,.05,.66),.016,M['kv_brs'],16); [s.sph((q,.05,.66),.022,M['kv_brs'],10) for q in(-.09,.09)]
    for q in(-1,1): sweep(s,spline([Vector(p) for p in((q*.012,-.015,.34),(q*.055,-.012,.44),(q*.082,.0,.55),(q*.085,.035,.655),(q*.082,.075,.655),(q*.10,.09,.58),(q*.135,.085,.50),(q*.12,.06,.455))],10),.0080,A,12); s.sph((q*.115,.056,.448),.020,M['kv_rub'],12,1.1)
    sweep(s,spline([Vector(p) for p in((0,-.015,.35),(0,-.018,.30),(.03,-.03,.20),(.13,-.05,.115),(.21,-.09,.16),(.20,-.13,.27),(.10,-.16,.30),(.02,-.175,.22),(-.045,-.18,.15))],14),.0135,K,16); s.sph((0,-.016,.345),.021,K,12)
    ax=Vector((-.15,-.95,.28)).normalized(); c=Vector((-.075,-.165,.115)); s.cyl(c,.078,.022,A,48,axis=ax); s.cyl(c+ax*.022,.080,.007,M['kv_blk'],48,axis=ax); s.cyl(c+ax*.029,.070,.002,M['kv_wht'],48,axis=ax); s.cyl(c-ax*.035,.036,.036,A,36,axis=ax); s.rod(c-ax*.015+Vector((.02,0,.05)),c-ax*.015+Vector((.03,.0,.04)),.012,A,10)
def job_helmet(b,s):
    """건축가: 안전모와 도면"""
    n=96; prof=[]; H=M['kv_helm']; V=[]; q=22; A=Matrix.Translation((0,.03,.250))@Matrix.Rotation(-.16,4,'X')
    for j in range(q+1):
        u=j/q*math.pi/2
        for i in range(n):
            a=i*TAU/n; x,y=S_(a)*.205,-C_(a)*.250; r=C_(u)**.82; z=.232*S_(u)**.92; k=math.exp(-(x*r/.030)**2)*.030*min(1,u*3)+sum(math.exp(-((x*r-e)/.014)**2)*.018*min(1,u*3)*(1 if u<1.35 else 0) for e in(-.085,.085)); l=math.sqrt((x*r)**2+(y*r)**2+z*z)+1e-6; V.append(tuple(A@Vector((x*r*(1+k/l),y*r*(1+k/l),z*(1+k/l)))))
    b.add(V,[(j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i) for j in range(q) for i in range(n)],H); W=[]
    for z0 in(.0,-.008):
        for g in(1.,1.10):
            for i in range(n): a=i*TAU/n; f=max(0,C_(a))**1.6; e=(g-1)*10; x,y=S_(a)*(.205+.020*e),-C_(a)*(.250+.022*e)-.085*f*e; W.append(tuple(A@Vector((x,y,z0-.016*e*f-.004*e))))
    b.add(W,[f for i in range(n) for k in((i+1)%n,) for f in((i,k,n+k,n+i),(2*n+k,2*n+i,3*n+i,3*n+k),(n+i,n+k,3*n+k,3*n+i))],H); s.lathe((0,0,0),[(.001,0),(.13,0),(.13,.02),(.045,.045),(.040,.20),(.10,.27),(.06,.32),(.001,.33)],M['kv_wal'],48)
    f=s.fr; s.fr=f@Matrix.Translation((-.10,-.215,.030))@Matrix.Rotation(-.50,4,'Z')@Matrix.Scale(.80,4); s.cyl((-.24,0,0),.032,.48,M['kv_blue'],32,axis=X_); s.cyl((-.243,0,0),.031,.002,M['kv_wht'],32,axis=X_); s.cyl((.241,0,0),.031,.002,M['kv_wht'],32,axis=X_); s.cyl((-.02,0,0),.0335,.03,M['kv_org'],32,axis=X_); s.fr=f
def delta(R):
    """갈림길: 바닥의 선 스무 줄이 넷으로 갈라져 유리장 밑으로 든다. 구슬이 길을 고르면 뒤따라 그 길이 밝아지고, 고른 직업의 유리장이 안에서 켜진다"""
    F=R.F; T=ACT[2]; LAM=[]; s=R.mb(); em_=lambda m:m.node_tree.nodes['Principled BSDF'].inputs['Emission Strength']
    mat('kv_leat','#1d1a18',.62); mat('kv_lens','#07080c',.03,coat=1); mat('kv_coat','#2b3f8f',.05,.4,coat=1); mat('kv_cloth','#f4f1ea',.92); mat('kv_tube','#a83c1e',.42,coat=.25); mat('kv_blue','#d9e2ea',.6); satin('kv_helm','#e9a81c',.30,.4); satin('kv_ballm','#ff5410',.24,.5); m=M['kv_cloth']; m.node_tree.nodes['Principled BSDF'].inputs['Sheen Weight'].default_value=.3
    flat=lambda P,z=.0245:[(p.x,p.y,z) for p in P]; lines=[]
    for i in range(4):
        for k in(-2,-1,1,2): lines.append(flat(branch(i,k*.024,.55,(i-1.5)*.10)))
    tube(R,lines,.0075,'kv_birch','kv_paths_f',False)          # 평소에는 바닥에 박은 자작나무 줄. 고른 길만 빛난다
    for i in range(4):
        u,D=CASE_[i]; c=sp_(u,D); an=math.atan2(KR.y,KR.x); X=F@L_(c.x,c.y,0,an)@Matrix.Scale(SC,4); b=MB(); q=MB(); g=MB(); gl=MB()      # 유리장 좌표: x=화면 오른쪽, y=안쪽, z=위
        b.prism([(.43*C_(a)*(abs(C_(a))**-.5 if abs(C_(a))>1e-6 else 1),.43*S_(a)*(abs(S_(a))**-.5 if abs(S_(a))>1e-6 else 1)) for a in np.linspace(0,TAU,96,endpoint=False)],.055,.40,M['kv_pbk']); q.prism([(.47*C_(a)*(abs(C_(a))**-.5 if abs(C_(a))>1e-6 else 1),.47*S_(a)*(abs(S_(a))**-.5 if abs(S_(a))>1e-6 else 1)) for a in np.linspace(0,TAU,96,endpoint=False)],.40,.445,M['kv_ply'],M['kv_birch']); b.cyl((0,0,.02),.36,.04,M['kv_matt'],56)
        zt=.445; q.lathe((0,0,zt),[(.375,0),(.405,0),(.405,.022),(.375,.022),(.375,0)],M['kv_brs'],88); q.lathe((0,0,zt),[(.001,0),(.355,0),(.355,.012),(.001,.012)],M['kv_felt'],72)
        g.lathe((0,0,zt+.02),[(.390,0),(.390,.30)]+[(max(.001,.390*C_(a)**.88),.60+.372*S_(a)**.88) for a in np.linspace(0,math.pi/2,30)],M['kv_dome'],144); q.sph((0,0,zt+1.012),.026,M['kv_brs'],14); q.cyl((0,0,zt+.985),.034,.010,M['kv_brs'],28)
        lm=mat(f'kv_case{i}','#ffd9a6',.4,emit=1.); gl.lathe((0,0,zt),[(.358,.004),(.372,.004),(.372,.016),(.358,.016),(.358,.004)],lm,88)
        bp=MB(Matrix.Translation((0,.205,0))@Matrix(((1,0,0,0),(0,0,-1,0),(0,1,0,0),(0,0,0,1)))); A=[(.292,zt+.03),(.292,zt+.55)]+[(.292*C_(a),zt+.55+.292*S_(a)) for a in np.linspace(0,math.pi,40)[1:-1]]+[(-.292,zt+.55),(-.292,zt+.03)]; pm=mat(f'kv_back{i}','#4a4037',.5,emit=1.); N_,pb=nt(pm); zz=N_.n('ShaderNodeSeparateXYZ',i0=N_.n('ShaderNodeTexCoord').outputs['Object']); hv=N_.math('ADD',N_.math('POWER',N_.math('ABSOLUTE',N_.math('MULTIPLY',zz.outputs[0],1.9)),2.),N_.math('POWER',N_.math('MULTIPLY',N_.math('SUBTRACT',zz.outputs[2],zt+.40),1.15),2.)); N_.t.links.new(N_.ramp(hv,[(0,'#ffbe7a'),(.22,'#e08a3e'),(.62,'#6e2c0e')]),pb.inputs['Emission Color']); bp.prism(A,0,.010,pm); o=bp.obj(f'kv_bp{i}',0); o.matrix_world=X; o['lg']='glow'; br_=MB(Matrix.Translation((0,.205,0))@Matrix(((1,0,0,0),(0,0,-1,0),(0,1,0,0),(0,0,0,1)))); sweep(br_,[(x,z,.004) for x,z in A],.009,M['kv_brs'],10); o=br_.obj(f'kv_bpr{i}',0,True); o.matrix_world=X; LAM.append((em_(pm),lambda t,i=i:.04+.72*chosen(i,t)))
        J=MB(); JS=MB(); fr=Matrix.Translation((0,0,zt+.012))@Matrix.Rotation((.38,.12,-.10,.80)[i],4,'Z')@Matrix.Scale((1.13,1.08,1.28,1.07)[i],4); J.fr=fr; JS.fr=fr; (job_camera,job_chef,job_steth,job_helmet)[i](J,JS)
        for o_,nm,bv,sm,lg in((b,'kv_cb',.012,True,0),(q,'kv_cq',0,True,0),(g,'kv_cg',0,True,0),(gl,'kv_cl',0,True,1),(J,'kv_cj',.006 if i==0 else 0,True,0),(JS,'kv_cjs',0,True,0)):
            if o_.v: o=o_.obj(f'{nm}{i}',bv,sm); o.matrix_world=X; lg and o.__setitem__('lg','glow')
        w=lambda x,y,z:tuple(L_(c.x,c.y,0,an)@Matrix.Scale(SC,4)@Vector((x,y,z))); sp=R.spot(w(-.25,-.55,2.75),w(0,0,.85),60,24,(1,.90,.76)); sf=R.spot(w(0,-.02,zt+.955),w(0,0,.4),18,115,(1,.84,.64)); up=R.glow(0,0,0,.5,.5,5,(1,.82,.60)); up.matrix_world=X@Matrix.Translation((0,0,zt+.03))@Matrix.Rotation(math.pi,4,'X')
        LAM+=[(em_(lm),lambda t,i=i:.5+7.5*chosen(i,t)),(sp.data,lambda t,i=i:46+110*chosen(i,t),'energy'),(sf.data,lambda t,i=i:3.+30*chosen(i,t),'energy'),(up.data,lambda t,i=i:.6+9*chosen(i,t),'energy')]
        # 받침 앞면의 구멍
        h=MB(); ax=Vector((0,-1,0)); hr=(BR+.016)/SC; hz_=(.0215+BR)/SC; h.cyl((0,-.4305,hz_),hr+.002,.004,M['kv_matt'],56,axis=ax); h.lathe((0,0,0),[(hr,0),(hr,.010),(hr+.014,.012),(hr+.018,.006),(hr+.018,0)],M['kv_brs'],64); k=len(h.v)-64*5; W=Matrix.Translation((0,-.4300,hz_))@Matrix.Rotation(math.pi/2,4,'X'); h.v[k:]=[tuple(W@Vector(v)) for v in h.v[k:]]; o=h.obj(f'kv_hole{i}',0,True); o.matrix_world=X
    # 고른 길: 구슬 뒤를 따라 밝아지는 굵은 선
    cam=Vector(LABS[2][1]); fw=(Vector(LABS[2][2])-cam).normalized(); TRK=[]
    for i,(ta,tb) in PICK.items():
        P=branch(i,0.,.40); D=np.cumsum([0]+[(b-a).length for a,b in zip(P,P[1:])]); L=D[-1]; at=lambda d,P=P,D=D:Vector([float(np.interp(d,D,[p[k] for p in P])) for k in range(3)]); rt=fw.cross(Vector((0,0,1))).normalized(); upv=rt.cross(fw); scp=lambda d:(lambda v:(v.dot(rt)/v.dot(fw)*1013,v.dot(upv)/v.dot(fw)*1013))(at(d)+Vector((0,0,BR))-cam); n=int((tb-ta)*120); c0=1.; d0=next(L*k/400 for k in range(400) if (at(L*k/400)-Vector((cam.x,cam.y,0))).dot(fw)>2.62); E=lambda u:min(1,(1-u)*(tb-ta)/.8+.5)
        U=np.linspace(d0,L,121); X_s=[scp(float(v)) for v in U]; arc=np.cumsum([0]+[math.hypot(b[0]-a[0],b[1]-a[1])+2.5*1013*float(U[1]-U[0])/z*(2.6/z)**.2 for a,b,v in zip(X_s,X_s[1:],U) for z in((at(float(v))-Vector((cam.x,cam.y,0))).dot(fw),)]); e=np.cumsum([0]+[E(k/n) for k in range(n)]); tab=[float(np.interp(v/e[-1]*arc[-1],arc,U)) for v in e]          # 화면에서 고르게 구르고, 구멍 앞에서 늦춘다
        tab=[d0+(L-d0)*(v-d0)/(tab[-1]-d0) for v in tab]; TRK.append((ta,tb,tab,at,L)); k=f'kv_way{i}'; m=mat(k,'#1a0d06',.4); N,p_=nt(m); u=N.n('ShaderNodeSeparateXYZ',i0=N.n('ShaderNodeUVMap').outputs[0]).outputs[0]; fr=N.n('ShaderNodeValue'); lv=N.n('ShaderNodeValue')
        on=N.math('MULTIPLY',N.n('ShaderNodeMapRange',{'interpolation_type':'SMOOTHSTEP'},Value=N.math('SUBTRACT',fr.outputs[0],u),From_Min=0.,From_Max=.05).outputs[0],lv.outputs[0]); p_.inputs['Emission Color'].default_value=hexc('#ffc88a'); N.t.links.new(N.math('ADD',.9,N.math('MULTIPLY',on,8.)),p_.inputs['Emission Strength']); I.tubes(F,[flat(P,.0255)],.0100,m,k)['lg']='glow'
        def front(t,ta=ta,tb=tb,tab=tab,L=L):
            x=I.lt(t,T); v=0.
            for y in(x-T,x,x+T):
                if ta<=y<=tb: v=max(v,float(np.interp(y,np.linspace(ta,tb,len(tab)),tab))/L-.03)
                elif tb<y<tb+5: v=1.2
            return v
        def level(t,i=i,ta=ta,tb=tb):
            x=I.lt(t,T); return max([I.smooth((y-ta-.2)/.8)*(1-I.smooth((y-tb-3.2)/2.0)) for y in(x-T,x,x+T)])
        LAM+=[(fr.outputs[0],front),(lv.outputs[0],level)]
    b=MB(); b.sph((0,0,0),BR,M['kv_ballm'],36); b.lathe((0,0,0),[(BR*C_(a)+.0006,BR*S_(a)) for a in np.linspace(-.10,.10,7)],M['kv_birch'],96); o=b.obj('kv_ball',0,True); o.matrix_world=F
    def ball(t):
        x=I.lt(t,T)
        for ta,tb,tab,at,L in TRK:
            for y in(x,x-T):
                if ta<=y<tb:
                    d=float(np.interp(y,np.linspace(ta,tb,len(tab)),tab)); p0=at(d); v=(at(min(L,d+.03))-at(max(0,d-.03))).normalized(); return Matrix.Translation((p0.x,p0.y,.0215+BR))@Matrix.Rotation(math.atan2(v.y,v.x),4,'Z')@Matrix.Rotation(d/BR,4,'Y')@Matrix.Rotation(.9,4,'X')
        return Matrix.Scale(1e-4,4)
    move(2,o,ball); c=R.mb(); c.b(37,37.02,1,1.02,-1.3,-1.29,M['kv_blk']); o=R.out(c,'kv_clock',0)
    def clock(t):
        for q in LAM: v=float(q[1](t)); setattr(q[0],q[2] if len(q)>2 else 'default_value',v)
        return Matrix.Identity(4)
    move(2,o,clock)
def room3(R):
    F=R.F; b=R.mb(); s=R.mb(); g=R.mb(); r=R_(14); rd=math.radians; n=110; END=R.END
    # 층층이 쌓은 합판 언덕(8단계: 바닥 + 7단). 한 단 = 합판 6겹, 겹마다 살짝 들쭉날쭉
    for k in range(NL):
        z=.02+k*DH
        for j in range(6):
            o=.012 if j%2 else 0; P=[]
            for i in range(n+1): a=math.pi/2+(math.pi/2)*i/n; x,y=pt(k,a); dx,dy=x-HX,y-HY; q=math.hypot(dx,dy); P.append((HX+dx*(1-o/q),HY+dy*(1-o/q)))
            in_=[(HX+(x-HX)*.0,HY+(y-HY)*.0) for x,y in P[:1]]; t=DH/6; b.prism(P+in_,z+j*t,z+(j+1)*t-.0004,M['kv_ply'],M['kv_birch'])
        A=[pt(k,math.pi/2+(math.pi/2)*i/n) for i in range(n+1)]          # 디딤판 밑 간접광
        for (x0,y0),(x1,y1) in zip(A,A[1:]): g.rod((x0,y0,z+.012),(x1,y1,z+.012),.006,M['kv_nose'],5)
    # 갈라지는 경력의 선: 바닥 → 단 → 벽 → 천장
    N=16; Yw=[10.1-9.0*(i+.5)/N for i in range(N)]; ez=lambda t:(lambda t:t*t*(3-2*t))(min(1,max(0,t))); paths=[]; ends=[]          # 유리장 네 개에서 다시 뻗어 언덕을 오르는 선
    XW=END-.125-.075
    for i in range(N):
        P=[]; pz=None
        u_,D_=CASE_[i//4]; q0=sp_(u_,D_)+KF*.47*SC+KR*((i%4-1.5)*.06)
        yy=lambda i,x:q0.y+(Yw[i]-q0.y)*ez((x-q0.x-.05)/(XW-q0.x)*1.25)
        for x in np.arange(q0.x,XW-.02,.05):
            y=yy(i,x); z=hz(x,y)+.007
            if pz is not None and abs(z-pz)>.02: P.append((x-.006,y,pz)); P.append((x-.006,y,z))
            P.append((x,y,z)); pz=z
        y0=yy(i,XW); z0=hz(XW-.05,y0); up=[1.35+r.random()*1.6,3.3][i%2]; y1=y0+r.uniform(-.55,.55); m=26
        for j in range(m+1): t=j/m; P.append((XW,y0+(y1-y0)*ez(t*1.4-.2),z0+(up-z0)*t))
        if i%2:                            # 천장을 타고 되돌아와 전구로 맺힘
            L=1.6+r.random()*6.8; y2=y1+r.uniform(-1.1,1.1); [P.append((XW-L*t,y1+(y2-y1)*ez(t),3.3)) for t in np.linspace(.03,1,30)]; dz=.25+r.random()*.75; P.append((XW-L,y2,3.3-dz)); ends.append((XW-L,y2,3.3-dz,r.uniform(.055,.12)))
        else: ends.append((XW,y1,up,0))
        k=next(j for j,p in enumerate(P) if p[0]>=XW-1e-6); Q=P[k:]        # 벽·천장 구간은 모서리를 둥글게
        for _ in range(3): Q=[Q[0]]+[tuple(a[w]*(1-t)+c[w]*t for w in range(3)) for a,c in zip(Q,Q[1:]) for t in(.25,.75)]+[Q[-1]]
        paths.append(P[:k]+Q)
    for i in range(6):                     # 동선 바닥을 따라가는 선: 걸어온 길이 벽으로 이어진다
        y0,y1=11.62+i*.045,11.9+6.6*(i+.5)/6; P=[(x,y0+(y1-y0)*ez((x-41.5-(i%4)*.5)/7.5),.0245) for x in np.arange(37.2,XW,.12)]; up=1.2+r.random()*2.0; y2=y1+r.uniform(-.4,.4); P+=[(XW,y1+(y2-y1)*ez(t),.03+(up-.03)*t) for t in np.linspace(0,1,24)]; paths.append(P); ends.append((XW,y2,up,0))
    tube(R,paths,.0058,'kv_path','kv_paths')
    for i,(x,y,z,q) in enumerate(ends):
        if q: g.sph((x,y,z-q),q,M['kv_opal'],14); s.cyl((x,y,z-.02),.022,.05,M['kv_blk'],16)
        else: ax=Vector((-1,0,0)); s.cyl((XW+.03,y,z),.125,.035,M['kv_ply'],48,axis=ax); s.cyl((XW-.005,y,z),.123,.003,M['kv_birch'],48,axis=ax); s.cyl((XW-.008,y,z),.045,.012,M['kv_ledo'],32,axis=ax); [g.rod((XW-.004,y+.085*C_(TAU*i/32),z+.085*S_(TAU*i/32)),(XW-.004,y+.085*C_(TAU*(i+1)/32),z+.085*S_(TAU*(i+1)/32)),.0045,M['kv_ledo'],5) for i in range(32)]
    for k,q in enumerate((1.06,1.24,1.42,1.60,1.78,1.96)):      # 천장의 등고 띠: 언덕의 물결이 위로 번진다
        A=[(HX+q*11.6*1.12*C_(a)*(1+.05*S_(a*5+k*.6)),HY+q*10.4*S_(a)*(1+.05*S_(a*7+k*.9))) for a in np.linspace(math.pi/2,math.pi,140)]
        for (x0,y0),(x1,y1) in zip(A,A[1:]):
            if min(x0,x1)<36.4 or max(y0,y1)>19.2: continue
            m_=((x0+x1)/2,(y0+y1)/2); L=math.hypot(x1-x0,y1-y0); an=math.atan2(y1-y0,x1-x0); b.box((*m_,3.19),(L*1.03,.024,.13),M['kv_birch'],an); g.box((*m_,3.122),(L*1.03,.010,.005),M['kv_nose'],an)
    # 역량 지도 벽: 검은 철판 + 옅은 이음선 + 자작 원판
    for y in np.arange(.5,19.1,1.34): b.b(END-.17,END-.122,y,min(y+1.33,YW-.42),.1,3.5,M['kv_blk'])
    nd=[]
    for _ in range(1500):
        y,z=r.uniform(.8,18.9),r.uniform(.5,3.35)
        if z<hz(XW-.05,y)+.12: continue
        if all(math.hypot(y-a,z-c)>.30 for a,c,_ in nd) and all(math.hypot(y-e[1],z-e[2])>.24 for e in ends if e[3]==0): nd.append((y,z,r.choice([.035,.05,.05,.075])))
    for i,(y,z,q) in enumerate(nd):
        s.cyl((END-.17,y,z),q,.03,M['kv_ply'],28,axis=Vector((-1,0,0))); s.cyl((END-.20,y,z),q-.001,.002,M['kv_birch' if i%7 else 'kv_brs'],28,axis=Vector((-1,0,0)))
        for a,c,_ in sorted(nd,key=lambda e:math.hypot(e[0]-y,e[1]-z))[1:4]: s.rod((END-.178,y,z),(END-.178,a,c),.0028,M['kv_stl'],5)
    R.glow(END-1.1,9,3.25,.1,17,150,(1,.92,.82)).matrix_world=R.F@Matrix.Translation((END-1.0,9.4,3.3))@Matrix.Rotation(-.55,4,'Y')
    # 단 위의 직업들: 작은 받침 + 물건 + 조명
    IT=[(3,112,'industrial_microscope',1.),(2,150,'decorative_book_set_01',.9),(3,140,'potted_plant_04',2.0),(4,122,'brass_blowtorch',1.4),(5,142,'ceramic_vase_03',1.0)]          # 뒤쪽 단에는 작은 물건 몇 개만
    for k,a,nm,sc in IT:
        a=rd(a); x0,y0=pt(k,a); x1,y1=pt(k+1,a); x,y=x0*.42+x1*.58,y0*.42+y1*.58; z=.02+(k+1)*DH; q=1.32 if k<3 else 1.12; b.box((x,y,z+.17),(.46*q,.46*q,.34),M['kv_blk'],a); b.box((x,y,z+.352),(.48*q,.48*q,.024),M['kv_ply'],a); g.box((x,y,z+.334),(.44*q,.44*q,.008),M['kv_ledo'],a); put(R,nm,x,y,z+.364,a+math.pi/2+r.uniform(-.3,.3),sc*1.2*q); s.lathe((x,y,z+.366),[(u*q,w*q) for u,w in((.225,0),(.225,.34),(.21,.42),(.165,.50),(.09,.545),(.001,.56))],M['kv_dome'],48); s.sph((x,y,z+.366+.574*q),.018*q,M['kv_brs'],8); R.spot((x-.5,y+.7,3.3),(x,y,z+.45),34,26,(1,.93,.84))
    delta(R)
    for k,a in((0,98),(0,127),(0,155),(1,116),(1,142),(1,167),(2,103),(2,131),(3,120),(3,147)):      # 방석
        a=rd(a); x0,y0=pt(k,a); x1,y1=pt(k+1,a); x,y=x0*.6+x1*.4,y0*.6+y1*.4; x2,y2=pt(k,a+.03); t=math.atan2(y2-y0,x2-x0); b.box((x,y,.02+(k+1)*DH+.035),(.92,.48,.07),M['kv_felt' if (k+int(a*9))%3 else 'kv_felto'],t)
    # 앞쪽: 진로 상담 탁자
    for x,y in((39.75,4.35),):
        s.cyl((x,y,.70),.78,.045,M['kv_ply'],72); s.cyl((x,y,.745),.777,.003,M['kv_matt'],72); s.lathe((x,y,.02),[(.36,0),(.36,.02),(.05,.05),(.045,.62),(.3,.68),(.001,.68)],M['kv_blk'],48); [put(R,'wooden_stool_01',x+1.12*C_(q),y+1.12*S_(q),.02,q,1.05) for q in(4.25,1.9,3.3,5.2)]; put(R,'classic_laptop',x-.15,y+.2,.748,2.2,.5); put(R,'office_notepads',x+.3,y-.25,.748,.6); put(R,'potted_plant_04',x+.2,y+.3,.748,0,1.1); lamp(R,x,y,2.05,30,.30)
    tree(R,38.2,1.7,1.35,1); tree(R,40.0,1.4,1.1,3)
    linear(R,36.6,51.8,11.6,2.92,60); linear(R,36.6,51.8,14.5,2.92,60); linear(R,37.2,51.6,17.4,3.0,60); 
    # 왼쪽: 서가와 쉼터
    yw=YW-.03; b.b(36.8,51.9,yw-.04,yw,.02,3.3,M['kv_birch'])
    for z in(.10,.58,1.06,1.54,2.02,2.50,2.98): b.b(36.8,51.9,yw-.38,yw-.04,z,z+.03,M['kv_ply']); g.b(37,51.7,yw-.06,yw-.05,z-.012,z,M['kv_ledw']) if .5<z<2.6 else 0
    for x in np.arange(36.8,52,1.255): b.b(x-.015,x+.015,yw-.38,yw-.04,.1,3.01,M['kv_blk'])
    CB=['#e9e4d8','#d8cbb2','#ff5a14','#2a2e33','#8c939b','#c9a878','#f3efe6']; [mat(f'kv_bk{i}',c,.7) for i,c in enumerate(CB)]
    for i,x in enumerate(np.arange(36.85,51.5,1.255)):
        for j,z in enumerate((.13,.61,1.09,1.57,2.05,2.53)):
            q=r.random()
            if q<.62:
                u=x+.03; lim=x+r.uniform(.6,1.2)
                while u<lim: w,h=r.uniform(.018,.045),r.uniform(.22,.34); b.b(u,u+w,yw-.30,yw-.08,z,z+h,M[f'kv_bk{r.choice([0,1,3,4,5,6,0,1,6,2])}']); u+=w+.002
            elif q<.78: put(R,r.choice(['ceramic_vase_01','ceramic_vase_03','potted_plant_04']),x+.6,yw-.2,z,r.random()*6,.95)
            elif q<.92: put(R,r.choice(['hand_plane_no4','metal_toolbox','brass_blowtorch','measuring_tape_01']),x+.6,yw-.2,z,r.uniform(-.3,.3),.95)
    lounge(R,41.0,16.6,2,'sofa_03','modern_arm_chair_01','modern_coffee_table_01'); lounge(R,47.2,16.6,3); tree(R,44.1,18.2,1.25,2); tree(R,50.6,17.6,1.3,5)
    R.out(b,'kv_r3',.002); R.out(s,'kv_r3s',0,True); R.out(g,'kv_r3g',0,glow=True)
ACT={0:10,1:12,2:12}                                 # 동작 한 바퀴(초)
LABS=[ # 연구실 멈춤: 이름, 카메라, 시선, 렌즈
 ('workshop',(2.3,13.0,1.62),(10.4,6.6,1.92),19),('xr',(20.4,12.9,1.62),(28.4,6.0,1.74),20),('career',(37.7,13.0,1.70),(46.8,6.3,1.62),19)]
def build(R):
    HERE['inv']=R.F.inverted(); stuff(); pbr('kv_felt','poly_wool_herringbone',.4,tint='#6d7379',bump=1.5); pbr('kv_felto','poly_wool_herringbone',.4,tint='#ff7a33',bump=1.5,val=1.3)
    shell(R,fl=('kv_conc','kv_dark','kv_warm'),ceil=('open','open','open'),door='kv_blk'); room1(R); room2(R); room3(R)
    # 바탕빛: 하늘빛에 묶은 낮 전용(env_day/dawn) + 늘 켜진 약한 실내등. 밤에는 전시 조명만 남아 극적으로 보인다
    for x0,w0,dn,up,day in((.6,16.8,240,120,1.),(18.7,16.8,200,150,.62),(36.6,15.4,240,140,1.05)):
        for y,w,q in((6.2,9.5,1.),(16.6,5,.5)):
            for j,(lg,k,c) in enumerate((('int',1.,(1,.96,.91)),('env_day',day*2.9,(1,.98,.95)),('env_dawn',day*1.7,(1,.93,.85)),('env_dusk',day*.45,(1,.78,.66)))):      # 큰 면광원이 같은 높이에 겹치면 하나만 빛나므로 4cm 씩 띄운다
                for e,z,f in((dn*q*k,2.62 if x0<1 and w>9 else 3.0,0),(up*q*k,2.0,1)):
                    o=R.light(x0+w0/2,y,z-.04*j,w0,w,e,c); o['lg']=lg
                    if f: o.matrix_world=o.matrix_world@Matrix.Rotation(math.pi,4,'X')
