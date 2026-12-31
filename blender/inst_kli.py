"""한국노동연구원(KLI) 6층: 노동시장 데이터 조각 · 미래 일터 실험실 · 사회적 대화의 방. 배치와 사물은 창작"""
from real import *
from tex_kli import pose,BONES
PI=math.pi; TM=[]                                   # TM: 시간 노드(빛이 흐르는 재질)
def clock(N): v=N.n('ShaderNodeValue'); v.name='KT'; TM.append(v); return v.outputs[0]
def tick(t):
    for v in TM: v.outputs[0].default_value=t
    return Matrix.Identity(4)
def ripple(name,col,e0,e1,k=(.9,.55,0),w=1.1,pw=5):
    """기본 밝기 e0 위에 멈춘 물결무늬(e1)가 얹힌 발광. 물체 색(o.color, 0..1)이 커지면 상아색으로 밝아진다"""
    m=mat(name,'#1a0f0c',.4); N,p=nt(m); q=N.n('ShaderNodeSeparateXYZ',i0=N.n('ShaderNodeTexCoord').outputs['Object']); s=N.math('ADD',N.math('MULTIPLY',q.outputs[0],k[0]),N.math('MULTIPLY',q.outputs[1],k[1])); a=N.math('SINE',N.math('SUBTRACT',s,5*w)); a=N.math('POWER',N.math('MULTIPLY_ADD',a,.5,.5),pw)
    v=N.math('MULTIPLY',N.n('ShaderNodeObjectInfo').outputs['Color'],1.); N.t.links.new(N.mix(N.math('MULTIPLY',v,.8),hexc(col),hexc('#ffe9cf')),p.inputs['Emission Color']); N.t.links.new(N.math('ADD',N.math('MULTIPLY_ADD',a,e1,e0),N.math('MULTIPLY',v,LIT)),p.inputs['Emission Strength']); return m
def along(name,p0,d,L,stops,e0,e1,w=.16,pw=10):
    """p0 에서 d 방향으로 색이 변하고 빛 덩어리가 흐르는 발광"""
    m=mat(name,'#1a0f0c',.4); N,p=nt(m); v=N.n('ShaderNodeVectorMath',{'operation':'SUBTRACT'},i0=N.n('ShaderNodeTexCoord').outputs['Object'],i1=(*p0,0)); s=N.math('DIVIDE',N.n('ShaderNodeVectorMath',{'operation':'DOT_PRODUCT'},i0=v.outputs[0],i1=(*d,0)).outputs['Value'],L)
    a=N.math('POWER',N.math('MULTIPLY_ADD',N.math('SINE',N.math('MULTIPLY',N.math('SUBTRACT',s,N.math('MULTIPLY',clock(N),w)),2*PI)),.5,.5),pw); N.t.links.new(N.ramp(s,stops),p.inputs['Emission Color']); N.t.links.new(N.math('MULTIPLY_ADD',a,e1,e0),p.inputs['Emission Strength']); return m
LIT=2.6                                             # 일자리와 사람이 맞닿은 자리의 밝기
def kmats():
    TM.clear(); S0.clear(); A0.clear()
    mat('kli_cop','#d49a78',.24,1); mat('kli_cop2','#ecc7ac',.3,1); mat('kli_mir','#6b4a3c',.07,1); mat('kli_blkg','#0c0809',.045,coat=1); mat('kli_char','#1b1a1b',.75); mat('kli_silver','#c3c6c9',.26,.95); mat('kli_joint','#22242a',.35,.2,coat=.3); mat('kli_lid','#d8694b',.32,coat=.5); mat('kli_whl','#f3efe9',.32,coat=.3); mat('kli_steel','#e9e6e1',.4,.1)
    for i,c in enumerate(('#d3ae82','#c69c6e','#dfc29a')): mat(f'kli_dow{i}',c,.5)
    pbr('kli_terra','white_plaster_02',2.2,tint='#cf9071',bump=.35,val=1.4,sat=.2); pbr('kli_tz','terrazzo_tiles',2.4,tint='#fbe9dc',rough=.42,bump=.12,sat=.3,val=1.3); pbr('kli_par','rectangular_parquet',2.6,rough=.6,bump=.4,val=1.35,sat=.62); pbr('kli_res','brushed_concrete',2.8,tint='#fffaf4',rough=.4,bump=.08,sat=.12,val=1.85); pbr('kli_ash','white_oak_veneer',1.6,rough=.85,bump=.4,val=1.55,sat=.8); pbr('kli_ashr','white_oak_veneer',1.6,rough=.8,bump=.4,val=1.55,sat=.8,rot=PI/2)
    for n_,c in(('kli_bou1','#c5694c'),('kli_bou2','#8f4a37'),('kli_bou3','#e9dccb')):                            # 짜임이 보이는 울 천
        m=mat(n_,c,.95); N,q=nt(m); v=N.n('ShaderNodeTexCoord').outputs['Object']; a=N.noise(v,130,3,.7); e=N.noise(v,9,2); h=hexc(c); N.t.links.new(N.ramp(N.math('ADD',N.math('MULTIPLY',a,.7),N.math('MULTIPLY',e,.3)),[(.3,0),(.7,1)]),N.t.nodes.new('ShaderNodeMix').inputs[0]); x=N.t.nodes[-1]; x.data_type='RGBA'; x.inputs[6].default_value=tuple(k*.55 for k in h[:3])+(1,); x.inputs[7].default_value=tuple(min(1,k*1.25) for k in h[:3])+(1,); N.t.links.new(N.math('ADD',N.math('MULTIPLY',a,.7),N.math('MULTIPLY',e,.3)),x.inputs[0]); N.t.links.new(x.outputs[2],q.inputs['Base Color']); bp=N.n('ShaderNodeBump',Strength=.5,Distance=.004,Height=a); N.t.links.new(bp.outputs[0],q.inputs['Normal']); q.inputs['Sheen Weight'].default_value=.35
    pbr('kli_rug','rough_linen',.7,tint='#d9b9a4',bump=1.6,val=1.5,sat=.4)
    for i,c in enumerate(('#96543f','#b4684e','#ca7f63','#dfa188','#ecc6b2','#f3e8dc')): mat(f'kli_felt{i}',c,.95); mat(f'kli_bk{i}',c,.6)
    for i,(c,e) in enumerate((('#ff5233',1.5),('#ff6a45',1.8),('#ff8558',2.0),('#ffa676',2.2),('#ffcb9d',2.4),('#ffedd6',2.8))): ripple(f'kli_tip{i}',c,e*.62,e*1.9)
    mat('kli_led','#ffe6cc',.5,emit=5); mat('kli_ledc','#ff6a42',.5,emit=4); mat('kli_leda','#ffb170',.5,emit=4); mat('kli_mk','#fff3e4',.5,emit=5); mat('kli_ceilglow','#ffe6cc',.6,emit=2.2); mat('kli_inlay','#cfb08f',.35,.6); mat('kli_pot','#b4755a',.55,coat=.1); mat('kli_water','#e9f4f6',.02,trans=.95)
def plant(R,x,y,s=1.,rot=0,v=None,pot='r_wht'):
    k='abcd'[int(x*7+y*3)%4] if v is None else v; K='kli_pach_'+k
    if K not in COL:
        src=asset('pachira_aquatica_01'); c=bpy.data.collections.new('A_'+K); O=[o for o in src.objects if o.name.split('.')[0].endswith('_'+k)]; [c.objects.link(o) for o in O]; c.instance_offset=O[0].location; COL[K]=c
    b=R.mb(); b.lathe((x,y,.02),[(.001,0),(.20,0),(.215,.015),(.285,.5),(.28,.515),(.262,.515),(.25,.46),(.001,.455)],M[pot],48); b.cyl((x,y,.44),.25,.03,M['trunk'],24); R.out(b,'kli_pot',0,True)
    o=bpy.data.objects.new('i_'+K,None); o.instance_type='COLLECTION'; o.instance_collection=COL[K]; bpy.context.scene.collection.objects.link(o); o.matrix_world=R.F@Matrix.Translation((x,y,.46))@Matrix.Rotation(rot,4,'Z')@Matrix.Scale(s,4)
def day(R,x,y,w,h,e,z=3.05):
    """낮에만 켜지는 보조광(창에서 들어온 하늘빛의 반사). 밤에는 꺼져 어둠이 산다"""
    e*=.42
    for g,k,c in(('env_day',1,(.95,.98,1)),('env_dawn',.5,(1,.95,.9))): o=R.light(x,y,z,w,h,e*k,c); o['lg']=g
    for g,k,c in(('env_day',.35,(.97,.985,1)),('env_dawn',.18,(1,.95,.9))): o=R.light(x,y,1.9,w,h,e*k,c); o['lg']=g; o.matrix_world=o.matrix_world@Matrix.Rotation(PI,4,'X')
def up(R,x,y,z,w,h,e,col=(1,.95,.89)): R.light(x,y,z,w,h,e,col).matrix_world=R.F@Matrix.Translation((x,y,z))@Matrix.Rotation(PI,4,'X')
def ring(b,P,w,z0,z1,m):
    n=len(P); Q=[]
    for i in range(n): a,c=Vector(P[i-1]),Vector(P[(i+1)%n]); t=(c-a).normalized(); Q.append((P[i][0]-t.y*w,P[i][1]+t.x*w))
    v=[(x,y,z) for (x,y),(x_,y_) in zip(P,Q) for x,y,z in((x,y,z0),(x,y,z1),(x_,y_,z1),(x_,y_,z0))]; b.add(v,[(4*i+k,4*((i+1)%n)+k,4*((i+1)%n)+(k+1)%4,4*i+(k+1)%4) for i in range(n) for k in range(4)],M[m])
