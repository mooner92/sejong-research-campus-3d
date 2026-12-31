"""연구실 동작: 고정 카메라로 찍는 반복 영상
  python act.py check KEY 0[,1,2] [장수=8]   움직임 점검(1~2분): 되풀이 오차와 속도를 계산하고 작은 그림으로 보여 준다 → $OUT/KEY/act0.jpeg, 움직이는 영역은 data/acts/KEY_0.json
  python act.py base  KEY 0[,1,2]            정지 화면 2560x1440, 네 시간대 → $OUT/KEY_0/still_*.jpg
  python act.py seq   KEY 0                  1920x1080 반복 프레임. 움직이는 영역만 다시 렌더하고 나머지는 첫 장을 쓴다
동작 길이는 inst_<키>.py 의 ACT={0:8,1:8,2:8}(초). 시각은 I.T0(5초)에서 시작한다"""
import sys,os,time,json; sys.path.insert(0,'/srv/campus/blender')
def lane():
    """최종 렌더 차례. 카드 한 장에서 LANES 개까지 나란히(기본 1. 렌더 서버는 메모리가 넉넉해 셋)"""
    import fcntl
    while True:
        for k in range(int(os.environ.get('LANES','1'))):
            f=open('/dev/shm/kei_lane'+os.environ.get('CUDA_VISIBLE_DEVICES','1')+(f'_{k}' if k else ''),'w')
            try: fcntl.flock(f,fcntl.LOCK_EX|fcntl.LOCK_NB); return f
            except OSError: f.close()
        time.sleep(.5)
if __name__=='__main__': MODE,K,L=sys.argv[1],sys.argv[2],[int(x) for x in sys.argv[3].split(',')]; from importlib import import_module; TRY=import_module('try'); LOCK=None if os.environ.get('NOLOCK') else TRY.gpu(MODE=='check')          # NOLOCK: acts_all.py 가 이미 차례를 잡고 띄운 것
import numpy as np, bpy
from mathutils import Matrix,Vector
from PIL import Image,ImageDraw,ImageFilter
import indoor, clips as C, inst as Q, interior as I, world4 as W4, fx
FPS=24; AD='/srv/campus/data/acts/'; OUT=os.environ.get('OUT','/tmp/kei_try')
def trim(k,i,far=30.):
    """그 방에서 보이지 않는 먼 방의 물체와 조명을 지운다. 메모리가 넘치면 한 장에 다섯 배 넘게 느려진다"""
    if Q.INST[k]['b'] not in 'BCD' and k not in Q.NBR: return
    bpy.context.view_layer.update(); F=Q.room(k); inv=F.F.inverted(); x0,x1=F.xs[i]-far,F.xs[i+1]+far; n=0
    if x0<=0 and x1>=F.END: return
    keep={q for e in bpy.data.objects if e.instance_type=='COLLECTION' and e.instance_collection for q in e.instance_collection.all_objects}      # 여러 번 복사해 쓰는 물건의 원본은 지우지 않는다
    for e in bpy.data.objects:
        for m in e.modifiers:
            if m.type=='NODES' and m.node_group:
                for nd in m.node_group.nodes:
                    for sk in nd.inputs:
                        v=getattr(sk,'default_value',None)
                        if isinstance(v,bpy.types.Object): keep.add(v)
                        elif isinstance(v,bpy.types.Collection): keep.update(v.all_objects)
    # 움직이는 물체는 원점에 놓였다가 animate 에서 제자리로 가므로, 동작 전체에서 지나는 자리를 모아 판단한다
    XM={}; T=length(k,i)
    for q in range(9):
        I.animate(I.T0+T*q/9); bpy.context.view_layer.update()
        for o in bpy.data.objects:
            if o.type=='MESH' and o not in keep:
                M=inv@o.matrix_world
                if M.translation.length>400: XM[o]=None; continue
                if XM.get(o,0) is None: continue
                XM.setdefault(o,[]).extend((M@Vector(v)).x for v in o.bound_box)
    for o in list(bpy.data.objects):
        if o in keep or(inv@o.matrix_world.translation).length>400: continue
        if o.type=='MESH':
            X=XM.get(o); small=len(o.data.polygons)<12
            if not X: continue
        elif o.type=='LIGHT': X=[(inv@o.matrix_world.translation).x]; small=False
        else: continue
        if max(X)-min(X)>1e4 or not(min(X)>x1 or max(X)<x0) or(o.name in I.ANIM and small): continue
        I.ANIM.pop(o.name,None); bpy.data.objects.remove(o); n+=1
    [bpy.data.meshes.remove(m) for m in list(bpy.data.meshes) if not m.users]; print('안 보이는 물체',n,'개 지움, 남은 물체',len(bpy.data.objects),flush=True)
