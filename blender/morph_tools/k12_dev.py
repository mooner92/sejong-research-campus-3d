"""/dev/shm 에 쌓인 섞인 겹(npz)을 네 시간대 그림으로 만든다: k12_dev.py <npz 폴더> <나올 폴더>"""
import os,sys,glob,time; os.environ['NOLOCK']='1'; os.environ['XP']='numpy'; os.environ['CUDA_VISIBLE_DEVICES']=''; sys.path.insert(0,'/srv/campus/blender')
import numpy as np, world4 as W4
D,O=sys.argv[1:3]; os.makedirs(O,exist_ok=True); first=True
while True:
    F=[f for f in sorted(glob.glob(D+'/*.npz')) if '.part.' not in f]
    for f in F:
        g=f+f'.{os.getpid()}'
        try: os.rename(f,g)
        except OSError: continue
        t=time.time(); P={k:np.nan_to_num(v.astype('f4'),posinf=65504.,neginf=-65504.) if v.dtype=='f2' else v for k,v in np.load(g).items()}; j=os.path.basename(f)[:4]
        if first: np.random.seed(7); W4.develop(P,'in','day'); first=False
        np.random.seed(7)
        for l in W4.LOOKN: W4.develop(P,'in',l).save(f'{O}/{j}_{l}.part.jpg',quality=94,subsampling=0); os.rename(f'{O}/{j}_{l}.part.jpg',f'{O}/{j}_{l}.jpg')
        os.remove(g); print(j,round(time.time()-t,1),flush=True); break
    else:
        if os.path.exists(D+'/stop'): break
        time.sleep(.5)
