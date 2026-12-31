"""한국청소년정책연구원(NYPI) 7층: 통계·패널(같은 아이의 키 눈금) / 활동·역량(활동 실험실) / 보호·복지(틈을 덮는 우산). 배치와 사물은 창작
색 규칙: 코발트 → 보라 → 산호 → 노랑으로 이어지는 하나의 띠(grad). 바탕은 색 조각 테라초, 검은 노출천장, 참나무"""
from real import *
TN=ROOT+'/data/tex/nypi_'
STOPS=[(0,'#1733d6'),(.3,'#5a2fd0'),(.52,'#d8326f'),(.7,'#ff5540'),(.86,'#ff9a2e'),(1,'#ffc928')]
V3=lambda *a:Vector(a)
def ghex(t,dark=1.):
    """띠 위의 색(선형광 보간) → 헥스"""
    t=min(max(t,0),1); P=[p for p,_ in STOPS]; C=[hexc(c) for _,c in STOPS]; v=[float(np.interp(t,P,[c[i] for c in C]))*dark for i in range(3)]
    return '#'+''.join(f'{int(round(255*(12.92*x if x<.0031308 else 1.055*x**(1/2.4)-.055))):02x}' for x in v)
def lac(t,n=32): i=round(min(max(t,0),1)*n); return mat(f'nypi_lac{i}',ghex(i/n,.8),.22,coat=.5)          # 도장
def felt(t,n=32): i=round(min(max(t,0),1)*n); m=mat(f'nypi_felt{i}',ghex(i/n,.72),.92); c=hexc(ghex(i/n,.72)); L=.3*c[0]+.55*c[1]+.15*c[2]; m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(*[a*.86+L*.14+.012 for a in c[:3]],1); return m                  # 흡음 펠트
def neon(t,e=6.,n=16): i=round(min(max(t,0),1)*n); return mat(f'nypi_neon{i}_{e:g}',ghex(i/n),.4,emit=e)
def boucle(k,col):
    """부클레 직물: 몽글몽글한 실 고리(절차적 범프) + 잔 색 얼룩"""
    if k in M: return M[k]
    m=mat(k,col,.95); N,p=nt(m); v=N.n('ShaderNodeTexCoord').outputs['Object']; w=N.n('ShaderNodeVectorMath',{'operation':'ADD'},i0=v,i1=N.n('ShaderNodeVectorMath',{'operation':'MULTIPLY_ADD'},i0=N.n('ShaderNodeTexNoise',Vector=v,Scale=60.,Detail=2.).outputs[1],i1=(.012,)*3,i2=(-.006,)*3).outputs[0]).outputs[0]
    d=N.n('ShaderNodeTexVoronoi',{'feature':'SMOOTH_F1'},Vector=w,Scale=120.,Smoothness=.6).outputs[0]; h=N.math('SUBTRACT',1,N.math('MULTIPLY',d,1.5)); n2=N.noise(v,14,3); c=hexc(col); lo,hi=tuple(q*.42 for q in c[:3])+(1,),tuple(min(1,q*1.22+.015) for q in c[:3])+(1,)
    f=N.math('ADD',N.math('MULTIPLY',h,.75),N.math('MULTIPLY',n2,.32)); N.t.links.new(N.mix(N.math('MINIMUM',N.math('MAXIMUM',f,0),1),lo,hi),p.inputs['Base Color']); N.t.links.new(N.n('ShaderNodeBump',Strength=.9,Distance=.006,Height=h).outputs[0],p.inputs['Normal'])
    p.inputs['Sheen Weight'].default_value=.35; p.inputs['Sheen Roughness'].default_value=.5; return m
def wool(t,n=10): i=round(min(max(t,0),1)*n); return boucle(f'nypi_wool{i}',ghex(i/n,.78))
def cream(): return boucle('nypi_cream','#e6dccb')
def velvet(name,col):
    if name in M: return M[name]
    m=mat(name,col,.85); p=m.node_tree.nodes['Principled BSDF']; p.inputs['Sheen Weight'].default_value=.7; p.inputs['Sheen Roughness'].default_value=.35; c=hexc(col); p.inputs['Sheen Tint'].default_value=(min(1,c[0]*2+.15),min(1,c[1]*2+.15),min(1,c[2]*2+.15),1); return m
def terr(name,img,scale=2.0,rough=.2):
    m=mat(name,'#ffffff',rough); N,p=nt(m); v=N.n('ShaderNodeTexCoord').outputs['Object']; t=N.n('ShaderNodeTexImage',{'projection':'BOX','projection_blend':.1},Vector=N.n('ShaderNodeMapping',Vector=v,Scale=(1/scale,)*3).outputs[0]); t.image=bpy.data.images.load(TN+img+'.jpg',check_existing=True)
    N.t.links.new(t.outputs[0],p.inputs['Base Color']); N.t.links.new(N.math('ADD',rough-.05,N.math('MULTIPLY',N.noise(v,2.2,5),.16)),p.inputs['Roughness'])
def own_mats():
    terr('nypi_terrD','terrD',rough=.16); terr('nypi_terrL','terrL',rough=.24); terr('nypi_terrP','terrP',rough=.24); terr('nypi_terrW','terrL',2.6,.20)
    mat('nypi_gloss','#0a1030',.07,coat=1); mat('nypi_black','#101216',.45); mat('nypi_white','#f3f0ea',.3,coat=.3); mat('nypi_chrome','#dfe3e8',.1,1); mat('nypi_brass','#d9a441',.22,1); mat('nypi_rub','#15171b',.85)
    mat('nypi_warm','#ffdcae',.5,emit=7); mat('nypi_soft','#fff4e6',.6,emit=3.2); mat('nypi_tally','#ff1e12',.4,emit=8); mat('nypi_key','#30343f',.42); mat('nypi_keyw','#dfe8ff',.5,emit=1.3); mat('nypi_lens','#05060a',.03,coat=1); mat('nypi_green','#12a14a',.9); mat('nypi_vinyl','#23262f',.45,coat=.15); mat('nypi_navy','#0e1433',.5); mat('nypi_cloud','#fbf6f0',.75); mat('nypi_sky','#c4c9de',.9); mat('nypi_blush','#e9e4da',.88); mat('nypi_paper','#f6efe6',.8)
    velvet('nypi_vcob','#142a9c'); velvet('nypi_vcor','#e2503f'); velvet('nypi_vyel','#e8a91c'); velvet('nypi_vcre','#eadfce'); velvet('nypi_vblu','#e9a893')
    # 비치는 커튼
    m=mat('nypi_sheer','#ffffff',.9); N,p=nt(m); o=[n for n in m.node_tree.nodes if n.type=='OUTPUT_MATERIAL'][0]; a=N.n('ShaderNodeAddShader',i0=N.n('ShaderNodeBsdfTranslucent',Color=(.55,.53,.5,1)).outputs[0],i1=N.n('ShaderNodeBsdfDiffuse',Color=(.36,.35,.34,1)).outputs[0]); x=N.n('ShaderNodeMixShader',i0=.62,i1=N.n('ShaderNodeBsdfTransparent').outputs[0],i2=a.outputs[0]); N.t.links.new(x.outputs[0],o.inputs[0])
    # 고리: 각도에 따라 색이 한 바퀴 돈다
    for k,e in(('nypi_ring',0),('nypi_ringL',4.5)):
        m=mat(k,'#ffffff',.2,coat=.6); N,p=nt(m); q=N.n('ShaderNodeSeparateXYZ',i0=N.n('ShaderNodeTexCoord').outputs['Object']); an=N.math('ADD',N.math('DIVIDE',N.math('ARCTAN2',q.outputs[1],q.outputs[0]),2*math.pi),.5)
        f=N.math('PINGPONG',N.math('MULTIPLY',an,2),1); c=N.ramp(f,[(p_,c_) for p_,c_ in STOPS])
        if e: N.t.links.new(c,p.inputs['Emission Color']); p.inputs['Emission Strength'].default_value=e; p.inputs['Base Color'].default_value=(0,0,0,1)
        else: N.t.links.new(N.n('ShaderNodeHueSaturation',Value=.8,Color=c).outputs[0],p.inputs['Base Color'])
    # 해: 아래 산호, 위 노랑
    m=mat('nypi_sun','#000000',.6); N,p=nt(m); z=N.n('ShaderNodeSeparateXYZ',i0=N.n('ShaderNodeTexCoord').outputs['Object']).outputs[2]; N.t.links.new(N.ramp(N.math('ADD',N.math('MULTIPLY',z,.38),.5),[(0,'#e0356a'),(.3,'#ff5a40'),(.65,'#ff9a35'),(1,'#ffd25a')]),p.inputs['Emission Color']); p.inputs['Emission Strength'].default_value=1.15
    # 클라이밍 벽: 모래 섞인 도장
    for k,c in(('nypi_wallA','#2c3868'),('nypi_wallB','#26305a'),('nypi_wallC','#374476'),('nypi_wallY','#c9973a'),('nypi_wallR','#c25a48')):
        m=mat(k,c,.8); N,p=nt(m); v=N.n('ShaderNodeTexCoord').outputs['Object']; q=N.math('MULTIPLY',N.math('POWER',N.noise(v,2.6,8,.72),3.2),1.5); N.t.links.new(N.mix(N.math('MINIMUM',q,.75),hexc(c),tuple(.35*a+.42 for a in hexc(c)[:3])+(1,)),p.inputs['Base Color']); N.t.links.new(N.n('ShaderNodeBump',Strength=.35,Distance=.004,Height=N.noise(v,160,3)).outputs[0],p.inputs['Normal'])
# ---------- 형태 도구 ----------
def loft(b,rings,ms,close=False):
    """점 고리들을 이어 면을 만든다. ms: 재질 하나 또는 (고리 안 구간별) 목록"""
    n=len(rings[0]); vs=[p for r in rings for p in r]; k=len(rings); mm=ms if isinstance(ms,list) else [ms]*n
    for m in dict.fromkeys(mm): b.add(vs,[(i*n+j,i*n+(j+1)%n,((i+1)%k)*n+(j+1)%n,((i+1)%k)*n+j) for i in range(k if close else k-1) for j in range(n) if mm[j] is m],m)
def tube(b,path,r,m,n=10,close=False):
    L=len(path); P=[Vector(p) for p in path]; R=[]; up=None
    for i,c in enumerate(P):
        d=(P[(i+1)%L]-P[i-1]) if close or 0<i<L-1 else (P[1]-P[0] if i==0 else P[-1]-P[-2]); d.normalize()
        if up is None: up=d.cross(V3(0,0,1)) if abs(d.z)<.95 else d.cross(V3(0,1,0))
        up=(up-d*up.dot(d)).normalized(); w=d.cross(up); R.append([c+(up*math.cos(q*2*math.pi/n)+w*math.sin(q*2*math.pi/n))*r for q in range(n)])
    loft(b,R,m,close)
    if not close: b.add(R[0]+R[-1],[tuple(range(n)),tuple(range(2*n-1,n-1,-1))],m)
def sector(b,c,r0,r1,a0,a1,z0,z1,m,n=24):
    A=[a0+(a1-a0)*i/n for i in range(n+1)]; R=[[(c[0]+r*math.cos(a),c[1]+r*math.sin(a),z) for r,z in((r0,z0),(r1,z0),(r1,z1),(r0,z1))] for a in A]; loft(b,R,m); b.add(R[0]+R[-1],[(0,1,2,3),(7,6,5,4)],m)
def arch(c,w,h,r,n=14):
    """바닥에서 시작하는 둥근 모서리 문 모양: (y,z,바깥방향y,바깥방향z)"""
    P=[(c-w,0,-1,0),(c-w,(h-r)*.5,-1,0)]+[(c-w+r-r*math.cos(a),h-r+r*math.sin(a),-math.cos(a),math.sin(a)) for a in np.linspace(0,math.pi/2,n)]+[(c+w-r+r*math.sin(a),h-r+r*math.cos(a),math.sin(a),math.cos(a)) for a in np.linspace(0,math.pi/2,n)]+[(c+w,(h-r)*.5,1,0),(c+w,0,1,0)]; return P
def wash(R,p,t,w,h,e,col=(1,.93,.84),lg='glow'):
    """겨냥하는 면광원"""
    o=R.light(0,0,0,w,h,e,col); o.matrix_world=R.F@(Matrix.Translation(p)@(Vector(t)-Vector(p)).to_track_quat('-Z','Y').to_matrix().to_4x4()); o['lg']=lg; return o
CL=lambda t:tuple(hexc(ghex(t))[:3])
def drape(b,x0,x1,y,z0,z1,m,amp=.055,wl=.17,seed=0):
    """주름 커튼"""
    r=R_(seed); n=int((x1-x0)/.014); ph=0; A=[];B=[]
    for i in range(n+1): x=x0+(x1-x0)*i/n; ph+=(x1-x0)/n*2*math.pi/(wl*(1+.25*math.sin(x*2.1+seed))); a=amp*(.75+.25*math.sin(x*1.3+seed*2)); A.append((x,y+a*.7*math.sin(ph),z1)); B.append((x+.012*math.sin(ph*.5),y+a*1.15*math.sin(ph+.12),z0))
    mid=[((p[0]+q[0])/2,(p[1]+q[1])/2,(z0+z1)/2) for p,q in zip(A,B)]; k=n+1; b.add(A+mid+B,[(j*k+i,j*k+i+1,(j+1)*k+i+1,(j+1)*k+i) for j in(0,1) for i in range(n)],m); b.b(x0,x1,y-.02,y+.02,z1,z1+.03,M['nypi_black'])
def blob(b,c,rx,ry,z,m,seed=0,rot=0,n=72,h=.005):
    r=R_(seed); q=[(r.uniform(.03,.11),r.random()*6.28) for _ in range(3)]; P=[]
    for i in range(n): a=i*2*math.pi/n; s=1+sum(k*math.sin((j+2)*a+p) for j,(k,p) in enumerate(q)); u,v=rx*s*math.cos(a),ry*s*math.sin(a); P.append((c[0]+u*math.cos(rot)-v*math.sin(rot),c[1]+u*math.sin(rot)+v*math.cos(rot)))
    b.prism(P,z,z+h,m); return P
def shellseat(dims,phi0,tilt,mo,mi,tuft=14,n=112,th=.085,k=26,am=.022):
    """한쪽이 열린 달걀 껍데기(앞 +y). 바깥은 도장, 안은 세로 골이 있는 벨벳"""
    a,b_,c=dims; ax=Matrix.Rotation(tilt,3,'X'); g=MB(); R=[]; ms=[]
    P=lambda ph,th_,s:ax@V3(math.sin(ph)*math.cos(th_),math.cos(ph),math.sin(ph)*math.sin(th_))*s
    prof=[(math.pi-1e-3-(math.pi-phi0)*i/k,1.,mo) for i in range(k+1)]+[(phi0-.035*math.sin(q),1-th/2+th/2*math.cos(q),mo if q<1.2 else mi) for q in np.linspace(.4,2.8,6)]+[(phi0+(math.pi-1e-3-phi0)*i/k,1-th,mi) for i in range(k+1)]
    for ph,s,m in prof:
        ring=[]
        for i in range(n):
            t=i*2*math.pi/n; f=s
            if m is mi and s<=1-th+1e-6: u=min(1,(ph-phi0)/.18)*min(1,(math.pi-ph)/.5); f=s-am*u*(abs(math.sin(t*tuft/2))**.6)
            p=P(ph,t,f); ring.append((p.x*a,p.y*b_,p.z*c))
        R.append(ring); ms.append(m)
    N=len(R); vs=[p for r in R for p in r]
    for m in(mo,mi): g.add(vs,[(i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j) for i in range(N-1) for j in range(n) if ms[i+1] is m],m)
    return g
def pillow(R,x,y,z,rot,m,s=.44,tl=1.15):
    """방석형 쿠션(기대 세움). m: 재질"""
    k='nypi_pil_'+m.name
    if k not in COL:
        g=MB(); n=22; U=np.linspace(-1,1,n+1); f=lambda u:.5*(np.sign(u)*(abs(u)**.92)); v=[]; h=lambda a,b_:.15*((1-abs(a)**3.2)*(1-abs(b_)**3.2))**.55
        for sg in(1,-1):
            for a in U:
                for b_ in U: pin=1-.07*(1-abs(a))*abs(b_)**3; pj=1-.07*(1-abs(b_))*abs(a)**3; v.append((f(a)*pj,f(b_)*pin,sg*(h(a,b_)+.002)))
        q=n+1; o_=q*q; g.add(v,[(i*q+j,(i+1)*q+j,(i+1)*q+j+1,i*q+j+1) for i in range(n) for j in range(n)]+[(o_+i*q+j,o_+i*q+j+1,o_+(i+1)*q+j+1,o_+(i+1)*q+j) for i in range(n) for j in range(n)],m); e=[v[i*q] for i in range(n)]+[v[n*q+j] for j in range(n)]+[v[(n-i)*q+n] for i in range(n)]+[v[n-j] for j in range(n)]; tube(g,[(a,b_,0) for a,b_,_ in e],.009,m,6,True)
        o=g.obj('p_'+k,0,True); c=bpy.data.collections.new('A_'+k); bpy.context.scene.collection.objects.unlink(o); c.objects.link(o); COL[k]=c
    o=bpy.data.objects.new('i_'+k,None); o.instance_type='COLLECTION'; o.instance_collection=COL[k]; bpy.context.scene.collection.objects.link(o); o.matrix_world=R.F@TR(x,y,z+s*.5*math.sin(tl)+.02,rot)@Matrix.Rotation(tl,4,'X')@Matrix.Scale(s,4)
def pick(name,tag,test):
    """여러 변형이 한 줄로 들어 있는 모델에서 원하는 것만 골라 원점으로 모은다 → place(...,only=tag)"""
    if name+tag not in COL:
        S=[o for o in asset(name).objects if o.type=='MESH' and test(o.name)]; c=bpy.data.collections.new('A_'+name+tag); n=len(S); cx=sum(o.location.x for o in S)/n; cy=sum(o.location.y for o in S)/n
        for o in S: q=o.copy(); q.location=(o.location.x-cx,o.location.y-cy,o.location.z); c.objects.link(q)
        COL[name+tag]=c
    return tag
def books(R,x,y,z,rot,n=11,s=.8,k=17): place('decorative_book_set_01',R.F,x,y,z,rot,s,only=pick('decorative_book_set_01',f'#{k}_{n}',lambda q:k<=int(''.join(c for c in q.split('cover')[-1] if c.isdigit()) or 0)<k+n))
def trough(R,x0,x1,y,seed,m,h=.46,d=.44):
    """긴 화분: 잎이 넓은 식물을 촘촘히"""
    b=R.mb(); b.b(x0,x1,y-d/2,y+d/2,.02,h,m); b.b(x0+.03,x1-.03,y-d/2+.03,y+d/2-.03,h-.03,h+.002,M['trunk']); R.out(b,'nypi_tr',.02); r=R_(seed)
    for x in np.arange(x0+.2,x1-.1,.25):
        k,v=r.choice([('calathea_orbifolia_01','_a'),('calathea_orbifolia_01','_c'),('anthurium_botany_01','_a'),('anthurium_botany_01','_c')]); place(k,R.F,x,y+r.uniform(-.06,.06),h-.02,r.random()*6.28,r.uniform(.8,1.15),only=pick(k,'#'+v,lambda q,v=v:q.endswith(v)))
def tree(R,x,y,s,rot,m,v='_d'):
    """나무 + 골이 있는 도장 화분"""
    b=R.mb(); n=72; Q=[[(x+q*(1+.022*abs(math.sin(i*math.pi/6)))*math.cos(i*2*math.pi/n),y+q*(1+.022*abs(math.sin(i*math.pi/6)))*math.sin(i*2*math.pi/n),z) for i in range(n)] for q,z in((.001,.02),(.20,.02),(.235,.05),(.30,.50),(.302,.52),(.28,.52),(.27,.45),(.001,.45))]; loft(b,Q,m); b.cyl((x,y,.44),.27,.02,M['trunk'],32); R.out(b,'nypi_pot',0,True); place('pachira_aquatica_01',R.F,x,y,.45,rot,s,only=pick('pachira_aquatica_01','#'+v,lambda q:q.endswith(v)))
def put_obj(R,g,name,T,bevel=0,smooth=True,glow=False):
    o=g.obj(name,bevel,smooth); o.matrix_world=R.F@T
    if glow: o['lg']='glow'
    return o