def length(k,i): return float(getattr(Q.module(k),'ACT',{}).get(i,8))
def view(k,i): P=C.lp(k); _,c,q,l=Q.module(k).LABS[i]; W4.aim(P(*c),P(*q),l,2.2); bpy.context.view_layer.update()
def border(b=None):
    r=bpy.context.scene.render; r.use_border=b is not None; r.use_crop_to_border=False
    if b: r.border_min_x,r.border_max_x,r.border_min_y,r.border_max_y=b[0],b[2],1-b[3],1-b[1]
def shot(path,looks):
    np.random.seed(7); return W4.render4(path,'in',looks=looks)
def speeds(k,i,T):
    """물체의 자리로 계산: 되풀이했을 때 어긋남(px)과 한 장 사이의 가장 큰 이동(px, 가로 1920 기준)"""
    from bpy_extras.object_utils import world_to_camera_view as w2c
    sc=bpy.context.scene; cam=sc.camera; N=int(round(T*FPS)); O=[bpy.data.objects[n] for n in I.ANIM]; O=[o for o in O if o.type=='MESH']; A={}
    def px(o):
        r=[]; hid=o.matrix_world.to_scale().length<.02
        for v in o.bound_box: q=w2c(sc,cam,o.matrix_world@Vector(v)); r.append((q.x*1920,q.y*1080,-1. if hid else q.z))
        return np.array(r)
    for j in range(N+1):
        I.animate(I.T0+j/FPS)
        for o in O: A.setdefault(o.name,[]).append(px(o))
    R=[]; bx=[]
    for n,a in A.items():
        a=np.array(a); see=(a[...,2]>.1)&(a[...,0]>-60)&(a[...,0]<1980)&(a[...,1]>-60)&(a[...,1]<1140)
        if not see.any(): continue
        z=a[...,2]>.1; d=np.linalg.norm(np.diff(a[...,:2],axis=0),axis=-1); d=np.where(see[1:]&see[:-1],d,0)
        if d.max()>.05: q=a[z.all(1)][...,:2].reshape(-1,2); len(q) and bx.append((*q.min(0),*q.max(0)))      # 움직이는 물체가 지나가는 자리
        R.append((n,float(np.linalg.norm(a[-1,:,:2]-a[0,:,:2],axis=-1).max()),float(d.max()),int(d.max(1).argmax())))
    I.animate(I.T0); bx=np.clip(np.array(bx)/(1920,1080,1920,1080),0,1) if bx else np.zeros((0,4)); bx=bx[(bx[:,2]-bx[:,0]>.002)&(bx[:,3]-bx[:,1]>.002)]; bx=None if not len(bx) else (bx[:,0].min(),1-bx[:,3].max(),bx[:,2].max(),1-bx[:,1].min()); return sorted(R,key=lambda r:-r[2]),bx