def superell(cx,cy,ax,ay,n=128,k=2.6):
    o=[]
    for i in range(n): a=2*PI*i/n; c,s=math.cos(a),math.sin(a); r=(abs(c)**k+abs(s)**k)**(-1/k); o.append((cx+ax*r*c,cy+ay*r*s))
    return o
def soffit(R,x0,x1,y0,y1,z,hole,depth=.14,m='r_ceil',lip='kli_led'):
    """구멍(hole: 점 목록, 반시계)을 낸 평천장. 구멍 안쪽 벽과 간접조명 띠 포함"""
    b=R.mb(); n=len(hole); cx,cy=sum(p[0] for p in hole)/n,sum(p[1] for p in hole)/n; A=[math.atan2(p[1]-cy,p[0]-cx) for p in hole]; pts=list(hole)
    def edge(a):
        c,s=math.cos(a),math.sin(a); t=min([(x1-cx)/c if c>1e-9 else (x0-cx)/c if c<-1e-9 else 1e9,(y1-cy)/s if s>1e-9 else (y0-cy)/s if s<-1e-9 else 1e9]); return (cx+c*t,cy+s*t)
    v=[];f=[]
    for i in range(n):
        j=(i+1)%n; e0,e1=edge(A[i]),edge(A[j]); q=[pts[i],e0]
        for X in(x0,x1):
            for Y in(y0,y1):
                a=math.atan2(Y-cy,X-cx); d=(a-A[i])%(2*PI)
                if 1e-6<d<(A[j]-A[i])%(2*PI)-1e-6: q.append((X,Y))
        q+=[e1,pts[j]]; k=len(v); v+=[(x,y,z) for x,y in q]; f.append(tuple(range(k,k+len(q)))[::-1])
    b.add(v,f,M[m]); b.add([(x,y,h) for x,y in pts for h in(z,z+depth)],[(2*i,2*i+1,2*((i+1)%n)+1,2*((i+1)%n)) for i in range(n)],M[m]); R.out(b,'kli_soffit',0)
    if lip: g=R.mb(); g.add([(cx+(x-cx)*q,cy+(y-cy)*q,z+h) for x,y in pts for q,h in((.997,depth*.35),(.985,depth*.62))],[(2*i,2*((i+1)%n),2*((i+1)%n)+1,2*i+1) for i in range(n)],M[lip]); R.out(g,'kli_cove',0,glow=True)
def vault(R,x0,x1):
    """동선 위 목재 갈비 아치"""
    Y0,Y1=11.12,14.88
    def rib(b):
        n=20; v=[]
        for i in range(n+1): s=i/n; y=Y0+(Y1-Y0)*s; z=2.74+.36*max(0,math.sin(PI*s))**.75; v+=[(-.02,y,z),(.02,y,z),(.02,y,3.22),(-.02,y,3.22)]
        f=[(4*i+a,4*i+(a+1)%4,4*i+4+(a+1)%4,4*i+4+a) for i in range(n) for a in range(4)]; b.add(v,f+[(0,1,2,3),(4*n+3,4*n+2,4*n+1,4*n)],M['kli_ash'])
    for x in np.arange(x0+.2,x1-.1,.3): inst(R,'kli_rib',rib,x,0,smooth=False,bevel=.003)
    b=R.mb(); g=R.mb()
    for y in(Y0,Y1): b.b(x0,x1,y-.025,y+.025,2.72,3.24,M['kli_ashr'])
    b.b(x0,x1,Y0,Y1,3.24,3.26,M['r_dark'])
    for y,a in((Y0,1),(Y1,-1)): b.b(x0,x1,y,y+a*.11,2.72,2.745,M['kli_ashr']); g.b(x0+.05,x1-.05,y+a*.05,y+a*.08,2.746,2.756,M['kli_led'])
    R.out(b,'kli_vside',.003); R.out(g,'kli_vled',0,glow=True)
    day(R,(x0+x1)/2,13,x1-x0-1,3,420,3.2)
    for x in np.arange(x0+2,x1-1,4): R.light(x,13,3.2,3.4,1.6,62,(1,.95,.89)); up(R,x,11.35,2.77,3.8,.12,24); up(R,x,14.65,2.77,3.8,.12,24)
def path(R,x0,x1,m='kli_ashr'):
    b=R.mb(); [b.b(x0,x1,y-.008,y+.008,.02,.0225,M['kli_inlay']) for y in(11.35,14.65)]; R.out(b,'kli_path',0)
def bookwall(R,x0,x1,y,seed=0,z1=2.86,d=.36,side=-1):
    b=R.mb(); g=R.mb(); r=R_(seed); H=.4; nz=int((z1-.12)/H); pal=[f'kli_bk{i}' for i in range(6)]+['kli_bk5']*4+['r_wht']*3+['kli_bk4']*2
    b.b(x0-.03,x1+.03,y+side*d,y,.02,.12,M['r_blk']); b.b(x0,x1,y-.02 if side<0 else y,y if side<0 else y+.02,.1,z1,M['kli_ashr'])
    for k in range(nz+1): b.b(x0,x1,y+side*d,y,.12+k*H-.012,.12+k*H+.014,M['kli_ash'])
    xs=np.linspace(x0,x1,max(2,int((x1-x0)/.95)+1))
    for x in xs: b.b(x-.012,x+.012,y+side*d,y,.12,.12+nz*H,M['kli_ashr'])
    for i in range(len(xs)-1):
        for k in range(nz):
            z=.12+k*H+.014; a,e=xs[i]+.03,xs[i+1]-.03; g.b(a,e,y+side*.03,y+side*.045,z+H-.05,z+H-.035,M['kli_led']) if (i+k)%2==0 else None; q=r.random()
            if q<.12: place(r.choice(['ceramic_vase_01','ceramic_vase_03','brass_vase_02'] if os.path.exists(PH+'models/brass_vase_02/brass_vase_02.blend') else ['ceramic_vase_01']),R.F,(a+e)/2,y+side*d*.5,z,r.random()*6,.8); continue
            if q<.2: place('potted_plant_04',R.F,(a+e)/2,y+side*d*.5,z,r.random()*6,1.15); continue
            x=a; c=r.choice(pal); lim=a+(e-a)*r.choice([1,1,.75,.55])
            while x<lim-.03:
                w=r.uniform(.018,.05); h=r.uniform(.22,.33)
                if r.random()<.35: c=r.choice(pal)
                b.b(x,x+w*.94,y+side*(d-r.uniform(.02,.07)),y+side*.08,z,z+h,M[c]); x+=w
    R.out(b,'kli_books',.0015); R.out(g,'kli_bookled',0,glow=True)
def kdesk(R,x,y,rot=0,img='kli_a',seed=0,z=0,stand=0,chair=True):
    """높낮이 조절 책상. 사람은 +y(로컬)를 본다"""
    h=.73+stand; k=f'kli_desk{int(stand*100)}'
    if k not in COL:
        b=MB(); b.box((0,0,h),(1.7,.8,.028),M['kli_ash'])
        for s in(-1,1): b.box((s*.62,0,h*.5),(.07,.09,h-.04),M['kli_steel']); b.box((s*.62,0,.025),(.08,.68,.03),M['kli_steel']); b.box((s*.62,0,h*.3),(.085,.105,h*.52),M['kli_whl'])
        b.box((0,0,h-.035),(1.2,.06,.04),M['kli_steel']); b.box((0,.25,h+.02),(.2,.16,.012),M['kli_silver']); b.rod((0,.27,h+.02),(0,.27,h+.36),.016,M['kli_silver'],14); b.box((0,.235,h+.4),(.98,.022,.42),M['r_blk']); b.box((0,-.12,h+.022),(.43,.13,.014),M['r_wht']); b.box((.32,-.12,h+.024),(.06,.1,.02),M['r_wht'])
        o=b.obj('p_'+k,.005); c=bpy.data.collections.new('A_'+k); bpy.context.scene.collection.objects.unlink(o); c.objects.link(o); COL[k]=c
    o=bpy.data.objects.new('i_kdesk',None); o.instance_type='COLLECTION'; o.instance_collection=COL[k]; bpy.context.scene.collection.objects.link(o); o.matrix_world=R.F@Matrix.Translation((x,y,z+.02))@Matrix.Rotation(rot,4,'Z')
    c,s=math.cos(rot),math.sin(rot); T=lambda a,q:(x+a*c-q*s,y+a*s+q*c); r=R_(seed); I.scr(R.F,(*T(0,.222),z+h+.42),.94,.39,img,rot+PI,e=1.0,frame_=False)
    if chair: ochair(R,*T(r.uniform(-.1,.1),-.66),rot+r.uniform(-.5,.5))
    place('office_notepads',R.F,*T(-.55,-.1),z+h+.035,rot+.3,1)
    if r.random()<.5: place('potted_plant_04',R.F,*T(.68,.15),z+h+.034,r.random()*6)
def tub(col,part=3):
    """회의 의자: 몸을 감싸는 등받이 + 회전 다리. 정면 +y. part: 1 몸통, 2 받침, 3 둘 다"""
    def g(b):
        if part&2:
            b.cyl((0,0,.08),.024,.3,M['kli_silver'],20)
            for i in range(4): a=i*PI/2+PI/4; b.rod((0,0,.1),(.29*math.cos(a),.29*math.sin(a),.045),.014,M['kli_silver'],10); b.cyl((.29*math.cos(a),.29*math.sin(a),.02),.018,.03,M['r_blk'],12)
        if not part&1: return
        n=30; v=[]; k=9
        for i in range(n+1):
            a=math.radians(-128+256*i/n); h=.60+.25*max(0,math.cos(a*.66))**1.4; c,s=math.sin(a),-math.cos(a)
            for r,z in((.262,.40),(.272,.52),(.285,h-.02),(.30,h+.006),(.318,h+.006),(.334,h-.02),(.328,.55),(.315,.43),(.29,.375)): v.append((c*r*1.02,s*r,z))
        f=[(i*k+j,i*k+(j+1)%k,(i+1)*k+(j+1)%k,(i+1)*k+j) for i in range(n) for j in range(k)]+[tuple(range(k)),tuple(range(n*k,n*k+k))[::-1]]; b.add(v,f,M[col])
        b.lathe((0,.015,.375),[(.001,0),(.27,0),(.285,.02),(.285,.07),(.265,.1),(.2,.112),(.001,.115)],M[col],40)
    return g