TR=lambda x,y,z=0,rot=0:Matrix.Translation((x,y,z))@Matrix.Rotation(rot,4,'Z')
def tulip(R,x,y,rot,mo,mi,z=.02,s=1.):
    """회전 의자: 껍데기 + 나팔 받침"""
    k='nypi_tulip_'+mo.name+mi.name
    if k not in COL:
        g=shellseat((.40,.37,.43),1.32,.62,mo,mi,12,84); g.v=[(a,b,c+.72) for a,b,c in g.v]; g.lathe((0,.05,.44),[(.001,.10),(.2,.10),(.27,.075),(.285,.04),(.26,.0),(.001,-.01)],mi,40); g.lathe((0,0,0),[(.001,0),(.27,0),(.275,.012),(.2,.022),(.06,.05),(.032,.12),(.03,.32),(.001,.33)],M['nypi_chrome'],48); o=g.obj('p_'+k,0,True); c=bpy.data.collections.new('A_'+k); bpy.context.scene.collection.objects.unlink(o); c.objects.link(o); COL[k]=c
    o=bpy.data.objects.new('i_'+k,None); o.instance_type='COLLECTION'; o.instance_collection=COL[k]; bpy.context.scene.collection.objects.link(o); o.matrix_world=R.F@TR(x,y,z,rot)@Matrix.Scale(s,4); return o
def fixture(R,p,t):
    """천장에 매단 스튜디오 조명(집광등): 빛은 spot 이 따로 낸다"""
    def g(b):
        b.lathe((0,0,-.02),[(.001,.24),(.07,.24),(.095,.2),(.1,.0),(.108,-.0),(.108,-.03),(.092,-.03),(.09,.0)],M['nypi_black'],28); b.cyl((0,0,-.03),.088,.006,M['nypi_soft'],28)
        for i in range(4): a=i*math.pi/2; b.box((.135*math.cos(a),.135*math.sin(a),-.085),(.012,.17,.13) if i%2==0 else (.17,.012,.13),M['nypi_black'],0,(.38*(-1 if i==0 else 1 if i==2 else 0) or .0,'Y') if i%2==0 else (.38*(1 if i==1 else -1),'X'))
        b.box((.125,0,.12),(.014,.03,.3),M['nypi_black']); b.box((-.125,0,.12),(.014,.03,.3),M['nypi_black']); b.box((0,0,.27),(.264,.03,.014),M['nypi_black'])
    o=inst(R,'nypi_fix',g,0,0); COL['nypi_fix'].objects[0]['lg']='glow'; o.matrix_world=R.F@(Matrix.Translation(p)@(Vector(t)-Vector(p)).to_track_quat('-Z','Y').to_matrix().to_4x4())
def bcam(R,x,y,rot,h=1.32,tilt=0.,img=True):
    """방송 카메라 + 바퀴 받침(렌즈 +y)"""
    b=R.mb(); s=R.mb(); K,A,C=M['nypi_black'],M['r_alu'],M['nypi_chrome']; T=TR(x,y,.02,rot); g=MB(); q=MB()
    for i in range(3): a=i*2.094+.52; c_,s_=math.cos(a),math.sin(a); q.rod((0,0,.13),(.36*c_,.36*s_,.1),.035,K,14); q.cyl((.38*c_,.38*s_,.05),.075,.07,K,24); q.cyl((.38*c_-.02*s_,.38*s_+.02*c_,.045),.045,.03,M['nypi_rub'],20,axis=V3(-s_,c_,0))
    q.lathe((0,0,.08),[(.001,0),(.17,0),(.18,.02),(.17,.09),(.11,.12),(.105,.6),(.08,.61),(.078,h-.42),(.001,h-.42)],K,36); q.lathe((0,0,.9),[(.235,-.012),(.25,0),(.235,.012),(.222,0),(.235,-.012)],K,56); [q.rod((0,0,.88),(.235*math.cos(i*2.094),.235*math.sin(i*2.094),.9),.009,C,8) for i in range(3)]
    H=h-.3; g.box((0,0,H),(.17,.2,.13),K); g.cyl((-.11,0,H),.07,.22,A,28,axis=V3(1,0,0)); g.box((0,.02,H+.1),(.13,.34,.035),A)
    Z=H+.235; g.box((0,-.05,Z),(.135,.46,.2),K); g.box((.071,-.09,Z),(.008,.3,.13),M['nypi_navy']); g.box((-.071,-.09,Z),(.008,.3,.13),M['nypi_navy']); g.cyl((0,.18,Z),.078,.13,K,32,axis=V3(0,1,0)); g.cyl((0,.31,Z),.088,.16,K,32,.1,axis=V3(0,1,0)); [g.cyl((0,.2+i*.035,Z),.083,.014,M['nypi_rub'],32,axis=V3(0,1,0)) for i in range(3)]; g.cyl((0,.462,Z),.088,.012,M['nypi_lens'],32,axis=V3(0,1,0))
    for sx,sz,w,d in((0,.118,.25,.006),(0,-.118,.25,.006),(.125,0,.006,.236),(-.125,0,.006,.236)): g.box((sx,.52,Z+sz),(w,.13,d),K)
    g.box((0,-.06,Z+.17),(.03,.28,.028),K); [g.box((0,a,Z+.13),(.03,.028,.08),K) for a in(-.18,.07)]; g.box((.0,-.2,Z+.27),(.27,.045,.17),K); g.box((0,.14,Z+.115),(.05,.05,.03),M['nypi_tally'])
    for sd in(-1,1): g.rod((sd*.09,-.05,H+.06),(sd*.2,-.62,H-.1),.011,C,10); g.rod((sd*.2,-.62,H-.1),(sd*.21,-.75,H-.13),.018,M['nypi_rub'],12)
    g.box((.0,-.34,Z),(.12,.12,.17),K); q.v+=[]; put_obj(R,q,'nypi_ped',T,.002); X_=T@Matrix.Translation((0,0,H))@Matrix.Rotation(tilt,4,'X')@Matrix.Translation((0,0,-H)); put_obj(R,g,'nypi_cam',X_,.004,glow=True)
    if img: I.scr(R.F@X_,(0,-.2,Z+.27),.24,.14,'nypi_multi',math.pi,0,e=1.,frame_=False)
def softbox(R,x,y,z,t,r=.55,e=40,col=(1,.95,.88)):
    p=V3(x,y,z); d=(Vector(t)-p).normalized(); Q=Matrix.Translation(p)@d.to_track_quat('-Z','Y').to_matrix().to_4x4(); g=MB(); g.lathe((0,0,0),[(.07,.42),(.09,.36),(r,.03),(r+.012,-.03),(r-.02,-.03),(r-.02,.0)],M['nypi_black'],8); g.cyl((0,0,-.012),r-.02,.006,M['nypi_soft'],8); g.cyl((0,0,.36),.075,.24,M['nypi_black'],24); [g.rod((.08*math.cos(a),.08*math.sin(a),.38),(r*math.cos(a),r*math.sin(a),.02),.006,M['nypi_chrome'],6) for a in np.arange(8)*math.pi/4]; put_obj(R,g,'nypi_sb',Q,.002,False,True)
    b=p-d*.42; s=R.mb(); s.rod((b.x,b.y,.55),(b.x,b.y,b.z),.014,M['nypi_black'],12); s.rod((b.x,b.y,.1),(b.x,b.y,.8),.02,M['nypi_black'],12); [s.rod((b.x,b.y,.62),(b.x+.45*math.cos(a),b.y+.45*math.sin(a),.03),.011,M['nypi_black'],8) for a in(.4,2.5,4.6)]; R.out(s,'nypi_sbs',0,True); wash(R,p+d*.05,t,r*1.5,r*1.5,e,col)
HERE={}
def move(i,o,fn):
    """i 번 방의 동작. 다른 연구실 카메라로 볼 때(문 너머로 보일 때)는 첫 자세로 멈춰 있어, 바퀴 길이가 달라도 반복 영상이 이어진다"""
    def g(t):
        p=HERE['inv']@bpy.context.scene.camera.location if bpy.context.scene.camera else None; j=next((j for j,L in enumerate(LABS) if p and (p-Vector(L[1])).length<.05),i); return fn(t if j==i else I.T0)
    I.anim(o,'fn',g)
# ---------- 1. 통계·패널연구본부: 같은 아이를 해마다 다시 만난다 ----------
# 동작(12초): 문 앞에서 떠난 빛의 아이가 걸으며 자란다. 해마다의 모습(아크릴 다섯 장)을 지날 때마다 그 장이 켜지고, 머리 높이의 선을 따라 빛이 문틀로 건너가 키 눈금 하나를 남긴다
PA=V3(9.86,10.30,0); PU=V3(-.806,-.592,0).normalized(); PN=V3(PU.y,-PU.x,0); PZ=.16; PH0=9.30          # 줄의 시작, 줄 방향, 보는 쪽, 단 높이, 정지 화면의 이야기 시각
LANE=.34; SHEET=-.16; CASE=.44; CW=.20                                                                   # 걷는 길, 아크릴이 선 자리, 문틀 안쪽 반너비, 문틀 너비
KID=[(0.,.50,.350,.107,.73,.42),(1.2,.525,.362,.108,.75,.46),(2.2,.62,.395,.110,.80,.52),(3.25,.72,.430,.112,.86,.56),(4.3,.815,.470,.114,.93,.58),(5.4,.885,.510,.115,1.,.53),(6.3,.89,.512,.115,1.,.51)]      # 자리, 다리, 몸통, 머리, 너비, 팔 흔들림
KW=(0.,5.72); KT=(.30,10.40); KT5=(.06,.33,.56,.76,.98)
row=lambda s,n=0.,z=0.:PA+PU*s+PN*n+V3(0,0,z)
ROW=Matrix((( PU.x,-PN.x,0,0),(PU.y,-PN.y,0,0),(0,0,1,0),(0,0,0,1)))                                    # 줄 좌표(x=줄 방향, y=보는 쪽의 반대) → 방 좌표
rmp=lambda x,a,b:I.smooth((x-a)/(b-a))
def kid(s):
    for p,q in zip(KID,KID[1:]):
        if s<=q[0]: u=max(0,(s-p[0])/(q[0]-p[0])); return tuple(i+(j-i)*u for i,j in zip(p[1:],q[1:]))
    return KID[-1][1:]
KS=[]; KP=[]
def gait(x):
    """시각 → (몸의 자리, 디딘 발 번호, 걸음 안의 진행 0..1). 다리가 길어질수록 보폭이 커지고 빨라진다"""
    if not KS:
        L=[KW[0]]
        while L[-1]<KW[1]: L.append(L[-1]+kid(L[-1])[0]*.68)
        c=(KW[1]-KW[0])/(L[-2]-KW[0]); KS[:]=[KW[0]]+[KW[0]+(q-KW[0])*c for q in L[:-1]]+[KW[1]]; S=np.linspace(*KW,400); v=np.array([kid(q)[0]**.12 for q in S]); t=np.concatenate([[0],np.cumsum((S[1]-S[0])/((v[1:]+v[:-1])/2))]); KP[:]=[t/t[-1],S]
    f=KS; e=1.1; a,b=KT; G=lambda y:0. if y<=0 else e*(lambda q:q**4*(q*q-3*q+2.5))(y/e) if y<e else y-e/2; L=b-a-e; y=min(max(x-a,0.),b-a); u=(G(y) if y<(b-a)/2 else L-G(b-a-y))/L; s=float(np.interp(u,*KP)); m=[(p+q)/2 for p,q in zip(f,f[1:])]; k=1
    while k<len(m)-1 and s>m[k]: k+=1
    return s,k,min(max((s-m[k-1])/max(m[k]-m[k-1],1e-6),0),1)
def swing(p):
    e=.20; p=min(max(p,0.),1.); q=min(p,1-p); y=q*q/(2*e) if q<e else q-e/2; y/=1-e; return y if p<.5 else 1-y
LT_,LS_,UA_,FA_=.445,.405,.275,.235                                                                      # 어른 기준 마디 길이
def pose(x):
    """시각 → 마디마다의 행렬(줄 좌표. x=걷는 방향, y=안쪽)"""
    s,k,ph=gait(x); f=KS; leg,tor,hr,w,sw=kid(s); g=leg/.9; ank=.075*g; L=leg-ank; lt,ls=L*LT_/(LT_+LS_),L*LS_/(LT_+LS_); T4,R4=Matrix.Translation,Matrix.Rotation
    B=T4((s,-LANE,PZ))@R4(-math.pi/2,4,'Z'); D={}; go=min(1,max(0,(s-f[0])/(.5*(f[2]-f[0]))),max(0,(f[-1]-s)/(.5*(f[-1]-f[-3])))); hz=leg*(.922-.022*math.cos(2*math.pi*ph)); hz+=(leg*.968-hz)*(1-go)
    for sd,j in(('L',-1),('R',1)):                       # 디딘 발은 그 자리에 붙어 있고, 다른 발이 앞으로 나간다
        st=(k%2==0)==(j>0); y=f[k]-s if st else f[k-1]+(f[k+1]-f[k-1] if k+1<len(f) else 0)*swing(ph)-s; up=0 if st else math.sin(math.pi*min(max((ph-.03)/.94,0),1))**1.3; z=ank+(.13*leg*up if not st else 0)
        if st: r=max(0,(ph-.62)/.38); z+=.06*leg*r*r*go; pit=-.45*r*r*go
        else: r=max(0,1-ph/.35); z+=.06*leg*r*r*go; pit=(-.45*r*r-.35*up*(1-ph)+.26*max(0,(ph-.7)/.3))*go
        H=V3(j*.082*w,0,hz); d=V3(0,y,z-hz); n=min(d.length,(lt+ls)*.9995); th=math.atan2(y,hz-z); kn=math.acos(max(-1,min(1,(lt*lt+n*n-ls*ls)/(2*lt*n)))); a1=th+kn; K=H+V3(0,lt*math.sin(a1),-lt*math.cos(a1)); A_=H+d.normalized()*n; a2=math.atan2(A_.y-K.y,K.z-A_.z)
        D['th'+sd]=T4(H)@R4(a1,4,'X')@Matrix.Diagonal((w,w,lt/LT_,1)); D['sh'+sd]=T4(K)@R4(a2,4,'X')@Matrix.Diagonal((w,w,ls/LS_,1)); D['ft'+sd]=T4(A_)@R4(pit,4,'X')@Matrix.Diagonal((w,g*1.02,max(g,.6),1))
    T_=T4((0,0,hz))@R4(-.035*go,4,'X')@R4(.09*go*(1 if k%2 else -1)*math.cos(math.pi*ph),4,'Z'); D['torso']=T_@Matrix.Diagonal((w,w,tor/.54,1)); D['head']=T4(T_@V3(0,.012,tor*1.10)+V3(0,.02*w,hr*1.0))@Matrix.Scale(hr,4); D['bag']=T_@T4((0,-.100*w-.080,tor*1.0-.225))          # 가방은 자라지 않는다: 같은 아이라는 표시
    for sd,j in(('L',-1),('R',1)):
        c=(1 if (k%2==0)==(j>0) else -1)*math.cos(math.pi*ph); an=-.52*sw/.6*c*go; ua,fa=UA_*tor/.54,FA_*tor/.54; S=T_@V3(j*.172*w,.0,tor*.955); q=T4(S)@R4(j*.10,4,'Y').inverted()@R4(an,4,'X'); D['ua'+sd]=q@Matrix.Diagonal((w,w,ua/UA_,1)); D['fa'+sd]=q@T4((0,0,-ua))@R4(.30+.30*max(0,an),4,'X')@Matrix.Diagonal((w,w,fa/FA_,1))
    return {q:B@v for q,v in D.items()}
def kidparts(m,mb):
    """마디 모양: 축을 따라 이은 매끈한 단면. 앞은 +y"""
    def lf(secs,mm,n=28,p=2.,ax='z'):
        b=MB(); R=[]
        for q in secs:
            z,cy,rx,ry=q[:4]; e=2/(q[4] if len(q)>4 else p); r=[]
            for i in range(n): a=i*2*math.pi/n; c,s=math.cos(a),math.sin(a); u,v=rx*math.copysign(abs(c)**e,c),ry*math.copysign(abs(s)**e,s); r.append((u,cy+v,z) if ax=='z' else (u,z,cy+v))
            R.append(r)
        loft(b,R,mm); b.add(R[0]+R[-1],[tuple(range(n)),tuple(range(2*n-1,n-1,-1))],mm); return b
    def cap(z0,z1,r0,r1,bul=0.,mm=m,n=24):
        """둥근 끝을 가진 마디: z0(위) → z1(아래)"""
        S=[(z0+r0*math.sin(a),0,r0*math.cos(a),r0*math.cos(a)) for a in np.linspace(math.pi/2*.97,0,6)]+[(z0+(z1-z0)*u,-.006*math.sin(math.pi*u),(r0+(r1-r0)*u)+bul*math.sin(math.pi*min(1,u*1.5))**2,(r0+(r1-r0)*u)+bul*1.3*math.sin(math.pi*min(1,u*1.5))**2) for u in np.linspace(.08,.94,9)]+[(z1-r1*math.sin(a),0,r1*math.cos(a),r1*math.cos(a)) for a in np.linspace(0,math.pi/2*.97,6)]; return lf(S,mm,n)
    P={'torso':lf([(-.085,-.004,.06,.05),(-.075,-.004,.125,.09),(-.03,-.004,.150,.108),(.05,-.004,.152,.110),(.16,0,.142,.103),(.28,.004,.142,.104),(.40,.004,.158,.108),(.49,.0,.170,.102),(.535,-.002,.158,.090),(.565,-.002,.115,.072),(.59,.0,.066,.058),(.66,.006,.050,.050),(.70,.008,.049,.049)],m,36,2.3)}
    P['th']=cap(0,-LT_,.082,.056,.008); P['sh']=cap(0,-LS_+.02,.055,.036,.013); P['ua']=cap(0,-UA_,.048,.037,.003); P['fa']=cap(0,-FA_-.035,.036,.026,.003)
    P['ft']=lf([(-.075,-.040,.026,.020),(-.066,-.040,.036,.030),(-.02,-.038,.040,.034),(.03,-.042,.041,.030),(.09,-.050,.044,.023),(.135,-.054,.040,.018),(.158,-.056,.026,.012)],mb,24,2.6,'y')
    h=MB(); q=lf([(1.06*math.sin(a),.02+.06*math.sin(a),.74*math.cos(a),.86*math.cos(a)) for a in np.linspace(-1.50,1.50,18)],m,32); h=q
    for c,r,mm in(((0,.86,-.10),(.10,.12,.13),m),((0,.44,-.72),(.30,.30,.26),m),((0,-.10,.16),(.83,.95,1.00),m),((0,-.30,-.18),(.78,.70,.85),m)): h.v+=[]; b=MB(); b.sph((0,0,0),1,mm,12); n0=len(h.v); h.add([(c[0]+x*r[0],c[1]+y*r[1],c[2]+z*r[2]) for x,y,z in b.v],b.f,mm)
    P['head']=h
    P['bag']=lf([(-.175,0,.10,.050),(-.165,0,.128,.070),(-.13,0,.140,.080),(.05,0,.142,.080),(.13,-.002,.134,.074),(.17,-.004,.110,.060),(.185,-.006,.06,.030)],mb,32,3.6); P['bag'].b(-.105,.105,-.108,-.070,-.145,.0,mb); P['bag'].b(-.09,.09,-.100,-.070,.03,.10,mb)
    return P
