"""실사 인테리어 공용 키트. 진행 방향 +x, 오른쪽(-y)=북동 창, 왼쪽(+y)=내벽. 배치·사물은 창작"""
from assets import *
import interior as I, exterior as X
R_=random.Random
CEIL=3.2; YW=19.6; DOOR=(11.4,14.6)
def mats():
    pbr('r_terr','terrazzo_tiles',2.4,rough=.55,bump=.2,sat=.35,val=1.15); pbr('r_conc','terrazzo_tiles',3.0,rough=.6,bump=.15,sat=.15,val=1.0,rot=.785); pbr('r_floor','wood_floor',2.2,rough=.85,bump=.6,val=1.5,sat=.5); pbr('r_lam','laminate_floor_02',2.4,rough=.75,val=1.3,sat=.5); pbr('r_tile','granite_tile',2.4,rough=.55,bump=.2,val=1.25,sat=.3)
    pbr('r_oak','oak_veneer_01',1.4,rough=.9,bump=.5,rot=1.5708); pbr('r_wal','walnut_veneer',1.4,rough=.8,bump=.5); pbr('r_plas','white_plaster_02',2.2,bump=.25,val=1.6,sat=.12); pbr('r_cw','concrete_wall_008',3.2,bump=.8,val=1.1); pbr('r_rug','wool_boucle',.5,tint='#cfc8bb',bump=2); pbr('r_felt','poly_wool_herringbone',.4,tint='#7f8a8f',bump=1.5); pbr('r_marb','marble_01',1.6,rough=.4,bump=.1)
    mat('r_ceil','#fbfaf7',.9); pbr('r_path','brushed_concrete',2.6,rough=.7,bump=.3,val=1.25,sat=.2); mat('r_scrb','#0b0d0f',.2); mat('r_blk','#17191b',.38,.4); mat('r_alu','#c4c7ca',.3,1); mat('r_wht','#efefec',.35); mat('r_gls','#ffffff',.02); mat('r_dark','#2a2d30',.7)
    m=mat('r_led','#fff3e2',.5,emit=9); mat('r_blind','#ece7dc',.95,trans=0); mat('r_resin','#0d4a6b',.05,coat=1); mat('r_print','#f5f4f0',.55); mat('r_water','#8fd0e6',.02,trans=.92)
    glass('r_glass','#eef6f5',.03,.004,.02)
    m=mat('r_ply1','#d9bd92',.6); mat('r_ply2','#b8935f',.65)
class Room:
    """로컬 좌표로 만들고 층 프레임으로 옮김 (Object 좌표 = 미터)"""
    def __init__(s,F,PX,END=87.0,foot=None,ends=(0,0),key='KEI'):
        s.F=F; s.key=key; s.PX=list(PX); s.END=END; s.foot=foot; s.ends=ends; s.xs=[0]+s.PX+[END]      # ends: 양끝을 벽으로 막을지
    def inside(s,x,y,m=.0):
        """층 윤곽(건물 외곽) 안쪽인지"""
        if not s.foot: return True
        c=False; P=s.foot; n=len(P)
        for i in range(n):
            (x0,y0),(x1,y1)=P[i],P[(i+1)%n]
            if (y0>y)!=(y1>y) and x<(x1-x0)*(y-y0)/(y1-y0)+x0: c=not c
        return c
    def mb(s): return MB()
    def out(s,b,name,bevel=.004,smooth=False,tag=None,glow=False):
        o=b.obj(name,bevel,smooth); o.matrix_world=s.F
        if bevel: o.modifiers['b'].harden_normals=False
        if glow: o['lg']='glow'
        return o
    def light(s,x,y,z,w,h,e,col=(1,.93,.84),rot=0,lift=True):
        l=bpy.data.lights.new('rl','AREA'); l.shape='RECTANGLE'; l.size=w; l.size_y=h; l.energy=e; l.color=col; o=bpy.data.objects.new('rl',l); bpy.context.scene.collection.objects.link(o); o.matrix_world=s.F@Matrix.Translation((x,y,z))@Matrix.Rotation(rot,4,'Z'); o.visible_camera=False; o.visible_glossy=False
        return o
    def glow(s,x,y,z,w,h,e,col=(1,.93,.84),rot=0,up=False):
        """전시 조명(면광원): 밤·노을에도 밝게 남는다"""
        o=s.light(x,y,z,w,h,e,col,rot); o['lg']='glow'
        if up: o.matrix_world=o.matrix_world@Matrix.Rotation(math.pi,4,'X')
        return o
    def spot(s,p,t,e,ang=40,col=(1,.9,.78)):
        l=bpy.data.lights.new('rs','SPOT'); l.energy=e; l.spot_size=math.radians(ang); l.spot_blend=.8; l.shadow_soft_size=.05; l.color=col; o=bpy.data.objects.new('rs',l); bpy.context.scene.collection.objects.link(o); o.matrix_world=s.F@(Matrix.Translation(p)@(Vector(t)-Vector(p)).to_track_quat('-Z','Y').to_matrix().to_4x4()); o['lg']='glow'; return o