def seat(R,x,y,rot,c=1): inst(R,f'kli_tub{c}',tub(f'kli_bou{c}'),x,y,.0,rot,bevel=0)
# ---------------------------------------------------------------- 1. 고용정책: 수요와 공급이 마주 보는 데이터 조각
C1=(9.7,5.85); A1=(5.0,4.45)
def fields(x,y):
    u,v=(x-C1[0])/A1[0],(y-C1[1])/A1[1]; e=lambda a,b,s,t:math.exp(-((u-a)/s)**2-((v-b)/t)**2); w=.05*math.sin(x*1.7+y*.6)+.035*math.sin(y*2.3-x*.9)
    D=1.02*e(.22,-.02,.30,.62)+.62*e(-.52,.18,.20,.55)+.30*e(.72,.35,.18,.35); S=.98*e(-.08,.05,.30,.58)+.62*e(.58,-.12,.20,.55)+.28*e(-.72,-.3,.18,.4); zu=2.72-D+w; zl=.44+S+w*.8; q=.26-(zu-zl)
    if q>0: zu+=q/2; zl-=q/2
    return zu,zl,min(1,D/1.05),min(1,S/1.05)
# ---- 동작(8초): 위(노동 수요)와 아래(노동 공급)의 막대가 서로 다가와 가운데부터 끝과 끝이 하나씩 맞닿고, 이어진 자리에 불이 켜졌다가 다시 벌어진다
G0,GM,GN,DG=.70,1.42,2.3,.02                                # 가장 좁은 간격 / 이 간격까지는 맞닿는다 / 이 간격 너머는 움직이지 않는다 / 맞닿는 묶음의 폭
GB=[G0+DG*i for i in range(int(round((GM-G0)/DG)))]+[GM+.055*i for i in range(int((GN-GM)/.055)+1)]        # 묶음을 나누는 간격 값
def stroke(g): return (g-.012)/2 if g<GM else (GM-.012)/2*math.exp(-((g-GM)/.32))                             # 한쪽이 움직이는 거리
def meet(k,t):
    """묶음 k 의 (다가온 정도 0..1, 불빛 0..1). 가운데(간격이 좁은 곳)부터 맞닿고 바깥부터 떨어진다"""
    T=ACT[0]; x=I.lt(t,T); q=min(1.,(GB[k]-G0)/(GM-G0)); a,b=.35+.95*q,5.55-.75*q; u=I.smooth((x-a)/2.2)-I.smooth((x-b)/2.1); return u,(I.smooth((x-a-1.95)/.7)-I.smooth((x-b)/.7) if GB[k]<GM-1e-6 else 0.)
def room1(R):
    F=R.F; b=R.mb(); s=R.mb(); r=R_(4); (cx,cy),(ax,ay)=C1,A1
    soffit(R,.12,16.9,.12,11.1,3.12,superell(cx,cy,ax+.3,ay+.3),.16); m=R.mb(); m.prism(superell(cx,cy,ax+.45,ay+.45),3.255,3.265,M['kli_mir']); 
    m.prism(superell(cx,cy,ax+.18,ay+.18),.13,.2,M['kli_blkg'],M['kli_blkg']); m.prism(superell(cx,cy,ax+.02,ay+.02),.02,.13,M['r_blk']); R.out(m,'kli_d_mir',.004)
    g=R.mb(); P=superell(cx,cy,ax+.075,ay+.075); n=len(P); g.add([(x,y,z) for x,y in P for z in(.045,.085)],[(2*i,2*((i+1)%n),2*((i+1)%n)+1,2*i+1) for i in range(n)],M['kli_leda']); R.out(g,'kli_d_led',0,glow=True)
    NB=len(GB)+1; U_=[R.mb() for _ in range(NB)]; L_=[R.mb() for _ in range(NB)]; p=.128; j=0; y=cy-ay
    while y<cy+ay:
        x=cx-ax+(p/2 if j%2 else 0)
        while x<cx+ax:
            if (abs(x-cx)/ax)**2.6+(abs(y-cy)/ay)**2.6<.985:
                zu,zl,d,q=fields(x,y); k=max(0,sum(zu-zl>=e_ for e_ in GB)-1) if zu-zl<GN else NB-1; ex=stroke(GB[k])+.06 if k<NB-1 else 0.; a=min(5,int(d*5.6+r.uniform(0,.45))); c=min(5,int(q*5.6+r.uniform(0,.45)))
                mu=M['kli_cop' if r.random()<.75 else 'kli_cop2']; U_[-1].cyl((x,y,zu+.052),.0095,3.34-zu-.052,mu,8); ex and U_[k].cyl((x,y,zu+.05),.0082,ex,mu,8); U_[k].cyl((x,y,zu),.0125,.055,M[f'kli_tip{a}'],8)
                ml=M[f'kli_dow{r.randrange(3)}']; L_[-1].cyl((x,y,.1),.0112,zl-.1-.052,ml,8); ex and L_[k].cyl((x,y,zl-.05-ex),.0098,ex,ml,8);          # 바깥 대롱은 붙박이, 안쪽 막대가 미끄러져 나온다
                L_[k].cyl((x,y,zl-.05),.0125,.05,M[f'kli_tip{c}'],8)
            x+=p
        y+=p*.866; j+=1
    for B,nm,sg in((U_,'kli_dem',1),(L_,'kli_sup',-1)):
        for k,q in enumerate(B):
            if not q.f: continue
            o=R.out(q,f'{nm}{k}',0,True,glow=True); o.color=(0,0,0,1)
            if k==NB-1: continue
            def fn(t,k=k,sg=sg,o=o):
                u,v=meet(k,t)
                if abs(o.color[0]-v)>1e-4 or v==0. and o.color[0]!=0.: o.color=(v,v,v,1)
                return Matrix.Translation((0,0,-sg*stroke(GB[k])*u))
            I.anim(o,'fn',fn)
    e=R.mb(); e.b(-.01,.01,-.01,.01,-1.2,-1.19,M['r_blk']); I.anim(R.out(e,'kli_tick',0),'fn',tick)
    ledwall(F,16.9,1.3,10.7,.42,2.77,'kli_ridge',e=2.2); b.b(16.88,16.91,1.24,10.76,.36,2.83,M['r_blk'])
    # 창가 쉼터와 화분
    place('modern_arm_chair_01',F,2.5,4.2,.02,2.4); place('modern_arm_chair_01',F,3.6,2.4,.02,2.9); place('side_table_tall_01',F,2.5,2.7,.02); plant(R,1.3,2.0,s=1.3,rot=1); plant(R,15.7,1.5,s=1.25,rot=3,pot='kli_pot'); plant(R,4.6,1.3,s=1.2,rot=2,pot='kli_pot')
    w=R.mb(); h=R.mb()
    for i,(q,l) in enumerate(((.62,'kli_led'),(.92,'kli_leda'))): ring(h,superell(cx,cy,ax+q,ay+min(q,.75) if i else ay+.55),.022,3.112,3.121,l)
    for q in(.45,.75): ring(w,superell(cx,cy,ax+q,ay+q*.9),.014,.02,.0225,'kli_inlay')
    for x in(1.0,2.4): [(w.cyl((x,y,3.106),.05,.02,M['r_blk'],24),h.cyl((x,y,3.1),.034,.008,M['kli_led'],20)) for y in np.arange(1.2,10.8,1.6)]
    R.out(w,'kli_rip',0); R.out(h,'kli_ripl',0,glow=True)
    console(R,13.6,11.0-.25,PI+.15,'kli_b')
    # 왼쪽: 통계 서가와 분석 자리
    bookwall(R,3.2,16.4,YW-.02,11); b.b(3.1,16.5,YW-.03,YW,2.9,3.12,M['kli_terra'])
    for i in range(3): kdesk(R,6.0+i*1.9,16.9,0,['kli_a','kli_b','kli_a'][i],i); 
    b.b(-.1,1.6,16.3,17.2,.02,1.02,M['kli_ashr']); b.b(-.16,1.66,16.24,17.26,1.02,1.06,M['r_marb']); place('brass_vase_02',F,.3,16.75,1.06,0,.9)
    nook(R,13.4,17.3,0,1); plant(R,2.4,18.8,s=1.3,rot=2)
    for i in range(6): a=i*PI/3+.3; R.spot((cx+4.9*math.cos(a),cy+4.3*math.sin(a),3.05),(cx+1.2*math.cos(a),cy+1.1*math.sin(a),1.3),70,60,(1,.86,.72))
    for x in(3.2,8,13): R.light(x,1.0,3.08,3.6,1.0,110); R.light(x,10.75,3.08,3.6,.4,60)
    R.light(2.2,6,3.08,2.6,7,130); day(R,2.4,6,3.4,9,520); day(R,9.7,1.0,12,1.2,420); day(R,9.7,10.6,12,.8,260); day(R,8.5,17,15,4,620)
    for x in(4,8.5,13): R.light(x,17,3.08,3.4,1.6,130)
    for x in np.arange(4,16.4,2.4): R.spot((x,17.9,3.08),(x,YW,1.4),75,80)
    R.out(b,'k1',.004); R.out(s,'k1s',0,True)
