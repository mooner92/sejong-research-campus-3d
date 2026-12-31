"""외부 장면 밀도 올리기: ① 반복 배치(옥상 설비·발코니·난간·사람·관목·볼라드·횡단보도) ② 실측 재질(CC0) ③ 비 갠 뒤의 젖은 바닥"""
from lib import *
import os
import assets, exterior as X, area
from mathutils import noise
T=assets.PH+'tex/'
def img(N,tex,suf,vec,cs):
    x=N.n('ShaderNodeTexImage',{'projection':'BOX','projection_blend':.2},Vector=vec); x.image=bpy.data.images.load(f'{T}{tex}_{suf}.jpg',check_existing=True); x.image.colorspace_settings.name=cs; return x.outputs[0]
def mul(N,a,b,f=1.): return N.n('ShaderNodeMix',{'data_type':'RGBA','blend_type':'MULTIPLY'},i0=f,i6=a,i7=b).outputs[2]
def rng(N,v,a,b,c,d): return N.n('ShaderNodeMapRange',Value=v,**{'From Min':a,'From Max':b,'To Min':c,'To Max':d}).outputs[0]
STAGE=set(os.environ.get('STAGE','inst,pbr,wet').split(','))      # 효과 시연용: 단계별로 끄고 켠다
def dress(name,tex,scale,keep=1.,val=1.,sat=1.,rough=(.55,.95),bump=.5,wet=0.,wetscale=.07,damp=0.,rot=True,grime=0.,mean=None):
    """이미 있는 재질 위에 실측 텍스처를 입힌다. keep: 원래 무늬(줄눈·띠)를 남기는 정도, wet: 물기가 고인 면적 비율"""
    if name not in M or not os.path.exists(f'{T}{tex}_diff.jpg'): print('dress 건너뜀',name,tex); return
    if 'wet' not in STAGE: wet=damp=0.
    m=M[name]; N,p=nt(m); g=N.n('ShaderNodeNewGeometry'); pos=g.outputs['Position']
    v=N.n('ShaderNodeVectorRotate',{'rotation_type':'Z_AXIS'},Vector=pos,Angle=-ANG).outputs[0] if rot else pos
    mp=N.n('ShaderNodeMapping',Vector=v,Scale=(1/scale,)*3).outputs[0]
    # 텍스처는 평균 밝기로 나눠 결만 남기고 원래 색에 곱한다
    from PIL import Image
    a=np.asarray(Image.open(f'{T}{tex}_diff.jpg').convert('RGB').resize((64,64)),'f4')/255; a=np.where(a>.04045,((a+.055)/1.055)**2.4,a/12.92).mean((0,1)); inv=tuple(float(val/max(q,.02)) for q in a)+(1,)
    c=N.n('ShaderNodeHueSaturation',Saturation=sat,Color=img(N,tex,'diff',mp,'sRGB')).outputs[0]
    k=N.n('ShaderNodeVectorMath',{'operation':'MULTIPLY'},i0=c,i1=inv[:3]).outputs[0]
    L=p.inputs['Base Color'].links; src=L[0].from_socket if L else p.inputs['Base Color'].default_value[:]
    c=mul(N,src,k,keep)
    if grime: # 빗물 자국: 세로로 길게 늘인 얼룩
        q=N.n('ShaderNodeMapping',Vector=v,Scale=(1.3,1.3,.07)).outputs[0]; c=mul(N,c,N.ramp(N.noise(q,1.,6,.62),[(.30,1.-grime),(.56,1.)]))
    r=img(N,tex,'rough',mp,'Non-Color') if os.path.exists(f'{T}{tex}_rough.jpg') else .7
    r=rng(N,r,.25,.9,*rough); h=N.n('ShaderNodeSeparateColor',i0=img(N,tex,'nor',mp,'Non-Color')).outputs[1] if os.path.exists(f'{T}{tex}_nor.jpg') else None
    st_=bump
    if wet:
        n=N.noise(pos,wetscale,5,.55); w=N.ramp(n,[(1-wet-.015,0.),(1-wet+.02,1.)]); w=N.n('ShaderNodeSeparateColor',i0=w).outputs[0]
        up=N.math('GREATER_THAN',N.n('ShaderNodeSeparateXYZ',i0=g.outputs['Normal']).outputs[2],.95); w=N.math('MULTIPLY',w,up)
        r=N.math('ADD',N.math('MULTIPLY',N.math('SUBTRACT',r,damp),N.math('SUBTRACT',1,w)),N.math('MULTIPLY',w,.035)); c=mul(N,c,(.42,.43,.47,1),w); N.t.links.new(N.math('ADD',.5,N.math('MULTIPLY',w,.5)),p.inputs['Specular IOR Level']); st_=N.math('MULTIPLY',N.math('SUBTRACT',1,N.math('MULTIPLY',w,.94)),bump)
    elif damp: r=N.math('SUBTRACT',r,damp)
    N.t.links.new(c,p.inputs['Base Color'])
    if hasattr(r,'links') : N.t.links.new(r,p.inputs['Roughness'])
    if h is not None: b=N.n('ShaderNodeBump',Strength=st_,Distance=.02,Height=h); N.t.links.new(b.outputs[0],p.inputs['Normal'])
