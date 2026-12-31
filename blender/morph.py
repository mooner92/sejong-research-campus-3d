"""방이 방으로 바뀌는 전환(같은 기관의 이웃한 두 방). 카메라는 거의 그대로 있고 공간과 물건이 바뀐다.
  python morph.py <안무 모듈> prev [장수=9] [너비=640]     뼈대 장을 작게 렌더해 한 장으로: $OUT/<이름>/sheet.jpeg
  python morph.py <안무 모듈> seq                          전 구간 1600x900, 네 시간대: $OUT/<이름>/{j:04d}_<시간대>.jpg (첫 장 = 앞 방의 정지 화면, 끝 장 = 다음 방의 정지 화면)

두 겹을 따로 렌더해 3차원 자리로 섞는다.
  A 겹: 앞 방을 카메라 L(u) 로, B 겹: 다음 방을 L(u)+off 로 본다. L 은 앞 방 카메라에서 다음 방 카메라(off 만큼 뺀 자리)로 옮겨 가므로, 바닥·천장·창이 두 겹에서 같은 자리에 겹친다.
  점마다 층 좌표 p(앞 방 기준, 넘파이 (h,w,3)) 를 구해 front(p,u) 가 0(앞 방)..1(다음 방)을 돌려준다. 앞에 있는 물건이 먼저 남도록 깊이를 견준다.

안무 모듈(morph_<이름>.py)이 줄 것
  K='KEI'; I0=2                 기관과 앞 방 번호(다음 방은 I0+1). 반대 방향을 따로 만들 때는 I0=3; I1=2 처럼 쓰고 OFF 의 부호를 뒤집는다
  SEC=2.4                       길이(초). 24 fps 로 렌더하고 사이는 blur.py 가 채운다
  OFF=(17.1,0.)                 앞 방 좌표에 더하면 다음 방 좌표가 되는 값. 두 주인공이 화면의 같은 자리에 오도록 고른다
  def setup(C)                  한 번. C.dup(물체들) 은 다음 방 물체의 복제를 앞 방 자리에 두고 A 겹에서만 보이게 한다(매 장 원본의 자세를 따라간다). C.only(물체들,'A'|'B') 는 그 겹에서만 보이게 한다. C.objs(x0,x1,[이름 앞부분]) 는 층 좌표 x 범위의 물체
  def pose(C,u)                 매 장. I.animate(T0) 로 두 방이 정지 화면 자세가 된 다음에 부른다. 물체의 matrix_world, 재질 값 등을 u(0..1)에 맞춰 바꾼다. u=0 과 u=1 에서는 아무것도 바꾸지 않아야 정지 화면과 이어진다
  def front(p,u)                위에서 말한 값. u=0 이면 모두 0, u=1 이면 모두 1
  def ease(u)                   (선택) 카메라가 옮겨 가는 정도. 기본은 부드러운 S
  def cam(C,u,L)                (선택) L=(자리3,시선3,렌즈) 를 더 바꾼다. 양 끝에서는 그대로여야 한다"""
import sys,os,time,math,json; H=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,H)
from importlib import import_module; TRY=import_module('try'); os.environ.get('NOLOCK') or globals().__setitem__('LOCK',TRY.gpu(True))
import numpy as np
from lib import *
import inst as Q,interior as I,world4 as W4,indoor
from PIL import Image
OUT=os.environ.get('OUT','/srv/render/morph'); FPS=24
S=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1)); smooth=I.smooth
class Ctx:
    def __init__(s,m):
        s.m=m; s.F=Q.room(m.K).F; s.inv=s.F.inverted(); s.off=Vector((*m.OFF,0)); s.sh=s.F@Matrix.Translation(-s.off)@s.inv; s.A,s.B,s.D=set(),set(),[]
    def loc(s,o): return s.inv@o.matrix_world.translation
    def objs(s,x0,x1,names=None,kinds=('MESH','LIGHT','EMPTY')):
        """층 좌표에서 물체의 테두리 가운데가 x0..x1 인 것"""
        r=[]
        for o in bpy.data.objects:
            if o.type not in kinds or names and not any(o.name.startswith(n) for n in names): continue
            X=[(s.inv@o.matrix_world@Vector(v)).x for v in o.bound_box] if o.type=='MESH' else [s.loc(o).x]; c=(min(X)+max(X))/2
            if x0<=c<=x1: r.append(o)
        return r
    def dup(s,O):
        r=[]
        for o in O:
            d=o.copy(); d.name='mo_'+o.name; bpy.context.scene.collection.objects.link(d); d.matrix_world=s.sh@o.matrix_world; s.D.append((d,o)); s.A.add(d); r.append(d)
        return r
    def only(s,O,layer): (s.A if layer=='A' else s.B).update(O); return O
    def layer(s,l):
        for o in s.A: o.hide_render=l!='A'
        for o in s.B: o.hide_render=l!='B'
    def follow(s):
        bpy.context.view_layer.update()
        for d,o in s.D: d.matrix_world=s.sh@o.matrix_world