def sheetcurve(pl,ppm=300,sm=2.2):
    """걷는 순간의 옆모습을 한 장의 윤곽선으로: 마디들을 눌러 그린 뒤 가장자리를 다듬는다"""
    from PIL import Image,ImageDraw,ImageFilter
    s0=min(v[0] for p,_ in pl for v in p)-.06; s1=max(v[0] for p,_ in pl for v in p)+.06; z0=PZ-.03; z1=max(v[2] for p,_ in pl for v in p)+.06; W,H=int((s1-s0)*ppm),int((z1-z0)*ppm); im=Image.new('L',(W,H),0); d=ImageDraw.Draw(im)
    for p,f in pl:
        q=[((v[0]-s0)*ppm,(v[2]-z0)*ppm) for v in p]; [d.polygon([q[i] for i in t],fill=255) for t in f]
    ed=[np.clip(2-2*np.asarray(im.filter(ImageFilter.GaussianBlur(r_*ppm)),'f4')/255,0,1) for r_ in(.007,.040)]; g=bpy.data.images.new('nypi_sheetg',W,H,is_data=True); g.pixels.foreach_set(np.stack([ed[0],ed[1],ed[1],np.ones_like(ed[0])],-1).ravel()); g.update(); g.pack()
    a=np.asarray(im.filter(ImageFilter.GaussianBlur(sm)),float)/255-.5; a[0]=a[-1]=-.5; a[:,0]=a[:,-1]=-.5; S=a>0; nx={}; pt={}
    def pe(i,j,k):
        if (i,j,k) not in pt: u,v=a[i,j],a[i,j+1] if k==0 else a[i+1,j]; t=u/(u-v); pt[(i,j,k)]=(s0+(j+(t if k==0 else 0))/ppm,z0+(i+(0 if k==0 else t))/ppm)
        return (i,j,k)
    c=S[:-1,:-1].astype(int)+S[1:,:-1]+S[:-1,1:]+S[1:,1:]
    for i,j in zip(*np.nonzero((c>0)&(c<4))):
        s=[S[i,j],S[i,j+1],S[i+1,j+1],S[i+1,j]]; E=[(i,j,0),(i,j+1,1),(i+1,j,0),(i,j,1)]; x=[q for q in range(4) if s[q]!=s[(q+1)%4]]
        for q in x:
            if s[q]: o=[w for w in x if not s[w]]; w=min(o,key=lambda w:(q-w)%4); nx[pe(*E[w])]=pe(*E[q])
    L=[]
    while nx:
        a_,b_=nx.popitem(); l=[a_]
        while b_ in nx and b_!=a_: l.append(b_); b_=nx.pop(b_)
        if len(l)>70: L.append([pt[q] for q in l][::2])
    return L,(g,s0,z0,W/ppm,H/ppm)
def ruler(N,z,w=.20):
    """5 cm 마다 새긴 가는 줄(10 cm 는 진하게): 키가 자랄수록 줄이 늘어난다"""
    f=N.math('FRACT',N.math('DIVIDE',z,.05)); d=N.math('ABSOLUTE',N.math('SUBTRACT',f,.5)); l=N.n('ShaderNodeMapRange',{'interpolation_type':'SMOOTHSTEP'},Value=d,From_Min=w,From_Max=w*.35,To_Min=0.,To_Max=1.).outputs[0]
    g=N.math('LESS_THAN',N.math('FRACT',N.math('DIVIDE',z,.10)),.5); return N.math('MULTIPLY',l,N.math('ADD',.45,N.math('MULTIPLY',g,.55)))
def etched(k,col,GI,top,tt):
    """옆에서 빛을 먹인 아크릴: 몸은 비치고 가장자리와 새긴 줄만 밝다"""
    g,s0,z0,w,h=GI; m=mat(k,col,.08,coat=1.); N,p=nt(m); o=[n for n in m.node_tree.nodes if n.type=='OUTPUT_MATERIAL'][0]; v=N.n('ShaderNodeTexCoord').outputs['Object']; q=N.n('ShaderNodeSeparateXYZ',i0=v); t=N.n('ShaderNodeTexImage',{'extension':'EXTEND'},Vector=N.n('ShaderNodeMapping',Vector=v,Location=(-s0/w,-z0/h,0),Scale=(1/w,1/h,1)).outputs[0]); t.image=g; e=N.n('ShaderNodeSeparateColor',i0=t.outputs[0]); lit=N.n('ShaderNodeValue'); lit.name='lit'; lit=lit.outputs[0]
    z=N.math('SUBTRACT',q.outputs[1],PZ); hz=N.n('ShaderNodeMapRange',Value=z,From_Min=0.,From_Max=top-PZ,To_Min=1.15,To_Max=.80).outputs[0]; ln=ruler(N,z); glow=N.math('ADD',N.math('ADD',.10,N.math('MULTIPLY',e.outputs[0],1.15)),N.math('ADD',N.math('MULTIPLY',N.math('POWER',e.outputs[1],1.6),.55),N.math('MULTIPLY',ln,.42))); c=hexc(col); c1=tuple(min(1,.20+.95*a) for a in c[:3])+(1,)
    N.t.links.new(N.mix(N.math('MINIMUM',N.math('ADD',N.math('MULTIPLY',e.outputs[0],.85),N.math('MULTIPLY',ln,.35)),1),c,c1),p.inputs['Emission Color']); N.t.links.new(N.math('MULTIPLY',N.math('MULTIPLY',N.math('MULTIPLY',glow,hz),lit),1.15+.45*tt*tt),p.inputs['Emission Strength']); p.inputs['Base Color'].default_value=(*[a*.22 for a in c[:3]],1)
    fr=N.n('ShaderNodeLayerWeight',Blend=.22).outputs['Fresnel']; fac=N.math('ADD',N.math('ADD',.18,N.math('MULTIPLY',lit,.16+.42*tt*tt)),N.math('ADD',N.math('MULTIPLY',e.outputs[1],.30),N.math('ADD',N.math('MULTIPLY',ln,.22),fr))); tc=tuple(.42+.58*a/max(c[:3]) for a in c[:3])+(1,)
    N.t.links.new(N.n('ShaderNodeMixShader',i0=N.math('MINIMUM',fac,.95),i1=N.n('ShaderNodeBsdfTransparent',Color=tc).outputs[0],i2=p.outputs[0]).outputs[0],o.inputs[0]); m.cycles.emission_sampling='NONE'; return m
def growth(R):
    """걷는 아이, 아크릴 다섯 장, 문틀까지 건너가는 선과 눈금"""
    T=ACT[0]; x_=lambda t:(I.lt(t,T)+PH0)%T; mk=mat('nypi_kid','#ffe9c8',.5,emit=1.); mb=mat('nypi_kidb','#ff8a4a',.5,emit=1.); VIS=[]
    z00=(R.F@V3(0,0,PZ)).z
    for m,hi,lo,e in((mk,'#ffb765','#fff4de',.44),(mb,'#ff5a24','#ffb27a',.42)):
        N,p=nt(m); o=[n for n in m.node_tree.nodes if n.type=='OUTPUT_MATERIAL'][0]; f=N.n('ShaderNodeLayerWeight',Blend=.42).outputs['Facing']; z=N.math('SUBTRACT',N.n('ShaderNodeSeparateXYZ',i0=N.n('ShaderNodeNewGeometry').outputs['Position']).outputs[2],z00); ln=ruler(N,z,.22)
        p.inputs['Base Color'].default_value=(*[q*.16 for q in hexc(hi)[:3]],1); p.inputs['Roughness'].default_value=.16; p.inputs['Coat Weight'].default_value=1.; N.t.links.new(N.mix(N.math('MINIMUM',N.math('ADD',N.math('POWER',f,1.3),N.math('MULTIPLY',ln,.55)),1),hexc(hi),hexc(lo)),p.inputs['Emission Color']); N.t.links.new(N.math('MULTIPLY',e,N.math('ADD',N.math('ADD',.80,N.math('MULTIPLY',N.math('POWER',f,1.8),1.9)),N.math('MULTIPLY',ln,1.05))),p.inputs['Emission Strength'])
        v=N.n('ShaderNodeValue'); VIS.append(v.outputs[0]); N.t.links.new(N.n('ShaderNodeMixShader',i0=v.outputs[0],i1=N.n('ShaderNodeBsdfTransparent').outputs[0],i2=p.outputs[0]).outputs[0],o.inputs[0]); m.cycles.emission_sampling='NONE'
    RM=R.F@ROW_M(); P=kidparts(mk,mb); O={}; memo=[None,None]
    def at(x):
        if memo[0]!=x: memo[:]=[x,pose(x)]
        return memo[1]
    on=lambda x:rmp(x,.1,.9)*(1-rmp(x,10.5,11.25))
    for k,g in P.items():
        for sd in(('',) if k in('torso','head','bag') else('L','R')): o=g.obj('nypi_kid_'+k+sd,0,True); o['lg']='glow'; o.matrix_world=RM; move(0,o,lambda t,q=k+sd:at(x_(t))[q] if on(x_(t))>.004 else at(x_(t))[q]@Matrix.Scale(1e-4,4)); O[k+sd]=g
    # 해마다의 모습: 두 발이 가장 벌어진 순간에 멈춘 옆모습
    gait(0); X=np.linspace(KT[0],KT[1],1500); SX=np.array([gait(x)[0] for x in X]); mids=[(p+q)/2 for p,q in zip(KS,KS[1:])]; ST=[]; b=R.mb()
    for i,want in enumerate((1.24,2.0,2.85,3.82,4.91)):
        s=min(mids,key=lambda q:abs(q-want)); x0=float(np.interp(s,SX,X)); D=pose(x0); pl=[([D[k]@Vector(v) for v in g.v],g.f) for k,g in O.items()]; top=max(v[2] for p,_ in pl for v in p); L,GI=sheetcurve(pl); col=ghex(KT5[i])
        cu=bpy.data.curves.new('nypi_sheetc','CURVE'); cu.dimensions='2D'; cu.fill_mode='BOTH'; cu.extrude=.006; cu.bevel_depth=.0022; cu.bevel_resolution=1
        for l in L: sp=cu.splines.new('POLY'); sp.points.add(len(l)-1); sp.points.foreach_set('co',[q for p in l for q in(p[0],p[1],0,1)]); sp.use_cyclic_u=True
        oc=bpy.data.objects.new('tmp',cu); bpy.context.scene.collection.objects.link(oc); bpy.context.view_layer.update(); me=bpy.data.meshes.new_from_object(oc.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(oc); bpy.data.curves.remove(cu)
        mf=etched(f'nypi_sh{i}',col,GI,top,KT5[i])
        me_=mat(f'nypi_she{i}',ghex(KT5[i]),.25,emit=1.); N,p=nt(me_); ve=p.inputs['Emission Strength']; p.inputs['Emission Color'].default_value=tuple(min(1,.22+.85*q) for q in hexc(col)[:3])+(1,); me_.cycles.emission_sampling='NONE'
        me.materials.clear(); me.materials.append(mf); me.materials.append(me_); nz=np.empty(len(me.polygons)*3); me.polygons.foreach_get('normal',nz); me.polygons.foreach_set('material_index',(np.abs(nz.reshape(-1,3)[:,2])<.9).astype('i4')); oo=bpy.data.objects.new(f'nypi_sheet{i}',me); bpy.context.scene.collection.objects.link(oo); oo['lg']='glow'; oo.matrix_world=RM@Matrix.Translation((0,-SHEET,0))@Matrix.Rotation(math.pi/2,4,'X')
        # 발치의 놋쇠 물림쇠, 머리에 얹은 키 재는 자막대
        for q in(KS[int(np.searchsorted(KS,s))-1],KS[int(np.searchsorted(KS,s))]): p0,p1=row(q-.02,SHEET-.03,PZ-.002),row(q+.10,SHEET+.03,PZ+.022); c=(p0+p1)/2; b.box(c,(.13,.055,.024),M['nypi_brass'],math.atan2(PU.y,PU.x))
        zt=top+.006; c=row(s,SHEET,zt+.006); b.box(c,(.22,.07,.010),M['nypi_brass'],math.atan2(PU.y,PU.x))
        # 머리 높이의 선: 빛이 머리에서 문틀 쪽으로 건너간다
        ml=mat(f'nypi_ln{i}','#b08a4a',.3,.8); N,p=nt(ml); q=N.n('ShaderNodeVectorMath',{'operation':'DOT_PRODUCT'},i0=N.n('ShaderNodeVectorMath',{'operation':'SUBTRACT'},i0=N.n('ShaderNodeTexCoord').outputs['Object'],i1=tuple(PA)).outputs[0],i1=tuple(PU)).outputs['Value']; vh,va=N.n('ShaderNodeValue'),N.n('ShaderNodeValue'); lit=N.n('ShaderNodeMapRange',{'interpolation_type':'SMOOTHSTEP'},Value=N.math('SUBTRACT',q,vh.outputs[0]),From_Min=0.,From_Max=.30).outputs[0]; N.t.links.new(N.math('ADD',.06,N.math('MULTIPLY',lit,va.outputs[0])),p.inputs['Emission Strength']); p.inputs['Emission Color'].default_value=tuple(min(1,.18+.9*q_) for q_ in hexc(col)[:3])+(1,); ml.cycles.emission_sampling='NONE'
        g=R.mb(); g.rod(row(s,SHEET,zt+.006),row(CASE+CW-.01,CASEN+.004,zt+.006),.0042,ml,8); R.out(g,f'nypi_line{i}',0,True,glow=True)
        mt=mat(f'nypi_tk{i}',ghex(KT5[i],.55),.35); p=mt.node_tree.nodes['Principled BSDF']; p.inputs['Emission Color'].default_value=tuple(min(1,.10+.95*q_) for q_ in hexc(col)[:3])+(1,); mt.cycles.emission_sampling='NONE'; g=R.mb(); g.box(row(CASE+CW/2,CASEN+.003,zt+.006),(CW*.92,.008,.017),mt,math.atan2(PU.y,PU.x)); R.out(g,f'nypi_tick{i}',.002,glow=True)
        ST.append((s,x0,mf.node_tree.nodes['lit'].outputs[0],ve,vh.outputs[0],va.outputs[0],p.inputs['Emission Strength'],zt))
    R.out(b,'nypi_shb',.0015); print('NYPI 자리',[(round(q[0],2),round(q[1],2),round(q[7]-PZ,2)) for q in ST],flush=True)
    c=R.mb(); c.b(1,1.02,1,1.02,-1.3,-1.29,M['nypi_black']); o=R.out(c,'nypi_clock0',0)
    def clock(t):
        x=x_(t); s=gait(x)[0]; v=on(x); off=1-rmp(x,10.5,11.85)
        for q in VIS: q.default_value=v
        for s0,x0,vf,ve,vh,va,tk,_ in ST:
            near=math.exp(-((s-s0)/.30)**2)*v; hold=rmp(x,x0-.15,x0+.55)*off; vf.default_value=.10+.52*hold+.40*near; ve.default_value=.62+1.0*hold+.60*near; u=I.smooth((x-x0)/.85); vh.default_value=s0-(s0-CASE+.32)*u; va.default_value=2.3*off if x>x0 else 0.; tk.default_value=.05+2.6*rmp(x,x0+.62,x0+1.0)*off
        return Matrix.Identity(4)
    move(0,o,clock)
CASEN=-.395
def ROW_M(): m=Matrix.Identity(4); a=PU; n=-PN; m=Matrix(((a.x,n.x,0,PA.x),(a.y,n.y,0,PA.y),(0,0,1,0),(0,0,0,1))); return m
def oaklight():
    """밝은 참나무: 결 사진 + 잔 때"""
    return pbr('nypi_oakl','oak_veneer_01',1.1,rough=.8,bump=.45,val=1.25,sat=.8,rot=1.5708)
def doorway(R):
    """키 재는 문틀: 짙은 남색 벽 조각에 달린 밝은 나무 문. 반쯤 열린 문 안에서 따뜻한 빛이 나온다"""
    oaklight(); T=ROW_M(); g=MB(); w=MB(); k=MB(); e=MB(); C,W=CASE,CW; Hd=2.06; z0=PZ; nv=mat('nypi_dwall','#1b2450',.88); N,p=nt(nv); v=N.n('ShaderNodeTexCoord').outputs['Object']; N.t.links.new(N.n('ShaderNodeBump',Strength=.5,Distance=.002,Height=N.noise(v,240,3)).outputs[0],p.inputs['Normal']); f=N.noise(v,2.4,5,.6); N.t.links.new(N.mix(f,hexc('#131a3e'),hexc('#26316a')),p.inputs['Base Color'])
    y0,y1=-CASEN+.03,-CASEN+.19; WL,WR,HT,YB=-.80,.80,2.60,-CASEN+.40                                                 # 벽 앞면과 뒷면(줄 좌표의 y 는 안쪽)
    w.b(WL,-C-.02,y0,y1,.02,HT,nv); w.b(C+.02,WR,y0,y1,.02,HT,nv); w.b(-C-.02,C+.02,y0,y1,z0+Hd+.02,HT,nv); w.b(WL,WR,y0,YB,.02,z0,nv); w.b(WL,WL+.04,y1,YB,.02,HT,nv); w.b(WR-.04,WR,y1,YB,.02,HT,nv); w.b(WL,WR,YB-.03,YB,.02,HT,nv); w.b(WL,WR,y1,YB,HT-.04,HT,nv)
    for sx in(-1,1): g.b(*sorted((sx*(C-.012),sx*(C+W))),-CASEN,y0+.001,z0,z0+Hd+W,M['nypi_oakl']); g.b(*sorted((sx*(C-.035),sx*C)),-CASEN+.012,y1+.01,z0,z0+Hd,M['nypi_oakl']); g.b(*sorted((sx*(C+W-.012),sx*(C+W+.014))),-CASEN-.010,y0+.001,z0,z0+Hd+W+.014,M['nypi_oakl'])
    g.b(-C+.012,C-.012,-CASEN,y0+.001,z0+Hd,z0+Hd+W,M['nypi_oakl']); g.b(-C-W-.014,C+W+.014,-CASEN-.010,y0+.001,z0+Hd+W-.012,z0+Hd+W+.014,M['nypi_oakl']); g.b(-C,C,-CASEN+.012,y1+.01,z0+Hd-.02,z0+Hd+.012,M['nypi_oakl']); g.b(-C+.01,C-.01,-CASEN+.01,y1+.05,z0-.004,z0+.014,M['nypi_oakl'])
    for i in range(6,42):                                                                                # 문틀 앞면의 자 눈금: 5 cm 마다
        z=z0+i*.05; l=.110 if i%10==0 else .070 if i%2==0 else .040; k.b(C+W-l,C+W-.002,-CASEN-.0012,-CASEN+.001,z-(.0036 if i%2==0 else .0024),z+(.0036 if i%2==0 else .0024),mat('nypi_ink','#2a1d15',.7))
    zgrad_w=mat('nypi_dlight','#ffd9a6',.6,emit=1.); N,p=nt(zgrad_w); z=N.n('ShaderNodeSeparateXYZ',i0=N.n('ShaderNodeTexCoord').outputs['Object']).outputs[2]; N.t.links.new(N.ramp(N.math('DIVIDE',N.math('SUBTRACT',z,.16),2.2),[(0,'#ffe2b4'),(.30,'#ffd092'),(.72,'#f79a52'),(1,'#c9602c')]),p.inputs['Emission Color']); p.inputs['Emission Strength'].default_value=1.05; e.b(WL+.05,WR-.05,YB-.045,YB-.032,z0,HT-.05,zgrad_w)
    for q,n,bv,sm,gl in((g,'nypi_door',.004,False,False),(w,'nypi_doorw',.004,False,False),(k,'nypi_doork',0,False,False),(e,'nypi_doorl',0,False,True)): put_obj(R,q,n,T,bv,sm,gl)
    d=MB(); lw=2*C-.03; d.b(0,lw,0,.040,z0+.02,z0+Hd-.025,M['nypi_oakl'])                                  # 문짝: 왼쪽 문설주에 달려 안으로 열려 있다
    for a,b_ in((.10,.86),(1.0,1.90)): [d.b(x0,x1,-.007,.0,z0+za,z0+zb,M['nypi_oakl']) for x0,x1,za,zb in((.10,lw-.10,a,a+.018),(.10,lw-.10,b_-.018,b_),(.10,.118,a,b_),(lw-.118,lw-.10,a,b_))]
    d.cyl((lw-.075,-.004,z0+.98),.026,.008,M['nypi_brass'],24,axis=V3(0,-1,0)); d.rod((lw-.075,-.005,z0+.98),(lw-.075,-.05,z0+.98),.009,M['nypi_brass'],12); d.sph((lw-.075,-.062,z0+.98),.026,M['nypi_brass'],14); put_obj(R,d,'nypi_leaf',T@Matrix.Translation((-C+.005,-CASEN-.004,0))@Matrix.Rotation(math.radians(-128),4,'Z'),.003,True)
    l=R.light(0,0,0,.76,1.8,70,(1,.80,.56)); l.matrix_world=R.F@T@Matrix.Translation((0,YB-.06,1.2))@V3(0,-1,-.12).to_track_quat('-Z','Z').to_matrix().to_4x4(); l['lg']='glow'
def stadium(s0,s1,n0,n1,off=0,k=40):
    """양끝이 둥근 긴 단의 윤곽"""
    r=(n1-n0)/2+off; c=(n0+n1)/2; return [row(s1+r*math.sin(a),c-r*math.cos(a)) for a in np.linspace(0,math.pi,k)]+[row(s0-r*math.sin(a),c+r*math.cos(a)) for a in np.linspace(0,math.pi,k)]
def calm(R):
    """이 방 바닥만 색 조각을 가라앉힌다(다른 방의 바닥 재질은 그대로)"""
    m=M['nypi_terrD']; N,p=nt(m); l=p.inputs['Base Color'].links[0].from_socket; N.t.links.new(N.mix(.42,l,hexc('#1b1d28')),p.inputs['Base Color'])
def room1(R):
    calm(R); F=R.F; b=R.mb(); s=R.mb(); gl=R.mb(); cy=5.95; X1=R.PX[0]-.1; cx=12.6
    # 겹겹이 물러나는 문: 코발트 → 노랑. 빛 띠는 맨 안쪽 한 줄만
    N=6
    for k in range(N):
        t=k/(N-1); w=4.95-.36*k; h=3.10-.155*k; rr=1.25-.10*k; x0=X1-2.75+.45*k; x1=x0+.52; A=arch(cy,w,h,rr); g=MB()
        loft(g,[[(x0,y,z),(x1,y,z),(x1,y+ny*.42,z+nz*.42),(x0,y+ny*.42,z+nz*.42)] for y,z,ny,nz in A],mat(f'nypi_pt{k}',['#0d1640','#122058','#182c78','#1f3a9c','#2849c2','#345ae0'][k],.30,coat=.35)); R.out(g,f'nypi_por{k}',.006,True)
        if k==N-1: tube(gl,[(x0-.02,y-ny*.012,max(z-nz*.012,.02)) for y,z,ny,nz in A],.0125,neon(t,3.2),10)
    ledwall(F,X1-.0,cy-3.02,cy+3.02,.16,2.3,'nypi_panel',1.15); b.b(X1-.02,X1+.02,cy-3.1,cy+3.1,.1,2.36,M['nypi_black'])
    # 긴 단: 거울처럼 비치는 짙은 남색 윗면, 놋쇠 테, 바닥 틈의 빛
    P=stadium(-.42,6.0,-.70,.80); s.prism([p[:2] for p in P],PZ-.045,PZ,M['nypi_gloss']); s.prism([p[:2] for p in stadium(-.42,6.0,-.70,.80,-.05)],.045,PZ-.045,M['nypi_black']); Q=stadium(-.42,6.0,-.70,.80,.004); tube(s,[(p.x,p.y,PZ-.022) for p in Q],.008,M['nypi_brass'],8,True); tube(gl,[(p.x,p.y,.062) for p in stadium(-.42,6.0,-.70,.80,-.035)],.010,M['nypi_warm'],8,True)
    for i in range(0,61): p0=row(.2+i*.1,.60 if i%5 else .52,PZ+.0004); p1=row(.2+i*.1,.70,PZ+.0004); d=PU*(.0022 if i%5 else .0036); b.add([p0-d,p1-d,p1+d,p0+d],[(0,1,2,3)],M['nypi_brass'])      # 단 앞의 놋쇠 자
    for j,(o_,t) in enumerate(((.30,.06),(.38,.33),(.46,.56),(.54,.76),(.62,.98))):                          # 바닥 상감: 단을 따라 번지는 다섯 색 띠(다섯 해)
        A,B_=stadium(-.42,6.0,-.70,.80,o_),stadium(-.42,6.0,-.70,.80,o_+.016); n=len(A); V=[(p.x,p.y,.0215) for p in A]+[(p.x,p.y,.0215) for p in B_]; b.add(V,[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)],lac(t))
    doorway(R); growth(R)
    # 단 위의 레일 조명
    q=[row(a,1.05+.5*math.sin((a+.8)/7.6*math.pi),3.02) for a in np.linspace(-.8,6.6,60)]; tube(s,q,.020,M['nypi_black'],10); [s.rod(p,(p.x,p.y,3.5),.005,M['nypi_black'],6) for p in q[4::13]]
    for a,tx,e in((.1,.3,60),(1.3,1.25,34),(2.4,2.25,34),(3.5,3.3,36),(4.6,4.35,38),(5.7,5.32,40)):
        p=q[int((a+.8)/7.4*59)]; t=row(tx,-.1,.9); d=(t-p).normalized(); h=p+d*.10-V3(0,0,.05); s.rod(p,h,.007,M['nypi_black'],8); s.cyl(h-d*.03,.036,.15,M['nypi_black'],24,axis=d); s.cyl(h+d*.121,.030,.002,M['nypi_soft'],20,axis=d); R.spot(tuple(h+d*.14),tuple(t),e,44,(1,.90,.78))
    # 천장: 밝은 나무 살
    pbr('nypi_oakc','oak_veneer_01',1.3,rough=.95,bump=.4,val=1.45,sat=.72)
    for j in range(-18,14):
        L=[]
        for u in np.linspace(-14,14,561):
            p=PA+PN*(j*.36)+PU*u
            if .35<p.x<17.75 and .75<p.y<10.95: L.append(u)
        if len(L)>12: c=PA+PN*(j*.36)+PU*((L[0]+L[-1])/2); b.box((c.x,c.y,3.17),(L[-1]-L[0],.034,.24),M['nypi_oakc'],math.atan2(PU.y,PU.x))
    b.b(.3,17.8,10.98,11.06,2.98,3.4,M['nypi_oakc'])
    # 코발트 벨벳 커튼(창가), 그 앞의 낮은 의자와 나무
    c=R.mb(); drape(c,6.9,17.2,.62,.04,3.3,M['nypi_vcob'],.06,.19,1); drape(c,.5,1.6,.62,.04,3.3,M['nypi_vcob'],.07,.13,3); R.out(c,'nypi_cur',0,True)
    tree(R,14.3,1.75,1.35,2,lac(.03)); c=R.mb()
    for px,py,rd,h,m in((12.3,2.3,.42,.40,wool(.98)),(11.4,1.9,.30,.34,wool(.70)),(11.75,2.95,.26,.44,cream())): c.lathe((px,py,.02),[(.001,0),(rd*.92,0),(rd,h*.08),(rd,h*.92),(rd*.92,h),(.001,h)],m,56)
    R.out(c,'nypi_pouf0',0,True)
    interview(R); archive(R)
    wash(R,(X1-3.6,cy-3.2,2.85),(X1-1.2,cy-4.4,1.4),1.4,.5,60,(1,.94,.86)); wash(R,(X1-3.6,cy+3.2,2.85),(X1-1.2,cy+4.4,1.4),1.4,.5,60,(1,.94,.86)); [wash(R,(x,y,2.0),(x,y,3.2),5.5,4.2,e_,(1,.94,.86),'int') for x,y,e_ in((4.4,6.0,150),(10.2,6.2,170),(15.2,5.2,120))]; wash(R,(X1-3.9,cy,2.9),(X1-1.2,cy,2.9),5.,.3,40,(1,.94,.86))
    for x in(7.8,10.4,13.0,15.6): wash(R,(x,1.75,3.0),(x,.62,1.5),2.2,.2,26,(1,.95,.9))
    R.out(b,'nypi_r1',.004); R.out(s,'nypi_r1s',0,True); R.out(gl,'nypi_r1g',0,True,glow=True)
