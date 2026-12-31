"""기관이 바뀔 때: 카메라가 바닥 단면을 지나 아래층으로 내려가는 영상(48fps)
  python ride.py out KEI 4 [장들]      앞 기관의 마지막 방에서 바닥 단면 한가운데까지      → $OUT/KEI_4_out/{k:04d}_{시간대}.jpg   k=0..H
  python ride.py in  STEPI 0 [장들]    바닥 단면 한가운데에서 다음 기관의 첫 방까지        → $OUT/STEPI_0_in/{k:04d}_{시간대}.jpg  k=H..N
  python ride.py band B                페이지에서 쓰는 단면 띠 한 장(정사영)               → $OUT/slab_B.jpg
  python ride.py still NYPI 0          도착 순간이 정지 화면과 다른 방(AT)의 그림
  python ride.py join KEI 4 STEPI 0    둘을 이어 morph/out/ride_KEI_STEPI/{k:04d}_{시간대}.jpg 로 놓는다(그다음 crisp.py leg ride_KEI_STEPI)
단면은 카메라에 붙여 짓고, 한가운데에서는 화면에 단면만 보인다. 그래서 두 방을 따로 렌더해 맞대도 이어진다
환경값: OUT= RES=1920x1080 SPP=48 LOOK=day,night"""
import sys,os,math,time; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
FPS=48; N=100; H=48; TH=1.5; DF=1.3; LM=21.; VM=1.15; CB=3.62
OUT=os.environ.get('OUT','/srv/render/ride'); COL={'A':'#ff6b62','B':'#5db4ee','C':'#74d38f','D':'#ffa14a'}
if __name__=='__main__' and sys.argv[1]!='join': import importlib; TRY=importlib.import_module('try'); LOCK=TRY.gpu(True)
def her(x,p,q,m,n,T):
    """0..1 에서 p→q, 양 끝 빠르기 m, n (m/s), 걸리는 시간 T"""
    return (2*x**3-3*x**2+1)*p+(x**3-2*x**2+x)*T*m+(-2*x**3+3*x**2)*q+(x**3-x**2)*T*n