def materials():
    dress('asphalt','asphalt_02',4.,val=1.0,rough=(.42,.9),bump=.5,wet=.515,wetscale=.045,damp=.12,rot=False)
    dress('paver','granite_tile',2.4,keep=.7,rough=(.22,.62),bump=.35,wet=.505,wetscale=.05,damp=.08)
    dress('curb','concrete_pavers',2.,keep=.8,rough=(.5,.95),wet=.33,rot=False)
    dress('conc','concrete_wall_008',3.5,keep=.9,grime=.22); dress('stone','concrete_wall_008',3.,keep=.7,rough=(.4,.8),grime=.14)
    dress('white','white_plaster_02',3.,keep=.55,rough=(.32,.62),bump=.25,grime=.10); dress('panel','brushed_concrete',2.6,keep=.35,rough=(.24,.5),bump=.15,grime=.11)
    dress('cityroof','concrete_floor_02',5.,keep=.9,rough=(.6,.98),grime=0,wet=.3,wetscale=.12,rot=False)
    m=M['water']; m.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value=.03
    for n,c,e in(('red','#c8464e',.6),('blue','#7fb4d8',.7),('green','#93b870',.12),('orange','#e8954a',.5)):      # 동별 색 상자: 밤에 은은하게 스스로 빛남
        p=M[n].node_tree.nodes['Principled BSDF']; p.inputs['Emission Color'].default_value=hexc(c); p.inputs['Emission Strength'].default_value=e*.35
    for mt in bpy.data.materials:      # 가로수 잎: 누런 기를 덜고 초록으로
        if mt.node_tree and any(k in mt.name for k in('tree_small_02','island_tree_02')) and not any(k in mt.name for k in('trunk','bark')):
            for n in list(mt.node_tree.nodes):
                if n.type=='BSDF_PRINCIPLED' and n.inputs['Base Color'].links:
                    s=n.inputs['Base Color'].links[0].from_socket; q=NT(mt.node_tree); h_=q.n('ShaderNodeHueSaturation',Hue=.545,Saturation=1.08,Value=1.45,Color=s).outputs[0]; mt.node_tree.links.new(h_,n.inputs['Base Color'])
def quads(name,V,mats,mi):
    """V: (n,4,3) 사각형 묶음을 한 메시로"""
    V=np.asarray(V,'f4'); n=len(V); me=bpy.data.meshes.new(name); me.vertices.add(n*4); me.vertices.foreach_set('co',V.ravel()); me.loops.add(n*4); me.loops.foreach_set('vertex_index',np.arange(n*4)); me.polygons.add(n); me.polygons.foreach_set('loop_start',np.arange(0,n*4,4)); me.polygons.foreach_set('material_index',np.asarray(mi,'i4'))
    for m in mats: me.materials.append(m)
    me.update(calc_edges=True); o=bpy.data.objects.new(name,me); bpy.context.scene.collection.objects.link(o); print(name,n); return o