def leftceil(R,x0,x1):
    b=R.mb(); g=R.mb(); b.b(x0,x1,14.92,YW,3.12,3.16,M['r_ceil'])
    for y in(15.7,18.2): b.b(x0+.5,x1-.5,y-.04,y+.04,3.112,3.121,M['r_blk']); g.b(x0+.5,x1-.5,y-.025,y+.025,3.108,3.114,M['kli_led'])
    R.out(b,'kli_lc',0); R.out(g,'kli_lcl',0)
# ---------------------------------------------------------------- 2. 사회정책: 일하는 몸의 궤적과 협동로봇 작업대
def capsule(p0,p1,r,n=24):
    a=math.atan2(p1[1]-p0[1],p1[0]-p0[0]); return [(p1[0]+r*math.cos(a-PI/2+PI*i/n),p1[1]+r*math.sin(a-PI/2+PI*i/n)) for i in range(n+1)]+[(p0[0]+r*math.cos(a+PI/2+PI*i/n),p0[1]+r*math.sin(a+PI/2+PI*i/n)) for i in range(n+1)]
def stool(col):
    def g(b):
        b.cyl((0,0,0),.21,.012,M['kli_steel'],40); b.cyl((0,0,.012),.022,.66,M['kli_silver'],20); b.lathe((0,0,.24),[(.15,0),(.165,.008),(.165,.02),(.15,.028),(.15,0)],M['kli_silver'],36); [b.rod((0,0,.254),(.155*math.cos(a),.155*math.sin(a),.254),.007,M['kli_silver'],8) for a in(0,2.094,4.189)]
        b.lathe((0,0,.66),[(.001,0),(.16,0),(.185,.02),(.19,.05),(.18,.08),(.12,.095),(.001,.09)],M[col],40)
    return g
def sofa(col,w=2.3):
    def g(b):
        b.b(-w/2+.05,w/2-.05,-.40,.40,.10,.20,M['kli_ash']); [b.b(x-.02,x+.02,y-.02,y+.02,0,.10,M['r_blk']) for x in(-w/2+.15,w/2-.15) for y in(-.32,.32)]; b.b(-w/2,w/2,-.44,-.24,.2,.76,M[col]); [b.b(s*(w/2-.09)-.09,s*(w/2-.09)+.09,-.42,.42,.2,.58,M[col]) for s in(-1,1)]
        n=3; q=(w-.38)/n
        for i in range(n): x=-w/2+.19+i*q; b.b(x+.006,x+q-.006,-.24,.43,.205,.42,M[col]); b.box((x+q/2,-.17,.60),(q-.02,.17,.42),M[col],0,(.16,'X'))
    return g
def nook(R,x,y,rot=0,c=1):
    """소파 자리: 소파(뒤가 벽) + 회전 의자 둘 + 낮은 원탁"""
    q=lambda a,b_:(x+a*math.cos(rot)-b_*math.sin(rot),y+a*math.sin(rot)+b_*math.cos(rot)); b=R.mb(); b.cyl((*q(0,-.1),.02),1.75,.014,M['kli_rug'],80); b.cyl((*q(0,-.05),.034),.24,.012,M['kli_steel'],40); b.cyl((*q(0,-.05),.04),.028,.36,M['kli_steel'],20); b.cyl((*q(0,-.05),.40),.42,.026,M['kli_ash'],64); R.out(b,'kli_nook',.004)
    inst(R,f'kli_sofa{c}',sofa(f'kli_bou{c}'),*q(0,1.15),.03,rot+PI,bevel=.035); seat(R,*q(-1.0,-1.05),rot-.6,3 if c!=3 else 2); seat(R,*q(1.0,-1.05),rot+.6,3 if c!=3 else 2); place('decorative_book_set_01',R.F,*q(.12,.0),.427,.5,.7); place('ceramic_vase_01',R.F,*q(-.15,-.1),.427,0,.7)
RM={}
def cobot(R,name,x,y,z,rot,q0,am,w,ph,s=1.,load=None,qf=None):
    """6축 협동로봇. q0=(베이스,어깨,팔꿈치,손목) 라디안, am=흔들림 폭. 관절마다 움직인다"""
    S,J,L=M['kli_silver'],M['kli_joint'],M['kli_lid']; Y=Vector((0,1,0)); A,B=.56,.5
    def link(k,fn):
        if k not in RM: g=MB(); fn(g); o=g.obj('p_kli_'+k,.006,True); RM[k]=o.data; bpy.data.objects.remove(o)
        o=bpy.data.objects.new(f'{name}_{k}',RM[k]); bpy.context.scene.collection.objects.link(o); o.modifiers.new('b','BEVEL'); d=o.modifiers['b']; d.width=.006; d.segments=2; d.limit_method='ANGLE'; o['lg']='int'; return o
    def j(b,c,y0,y1,r,lid):
        b.cyl((c[0],y0,c[1]),r,y1-y0,S,36,axis=Y); m=(y0+y1)/2; b.cyl((c[0],m-.006,c[1]),r+.0015,.012,J,36,axis=Y)
        if lid: a=y1 if lid>0 else y0-.016; b.cyl((c[0],a,c[1]),r*.93,.016,L,36,r*(.93 if lid>0 else .93),axis=Y)
    def l0(b): b.lathe((0,0,0),[(.001,0),(.1,0),(.1,.018),(.082,.03),(.078,.09),(.001,.09)],S,40); b.lathe((0,0,.0),[(.0835,.034),(.085,.036),(.085,.048),(.0835,.05)],M['kli_ledc'],40); b.cyl((0,0,.09),.072,.012,J,36)
    def l1(b): b.cyl((0,0,.102),.076,.05,S,36); b.cyl((0,-.085,.17),.076,.17,S,40,axis=Y); b.cyl((0,-.101,.17),.07,.016,L,36,axis=Y)
    def l2(b): j(b,(0,0),.09,.222,.074,1); b.cyl((0,.156,.05),.052,A-.1,S,32); b.cyl((0,.156,.07),.054,.014,J,32); b.cyl((0,.156,A-.09),.054,.014,J,32); j(b,(0,A),.095,.217,.062,1)
    def l3(b): j(b,(0,0),-.03,.09,.06,-1); b.cyl((0,.03,.045),.041,B-.09,S,28); b.cyl((0,.03,.06),.043,.012,J,28); j(b,(0,B),-.02,.075,.047,-1)
    def l4(b): j(b,(0,0),.08,.17,.045,1); b.cyl((0,.125,.03),.043,.075,S,28); b.cyl((0,.125,.105),.045,.01,J,28); b.cyl((0,.125,.115),.036,.03,S,28); b.box((0,.125,.165),(.05,.12,.045),J); [b.box((0,.125+a*.045,.215),(.022,.014,.07),M['r_blk']) for a in(-1,1)]
    F=R.F@Matrix.Translation((x,y,z))@Matrix.Rotation(rot,4,'Z')@Matrix.Scale(s,4); Tz=lambda h:Matrix.Translation((0,0,h)); Ry=lambda a:Matrix.Rotation(a,4,'Y')
    q=qf or (lambda t:[q0[i]+am[i]*math.sin(w*t+ph+i*.9) for i in range(4)])
    def fk(i,t):
        a=q(t); T=Matrix.Rotation(a[0],4,'Z')
        if i==1: return T
        T=T@Tz(.17)@Ry(a[1])
        if i==2: return T
        T=T@Tz(A)@Ry(a[2])
        return T if i==3 else T@Tz(B)@Ry(a[3])
    link('l0',l0).matrix_world=F
    for i,fn in enumerate((l1,l2,l3,l4),1): o=link(f'l{i}',fn); o.matrix_world=F; I.anim(o,'fn',lambda t,i=i:fk(i,t))
P0,P1=Vector((20.9,4.55)),Vector((25.55,8.1))
# ---- 동작(10초): 빛의 사람이 상자를 들어 옮겨 작업대에 놓으면, 로봇 세 대가 차례로 이어받아 넘긴다
AT=10.; RS=1.62; BH=.9; ROBOT=((27.5,9.15),(29.2,9.15),(30.9,9.15)); HAND=(26.72,28.35,30.05,31.45); T_R=(4.5,6.0,7.5); S0=[]; A0=[]
walk=lambda t:I.smooth((I.lt(t,AT)-.35)/3.75)                                           # 사람의 진행 0..1
def fade(t,a,b,c,e): x=I.lt(t,AT); return I.smooth((x-a)/(b-a))*(1-I.smooth((x-c)/(e-c)))
def follow(name,p0,d,L,stops,e0,e1,w):
    """p0 에서 d 방향으로 색이 변하고, 움직이는 사람이 있는 자리만 밝아지는 발광"""
    m=mat(name,'#1a0f0c',.4); N,p=nt(m); v=N.n('ShaderNodeVectorMath',{'operation':'SUBTRACT'},i0=N.n('ShaderNodeTexCoord').outputs['Object'],i1=(*p0,0)); s=N.math('DIVIDE',N.n('ShaderNodeVectorMath',{'operation':'DOT_PRODUCT'},i0=v.outputs[0],i1=(*d,0)).outputs['Value'],L); k=N.n('ShaderNodeValue'); S0.append(k); amp=N.n('ShaderNodeValue'); A0.append(amp)
    a=N.math('POWER',2.718,N.math('MULTIPLY',N.math('POWER',N.math('ABSOLUTE',N.math('DIVIDE',N.math('SUBTRACT',s,k.outputs[0]),w)),2.),-1.)); N.t.links.new(N.ramp(s,stops),p.inputs['Emission Color']); N.t.links.new(N.math('MULTIPLY_ADD',N.math('MULTIPLY',a,amp.outputs[0]),e1,e0),p.inputs['Emission Strength']); return m