sm=lambda a,b,x:(lambda t:t*t*(3-2*t))(min(1,max(0,(x-a)/(b-a))))
def section(F,x,y,yaw,top,b,band=False):
    """바닥 단면. (x,y)=카메라 자리, yaw=보는 방향(라디안), top=단면 윗면 높이. 앞면은 카메라에서 DF 앞"""
    import bpy; from lib import MB,mat,M,NT; from mathutils import Matrix,Vector; from assets import pbr
    c,s=math.cos(yaw),math.sin(yaw); L=F@Matrix(((s,c,0,x+c*(DF+.012)),(-c,s,0,y+s*(DF+.012)),(0,0,1,top),(0,0,0,1)))       # 단면 좌표: x 오른쪽, y 안쪽(깊이), z 위(윗면 0)
    pbr('rd_conc','concrete_wall_008',2.2,rough=.82,bump=.7,val=.80,sat=.3); pbr('rd_conc2','brushed_concrete',1.8,rough=.85,bump=.6,val=.45,sat=.2); mat('rd_galv','#b9c0c6',.34,.92); mat('rd_galv2','#8f979e',.42,.9); mat('rd_blk','#0d0f12',.6); mat('rd_steel','#5c636a',.4,.9); mat('rd_red','#b3261c',.35,.1,coat=.4); mat('rd_wht','#e9ecee',.5); mat('rd_blu','#2f6fae',.42); mat('rd_grn','#2e8a5e',.42); mat('rd_org','#d9772b',.5); mat('rd_yel','#d8b23a',.5); mat('rd_alu','#d7dbdf',.28,.95); mat('rd_ins','#c9ccd0',.45,.55); mat('rd_oak','#a5794f',.5)
    mat('rd_led',COL[b],.4,emit=9.); mat('rd_warm','#ffe2bd',.4,emit=11.)
    W=6.5; O=[]
    def done(q,n,bev=0,sm_=False): o=q.obj('ride_'+n,bev,sm_); O.append(o); return o
    q=MB(L); q.b(-W,W,0,1.1,-.022,0,M['rd_alu']); q.b(-W,W,.0,.03,-.175,-.165,M['rd_alu']); q.b(-W,W,.0,1.1,-.05,-.022,M['rd_oak']); done(q,'top',.002)
    q=MB(L); q.b(-W,W,.006,.02,-.0615,-.0515,M['rd_led']); q.b(-W,W,.006,.02,-1.4435,-1.4335,M['rd_led']); done(q,'led')
    q=MB(L)                                                                                                       # 이중 바닥: 받침 기둥과 통신선
    for i in range(-10,11): q.cyl((i*.6+.13,.10,-.175),.011,.125,M['rd_steel'],10); q.cyl((i*.6+.13,.10,-.172),.035,.006,M['rd_steel'],14); q.cyl((i*.6+.13,.10,-.066),.03,.014,M['rd_steel'],14); q.cyl((i*.6+.13,.7,-.175),.011,.125,M['rd_steel'],10)
    for i,(m,r) in enumerate((('rd_blu',.0075),('rd_blu',.0075),('rd_org',.0065),('rd_grn',.0065),('rd_wht',.008),('rd_yel',.006))):
        P=[(-W+j*.22,.20+.045*i+.02*math.sin(j*.9+i*2.1),-.160+.006*math.sin(j*1.7+i)) for j in range(int(2*W/.22)+1)]
        for a,e in zip(P,P[1:]): q.rod(a,e,r,M[m],8)
    done(q,'raised',0,True)
    q=MB(L); q.b(-W,W,0,1.1,-.62,-.175,M['rd_conc']); done(q,'slab',.004)
    q=MB(L)                                                                                                       # 잘린 철근과 거푸집 자국
    for i in range(-32,33):
        for z in(-.225,-.572): q.cyl((i*.2+.04,.004,z),.0085,.016,M['rd_steel'],12,axis=Vector((0,-1,0)))
    for i in range(-5,6): q.b(i*1.2+.5-.0015,i*1.2+.5+.0015,-.0012,.01,-.62,-.175,M['rd_blk'])
    done(q,'rebar',0,True)
    q=MB(L); q.b(-W,W,1.0,1.1,-1.42,-.62,M['rd_conc2']); q.b(-W,W,.0,1.1,-1.5,-1.462,M['rd_blk']); q.b(-W,W,0.,.022,-1.462,-1.415,M['rd_alu']); q.b(-W,W,0.,.022,-1.5,-1.462,M['rd_alu']); q.b(-W,W,.02,1.0,-1.43,-1.415,M['rd_wht']); done(q,'ceil',.002)
    q=MB(L)                                                                                                       # 천장 속: 사각 덕트, 원형 덕트, 배관, 전선 받침
    n=1.2
    for i in range(-6,6):
        a=i*n+.35; q.b(a+.004,a+n-.004,.42,.92,-1.20,-.80,M['rd_galv']); q.b(a-.014,a+.014,.395,.945,-1.225,-.775,M['rd_galv2'])
        q.b(a+.10,a+n-.10,.414,.42,-1.004,-.996,M['rd_galv2'])
    for i in range(-6,7):
        a=i*n+.95; q.rod((a,.40,-1.24),(a,.40,-.62),.005,M['rd_steel'],8); q.b(a-.02,a+.02,.36,.97,-1.262,-1.232,M['rd_steel'])
    done(q,'duct',.003)
    q=MB(L)
    for j in range(int(2*W/.09)): a=-W+j*.09; q.cyl((a,.20,-1.27),.095,.086,M['rd_ins'],36,axis=Vector((1,0,0))); q.cyl((a+.086,.20,-1.27),.0985,.004,M['rd_galv2'],36,axis=Vector((1,0,0)))
    q.rod((-W,.075,-.735),(W,.075,-.735),.030,M['rd_red'],24)
    for i in range(-5,6): a=i*1.5+.62; q.cyl((a-.05,.075,-.735),.037,.10,M['rd_red'],24,axis=Vector((1,0,0))); q.rod((a+.3,.075,-.62),(a+.3,.075,-.700),.004,M['rd_steel'],8); q.cyl((a+.285,.075,-.735),.0345,.03,M['rd_galv2'],24,axis=Vector((1,0,0)))
    for k_,(y_,z_,r,m) in enumerate(((.21,-.695,.021,'rd_wht'),(.275,-.695,.021,'rd_blu'),(.335,-.695,.016,'rd_grn'))):
        q.rod((-W,y_,z_),(W,y_,z_),r,M[m],20)
        for i in range(-5,6): q.cyl((i*1.3+.2,y_,z_),r*1.22,.035,M['rd_galv2'],20,axis=Vector((1,0,0)))
    done(q,'pipe',0,True)
    q=MB(L)
    for y_ in(.07,.33): q.b(-W,W,y_-.003,y_+.003,-1.035,-.965,M['rd_galv2'])
    for i in range(int(2*W/.25)): q.b(-W+i*.25,-W+i*.25+.018,.07,.33,-1.03,-1.02,M['rd_galv2'])
    for i in range(-6,7):
        for y_ in(.06,.34): q.rod((i*n+.2,y_,-1.05),(i*n+.2,y_,-.62),.004,M['rd_steel'],8)
        q.b(i*n+.18,i*n+.22,.05,.35,-1.062,-1.040,M['rd_steel'])
    done(q,'tray',.0015)
    q=MB(L); CC=['rd_blu','rd_org','rd_wht','rd_blk','rd_blu','rd_grn','rd_blk','rd_yel','rd_wht','rd_org','rd_blu','rd_blk']
    for i,m in enumerate(CC):
        r=.0085+.002*(i%3); P=[(-W+j*.3,.095+.019*i+.006*math.sin(j*.8+i*1.9),-1.012+r+(.012 if i%2 else 0)+.004*math.sin(j*1.3+i)) for j in range(int(2*W/.3)+1)]
        for a,e in zip(P,P[1:]): q.rod(a,e,r,M[m],10)
    done(q,'cable',0,True)
    # 바깥 빛이 새어 들지 않게 카메라 둘레까지 막은 상자. 카메라의 가까운 쪽 자르기 때문에 화면에는 보이지 않는다
    if not band:
        q=MB(L); t=.02; q.b(-W,W,-6,-.03,-.03,-.03+t,M['rd_blk']); q.b(-W,W,-6,-.03,-1.5,-1.5+t,M['rd_blk']); q.b(-W,W,-6-t,-6,-1.5,0,M['rd_blk']); q.b(-W-t,-W,-6,1.1,-1.5,-.03,M['rd_blk']); q.b(W,W+t,-6,1.1,-1.5,-.03,M['rd_blk']); q.b(-W,W,1.1,1.1+t,-1.5,-.03,M['rd_blk']); done(q,'box')
    # 단면만 비추는 빛: 다른 물건은 비추지도 가리지도 않는다
    K=bpy.data.collections.new('ride_only'); [K.objects.link(o) for o in O if 'box' not in o.name]; R=L.to_3x3()
    for nm,p,d,sx,sy,e,col in(('key',(-.7,-1.6,.55),(.10,1.,-.66),7.,.5,150,(1.,.96,.90)),('fill',(1.4,-1.8,-1.7),(-.12,1.,.30),7.,.8,46,(.80,.90,1.)),('void',(0,.30,-.632),(0,.12,-1),12.,.06,44,(1.,.90,.78)),('raise',(0,.05,-.068),(0,.8,-.4),12.,.02,3.2,(1.,.95,.88))):
        l=bpy.data.lights.new('ride_'+nm,'AREA'); l.shape='RECTANGLE'; l.size=sx; l.size_y=sy; l.energy=e; l.color=col; o=bpy.data.objects.new('ride_'+nm,l); bpy.context.scene.collection.objects.link(o); o.location=L@Vector(p); o.rotation_euler=(R@Vector(d)).to_track_quat('-Z','Y').to_euler(); o.visible_camera=False
        try: o.light_linking.receiver_collection=K; o.light_linking.blocker_collection=K
        except Exception as x: print('빛 묶기 안 됨',x)
        O.append(o)
    for o in O: o.lightgroup='int'
    return O