def slats(b,x0,x1,y,z0,z1,m='r_oak',pitch=.075,w=.038,d=.045,side=-1):
    b.b(x0,x1,y,y+.03*-side,z0,z1,M['r_dark'])
    for x in np.arange(x0+pitch/2,x1,pitch): b.b(x-w/2,x+w/2,y+side*d,y,z0,z1,M[m])
def ledwall(F,x,y0,y1,z0,z1,img,e=3.2,face=-1):
    """x면에 붙은 대형 화면(법선 -x). 보는 사람 기준 왼쪽=+y"""
    k='led_'+img
    if k not in M:
        m=mat(k,'#050505',.25); N,p=nt(m); t=N.n('ShaderNodeTexImage',Vector=N.n('ShaderNodeUVMap').outputs[0]); t.image=bpy.data.images.load(I.TX+img+'.jpg',check_existing=True); N.t.links.new(t.outputs[0],p.inputs['Emission Color']); p.inputs['Emission Strength'].default_value=e
    x=x-.03; me=bpy.data.meshes.new(k); me.from_pydata([(x,y1,z0),(x,y0,z0),(x,y0,z1),(x,y1,z1)],[],[(0,1,2,3)]); me.uv_layers.new(name='UVMap').data.foreach_set('uv',[0,0,1,0,1,1,0,1]); me.materials.append(M[k]); o=bpy.data.objects.new(k,me); bpy.context.scene.collection.objects.link(o); o.matrix_world=F; o['lg']='glow'
def clip(P,ax,lim,keep):
    """다각형을 축 ax 의 lim 에서 자름(keep=1: 큰 쪽, -1: 작은 쪽)"""
    o=[]; n=len(P)
    for i in range(n):
        a,b=P[i],P[(i+1)%n]; ia,ib=(a[ax]-lim)*keep>=0,(b[ax]-lim)*keep>=0
        if ia: o.append(tuple(a))
        if ia!=ib: t=(lim-a[ax])/(b[ax]-a[ax]); o.append((a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t))
    return o