def main():
    name=sys.argv[1]; mode=sys.argv[2]; m=import_module(name); t0=time.time(); indoor.scene(m.K); C=Ctx(m); La,Lb=(Q.module(m.K).LABS[q] for q in(m.I0,getattr(m,'I1',m.I0+1))); sc=bpy.context.scene; cam=sc.camera
    I.animate(I.T0); bpy.context.view_layer.update(); m.setup(C); print('장면',round(time.time()-t0,1),'초, 겹에만 보이는 물체',len(C.A),len(C.B),flush=True)
    a=(Vector(La[1]),Vector(La[2]),La[3]); b=(Vector(Lb[1])-C.off,Vector(Lb[2])-C.off,Lb[3]); ez=getattr(m,'ease',lambda u:smooth(u)); N=round(m.SEC*FPS); d=f'{OUT}/{name}'; os.makedirs(d,exist_ok=True)
    if mode=='prev': n=int(sys.argv[3]) if len(sys.argv)>3 else 9; w=int(sys.argv[4]) if len(sys.argv)>4 else 640; J=sorted({round(N*i/(n-1)) for i in range(n)}); W4.engine((w,w*9//16),int(os.environ.get('SPP',16)),6,3); looks=os.environ.get('LOOK','day').split(',')
    else: w=1600; J=[j for j in range(N+1) if not os.path.exists(f'{d}/{j:04d}_night.jpg')]; W4.engine((1600,900),int(os.environ.get('SPP',28)),7,3); looks=W4.LOOKN
    sc.cycles.seed=0; h=w*9//16; tmp=f'/dev/shm/kei_mo_{os.getpid()}'; shots=[]; getattr(TRY,'ensure',int)()
    def view(L,off):
        W4.aim(tuple(C.F@(L[0]+off)),tuple(C.F@(L[1]+off)),L[2],2.2); bpy.context.view_layer.update()
    def where(P,off):
        """화소마다 층 좌표(앞 방 기준)와 거리"""
        q=np.squeeze(P['dist']).astype('f4'); q=np.where((q<=0)|~np.isfinite(q),60.,np.minimum(q,60.)); f=cam.data.lens/cam.data.sensor_width; x=((np.arange(w)+.5)/w-.5)/f; y=(.5-(np.arange(h)+.5)/h)*h/w/f
        D=np.stack([np.broadcast_to(x,(h,w)),np.broadcast_to(y[:,None],(h,w)),np.full((h,w),-1.)],-1); D/=np.linalg.norm(D,axis=-1,keepdims=True); M=np.array(C.inv@cam.matrix_world); return (D@M[:3,:3].T*q[...,None]+M[:3,3]-np.array(off)).astype('f4'),q
    for j in J:
        t=time.time(); u=j/N; e=ez(u); L=[a[0].lerp(b[0],e),a[1].lerp(b[1],e),a[2]+(b[2]-a[2])*e]
        if hasattr(m,'cam'): L=m.cam(C,u,L)
        I.animate(I.T0); m.pose(C,u); C.follow(); R={}
        for l,off in(('A',Vector((0,0,0))),('B',C.off)):
            if (l=='A' and u>=1)or(l=='B' and u<=0): continue
            C.layer(l); view(L,off); sc.render.filepath=f'{tmp}{l}.exr'; bpy.ops.render.render(write_still=True); P=W4.readexr(sc.render.filepath); os.remove(sc.render.filepath); R[l]=(P,*where(P,off))
        if len(R)==1: P=next(iter(R.values()))[0]
        else:
            (Pa,pa,da),(Pb,pb,db)=R['A'],R['B']; sa,sb=(np.clip(np.asarray(m.front(p,u),'f4'),0,1) for p in(pa,pb)); s=sb*(1-(1-sa)*S(.12,.5,db-da)); P={q:(Pa[q]*(1-k)+v*k if q in Pa else v) for q,v in Pb.items() for k in(s[...,None] if v.ndim==3 else s,)}
            if hasattr(m,'light'): m.light(P,pa*(1-s[...,None])+pb*s[...,None],s,u)      # (선택) 경계의 젖은 빛 같은 것을 조명 그룹에 더한다
        np.random.seed(7); f=f'{d}/p{j:04d}' if mode=='prev' else f'{d}/{j:04d}'; [W4.develop(P,'in',l).save(f'{f}_{l}.jpg',quality=93,subsampling=0) for l in looks]; shots.append((j,f'{f}_{looks[0]}.jpg')); print(name,j,'/',N,round(time.time()-t,1),flush=True)
    if mode=='prev':
        c=3; Z=Image.new('RGB',(c*(w+4),(len(shots)+c-1)//c*(h+4)))
        for i,(j,f) in enumerate(shots): Z.paste(Image.open(f),(i%c*(w+4),i//c*(h+4)))
        Z.save(d+'/sheet.jpeg',quality=90); print('그림',d+'/sheet.jpeg',flush=True)
if __name__=='__main__': main()