AT={'NYPI_0':2.7}                    # 도착했을 때 동작을 시작할 순간(초). 아이가 문에서 나오는 때. site/app.js 의 START 와 같아야 한다
SPEC={'LOBBY':dict(CB=10.3,N=132)}      # 높은 로비는 천장에서부터 길게 내려온다
def cutter(F,x,y,yaw,z0,z1,keep):
    """단면이 놓일 자리(높이 z0..z1)에 걸친 원래 건물(바닥판, 기둥, 벽)을 그 높이에서 잘라 낸 사본을 만든다. keep='up'|'down' 이 남는 쪽. on(참거짓) 으로 바꿔 끼운다"""
    import bpy,bmesh; from mathutils import Matrix,Vector
    c,s=math.cos(yaw),math.sin(yaw); L=(F@Matrix(((s,c,0,x+c*DF),(-c,s,0,y+s*DF),(0,0,1,0),(0,0,0,1)))).inverted(); Fi=F.inverted(); J=[]
    for o in list(bpy.data.objects):
        if o.type!='MESH' or not o.data.polygons or o.name.startswith(('dome','ride_')) or o.hide_render or any(m.type=='NODES' for m in o.modifiers): continue
        B=[L@o.matrix_world@Vector(p) for p in o.bound_box]; lo=[min(p[a] for p in B) for a in range(3)]; hi=[max(p[a] for p in B) for a in range(3)]
        if not(hi[2]>z0+.004 and lo[2]<z1-.004 and lo[0]<6.5 and hi[0]>-6.5 and lo[1]<1.1 and hi[1]>-6 and hi[0]-lo[0]<4e3): continue
        me=o.data.copy(); T=Fi@o.matrix_world; b=bmesh.new(); b.from_mesh(me); b.transform(T); up=keep=='up'; bmesh.ops.bisect_plane(b,geom=b.verts[:]+b.edges[:]+b.faces[:],plane_co=(0,0,z1-.002 if up else z0+.002),plane_no=(0,0,1),clear_inner=up,clear_outer=not up); b.transform(T.inverted()); b.to_mesh(me); n=len(b.faces); b.free(); J.append((o,o.data,me,n))
    print('잘라 낸 물체',[(o.name,n) for o,_,_,n in J][:12],flush=True)
    def on(v):
        for o,a,b_,n in J:
            if n: o.data=b_ if v else a
            else: o.hide_render=v
    return on