def common(R,seed=0,wall='r_oak'):
    """도착 구역(x<0)과 내벽 뒤 공용부. 진입할 때 유리 너머로 보인다"""
    F=R.F; END=R.END; b=R.mb(); c=R.mb(); A=clip(R.foot,0,0,-1); B_=clip(clip(R.foot,1,YW+.45,1),0,0,1)
    for P in(A,B_):
        if len(P)>2: b.prism(P,0,.02,M['r_conc'],M['r_conc']); c.prism(P,CEIL,CEIL+.05,M['r_ceil'],M['r_ceil'])
    R.out(b,'cm_floor',0); R.out(c,'cm_ceil',0)
    g,d=B_GATE(R); L=math.hypot(g[0],g[1]-13); n=max(1,int(L/3.2)); q=R.mb()
    for i in range(n):                                    # 입구 → 복도로 이끄는 선조명
        t=(i+.5)/n; x,y=g[0]*(1-t),g[1]*(1-t)+13*t; a=math.atan2(13-g[1],-g[0])
        for o_ in(-2.1,2.1): X_,Y_=x-math.sin(a)*o_,y+math.cos(a)*o_; q.box((X_,Y_,CEIL-.01),(L/n*.82,.06,.03),M['r_led'],a); R.light(X_,Y_,CEIL-.04,L/n*.8,.08,46,rot=a)
    r=R_(seed+5); y0=YW+.45; x=1.5                        # 공용부: 회의실 줄
    while x<END-8:
        w=r.choice([6.4,7.2,8.0]); y1,y2=y0+2.4,y0+6.4
        if all(R.inside(u,y2+.4) for u in(x,x+w)):
            for u in(x,x+w): q.b(u-.06,u+.06,y1,y2,0,CEIL,M['r_plas'])
            q.b(x,x+w,y1-.006,y1+.006,.03,2.8,M['r_glass']); q.b(x,x+w,y1-.03,y1+.03,2.78,2.84,M['r_blk']); q.b(x+1.2,x+w-1.2,(y1+y2)/2-.55,(y1+y2)/2+.55,.7,.74,M['r_wal']); q.b(x+2,x+2.1,(y1+y2)/2-.3,(y1+y2)/2+.3,.02,.7,M['r_blk']); q.b(x+w-2.1,x+w-2,(y1+y2)/2-.3,(y1+y2)/2+.3,.02,.7,M['r_blk'])
            for u in np.arange(x+1.8,x+w-1.5,.95): ochair(R,u,(y1+y2)/2-.95,r.uniform(-.2,.2)); ochair(R,u,(y1+y2)/2+.95,math.pi+r.uniform(-.2,.2))
            R.light(x+w/2,(y1+y2)/2,CEIL-.02,w*.7,.6,120)
        x+=w+.4
    for x in np.arange(3,END-3,5.): q.b(x-1.4,x+1.4,YW+1.55,YW+1.61,CEIL-.02,CEIL-.005,M['r_led']); R.light(x,YW+1.6,CEIL-.03,2.8,.08,40)
    R.out(q,'cm',.003)
def B_GATE(R):
    import inst; B=inst.BLD[inst.INST[R.key]['b']]; return B['gate'],B['dir']