def tool(i,t):
    """로봇 i 의 집게 자리(층 좌표). 쉬는 자세 → 집기 → 옆으로 → 놓기 → 쉬는 자세"""
    x,y=ROBOT[i]; a,b=HAND[i]-x,HAND[i+1]-x; lo,hi=BH+.075,BH+.52; q=T_R[i]; r=(.0,.80,hi+.12)
    P=I.keys(t,[(0,(*r,0)),(q-.75,(*r,0)),(q-.2,(a,.16,hi-.1,1)),(q,(a,.16,lo,1)),(q+.12,(a,.16,lo,1)),(q+.75,(0.,.62,hi,1)),(q+1.32,(b,.16,lo,1)),(q+1.5,(b,.16,lo,1)),(q+2.05,(*r,0))],AT); return Vector((x+P[0],y+P[1],P[2]))
def reach(i,t):
    """집게 자리 → 관절 각(집게는 늘 아래를 본다)"""
    x,y=ROBOT[i]; p=tool(i,t); X,Y=(p.x-x)/RS,(p.y-y)/RS; z=(p.z-BH-.02)/RS+.235-.17; A,B=.56,.5; r=math.sqrt(max(X*X+Y*Y-.125**2,1e-4)); D=min(math.hypot(r,z),A+B-.002)
    a2=math.acos(max(-1,min(1,(D*D-A*A-B*B)/(2*A*B)))); a1=math.atan2(r,z)-math.atan2(B*math.sin(a2),A+B*math.cos(a2)); return [math.atan2(Y,X)-math.atan2(.125,r),a1,a2,PI-a1-a2]
def cube_at(t):
    """빛나는 상자가 작업대 위에 있을 때의 자리"""
    k=I.lt(t,AT); z=BH+.075
    for i in(2,1,0):
        if k>=T_R[i]+1.4: return Vector((HAND[i+1],9.31,z))
        if k>=T_R[i]+.06: return tool(i,t)
    return Vector((HAND[0],9.31,z))
def relay(R,Jw,at,L,d,nn):
    hot=mat('kli_hot','#2a1812',.4); _,p=nt(hot); p.inputs['Emission Color'].default_value=hexc('#fff1e2'); hb=mat('kli_hotb','#2a1812',.4); _,pb=nt(hb); pb.inputs['Emission Color'].default_value=hexc('#ffd2a8')
    def clk(t):
        for k,q in zip(S0,A0): k.outputs[0].default_value=at(walk(t))/L; q.outputs[0].default_value=fade(t,.0,.7,4.0,4.6)
        p.inputs['Emission Strength'].default_value=4.2*fade(t,.0,.6,4.0,4.6); pb.inputs['Emission Strength'].default_value=6.*fade(t,.0,.6,9.2,9.9); return Matrix.Identity(4)
    e=R.mb(); e.b(-.01,.01,-.01,.01,-1.3,-1.29,M['r_blk']); I.anim(R.out(e,'kli_clk',0),'fn',clk); F=R.F
    def mov(name,fn,g,m=None):
        b=MB(); g(b); o=b.obj(name,0,True); o['lg']='glow'; o.matrix_world=F; I.anim(o,'fn',fn); return o
    off=Matrix.Scale(1e-4,4)
    def seg(a,c,t):
        J=Jw(walk(t),a),Jw(walk(t),c); v=J[1]-J[0]; q=v.to_track_quat('Z','Y').to_matrix().to_4x4(); s=1. if fade(t,.0,.6,4.0,4.6)>.002 else 1e-4; return Matrix.Translation(J[0])@q@Matrix.Diagonal((s,s,max(v.length,1e-4),1))
    for i,(a,c) in enumerate(BONES): mov(f'kli_mv{i}',lambda t,a=a,c=c:seg(a,c,t),lambda b:b.cyl((0,0,0),.021,1.,hot,14))
    K=1.16; R0=.118*K; ring=lambda b:b.lathe((0,0,0),[(R0-.016,-.016),(R0+.016,-.016),(R0+.016,.016),(R0-.016,.016),(R0-.016,-.016)],hot,48); ax=Matrix.Rotation(PI/2,4,'X'); yaw=Matrix.Rotation(math.atan2(d.y,d.x),4,'Z')
    mov('kli_mvh',lambda t:(Matrix.Translation(Jw(walk(t),'head'))@yaw@ax) if fade(t,.0,.6,4.0,4.6)>.002 else off,ring)
    def box(t):
        k=I.lt(t,AT); g=I.smooth((k-3.9)/.7); u=walk(t); m=(Jw(u,'wrL')+Jw(u,'wrR'))/2+Vector((d.x*.17,d.y*.17,.05)); c=cube_at(t)
        if k<3.9: P=m
        elif k<4.6: P=m.lerp(c,g)+Vector((0,0,.22*math.sin(PI*g)))
        else: P=c
        s=1. if .0<k<9.95 else 1e-4; w=1.9-.9*g; return Matrix.Translation(P)@yaw@Matrix.Scale(s*w,4)
    mov('kli_mvb',box,lambda b:b.box((0,0,0),(.12,.12,.12),hb,0))