def interview(R):
    """만남의 방: 해마다 아이와 마주 앉는 유리방"""
    F=R.F; b=R.mb(); s=R.mb(); gl=R.mb(); x0,x1,y0,y1=1.4,6.8,15.9,YW-.05; K=M['nypi_black']
    for x in(x0,x0+1.8,x0+3.6,x1): b.b(x-.03,x+.03,y0-.03,y0+.03,.02,2.9,K)
    for z in(.06,2.3,2.87): b.b(x0,x1,y0-.03,y0+.03,z-.03,z+.03,K)
    b.b(x0,x1,y0-.006,y0+.006,.06,2.86,M['r_glass']); b.b(x1-.05,x1+.05,y0,y1,.02,2.9,M['nypi_navy']); b.b(x0-.05,x0+.05,y0,y1,.02,2.9,M['nypi_navy']); b.b(x0,x1,y0,y1,2.9,2.96,K); b.b(x0,x1,y0,y1,.02,.05,boucle('nypi_char','#2c2f3a')); n=int((x1-x0-.1)/.3)
    for i in range(n): b.b(x0+.06+i*(x1-x0-.12)/n,x0+.05+(i+1)*(x1-x0-.12)/n,y1-.09,y1-.03,.08,2.86,felt(.62+.10*(i%2)))
    tx,ty=(x0+x1)/2,17.8; s.lathe((tx,ty,.05),[(.001,.68),(.9,.68),(.92,.695),(.9,.71),(.001,.71)],M['r_wal'],72); s.lathe((tx,ty,.05),[(.001,0),(.4,0),(.4,.02),(.06,.05),(.05,.68)],K,48)
    for i in range(4): a=i*math.pi/2+.6; tulip(R,tx+1.35*math.cos(a),ty+1.35*math.sin(a),a+math.pi/2,M['nypi_navy'],M['nypi_vyel' if i%2 else 'nypi_vcre'],.05)
    place('clipboard',F,tx-.3,ty-.2,.765,.4,1); place('clipboard',F,tx+.35,ty+.1,.765,2.6,1); place('potted_plant_04',F,tx,ty+.1,.76,0,.9)
    gl.lathe((tx,ty,2.45),[(.85,0),(.92,0),(.92,.05),(.85,.05),(.85,0)],M['nypi_warm'],96); [s.rod((tx+.88*math.cos(a),ty+.88*math.sin(a),2.5),(tx+.88*math.cos(a),ty+.88*math.sin(a),2.9),.003,K,5) for a in(0,2.1,4.2)]
    R.glow(tx,ty,2.42,1.4,1.4,75,(1,.85,.7)); wash(R,(tx,17.2,2.8),(tx,19.5,1.3),4,.2,60,(1,.85,.7)); R.out(b,'nypi_bo',.003); R.out(s,'nypi_bos',0,True); R.out(gl,'nypi_bog',0,True,glow=True)
def archive(R):
    """설문 서가: 칸마다 한 해, 색은 해마다 조금씩 옮겨 간다"""
    oaklight(); b=R.mb(); c=R.mb(); r=R_(8); x0,n,w=8.4,8,.82; y=YW-.05
    for i in range(n+1): b.b(x0+i*w-.012,x0+i*w+.012,y-.38,y,.02,2.62,M['nypi_oakl'])
    for j in range(7): b.b(x0,x0+n*w,y-.38,y,.10+j*.415,.124+j*.415,M['nypi_oakl'])
    b.b(x0,x0+n*w,y-.02,y,.02,2.62,M['nypi_navy'])
    for i in range(n):
        for j in range(6):
            x=x0+i*w+.03
            while x<x0+(i+1)*w-.09:
                d=.072
                if r.random()<.9: c.b(x,x+d-.005,y-.33,y-.04,.126+j*.415,.126+j*.415+.315,lac(i/(n-1))); c.b(x+.018,x+d-.023,y-.332,y-.329,.126+j*.415+.19,.126+j*.415+.26,M['nypi_paper'])
                x+=d
    wash(R,(x0+n*w/2,17.4,3.2),(x0+n*w/2,y-.3,1.3),6.4,.2,90,(1,.92,.84)); R.out(b,'nypi_arc',.002); R.out(c,'nypi_arcb',.002)
# ---------- 2. 활동·역량연구본부: 작은 활동이 자라 아지트의 문을 연다 ----------
# 동작(13초): 문이 닫힌 방에 공이 굴러 들어와 가장 작은 도미노를 톡 민다. 블록은 갈수록 커지고, 사람 허리만 한 마지막 블록이 둥근 문을 밀면 청소년의 아지트가 차례로 켜진다('청소년 자유공간' 연구).
# 활짝 열린 아지트를 잠시 보여 준 뒤 도미노가 일어서고 문이 스르르 닫힌다
DF=V3(24.8,7.8,0); DN=V3(-.122,.9925,0).normalized(); DH_=-DN; DX=V3(DH_.y,-DH_.x,0)                # 아지트 문 한가운데, 바깥쪽, 안쪽, 화면 오른쪽
DEN=Matrix(((DX.x,DH_.x,0,DF.x),(DX.y,DH_.y,0,DF.y),(0,0,1,0),(0,0,0,1)))                              # 아지트 좌표(x=화면 오른쪽, y=안쪽, z=위) → 방 좌표
DZ,DR=1.20,1.74; PUSH=-.95; GAP=.30; OPEN=math.radians(45.)                                                          # 원통 중심 높이, 안 반지름, 마지막 블록이 미는 자리, 문까지 거리, 문이 열리는 각(더 열면 카메라에서 문이 막대기처럼 얇아 보인다)
def satin(k,col,rough=.26,coat=.35):
    """새틴 도장: 손자국 같은 광택 차이, 아주 얕은 붓결, 잔 긁힘"""
    if k in M: return M[k]
    m=mat(k,col,rough,coat=coat); N,p=nt(m); v=N.n('ShaderNodeTexCoord').outputs['Object']; a=N.noise(v,5.,5,.62); s=N.noise(N.n('ShaderNodeMapping',Vector=v,Scale=(260,9,14),Rotation=(.2,.3,.5)).outputs[0],1.,3); c=hexc(col)
    N.t.links.new(N.math('ADD',rough-.13,N.math('MULTIPLY',a,.30)),p.inputs['Roughness']); N.t.links.new(N.mix(N.math('MINIMUM',N.math('MULTIPLY',N.math('POWER',a,3.),1.1),.4),c,tuple(q*.62 for q in c[:3])+(1,)),p.inputs['Base Color']); N.t.links.new(N.n('ShaderNodeBump',Strength=.10,Distance=.001,Height=N.math('ADD',s,N.math('MULTIPLY',a,.6))).outputs[0],p.inputs['Normal']); return m
def tone(t,n=32,k=.80): i=round(min(max(t,0),1)*n); return satin(f'nypi_sat{i}_{k:g}',ghex(i/n,k))
def quiet2():
    """이 방의 바탕을 가라앉힌다: 도미노만 선명하게 남도록 바닥의 색 조각과 암벽, 트랙의 채도를 낮춘다"""
    m=M['nypi_terrL']; N,p=nt(m); l=p.inputs['Base Color'].links[0].from_socket; g=N.n('ShaderNodeHueSaturation',Saturation=.62,Value=.80,Color=l).outputs[0]; N.t.links.new(N.mix(.30,g,hexc('#b7aea2')),p.inputs['Base Color'])
    pbr('nypi_ash','white_oak_veneer',1.5,rough=.85,bump=.45,val=1.22,sat=1.0); pbr('nypi_ashr','white_oak_veneer',1.5,rough=.85,bump=.45,val=1.08,sat=.95,rot=1.5708); velvet('nypi_vnav','#141c4a'); velvet('nypi_vsand','#cdbfa9'); mat('nypi_frost','#ffdcae',.5,emit=1.); mat('nypi_bulb2','#ffd9a0',.4,emit=1.)
def way():
    """도미노가 걷는 길: 앞에서 왼쪽으로 돌아 아지트 문 앞으로. 자리와 방향을 길이로 돌려준다(문 쪽 끝이 0, 앞으로 갈수록 +)"""
    E=DF+DX*PUSH; s0=1.02+GAP; R0=1.6; Q=E+DN*s0; C=Q+DX*R0; a1=math.radians(135.)
    def at(s):
        """(자리, 문을 향한 진행 방향의 각)"""
        if s<=s0-0.: p=E+DN*s; d=DH_
        elif s<=s0+R0*a1: a=(s-s0)/R0; e=-DX; q=V3(e.x*math.cos(a)-e.y*math.sin(a),e.x*math.sin(a)+e.y*math.cos(a),0); p=C+q*R0; d=V3(q.y,-q.x,0)
        else: p,d=at_end; p=p-d*(s-s0-R0*a1)
        return p,d
    a=a1; e=-DX; q=V3(e.x*math.cos(a)-e.y*math.sin(a),e.x*math.sin(a)+e.y*math.cos(a),0); at_end=(C+q*R0,V3(q.y,-q.x,0)); return at,s0+R0*a1
def track(R):
    """도미노를 태우고 아지트 문까지 이어지는 한 줄 트랙(가라앉힌 코발트 우레탄 + 흰 줄)"""
    k='nypi_track'; m=mat(k,'#3c4878',.92); N,p=nt(m); v=N.n('ShaderNodeTexCoord').outputs['Object']; w=N.n('ShaderNodeTexVoronoi',Vector=v,Scale=210.); a=N.noise(v,3.,4); N.t.links.new(N.mix(N.math('ADD',N.math('MULTIPLY',N.n('ShaderNodeSeparateColor',i0=w.outputs[1]).outputs[0],.45),N.math('MULTIPLY',a,.35)),hexc('#2f3a68'),hexc('#5d6a9c')),p.inputs['Base Color']); N.t.links.new(N.n('ShaderNodeBump',Strength=.5,Distance=.003,Height=w.outputs[0]).outputs[0],p.inputs['Normal'])
    at,L=way(); S=np.linspace(-.02,L+6.2,240); b=R.mb(); w=R.mb()
    def band(o,u0,u1,z0,z1,m):
        P=[(p.x+d.y*u,p.y-d.x*u) for s in S for p,d in(at(s),) for u in(u0,u1)]; P=[(min(max(x,18.3),35.6),max(y,.62)) for x,y in P]; n=len(S); o.add([(x,y,z1) for x,y in P],[(2*i,2*i+1,2*i+3,2*i+2) for i in range(n-1)],m)
        if z1-z0>.003: o.add([(x,y,z) for x,y in P for z in(z0,z1)],[f for i in range(n-1) for f in((4*i,4*i+1,4*i+5,4*i+4),(4*i+3,4*i+2,4*i+6,4*i+7))],m)
    band(b,-.52,.52,.02,.030,m); [band(w,u-.018,u+.018,.030,.0312,M['nypi_white']) for u in(-.46,.46)]; R.out(b,'nypi_track',0); R.out(w,'nypi_trackl',0)
    # 천장의 빛 한 줄이 같은 길을 되짚는다
    g=R.mb(); k=R.mb(); P=[]
    for s in np.linspace(1.0,L+5.2,150):
        p,_=at(s)
        if 18.5<p.x and p.y>.9: P.append(V3(p.x,p.y,3.16))
    for u,e in((.30,0),(-.30,0)):
        Q=[]
        for i,p in enumerate(P): d=(P[min(i+1,len(P)-1)]-P[max(i-1,0)]).normalized(); Q.append(p+V3(d.y,-d.x,0)*u)
        tube(g,Q,.013,M['nypi_soft'],10); tube(k,[q+V3(0,0,.028) for q in Q],.022,M['nypi_black'],8); [k.rod(q+V3(0,0,.03),(q.x,q.y,3.56),.003,M['nypi_black'],5) for q in Q[6::24]]
    for i in range(8,len(P)-6,17): p=P[i]; d=(P[i+1]-P[i-1]).normalized(); R.light(p.x,p.y,3.10,1.0,.12,38,(1,.95,.88),math.atan2(d.y,d.x))
    R.out(g,'nypi_way',0,True,glow=True); R.out(k,'nypi_wayk',0,True)
