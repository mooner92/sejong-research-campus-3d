"""렌더 실행: python shoot.py <클립|stops> <still|seq|proj> <u목록 | 시작,간격,끝>"""
import sys,os,time; sys.path.insert(0,'/srv/campus/blender')
if __name__=='__main__' and 'CUDA_VISIBLE_DEVICES' not in os.environ:
    from importlib import import_module; LOCK=import_module('try').gpu()        # GPU 를 다른 작업과 번갈아 쓴다
from lib import *
import world4 as W4, exterior as X, interior as I, clips as C
OUT=os.environ.get('OUT','/srv/render'); RES=tuple(map(int,os.environ.get('RES','1600x900').split('x'))); SPP=int(os.environ.get('SPP',64))
def setup(scene,inst):
    if scene=='in': import indoor; indoor.scene(inst)
    else: import full; full.build([inst] if inst else os.environ.get('INTERIORS','1')=='1')
    W4.engine(RES,SPP,9 if scene=='in' else 7,5 if scene=='in' else 3)
def frame(name,u,t):
    c=C.CLIPS[name]; v=C.cam(name,u); k=c['kind'](u); fs=None
    if k>.97: fs=2.2
    W4.aim(v[:3],v[3:6],v[6],fs)
    I.animate(5+t); return W4.blend(k,c.get('kindi',c['kind'])(u))
if __name__=='__main__':
    names,mode,arg=sys.argv[1].split(','),sys.argv[2],sys.argv[3]; c=C.CLIPS[names[0]]; t0=time.time(); setup(c['scene'],c['inst']); print('build',round(time.time()-t0,1),flush=True)
    for nm in names:
        c=C.CLIPS[nm]; fps=c.get('fps',C.FPS); n=int(round(c['T']*fps)); m=n+(int(round(C.LOOPX*fps)) if 'loop' in c else 0); d=f'{OUT}/{nm}'; os.makedirs(d,exist_ok=True)
        if mode=='still': F=[(f'u{float(x):.2f}',float(x)) for x in (arg if arg!='ends' else '0,1' if nm==names[-1] else '0').split(',')]      # ends: 구간마다 시작, 마지막 구간만 끝까지
        else: a,s_,b=map(int,arg.split(',')); F=[(f'{i:04d}',i/n) for i in range(a,min(b,m)+1,s_) if i<=m]
        for f,u in F:
            if os.path.exists(f'{d}/{f}_night.jpg'): continue
            t=time.time(); k=frame(nm,u,u*c['T']); W4.render4(f'{d}/{f}',k); print(nm,f,round(time.time()-t,1),flush=True)
            DONE=globals().get('DONE',0)+1
            if mode=='seq' and DONE>=20 and __import__('try').wanted(): print('자리 양보',flush=True); sys.exit(75)
