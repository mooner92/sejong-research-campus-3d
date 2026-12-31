"""창밖 360도 배경(새 바깥 장면 campus.py 로)
  python pano2.py raw KDI,KEI,..      그 기관 층에서 창 쪽을 본 원본(EXR) → $RAW/<키>_{lo,hi}.exr, 방향은 dir.json   (자기 건물은 숨긴다)
  python pano2.py bake KDI,KEI [창 밝기 배수]   원본 → pano/<키>_<시간대>.hdr. 창밖이 바깥 화면(ext 룩)과 같은 색으로 보이도록 실내 룩의 가중치와 노출을 미리 나눈다
창 쪽 절반(좌우 90도, 아래 58도~위 52도)만 6144 너비로 렌더하고 나머지는 3072 너비로 채운다"""
import sys,os,time,json,math; sys.path.insert(0,'/srv/campus/blender')
import numpy as np
RAW='/srv/render/pano_raw'; os.makedirs(RAW,exist_ok=True); W=6144; H=W//2; U0,U1,V0,V1=.25,.75,.18,.79      # V 는 아래에서 위로
def raw(L):
    from importlib import import_module; TRY=import_module('try'); LOCK=TRY.gpu(True)
    import campus,world4 as W4,inst as Q; from lib import bpy,Vector
    own={}; old=campus.step
    def step(n,f,*a,**k): b=set(bpy.data.objects); old(n,f,*a,**k); own[n]=[o for o in bpy.data.objects if o not in b]
    campus.step=step; campus.build(); import life; life.animate(0) if hasattr(life,'animate') else None
    s=bpy.context.scene; c=s.camera; W4.engine((W,H),int(os.environ.get('SPP',64)),6,3); r=s.render; c.data.type='PANO'
    try: c.data.panorama_type='EQUIRECTANGULAR'
    except Exception: c.data.cycles.panorama_type='EQUIRECTANGULAR'
    D=json.load(open(RAW+'/dir.json')) if os.path.exists(RAW+'/dir.json') else {}; getattr(TRY,'ensure',int)()
    for k in L:
        t=time.time(); q=Q.INST[k]; b=q['b']; F=Q.frame(b,q['f']); me='bld_'+(k if b in Q.NBR else b).lower(); assert own[me],me
        for n,O in own.items():
            if n.startswith('bld_'): [setattr(o,'hide_render',n==me) for o in O if not o.get('_hid',o.hide_render and n!=me)]
        out=F.to_3x3()@Vector((0,-1,0)); a=math.atan2(out.y,out.x); D[k]=a; c.location=F@Vector((Q.BLD[b]['END']/2,1.5,1.6)); c.rotation_euler=(math.pi/2,0,a-math.pi/2); bpy.context.view_layer.update()
        for n,w,bd in(('hi',W,(U0,U1,V0,V1)),('lo',W//2,None)):
            r.resolution_x,r.resolution_y=w,w//2; r.use_border=r.use_crop_to_border=bd is not None
            if bd: r.border_min_x,r.border_max_x,r.border_min_y,r.border_max_y=bd
            r.filepath=f'{RAW}/{k}_{n}_tmp.exr'; bpy.ops.render.render(write_still=True); os.replace(r.filepath,f'{RAW}/{k}_{n}.exr')
        json.dump(D,open(RAW+'/dir.json','w')); print('원본',k,round(time.time()-t),'초',tuple(round(x,1) for x in c.location),flush=True)
def bake(L,gain=1.,out=None):
    import world4 as W4,annex; from PIL import Image
    W4.fx.air=lambda c,*a,**k:c                                          # 화면 좌표로 계산하는 공기 효과는 파노라마에 맞지 않는다. 거리 안개만 쓴다
    D=json.load(open(RAW+'/dir.json')); P0=out or W4.PANO; os.makedirs(P0,exist_ok=True); lum=np.array([.2126,.7152,.0722],'f4')
    for k in L:
        t=time.time(); P={n:W4.readexr(f'{RAW}/{k}_{n}.exr') for n in('hi','lo')}; dn={n:W4.Denoiser() for n in P}; x0,x1,y0,y1=round(U0*W),round(U1*W),round((1-V1)*H),round((1-V0)*H)
        for l in W4.LOOKN:
            I={n:np.clip(dn[n](W4.linear(p,'ext',l),np.clip(p['Denoising Albedo'],0,1),p['Denoising Normal']),0,None) for n,p in P.items()}
            a=np.stack([np.asarray(Image.fromarray(I['lo'][...,c]).resize((W,H),Image.BICUBIC)) for c in range(3)],-1).clip(0); h=I['hi']; hh,ww=h.shape[:2]; x1_,y1_=x0+ww,y0+hh
            f=lambda n:np.clip(np.minimum(np.arange(n)+1,n-np.arange(n))/40,0,1).astype('f4'); m=(f(hh)[:,None]*f(ww)[None])[...,None]; a[y0:y1_,x0:x1_]=a[y0:y1_,x0:x1_]*(1-m)+h*m
            a=np.roll(a,round(-D[k]/(2*math.pi)*W),1); e,i=W4.LOOKS['ext'][l],W4.LOOKS['in'][l]; w0=np.asarray(i['w']['env_'+l],'f4'); q=a*2**e['exp']*gain/(w0*2**i['exp']); annex.savehdr(f'{P0}/{k}_{l}.hdr',q)
            v=np.roll(a,round(D[k]/(2*math.pi)*W),1)[y0:y1_:2,x0:x1_:2]*2**e['exp']*gain; Image.fromarray((W4.agx(v,W4.LOOKS['in'][l])*255).astype('uint8')).save(f'{P0}/{k}_{l}.jpg',quality=90)
        print('굽기',k,round(time.time()-t),'초',flush=True)
if __name__=='__main__':
    m,L=sys.argv[1],sys.argv[2].split(','); raw(L) if m=='raw' else bake(L,float(sys.argv[3]) if len(sys.argv)>3 else 1.,os.environ.get('PO'))
