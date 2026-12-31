"""KEI 별관(국가기후위기적응센터, KT&G세종타워A 5층) 장면. 기준은 ANNEX.md. 외관 치수는 로드뷰·항공 화면 측량, 내부 배치는 창작
  build(interior=True)  하늘·거리·정부세종청사·타워 전체 장면      inside()  내부 전용 가벼운 장면
  STOP  건물 앞 멈춤 (카메라, 시선, 렌즈)                           APP  멈춤에서 5층 남쪽 유리까지의 중간 카메라(월드 좌표)
  entry(LABS[0]), mix(카메라)  진입 클립의 열쇠 카메라와 보정 비율
  창밖 파노라마(내부 장면용): python annex.py pano   → W4.PANO/KACCC_<시간대>.hdr   (GPU 가 붐비면 CUDA_VISIBLE_DEVICES= XP=numpy CPU=16 PW=4096)
좌표는 annex_kit.py, 타워는 annex_tower.py, 주변은 annex_env.py"""
import sys,os,time; sys.path.insert(0,'/srv/campus/blender')
if __name__=='__main__' and 'CUDA_VISIBLE_DEVICES' not in os.environ: from importlib import import_module; LOCK=import_module('try').gpu()
from annex_kit import *
import world4 as W4, interior as I, annex_tower as TW, annex_env as EN
# 바깥선: ANNEX.md 의 남쪽 꼭짓점은 실제로 두 면을 4.7 m 씩 깎은 빗면이다
FOOT=[(-96.9,-20.1),(-79.5,20.3),(-50.3,66.4),(20.3,27.5),W(TW.CH,0),W(0,TW.CH),(-89.9,-22.7)]
HOLE=[(-65.9,-1.3),(-27.3,-13.0),(-23.4,-13.0),(-20.7,-11.3),(-7.9,19.8),(-48.3,30.6),(-51.0,30.2),(-53.2,28.7)]
PX,END=[18],36.
def F5(): return B0@Matrix.Translation((0,0,Z5))
P5=lambda x,y,z:tuple(F5()@Vector((x,y,z)))
STOP=((113.,-179.,60.5),(0.,-24.,9.),28)
APP=[((34.,-124.,34.),(-19.,-40.,20.),27),((-10.,-78.,22.),P5(5.,11.4,1.6),24),(P5(-2.4,11.72,1.62),P5(10.,10.6,1.55),21),(P5(.75,11.8,1.60),P5(10.5,8.6,1.58),21)]
SUN={'dawn':(12,100),'day':(43,150),'dusk':(9,238),'night':(38,140)}       # 두 면이 함께 빛을 받는 방위
KEY='KACCC'
def entry(lab):
    """진입 경로의 열쇠 카메라: 멈춤 → APP → 첫 방. lab=(이름,(카메라),(시선),렌즈) 는 inst_kaccc.LABS[0]"""
    return [STOP,*APP,(P5(*lab[1]),P5(*lab[2]),lab[3])]
def mix(p):
    """카메라 위치 → (실외·실내 보정 비율, 실내 조명 비율). world4.blend 에 그대로 넣는다. 유리(x=0)에 다가갈수록 실내 보정으로 넘어간다"""
    x=float((F5().inverted()@Vector(p[:3])).x); return float(np.interp(x,[-26,-8,-2.4,0,.75,1.6],[0,.18,.45,.80,.93,1])),float(np.interp(x,[-32,-12,-4],[0,.5,1]))
def sky(pano=None,sun=None): W4.SUN.update(SUN if sun is None else sun); W4.setup(pano,None)
def room():
    import real; inv=F5().inverted(); return real.Room(F5(),PX,END,[tuple((inv@Vector((*p,0)))[:2]) for p in FOOT],(0,1),KEY)
def bare(o):
    """공용 껍데기의 창틀·블라인드(1.6 m 간격)를 걷어 낸다. 이 건물은 실제 창이 벽에 뚫려 있다"""
    import bmesh; ix={i for i,m in enumerate(o.data.materials) if m and m.name in('r_blk','r_blind','r_alu')}
    if o.name.split('.')[0]!='RB_wall' or not ix: return
    b=bmesh.new(); b.from_mesh(o.data); bmesh.ops.delete(b,geom=[f for f in b.faces if f.material_index in ix and f.calc_center_median().y<.32 and f.calc_center_median().z>.44],context='FACES'); b.to_mesh(o.data); b.free()
