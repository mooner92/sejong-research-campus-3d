"""효과 시연 영상용 렌더. python fxdemo.py <장면단계 0..3> <시작> <끝> | preview
장면 단계: 0 없음, 1 +반복 배치, 2 +실측 재질, 3 +젖은 바닥. 4~6 은 같은 렌더의 후처리(번짐, 공기 중 빛, 색보정)"""
import sys,os,time; sys.path.insert(0,'/srv/campus/blender')
A=sys.argv[1]; SC=3 if A=='preview' else int(A); os.environ['STAGE']=['','inst','inst,pbr','inst,pbr,wet'][SC]
if __name__=='__main__':
    from importlib import import_module; LOCK=import_module('try').gpu()
from lib import *
import world4 as W4, clips as C, interior as I, copy
FPS=24; OUT='/srv/render/fxdemo'; W_=.75                      # 빛줄기가 지나가는 시간(초)
T0=[0,1.5,3.5,5.5,7.5,9.5,11.5]; LK=[(13.6,'night'),(15.0,'dawn'),(16.4,'day'),(17.8,'dusk')]; END=19.4; N=int(END*FPS)
S=C.S; KEYS=[(S(-80,60.8,21),S(30,34,16),25),(S(-66,60.2,13.5),S(31,33,15.5),25),(S(-55,59.6,9.2),S(33,33,15),25)]
def shown(i):
    """이 프레임에 보이는 버전: (아래, 위, 빛줄기 위치 0..1)"""
    t=i/FPS; ev=[(a,('v',n)) for n,a in enumerate(T0)]+[(a,('l',l)) for a,l in LK]; k=max(j for j,e in enumerate(ev) if e[0]<=t); a,cur=ev[k]
    if k and t<a+W_: return ev[k-1][1],cur,(t-a)/W_
    return None,cur,1.
def need(i):
    a,b,_=shown(i); return [x for x in(a,b) if x]
def look(v):
    """버전별 색보정 값. 장면은 노을 하나로 고정하고, 마지막에만 시간대를 바꾼다"""
    k='dusk' if v[0]=='v' else v[1]; n=v[1] if v[0]=='v' else 6; g=dict(W4.LOOKS['ext'][k])
    if n<4: g['bloom']=0.
    if n<5: g.update(fog=0.,ray=0.,hz=0.,far=0.)
    if n<6: g.update(sh=W4.A3(1,1,1),hi=W4.A3(1,1,1),sat=1/1.28*1.02,con=1/1.38*1.18,olive=0.,tone=g['tone']*0)
    return k,g
def save(P,v,path,q=94):
    k,g=look(v); W4.LOOKS['demo']={k:g}; im=W4.develop(P,'demo',k); im.save(path,quality=q,subsampling=0)
if __name__=='__main__':
    import full; full.build(False); pv=A=='preview'; W4.engine((960,540) if pv else (1600,900),12 if pv else 30,7,3); tmp=f'/dev/shm/kei_fx{os.getpid()}.exr'; s=bpy.context.scene
    F=[0,N//2,N-1] if pv else [i for i in range(int(sys.argv[2]),min(N,int(sys.argv[3])))]
    for i in F:
        V=[('v',n) for n in(3,4,5,6)]+[('l','night')] if pv else [v for v in need(i) if (min(v[1],3) if v[0]=='v' else 3)==SC]
        J=[(v,f'{OUT}/{"pv" if pv else "f"}/{v[0]}{v[1]}_{i:04d}.jpg') for v in V]; J=[j for j in J if pv or not os.path.exists(j[1])]
        if not J: continue
        os.makedirs(os.path.dirname(J[0][1]),exist_ok=True); t=time.time(); v=C.path(KEYS,.5*(1-math.cos(math.pi*(.08+.84*i/(N-1))))); W4.aim(v[:3],v[3:6],v[6]); I.animate(5+i/FPS)
        s.render.filepath=tmp; bpy.ops.render.render(write_still=True); P=W4.readexr(tmp,W4.ON)
        for v,p in J: save(P,v,p)
        os.remove(tmp); print(i,[j[0] for j in J],round(time.time()-t,1),flush=True)
