"""별관 멈춤 화면: python annex_still.py test|final"""
import sys,os; sys.path.insert(0,'/srv/campus/blender'); from importlib import import_module; LOCK=import_module('try').gpu(True)
import annex,numpy as np,time; from annex import *
m=sys.argv[1]; annex.build(False); c,t,l=annex.STOP; V=[(c,t,l)] if m=='final' else [(c,t,l),((70.,-150.,24.),(-24.,-18.,14.),26),((66.,-96.,9.),(-16.,-26.,17.),22),((40.,-150.,46.),(-30.,-10.,12.),30)]
W4.engine((2560,1440) if m=='final' else (960,540),140 if m=='final' else 20,8 if m=='final' else 6,3)
for i,(a,b_,z) in enumerate(V):
    W4.aim(a,b_,z); q=time.time(); d='/srv/render/final2/K' if m=='final' else '/tmp/campus/annex/k'; os.makedirs(d,exist_ok=True); np.random.seed(7); W4.render4(f'{d}/still' if m=='final' else f'{d}/v{i}','ext',looks=W4.LOOKN if m=='final' else ['day','dusk']); print('별관 화면',i,round(time.time()-q),flush=True)