def trim(o,c=.10):
    """빗면(x+y<4.7) 밖으로 나온 부분을 잘라 낸다"""
    import bmesh; b=bmesh.new(); b.from_mesh(o.data); q=(TW.CH/2+c)*1.; bmesh.ops.bisect_plane(b,geom=b.verts[:]+b.edges[:]+b.faces[:],plane_co=(q,q,0),plane_no=(-1,-1,0),clear_outer=True); b.to_mesh(o.data); b.free()
def fill5():
    """5층 내부(inst_kaccc)를 층 좌표에 넣는다. 남동 모서리는 빗면에 맞춰 자른다"""
    import real, inst_kaccc as KC
    I.mats(); I.protos(); real.mats(); S0=set(bpy.data.objects); R=room(); KC.build(R)
    for o in set(bpy.data.objects)-S0:
        if o.type=='MESH' and o.name.split('.')[0] in('RB_floor','RB_ceil','RB_wall'): bare(o); trim(o)
    for o in bpy.data.collections['T_K'].objects:                         # 남쪽·빗면 안쪽 마감은 방의 벽 재질로
        if o.data.name.startswith('lin') and o['f']==4 and abs((o.matrix_world.to_3x3()@Vector((1,0,0))).dot(Vector((*EX,0))))<.9 and 'kaccc_wall' in M: o.data.materials[0]=M['kaccc_wall']
    inv=F5().inverted(); bpy.context.view_layer.update()
    for o in set(bpy.data.objects)-S0:                                     # 전시물도 빗면 밖으로 나온 끝은 자른다
        L=inv@o.matrix_world
        if o.type in('EMPTY','LIGHT','CURVE') and not o.parent and L.translation.x+L.translation.y<TW.CH+.15 and -1<L.translation.z<4: bpy.data.objects.remove(o); continue
        if o.type=='LIGHT' and o.data.type=='AREA':                          # 면광원 귀퉁이가 빗면 밖으로 나가 외벽에 얼룩을 만들지 않게 안으로 민다
            w,h=o.data.size/2,(o.data.size_y if o.data.shape in('RECTANGLE','ELLIPSE') else o.data.size)/2; e=TW.CH+.45-min((L@Vector((i*w,j*h,0))).x+(L@Vector((i*w,j*h,0))).y for i in(-1,1) for j in(-1,1))
            if e>0: o.matrix_world=F5()@Matrix.Translation((e/2,e/2,0))@L
            continue
        if o.type!='MESH' or o.name.startswith('RB_') or o.parent: continue
        q=[L@Vector(v) for v in o.bound_box]
        if min(v.x+v.y for v in q)>TW.CH+.12: continue
        if max(v.x+v.y for v in q)<TW.CH: bpy.data.objects.remove(o); continue
        if max(abs(L[i][j]-(i==j)) for i in range(4) for j in range(4))<1e-4: trim(o)
    common(R); return R