def city():
    """건물마다 층별 발코니 슬래브, 옥상 난간, 냉각탑·물탱크·환기구"""
    r=random.Random(12); Q=[];mi=[]
    def ring(p,z0,z1,out,m,top=True):
        P=np.array(p); n=len(P); c=np.roll(P,-1,0)-P; L=np.linalg.norm(c,axis=1); d=c/np.maximum(L,1e-6)[:,None]; no=np.stack([d[:,1],-d[:,0]],-1)
        for i in range(n):
            if L[i]<1.2: continue
            a,b=P[i]-d[i]*out*.6,P[(i+1)%n]+d[i]*out*.6; o=no[i]*out; A,B=a+o,b+o
            Q.append([(*A,z0),(*B,z0),(*B,z1),(*A,z1)]); mi.append(m)
            if top: Q.append([(*A,z1),(*B,z1),(*b,z1),(*a,z1)]); mi.append(m); Q.append([(*a,z0),(*b,z0),(*B,z0),(*A,z0)]); mi.append(m)
    def bx(cx,cy,z,w,d,h_,a,m):
        c,s=math.cos(a),math.sin(a); k=[(cx+x*c-y*s,cy+x*s+y*c) for x,y in((-w/2,-d/2),(w/2,-d/2),(w/2,d/2),(-w/2,d/2))]
        for i in range(4): j=(i+1)%4; Q.append([(*k[i],z),(*k[j],z),(*k[j],z+h_),(*k[i],z+h_)]); mi.append(m)
        Q.append([(*q,z+h_) for q in k]); mi.append(m)
    for p,z,H,ar,ty in area.ROOFS:
        c=np.mean(p,0); D=math.hypot(*c)
        if H<10 or ar<200: continue
        if D<1500: ring(p,z+H-.1,z+H+1.1,.12,0)
        if D<1100:
            f=2.95 if ty=='apartments' else 3.8
            for q in range(1,int(H/f)): ring(p,z+q*f-.12,z+q*f+.12,.34 if ty=='apartments' else .12,0,D<700)
        P=np.array(p); e=np.roll(P,-1,0)-P; i=int(np.argmax((e**2).sum(1))); a=math.atan2(e[i][1],e[i][0]); R=math.sqrt(ar)
        if D<1600:
            for _ in range(min(12,int(ar/110))):
                u=c+np.array([r.gauss(0,.2),r.gauss(0,.2)])*R
                if not inside(u,p): continue
                w=r.choice([1.2,1.8,2.6,3.6]); bx(*u,z+H,w,w*r.uniform(.6,1),r.uniform(.8,2.1),a,r.choice([0,1,1,2]))
    quads('CityDetail',Q,[M['white'],M['steel'],M['conc']],mi)
def inside(q,p):
    x,y=q; o=False; n=len(p)
    for i in range(n):
        a,b=p[i],p[(i+1)%n]
        if (a[1]>y)!=(b[1]>y) and x<(b[0]-a[0])*(y-a[1])/(b[1]-a[1])+a[0]: o=not o
    return o