def shell(R,fl=('r_terr','r_conc','r_tile','r_lam','r_floor'),ceil=None,wall='r_plas',door='r_oak'):
    """ceil: 방마다 'flat'(흰 평천장+선조명) 또는 'open'(검은 노출천장, 높이 3.58. 조명·매달린 조형물은 직접)"""
    F=R.F; PX,END=R.PX,R.END; nb=len(PX)+1; W0=0; xs=[0]+PX+[END]
    b=R.mb(); c=R.mb(); w=R.mb(); g=R.mb()
    # 바닥: 방마다 마감재, 층 윤곽 안쪽으로
    for i in range(nb):
        x0,x1=xs[i],xs[i+1]; b.b(x0,x1,.12,YW,0,.02,M[fl[i%len(fl)]])
    # 천장(위층과 함께 들림): 패널 + 라인조명 + 디퓨저
    for i in range(nb):
        x0,x1=max(xs[i],W0+.02),min(xs[i+1],END)
        if ceil and ceil[i]=='open':
            c.b(x0,x1,.1,YW,3.58,3.62,M['r_dark']); r=R_(i+7)
            for y in(4.2,9.4,17.2): c.cyl((x0+.1,y,3.4),.13,x1-x0-.2,M['r_dark'],20,axis=Vector((1,0,0)))
            for y in np.arange(1.2,YW,2.3): c.b(x0,x1,y-.012,y+.012,3.3,3.325,M['r_blk'])
            continue
        c.b(x0,x1,.1,YW,CEIL+.12,CEIL+.16,M['r_dark'])
        for y0,y1 in((.1,3.5),(3.62,8.9),(9.02,14.9),(15.02,YW)): c.b(x0,x1,y0,y1,CEIL,CEIL+.05,M['r_ceil'])
        for y in(3.56,8.96,14.96):
            c.b(x0+.4,x1-.4,y-.03,y+.03,CEIL+.015,CEIL+.03,M['r_led'])
            for x in np.arange(x0+2.2,x1-1,4.2): R.light(x,y,CEIL-.005,3.6,.07,62)
        for x in np.arange(x0+1.5,x1-1,3): c.b(x-.6,x+.6,1.7,1.76,CEIL-.002,CEIL+.01,M['r_blk']); c.cyl((x+1.4,6.2,CEIL-.03),.035,.03,M['r_alu'],14); c.cyl((x+1.4,12,CEIL-.03),.035,.03,M['r_alu'],14)
        c.b(x0+.5,x1-.5,6.0,6.03,CEIL-.035,CEIL,M['r_blk'])
    # 내벽(왼쪽)
    w.b(W0,END,YW,YW+.45,0,3.6,M[wall]); w.b(W0,END,YW-.012,YW,0,.09,M['r_blk'])
    for e,x in((R.ends[0],0),(R.ends[1],END)):
        if e: w.b(x-.12,x+.12,.35,YW,0,3.6,M[wall]); w.b(x-.13,x+.13,.35,YW,0,.09,M['r_blk'])
    # 칸막이: 오른쪽 솔리드 + 참나무 문틀 + 왼쪽 유리
    for x in PX:
        w.b(x-.09,x+.09,.35,DOOR[0],0,3.6,M[wall]); w.b(x-.1,x+.1,.35,DOOR[0],0,.09,M['r_blk']); w.b(x-.09,x+.09,DOOR[0],YW,2.72,3.6,M[wall])
        w.b(x-.17,x+.17,DOOR[0],DOOR[0]+.05,0,2.72,M[door]); w.b(x-.17,x+.17,DOOR[1]-.05,DOOR[1],0,2.72,M[door]); w.b(x-.17,x+.17,DOOR[0],DOOR[1],2.68,2.74,M[door])
        g.b(x-.008,x+.008,DOOR[1],YW,.05,2.7,M['r_glass'])
        for y in np.linspace(DOOR[1]+.02,YW-.02,4): g.b(x-.03,x+.03,y-.02,y+.02,0,2.72,M['r_blk'])
        for z in(.03,2.7,.95): g.b(x-.03,x+.03,DOOR[1],YW,z-.02,z+.02,M['r_blk'])
        pass
    # 창가: 창턱 + 롤블라인드 + 창틀
    w.b(0,END,.1,.42,0,.42,M['r_wht']); w.b(0,END,.08,.46,.42,.45,M['r_oak'])
    for x in np.arange(0,END,1.6): w.b(x-.03,x+.03,.12,.2,.45,CEIL,M['r_blk'])
    w.b(0,END,.12,.2,CEIL-.06,CEIL,M['r_blk']); w.b(0,END,.12,.2,2.35,2.4,M['r_blk'])
    r=R_(3)
    for x in np.arange(0,END-1.6,1.6): h=r.choice([.25,.25,.25,.7,.7,1.1]); w.b(x+.05,x+1.55,.235,.24,CEIL-h,CEIL-.02,M['r_blind']); w.b(x+.05,x+1.55,.228,.25,CEIL-h-.025,CEIL-h,M['r_alu'])
    R.out(b,'RB_floor',0); R.out(c,'RB_ceil',0); R.out(w,'RB_wall',.004); R.out(g,'RB_glass',0)

def inst(R,k,build,x,y,z=0,rot=0,s=1.,smooth=True,bevel=.004):
    if k not in COL:
        b=MB(); build(b); o=b.obj('p_'+k,bevel,smooth); c=bpy.data.collections.new('A_'+k); bpy.context.scene.collection.objects.unlink(o); c.objects.link(o); COL[k]=c
    o=bpy.data.objects.new('i_'+k,None); o.instance_type='COLLECTION'; o.instance_collection=COL[k]; bpy.context.scene.collection.objects.link(o); o.matrix_world=R.F@Matrix.Translation((x,y,z))@Matrix.Rotation(rot,4,'Z')@Matrix.Scale(s,4); return o