def room2(R):
    F=R.F; b=R.mb(); s=R.mb(); g=R.mb(); r=R_(8); L=(P1-P0).length; d=(P1-P0)/L; nn=Vector((d.y,-d.x)); ang=math.atan2(d.y,d.x)
    W=lambda f,l,z,o=0.:(P0.x+d.x*f-nn.x*l,P0.y+d.y*f-nn.y*l,z)                     # f=진행, l=왼쪽(카메라 쪽)
    b.prism(capsule(W(-.1,0,0)[:2],W(L+.1,0,0)[:2],1.02),.06,.16,M['kli_char'],M['kli_char']); b.prism(capsule(W(-.1,0,0)[:2],W(L+.1,0,0)[:2],.92),.02,.06,M['r_blk']); q=capsule(W(-.1,0,0)[:2],W(L+.1,0,0)[:2],.965); n=len(q)
    g.add([(x,y,z) for x,y in q for z in(.03,.058)],[(2*i,2*((i+1)%n),2*((i+1)%n)+1,2*i+1) for i in range(n)],M['kli_ledc'])
    for i in range(9): f=.1+i*(L-.2)/8; b.box(W(f,0,.163),(.5,.62,.008),M['kli_joint'],ang); b.box(W(f,0,.1685),(.46,.58,.004),M['kli_char'],ang)
    # 배경판: 동작 연구용 눈금 벽
    bx=lambda f0,f1,l0,l1,z0,z1,m,B=b:B.box(W((f0+f1)/2,(l0+l1)/2,(z0+z1)/2),(f1-f0,l1-l0,z1-z0),m,ang)
    f0,f1,lb=-1.0,L+.6,-1.5; bx(f0,f1,lb-.1,lb,.02,2.86,M['kli_char']); bx(f0-.05,f0,lb-.14,lb+.05,.02,2.9,M['kli_ashr']); bx(f1,f1+.05,lb-.14,lb+.05,.02,2.9,M['kli_ashr']); bx(f0-.05,f1+.05,lb-.14,lb+.05,2.86,2.9,M['kli_ash']); bx(f0,f1,lb-.13,lb-.1,.1,2.8,M['kli_ashr'])
    mat('kli_grid','#8d8580',.8); mat('kli_grid2','#d9d2ca',.8)
    for i in range(int((f1-f0)/.2)+1): f=f0+i*.2; bx(f-.002,f+.002,lb,lb+.002,.05,2.85,M['kli_grid2' if i%5==0 else 'kli_grid'])
    for i in range(1,14): z=.16+i*.2; z<2.84 and bx(f0,f1,lb,lb+.002,z-.002,z+.002,M['kli_grid2' if i%5==0 else 'kli_grid'])
    bx(f0+.02,f1-.02,lb+.005,lb+.03,.03,.05,M['kli_ledc'],g)
    # 빛으로 새긴 사람: 들기 → 옮기기 → 로봇에게 건네기
    st=[(0,'#ff2a10'),(.3,'#ff4c24'),(.6,'#ff8a4a'),(.82,'#ffbe86'),(1,'#ffeedd')]; sk=follow('kli_skel',tuple(P0),tuple(d),L,st,.5,1.0,.10); tr=follow('kli_trace',tuple(P0),tuple(d),L,st,.4,3.2,.13); K=1.16; N=6; at=lambda u:.25+(L-.75)*u; Jw=lambda u,n_:(lambda j:Vector(W(at(u)+j[0]*K,j[1]*K,.17+j[2]*K)))(pose(u)[n_])
    h=R.mb()
    for i in range(N):
        u=i/(N-1); J={k:Jw(u,k) for k in pose(u)}
        for a,c in BONES: h.rod(J[a],J[c],.0165,sk,12)
        for k,v in J.items():
            if k not in('head','pelv'): h.sph(v,.031 if k!='neck' else .024,M['kli_mk'],8)
        c=J['head']; R0=.118*K; pts=[c+Vector((d.x*math.cos(a)*R0,d.y*math.cos(a)*R0,math.sin(a)*R0*1.12)) for a in np.linspace(0,2*PI,33)]; [h.rod(p,q,.0135,sk,8) for p,q in zip(pts,pts[1:])]; h.sph(c,.03,M['kli_mk'],8)
        m=(J['wrL']+J['wrR'])/2+Vector((d.x*.17,d.y*.17,.05)); e=.17; V=[m+Vector((d.x*a*e-nn.x*c_*e*1.05,d.y*a*e-nn.y*c_*e*1.05,z*e*.85)) for a in(-1,1) for c_ in(-1,1) for z in(-1,1)]
        for a in range(8):
            for c_ in range(a+1,8):
                if bin(a^c_).count('1')==1: h.rod(V[a],V[c_],.0075,sk,6)
    R.out(h,'kli_figs',0,True,glow=True)
    relay(R,Jw,at,L,d,nn)
    paths=[[tuple(Jw(i/90,k)) for i in range(91)] for k in('wrL','wrR','head','hpL','knL','elL')]; I.tubes(F,paths,.0062,tr,'kli_paths')['lg']='glow'
    # 동작 포착 카메라 레일
    q=capsule(W(-.2,0,0)[:2],W(L+.2,0,0)[:2],1.35,16); n=len(q)
    for i in range(n): a,c=q[i],q[(i+1)%n]; s.rod((*a,2.84),(*c,2.84),.024,M['r_blk'],12)
    tot=[0]; [tot.append(tot[-1]+math.dist(q[i],q[(i+1)%n])) for i in range(n)]
    for i in range(12):
        t=tot[-1]*i/12; k=max(j for j in range(n) if tot[j]<=t); w=(t-tot[k])/max(1e-6,tot[k+1]-tot[k]); p=Vector((*[q[k][a]*(1-w)+q[(k+1)%n][a]*w for a in(0,1)],2.84)); f=max(0,min(L,(p.x-P0.x)*d.x+(p.y-P0.y)*d.y)); v=(Vector(W(f,0,1.0))-p).normalized(); s.cyl((p.x,p.y,2.84),.007,.72,M['r_blk'],8)
        c=p+v*.09; s.cyl(tuple(c-v*.05),.045,.13,M['kli_joint'],20,axis=v); s.cyl(tuple(c+v*.08),.052,.02,M['r_blk'],24,axis=v); g.cyl(tuple(c+v*.1),.047,.006,M['kli_ledc'],24,axis=v); s.cyl(tuple(c+v*.104),.03,.006,M['kli_blkg'],20,axis=v)
    # 보행 분석 바닥: 발바닥 압력이 빛으로 남는다
    x0,x1,y0,y1=19.9,24.9,9.55,10.45; m=mat('kli_feet','#0a0909',.42); NN,pp=nt(m); t=NN.n('ShaderNodeTexImage',Vector=NN.n('ShaderNodeUVMap').outputs[0]); t.image=bpy.data.images.load(I.TX+'kli_feet.jpg',check_existing=True); NN.t.links.new(t.outputs[0],pp.inputs['Emission Color']); pp.inputs['Emission Strength'].default_value=5.
    b.b(x0-.05,x1+.05,y0-.05,y1+.05,.02,.036,M['kli_silver']); me=bpy.data.meshes.new('kli_feet'); me.from_pydata([(x0,y0,.0375),(x1,y0,.0375),(x1,y1,.0375),(x0,y1,.0375)],[],[(0,1,2,3)]); me.uv_layers.new(name='UVMap').data.foreach_set('uv',[0,0,1,0,1,1,0,1]); me.materials.append(m); o=bpy.data.objects.new('kli_feet',me); bpy.context.scene.collection.objects.link(o); o.matrix_world=F; o['lg']='glow'
    for y in(y0-.03,y1+.03): g.b(x0,x1,y-.006,y+.006,.036,.0375,M['kli_ledc'])
    # 협동로봇 작업대
    X0,X1,Y0,Y1,H=26.55,31.75,8.45,10.05,.9; b.b(X0,X1,Y0,Y1,H-.045,H,M['kli_ash']); b.b(X0+.12,X1-.12,Y0+.1,Y1-.1,H-.1,H-.045,M['kli_steel']); b.b(X0+.35,X1-.35,Y0+.2,Y1-.2,.3,.34,M['kli_ash']); g.b(X0+.02,X1-.02,Y1-.008,Y1+.004,H-.075,H-.055,M['kli_leda']); g.b(X0-.004,X0+.008,Y0+.02,Y1-.02,H-.075,H-.055,M['kli_leda'])
    for x in(X0+.3,(X0+X1)/2,X1-.3): b.b(x-.05,x+.05,Y0+.35,Y1-.35,.02,.06,M['kli_steel']); [b.b(x-.045,x+.045,y-.06,y+.06,.05,H-.1,M['kli_steel']) or b.b(x-.055,x+.055,y-.07,y+.07,.05,.5,M['kli_whl']) for y in(Y0+.5,Y1-.5)]
    for i,(x,y) in enumerate(ROBOT): b.cyl((x,y,H),.2,.02,M['kli_silver'],40); cobot(R,f'kli_cb{i}',x,y,H+.02,0,None,None,0,0,RS,qf=lambda t,i=i:reach(i,t))
    for i in range(5):                                                               # 부품 상자와 작업물
        x=27.1+i*1.02; b.b(x-.2,x+.2,Y0+.06,Y0+.32,H,H+.012,M['kli_joint'])
        for k in range(3): c=['kli_lid','kli_whl','kli_felt4'][(i+k)%3]; x_=x-.133+k*.133; b.b(x_-.058,x_+.058,Y0+.07,Y0+.3,H+.012,H+.03,M[c]); b.b(x_-.058,x_-.052,Y0+.07,Y0+.3,H+.03,H+.1,M[c]); b.b(x_+.052,x_+.058,Y0+.07,Y0+.3,H+.03,H+.1,M[c]); b.b(x_-.058,x_+.058,Y0+.07,Y0+.076,H+.03,H+.1,M[c]); b.b(x_-.058,x_+.058,Y0+.294,Y0+.3,H+.03,H+.075,M[c]); [s.cyl((x_+r.uniform(-.035,.035),Y0+r.uniform(.1,.26),H+.03),.012,r.uniform(.02,.05),M['kli_cop' if k%2 else 'kli_silver'],12) for _ in range(9)]
    for i in range(4): x=27.7+i*1.12; b.box((x+.45,9.62,H+.006),(.42,.3,.012),M['kli_char'],0); s.cyl((x+.36,9.62,H+.012),.055,.05,M['kli_silver'],36); s.cyl((x+.36,9.62,H+.062),.03,.03,M['kli_cop'],30); s.cyl((x+.52,9.57,H+.012),.035,.08,M['kli_whl'],30); s.cyl((x+.54,9.69,H+.012),.024,.04,M['kli_cop2'],24)
    place('circuit_board',F,28.65,9.72,H+.0,.4,.9); place('ratchet_wrench',F,30.6,9.88,H+.004,.3); place('office_notepads',F,27.0,9.78,H+.002,.3); place('stationery_supplies',F,27.35,9.86,H+.045,.8); place('clipboard',F,31.45,9.75,H,.2)
    b.b(X0-.1,X1+.1,Y1+.12,Y1+.95,.02,.034,M['kli_char']); g.b(X0-.1,X1+.1,Y1+.98,Y1+1.005,.02,.028,M['kli_ledc']); g.b(X0-.1,X1+.1,Y0-.45,Y0-.425,.02,.028,M['kli_ledc'])     # 발판과 협업 구역 표시
    for y in(8.85,9.7): g.b(X0+.2,X1-.2,y-.03,y+.03,2.76,2.775,M['kli_led']); b.b(X0+.15,X1-.15,y-.045,y+.045,2.775,2.84,M['kli_whl']); [s.cyl((x,y,2.84),.004,.74,M['r_blk'],6) for x in(X0+.6,X1-.6)]
    R.glow((X0+X1)/2,9.25,2.74,4.6,.9,130,(1,.95,.89)); [R.spot((x,10.9,2.85),(x,9.1,1.3),50,70,(1,.93,.85)) for x in(27.4,29.2,31.0)]
    ledwall(F,32.9,1.3,10.7,.42,2.77,'kli_light',e=1.5); b.b(32.88,32.91,1.24,10.76,.36,2.83,M['r_blk'])
    # 천장: 색이 번지는 흡음 배플
    for i,x in enumerate(np.arange(17.35,32.8,.34)): b.b(x-.022,x+.022,.35,11.05,2.95+.05*math.sin(i*.45),3.3,M[f'kli_felt{max(0,min(5,int(5.9-6*(i/46)**1.15+.4*math.sin(i*1.7))))}'])
    # 창가: 높낮이 책상
    for i in range(3): kdesk(R,27.6+i*2.0,1.9,PI,['kli_c','kli_a','kli_c'][i],20+i,stand=[.0,.3,0][i],chair=i!=1)
    plant(R,32.2,3.6,s=1.25,rot=1); plant(R,18.2,1.7,s=1.35,rot=2); place('tool_cart',F,26.6,2.2,.02,.2)
    # 왼쪽: 공구 벽과 준비 작업대
    b.b(18,32.2,YW-.05,YW-.01,1.02,2.7,M['kli_ashr']); b.b(18,32.2,YW-.72,YW-.05,.86,.9,M['kli_ash']); g.b(18.05,32.15,YW-.1,YW-.07,2.7,2.72,M['kli_led'])
    for x in np.arange(18.1,32,1.75): b.b(x,x+1.6,YW-.68,YW-.06,.1,.86,M['kli_whl']); [b.b(x+.08,x+1.52,YW-.695,YW-.68,z,z+.21,M['kli_felt5']) or b.b(x+.6,x+1.0,YW-.715,YW-.695,z+.15,z+.165,M['kli_cop']) for z in(.14,.38,.62)]
    for i in range(4): x=19.9+i*3.5; b.b(x-1.24,x+1.24,YW-.1,YW-.05,1.19,2.57,M['kli_whl']); I.scr(F,(x,YW-.09,1.88),2.36,1.26,['kli_c','kli_a','kli_c','kli_b'][i],PI,e=1.1,frame_=False)
    lay=Matrix.Rotation(PI/2,4,"X")
    for i,x in enumerate((20.6,21.0,21.5,25.9,26.3,27.9)): place(['adjustable_wrench','cross_pein_hammer','ratchet_wrench'][i%3],F,x,YW-.38+.05*(i%2),.92,.6+i*.9,1.1,tilt=lay)
    for x in(22.6,28.6): b.b(x-.35,x+.35,YW-.42,YW-.14,.9,1.08,M['kli_felt4']); b.b(x-.33,x+.33,YW-.40,YW-.16,1.06,1.081,M['kli_char'])
    for i,x in enumerate((19.4,24.6,29.6)): place(['metal_tool_chest','classic_laptop','industrial_microscope'][i],F,x,YW-.4,.9,[0,0,PI][i],[.45,.55,1][i])
    b.b(21.4,27.4,16.5,17.4,.98,1.03,M['kli_ash']); [b.b(x,x+.05,y,y+.05,.02,.98,M['kli_steel']) for x in(21.6,24.37,27.14) for y in(16.6,17.25)]; [b.b(x,x+.05,16.6,17.3,.02,.05,M['kli_steel']) for x in(21.6,24.37,27.14)]; b.b(21.6,27.19,17.25,17.29,.28,.32,M['kli_steel']); [inst(R,f'kli_stool{i%2}',stool(['kli_bou1','kli_bou3'][i%2]),22.2+i*1.1,16.05,.02,i,bevel=0) for i in range(5)]; place('classic_laptop',F,23.0,16.95,1.03,PI,.5); place('office_notepads',F,24.2,16.9,1.03,.4); place('potted_plant_02',F,25.6,16.95,1.04,0,.75); place('cardboard_box_01',F,30.7,17.1,.2,.4); b.cyl((29.6,16.6,.02),.32,.04,M['kli_steel'],40); b.cyl((29.6,16.6,.06),.17,.74,M['kli_whl'],40); cobot(R,'kli_cb3',29.6,16.6,.8,-1.2,(0.,.25,1.5,1.4),(.5,.12,.18,.2),.6,4.4,1.45); plant(R,31.9,16.0,s=1.2,rot=3,pot='kli_pot')
    for i in range(int(15.6/.1)): x=17.2+i*.1; l=.30 if i%10==0 else .18 if i%5==0 else .10; b.b(x-.003,x+.003,11.35-l,11.35,.02,.0225,M['kli_inlay'])
    for i in range(4): R.spot((*W(L*(.1+i*.27),1.6,3.2)[:2],3.1),W(L*(.1+i*.27),lb,1.2),26,75,(1,.82,.7))
    for x in(19,24,29): R.light(x,3.2,2.9,3.6,1.4,100); R.light(x,10.6,2.9,3.6,.6,70); R.light(x,17,3.08,3.4,1.6,130); up(R,x,8.6,2.55,4.6,4.6,55)
    day(R,20,9,5.5,5,420,2.85); day(R,28.5,6,8,8,620,2.85); day(R,25,17,14,4,620)
    for x in np.arange(19,32,2.6): R.spot((x,17.8,3.08),(x,YW,1.6),40,80)
    R.out(b,'k2',.003); R.out(s,'k2s',0,True); R.out(g,'k2g',0,glow=True)