def marks():
    """차선 바깥선·황색 중앙선·횡단보도"""
    mat('yline','#d9a62e',.6); Q=[];mi=[]; W=[]; ends={}
    for e in area.J('wide_ways.json')['elements']:
        T_=e['tags']; hw=T_.get('highway'); w={'tertiary':11.5,'secondary':12,'trunk':13}.get(hw,X.WID.get(hw,5))
        if w<11 or 'geometry' not in e or 'bridge' in T_ or hw=='footway': continue
        p=[np.array(ll(q['lon'],q['lat'])) for q in e['geometry']]
        if min(math.hypot(*q) for q in p)>900: continue
        off={'trunk':.34,'primary':.34,'secondary':.32,'tertiary':.3}.get(hw,.3); W.append((p,w,off))
        for q in(p[0],p[-1]): ends[tuple(np.round(q,1))]=ends.get(tuple(np.round(q,1)),0)+1
    for p,w,off in W:
        Q0=[p[0]]
        for a,c in zip(p,p[1:]): n=max(1,int(np.linalg.norm(c-a)/9)); Q0+=[a+(c-a)*(i+1)/n for i in range(n)]
        cum=np.r_[0,np.cumsum([np.linalg.norm(y-x) for x,y in zip(Q0,Q0[1:])])]; L=cum[-1]; pv=None
        for i,q in enumerate(Q0):
            t=Q0[min(i+1,len(Q0)-1)]-Q0[max(i-1,0)]; t=t/(np.linalg.norm(t)+1e-9); n=np.array([-t[1],t[0]]); zl,zr=[max(area.h(*q),area.h(*(q+n*s*w/2)))+off for s in(1,-1)]
            at=lambda o:(*(q+n*o),(zl if o>0 else zr)*abs(o)/(w/2)+(zl+zr)/2*(1-abs(o)/(w/2))+.035); s_,tt=to_st(*q); cur=[(at(o-.075),at(o+.075)) for o in(w/2-.5,-w/2+.5,.2,-.2)]; ok=not(-40<s_<174 and -42<tt<126) and 9<cum[i]<L-9
            if pv and ok:
                for k_,(a,b) in enumerate(cur): Q.append([pv[k_][0],a,b,pv[k_][1]]); mi.append(0 if k_<2 else 1)
            pv=cur if ok else None
        if L>60:                       # 교차로 앞 횡단보도
            for s0,sg in((6.,1),(L-6.,-1)):
                i=int(np.clip(np.searchsorted(cum,s0),1,len(Q0)-1)); t=(Q0[i]-Q0[i-1])/(np.linalg.norm(Q0[i]-Q0[i-1])+1e-9); q=Q0[i-1]+t*(s0-cum[i-1]); n=np.array([-t[1],t[0]]); key=tuple(np.round(p[0] if sg>0 else p[-1],1)); s_,tt=to_st(*q)
                if ends.get(key,0)<2 or -44<s_<178 and -46<tt<130: continue
                for o in np.arange(-w/2+1,w/2-.6,.95):
                    a,b=q+n*o-t*1.9,q+n*(o+.48)+t*1.9; z=lambda v:max(area.h(*v),area.h(*(q+n*np.sign(o)*w/2))*abs(o)/(w/2)+area.h(*q)*(1-abs(o)/(w/2)))+off+.045
                    C=[q+n*o-t*1.9,q+n*o+t*1.9,q+n*(o+.48)+t*1.9,q+n*(o+.48)-t*1.9]; Q.append([(*v,z(v)) for v in C]); mi.append(0)
    if Q:
        V=np.array(Q); nz=np.cross(V[:,1]-V[:,0],V[:,2]-V[:,0])[:,2]; V[nz<0]=V[nz<0][:,::-1]; quads('RoadMarks',V,[M['line'],M['yline']],mi)