def ochair(R,x,y,rot=0):
    """사무용 의자: 정면 +y"""
    def g(b):
        for i in range(5): a=i*1.2566+.3; c,s=math.cos(a),math.sin(a); b.rod((0,0,.1),(c*.3,s*.3,.075),.018,M['r_alu'],10); b.sph((c*.31,s*.31,.032),.03,M['r_blk'],8)
        b.cyl((0,0,.09),.028,.3,M['r_alu'],16); b.box((0,0,.41),(.2,.24,.03),M['r_blk'])
        for i in range(9):     # 앉는판: 곡면
            y0=-.24+i*.054; h=.455+.018*math.cos((y0+.02)*5)-(max(0,y0-.12)**2)*1.1; b.box((0,y0+.027,h),(.5,.058,.055),M['r_seat'])
        for i in range(13):    # 등판
            z0=.6+i*.042; y0=-.255-.05*math.sin((z0-.55)*2.6)-max(0,z0-.8)*.12; w=.46-.09*abs((z0-.83)/.3)**2; b.box((0,y0,z0+.02),(w,.028,.046),M['r_mesh'])
        b.rod((0,-.12,.41),(0,-.29,.5),.02,M['r_blk'],10); b.rod((0,-.29,.5),(0,-.33,.86),.018,M['r_blk'],10)
        for a in(-1,1): b.rod((a*.2,-.05,.42),(a*.29,-.05,.5),.014,M['r_blk'],8); b.rod((a*.29,-.05,.5),(a*.29,-.05,.66),.014,M['r_blk'],8); b.box((a*.29,-.0,.67),(.07,.26,.03),M['r_blk'])
    mat('r_seat','#3b4247',.95); mat('r_mesh','#23282c',.8); return inst(R,'ochair',g,x,y,.02,rot,bevel=.012)
def baffles(R,x0,x1,y0,y1,z0=2.96,m='r_oak',p=.16):
    """동선 위 목재 루버 천장"""
    b=R.mb()
    for y in np.arange(y0,y1+.001,p): b.b(x0,x1,y-.018,y+.018,z0,z0+.14,M[m])
    for x in np.arange(x0+.6,x1,2.4): b.b(x-.015,x+.015,y0,y1,z0+.14,z0+.17,M['r_blk'])
    R.out(b,'baf',.002)
def one(name,F,x,y,z=0,rot=0,s=1.,v=0):
    """변형 여러 개가 나란히 든 모델에서 하나만 골라 제자리에 놓는다"""
    import assets as A_; from collections import OrderedDict; src=A_.asset(name); g=OrderedDict()
    for o in sorted(src.objects,key=lambda o:o.name): g.setdefault(o.name.split('.')[0][-1],[]).append(o)
    k=list(g)[int(v)%len(g)]; K=f'{name}#{k}'
    if K not in A_.COL: c=bpy.data.collections.new('A_'+K); [c.objects.link(o) for o in g[k]]; c.instance_offset=g[k][0].location; A_.COL[K]=c
    o=bpy.data.objects.new('i_'+K,None); o.instance_type='COLLECTION'; o.instance_collection=A_.COL[K]; bpy.context.scene.collection.objects.link(o); o.matrix_world=F@Matrix.Translation((x,y,z))@Matrix.Rotation(rot,4,'Z')@Matrix.Scale(s,4); return o
def planter(R,x0,x1,y,seed=0,h=.46,d=.42,m='r_wht',vert=False):
    b=R.mb(); r=R_(seed)
    if vert: b.b(y-d/2,y+d/2,x0,x1,.02,h,M[m]); b.b(y-d/2+.03,y+d/2-.03,x0+.03,x1-.03,h-.05,h-.03+.031,M['trunk'])
    else: b.b(x0,x1,y-d/2,y+d/2,.02,h,M[m]); b.b(x0+.03,x1-.03,y-d/2+.03,y+d/2-.03,h-.05,h+.001,M['trunk'])
    R.out(b,'plt',.012)
    for v in np.arange(x0+.2,x1-.1,.3):
        k=r.choice(['calathea_orbifolia_01','calathea_orbifolia_01','anthurium_botany_01','potted_plant_02x']); 
        if k.endswith('x'): k='anthurium_botany_01'
        q=(y+r.uniform(-.05,.05),v) if vert else (v,y+r.uniform(-.05,.05)); one(k,R.F,*q,h-.02,r.random()*6,r.uniform(.8,1.25),r.randrange(6))