# ---------------------------------------------------------------- 3. 노사관계: 사회적 대화의 원탁
C3=(42.5,6.25)
def arcprism(b,cx,cy,r0,r1,a0,a1,z0,z1,m,n=None,mt=None):
    n=n or max(2,int(abs(a1-a0)/.06)); A=np.linspace(a0,a1,n+1); v=[(cx+r*math.cos(a),cy+r*math.sin(a),z) for a in A for r,z in((r0,z0),(r1,z0),(r1,z1),(r0,z1))]
    f=[(4*i+k,4*i+4+k,4*i+4+(k+1)%4,4*i+(k+1)%4) for i in range(n) for k in(0,1,3)]; t=[(4*i+2,4*i+6,4*i+7,4*i+3) for i in range(n)]; b.add(v,f+[(0,1,2,3),(4*n+3,4*n+2,4*n+1,4*n)],m); b.add(v,t,mt or m)
# ---- 동작(9초): 비스듬히 돌아앉았던 의자들이 차례로 원탁을 향해 마주 앉고, 노·사·정 세 고리가 내려와 하나로 포개졌다가 다시 펼쳐진다
def union(t): return I.keys(t,[(0,0.),(2.5,0.),(4.7,1.),(5.7,1.),(7.7,0.)],ACT[2])
def facing(i,t): x=I.lt(t,ACT[2]); return I.smooth((x-.25-.105*i)/1.0)-I.smooth((x-6.6-.05*i)/1.3)
TURN=[58,-46,70,-62,42,-74,60,-50,72,-56,48,-68,62,-44,54,-66,74,-52]                                         # 쉬는 자세에서 의자가 돌아가 있는 각도
def halo(R,name,c,r,lean,m0,col,e=3.2):
    """매단 빛 고리. c: 펼친 자리, lean: 기운 방향과 정도(그쪽 가장자리가 올라간다), m0: 포개진 자리"""
    m=mat('kli_h'+name,'#1a0f0c',.4); N,p=nt(m); q=N.n('ShaderNodeSeparateXYZ',i0=N.n('ShaderNodeTexCoord').outputs['Object']); a=N.math('ARCTAN2',q.outputs[1],q.outputs[0]); w=N.math('POWER',N.math('MULTIPLY_ADD',N.math('SINE',N.math('SUBTRACT',a,3.5)),.5,.5),6); p.inputs['Emission Color'].default_value=hexc(col); N.t.links.new(N.math('MULTIPLY_ADD',w,e*.9,e*.75),p.inputs['Emission Strength'])
    fold=lambda t:Matrix.Translation(Vector(c).lerp(Vector(m0),union(t)))@Matrix.Rotation(math.hypot(*lean)*(1-union(t)),4,Vector((lean[1],-lean[0],0)).normalized()); T=fold(I.T0); b=MB(); b.lathe((0,0,0),[(r-.035,.045),(r+.035,.045),(r+.035,-.01),(r-.035,-.01),(r-.035,.045)],M['kli_cop'],160); o=b.obj('kli_hb'+name,0,True); o.matrix_world=R.F; I.anim(o,'fn',fold)
    g=MB(); g.lathe((0,0,0),[(r+.03,-.01),(r+.032,-.028),(r+.018,-.045),(r-.018,-.045),(r-.032,-.028),(r-.03,-.01)],m,160); o=g.obj('kli_hg'+name,0,True); o.matrix_world=R.F; o['lg']='glow'; I.anim(o,'fn',fold)
    for i in range(3):                                                                                         # 매단 줄: 천장 쪽은 그대로, 아래쪽은 고리를 따라간다
        l=Vector((r*math.cos(i*2.094+.4),r*math.sin(i*2.094+.4),.04)); top=T@l; top.z=3.22
        def wire(t,l=l,top=top): v=fold(t)@l-top; return Matrix.Translation(top)@v.to_track_quat('Z','Y').to_matrix().to_4x4()@Matrix.Diagonal((1,1,v.length,1))
        s=MB(); s.cyl((0,0,0),.0035,1.,M['kli_cop'],6); o=s.obj(f'kli_hc{name}{i}',0,True); o.matrix_world=R.F; I.anim(o,'fn',wire)