def path(half,z0,lens,CB=CB,N=N):
    """장 k 의 카메라 높이(단면 윗면 기준이 아니라 그 층 바닥 기준)와 렌즈·기울기 섞임(1=정지 화면 그대로)"""
    T1,T2=H/FPS,(N-H)/FPS
    def f(k):
        if half=='out': x=k/H; return her(x,z0,-TH/2,0.,-VM,T1),1-sm(.15,.85,x)
        x=(k-H)/(N-H); return her(x,CB+TH/2,z0,-VM,0.,T2),sm(.12,.80,x)
    return f
def run(half,k,i,ks):
    import bpy,numpy as np; from mathutils import Vector,Matrix; import act,inst as Q,interior as I,world4 as W4
    d=f'{OUT}/{k}_{i}_{half}'; os.makedirs(d,exist_ok=True); looks=os.environ.get('LOOK','dawn,day,dusk,night').split(','); full=range(0,H+1) if half=='out' else range(H,(SPEC.get(k,{}).get('N',N))+1); ks=[j for j in (ks or full) if not os.path.exists(f'{d}/{j:04d}_{looks[-1]}.jpg')]
    if not ks: return print('이미 다 있음')
    t=time.time(); act.indoor.scene(k); act.view(k,i); act.trim(k,i); F=Q.frame(Q.INST[k]['b'],Q.INST[k]['f']); _,c,q,l=Q.module(k).LABS[i]; b=Q.INST[k]['b']; v=Vector(q)-Vector(c); yaw=math.atan2(v.y,v.x); pit=math.atan2(v.z,math.hypot(v.x,v.y))
    sp=SPEC.get(k,{}) if half=='in' else {}; cb=sp.get('CB',CB); nn=sp.get('N',N); section(F,c[0],c[1],yaw,0. if half=='out' else cb+TH,b); I.animate(I.T0+(AT.get(f'{k}_{i}',0) if half=='in' else 0)); s=bpy.context.scene; cam=s.camera; P=path(half,c[2],l,cb,nn); foc=v.length
    s.render.fps=48; O=[o for o in bpy.data.objects if o.name.startswith('ride_')]; sw=cutter(F,c[0],c[1],yaw,*((-TH,0.,'up') if half=='out' else (cb,cb+TH,'down'))); GAP={}
    for j in full:
        z,w=P(j); a=pit*w; e=Vector((math.cos(yaw)*math.cos(a),math.sin(yaw)*math.cos(a),math.sin(a))); cam.location=F@Vector((c[0],c[1],z)); cam.rotation_mode='QUATERNION'; r=(F.to_3x3()@e).to_track_quat('-Z','Y'); cam.rotation_quaternion=r; cam.data.lens=LM+(l-LM)*w; cam.data.dof.aperture_fstop=2.2+20*(1-w)**.5
        gap=z if half=='out' else cb-z; GAP[j]=gap; cam.data.clip_start=.05+(DF-.05)*(1-sm(.66,1.12,gap))
        for ob,p in((cam,'location'),(cam,'rotation_quaternion'),(cam.data,'lens'),(cam.data,'clip_start')): ob.keyframe_insert(p,frame=j)
        cam.data.dof.keyframe_insert('aperture_fstop',frame=j)
    for ac in bpy.data.actions:
        try: cs=ac.fcurves
        except AttributeError: cs=[f for L_ in ac.layers for st in L_.strips for cb in st.channelbags for f in cb.fcurves]
        for f in cs:
            if 'clip_start' in f.data_path or 'lens' in f.data_path or f.data_path in('location','rotation_quaternion'):
                for kp in f.keyframe_points: kp.interpolation='LINEAR'
    w_,h_=map(int,os.environ.get('RES','1920x1080').split('x')); os.environ.setdefault('FULL','1'); W4.engine((w_,h_),int(os.environ.get('SPP',48)),7,3); s.cycles.seed=0; SP=s.cycles.samples; s.cycles.adaptive_threshold=.035; s.render.use_motion_blur=True; s.render.motion_blur_shutter=.5; s.render.motion_blur_position='CENTER'; print('장면',round(time.time()-t),'초',flush=True)
    for j in ks:
        t=time.time(); s.frame_set(j); fast=abs(P(min(j+1,full[-1]))[0]-P(max(j-1,full[0]))[0])*24>1.25; s.render.resolution_x,s.render.resolution_y=(w_*5//6,h_*5//6) if fast else (w_,h_); s.cycles.samples=SP*5//8 if fast else SP; v=GAP[j]<1.25; sw(v); [setattr(o,'hide_render',not v) for o in O]; np.random.seed(7); W4.render4(f'{d}/{j:04d}','in',looks=looks); print(k,half,j,round(time.time()-t,1),'초',flush=True)
def still(k,i):
    """도착 순간의 정지 화면(2560x1440) → $OUT/{k}_{i}s_{시간대}.jpg"""
    import bpy,numpy as np,act,interior as I,world4 as W4
    act.indoor.scene(k); act.view(k,i); act.trim(k,i); os.environ['FULL']='1'; W4.engine((2560,1440),int(os.environ.get('SPP',150)),9,5); bpy.context.scene.cycles.seed=0; I.animate(I.T0+AT[f'{k}_{i}']); np.random.seed(7); os.makedirs(OUT,exist_ok=True); W4.render4(f'{OUT}/{k}_{i}s','in')
def band(b):
    import bpy,indoor; from mathutils import Matrix,Vector; import world4 as W4
    bpy.ops.wm.read_factory_settings(use_empty=True); W4.setup(); [bpy.data.objects.remove(o) for o in list(bpy.data.objects) if o.type in('MESH','LIGHT')]; O=section(Matrix(),0,0,math.pi/2,0.,b,True); W4.assign(); c=bpy.context.scene.camera; c.data.type='ORTHO'; c.data.ortho_scale=TH*2560/1040; c.location=(0,-.4,-TH/2); c.rotation_euler=(math.pi/2,0,0); W4.engine((2560,1040),128,7,3); os.makedirs(OUT,exist_ok=True); W4.render4(f'{OUT}/slab_{b}','in',looks=os.environ.get('LOOK','day').split(','))
def join(a,i,b,j):
    """두 반쪽을 잇는다. 방마다 노출이 달라 같은 단면(H 번째 장)의 밝기가 다르므로, 만나는 자리 앞뒤 12장에 걸쳐 서로의 가운데 밝기로 맞춘다"""
    import numpy as np; from PIL import Image
    d=f'{os.path.dirname(OUT)}/morph/out/ride_{a}_{b}'; os.makedirs(d,exist_ok=True); n=0; rd=lambda f:np.asarray(Image.open(f).convert('RGB').resize((1920,1080),Image.LANCZOS)).astype('f4')
    for l in('dawn','day','dusk','night'):
        A,B=f'{OUT}/{a}_{i}_out',f'{OUT}/{b}_{j}_in'; g=(rd(f'{B}/{H:04d}_{l}.jpg').mean((0,1))+2)/(rd(f'{A}/{H:04d}_{l}.jpg').mean((0,1))+2)
        for k in range(SPEC.get(b,{}).get('N',N)+1):
            f=f'{A if k<H else B}/{k:04d}_{l}.jpg'; t=f'{d}/{k:04d}_{l}.jpg'
            if os.path.lexists(t): os.remove(t)
            w=sm(H-12,H,k) if k<H else 1-sm(H,H+12,k); im=Image.open(f)
            if w<=0 and im.width>=1920: os.link(f,t)
            else: x=rd(f)*g**((.5 if k<H else -.5)*w); Image.fromarray(np.clip(x+.5,0,255).astype('u1')).save(t,quality=95,subsampling=0)      # 빠르게 지나가는 장은 작게 렌더했으니 여기서 키운다
            n+=1
    print(d,n,'밝기 비',g.round(2))
if __name__=='__main__':
    m=sys.argv[1]
    if m=='band': band(sys.argv[2])
    elif m=='still': still(sys.argv[2],int(sys.argv[3]))
    elif m=='join': join(sys.argv[2],int(sys.argv[3]),sys.argv[4],int(sys.argv[5]))
    else: run(m,sys.argv[2],int(sys.argv[3]),[int(x) for x in sys.argv[4].split(',')] if len(sys.argv)>4 else None)