def console(R,x,y,rot,img):
    """기울어진 터치 스크린 테이블"""
    c,s=math.cos(rot),math.sin(rot); L=Matrix.Translation((x,y,0))@Matrix.Rotation(rot,4,'Z'); b=MB(R.F@L); b.b(-.12,.12,-.1,.1,.02,.9,M['r_blk']); b.b(-.34,.34,-.24,.24,.02,.045,M['r_blk']); b.box((0,0,1.0),(1.18,.7,.045),M['r_wht'],0,(math.radians(26),'X')); o=b.obj('cons',.006)
    T=Matrix.Translation((0,0,1.0))@Matrix.Rotation(math.radians(26),4,'X')@Matrix.Translation((0,0,.026))@Matrix(((-1,0,0,0),(0,0,1,0),(0,1,0,0),(0,0,0,1)))@Matrix.Translation((0,-.035,0)); I.scr(R.F@L@T,(0,0,0),1.08,.607,img,0,0,e=1.1,frame_=False)
def stripe(R,x0,x1):
    b=R.mb(); b.b(x0,x1,11.5,14.5,.02,.024,M['r_path']); [b.b(x0,x1,y-.02,y+.02,.02,.0255,M['r_alu']) for y in(11.5,14.5)]; R.out(b,'path',0)
def desk(R,x,y,rot=0,seed=0):
    k='rdesk'
    if k not in COL:
        b=MB(); b.box((0,0,.725),(1.8,.8,.03),M['r_oak']); [b.box((sx*.84,sy*.34,.355),(.04,.04,.71),M['r_blk']) for sx in(-1,1) for sy in(-1,1)]; [b.box((sx*.84,0,.02),(.04,.7,.03),M['r_blk']) for sx in(-1,1)]; b.box((0,.36,.55),(1.6,.02,.35),M['r_felt'])
        b.box((0,.2,.748),(.26,.2,.012),M['r_alu']); b.box((0,.27,.93),(.05,.02,.36),M['r_alu']); b.box((0,.235,1.14),(.82,.022,.36),M['r_blk']); b.box((0,-.12,.748),(.43,.13,.014),M['r_wht']); b.box((.34,-.12,.748),(.06,.1,.02),M['r_wht'])
        o=b.obj('p_rdesk',.004); c=bpy.data.collections.new('A_rdesk'); bpy.context.scene.collection.objects.unlink(o); c.objects.link(o); COL[k]=c
    o=bpy.data.objects.new('i_desk',None); o.instance_type='COLLECTION'; o.instance_collection=COL[k]; bpy.context.scene.collection.objects.link(o); o.matrix_world=R.F@Matrix.Translation((x,y,.02))@Matrix.Rotation(rot,4,'Z')
    c,s=math.cos(rot),math.sin(rot); T=lambda a,q:(x+a*c-q*s,y+a*s+q*c); r=R_(seed)
    I.scr(R.F,(*T(0,.222),1.16),.79,.33,r.choice(['lines','bars','air','water','land']),rot+math.pi,e=.9,frame_=False)
    ochair(R,*T(r.uniform(-.1,.1),-.66),rot+r.uniform(-.5,.5)); place('office_notepads',R.F,*T(-.6,-.1),.745,rot+.3,1)
    if r.random()<.6: place('potted_plant_04',R.F,*T(.7,.15),.74,r.random()*6)
    if r.random()<.6: place('stationery_supplies',R.F,*T(-.72,.2),.78,rot)