def domino(R):
    """앞 블록이 더 큰 다음 블록을 넘긴다. 각도는 다음 블록의 등에 기대는 자리로 계산한다(뚫고 지나가지 않는다).
    마지막 블록은 문에 기대어 문이 열리는 만큼만 눕는다. 한참 뒤 문 쪽 끝에서부터 물결처럼 다시 일어서고, 비켜 준 자리로 문이 닫힌다"""
    T=ACT[1]; at,L=way(); N=24; h0,h1=.165,.90; g=(h1/h0)**(1/(N-1)); H=[h0*g**i for i in range(N)]; Dk=[.052+.085*h for h in H]; Wd=[.045+.52*h for h in H]; Pk=[.60*H[i] for i in range(N-1)]; S=[0.]*N; S[-1]=GAP
    for i in range(N-2,-1,-1): S[i]=S[i+1]+Pk[i]
    pos=[at(s)[0] for s in S]; hd=[math.atan2(at(s)[1].y,at(s)[1].x) for s in S]; turn=[abs((hd[i+1]-hd[i]+math.pi)%(2*math.pi)-math.pi) for i in range(N-1)]; De=[Dk[i+1]+.42*Wd[i]*math.sin(turn[i]) for i in range(N-1)]                  # 굽은 길에서는 안쪽 모서리가 먼저 닿는다
    asn=lambda v:math.asin(max(-1.,min(1.,v))); hit=[asn((Pk[i]-De[i])/H[i]) for i in range(N-1)]; lean=lambda i,q:q+asn((Pk[i]*math.cos(q)-De[i])/H[i])                                    # i 번이 다음 블록에 닿는 각, 다음 블록이 q 만큼 누웠을 때 기대는 각
    wait=[.28*math.sqrt(h) for h in H]; tin=1.45; t0=[tin+sum(wait[:i]) for i in range(N)]; tc=t0[-1]+wait[-1]; to=2.1                                             # 문에 닿는 시각, 문이 열리는 각과 시간
    th=.031; qd=asn((GAP-th)/H[-1]); tup=tc+to+2.52; st=.040; Dup=1.10; cl0,cl1=tup+.62,tup+2.42      # 다시 일어서기: 시작, 블록 사이, 한 블록이 서는 시간. 문이 닫히는 때. th=문 널의 앞면(회전축에서)
    # 이야기 시각 x: 0 = 문이 닫혀 있고 도미노가 다 서 있고 공이 화면 오른쪽 끝에 막 닿은 첫 장. 공이 tin 에 블록을 치고, tc 에 문이 열리기 시작하고, 활짝 열린 채 머물다가 tup 부터 다시 일어서고 cl1 에 문이 닫힌다
    def door(x): return OPEN*I.smooth((x-tc)/to)*(1-I.smooth((x-cl0)/(cl1-cl0)))
    def lit(x):
        """아지트의 불(0..1): 문보다 조금 늦게, 문이 다 열린 뒤까지 천천히 밝아지고 문과 함께 잦아든다"""
        return I.smooth((x-tc-.10)/(to+.75))*(1-I.smooth((x-cl0-.05)/(cl1-cl0-.05)))
    def last(x):
        """마지막 블록이 문에 기댄 각"""
        if x>=tc: a=door(x); v=(GAP-th/math.cos(a)+(abs(PUSH)-Wd[-1]/2)*math.tan(a))/H[-1]; return math.pi/2 if v>=1 else math.asin(v)
        u=(x-t0[-1])/wait[-1]; return qd*max(0,u)**1.4 if u>0 else 0.
    dt=1/120; tab=[]
    for k in range(int(T/dt)+2):
        x=k*dt; q=[0.]*N
        if x>=tup:                                          # 문은 열린 채, 끝에서부터 차례로 일어선다
            for i in range(N-1,-1,-1): v=full[i]*(1-I.smooth((x-tup-(N-1-i)*st)/Dup)); q[i]=min(v,lean(i,q[i+1])) if i<N-1 else v
        elif x>tin-.01:
            q[-1]=min(last(x),tab[-1][-1]+1.25*dt) if x>tc else last(x)          # 문이 먼저 물러나면 블록은 제 빠르기로 눕는다
            for i in range(N-2,-1,-1): u=(x-t0[i])/wait[i]; q[i]=0. if u<=0 else hit[i]*u**1.25 if u<1 else max(hit[i],lean(i,q[i+1]))
            full=q
        tab.append(q)
    print('일어서기',round(tup,2),'~',round(tup+(N-1)*st+Dup,2),'누운 각',round(math.degrees(full[-1])),round(math.degrees(full[0])))
    for i in range(N):
        t=i/(N-1); d,w,h=Dk[i],Wd[i],H[i]; b=MB(); c=tone(1-t); b.box((-d*.19,0,h/2),(d*.38,w,h),c); b.box((-d*.81,0,h/2),(d*.38,w,h),c); b.box((-d/2,0,h/2),(d*.26,w-.006,h-.006),M['r_ply1']); o=b.obj(f'nypi_dom{i}',.004+.006*h); p=pos[i]; o.matrix_world=R.F@Matrix.Translation((p.x,p.y,.0302))@Matrix.Rotation(hd[i],4,'Z')
        def fn(t,i=i): x=I.lt(t,T)/dt; k=int(x); return Matrix.Rotation(tab[k][i]+(tab[k+1][i]-tab[k][i])*(x-k),4,'Y')
        move(1,o,fn)
    # 공: 화면 오른쪽 끝에서 굴러 들어와 첫 블록을 치고, 튕겨 나온 힘으로 왔던 길을 되굴러 나간다. 화면 밖에서 돌아서 처음의 빠르기로 다시 들어온다
    A_=asset('football','football_inflated'); wm=lambda o:(wm(o.parent)@o.matrix_parent_inverse if o.parent else Matrix())@o.matrix_basis; V_=[wm(o)@Vector(v) for o in A_.objects if o.type=='MESH' for v in o.bound_box]; lo,hi=[Vector([f(v[k] for v in V_) for k in range(3)]) for f in(min,max)]; cc=(lo+hi)/2; sc=.92; rb=sc*max(hi[k]-lo[k] for k in range(3))/2; s1=S[0]+Dk[0]+rb; o=place('football',R.F,0,0,0,0,1.,only='football_inflated'); o.matrix_world=R.F; edge=2.05; vi=edge/tin; w0,wa=.72,.080; out=2.35; ty=(w0-math.sqrt(w0*w0-2*wa*out))/wa; wo=w0-wa*ty; te=T-tin-ty          # 공의 왼쪽 끝이 화면 끝에 닿는 거리, 들어오는 빠르기(m/s), 튕겨 나온 빠르기와 구르며 줄어드는 정도, 다 나간 자리와 그때까지 걸리는 초
    print('공이 나감',round(tin+ty,2),'그때 빠르기',round(wo,2))
    def ball(t):
        x=I.lt(t,T); y=x-tin
        if y<0: v=edge-1.1*vi*x+.1*vi*x*x/tin                    # 구르며 조금씩 느려진다
        elif y<ty: v=w0*y-wa*y*y/2
        else: u=(y-ty)/te; v=(2*u**3-3*u*u+1)*out+(u**3-2*u*u+u)*wo*te+(3*u*u-2*u**3)*edge-(u**3-u*u)*1.1*vi*te
        s=s1+v; p,d=at(s); return Matrix.Translation((p.x,p.y,.0302+rb))@Matrix.Rotation(math.atan2(d.y,d.x),4,'Z')@Matrix.Rotation(-s/rb,4,'Y')@Matrix.Scale(sc,4)@Matrix.Translation(-cc)
    move(1,o,ball); g=MB(); [g.rod(tuple(-rb*.95*v for v in a),tuple(rb*.95*v for v in a),.01,M['nypi_rub'],6) for a in((1,0,0),(0,1,0),(0,0,1))]; o=g.obj('nypi_ballc'); o.matrix_world=R.F; move(1,o,lambda t:Matrix.Translation(ball(t)@cc))      # 공 속의 심: 움직이는 영역을 잴 때 공의 자리를 알려 준다
    print('NYPI 활동 방: 도미노',N,'문에 닿음',round(tc,2),'다 열림',round(tc+to,2),'일어서기',round(tup,2),'문 닫힘',round(cl0,2),'~',round(cl1,2)); return door,lit
def disc(r,z0,n=96):
    """바닥에서 잘린 원판의 윤곽(x, z). 중심 높이 DZ"""
    a0=math.asin(max(-1,(z0-DZ)/r)); return [(r*math.cos(a),DZ+r*math.sin(a)) for a in np.linspace(a0,math.pi-a0,n)]