def room3(R):
    F=R.F; b=R.mb(); s=R.mb(); g=R.mb(); r=R_(6); cx,cy=C3
    # 천장: 동심원 목재 지붕
    n=128; soffit(R,33.1,49.36,.12,11.1,3.12,[(cx+4.72*math.cos(2*PI*i/n),cy+4.72*math.sin(2*PI*i/n)) for i in range(n)],.13); s.cyl((cx,cy,3.235),4.72,.01,M['kli_ceilglow'],96); s.lathe((cx,cy,0),[(4.685,2.80),(4.715,2.80),(4.715,3.25),(4.685,3.25),(4.685,2.80)],M['kli_ash'],144)
    for q in np.arange(.4,4.6,.262): z=2.86+.24*(1-(q/4.7)**2)**.8; s.lathe((cx,cy,z),[(q-.022,.13),(q-.022,0),(q+.022,0),(q+.022,.13),(q-.022,.13)],M['kli_ash'],112)
    for i in range(12): a=i*PI/6; s.rod((cx+.3*math.cos(a),cy+.3*math.sin(a),3.24),(cx+4.65*math.cos(a),cy+4.65*math.sin(a),2.98),.012,M['r_blk'],8)
    for i,(nm,c) in enumerate((('a','#ff5a30'),('b','#ffa860'),('c','#fff0dc'))):                             # 저마다 치우친 쪽이 같은 만큼 들려 있어(+ 모두 같은 기울기) 포개질 때 서로 엇갈려 부딪히지 않는다
        a=i*2.094+2.32; halo(R,nm,(cx+.42*math.cos(a),cy+.42*math.sin(a),2.35+.11*i),2.35,(.10*math.cos(a)+.09*math.cos(2.32),.10*math.sin(a)+.09*math.sin(2.32)),(cx,cy,2.10+.11*i),c)
    for x in(34.0,35.5,37.0,47.9): [(s.cyl((x,y,3.106),.05,.02,M['r_blk'],24),g.cyl((x,y,3.1),.034,.008,M['kli_led'],20)) for y in(1.6,3.4,5.2,7.0,8.8,10.6)]
    # 지름 6 m 원탁
    s.lathe((cx,cy,0),[(1.98,.70),(2.98,.70),(3.0,.712),(3.0,.738),(2.985,.75),(1.98,.75)],M['kli_ash'],160); s.lathe((cx,cy,0),[(1.955,.72),(1.955,.752),(1.985,.752),(1.985,.72)],M['kli_cop'],160); s.cyl((cx,cy,.72),1.957,.026,M['kli_blkg'],160)
    for i in range(150): a=2*PI*i/150; b.box((cx+2.3*math.cos(a),cy+2.3*math.sin(a),.38),(.05,.034,.64),M['kli_ashr'],a)
    s.cyl((cx,cy,.02),2.26,.68,M['kli_char'],96); g.lathe((cx,cy,0),[(2.36,.03),(2.36,.05),(2.34,.05)],M['kli_leda'],128); s.lathe((cx,cy,0),[(2.2,.02),(2.4,.02),(2.4,.03),(2.2,.03)],M['r_blk'],96)
    def setting(q):
        q.box((-.02,.0,.004),(.225,.31,.008),M['kli_whl'],.04); q.box((-.02,.0,.009),(.2,.285,.003),M['r_print'],.04); q.rod((.13,-.1,.006),(.14,.05,.006),.0045,M['kli_cop'],8); q.box((.24,.12,.011),(.075,.1,.022),M['r_blk']); P_=[(.24,.13,.02),(.24,.13,.16),(.24,.10,.27),(.24,.03,.335)]
        for a,c in zip(P_,P_[1:]): q.rod(a,c,.004,M['r_blk'],8); q.sph(c,.004,M['r_blk'],4)
        q.rod((.24,.03,.335),(.24,-.03,.36),.0095,M['r_blk'],12); q.rod((.24,.032,.334),(.24,.024,.337),.0115,M['kli_ledc'],12); q.cyl((-.24,.1,.0),.031,.095,M['r_glass'],20,.034,cap=False); q.cyl((-.24,.1,.001),.029,.055,M['kli_water'],20)
    for q in(4.05,): ring(b,[(cx+q*math.cos(2*PI*i/160),cy+q*math.sin(2*PI*i/160)) for i in range(160)],.014,.02,.0225,'kli_inlay')
    NS=18
    for i in range(NS):
        a=2*PI*i/NS+.12; w=a+PI/2+PI; inst(R,'kli_set',setting,cx+2.62*math.cos(a),cy+2.62*math.sin(a),.75,a+PI/2,bevel=.0015); cc=[1,2,1,3,2,1][i%6]; r.uniform(-.22,.22); q=(cx+3.38*math.cos(a),cy+3.38*math.sin(a)); inst(R,'kli_tubb',tub('kli_bou1',2),*q,.0,a+PI/2,bevel=0); o=inst(R,f'kli_tubt{cc}',tub(f'kli_bou{cc}',1),*q,.0,a+PI/2,bevel=0); o.name=f'kli_chair{i}'; I.anim(o,'fn',lambda t,i=i:Matrix.Rotation(math.radians(TURN[i])*(1-facing(i,t)),4,'Z'))
    for i in range(3): a=i*2.094+.5; place(['ceramic_vase_01','brass_vase_02','ceramic_vase_03'][i],F,cx+.35*math.cos(a),cy+.35*math.sin(a),.746,a,[1,1,.8][i])
    # 계단식 좌석
    A0,A1=math.radians(-138),math.radians(52); gap=math.radians(-43); ha=.115
    for k,(r0,r1,z1) in enumerate(((4.32,5.02,.42),(5.02,5.72,.84))):
        for a0,a1 in((A0+k*.03,gap-ha),(gap+ha,A1-k*.03)):
            arcprism(b,cx,cy,r0,r1,a0,a1,.02,z1-.05,M['kli_ashr']); arcprism(b,cx,cy,r0-.03,r1,a0,a1,z1-.05,z1,M['kli_ash']); zb=.02 if k==0 else .42; arcprism(g,cx,cy,r0-.012,r0-.002,a0+.01,a1-.01,z1-.068,z1-.052,M['kli_leda'])
            for a in np.arange(a0+.006,a1-.004,.052/r0): b.box((cx+(r0-.012)*math.cos(a),cy+(r0-.012)*math.sin(a),(zb+z1-.075)/2),(.02,.03,z1-.075-zb),M['kli_ashr'],a)
            a=a0+.04
            while a<a1-.13:
                w=.62/r0
                if r.random()<.72: arcprism(s,cx,cy,r0+.05,r0+.5,a,a+w-.012,z1,z1+.075,M[f'kli_bou{r.choice([1,1,2,3])}'],6)
                a+=w+.02
    for k in range(4): arcprism(b,cx,cy,4.32+k*.35,5.72,gap-ha,gap+ha,.02+.21*k,.02+.21*(k+1),M['kli_ash']); arcprism(g,cx,cy,4.322+k*.35-.004,4.322+k*.35,gap-ha+.01,gap+ha-.01,.21*(k+1)-.02,.21*(k+1)-.005,M['kli_leda'])
    # 끝 벽: 물결 루버와 겹치는 세 원(노·사·정)
    X=49.36; b.b(X-.05,X,.45,11.2,0,3.12,M['kli_terra'])
    for i,y in enumerate(np.arange(.55,11.15,.085)): dd=.07+.10*(.5+.5*math.sin(y*1.15+.6))*(.6+.4*math.sin(y*.43)); b.b(X-.05-dd,X-.05,y-.017,y+.017,.12,3.1,M['kli_ashr'])
    g.b(X-.09,X-.055,.5,11.15,.05,.075,M['kli_leda']); g.b(X-.09,X-.055,.5,11.15,3.1,3.115,M['kli_leda'])
    for i,(y,z,c) in enumerate(((6.62,1.62,'kli_ledc'),(5.58,1.62,'kli_leda'),(6.1,2.24,'kli_led'))):
        A=[2*PI*k/72 for k in range(73)]
        for a,q in zip(A,A[1:]): g.rod((X-.26-.02*i,y+.7*math.cos(a),z+.7*math.sin(a)),(X-.26-.02*i,y+.7*math.cos(q),z+.7*math.sin(q)),.016,M[c],10)
    # 동선 끝: 붉은 벽감
    b.b(X-.04,X,11.2,YW,0,3.12,M['kli_terra']); g.b(X-.07,X-.045,11.9,14.1,.05,.08,M['kli_leda']); plant(R,48.7,13.0,s=1.35,rot=1); plant(R,48.6,15.3,s=1.15,rot=3)
    # 왼쪽: 라운지와 자료장
    bookwall(R,34.2,41.6,YW-.02,21); nook(R,45.6,17.4,0,2); slats(b,41.9,49.2,YW-.02,.1,3.1,'kli_ashr'); plant(R,42.3,18.6,s=1.25,rot=5)
    s.cyl((37.6,17.0,.71),.75,.035,M['kli_ash'],64); s.cyl((37.6,17.0,.04),.045,.67,M['r_blk'],20); s.cyl((37.6,17.0,.02),.36,.02,M['r_blk'],40); [seat(R,37.6+1.1*math.cos(a),17+1.1*math.sin(a),a+PI/2,c) for a,c in((.4,1),(2.0,3),(3.6,2),(5.1,1))]; place('potted_plant_04',F,37.6,17,.75,0,1.2)
    plant(R,34.0,1.5,s=1.3,rot=4); plant(R,37.5,1.6,s=1.3,rot=2,pot='kli_pot'); place('modern_arm_chair_01',F,36.4,3.4,.02,2.5); place('side_table_tall_01',F,36.9,2.5,.02)
    for i in range(6): a=i*PI/3; R.spot((cx+3.9*math.cos(a),cy+3.9*math.sin(a),2.8),(cx+2.2*math.cos(a+.3),cy+2.2*math.sin(a+.3),.7),34,62,(1,.88,.74))
    for x in(35,40,46): R.light(x,1.0,3.08,3.4,.7,70); R.light(x,10.9,3.08,3.4,.3,45); R.light(x,17,3.08,3.4,1.6,130)
    for y in(2.2,4.2,8.2,10.2): R.spot((47.9,y,3.05),(49.3,y,1.5),45,60,(1,.86,.72))
    for y in(12.0,14.6,17): R.spot((47.6,y,3.05),(49.3,y,1.4),60,60,(1,.86,.72))
    for x in np.arange(35,49,2.4): R.spot((x,17.9,3.08),(x,YW,1.4),70,80)
    R.light(cx,cy,2.75,6,6,150); up(R,35,6,2.0,3,8,60); R.light(35,6,3.08,2.4,8,110); day(R,cx,cy,8,8,620,2.7); day(R,35.2,6,3.6,9,460); day(R,41,17,15,4,620); day(R,48,6,2,9,160)
    R.out(b,'k3',.003); R.out(s,'k3s',0,True); R.out(g,'k3g',0,glow=True)
ACT={0:8,1:10,2:9}                                  # 동작 한 바퀴(초)
LABS=[ # 연구실 멈춤: 이름, 카메라, 시선, 렌즈
 ('market',(1.5,13.0,1.62),(10.0,6.4,1.58),19),('workplace',(18.9,13.0,1.62),(26.8,7.0,1.45),19),('dialogue',(36.7,12.4,1.68),(43.4,6.3,1.5),18.5)]
def hold(R,k,old):
    """방 k 에서 새로 생긴 동작은 카메라가 그 방에 있을 때만 움직인다(문 너머로 보이는 방은 쉬는 자세. 방마다 한 바퀴 길이가 다르다)"""
    Fi=R.F.inverted(); cam=lambda:bpy.context.scene.camera; here=lambda:cam() is not None and sum((Fi@cam().location).x>x for x in R.PX)==k
    for q in set(I.ANIM)-old:
        kind,B,a=I.ANIM[q]
        if kind=='fn': I.ANIM[q]=(kind,B,(lambda t,g=a[0]:g(t if here() else I.T0),))
def build(R):
    kmats(); shell(R,fl=('kli_tz','kli_res','kli_par'),ceil=('open','open','open'),door='kli_ashr')
    for k,f in enumerate((room1,room2,room3)): n=set(I.ANIM); f(R); hold(R,k,n)
    for x0,x1 in((.1,16.9),(17.1,32.9),(33.1,49.3)): vault(R,x0,x1); path(R,x0,x1); leftceil(R,x0,x1)