def plant(R,x,y,k='pachira_aquatica_01',s=1.,rot=0):
    if k=='pachira_aquatica_01' or k=='jac':
        b=R.mb(); b.lathe((x,y,.02),[(.001,0),(.24,0),(.27,.02),(.31,.5),(.29,.52),(.27,.46),(.001,.45)],M['r_wht'],40); b.cyl((x,y,.42),.27,.03,M['trunk'],24); R.out(b,'pot',0,True); (one if k=='pachira_aquatica_01' else place)(k,R.F,x,y,.46,rot,s,*((int(x*7+y*3),) if k=='pachira_aquatica_01' else ()))
    else: place(k,R.F,x,y,.02,rot,s)
def lounge(R,x,y,seed=0,sofa='sofa_03',chair='mid_century_lounge_chair',tbl='coffee_table_round_01'):
    b=R.mb(); b.b(x-2.2,x+2.2,y-1.6,y+1.5,.02,.034,M['r_rug']); R.out(b,'rug',.006); place(sofa,R.F,x,y+1.0,.03,math.pi if sofa=='sofa_03' else math.pi); place(tbl,R.F,x,y-.2,.034); place(chair,R.F,x-1.5,y-1.0,.034,2.6); place(chair,R.F,x+1.5,y-1.0,.034,-2.6); place('decorative_book_set_01',R.F,x+.1,y-.2,.52,.5,.7); place('ceramic_vase_01',R.F,x-.25,y-.05,.52,0,.8)
def arm(R,name,x,y,z,ph,s=1.):
    g=MB(); w,k=M['r_wht'],M['r_blk']; g.cyl((0,0,0),.1,.05,k,32); g.cyl((0,0,.05),.075,.12,w,32); g.sph((0,0,.2),.08,w,14); g.rod((0,-.07,.2),(0,.07,.2),.07,k,24); g.rod((0,.0,.2),(0,.16,.6),.05,w,24); g.rod((-.07,.16,.6),(.07,.16,.6),.055,k,24); g.sph((0,.16,.6),.062,w,14); g.rod((0,.16,.6),(0,.52,.52),.04,w,24); g.sph((0,.52,.52),.048,k,12); g.rod((0,.52,.52),(0,.54,.36),.03,w,20); g.cyl((0,.54,.31),.035,.05,k,20)
    for a in(-1,1): g.box((a*.025,.54,.27),(.012,.03,.09),M['r_alu'])
    o=g.obj(name,.003,True); o.matrix_world=R.F@Matrix.Translation((x,y,z))@Matrix.Scale(s,4); I.anim(o,'arm',ph)
def windows(R,pitch=3.0,sill=.35,head=3.05,col='r_alu'):
    """단지 밖 연구원의 기본 창: y=0 쪽 긴 창벽(기둥, 창틀, 유리)과 바깥 바닥판·차양. 다른 모양이 필요하면 inst_<키>.py 에 windows(R) 를 만든다"""
    b=R.mb(); g=R.mb(); E=R.END; b.b(-.4,E+.4,-.75,.1,-.45,sill,M['r_plas']); b.b(-.4,E+.4,-.95,.1,head,4.0,M['r_plas']); n=int(E//pitch)
    for i in range(n+1): x=i*E/n; b.b(x-.16,x+.16,-.5,.1,sill,head,M['r_plas']); b.b(x-.2,x+.2,.02,.12,sill,head,M[col])
    for i in range(n): x0,x1=i*E/n+.16,(i+1)*E/n-.16; [b.b(q-.025,q+.025,-.10,.0,sill,head,M['r_blk']) for q in(x0+.02,x0+(x1-x0)*.32,x1-.02)]; [b.b(x0,x1,-.10,.0,z-.025,z+.025,M['r_blk']) for z in(sill+.02,head-.02,sill+.75)]; g.b(x0,x1,-.06,-.04,sill,head,M['glass'])
    b.b(-.4,E+.4,0,19.6,-.45,-.02,M['r_dark']); R.out(b,'nb_win',.006); R.out(g,'nb_glass',0)