FACE=Matrix(((1,0,0,0),(0,0,-1,0),(0,1,0,0),(0,0,0,1)))                                               # 판의 (x, y, 두께) → (x, 두께 방향은 바깥쪽, z)
def hideout(R,door,lit):
    """둥근 아지트: 색이 차례로 물드는 합판 갈비 열 개, 참나무 원판 문. 문은 한가운데 세로축으로 돈다"""
    T=ACT[1]; F=R.F@DEN; b=MB(); s=MB(); v=MB(); LEN=4.25; Ro=DR+.17; ash,br,K=M['nypi_ash'],M['nypi_brass'],M['nypi_black']; LV=[]
    def out(g,nm,bv=0,sm=False,glow=False):
        o=g.obj(nm,bv,sm); o.matrix_world=F
        if glow: o['lg']='glow'
        return o
    lvl=lit
    def ring(o,r0,r1,y0,y1,m,z0=.02,n=88,mo=None):
        a0=math.asin((z0-DZ)/r1); a1=math.asin(max(-1,(z0-DZ)/r0)); Q=[]
        for i in range(n+1): u=i/n; ao=a0+(math.pi-2*a0)*u; ai=a1+(math.pi-2*a1)*u; Q.append([(r1*math.cos(ao),y0,DZ+r1*math.sin(ao)),(r1*math.cos(ao),y1,DZ+r1*math.sin(ao)),(r0*math.cos(ai),y1,DZ+r0*math.sin(ai)),(r0*math.cos(ai),y0,DZ+r0*math.sin(ai))])
        loft(o,Q,[mo or m,m,m,m]); o.add(Q[0]+Q[-1],[(0,1,2,3),(7,6,5,4)],m)
    # 문틀: 두꺼운 물푸레 테와 놋쇠 줄
    ring(b,DR,Ro+.05,-.10,.12,ash); ring(b,DR-.004,DR+.012,-.108,-.098,br); ring(b,Ro+.030,Ro+.042,-.106,-.099,br)
    nr=10
    for i in range(nr):
        y=.42+i*(LEN-.55)/(nr-1); t=i/(nr-1); ring(b,DR,Ro,y-.055,y+.055,tone(.04+.94*t,k=.66),mo=ash); m=mat(f'nypi_rl{i}','#ffcf96',.4,emit=1.); g=MB(); ring(g,DR-.006,DR+.002,y-.011,y+.011,m); out(g,f'nypi_ribl{i}',0,True,True); LV.append((m.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'],lambda q,i=i:.30+3.4*I.smooth((lvl(q)*1.55-i*.05-.12)/1.0)))
    # 갈비를 꿰는 세로대, 아래쪽 누빔 벽
    for a in(28,62,118,152): a=math.radians(a); c=V3((Ro-.05)*math.cos(a),0,DZ+(Ro-.05)*math.sin(a)); s.rod((c.x,-.02,c.z),(c.x,LEN,c.z),.014,br,12)
    for sd in(-1,1):
        A=np.linspace(math.asin((.03-DZ)/(DR-.02)),math.radians(-6),15); P=[]
        for y in np.linspace(.16,LEN-.02,110): f=.030*(abs(math.sin((y-.16)*math.pi/.19))**.55); P.append([(sd*(DR-.025-f*math.sin(math.pi*(j/14)**.8))*math.cos(a),y,DZ+(DR-.025-f*math.sin(math.pi*(j/14)**.8))*math.sin(a)) for j,a in enumerate(A)])
        n=15; v.add([p for q in P for p in q],[(i*n+j,(i+1)*n+j,(i+1)*n+j+1,i*n+j+1) for i in range(109) for j in range(n-1)],M['nypi_vnav']); c=[(sd*(DR+.005)*math.cos(a),DZ+(DR+.005)*math.sin(a)) for a in A]; b.add([(x,y,z) for x,z in c for y in(.13,LEN)],[(2*j,2*j+1,2*j+3,2*j+2) for j in range(14)],ash); e=A[-1]; b.box((sd*(DR-.03)*math.cos(e),(.14+LEN)/2,DZ+DR*math.sin(e)+.012),(.10,LEN-.14,.026),ash)
    # 안쪽 바닥, 뒷벽(책과 놀이가 꽂힌 서가)
    w=math.sqrt(DR*DR-(DZ-.03)**2); b.b(-w,w,.10,LEN,.012,.034,M['nypi_ashr']); g=MB(Matrix.Translation((0,LEN+.02,0))@FACE); g.prism(disc(Ro,.02),-.05,0,M['nypi_vnav']); out(g,'nypi_back',.004)
    for z in(.55,.98,1.41,1.84,2.27): q=math.sqrt(max(.01,(DR-.05)**2-(z-DZ)**2)); b.b(-q,q,LEN-.34,LEN-.04,z,z+.024,ash); r_=R_(int(z*50)); x=-q+.10
    for z in(.55,.98,1.41,1.84):
        q=math.sqrt(max(.01,(DR-.05)**2-(max(abs(z-DZ),abs(z+.34-DZ)))**2)); x=-q+.08; r_=R_(int(z*50))
        while x<q-.12:
            if r_.random()<.12: x+=r_.uniform(.12,.3); continue
            d,hh=r_.uniform(.02,.05),r_.uniform(.20,.32); b.b(x,x+d-.002,LEN-.27,LEN-.07,z+.024,z+.024+hh,M['nypi_paper'] if r_.random()<.45 else tone(r_.choice([.05,.55,.72,.92]),k=.66)); x+=d
    # 살림: 양탄자, 빈백 둘, 낮은 탁자와 체스판, 기타, 라디오, 조명
    c=MB(); blob(c,(-.05,2.05),1.12,1.35,.034,cream(),5,h=.022); out(c,'nypi_drug',.006)
    def bean(x,y,rot,k,m):
        """빈백: 앉았던 자리가 꺼지고 천이 접힌 물방울 모양"""
        n,q=72,34; V=[]; rr=R_(int(x*90+7)); ph=[rr.random()*6.28 for _ in range(6)]
        for j in range(q+1):
            u=j/q; z=.80*u; r=.50*(math.sin(math.pi*min(1,.10+.90*(1-u)**.80)*.5)**.75)*(1-.0*u)*(min(1,u/.10)**.45 if u<.10 else 1); r=max(r*(1-.55*max(0,u-.55)**1.2*2.0),.001) if u<1 else .001
            for i in range(n):
                a=i*2*math.pi/n; f=1+.018*math.sin(7*a+ph[0]+5*u)*u+.014*math.sin(13*a+ph[1]-9*u)+.012*math.sin(4*a+ph[2]); px,py=r*f*math.cos(a),r*f*math.sin(a)-.16*u*u; dz=-.24*math.exp(-((px)**2/.055+(py-.17)**2/.075))*min(1,u*1.6); V.append((px,py+.10*u*(1-u),max(.0,z*.98+dz)))
        g=MB(); g.add(V,[(j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i) for j in range(q) for i in range(n)]+[tuple(range(q*n,(q+1)*n))],m); [tube(g,[tuple(Vector(V[j*n+i])*1.004) for j in range(1,q)],.004,m,6) for i in(6,30,54)]; o=g.obj('nypi_bean',0,True); o.matrix_world=F@TR(x,y,.05,rot)@Matrix.Scale(k,4)
    bean(-.62,2.30,.75,1.0,wool(.66)); bean(.42,2.95,-.25,1.02,wool(.95)); s.lathe((.28,1.62,.05),[(.001,0),(.20,0),(.20,.012),(.03,.03),(.026,.30),(.05,.325),(.30,.33),(.312,.345),(.30,.36),(.001,.36)],M['nypi_ash'],56); place('chess_set',F,.28,1.62,.41,.5,.66)
    A=Matrix.Translation((-1.49,1.00,.84))@Matrix.Rotation(1.25,4,'Z')@Matrix.Rotation(.06,4,'X'); o=place('Ukulele_01',F,0,0,0,0,1.); o.matrix_world=F@A@UKE(1.95); place('boombox',F,-.30,3.72,1.004,math.pi+.1,.95); place('potted_plant_04',F,.55,3.76,1.434,.4,1.1); place('gamepad',F,-.12,2.02,.06,.9,1.)
    s.lathe((-.10,2.15,1.98),[(.001,.17),(.03,.17),(.10,.15),(.152,.09),(.165,0),(.152,-.09),(.10,-.15),(.001,-.17)],mat('nypi_moon','#ffe0b4',.6,emit=1.),40); s.rod((-.10,2.15,2.14),(-.10,2.15,DZ+DR+.02),.004,K,6); LV.append((M['nypi_moon'].node_tree.nodes['Principled BSDF'].inputs['Emission Strength'],lambda q:.55+5.2*I.smooth((lvl(q)*1.3-.15)/1.0)))
    G=[]
    for x,y,z,w_,h_,e in((-.1,2.1,2.55,1.5,3.0,56),): o=R.glow(0,0,0,w_,h_,e,(1,.80,.56)); o.matrix_world=F@Matrix.Translation((x,y,z)); G.append((o.data,e))
    o=R.spot((0,0,0),(0,0,-1),70,120,(1,.78,.52)); o.matrix_world=F@Matrix.Translation((-.10,2.15,1.78)); G.append((o.data,70)); [LV.append((l,lambda q,e=e:e*(.10+1.05*I.smooth((lvl(q)*1.25-.1)/1.0)),'energy')) for l,e in G]
    # 문: 물푸레 널을 세로로 댄 원판, 놋쇠 테, 둥근 간유리 창
    g=MB(FACE); g2=MB(FACE); Rd=DR-.022; zb=.052; x=-Rd; wd=.158; r=R_(4)
    while x<Rd-1e-6:
        x1=min(x+wd,Rd); X=np.linspace(x+.0016,x1-.0016,9); f=lambda u,R_=Rd-.034:math.sqrt(max(0,R_*R_-u*u)); up=[(u,DZ+f(u)) for u in X if abs(u)<Rd-.034]; dn=[(u,max(zb+.03,DZ-f(u))) for u in X if abs(u)<Rd-.034]
        if len(up)>1: g.prism(dn+up[::-1],.004+.0016*r.random(),.030,ash)
        x=x1
    g.prism(disc(Rd-.02,zb+.01),-.030,.004,M['nypi_navy']); O=disc(Rd,zb,120); In=disc(Rd-.036,zb+.036,120); n=len(O)
    for z0,z1 in((-.034,.038),): vs=[(x,y,z) for z in(z0,z1) for x,y in O+In]; g2.add(vs,[q for i in range(n) for j in((i+1)%n,) for q in((i,j,j+2*n,i+2*n),(n+j,n+i,n+i+2*n,n+j+2*n),(2*n+i,2*n+j,3*n+j,3*n+i),(j,i,n+i,n+j))],br)
    def annul(r0,r1,z0,z1,m,c=(0,1.52)): g2.lathe((c[0],c[1],0),[(r0,z0),(r0,z1),(r1,z1),(r1,z0)],m,88)
    for r0,t in((.46,.98),(.56,.72),(.66,.52),(.76,.05)): annul(r0,r0+.030,.024,.0325,tone(t))                                     # 상감 고리 네 줄: 도미노의 색
    annul(.30,.375,.02,.052,br); g3=MB(FACE); g3.cyl((0,1.52,.034),.302,.006,M['nypi_frost'],64)
    g2.rod((.98,.86,.085),(.98,1.52,.085),.016,br,16); [g2.rod((.98,c,.028),(.98,c,.085),.011,br,10) for c in(.94,1.44)]
    s.cyl((0,0,.034),.05,.016,br,28); s.cyl((0,0,DZ+Rd-.004),.04,.03,br,28)
    fn=lambda t:Matrix.Rotation(-door(I.lt(t,T)),4,'Z')*1.
    for q,nm,bv,sm in((g,'nypi_door',.0022,False),(g2,'nypi_doorb',.002,True),(g3,'nypi_doorg',0,False)): o=q.obj(nm,bv,sm); o.matrix_world=F; nm[-1]=='g' and o.__setitem__('lg','glow'); move(1,o,fn)
    LV.append((M['nypi_frost'].node_tree.nodes['Principled BSDF'].inputs['Emission Strength'],lambda q:.9+1.6*I.smooth(lvl(q))))
    for o_,nm,sm in((b,'nypi_den',False),(s,'nypi_dens',True),(v,'nypi_denv',True)): out(o_,nm,.005 if not sm else 0,sm)
    c=R.mb(); c.b(18.6,18.62,1,1.02,-1.3,-1.29,M['nypi_black']); o=R.out(c,'nypi_clock',0)
    def clock(t):
        x=I.lt(t,T)
        for q in LV: setattr(q[0],q[2] if len(q)>2 else 'default_value',float(q[1](x)))
        return Matrix.Identity(4)
    move(1,o,clock)
def UKE(k):
    """악기를 세워 몸통 바닥이 원점에 오게 한다(머리가 위)"""
    A_=asset('Ukulele_01'); wm=lambda o:(wm(o.parent)@o.matrix_parent_inverse if o.parent else Matrix())@o.matrix_basis; P=[wm(o)@Vector(v) for o in A_.objects if o.type=='MESH' for v in o.bound_box]; lo,hi=[Vector([f(v[i] for v in P) for i in range(3)]) for f in(min,max)]; d=hi-lo; print('우쿨렐레',[round(q,2) for q in lo],[round(q,2) for q in hi]); c=(lo+hi)/2; ax=max(range(3),key=lambda i:d[i]); th=min(range(3),key=lambda i:d[i]); u=Vector([float(i==ax) for i in range(3)]); w=Vector([float(i==th) for i in range(3)]); r=u.cross(w); return Matrix((r,-w,u)).to_4x4()@Matrix.Scale(k,4)@Matrix.Translation(-c+u*d[ax]/2)
def room2(R):
    F=R.F; b=R.mb(); s=R.mb(); gl=R.mb(); X1=R.PX[1]-.1; quiet2()
    wall(R,X1); pingpong(R,29.5,9.45,.10)
    ledwall(F,X1,8.05,11.05,.55,2.8,'nypi_motion',1.15); b.b(X1-.02,X1+.03,7.98,11.12,.48,2.87,M['nypi_black'])
    track(R); hideout(R,*domino(R))
    # 천장: 줄 맞춘 흰 선조명 몇 줄만
    for x,y,l in((31.2,9.7,3.2),(31.2,7.9,3.2),(31.2,6.1,3.2),(31.2,4.3,3.2),(27.4,17.2,3.0),(21.6,17.2,3.0),(32.8,17.2,3.0)):
        z=3.16; d=V3(1,0,0)*l/2; p=V3(x,y,z); tube(gl,[p-d,p,p+d],.014,M['nypi_soft'],12); tube(s,[p-d+V3(0,0,.028),p+d+V3(0,0,.028)],.022,M['nypi_black'],8); [s.rod(p+d*k,p+d*k+V3(0,0,3.55-z),.003,M['nypi_black'],5) for k in(-.8,.8)]; R.light(x,y,z-.04,l*.9,.08,44)
    c=R.mb(); [drape(c,u,v,.62,.04,3.25,M['nypi_vsand'],.065,.17,int(u)) for u,v in((18.4,20.3),(26.9,28.6),(32.4,34.6))]; R.out(c,'nypi_cur2',0,True)
    lockers(R); games(R)
    # 창가: 긴 벤치
    b.b(19.0,22.6,.55,1.15,.38,.44,M['r_oak']); [b.b(x,x+.05,.6,1.1,.02,.38,M['nypi_black']) for x in(19.2,20.8,22.35)]; [sector(s,(x,.85),0.001,.24,0,6.2832,.44,.50,wool(t),28) for x,t in((19.7,.72),(20.6,.98),(21.8,.05))]
    tree(R,21.7,3.0,1.45,2,M['nypi_navy']); tree(R,27.9,3.3,1.2,4,M['nypi_navy'])
    for (p,t,e,a,c) in(((31.6,8.4,3.4),(35.4,3.9,1.4),190,62,(1,.93,.85)),((31.4,3.6,3.4),(35.5,5.6,1.8),170,60,(1,.88,.78)),((27.6,9.6,3.4),(29.5,9.4,.8),110,56,(1,.93,.84)),((21.6,10.6,3.4),(24.7,7.9,1.25),210,46,(1,.92,.82)),((22.6,7.4,3.4),(23.6,10.2,.3),110,62,(1,.93,.85)),((20.8,5.6,3.4),(24.0,5.8,1.3),130,58,(1,.91,.80))): fixture(R,p,t); R.spot(p,t,e,a,c)
    wash(R,(33.6,4.2,3.4),(35.5,4.0,1.2),5,.3,120,(1,.95,.9))
    R.out(b,'nypi_r2',.004); R.out(s,'nypi_r2s',.004,True); R.out(gl,'nypi_r2g',0,True,glow=True)
def wall(R,X1):
    """클라이밍 벽: 꺾인 면 + 볼트 구멍 + 같은 색으로 이어지는 길"""
    r=R_(12); ny,nz=8,5; y0,y1,z0,z1=.6,7.75,.02,3.54; ys=np.linspace(y0,y1,ny+1); zs=np.linspace(z0,z1,nz+1); b=R.mb(); h=R.mb(); G={}
    for i in range(ny+1):
        for k in range(nz+1):
            y,z=ys[i],zs[k]; u,v=(y-y0)/(y1-y0),k/nz; dy=dz=0
            if 0<i<ny: dy=r.uniform(-.2,.2)
            if 0<k<nz: dz=r.uniform(-.14,.14)
            G[i,k]=(y+dy,z+dz,.12+1.0*v**1.3*(.25+.75*math.exp(-((u-.62)/.30)**2))+.38*math.exp(-((u-.16)/.12)**2)*(1-abs(v-.45)*1.4)+r.uniform(-.09,.16)*(.4+v))
    T=[]; mats_=['nypi_wallA','nypi_wallB','nypi_wallC']
    for i in range(ny):
        for k in range(nz):
            a,c,d,e=G[i,k],G[i+1,k],G[i+1,k+1],G[i,k+1]
            for t in(((a,c,d),(a,d,e)) if (i+k)%2 else ((a,c,e),(c,d,e))): T.append(t)
    W=lambda p:V3(X1-p[2],p[0],p[1])
    for j,t in enumerate(T):
        m='nypi_wallY' if j in(24,25,34,45) else 'nypi_wallR' if j in(52,53,63,6) else r.choice(mats_); b.add([W(p) for p in t],[(0,1,2)],M[m])
        q=[W(p) for p in t]; [b.rod(q[a],q[(a+1)%3],.004,M['nypi_navy'],5) for a in range(3)]
    for i in(0,ny): b.add([W(G[i,k]) for k in range(nz+1)]+[(X1,G[i,k][0],G[i,k][1]) for k in range(nz,-1,-1)],[tuple(range(2*nz+2))],M['r_ply1'])
    def surf(y,z):
        for t in T:
            (ay,az,ad),(by,bz,bd),(cy,cz,cd)=t; D=(by-ay)*(cz-az)-(cy-ay)*(bz-az); u=((y-ay)*(cz-az)-(cy-ay)*(z-az))/D; v=((by-ay)*(z-az)-(y-ay)*(bz-az))/D
            if u>=-1e-4 and v>=-1e-4 and u+v<=1.0001:
                n=(W(t[1])-W(t[0])).cross(W(t[2])-W(t[0])).normalized(); n=n if n.x<0 else -n; return V3(X1-(ad+u*(bd-ad)+v*(cd-ad)),y,z),n
    for y in np.arange(y0+.15,y1-.05,.22):
        for z in np.arange(.2,3.45,.22):
            q=surf(y,z)
            if q: p,n=q; h.cyl(p-n*.002,.0095,.003,M['nypi_rub'],8,axis=n)
    HC=[mat('nypi_h0','#e0b04a',.6),mat('nypi_h1','#d9644f',.6),mat('nypi_h2','#eee7da',.6),mat('nypi_h3','#17181c',.55),mat('nypi_h4','#dcd2c0',.6),mat('nypi_h5','#c9574a',.6),mat('nypi_h6','#e6dccb',.6)]
    def hold(y,z,R0,m,sq=.55):
        q=surf(y,z)
        if not q: return
        p,n=q; a=n.cross(V3(0,0,1)).normalized(); e=n.cross(a); th=r.random()*6.28; a,e=a*math.cos(th)+e*math.sin(th),e*math.cos(th)-a*math.sin(th); el=r.uniform(.6,1.); o=Vector((r.random()*50,r.random()*50,r.random()*50)); N,K=14,9; v=[]
        for j in range(K+1):
            ph=math.pi*.56*j/K
            for i in range(N): t=i*2*math.pi/N; d=V3(math.sin(ph)*math.cos(t),math.sin(ph)*math.sin(t)*el,math.cos(ph)*sq*1.25); k=R0*(1+.42*noise.noise(d*1.7+o)+.12*noise.noise(d*4+o)); d=d*k; dip=.30*R0*math.exp(-((d.x/R0-.15)**2+(d.y/R0-.35)**2)/.10); v.append(p+a*d.x+e*d.y+n*(d.z-dip*sq))
        h.add(v,[(j*N+i,j*N+(i+1)%N,(j+1)*N+(i+1)%N,(j+1)*N+i) for j in range(K) for i in range(N)],m); h.cyl(p+n*(R0*sq*.8),.007,.03,M['nypi_chrome'],8,axis=n)
    for ri in range(9):
        y=y0+.5+ri*.79; m=HC[[0,2,1,4,0,5,2,6,1][ri]]; z=.45
        while z<3.4: hold(min(max(y,y0+.15),y1-.15),z,r.choice([.055,.075,.09,.12,.15]),m,r.uniform(.45,.8)); z+=r.uniform(.24,.42); y+=r.uniform(-.34,.36)
    for _ in range(60): hold(r.uniform(y0+.2,y1-.2),r.uniform(.25,3.3),r.uniform(.025,.045),r.choice(HC),.6)
    for y,z,R0,m,dp in((2.0,2.2,.46,'nypi_wallY',.26),(2.45,1.75,.34,'nypi_wallY',.2),(4.6,1.25,.50,'nypi_wallR',.28),(6.4,2.35,.42,'nypi_white',.24),(6.75,1.2,.36,'nypi_wallR',.2),(1.0,1.0,.34,'nypi_white',.2),(3.6,2.9,.34,'nypi_wallY',.2)):
        q=surf(y,z); p,n=q; a=n.cross(V3(0,0,1)).normalized(); e=n.cross(a); t0=r.random()*6; q=[p+(a*math.cos(t0+i*2.094)+e*math.sin(t0+i*2.094))*R0*(1.15 if i==0 else .85)-n*.03 for i in range(3)]+[p+n*dp+a*R0*.12]; b.add(q,[(0,1,3),(1,2,3),(2,0,3)],M[m])
        for i in range(3): c=(q[i]+q[(i+1)%3]+q[3])/3; nn=(q[(i+1)%3]-q[i]).cross(q[3]-q[i]).normalized(); nn=nn if nn.dot(n)>0 else -nn; h.cyl(c-nn*.002,.0095,.004,M['nypi_rub'],8,axis=nn); hold_=0
    R.out(b,'nypi_wall',0); R.out(h,'nypi_holds',0,True)
    c=R.mb()        # 두꺼운 매트
    for i in range(3): a,e=y0-.05+i*2.42,y0-.05+(i+1)*2.42; c.b(X1-2.75,X1-1.38,a+.012,e-.012,.02,.34,M['nypi_vinyl']); c.b(X1-1.36,X1-.02,a+.012,e-.012,.02,.34,M['nypi_vinyl'])
    R.out(c,'nypi_mat',.045,True); c=R.mb(); c.b(X1-2.765,X1-2.75,y0+.0,y0+7.2,.15,.20,lac(1)); [c.b(X1-2.768,X1-2.745,y0+.9+i*2.42,y0+1.2+i*2.42,.16,.25,M['nypi_black']) for i in range(3)]; R.out(c,'nypi_matl',.003)
def pingpong(R,x,y,rot):
    T=TR(x,y,.02,rot); b=MB(); s=MB(); W,K=M['nypi_white'],M['nypi_black']; top=satin('nypi_ttop','#24397e',.34,.2)
    b.box((0,0,.745),(2.74,1.525,.03),top); [b.box((0,sy*.7525,.7605),(2.74,.02,.0012),W) for sy in(-1,1)]; [b.box((sx*1.36,0,.7605),(.02,1.525,.0012),W) for sx in(-1,1)]; b.box((0,0,.7605),(2.74,.004,.0012),W); b.box((0,0,.70),(2.5,1.2,.06),K)
    for sx in(-1,1):
        for sy in(-1,1): b.add([(sx*.95,sy*.12,.70),(sx*.72,sy*.12,.70),(sx*.98,sy*.56,0),(sx*1.16,sy*.56,0),(sx*.95,sy*.05,.70),(sx*.72,sy*.05,.70),(sx*.98,sy*.49,0),(sx*1.16,sy*.49,0)],[(0,1,2,3),(4,5,6,7),(0,3,7,4),(1,2,6,5),(2,3,7,6)],M['r_oak'])
    b.box((0,0,.10),(1.9,.05,.05),M['r_oak'])
    for sy in(-1,1): s.rod((0,sy*.90,.745),(0,sy*.90,.915),.008,M['nypi_chrome'],10); b.box((0,sy*.83,.745),(.05,.16,.02),K)
    b.box((0,0,.908),(.012,1.8,.014),W); [b.box((0,q,.836),(.0015,.0022,.135),K) for q in np.arange(-.89,.9,.022)]; [b.box((0,0,z),(.0015,1.8,.0022),K) for z in np.arange(.77,.90,.022)]
    for (px,py,a,m) in((-.95,.3,.5,'nypi_h1'),(1.0,-.32,2.6,'nypi_h3')): c,q=math.cos(a),math.sin(a); s.cyl((px,py,.7615),.078,.013,M.get(m) or mat(m,'#ff5a44',.55),36); b.box((px-.12*c,py-.12*q,.770),(.1,.028,.022),M['r_oak'],a)
    for px,py in((-.72,.1),(.6,.35),(.75,.28)): s.sph((px,py,.781),.02,mat('nypi_ball','#fff3dc',.35),10)
    put_obj(R,b,'nypi_tt',T,.003,False); put_obj(R,s,'nypi_tts',T,0,True)
def lockers(R):
    """왼쪽 벽: 색이 이어지는 사물함"""
    b=R.mb(); s=R.mb(); r=R_(5); x0,w,h=19.3,.40,.70; n=38; y=YW-.05
    b.b(x0-.03,x0+n*w+.03,y-.5,y,.02,.12,M['nypi_black']); b.b(x0-.03,x0+n*w+.03,y-.52,y,2.22,2.26,M['r_oak'])
    for i in range(n):
        for k in range(3):
            x,z=x0+i*w,.12+k*h; op=(i*7+k*3)%29==0; m=lac(.02+.96*((i+.6*k+r.uniform(-.5,.5))/(n+1))); b.b(x+.004,x+w-.004,y-.5,y,z+.004,z+h-.004,m if not op else M['nypi_black'])
            [b.b(x+.1,x+w-.1,y-.503,y-.499,z+h-.1-q*.028,z+h-.09-q*.028,M['nypi_black']) for q in range(3)]; s.cyl((x+w-.07,y-.5,z+h*.5),.017,.022,M['nypi_brass'],16,axis=V3(0,-1,0))
    for i,(k,x,z,a,sc) in enumerate((('boombox',21.0,2.265,math.pi,1.),('football',24.4,2.262,0,1.),('potted_plant_02',26.4,2.36,0,.8),('gaming_console',29.0,2.30,math.pi,1.1),('potted_plant_04',32.0,2.265,0,1.4),('vintage_video_camera',33.0,2.265,math.pi,1.6))): place(k,R.F,x,y-.26,z,a,sc,only='football_inflated' if k=='football' else None)
    [books(R,x,y-.26,2.262,0,n,1.,k) for x,n,k in((30.4,16,20),(23.2,12,44),(27.6,9,62))]
    wash(R,(27,17.6,3.3),(27,19.2,1.1),14,.2,170,(1,.92,.84)); R.out(b,'nypi_lock',.004); R.out(s,'nypi_locks',0,True)
def games(R):
    """보드 게임 자리"""
    F=R.F; b=R.mb(); s=R.mb()
    for j,(x,t) in enumerate(((22.2,.72),(26.6,.98),(31.0,.08))):
        c=R.mb(); blob(c,(x,16.7),1.55,1.25,.0203,wool(t),j+7,h=.018); R.out(c,'nypi_rug',.006); s.lathe((x,16.7,.03),[(.001,0),(.3,0),(.3,.015),(.045,.04),(.035,.62),(.08,.67),(.44,.675),(.455,.69),(.44,.71),(.001,.71)],M['nypi_terrL'],64)
        for i in range(3): a=i*2.094+.5+j; tulip(R,x+1.0*math.cos(a),16.7+.95*math.sin(a),a+math.pi/2,M['nypi_white'],M[['nypi_vcor','nypi_vyel','nypi_vcob'][(i+j)%3]],.04)
        if j<2: place('chess_set',F,x,16.7,.74,.3+j,.8)
        else: place('classic_laptop',F,x-.1,16.75,.74,.6,.5); place('gamepad',F,x+.2,16.5,.74,1,.8)
        R.glow(x,16.7,2.9,.8,.8,30,(1,.9,.78))
    R.out(b,'nypi_gm',.004) if b.v else None; R.out(s,'nypi_gms',0,True)
# ---------- 3. 보호·복지연구본부: 마음과 참여 ----------
CC=(45.4,6.1)
def cloud(R,x0,x1,y0,y1):
    """등고선처럼 겹친 구름 천장: 판 사이 간접광"""
    st=.07; nx,ny=int((x1-x0)/st),int((y1-y0)/st); X=np.linspace(x0,x1,nx+1); Y=np.linspace(y0,y1,ny+1); gx,gy=np.meshgrid(X,Y,indexing='ij'); rng=np.random.default_rng(14); f=np.zeros_like(gx)
    for _ in range(16): wl=rng.uniform(2.3,6.0); a=rng.random()*6.28; f+=np.sin((gx*math.cos(a)+gy*math.sin(a))*2*math.pi/wl+rng.random()*6.28)*(wl/6)**.8
    f=f/f.std()*.21+.36
    for (cx,cy,s,a) in((CC[0],CC[1],2.0,.62),(39.4,4.2,1.5,.30),(50.2,3.2,1.6,.34),(50.0,9.6,1.4,.22),(41.0,8.8,1.2,.18),(42.5,17.4,1.8,.34),(49.0,17.2,1.9,.36)): f+=a*np.exp(-((gx-cx)**2+(gy-cy)**2)/(2*s*s))
    f-=.30*np.exp(-((gy-13)/1.5)**4); K=8
    def small(mask,lim=170):
        """작은 섬(칸 수 lim 미만)만 골라낸다"""
        seen=~mask; out=np.zeros_like(mask); nx_,ny_=mask.shape
        for i0,j0 in zip(*np.nonzero(mask)):
            if seen[i0,j0]: continue
            st_=[(i0,j0)]; seen[i0,j0]=True; q=[]
            while st_:
                i,j=st_.pop(); q.append((i,j))
                for a,c in((i+1,j),(i-1,j),(i,j+1),(i,j-1)):
                    if 0<=a<nx_ and 0<=c<ny_ and not seen[a,c]: seen[a,c]=True; st_.append((a,c))
            if len(q)<lim:
                for a,c in q: out[a,c]=True
        return out
    for k in range(1,K+1): T=.10+.105*k; f[small(f>T)]=T-.02; f[small(f<=T)]=T+.045
    b=R.mb(); gl=R.mb(); zz=lambda k:3.235-.083*k
    gr=np.maximum(np.hypot(*np.gradient(f,st)),.02)
    def poly(T,off=0):
        """각 칸에서 f>T 부분만 잘라 낸 다각형 + 경계 선분"""
        P=[];S=[]; g=(f-T)/gr-off if off else f-T; full=(g[:-1,:-1]>0)&(g[1:,:-1]>0)&(g[1:,1:]>0)&(g[:-1,1:]>0); some=((g[:-1,:-1]>0)|(g[1:,:-1]>0)|(g[1:,1:]>0)|(g[:-1,1:]>0))&~full
        for i in range(nx):
            j=0; F_=full[i]
            while j<ny:
                if F_[j]:
                    q=j
                    while q<ny and F_[q]: q+=1
                    P.append([(X[i],Y[j]),(X[i+1],Y[j]),(X[i+1],Y[q]),(X[i],Y[q])]); j=q
                else: j+=1
        for i,j in zip(*np.nonzero(some)):
            c=[(X[i],Y[j],g[i,j]),(X[i+1],Y[j],g[i+1,j]),(X[i+1],Y[j+1],g[i+1,j+1]),(X[i],Y[j+1],g[i,j+1])]; o=[]; e=[]
            for a,d in zip(c,c[1:]+c[:1]):
                if a[2]>0: o.append(a[:2])
                if (a[2]>0)!=(d[2]>0): t=a[2]/(a[2]-d[2]); p=(a[0]+(d[0]-a[0])*t,a[1]+(d[1]-a[1])*t); o.append(p); e.append(p)
            if len(o)>2: P.append(o)
            if len(e)>=2: S.append((e[0],e[1])); len(e)==4 and S.append((e[2],e[3]))
        return P,S
    ed=['#5f63f0','#8d78ee','#d08cc0','#f0a090','#f6b48c','#fac79c','#ffd9b4','#ffeacf']
    for k in range(1,K+1):
        T=.10+.105*k; z=zz(k); P,S=poly(T); tint=k/K; c=[a*(1-tint)+d*tint for a,d in zip((.90,.84,.88),(.95,.93,.90))]; m=mat(f'nypi_cl{k}','#ffffff',.8); m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(*c,1)
        for zz_,rev in((z,1),(z+.028,0)):
            v=[];fc=[]
            for p in P: n=len(v); v+=[(a,d,zz_) for a,d in p]; fc.append(tuple(range(n,n+len(p)))[::-1 if rev else 1])
            b.add(v,fc,m)
        v=[];fc=[]
        for p,q in S: n=len(v); v+=[(*p,z),(*q,z),(*q,z+.028),(*p,z+.028)]; fc.append((n,n+1,n+2,n+3))
        b.add(v,fc,m); _,S2=poly(T,.075); v=[];fc=[]
        for p,q in S2: n=len(v); v+=[(*p,z+.032),(*q,z+.032),(*q,z+.052),(*p,z+.052)]; fc.append((n,n+1,n+2,n+3))
        h=mat(f'nypi_cove{k}',ed[k-1],.5,emit=[3.6,2.9,2.1,1.7,1.7,1.8,2.1,2.4][k-1]); gl.add(v,fc,h)
    b.b(x0,x1,y0,y1,3.235,3.255,M['nypi_sky']); R.out(b,'nypi_cloud',0); R.out(gl,'nypi_cloudg',0,glow=True); return X,Y,f
def egg(R,x,y,rot,mo,mi,ph=0,zc=1.32,ceil=2.75):
    """매달린 알 의자: 도장 껍데기, 누빔 안감, 황동 테"""
    D=(.60,.56,.84); f0=.98; g=shellseat(D,f0,.10,mo,mi,13,156,.10,30,.050); ax=Matrix.Rotation(.10,3,'X'); rim=[]
    for i in range(96): t=i*2*math.pi/96; p=ax@V3(math.sin(f0-.02)*math.cos(t),math.cos(f0-.02),math.sin(f0-.02)*math.sin(t)); rim.append((p.x*D[0]*1.006,p.y*D[1]*1.006,p.z*D[2]*1.006))
    tube(g,rim,.0095,M['nypi_brass'],10,True)
    g.lathe((0,.0,-.62),[(.001,.215),(.20,.21),(.31,.185),(.365,.135),(.375,.08),(.34,.02),(.001,-.02)],mi,64)
    g.lathe((0,-.08,.79),[(.001,.10),(.022,.10),(.03,.07),(.07,.045),(.10,.0),(.001,-.02)],M['nypi_brass'],40); g.rod((0,-.08,.87),(0,-.08,ceil-zc),.007,M['nypi_brass'],10)
    g.v=[(a,b_+.08,c) for a,b_,c in g.v]; put_obj(R,g,'nypi_egg',TR(x,y,zc,rot)@Matrix.Rotation(.09*math.sin(2.75+ph),4,'Z'))
    c,q=math.cos(rot),math.sin(rot); T=lambda a,b_:(x+a*c-b_*q,y+a*q+b_*c); pm=[wool(.05),cream(),wool(.7),wool(.98)][int(ph*1.3)%4]; pillow(R,*T(.10,-.24),zc-.44,rot-.22,pm,.44,1.12); pillow(R,*T(-.13,-.10),zc-.44,rot+.3,cream() if pm is not cream() else wool(.7),.36,1.05); R.spot((*T(0,.30),zc+.55),(*T(0,-.1),zc-.3),9,110,(1,.84,.64))
def room3(R):
    F=R.F; b=R.mb(); s=R.mb(); gl=R.mb(); r=R_(41); X0,X1=R.PX[1]+.12,R.END-.13; cx,cy=CC
    CLD[:]=cloud(R,X0,X1,.35,YW-.05); oaklight()
    # 둥근 대화 소파: 세로 골
    prof=[(1.56,.10),(1.53,.16),(1.53,.35),(1.56,.42),(1.66,.455),(1.98,.455),(2.07,.50),(2.11,.68),(2.16,.80),(2.27,.85),(2.38,.80),(2.42,.70),(2.42,.14),(2.38,.10)]; so=cream()
    for a0,a1 in((math.radians(150),math.radians(284)),(math.radians(312),math.radians(476))):
        g=MB(); n=int((a1-a0)*2/.016); R_s=[]; pt=(a1-a0)/round((a1-a0)*2/.21)
        for i in range(n+1):
            a=a0+(a1-a0)*i/n; u=abs(math.sin((a-a0)/pt*math.pi))**.5; e=min(1,min(i,n-i)/14)**.5; row=[]
            for q,z in prof: k=(z>.12); q2=q-(.040*(u-1))*(-1 if q<2.2 else 1)*k; z2=z+.030*(u-1)*(z>.4); row.append(((q2-1.95)*(.92+.08*e)+1.95,(z2-.1)*(.95+.05*e)+.1))
            R_s.append([(q*math.cos(a),q*math.sin(a),z) for q,z in row])
        loft(g,R_s,so); g.add(R_s[0]+R_s[-1],[tuple(range(len(prof))),tuple(range(2*len(prof)-1,len(prof)-1,-1))],so); put_obj(R,g,'nypi_sofa',TR(cx,cy,.02)); q=MB(); sector(q,(0,0),1.66,2.28,a0+.03,a1-.03,0,.1,M['nypi_black'],40); put_obj(R,q,'nypi_sofab',TR(cx,cy,.02),0,False)
    for a,t in((2.95,.68),(3.18,None),(4.45,.05),(5.7,.68),(6.3,.98),(7.45,.05),(7.68,.68)): pillow(R,cx+1.93*math.cos(a),cy+1.93*math.sin(a),.46,a-math.pi/2+math.pi+math.pi,cream() if t is None else wool(t),.44,1.2)
    c=R.mb(); blob(c,(cx-1.0,cy+.5),5.0,3.85,.0205,cream(),6,-.25,120,.016); R.out(c,'nypi_rug3',.007); c=R.mb(); blob(c,tuple(spotp(5.24,1.55))[:2],2.0,1.15,.037,boucle('nypi_sand','#d9b98c'),9,math.atan2(CR.y,CR.x),96,.012); blob(c,(cx+.1,cy-.0),3.0,2.8,.0355,boucle('nypi_rust','#c98a63'),3,.3,120,.012); R.out(c,'nypi_rug4',.006)
    shelter(R)
    s.lathe((cx,cy,.04),[(.001,.38),(.56,.38),(.59,.36),(.59,.02),(.56,0)],M['nypi_terrP'],72); books(R,cx+.2,cy-.12,.43,.6); place('ceramic_vase_01',F,cx+.12,cy+.24,.42,0,.75)
    s.lathe((39.55,7.35,.04),[(.001,0),(.17,0),(.17,.012),(.02,.03),(.015,.46),(.21,.47),(.22,.48),(.21,.49),(.001,.49)],M['nypi_brass'],56); place('potted_plant_04',F,39.6,7.35,.53,0,1.0)
    # 알 의자
    egg(R,39.7,16.6,-.5,M['nypi_white'],wool(.98),0); egg(R,48.9,9.5,1.75,M['nypi_white'],wool(.70),1); egg(R,50.2,7.2,1.45,lac(.98),cream(),2.2); egg(R,49.6,2.9,.95,lac(.03),wool(.96),3.3)
    # 끝벽: 떠오르는 해 + 구름 능선
    sy,sz=6.0,1.72; g=MB(); g.lathe((0,0,0),[(.001,.0),(1.32,.0),(1.34,-.02),(1.34,-.06)],M['nypi_sun'],160); T=Matrix.Translation((X1-.16,sy,sz))@Matrix(((0,0,-1,0),(0,1,0,0),(1,0,0,0),(0,0,0,1)))
    g=MB(); n=160; P=[(0,1.34*math.cos(i*2*math.pi/n),1.34*math.sin(i*2*math.pi/n)) for i in range(n)]; g.add(P+[(.05,y,z) for _,y,z in P],[tuple(range(n))]+[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)],M['nypi_sun']); put_obj(R,g,'nypi_sun',Matrix.Translation((X1-.16,sy,sz)),0,False,True)
    q=[(X1-.06,sy+1.26*math.cos(a),sz+1.26*math.sin(a)) for a in np.linspace(0,2*math.pi,120,endpoint=False)]; tube(gl,q,.016,neon(.84,5.),8,True)
    oakwall(R,X1)
    for j,(dx,m,base,amp) in enumerate(((.30,'nypi_rg0',.92,.30),(.44,'nypi_rg1',.66,.26),(.58,'nypi_rg2',.40,.22))):
        boucle(m,['#c9a27c','#dcc3a2','#ece0cc'][j]); Y=np.linspace(.5,18.36,260); Z=[base+amp*(.55*abs(math.sin(y*.83+j*1.4))**.8+.45*abs(math.sin(y*1.55+j*2.3))**.8) for y in Y]; g=R.mb(); k=len(Y); x=X1-dx
        g.add([(x,y,.02) for y in Y]+[(x,y,z) for y,z in zip(Y,Z)]+[(x+.05,y,z) for y,z in zip(Y,Z)]+[(x+.05,y,.02) for y in Y],[(q*k+i,q*k+i+1,(q+1)*k+i+1,(q+1)*k+i) for q in range(3) for i in range(k-1)],M[m]); g.b(44.,44.02,.6,.62,-1.3,-1.29,M['nypi_black']); R.out(g,'nypi_ridge',0,True); tube(gl,[(x+.075,y,z-.07) for y,z in zip(Y,Z)],.007,neon([.80,.88,.95][j],1.6),6)
    wash(R,(43.5,16.4,2.6),(44.5,12.6,0),9,1.2,55,(1,.93,.84)); wash(R,(38.2,5.0,2.5),(40.5,4.5,0),2.0,2.0,22,(1,.95,.88))
    inlay(R); niches(R); c=R.mb(); drape(c,37.4,41.2,.66,.04,3.05,M['nypi_sheer'],.05,.2,2); drape(c,45.6,47.4,.66,.04,3.05,M['nypi_sheer'],.05,.2,5); drape(c,49.0,52.2,.66,.04,3.05,M['nypi_sheer'],.05,.2,8); R.out(c,'nypi_sheerc',0,True)
    tree(R,38.4,2.0,1.2,1,lac(.03)); tree(R,51.45,9.95,1.2,3,lac(.7)); tree(R,42.9,3.6,.95,2,M['nypi_white'],'_c')
    window_light(R)
    R.out(b,'nypi_r3',.004); R.out(s,'nypi_r3s',0,True); R.out(gl,'nypi_r3g',0,True,glow=True)
# 동작(12초): 비가 새는 틈. 두 우산 사이로 빗방울이 작은 의자까지 내려온다. 접혀 있던 노란 우산이 내려와 펴지면 빗방울이 우산 위로 밀려 올라가고 그 아래만 따뜻해진다
CF=V3(8.9,-6.1,0).normalized(); CR=V3(CF.y,-CF.x,0); spotp=lambda d,l,z=0.:V3(37.5,13.0,0)+CF*d+CR*l+V3(0,0,z)          # 카메라에서 앞으로 d, 오른쪽으로 l
UL=.86; UA=[(5.42,.10,2.06,.95,'cob',.2),(5.10,2.98,2.10,.95,'cor',.5)]; UC=(5.24,1.55); UZ=(2.52,2.27); PH2=7.1; CLD=[]                     # 우산 살 길이, 두 우산(앞, 옆, 꼭대기 높이, 펴진 정도, 색, 돌림), 셋째 우산 자리와 높이, 정지 화면의 이야기 시각
def rib(a,n=17):
    """펴진 정도 a → 살 하나의 (반지름, 높이). 꼭대기가 0"""
    L=np.linspace(0,1,n); op=np.radians(82-40*L**1.25); cl=np.radians(2.6+1.2*(1-L)); th=cl+(op-cl)*a; m=(th[1:]+th[:-1])/2; d=UL/(n-1); return np.concatenate([[0],np.cumsum(np.sin(m)*d)])+.012,-np.concatenate([[0],np.cumsum(np.cos(m)*d)])
def umbv(a,nl=17,nv=11,N=8):
    """우산 한 벌의 점(접힘 0 → 펴짐 1). 면의 짜임은 늘 같다: 천 여덟 폭, 살, 받침살, 미끄럼쇠"""
    rh,z=rib(a,nl); be=math.pi/N; V=[]; ls=np.linspace(0,1,nl); fold=(1-a)**1.4
    for g in range(N):
        for i in range(nl):
            for v in np.linspace(-1,1,nv):
                q=1-v*v; l=ls[i]*(1-.055*q); r=np.interp(l,ls,rh); h=np.interp(l,ls,z); f=v*be; k=math.cos(be)/math.cos(f)*(1-.012*a*q*math.sin(math.pi*ls[i])-.42*fold*q*min(1,ls[i]*3)); an=(g+.5)*2*be+f; V.append((r*k*math.cos(an),r*k*math.sin(an),h+.004-.012*a*q*math.sin(math.pi*ls[i])))
    def pole(P,r,n=6):
        P=[Vector(p) for p in P]
        for i,p in enumerate(P):
            d=(P[min(i+1,len(P)-1)]-P[max(i-1,0)]).normalized(); u=d.cross(V3(0,0,1) if abs(d.z)<.9 else V3(0,1,0)).normalized(); w=d.cross(u); V.extend(tuple(p+(u*math.cos(q*2*math.pi/n)+w*math.sin(q*2*math.pi/n))*r) for q in range(n))
    im=8; rm,zm=rh[im],z[im]; S=.40; zr=zm-math.sqrt(max(1e-4,S*S-max(0,rm-.02)**2))
    for g in range(N):
        an=g*2*be; c,s=math.cos(an),math.sin(an); pole([((rh[i]-.004)*c,(rh[i]-.004)*s,z[i]-.004) for i in range(nl)]+[((rh[-1]+.012)*c,(rh[-1]+.012)*s,z[-1]-.008)],.0036); pole([(.018*c,.018*s,zr),((rm-.004)*c,(rm-.004)*s,zm-.006)],.0030)
    pole([(0,0,zr-.05),(0,0,zr+.02)],.020,12); return V
def umbf(nl=17,nv=11,N=8):
    F=[]; mi=[]
    for g in range(N): o=g*nl*nv; F+=[(o+i*nv+j,o+i*nv+j+1,o+(i+1)*nv+j+1,o+(i+1)*nv+j) for i in range(nl-1) for j in range(nv-1)]; mi+=[0]*((nl-1)*(nv-1))
    o=N*nl*nv
    def pole(k,n=6):
        nonlocal o; f=[(o+i*n+j,o+i*n+(j+1)%n,o+(i+1)*n+(j+1)%n,o+(i+1)*n+j) for i in range(k-1) for j in range(n)]+[tuple(range(o+n-1,o-1,-1)),tuple(range(o+(k-1)*n,o+k*n))]; F.extend(f); mi.extend([1]*len(f)); o+=k*n
    for g in range(N): pole(nl+1); pole(2)
    pole(2,12); return F,mi
def silk(k,col):
    """우산 천: 빛이 비쳐 드는 촘촘한 직물"""
    if k in M: return M[k]
    m=mat(k,col,.55,spec=.35); N,p=nt(m); v=N.n('ShaderNodeTexCoord').outputs['Object']; c=hexc(col); f=N.noise(v,3.,4,.6); cc=N.mix(f,tuple(q*.80 for q in c[:3])+(1,),tuple(min(1,q*1.12) for q in c[:3])+(1,)); N.t.links.new(cc,p.inputs['Base Color']); p.inputs['Sheen Weight'].default_value=.25; N.t.links.new(N.n('ShaderNodeBump',Strength=.25,Distance=.001,Height=N.noise(v,420,2)).outputs[0],p.inputs['Normal']); o=[n for n in m.node_tree.nodes if n.type=='OUTPUT_MATERIAL'][0]; N.t.links.new(N.n('ShaderNodeMixShader',i0=.48,i1=p.outputs[0],i2=N.n('ShaderNodeBsdfTranslucent',Color=tuple(min(1,q*1.25+.02) for q in c[:3])+(1,)).outputs[0]).outputs[0],o.inputs[0]); return m
def umbrella(R,name,m,keys=(1.,)):
    F,mi=umbf(); me=bpy.data.meshes.new(name); me.from_pydata(umbv(keys[-1]),[],F); me.materials.append(m); me.materials.append(M['nypi_steel']); me.polygons.foreach_set('material_index',mi); me.shade_smooth(); me.update(); o=bpy.data.objects.new(name,me); bpy.context.scene.collection.objects.link(o)
    if len(keys)>1:
        o.shape_key_add(name='b')
        for a in keys: k=o.shape_key_add(name=f'{a:.3f}'); k.data.foreach_set('co',np.array(umbv(a),'f4').ravel()); k.value=0
    g=MB(); g.rod((0,0,-.80),(0,0,.02),.0065,M['nypi_steel'],12); g.lathe((0,0,0),[(.030,-.006),(.026,.010),(.010,.018),(.007,.075),(.001,.080)],M['nypi_steel'],20); w=M['nypi_oakl']; J=[(0,0,-.74),(0,0,-.90)]+[(.042-.042*math.cos(q),0,-.90-.042*math.sin(q)) for q in np.linspace(.2,math.pi+.35,14)]; tube(g,J,.0125,w,12); g.lathe((0,0,-.76),[(.0128,-.004),(.0142,-.004),(.0142,.022),(.0128,.022)],M['nypi_brass'],20); q=g.obj(name+'p',0,True); return o,q
def backpack(R,x,y,z,rot,tl=.16):
    """작은 책가방: 캔버스 천, 앞주머니, 지퍼, 어깨끈"""
    m=mat('nypi_canv','#2243b8',.85); N,p=nt(m); v=N.n('ShaderNodeTexCoord').outputs['Object']; f=N.noise(v,9,5,.65); N.t.links.new(N.mix(f,hexc('#1a358f'),hexc('#3459d2')),p.inputs['Base Color']); N.t.links.new(N.n('ShaderNodeBump',Strength=.45,Distance=.0012,Height=N.noise(v,300,2)).outputs[0],p.inputs['Normal']); p.inputs['Sheen Weight'].default_value=.2; b=MB(); s=MB(); k=M['nypi_rub']
    def lf(S,mm,n=48,pw=4.2):
        Q=[]; e=2/pw
        for zz,cy,rx,ry in S: Q.append([(rx*math.copysign(abs(math.cos(a))**e,math.cos(a)),cy+ry*math.copysign(abs(math.sin(a))**e,math.sin(a)),zz) for a in np.arange(n)*2*math.pi/n])
        loft(b,Q,mm); b.add(Q[0]+Q[-1],[tuple(range(n)),tuple(range(2*n-1,n-1,-1))],mm)
    lf([(0,0,.115,.062),(.012,0,.140,.080),(.05,0,.150,.088),(.20,0,.150,.086),(.31,.0,.143,.080),(.37,.004,.122,.066),(.395,.008,.085,.044),(.402,.010,.04,.020)],m); lf([(.03,.082,.095,.020),(.045,.090,.112,.034),(.12,.092,.114,.036),(.19,.088,.108,.030),(.212,.080,.090,.012)],m)
    tube(s,[(-.118+.236*u,.123-.020*(2*u-1)**6,.168) for u in np.linspace(0,1,24)],.0032,M['nypi_brass'],8); tube(s,[(.151*math.sin(a),.012,.20+.192*math.cos(a)) if abs(a)<1.2 else (.152*math.copysign(1,a),.012,.20+.192*math.cos(a)) for a in np.linspace(-1.9,1.9,40)],.0042,k,8); tube(s,[(-.045+.09*u,-.02,.398+.035*math.sin(math.pi*u)) for u in np.linspace(0,1,14)],.007,k,8)
    for sx in(-1,1): Q=[(sx*(.055+.03*math.sin(math.pi*u)),-.078-.055*math.sin(math.pi*u)**.8,.375-.33*u) for u in np.linspace(0,1,24)]; loft(b,[[(a-.022,c,d),(a+.022,c,d),(a+.022,c-.010,d),(a-.022,c-.010,d)] for a,c,d in Q],m)
    T=Matrix.Translation((x,y,z))@Matrix.Rotation(rot,4,'Z')@Matrix.Rotation(tl,4,'X'); put_obj(R,b,'nypi_bag',T,.004); put_obj(R,s,'nypi_bags',T)
def kidchair(R,x,y,z,rot):
    b=MB(); w=M['nypi_oakl']; c=lac(.98); hs=.345
    b.box((0,0,hs),(.35,.33,.022),w)
    for sx in(-1,1):
        b.rod((sx*.155,.145,0),(sx*.140,.130,hs),.0125,w,14); b.rod((sx*.160,-.165,0),(sx*.142,-.140,hs),.0125,w,14); b.rod((sx*.142,-.140,hs),(sx*.150,-.205,.665),.0120,w,14); b.rod((sx*.150,.138,.14),(sx*.153,-.155,.14),.008,w,12)
    b.rod((-.15,-.155,.17),(.15,-.155,.17),.008,w,12); P=[(sx_*.155,-.200+.012*(1-sx_*sx_),0) for sx_ in np.linspace(-1,1,13)]
    for z0,h in((.575,.085),(.470,.045)): loft(b,[[(a,c_,z0),(a,c_+.013,z0),(a,c_+.013+(.0),z0+h),(a,c_,z0+h)] for a,c_,_ in P],w); b.add([(P[0][0],P[0][1],z0),(P[0][0],P[0][1]+.013,z0),(P[0][0],P[0][1]+.013,z0+h),(P[0][0],P[0][1],z0+h)],[(0,1,2,3)],w); b.add([(P[-1][0],P[-1][1],z0),(P[-1][0],P[-1][1]+.013,z0),(P[-1][0],P[-1][1]+.013,z0+h),(P[-1][0],P[-1][1],z0+h)],[(3,2,1,0)],w)
    put_obj(R,b,'nypi_kchair',Matrix.Translation((x,y,z))@Matrix.Rotation(rot,4,'Z'),.003)
def ceilz(x,y):
    X,Y,f=CLD; i=int(np.clip((x-X[0])/(X[1]-X[0]),0,len(X)-1)); j=int(np.clip((y-Y[0])/(Y[1]-Y[0]),0,len(Y)-1)); k=int(sum(f[i,j]>.10+.105*q for q in range(1,9))); return 3.235-.083*k if k else 3.235
def opened(t):
    """시각 → (펴진 정도, 꼭대기 높이, 따뜻한 빛 0..1)"""
    x=(I.lt(t,ACT[2])+PH2)%ACT[2]; s=lambda a,b:I.smooth((x-a)/(b-a)); return .02+.98*(s(.9,4.4)-s(9.5,11.8)),UZ[0]+(UZ[1]-UZ[0])*(s(3.3,5.6)-s(8.5,10.3)),s(3.4,6.0)-s(8.6,10.6)
def dropmat(m):
    """유리 빗방울: 위는 짙은 파랑, 아래로 갈수록 빛이 모이고, 가장자리는 어둡게 꺾인다"""
    N,p=nt(m); o=[n for n in m.node_tree.nodes if n.type=='OUTPUT_MATERIAL'][0]; z=N.n('ShaderNodeSeparateXYZ',i0=N.n('ShaderNodeNewGeometry').outputs['Normal']).outputs[2]; f=N.n('ShaderNodeLayerWeight',Blend=.35).outputs['Facing']
    c=N.ramp(N.math('ADD',N.math('MULTIPLY',z,.5),.5),[(0,'#f4f9ff'),(.22,'#bcd3ff'),(.55,'#4f78ee'),(1,'#1c3cc4')]); N.t.links.new(N.mix(N.math('POWER',f,1.6),c,hexc('#17309c')),p.inputs['Emission Color']); p.inputs['Emission Strength'].default_value=.80; p.inputs['Base Color'].default_value=(.04,.07,.2,1); p.inputs['Roughness'].default_value=.03
    N.t.links.new(N.n('ShaderNodeMixShader',i0=N.math('MINIMUM',N.math('ADD',.66,N.math('MULTIPLY',f,.6)),1),i1=N.n('ShaderNodeBsdfTransparent',Color=(.80,.88,1,1)).outputs[0],i2=p.outputs[0]).outputs[0],o.inputs[0]); m.cycles.emission_sampling='NONE'
def grazer(R,X1):
    """나무 살 벽을 위에서 훑는 빛: 밤에도 결이 보이게"""
    for y in(3.2,7.2,11.2,15.2): wash(R,(X1-.55,y,3.02),(X1-.05,y,1.1),3.4,.10,34,(1,.80,.56),'int')
def shelter(R):
    oaklight(); mat('nypi_steel','#c9ccd2',.22,1); dropmat(mat('nypi_drop','#cfe0ff',.03,emit=.6,coat=1.)); m=M['nypi_drop']
    S={'cob':silk('nypi_silkb','#2347d6'),'cor':silk('nypi_silkr','#f0553c'),'yel':silk('nypi_silky','#ffb81e')}; wire=R.mb(); PR=[]
    for i,(d,l,z,a,c,r_) in enumerate(UA):
        q=spotp(d,l,z); o,h=umbrella(R,f'nypi_umb{i}',S[c],(a,)); T=R.F@Matrix.Translation(q)@Matrix.Rotation(r_,4,'Z'); o.matrix_world=T; h.matrix_world=T@Matrix.Rotation([2.4,-.5][i],4,'Z'); wire.rod(q+V3(0,0,.07),(q.x,q.y,ceilz(q.x,q.y)+.01),.0022,M['nypi_steel'],6); wire.lathe((q.x,q.y,ceilz(q.x,q.y)-.012),[(.001,0),(.030,0),(.034,.012)],M['nypi_brass'],20); PR.append((q,*rib(a)))
    # 셋째 우산: 노랑. 접힌 채 천장 가까이 매달려 있다가 내려와 펴진다
    KY=(0,.12,.25,.4,.55,.7,.85,1.); o,h=umbrella(R,'nypi_umb2',S['yel'],KY); kb=o.data.shape_keys.key_blocks; c0=spotp(*UC); hy=MB(); hy.rod((0,0,.07),(0,0,1.0),.0022,M['nypi_steel'],6); w=hy.obj('nypi_umb2w'); T0=R.F@Matrix.Translation(c0)
    for q in(o,h,w): q.matrix_world=T0
    def body(t):
        a,z,_=opened(t); a=(a-.02)/.98; k=min(len(KY)-2,max(0,int(np.searchsorted(KY,a,'right'))-1)); u=(a-KY[k])/(KY[k+1]-KY[k])
        for j in range(len(KY)): kb[j+1].value=(1-u if j==k else u if j==k+1 else 0.)
        return Matrix.Translation((0,0,z))@Matrix.Rotation(.35,4,'Z')
    move(2,o,body); move(2,h,lambda t:Matrix.Translation((0,0,opened(t)[1]))@Matrix.Rotation(.9,4,'Z')); move(2,w,lambda t:Matrix.Translation((0,0,opened(t)[1])))
    # 움직이는 자리를 알려 주는 숨은 심: 펴지는 천의 바깥 끝
    b=R.mb(); b.b(37,37.02,1,1.02,-1.3,-1.29,M['nypi_black']); ck=R.out(b,'nypi_clock',0)
    g=MB(); [g.rod((0,0,-.35),(.86*math.cos(a),.86*math.sin(a),-.30),.0008,M['nypi_steel'],4) for a in np.arange(8)*math.pi/4+.35]; q=g.obj('nypi_umb2c'); q.matrix_world=T0; move(2,q,lambda t:(lambda v:Matrix.Translation((0,0,v[1]))@Matrix.Diagonal((max(.02,v[0]),max(.02,v[0]),1,1)))(opened(t)))
    # 빗방울: 줄에 매달린 유리 방울. 우산 위의 것은 천에 닿기 전에 멈추고, 틈의 것은 의자 위까지 내려온다
    XS=np.linspace(0,ACT[2],577); SH=[(lambda o:(o[1],*rib(o[0])))(opened(I.T0+x-PH2)) for x in XS]; RT=np.array([q[1][-1] for q in SH])
    r=R_(23); prof=lambda R0:[(.0005,0),(R0*.55,.20*R0),(R0*.92,.62*R0),(R0,R0),(R0*.86,1.5*R0),(R0*.52,2.3*R0),(R0*.2,3.3*R0),(.0006,4.3*R0)]; drops=R.mb(); lines=R.mb(); ax=c0; n=nm=0; used=[]
    for _ in range(4000):
        if n>=170: break
        l=r.uniform(-.75,3.85); d=5.24+r.uniform(-.78,.78); q=spotp(d,l); R0=r.choice([.015,.019,.023,.028]); top=ceilz(q.x,q.y)
        if any((q-u).length<.085 for u in used): continue
        di=[(math.hypot(q.x-p.x,q.y-p.y),p.z,rh,zz) for p,rh,zz in PR]; cov=[z0+float(np.interp(e,rh,zz)) for e,z0,rh,zz in di if e<rh[-1]+.03]; e3=math.hypot(q.x-ax.x,q.y-ax.y)
        if cov: lo=max(cov)+.05; z=lo+(top-.12-lo)*r.random()**1.5
        elif e3<.80:
            if e3<.14 or nm>=58: continue
            z=.98+1.15*r.random()**1.15
        else: continue
        if z>top-.10: continue
        used.append(q); n+=1
        if cov: drops.lathe((q.x,q.y,z),prof(R0),m,14); lines.rod((q.x,q.y,z+4.2*R0),(q.x,q.y,top+.02),.0008,M['nypi_steel'],4); continue
        nm+=1; b=MB(); b.lathe((0,0,0),prof(R0),m,14); o=b.obj(f'nypi_dr{nm}',0,True); o['lg']='glow'; o.matrix_world=R.F@Matrix.Translation(q); b=MB(); b.rod((0,0,-1),(0,0,0),.0008,M['nypi_steel'],4); s_=b.obj(f'nypi_ds{nm}'); s_.matrix_world=R.F@Matrix.Translation((q.x,q.y,top+.02))
        inn=np.where(RT>=e3)[0]; tab=np.maximum(z,np.array([zt+float(np.interp(e3,rh,h))+.024 if rh[-1]>=e3 else -9 for zt,rh,h in SH]))
        if len(inn):                                 # 천이 닿기 전에 줄이 먼저 감겨 올라가고(1.8초), 우산이 접히면 다시 내려온다
            i0,i1=inn[0],inn[-1]; nq=len(tab)-1; tab=tab[:-1]; h0,h1=tab[i0],tab[i1]; S_=[I.smooth(q) for q in np.linspace(0,1,87)]
            for q in range(87): u=(i0-86+q)%nq; tab[u]=max(tab[u],z+(h0-z)*S_[q]); u=(i1+q)%nq; tab[u]=max(tab[u],z+(h1-z)*S_[86-q])
            tab=np.append(tab,tab[0])
        zz_=lambda t,tab=tab:float(np.interp((I.lt(t,ACT[2])+PH2)%ACT[2],XS,tab))
        move(2,o,lambda t,f=zz_:Matrix.Translation((0,0,f(t)))); move(2,s_,lambda t,f=zz_,top=top,R0=R0:Matrix.Diagonal((1,1,max(.01,top+.02-f(t)-4.2*R0),1)))
    print('NYPI 빗방울',n,'움직이는 것',nm,flush=True); R.out(drops,'nypi_drops',0,True,glow=True); R.out(lines,'nypi_dline'); R.out(wire,'nypi_uwire',0,True)
    # 틈 아래의 작은 의자와 책가방
    zf=.05; q=spotp(5.24,1.48); rr=math.atan2(-CF.y,-CF.x)-math.pi/2; kidchair(R,q.x,q.y,zf,rr+.42); q=spotp(5.00,1.90); backpack(R,q.x,q.y,zf,rr-.30,-.10)
    # 따뜻한 빛: 우산이 펴진 만큼만
    q=spotp(*UC); a=R.spot((q.x,q.y,2.02),(q.x,q.y,0),1,80,(1,.70,.36)); a.data.shadow_soft_size=.10; a.data.spot_blend=.55; c=R.glow(q.x,q.y,1.98,.30,.30,1,(1,.74,.42),0,True); c.data.shape='DISK'
    def clock(t): v=opened(t)[2]; a.data.energy=2.+92*v; c.data.energy=.3+8.*v; return Matrix.Identity(4)
    move(2,ck,clock)
def oakwall(R,X1):
    """끝벽: 참나무 살 흡음벽 + 겹친 펠트 능선과 낮은 해(비 온 뒤)"""
    b=R.mb(); o=R.mb(); mat('nypi_feltk','#3a3330',.95); b.b(X1-.03,X1+.02,.5,18.4,.02,3.24,M['nypi_feltk']); r=R_(6)
    for y in np.arange(.56,18.34,.078): o.b(X1-.075-.004*r.random(),X1-.03,y-.026,y+.026,.02,3.24,M['nypi_oakl'])
    [q.b(44.,44.02,.6,.62,-1.3,-1.29,M['nypi_black']) for q in(b,o)]      # 숨은 심: 첫 방의 문 너머로 보일 때 이 벽이 '먼 물체'로 지워지지 않게 한다
    R.out(b,'nypi_w3',0); R.out(o,'nypi_w3o',.003); grazer(R,X1)
def window_light(R):
    """창에서 비스듬히 드는 빛: 그림자의 방향을 만든다. 시간대마다 따로"""
    for lg,e,col in(('env_day',300,(.95,.98,1.)),('env_dawn',200,(1,.90,.80)),('env_dusk',190,(1,.80,.66)),('int',80,(1,.95,.88))): o=wash(R,(45.2,1.45,2.45),(41.4,9.2,.2),3.4,.9,e,col); o['lg']=lg; o=wash(R,(50.4,1.7,2.4),(47.6,8.,.3),2.2,.8,e*.55,col); o['lg']=lg
    for lg,e,col in(('sun_day',9400,(1,.93,.80)),('sun_dawn',5600,(1,.80,.62)),('sun_dusk',3800,(1,.66,.44))): o=R.spot((48.3,.80,2.62),(41.6,8.4,.25),e,46,col); o.data.shadow_soft_size=.05; o.data.spot_blend=.25; o['lg']=lg      # 낮은 해: 창살 사이로 들어 의자와 가방의 그림자를 길게 눕힌다
def inlay(R):
    """바닥 상감: 천장 구름과 짝을 이루는 물결 다섯 줄"""
    b=R.mb(); xs=np.linspace(36.25,R.END-.62,260); base=lambda x,k:14.15+k*(.30+.13*math.sin(x*.33+.6))+.95*math.sin((x-36.2)*.40+.3)+.28*math.sin(x*.93+1)
    for k,(t,w) in enumerate(((1.,.10),(.84,.075),(.70,.06),(.50,.045),(.05,.035))):
        m=mat(f'nypi_inl{k}',ghex(t,.86),.22,coat=.3); L=[(x,base(x,k)) for x in xs]
        b.add([(x,y-w/2,.0212) for x,y in L]+[(x,y+w/2,.0212) for x,y in L],[(i,i+1,i+1+len(L),i+len(L)) for i in range(len(L)-1)],m)
    R.out(b,'nypi_inlay',0)
def niches(R):
    """왼쪽 벽: 불 켜진 아치 자리"""
    F=R.F; b=R.mb(); s=R.mb(); gl=R.mb(); y0,y1,H=18.35,YW-.02,3.3; xs=[38.6,41.6,44.6,47.6,50.6]; W,sp=1.12,1.45; m=M['nypi_blush']; X=[36.2]
    top=lambda x:next((sp+math.sqrt(max(0,W*W-(x-c)**2)) for c in xs if abs(x-c)<W-1e-6),0)
    for c in xs: X+=[c-W]+[c+W*math.sin(a) for a in np.linspace(-math.pi/2,math.pi/2,41)[1:-1]]+[c+W]
    X.append(R.END-.13); mid=[(top((a+d)/2),a,d) for a,d in zip(X,X[1:])]
    for t,a,d in mid:
        za,zd=(top(a) or (sp if t else 0)),(top(d) or (sp if t else 0)); za,zd=(za,zd) if t else (0,0); b.add([(a,y0,za),(d,y0,zd),(d,y0,H),(a,y0,H)],[(0,1,2,3)],m)
        if t: b.add([(a,y0,za),(d,y0,zd),(d,y1,zd),(a,y1,za)],[(0,1,2,3)],M['nypi_rg2'] if 'nypi_rg2' in M else m)
    b.b(36.2,R.END-.13,y0,y1,H,H+.02,m)
    for i,c in enumerate(xs):
        for x in(c-W,c+W): b.add([(x,y0,.02),(x,y1,.02),(x,y1,sp),(x,y0,sp)],[(0,1,2,3)],m)
        t=[.98,.84,.72,.6,.05][i]; b.b(c-W,c+W,y1-.02,y1,.02,2.7,felt(t)); q=R.mb(); q.b(c-W+.02,c+W-.02,y0+.12,y1-.03,.36,.48,wool(t)); [q.b(c-W+.03+k*.545,c-W+.565+k*.545,y1-.17,y1-.04,.49,1.05,wool(t)) for k in range(4)]; R.out(q,'nypi_nq',.035,True); b.b(c-W,c+W,y0+.14,y1,.02,.36,M['r_oak'])
        A=arch(c,W-.03,sp+W-.03,W-.031); tube(gl,[(x,y1-.1,max(z,.5)) for x,z,_,_ in A],.010,M['nypi_warm'],8); R.glow(c,y0+.5,sp+W-.12,.8,.5,26,(1,.82,.62)); pillow(R,c-.62+.3*(i%3),y1-.36,.48,.12,cream(),.44,1.2); pillow(R,c-.30+.3*(i%3),y1-.42,.48,-.2,wool([.05,.98,.05,.98,.72][i]),.36,1.1)
        if i%2: books(R,c+.62,y0+.55,.485,.1,14,.85,[17,40,60,75,30][i])
    R.out(b,'nypi_nb',0,True); R.out(gl,'nypi_ng',0,True,glow=True)
# ---------- 공통: 세 방을 꿰는 색 띠 천장 ----------
def mute(t,n=32):
    """통계·패널 방 위의 살: 같은 색을 가라앉힌 펠트"""
    i=round(min(max(t,0),1)*n); c=hexc(ghex(i/n,.42)); L=.3*c[0]+.55*c[1]+.15*c[2]; m=mat(f'nypi_mute{i}','#222222',.94); m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(*[a*.62+L*.38+.010 for a in c[:3]],1); return m
def dusk(t,n=32):
    """활동·역량 방 위의 살: 채도를 낮춘 펠트"""
    i=round(min(max(t,0),1)*n); c=hexc(ghex(i/n,.30)); L=.3*c[0]+.55*c[1]+.15*c[2]; m=mat(f'nypi_dusk{i}','#222222',.95); m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(*[a*.56+L*.28+.008 for a in c[:3]],1); return m
def ribbon(R):
    b=R.mb(); xs=np.arange(.5,37.2,.40); g=R.mb()
    for i,x in enumerate(xs):
        if any(abs(x-p)<.22 for p in R.PX): continue
        if x>36.2: continue
        z=2.98+.085*math.sin(x*.62)+.035*math.sin(x*1.7+1); a=.10*math.sin(x*.4); b.b(x-.016,x+.016,11.3+a,14.7+a,z,3.36,dusk(x/37) if x>18 else mute(x/37))
    for y in(11.9,14.1):
        for x0,x1 in((.5,17.7),(18.3,35.7)): b.b(x0,x1,y-.02,y+.02,3.42,3.46,M['nypi_black'])
    for x in np.arange(1.8,36,2.9):
        if all(abs(x-p)>1.2 for p in R.PX): R.light(x,13,2.93,.9,2.6,44,(1,.95,.88)); wash(R,(x,13,3.52),(x,13,0),.12,3.0,14,(1,.9,.78))
    R.out(b,'nypi_rib',.003)
def dress(R):
    """바탕 조명, 식물"""
    for x,y,z,w,h,e in((4.5,7,3.0,6,5,520),(12,5,3.0,5,5,420),(9,12.5,2.9,14,2,480),(8,17,3.28,11,2,240),(23,6,3.28,7,7,130),(30,7,3.28,8,7,150),(28,17,3.28,13,2,210),(42,7,2.5,8,8,16),(48.5,7,2.5,6,8,26),(44,15,2.5,14,4,70)): R.light(x,y,z,w,h,e,(1,.975,.95))
    for x,y,w,h,e in((41,6.5,7,9,24),(48.5,6.5,6,9,22),(44.5,15,15,5,30)): wash(R,(x,y,2.0),(x,y,3.2),w,h,e,(1,.95,.9),'int')      # 구름 밑면을 밝히는 빛
    for x,y,s_,q in((17.0,16.5,1.35,1),(2.2,2.3,1.35,2),(34.9,17.0,1.35,5)): tree(R,x,y,s_,q,[lac(.98),lac(.03),lac(.7)][q%3])
    trough(R,15.2,17.6,15.35,2,lac(.03)); trough(R,33.0,35.6,15.35,5,lac(.72))
ACT={0:12,1:13,2:12}                                 # 동작 한 바퀴(초)
LABS=[ # 연구실 멈춤: 이름, 카메라, 시선, 렌즈
 ('panel',(3.4,13.1,1.62),(12.0,7.15,1.45),19.5),('activity',(19.6,13.0,1.62),(28.8,6.9,1.42),19),('care',(37.5,13.0,1.62),(46.4,6.9,1.52),19)]
def build(R):
    HERE['inv']=R.F.inverted(); own_mats(); shell(R,fl=('nypi_terrD','nypi_terrL','nypi_terrW'),ceil=('open','open','open'),door='nypi_brass')
    for f in(room1,room2,room3,ribbon,dress): f(R)
