"""GPU 배열(cupy)이 있으면 쓰고 없으면 numpy. 렌더 후처리 전용. 끄려면 XP=numpy"""
import os,sys,glob,ctypes
import numpy as np
GP='/srv/render/gpupy'; xp=np; ndi=None; ON=False
if os.environ.get('XP','')!='numpy' and os.path.isdir(GP):
    try:
        for n in('libnvrtc-builtins.so*','libnvrtc.so*'):
            for f in sorted(glob.glob(f'{GP}/nvidia/**/{n}',recursive=True)): ctypes.CDLL(f,mode=ctypes.RTLD_GLOBAL)
        os.environ.setdefault('CUDA_PATH',GP+'/nvidia/cu13'); os.environ.setdefault('CUPY_CACHE_DIR','/srv/render/cupy_cache'); sys.path.append(GP); import cupy as cp
        cp.get_default_memory_pool().set_limit(size=int(os.environ.get('XPMEM',1400))*1024**2); (cp.ones(8,'f4')*2).sum().get(); xp=cp; ON=True
    except Exception as e: print('cupy 못 씀, numpy 로 진행:',type(e).__name__,str(e)[:120])
def to(a): return xp.asarray(a) if ON else a
def back(a): return xp.asnumpy(a) if ON else a