NEARST=[]
def campus():
    """광장: 사람, 볼라드 조명, 벤치, 관목·생울타리"""
    r=random.Random(21); F=Matrix.Translation((O[0],O[1],0))@Matrix.Rotation(ANG,4,'Z')
    # 사람(창작)
    pr=[]
    for i in range(10): b=MB(); I_=__import__('interior'); I_.person(b,0,0,0,i>7,300+i); o=b.obj(f'pp{i}',smooth=True); o.location=(0,0,-9000); pr.append(o)
    P=[]
    for _ in range(125):
        s,t=r.choice([(r.uniform(-8,42) if r.random()<.9 else r.uniform(-30,-19),r.uniform(56,65)),(r.uniform(2,26),r.uniform(30,72)),(r.uniform(104,172),r.uniform(54.6,58.4)),(r.uniform(101,105.4),r.uniform(28,90)),(r.uniform(-40,172),r.uniform(-40,-36)),(r.uniform(-38,0),r.uniform(54.6,65)),(r.uniform(46,70),r.uniform(33,41))])
        z=5.04 if 44<s<100 and 31<t<90 else .02
        for k_ in range(r.choice([1,1,2,3])): P.append((s+r.uniform(-.7,.7)*k_,t+r.uniform(-.7,.7)*k_,z))
    for s,t,z in P: o=r.choice(pr[:8]).copy(); x,y=st(s,t); o.location=(x,y,z); o.rotation_euler=(0,0,r.random()*6.283); bpy.context.scene.collection.objects.link(o)
    lb=MB(F); be=MB(F); hd=[]
    for s in np.arange(-34,40,7.): 
        for t in(55.2,65.4): lb.cyl((s,t,.02),.07,.85,M['mull'],8); lb.cyl((s,t,.80),.085,.14,M['street'],8)
    for s in np.arange(106,172,9.2):
        for t in(54.8,58.2): lb.cyl((s+7.8,t,.02),.07,.85,M['mull'],8); lb.cyl((s+7.8,t,.80),.085,.14,M['street'],8)
    lb.obj('StreetLamps_plaza')
    for s in np.arange(-32,-6,6.5): be.b(s,s+2.2,54.9,55.4,.40,.50,M['oak']); be.b(s+.15,s+.3,54.95,55.35,.02,.4,M['conc']); be.b(s+1.9,s+2.05,54.95,55.35,.02,.4,M['conc'])
    for s in np.arange(108,170,9.2): be.b(s,s+2.2,58.5,59.0,.40,.50,M['oak']); be.b(s+.15,s+2.05,58.6,58.9,.02,.4,M['conc'])
    be.obj('Benches')
    # 관목: 잔디 가장자리와 건물 발치
    def line(s0,s1,t0,t1,step,z=.1):
        n=max(1,int(math.hypot(s1-s0,t1-t0)/step))
        for i in range(n+1): x,y=st(s0+(s1-s0)*i/n+r.uniform(-.2,.2),t0+(t1-t0)*i/n+r.uniform(-.2,.2)); hd.append((x,y,z,r.uniform(.75,1.25)))
    for s0,s1,t0,t1 in((-36,-6,28.6,28.6),(-36,-4,97.4,97.4),(2,24,74.7,74.7),(-41,-41,-40,24),(-41,-41,70,124),(175,175,-40,122),(-38,170,-43.2,-43.2),(-38,170,127.2,127.2)): line(s0,s1,t0,t1,1.05)
    for i in range(7): s0=106+i*9.2; line(s0+.5,s0+6.5,28.5,28.5,1.); line(s0+.5,s0+6.5,87.5,87.5,1.)
    # 앞쪽 빈 부지: 풀숲과 들꽃 덤불(제2연구청사 자리라 건물·나무는 두지 않는다)
    for _ in range(9000):
        x,y=180+r.gauss(0,75),-125+r.gauss(0,55); s,t=to_st(x,y); n=noise.noise(Vector((x/26,y/26,5.)))+.5*noise.noise(Vector((x/8,y/8,2.)))
        if n<.12 or -46<s<180 and -48<t<132 or any((x-q[0])**2+(y-q[1])**2<110 for q in NEARST): continue
        hd.append((x,y,area.h(x,y)-.05,r.uniform(.35,1.3)))
    sh=[X.treeproto(f'sh{i}',M[f'leaf{i%3}'],150,.95,.62,.15,70+i) for i in range(3)]; scatter('Hedge',hd,sh,5); print('hedge',len(hd),'people',len(P))
def build(street=()):
    import time
    NEARST[:]=[q for q in street if abs(q[0]-180)<260 and abs(q[1]+125)<220]
    for f in [*([materials] if 'pbr' in STAGE else []),*([city,marks,campus] if 'inst' in STAGE else [])]:
        t=time.time(); f(); print('detail',f.__name__,round(time.time()-t,1),flush=True)
