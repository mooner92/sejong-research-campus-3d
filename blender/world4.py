"""한 번 렌더 → 새벽/낮/노을/밤 네 장. 조명 그룹별로 따로 받아 합성(looks)에서 섞는다"""
from lib import *
import os,ctypes,glob,threading,queue
import fx
from xp import xp,ON,to,back
LOOKN=['dawn','day','dusk','night']
SKY={'dawn':'kloppenheim_06_puresky','day':'autumn_field_puresky','dusk':'belfast_sunset_puresky','night':'kloppenheim_02_puresky'}
SUN={'dawn':(11,92),'day':(50,196),'dusk':(8,262),'night':(38,140)}       # 고도, 방위(북=0, 시계방향)
GROUPS=['env_dawn','env_day','env_dusk','env_night','sun_dawn','sun_day','sun_dusk','int','glow','city']
TINT={'dawn':np.array([1.16,.95,.86]),'day':np.array([.97,1.,1.04]),'dusk':np.array([1.12,.92,.92]),'night':np.array([.95,1.,1.08])}; HORIZ={}; PANO='/srv/render/pano'
def setup(pano=None,sun=None):
    s=bpy.context.scene; w=bpy.data.worlds.new('W'); s.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[1].default_value=0
    cam=bpy.data.cameras.new('Cam'); c=bpy.data.objects.new('Cam',cam); s.collection.objects.link(c); s.camera=c; cam.clip_end=200000; cam.clip_start=.05; cam.sensor_width=36
    S={**SUN,**(sun or {})}
    for i,k in enumerate(LOOKN):
        p=f'{PANO}/{pano}_{k}.hdr' if pano else f'{ROOT}/assets/ph/hdri/{SKY[k]}.hdr'; im=bpy.data.images.load(p); rot=0
        if not pano:                                       # 하늘 사진의 해 위치를 원하는 방위로 회전
            import numpy as np; W,H=im.size; a=np.empty(W*H*4,'f4'); im.pixels.foreach_get(a); L=a.reshape(H,W,4)[H//2:,:,:3].sum(-1); u=float(np.argmax(np.minimum(L,np.percentile(L,99.995)).sum(0)))/W if k!='day' else float(np.argmax(L.max(0)))/W
            ang=-(u-.5)*2*math.pi; want=math.pi/2-math.radians(S[k][1]); rot=want-ang       # +X 기준 각
        if not pano:
            row=a.reshape(H,W,4)[int(H*(.5+1/180)):int(H*(.5+7/180)),:,:3]; row=np.minimum(row,np.percentile(row,97)).mean(0); f=np.fft.rfft(row,axis=0); f=f*np.exp(-(np.arange(len(f))/2.6)**2)[:,None]; strip=np.clip(np.fft.irfft(f,W,axis=0),1e-4,None); q=strip.sum(-1,keepdims=True); av=strip.mean(0)/strip.mean(0).sum()*TINT[k]; av=av/av.sum(); strip=q*(strip/q*.25+av*.75); HORIZ[k]=(np.clip(strip,0,None).astype('f4'),rot)
        m=bpy.data.materials.new('dome_'+k); m.use_nodes=True; T=m.node_tree; T.nodes.clear(); N=NT(T); inc=N.n('ShaderNodeNewGeometry').outputs['Incoming']; d=N.n('ShaderNodeVectorMath',{'operation':'SCALE'},i0=inc); d.inputs['Scale'].default_value=-1
        v=N.n('ShaderNodeVectorRotate',{'rotation_type':'Z_AXIS'},Vector=d.outputs[0],Angle=-rot).outputs[0]
        if not pano:                                       # 지평선 아래는 지평선 색으로(바닥 반사 방지)
            q=N.n('ShaderNodeSeparateXYZ',i0=v); v=N.n('ShaderNodeCombineXYZ',i0=q.outputs[0],i1=q.outputs[1],i2=N.math('MAXIMUM',q.outputs[2],.012)).outputs[0]
        t=N.n('ShaderNodeTexEnvironment',Vector=v); t.image=im; e=N.n('ShaderNodeEmission',Color=t.outputs[0]); tr=N.n('ShaderNodeBsdfTransparent'); N.n('ShaderNodeOutputMaterial',Surface=N.n('ShaderNodeAddShader',i0=e.outputs[0],i1=tr.outputs[0]).outputs[0])
        try: m.cycles.emission_sampling='NONE'
        except Exception: pass
        b=MB(); b.sph((0,0,0),90000+2000*i,m,24); o=b.obj('dome_'+k,smooth=True); o.visible_shadow=False; o['lg']='env_'+k
        if k!='night': el,az=S[k]; l=bpy.data.lights.new('sun_'+k,'SUN'); l.angle=.011; l.energy=4; o=bpy.data.objects.new('sun_'+k,l); s.collection.objects.link(o); e,a=math.radians(el),math.radians(az); o.rotation_euler=Vector((math.sin(a)*math.cos(e),math.cos(a)*math.cos(e),math.sin(e))).to_track_quat('Z','Y').to_euler(); o['lg']='sun_'+k
def assign(city=lambda o:False):
    """모든 물체에 조명 그룹 지정 + 거리 안개 AOV"""
    vl=bpy.context.view_layer
    for g in GROUPS: vl.lightgroups.add(name=g)
    for o in bpy.data.objects:
        if o.type in('MESH','LIGHT','CURVE'): o.lightgroup=o.get('lg') or('city' if city(o) else 'int')
    a=vl.aovs.add(); a.name='haze'; a.type='VALUE'
    g=bpy.data.node_groups.new('Haze','ShaderNodeTree'); N=NT(g); d=N.n('ShaderNodeCameraData').outputs['View Distance']; f=N.math('SUBTRACT',1,N.math('EXPONENT',N.math('MULTIPLY',N.math('MAXIMUM',N.math('SUBTRACT',d,120),0),-1/6500))); x=N.n('ShaderNodeOutputAOV'); x.aov_name='haze'; g.links.new(f,x.inputs['Value'])
    for nm,src in(('dist',d),('alt',N.n('ShaderNodeSeparateXYZ',i0=N.n('ShaderNodeNewGeometry').outputs['Position']).outputs[2])): a=vl.aovs.add(); a.name=nm; a.type='VALUE'; x=N.n('ShaderNodeOutputAOV'); x.aov_name=nm; g.links.new(src,x.inputs['Value'])
    for m in bpy.data.materials:
        if m.node_tree and not m.name.startswith('dome_') and m.users: x=m.node_tree.nodes.new('ShaderNodeGroup'); x.node_tree=g
def engine(res=(1600,900),spp=96,bounces=8,diff=4):
    if not any(os.environ.get(k) for k in('NOLOCK','FIRST','FULL')):      # 시험 렌더: 기다리는 작업이 많으면 작게 뽑아 차례를 빨리 넘긴다. 마지막 확인처럼 꼭 필요할 때만 FULL=1
        import time; n=sum(time.time()-os.path.getmtime(f)<8 for f in glob.glob('/dev/shm/kei_want_*') if os.path.exists(f))
        if n>5 and(res[0]>1280 or spp>24): k=min(1,1280/res[0]); res=(int(res[0]*k)//2*2,int(res[1]*k)//2*2); spp=min(spp,24); print(f'[GPU 대기 {n}] 시험 렌더를 {res[0]}x{res[1]} {spp}spp 로 낮춤. 꼭 크게 봐야 하면 FULL=1',flush=True)
    s=bpy.context.scene; s.render.engine='CYCLES'; c=s.cycles; p=bpy.context.preferences.addons['cycles'].preferences; p.compute_device_type='OPTIX'; p.get_devices()
    for d in p.devices: d.use=d.type=='OPTIX'
    c.device='GPU'; c.samples=spp; c.use_adaptive_sampling=True; c.adaptive_threshold=.02; c.use_denoising=False; c.max_bounces=bounces; c.diffuse_bounces=diff; c.glossy_bounces=4; c.transparent_max_bounces=32; c.sample_clamp_indirect=8; c.sample_clamp_direct=60; c.caustics_reflective=c.caustics_refractive=False
    s.render.resolution_x,s.render.resolution_y=res; s.render.resolution_percentage=100; s.render.use_persistent_data=True; bpy.context.view_layer.cycles.denoising_store_passes=True
    s.render.use_motion_blur=False; im=s.render.image_settings
    try: im.media_type='MULTI_LAYER_IMAGE'
    except Exception: pass
    im.file_format='OPEN_EXR_MULTILAYER'; im.color_depth='16'; im.exr_codec='NONE'
def aim(p,t,lens=28,fstop=None):
    c=bpy.context.scene.camera; c.location=p; c.rotation_euler=(Vector(t)-Vector(p)).to_track_quat('-Z','Y').to_euler(); c.data.lens=lens; d=c.data.dof; d.use_dof=fstop is not None; d.focus_distance=(Vector(t)-Vector(p)).length; d.aperture_fstop=fstop or 8
# ---------- 노이즈 제거(OIDN, GPU) ----------
class Denoiser:
    def __init__(s):
        L=next(p+'/bpy/lib/libOpenImageDenoise.so.2' for p in __import__('sys').path if os.path.exists(p+'/bpy/lib/libOpenImageDenoise.so.2')); l=s.l=ctypes.CDLL(L); V=ctypes.c_void_p; Z=ctypes.c_size_t
        for n,r,a in(('oidnNewDevice',V,[ctypes.c_int]),('oidnCommitDevice',None,[V]),('oidnNewBuffer',V,[V,Z]),('oidnWriteBuffer',None,[V,Z,Z,V]),('oidnReadBuffer',None,[V,Z,Z,V]),('oidnNewFilter',V,[V,ctypes.c_char_p]),('oidnSetFilterImage',None,[V,ctypes.c_char_p,V,ctypes.c_int,Z,Z,Z,Z,Z]),('oidnSetFilterBool',None,[V,ctypes.c_char_p,ctypes.c_bool]),('oidnSetFilterInt',None,[V,ctypes.c_char_p,ctypes.c_int]),('oidnCommitFilter',None,[V]),('oidnExecuteFilter',None,[V]),('oidnGetDeviceError',ctypes.c_int,[V,ctypes.POINTER(ctypes.c_char_p)])): f=getattr(l,n); f.restype=r; f.argtypes=a
        s.d=l.oidnNewDevice(3) or l.oidnNewDevice(1); l.oidnCommitDevice(s.d); s.sz=None; s.err()
    def err(s):
        m=ctypes.c_char_p(); c=s.l.oidnGetDeviceError(s.d,ctypes.byref(m))
        if c: raise RuntimeError(f'OIDN {c} {m.value}')
    def __call__(s,col,alb,nor):
        l=s.l; h,w,_=col.shape; n=h*w*12
        if s.sz!=(h,w):
            s.sz=(h,w); s.B={k:l.oidnNewBuffer(s.d,n) for k in('color','albedo','normal','output')}; s.f=l.oidnNewFilter(s.d,b'RT')
            for k,b in s.B.items(): l.oidnSetFilterImage(s.f,k.encode(),b,3,w,h,0,0,0)
            l.oidnSetFilterBool(s.f,b'hdr',True); l.oidnSetFilterInt(s.f,b'maxMemoryMB',300); l.oidnCommitFilter(s.f); s.err()
        for k,a in(('color',col),('albedo',alb),('normal',nor)): a=np.ascontiguousarray(a,'f4'); l.oidnWriteBuffer(s.B[k],0,n,a.ctypes.data)
        l.oidnExecuteFilter(s.f); o=np.empty((h,w,3),'f4'); l.oidnReadBuffer(s.B['output'],0,n,o.ctypes.data); s.err(); return o
# ---------- 룩 ----------
A3=lambda *a:np.array(a,'f4')
# w: 그룹별 가중치(색), exp: 노출(스톱), haze: 먼 곳 색, 그레이딩(그림자 색, 밝은 부분 색, 채도, 대비)
LOOKS={
 'ext':{
  'dawn':dict(w={'env_dawn':A3(1.05,1,1.02)*1.15,'sun_dawn':A3(1.0,.62,.36)*1.25,'int':A3(1,.86,.7)*.5,'city':A3(1,.8,.55)*.35,'glow':A3(1,.95,.9)*.7},exp=.75,haze=A3(.92,.74,.62)*.62,sh=A3(.97,1.0,1.06),hi=A3(1.05,1.0,.94),sat=1.12,con=1.08),
  'day':dict(w={'env_day':A3(1,.94,.85)*1.9,'sun_day':A3(1,.93,.82)*2.9,'int':A3(1,.92,.8)*.3,'city':A3(1,.9,.7)*.06,'glow':A3(1,1,1)*.35},exp=.12,hz=.42,haze=A3(.62,.76,.95)*.75,sh=A3(.98,1.0,1.03),hi=A3(1.02,1.0,.98),sat=1.14,con=1.1),
  'dusk':dict(w={'env_dusk':A3(.98,.9,.92)*.52,'sun_dusk':A3(1,.5,.22)*2.0,'int':A3(1,.84,.66)*1.0,'city':A3(1,.82,.58)*.9,'glow':A3(1,.94,.88)*1.1},exp=.52,hz=.55,haze=A3(.98,.66,.52)*.5,sh=A3(.99,.98,1.05),hi=A3(1.05,.995,.93),sat=1.06,con=1.2),
  'night':dict(w={'env_night':A3(.62,.8,1.25)*.6,'int':A3(1,.8,.6)*1.5,'city':A3(1,.8,.56)*1.5,'glow':A3(1,.95,.9)*1.5},exp=.7,haze=A3(.10,.15,.27)*.42,sh=A3(.95,.99,1.1),hi=A3(1.05,1.0,.93),sat=1.08,con=1.08)},
 'in':{
  'dawn':dict(w={'env_dawn':A3(1.05,1,1.0)*1.3,'sun_dawn':A3(1.0,.66,.4)*1.6,'int':A3(1.0,.93,.86)*.8,'city':A3(1,.8,.5)*.4,'glow':A3(1,.98,.95)*.9},exp=1.0,haze=A3(0,0,0),sh=A3(.98,1.0,1.04),hi=A3(1.05,1.0,.94),sat=1.06,con=1.06),
  'day':dict(w={'env_day':A3(1,1,1)*1.25,'sun_day':A3(1,.95,.88)*1.2,'int':A3(.98,.97,.97)*.8,'city':A3(1,.8,.5)*.05,'glow':A3(1,1,1)*.85},exp=.95,haze=A3(0,0,0),sh=A3(.99,1.0,1.02),hi=A3(1.01,1.0,.99),sat=1.07,con=1.06),
  'dusk':dict(w={'env_dusk':A3(1.0,.92,1.0)*1.0,'sun_dusk':A3(1.0,.48,.22)*1.9,'int':A3(1.04,.86,.7)*.46,'city':A3(1,.76,.46)*1.0,'glow':A3(1.02,.96,.92)*1.15},exp=1.0,haze=A3(0,0,0),sh=A3(1.0,.97,1.05),hi=A3(1.06,.99,.92),sat=1.08,con=1.07),
  'night':dict(w={'env_night':A3(.62,.8,1.15)*.42,'int':A3(1.05,.85,.68)*.26,'city':A3(1,.76,.46)*1.6,'glow':A3(1,1,1.02)*1.25},exp=.95,haze=A3(0,0,0),sh=A3(.96,.99,1.08),hi=A3(1.05,1.0,.93),sat=1.05,con=1.08)}}
MI=np.array([[.842479062253094,.0784335999999992,.0792237451477643],[.0423282422610123,.878468636469772,.0791661274605434],[.0423756549057051,.0784336,.879142973793104]],'f4')
MO=np.array([[1.19687900512017,-.0980208811401368,-.0990297440797205],[-.0528968517574562,1.15190312990417,-.0989611768448433],[-.0529716355144438,-.0980434501171241,1.15107367264116]],'f4')
FX={'dawn':dict(fog=.6,fogh=34.,sca=.15,far=1.,ray=.3,bloom=.34,olive=.5,tone=np.array([[-.012,.0,.022],[.03,.004,-.03]],'f4')),
    'day':dict(fog=.05,fogh=60.,sca=.01,far=1.,ray=0.,bloom=.16,olive=.75,tone=np.array([[-.012,.002,.014],[.016,.004,-.012]],'f4')),
    'dusk':dict(fog=.10,fogh=30.,sca=.05,far=1.,ray=.16,bloom=.40,olive=.25,tone=np.array([[-.05,.0,.06],[.045,.0,-.045]],'f4')),
    'night':dict(fog=.35,fogh=30.,sca=0.,far=1.,ray=0.,bloom=.58,olive=.2,tone=np.array([[-.015,.004,.02],[.03,.004,-.025]],'f4'))}
FXI={'dawn':.24,'day':.16,'dusk':.26,'night':.30}
for _k in LOOKN: LOOKS['ext'][_k].update(FX[_k]); LOOKS['in'][_k].update({**{q:FX[_k][q]*0. for q in FX[_k]},'fogh':FX[_k]['fogh'],'hz':1.,'bloom':FXI[_k]})
LUM=to(A3(.2126,.7152,.0722))
def _agx(x,g):
    """AgX 톤커브 + 룩별 색보정 → sRGB 0..1"""
    x=xp.clip(x,0,None)@to(MI.T.astype('f4')); x=xp.clip((xp.log2(xp.maximum(x,1e-10))+12.47393)/16.5,0,1); x2=x*x; x4=x2*x2; x=15.5*x4*x2-40.14*x4*x+31.96*x4-6.868*x2*x+.4298*x2+.1191*x-.00232
    x=xp.clip(x,0,1); l=x@LUM; t=l[...,None]; x=x*(to(g['sh'])*(1-t)+to(g['hi'])*t); x=xp.clip(x,1e-5,None)**(1.38*g['con']); l=(x@LUM)[...,None]; x=l+(x-l)*(1.28*g['sat']); x=fx.grade(xp.clip(x@to(MO.T.astype('f4')),0,1),g)
    return xp.clip(x,0,1)
def agx(x,g): return back(_agx(to(np.asarray(x)),g))
def readexr(p,gpu=False):
    """gpu=True 면 채널을 바로 GPU 배열로(후처리용)"""
    import OpenEXR
    out={}; st=(lambda *a:xp.stack([to(q) for q in a],-1).astype('f4')) if gpu else (lambda *a:np.stack(a,-1).astype('f4'))
    with OpenEXR.File(p,separate_channels=True) as f:
        for pt in f.parts:
            n=pt.header.get('name','').split('.',1)[-1]; C={k.rsplit('.',1)[-1]:v.pixels for k,v in pt.channels.items()}
            if 'R' in C: out[n]=st(C['R'],C['G'],C['B'])
            elif 'Y' in C: out[n]=st(C['X'],C['Y'],C['Z'])
            else: q=next(iter(C.values())); out[n]=(to(q) if gpu else q).astype('f4')
    return out
def blend(u,ui=None):
    """실외(0) → 실내(1) 보정값. ui: 실내 조명만 따로 먼저 올릴 비율(창을 지나기 전에 안이 밝게 보이도록)"""
    ui=u if ui is None else max(u,ui)
    if u<=0 and ui<=0: return 'ext'
    if u>=1: return 'in'
    for k in LOOKN:
        a,b=LOOKS['ext'][k],LOOKS['in'][k]; g={q:a[q]*(1-u)+b.get(q,1)*u for q in a if q!='w'}; ea,eb,e=2**a['exp'],2**b['exp'],2**g['exp']; g['w']={}
        for n in {**a['w'],**b['w']}: t=ui if n in('int','glow') else u; g['w'][n]=(a['w'].get(n,0)*ea*(1-t)+b['w'].get(n,0)*eb*t)/e
        LOOKS.setdefault('mix',{})[k]=g
    return 'mix'
DN=None
def hazecol(k,sh):
    """화소가 바라보는 방위의 지평선 하늘색"""
    r=fx.rays(sh); az=xp.arctan2(r[...,1],r[...,0]); s,rot=HORIZ[k]; s=to(s.astype('f4')); u=(.5-(az-rot)/(2*math.pi))%1; return s[xp.minimum((u*len(s)).astype(int),len(s)-1)]
def _linear(P,kind,k):
    g=LOOKS[kind][k]; c=0
    for n,w in g['w'].items():
        if 'Combined_'+n in P: c=c+xp.nan_to_num(P['Combined_'+n],posinf=0,neginf=0)*to(np.asarray(w,'f4'))
    hz=P.get('haze')
    if hz is not None and k in HORIZ:
        f=xp.squeeze(hz)[...,None]; hc=hazecol(k,f.shape[:2])*to(np.asarray(g['w'].get('env_'+k,0),'f4')); c=c*(1-f*g.get('hz',1))+hc*f*g.get('hz',1)*.95; c=fx.air(c,P,g,k,hc,fx.sundir(*SUN[k]) if k!='night' else None)
    return c
def linear(P,kind,k):
    n={'Combined_'+q for q in LOOKS[kind][k]['w']}|{'haze','dist','alt'}; return back(_linear({q:to(v) for q,v in P.items() if q in n},kind,k))
def box(a,r,ax):
    n=a.shape[ax]; c=np.concatenate([np.zeros_like(a.take([0],ax)),np.cumsum(np.concatenate([a.take([0]*r,ax),a,a.take([n-1]*r,ax)],ax),ax)],ax); return (c.take(range(2*r+1,2*r+1+n),ax)-c.take(range(n),ax))/(2*r+1)
_UP={}; _DI={}
def develop(P,kind,k,dn=True):
    from PIL import Image
    global DN
    if ON and isinstance(next(iter(P.values())),np.ndarray):
        if _UP.get('id')!=id(P): _UP.update(id=id(P),src=P,v={q:to(v) for q,v in P.items()})
        P=_UP['v']
    c=_linear(P,kind,k)
    if dn:
        if DN is None: DN=Denoiser()
        if 'aux' not in P: P['aux']=(back(xp.clip(P['Denoising Albedo'],0,1)),back(P['Denoising Normal']))
        c=to(DN(back(c),*P['aux']))
    g=LOOKS[kind][k]; c=c*2**g['exp']; h,w,_=c.shape
    c=fx.shafts(c,P,g,k,fx.sundir(*SUN[k]) if k!='night' else None); c=fx.bloom(c,g)
    if _DI.get('s')!=(h,w): y,x=xp.mgrid[0:h,0:w].astype('f4'); _DI.update(s=(h,w),v=(1-.32*((x/w-.5)**2+(y/h-.5)**2))[...,None],n=to(np.random.rand(h,w,1).astype('f4')))
    a,b=np.random.randint(0,h),np.random.randint(0,w); o=_agx(c*_DI['v'],g)+(xp.roll(_DI['n'],(a,b),(0,1))-.5)/255*1.4
    return Image.fromarray(back((xp.clip(o,0,1)*255+.5).astype('uint8')))
KEEP=os.environ.get('KEEP')
def render4(path,kind,keep=False,looks=LOOKN,q=93):
    """path: 확장자 없는 경로 → path_dawn.jpg .."""
    s=bpy.context.scene; tmp=f'/dev/shm/kei_{os.getpid()}.exr'; s.render.filepath=tmp; __import__('importlib').import_module('try').ensure(); bpy.ops.render.render(write_still=True); P=readexr(tmp,ON)
    for k in looks: develop(P,kind,k).save(f'{path}_{k}.jpg',quality=q,subsampling=0)
    if KEEP: __import__('shutil').copy(tmp,f'{KEEP}/{os.path.basename(os.path.dirname(path))}_{os.path.basename(path)}.exr')
    if not keep: os.remove(tmp)
    return P