def windowglow(R):
    """밖에서 볼 때 5층이 가장 환하도록 창가를 밝힌다(공용 내부 파일은 그대로): 수조 뒷면에 물빛 판, 창 위 안쪽에 숨긴 따뜻한 선조명, 서쪽 세 창과 수조 옆 창의 말아 올린 블라인드"""
    import inst_kaccc as KC
    m=mat('cm_sea','#02161c',.35); N,p=nt(m); im=N.n('ShaderNodeTexImage',{'extension':'EXTEND'},Vector=N.n('ShaderNodeUVMap').outputs[0]); im.image=bpy.data.images.load(I.TX+'kaccc_sky.jpg',check_existing=True); N.t.links.new(im.outputs[0],p.inputs['Emission Color']); p.inputs['Emission Strength'].default_value=3.0; mat('cm_warm','#ffd2a0',.5,emit=9.); mat('cm_blind','#f3e6d0',.8)
    n=70; u=np.linspace(0,1,n+1); V=[KC.A(KC.RO+.07,KC.A0-.25+(KC.A1-KC.A0+.5)*i,z) for i in u for z in(.5,2.98)]; KC.mesh(R,'cm_sea',V,[(2*i,2*i+2,2*i+3,2*i+1) for i in range(n)],'cm_sea',uv=[(.56+.44*i,v) for i in u for v in(.03,.86)],smooth=True,glow=True)
    k=K(F5()); l=K(F5())                                                                   # 창 위 선조명 갓: 층 좌표, 빛은 아래와 창 쪽으로
    def cove(a,c,e):
        a,c=np.array(a),np.array(c); L=float(np.linalg.norm(c-a)); g=math.atan2(*(c-a)[::-1]); m_=(a+c)/2; f=k.fr; k.fr=l.fr=F5()@Matrix.Translation((*m_,0))@Matrix.Rotation(g,4,'Z'); k.b(-L/2,L/2,-.05,.05,2.93,3.02,M['r_blk']); k.b(-L/2,L/2,-.05,-.04,2.90,2.94,M['r_blk']); l.b(-L/2+.02,L/2-.02,-.036,.044,2.921,2.929,M['cm_warm'])
        for i in range(max(1,round(L/6))): n=max(1,round(L/6)); o=R.glow(0,0,0,L/n*.94,.09,e*L/n,(1,.80,.56)); d=Vector((0,-.52,-.85)); o.matrix_world=k.fr@Matrix.Translation((-L/2+L*(i+.5)/n,0,2.90))@d.to_track_quat('-Z','Y').to_matrix().to_4x4()
        k.fr=l.fr=f
    c0,c1=TW.C.p(.55,.66),TW.C.p(6.1,.66); cove(c0,c1,46); cove((5.6,.62),(17.75,.62),40); cove((18.3,.62),(35.5,.62),34); cove((.62,11.3),(.62,5.7),34); cove((.62,23.4),(.62,14.75),46)
    o=bpy.data.objects.new('cm_cove',k.mesh('cm_cove')); o.matrix_world=Matrix.Translation(OC[o.data.name]); bpy.context.scene.collection.objects.link(o); o=bpy.data.objects.new('cm_covel',l.mesh('cm_covel')); o.matrix_world=Matrix.Translation(OC[o.data.name]); bpy.context.scene.collection.objects.link(o); o['lg']='glow'
    q=Q(); lit('cm_lit',1.); h1=TW.WIN[4][1]                          # 블라인드: 위쪽이 밝은 천
    def blind(F,s,w,h,e): f=F5().inverted()@F.m; q.q([tuple(f@Vector((s-w/2+.07,.13,h1-h+.0))),tuple(f@Vector((s+w/2-.07,.13,h1-h))),tuple(f@Vector((s+w/2-.07,.13,h1+.02))),tuple(f@Vector((s-w/2+.07,.13,h1+.02)))],'cm_lit',(e*.38,e*.38,e,e),(1.,.76,.50)); q.box(-.012,.012,-w/2+.07,w/2-.07,-.012,.012,'cm_lit',e*.4,(.9,.85,.8),f@Matrix.Translation((s,.13,h1-h))@Matrix.Rotation(math.pi/2,4,'Z'))
    for s,h in((-14.75,.95),(-17.45,.75),(-20.15,1.15),(-9.05,.45),(-6.4,.65)): blind(TW.S,s,1.85,h,1.35)
    for i,(s,w) in enumerate(TW.bays(TW.E)[0]):
        if s<17.6: blind(TW.E,s,w,[.65,.65,.85,.45,.85,.65][i%6],1.35)
    w=(TW.CW[1]-TW.CW[0]-.1)/5; [blind(TW.C,TW.CW[0]+.05+w*(i+.5),w+.10,[.46,.46,.62,.62,.46][i],1.35) for i in range(5)]
    o=q.build('cm_blinds','glow'); o.matrix_world=F5()
    for F,s,w in[(TW.S,-y,1.7) for y in(6.4,9.05,11.7,14.75,17.45,20.15)]+[(TW.C,sum(TW.CW)/2,4.9)]+[(TW.E,s,1.55) for s,_ in TW.bays(TW.E)[0] if s<17.6]:      # 창틀 둘레에 걸리는 빛: 창 머리 밑에 숨긴 가는 등
        l=bpy.data.lights.new('rev','AREA'); l.shape='RECTANGLE'; l.size=w; l.size_y=.04; l.energy=11*w; l.color=(1,.76,.48); o=bpy.data.objects.new('rev',l); bpy.context.scene.collection.objects.link(o); o['lg']='glow'; o.visible_camera=False; o.visible_glossy=False; o.matrix_world=F.mx(s,h1-.02,-.12)@Vector((0,-.42,-.90)).to_track_quat('-Z','Y').to_matrix().to_4x4()