def check(k,i,n):
    T=length(k,i); d=f'{OUT}/{k}'; os.makedirs(d,exist_ok=True); view(k,i); R,bx=speeds(k,i,T); mv=[r for r in R if r[2]>.05]
    print(f'== {k}_{i} 길이 {T:g}초, 화면 안에서 움직이는 물체 {len(mv)}개',flush=True)
    for r in mv[:10]: print(f'  {r[0]:22s} 되풀이 어긋남 {r[1]:6.1f}px  가장 빠를 때 {r[2]:5.1f}px/장 ({r[3]/FPS:.1f}초)'+('  ← 빠름' if r[2]>22 else '')+('  ← 대칭이 아니면 튄다' if r[1]>1.5 else ''))
    W4.engine((640,360),20,8,4); bpy.context.scene.cycles.seed=0; border(); t0=time.time(); U=[0]+[(j+.31*(j%2))/n for j in range(1,n)]+[1.]; F={}
    for j,u in enumerate(U):
        I.animate(I.T0+u*T); shot(f'{d}/a{i}_{j}',['day','night'])
        for l in('day','night'): F[l,j]=Image.open(f'{d}/a{i}_{j}_{l}.jpg').convert('RGB')
    print(f'  작은 렌더 {len(U)}장 {time.time()-t0:.0f}초'); g=lambda l,j:np.asarray(F[l,j].filter(ImageFilter.GaussianBlur(1.6)),float); D=0; lo=0
    for l in('day','night'):
        a=g(l,0); D=np.maximum(D,np.max([np.abs(g(l,j)-a).max(-1) for j in range(1,n)],0)); lo=max(lo,np.percentile(np.abs(g(l,n)-a).max(-1),99.8))
    m=D>15; m=np.asarray(Image.fromarray((m*255).astype('uint8')).filter(ImageFilter.MedianFilter(5)))>0; ys,xs=np.where(m)
    if len(xs)<20: print('  !! 움직임이 거의 보이지 않는다'); box=None
    else:
        x0,x1=np.percentile(xs,(.4,99.6)); y0,y1=np.percentile(ys,(.4,99.6))
        if bx: x0,y0,x1,y1=min(x0,bx[0]*640),min(y0,bx[1]*360),max(x1,bx[2]*640),max(y1,bx[3]*360)
        box=[max(0,x0/640-.035),max(0,y0/360-.05),min(1,x1/640+.035),min(1,y1/360+.05)]; box=[round(float(v),4) for v in box]; ar=(box[2]-box[0])*(box[3]-box[1])
        print(f'  움직이는 영역 {ar*100:.0f}% {box}'+('  ← 넓다(55% 이하로)' if ar>.55 else '')); json.dump(dict(T=T,box=box),open(f'{AD}{k}_{i}.json','w'))
    print(f'  첫 장과 끝 장의 차이 {lo:.1f}/255'+('  ← 되풀이가 이어지지 않는다' if lo>9 else '  (이어짐)'),flush=True)
    H=Image.fromarray(np.clip(D*4,0,255).astype('uint8')).convert('RGB'); c=4; I_=[(F['day',j],f'{U[j]*T:.1f}s') for j in range(n)]+[(F['night',n//2],'night'),(H,'moved')]; Z=Image.new('RGB',(c*484,((len(I_)+c-1)//c)*276),'#111')
    for j,(im,s) in enumerate(I_):
        im=im.copy(); dr=ImageDraw.Draw(im); box and dr.rectangle([box[0]*640,box[1]*360,box[2]*640-1,box[3]*360-1],outline='#ff3b6b'); dr.rectangle([0,0,64,16],fill='#000'); dr.text((4,2),s,fill='#fff'); Z.paste(im.resize((480,270),Image.LANCZOS),(j%c*484,j//c*276))
    Z.save(f'{d}/act{i}.jpeg',quality=90); print('  그림',f'{d}/act{i}.jpeg',flush=True); [os.remove(f'{d}/a{i}_{j}_{l}.jpg') for j in range(n+1) for l in('day','night')]
def base(k,i,spp=150):
    d=f'{OUT}/{k}_{i}'; os.makedirs(d,exist_ok=True); W4.engine((2560,1440),int(os.environ.get('SPP',spp)),9,5); bpy.context.scene.cycles.seed=0; border(); view(k,i); I.animate(I.T0); t=time.time(); shot(f'{d}/still',W4.LOOKN); print(k,i,'정지 화면',round(time.time()-t),'초',flush=True)
def seq(k,i,spp=40):
    T=length(k,i); N=int(round(T*FPS)); d=f'{OUT}/{k}_loop{i}'; os.makedirs(d,exist_ok=True); ST=int(os.environ.get('STEP',1)); a_,n_=map(int,os.environ.get('PART','0/1').split('/')); todo=[j for q,j in enumerate(range(0,N,ST)) if q%n_==a_ and not os.path.exists(f'{d}/{j:04d}_night.jpg')]          # STEP=2: 한 장 걸러 렌더(사이는 between.py), PART=0/2: 두 작업이 나눠 렌더
    if not todo: return
    b=json.load(open(f'{AD}{k}_{i}.json'))['box']; w,h=map(int,os.environ.get('RES','1920x1080').split('x')); W4.engine((w,h),int(os.environ.get('SPP',spp)),7,3); bpy.context.scene.cycles.seed=0; view(k,i)
    ex=f'{d}/base.exr'; border(); I.animate(I.T0)
    if not os.path.exists(ex):
        if a_: 
            while not os.path.exists(ex): time.sleep(1)
        else: s=bpy.context.scene; s.render.filepath=ex[:-4]+'_tmp.exr'; bpy.ops.render.render(write_still=True); os.replace(ex[:-4]+'_tmp.exr',ex)
    B=W4.readexr(ex); xp=np; f=26.; x=xp.arange(w,dtype='f4'); y=xp.arange(h,dtype='f4'); r=lambda v,a,c,n:xp.clip(xp.minimum((v-a)/f if a>1 else xp.full_like(v,1),(c-v)/f if c<n-1 else xp.full_like(v,1)),0,1)
    M=r(y,b[1]*h,b[3]*h,h)[:,None]*r(x,b[0]*w,b[2]*w,w)[None]; M=M*M*(3-2*M)
    old=W4.readexr
    def mixed(p): return mix(old(p))
    def mix(P): return {q:(lambda m:B[q]*(1-m)+v*m)(M[...,None] if v.ndim==3 else M) if q in B else v for q,v in P.items()}
    border(b); n=0; sc=bpy.context.scene; from concurrent.futures import ThreadPoolExecutor
    def post(f,j):
        """파일 읽기와 후처리는 다음 장을 렌더하는 동안 따로 돌린다"""
        P=mixed(f); np.random.seed(7); [W4.develop(P,'in',l).save(f'{d}/{j:04d}_{l}.jpg',quality=93,subsampling=0) for l in W4.LOOKN]; os.remove(f)
    with ThreadPoolExecutor(1) as ex_:
        Q_=[]
        for j in todo:
            t=time.time(); I.animate(I.T0+j/FPS); f=f'/dev/shm/kei_{os.getpid()}_{j}.exr'; sc.render.filepath=f; bpy.ops.render.render(write_still=True); a=time.time()-t
            while len(Q_)>1: Q_.pop(0).result()
            Q_.append(ex_.submit(post,f,j)); n+=1; print(k,i,j,'렌더',round(a,1),'전체',round(time.time()-t,1),flush=True)
            if n>=20 and not os.environ.get('NOLOCK') and TRY.wanted(): [q.result() for q in Q_]; print('자리 양보',flush=True); sys.exit(75)
        [q.result() for q in Q_]
if __name__=='__main__':
    t=time.time(); indoor.scene(K); print('장면',round(time.time()-t,1),'초',flush=True)
    if os.environ.get('NOLOCK'): import fcntl; LANE=lane(); print('차례',round(time.time()-t,1),'초',flush=True)      # 장면을 미리 만들어 두고 앞 작업이 끝나면 바로 렌더한다
    if MODE in('base','seq') and len(L)==1: view(K,L[0]); trim(K,L[0])      # 카메라 자리로 '지금 이 방인가'를 가리는 방이 많다. 먼저 놓아야 움직이는 물체의 자리를 바로 읽는다
    for i in L: check(K,i,int(sys.argv[4]) if len(sys.argv)>4 else 8) if MODE=='check' else base(K,i) if MODE=='base' else seq(K,i)