def common(R):
    windowglow(R)
    """방 뒤(y>19.6)의 복도와 안마당 쪽 창, 5층 나머지 바닥·천장"""
    b=R.mb(); h=TW.HOLE; b.b(0.1,36.2,20.05,23.6,0,.02,M['r_conc']); b.b(.1,36.2,20.05,23.6,3.2,3.25,M['r_ceil']); b.b(36.05,36.2,.1,23.6,0,3.6,M['r_plas']); R.out(b,'cm_floor',0)
    q=R.mb()
    for x in np.arange(3,35,5.): q.b(x-1.4,x+1.4,21.6,21.66,3.18,3.195,M['r_led']); R.light(x,21.6,3.17,2.8,.08,40)
    R.out(q,'cm',.003)
def edgehaze(aov=True):
    """먼 산과 지붕선의 검은 외곽선을 없앤다. 공용 후처리(world4._linear, fx.air)는 하늘과 물체가 반씩 섞인 경계 화소에도 물체의 안개를 곱해 어두운 줄이 남는다.
    여기서는 물체가 덮은 비율(cov)을 함께 렌더해 하늘과 물체를 나눠 안개를 주고 다시 합친다. 공용 파일은 고치지 않고 이 프로세스 안에서만 바꾸며, cov 가 없는 장면은 원래 함수를 그대로 쓴다"""
    if aov: vl=bpy.context.view_layer; a=vl.aovs.add(); a.name='cov'; a.type='VALUE'; g=bpy.data.node_groups['Haze']; x=g.nodes.new('ShaderNodeOutputAOV'); x.aov_name='cov'; x.inputs['Value'].default_value=1.
    if hasattr(W4,'_linear0'): return
    fx=W4.fx; xp=W4.xp; to=W4.to; W4._linear0=W4._linear
    def lin(P,kind,k):
        if 'cov' not in P or 'haze' not in P or k not in W4.HORIZ: return W4._linear0(P,kind,k)
        g=W4.LOOKS[kind][k]; c=0
        for n,w in g['w'].items():
            if 'Combined_'+n in P: c=c+xp.nan_to_num(P['Combined_'+n],posinf=0,neginf=0)*to(np.asarray(w,'f4'))
        cv=xp.squeeze(to(P['cov'])); A=xp.maximum(cv,1e-3); a=xp.clip(cv,0,1)[...,None]; f,d,z=[xp.squeeze(to(P[n]))/A for n in('haze','dist','alt')]; hc=W4.hazecol(k,f.shape)*to(np.asarray(g['w'].get('env_'+k,0),'f4')); night=k=='night'
        # 하늘 층: 하늘만 있는 이웃 화소의 평균으로 경계 화소의 하늘색을 되살린다
        m=(a<.004).astype('f4'); w=fx.box(fx.box(m,3,0),3,1); s=xp.where(m>.5,c,xp.where(w>1e-3,fx.box(fx.box(c*m,3,0),3,1)/xp.maximum(w,1e-3),hc)); G=c-(1-a)*s; fc=1.
        if night: q=1/(1+s.max(-1,keepdims=True)/.30); s=s*q; hs=hc/(1+hc.max(-1,keepdims=True)/.30); fc=.66
        else: hs=hc
        el=xp.arcsin(xp.clip(fx.rays(f.shape)[...,2],-1,1)); L3=to(np.array([.2126,.7152,.0722],'f4'))      # 가장 먼 산은 바로 뒤 하늘보다 조금 어둡게: 능선 높이의 하늘 밝기를 열마다 잰다
        w=(m*(fx.sm(el,.03,.045)*(1-fx.sm(el,.085,.12)))[...,None]).astype('f4'); sh_=max(4,f.shape[1]//14); u0=fx.box(((s@L3)[...,None]*w).sum(0,keepdims=True),sh_,1); u1=fx.box((hs@L3)[...,None].mean(0,keepdims=True)*w.sum(0,keepdims=True),sh_,1); e0=1e-3*f.shape[0]; hl=hs@L3; e0=e0*hl.mean(); rt=xp.clip((u0+.70*e0)/(u1+e0)*(.80 if night else .92),.25,1.)
        hg=hs*fc; h=(f*g.get('hz',1))[...,None]; G=G*(1-h)+a*hg*h*.95                         # 거리 안개
        zc=float(bpy.context.scene.camera.location.z); z0=-20.; H=g.get('fogh',40.); dz=xp.where(xp.abs(z-zc)<.5,.5,z-zc); tau=d*H*(xp.exp(-(zc-z0)/H)-xp.exp(-xp.maximum(z-z0,0)/H))/dz; h=(1-xp.exp(-xp.clip(tau,0,None)*g.get('fog',0)/1000.))[...,None]; col=hg
        if not night: ph=xp.clip(fx.rays(f.shape)@to(fx.sundir(*W4.SUN[k])),0,1)**10; col=hg*(1+.9*ph[...,None])+to(np.asarray(g['w'].get('sun_'+k,0),'f4'))*(ph*g.get('sca',0))[...,None]
        G=G*(1-h)+a*col*h; h=(fx.sm(d,3800,10500)*g.get('far',0))[...,None]; G=G*(1-h)+a*hs*rt*h
        h=((1-fx.sm(el,-.004,.045))*g.get('far',0))[...,None]; s=s*(1-h)+hs*h; return G+(1-a)*s
    W4._linear=lin; W4.linear=lambda P,kind,k:W4.back(W4._linear({q:W4.to(v) for q,v in P.items() if q in {'Combined_'+n for n in W4.LOOKS[kind][k]['w']}|{'haze','dist','alt','cov'}},kind,k))
def slim(n=1024):
    """그래픽 메모리 절약: 하늘과 전시 화면을 뺀 큰 텍스처를 n 픽셀로 줄인다(한 화소가 2 mm 남짓이라 화면에서는 차이가 없다)"""
    U={q.image for m in bpy.data.materials if m.users and m.node_tree for q in m.node_tree.nodes if q.type in('TEX_IMAGE','TEX_ENVIRONMENT') and q.image}; t=time.time(); c=0
    for im in U:
        w,h=im.size; k=n/max(w,h,1)
        if k<1 and not im.filepath.lower().endswith(('.hdr','.exr')) and not im.name.startswith(('kaccc','globe')) and 'tree_small' not in im.name:
            try: im.scale(max(1,int(w*k)),max(1,int(h*k))); c+=1
            except Exception as e: print('줄이지 못함',im.name,e)
    print('텍스처 줄임',c,round(time.time()-t,1),flush=True)
def build(interior=True):
    t=time.time(); bpy.ops.wm.read_factory_settings(use_empty=True); sky(); X.materials(); mat('cityroof','#8b8f8d',.85); D.materials(); materials(); import full; full.ground_tex(); I.mats()
    interior=bool(interior) and os.path.exists(f'{ROOT}/blender/inst_kaccc.py')
    q=Q(); TW.build(True,interior); EN.build(q); q.build('G_lit','city')
    if interior: fill5()
    mt=bpy.data.materials; mt['apt'].node_tree.nodes['NIGHT'].outputs[0].default_value=.40
    if os.environ.get('SLIM','1')=='1': slim()
    W4.assign(lambda o:False); edgehaze(); print('별관 장면',round(time.time()-t,1),flush=True)
def inside():
    """내부 전용: 5층과 위아래 띠, 창밖은 파노라마(없으면 하늘만)"""
    bpy.ops.wm.read_factory_settings(use_empty=True); have=os.path.exists(f'{W4.PANO}/{KEY}_dawn.hdr'); sky(KEY if have else None); X.materials(); materials(); I.mats(); TW.midrise(True); TW.slabs()
    for o in list(bpy.data.collections['T_K'].objects):
        if o['f'] not in(3,4,5) and o['k']!='slab' or o['k']=='slab' and o['f'] not in(4,5): bpy.data.objects.remove(o)
    fill5(); W4.assign(lambda o:False)
def savehdr(path,a):
    """선형값 그대로 Radiance HDR 로 쓴다. bpy 의 Image.save() 는 sRGB 감마를 입혀 저장해 창밖이 뿌옇게 뜬다"""
    a=np.clip(np.nan_to_num(a),0,None).astype('f8'); h,w,_=a.shape; m=a.max(-1); _,e=np.frexp(np.maximum(m,1e-32)); f=np.ldexp(256.,-e)[...,None]; q=np.where((m>1e-32)[...,None],np.minimum(a*f,255),0).astype('u1'); q=np.concatenate([q,np.where(m>1e-32,np.clip(e+128,0,255),0).astype('u1')[...,None]],-1)
    n=128; assert w%n==0; c=q.transpose(0,2,1).reshape(h,4,w//n,n); r=np.concatenate([np.full((h,4,w//n,1),n,'u1'),c],-1).reshape(h,-1); hd=np.tile(np.array([2,2,w>>8,w&255],'u1'),(h,1))
    with open(path,'wb') as o: o.write(f'#?RADIANCE\nFORMAT=32-bit_rle_rgbe\n\n-Y {h} +X {w}\n'.encode()); o.write(np.concatenate([hd,r],1).tobytes())
RAW='/srv/render/annex/pano_raw.exr'
def pano():
    """5층 창가에서 본 네 시간대 360도 배경. 타워 자신은 숨긴다. REBAKE=1 이면 받아 둔 원본(RAW)으로 색만 다시 굽는다"""
    w=int(os.environ.get('PW',6144)); re_=os.environ.get('REBAKE')=='1' and os.path.exists(RAW)
    if re_: bpy.ops.wm.read_factory_settings(use_empty=True); sky(); edgehaze(False)
    else: build(False); W4.engine((w,w//2),int(os.environ.get('SPP',64)),6,3)
    s=bpy.context.scene; c=s.camera; c.location=P5(9.,6.,1.6); c.rotation_euler=(math.pi/2,0,-math.pi/2); c.data.type='PANO'; os.makedirs(W4.PANO,exist_ok=True); dn=W4.Denoiser(); from PIL import Image
    try: c.data.panorama_type='EQUIRECTANGULAR'
    except Exception: c.data.cycles.panorama_type='EQUIRECTANGULAR'
    bpy.context.view_layer.update()
    if not re_:
        s.cycles.use_auto_tile=True; s.cycles.tile_size=1536; cpu=int(os.environ.get('CPU','0'))
        if cpu: s.cycles.device='CPU'; s.render.threads_mode='FIXED'; s.render.threads=cpu
        for o in bpy.data.objects:
            if o.get('b')=='K': o.hide_render=True
        os.makedirs(os.path.dirname(RAW),exist_ok=True); s.render.filepath=RAW; cpu or getattr(__import__('importlib').import_module('try'),'ensure',int)(); bpy.ops.render.render(write_still=True)
    P=W4.readexr(RAW)
    for l in W4.LOOKN:
        # 실내 보정값에서 하늘 가중치가 다시 곱해지므로 나눠 둔다 → 전체 장면에서 본 창밖과 같은 밝기
        g=W4.LOOKS['in'][l]; w0=np.asarray(g['w']['env_'+l],'f4'); a=dn(W4.linear(P,'in',l),np.clip(P['Denoising Albedo'],0,1),P['Denoising Normal'])/w0; h,w,_=a.shape
        savehdr(f'{W4.PANO}/{KEY}_{l}.hdr',a)
        Image.fromarray((W4.agx(a[::4,::4]*w0*2**g['exp'],g)*255).astype('uint8')).save(f'{W4.PANO}/{KEY}_{l}.jpg',quality=90)
if __name__=='__main__' and sys.argv[1:2]==['pano']: pano(); print('창밖 끝',flush=True)
